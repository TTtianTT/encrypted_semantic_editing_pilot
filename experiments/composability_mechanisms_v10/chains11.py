"""v11 chains (GPU; PLAN v11 section 3). --backbone bart|t5 [--units G11_0,PC,FA,TFB] [--dev].
Every cell of cells11.py and path, decoded at every step to score it. Each record also carries the locked readouts of the edited latent at
that step: the vote models (argmax_full = the locked readout for D; argmax_equal, argmax_fund) on cyclic domains, the nearest clean slot
code on ORD, and P_eval's argmax on the PC domains (PLAN v11 PC 'measurement').
- default (after the lock only): confirmation splits, shards results/shards/chain_<bb>_<d>_natural_<method>_<path>_from_start_*.jsonl;
  units other than G11_0 run only when results/g11_0.json holds (analyze11.py --gate).
- --dev (before or after the lock; lead decision 2026-12-05, DEVIATIONS 7): the same cells on dev, shards under local/dev/shards; used
  for the decoded discriminability pre-check of PC and TFB (analyze11.py --dev).
- --smoke (before the lock): dev, the first cell of each unit, 3-step paths, shards under local/smoke/shards (code-path test only).
Output: results/chains11_<bb>_<units>_complete.json (or local/dev/...)."""
import time
import lib11
from cells11 import *


@torch.no_grad()
def run_chain11(eng, bb, d, method, ops, name, start, oplist, split, probe=None):
    if split.startswith('confirm'): assert lock_ok(), 'v11: confirmation chains only after the lock'
    ws = worlds5(d, split); n = len(ws); fs = files('chain', bb, d, 'natural', method, name, n)
    if all(f.exists() for f in fs): return
    C = {s: cache5(bb, d, split, s) for s in S.states(d)}; t = tmpl(d)
    state = [w['start_state'] for w in ws] if start is None else [w[start] for w in ws]; s0 = list(state)
    stack = lambda st: (torch.stack([C[s]['h'][i] for i, s in enumerate(st)]).cuda(), torch.stack([C[s]['m'][i] for i, s in enumerate(st)]).cuda())
    h, m = stack(state); ok = [True] * n; recs = []; pos = slots(bb, d, split).cuda(); Cw = slot_matrix(bb, d, split).cuda(); ar = torch.arange(n, device='cuda')
    model = None if d == S.ORD else vote_model(bb, d)
    for step, op in enumerate(oplist, 1):
        prev = torch.tensor(state, device='cuda'); state = [S.advance(d, s, op, 'natural') for s in state]; h = apply_op(ops[op], h, m, prev)
        out = dec(eng, h, m)
        if model is not None: am = {f'argmax_{k}': v for k, v in readout(h, m, pos, Cw, model).items()}
        else: am = dict(argmax_full=(h[ar, pos].double()[:, None] - Cw).norm(dim=-1).argmin(-1).tolist())
        if probe is not None: am['argmax_peval'] = probe.argmax(h[ar, pos]).tolist()
        for j, w in enumerate(ws):
            sc = Ev.score(out[j]['text'], S.gold(w, state[j], t), w, out[j]['ended']); ok[j] = ok[j] and sc['success']
            ps, pw = Ev.parse_state(out[j]['text'], d, None, gold=S.gold(w, state[j], t))
            recs.append(dict(index=j, backbone=bb, domain=d, method=method, path=name, world_id=w['world_id'], step=step, operation=op, start=s0[j], state=state[j],
                             success=sc['success'], target=sc['target'], preserved=sc['preserved'], trajectory_success=ok[j], decoded_state=ps, decoded_word=pw,
                             text=out[j]['text'], **{k: v[j] for k, v in am.items()}))
    write_shards(fs, recs)


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv; dev = '--dev' in sys.argv or smoke; t0 = time.time()
    units = sys.argv[sys.argv.index('--units') + 1].split(',') if '--units' in sys.argv else ORDER
    if smoke: lib11.SHARDS = ROOT / 'local/smoke/shards'
    elif dev: lib11.SHARDS = ROOT / 'local/dev/shards'
    else:
        assert lock_ok(), 'confirmation chains only after the lock'
        if units != ['G11_0']:
            g = ROOT / 'results/g11_0.json'; assert g.exists() and read(g)['holds'], 'G11-0 has not passed (analyze11.py --gate)'
    lib11.SHARDS.mkdir(parents=True, exist_ok=True)
    eng = engine8(bb); kind = 'dev' if dev else 'confirm'; done = []
    cells = sorted([c for c in cells11(eng, bb, kind) if c[0] in units], key=lambda c: ORDER.index(c[0]))
    if smoke:
        seen = set(); cells = [c for c in cells if (c[0], c[1] == S.ORD) not in seen and not seen.add((c[0], c[1] == S.ORD))]
    probes = {d: ProbeHead(ROOT / f'local/pc_probe_{bb}_{d}_eval.pt') for b, d in PC_DOMAINS if b == bb}
    for unit, d, name, ops, paths, start in cells:
        ops = ops(); sp = split_of(d, kind); N = len(S.states(d)); t1 = time.time()
        for path, ol in paths(N).items():
            run_chain11(eng, bb, d, name, ops, f'{path}_from_start', start and start[path], ol[:3] if smoke else ol, sp, probe=probes.get(d) if unit in ('PC', 'TFB') else None)
            done.append(f'{unit}/{d}/{name}/{path}')
        print('chain11', bb, unit, d, name, sp, round(time.time() - t1), flush=True)
    out = (ROOT / 'local/smoke' if smoke else ROOT / 'local/dev' if dev else ROOT / 'results') / f'chains11_{bb}_{"-".join(units)}_complete.json'
    dump(out, dict(backbone=bb, dev=dev, units=units, cells=done, resources=eng.resources(), seconds=time.time() - t0, pass_=True))


if __name__ == '__main__':
    main()
