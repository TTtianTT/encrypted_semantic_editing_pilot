"""v12 WS confirmation chains and G12-0 (GPU; after the lock; PLAN v12 WS and section 5 items 1-3). --backbone bart|t5 --part gate|ws.
--part gate (G12-0): the RRR-16 refit's one-way plus and one-way minus chains (2N = 24 steps) on confirm5 (month template 0, 160 worlds);
  holds iff both R_2N >= 0.95; results/g12_0_<bb>.json. Both backbones must hold before --part ws runs (stop rule).
--part ws: on confirm5, for the untrained RRR-16 (reference) and every WS editor (30 locked, alpha = 1; 6 descriptive, alpha = 0.5):
  one-way plus, one-way minus and alternating (plus, minus, ...) chains of 24 steps from each world's start, decoded at every step (greedy;
  v11 run_chain11 without the probe), shards results/shards/chain_<bb>_month_natural_<method>_<path>_from_start_*.jsonl.
  Per editor: R_1 and R_2 per path, R_2N per path; D = mean over the plus and minus paths of the step-1 share (among worlds with a parsable
  step-1 decode) whose locked vote readout (argmax_full) differs from the decoded state; WL shares of the step-1 write (v11 wl.shares:
  slot in-plane / slot off-plane / context energy, median over worlds) on confirm5; distance from the initialisation and train CE (from
  ws_train_<bb>.json); dev R_4 of WS-C1U4 (plus and minus, descriptive; section 5 item 2).
  Verdict per (objective, backbone), admitted seeds (dev step 1 plus and minus >= 0.90, section 5 item 2), >= 2 admitted seeds needed:
  H-ws-stay if >= 2 seeds have all three R_2N >= 0.90; H-ws-leave if >= 2 seeds have plus R_2N <= 0.20; otherwise mixed.
Output: results/ws_<bb>.json."""
import time
import lib11
from lib12 import *

PATHS12 = lambda N: {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}
SPLIT = 'confirm5'


@torch.no_grad()
def run_chain12(eng, bb, d, method, ops, name, oplist, split, limit=None):
    if split.startswith('confirm'): assert lock_ok(), 'v12: confirmation chains only after the lock'
    ws = worlds5(d, split)[:limit]; n = len(ws); fs = files('chain', bb, d, 'natural', method, name, n)
    if all(f.exists() for f in fs): return
    C = {s: cache5(bb, d, split, s) for s in S.states(d)}; t = tmpl(d)
    state = [w['start_state'] for w in ws]; s0 = list(state)
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).cuda(); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).cuda()
    ok = [True] * n; recs = []; pos = slots(bb, d, split)[:n].cuda(); Cw = slot_matrix(bb, d, split)[:n].cuda(); model = vote_model(bb, d)
    for step, op in enumerate(oplist, 1):
        prev = torch.tensor(state, device='cuda'); state = [S.advance(d, s, op, 'natural') for s in state]; h = apply_op(ops[op], h, m, prev)
        out = dec(eng, h, m); am = {f'argmax_{k}': v for k, v in readout(h, m, pos, Cw, model).items()}
        for j, w in enumerate(ws):
            sc = Ev.score(out[j]['text'], S.gold(w, state[j], t), w, out[j]['ended']); ok[j] = ok[j] and sc['success']
            ps, pw = Ev.parse_state(out[j]['text'], d, None, gold=S.gold(w, state[j], t))
            recs.append(dict(index=j, backbone=bb, domain=d, method=method, path=name, world_id=w['world_id'], step=step, operation=op, start=s0[j], state=state[j],
                             success=sc['success'], target=sc['target'], preserved=sc['preserved'], trajectory_success=ok[j], decoded_state=ps, decoded_word=pw,
                             text=out[j]['text'], **{k: v[j] for k, v in am.items()}))
    write_shards(fs, recs)


def cell_summary(bb, d, method, n):
    out = {}
    for path in ('plus', 'minus', 'alt'):
        recs = [r for f in files('chain', bb, d, 'natural', method, path, n) for r in rows(f)]
        R = lambda k: float(np.mean([r['trajectory_success'] for r in recs if r['step'] == k]))
        s1 = [r for r in recs if r['step'] == 1 and r['decoded_state'] is not None]
        out[path] = dict(R1=R(1), R2=R(2), R2N=R(24), worlds=len({r['world_id'] for r in recs}), D=float(np.mean([r['argmax_full'] != r['decoded_state'] for r in s1])) if s1 else None,
                         step1_parsable=len(s1))
    Ds = [out[p]['D'] for p in ('plus', 'minus') if out[p]['D'] is not None]
    out['D'] = float(np.mean(Ds)) if Ds else None
    return out


@torch.no_grad()
def wl_shares(bb, d, ops, split):
    """v11 wl.shares (verbatim logic): per world the step-1 write energy (plus and minus, every source state) split into slot in-plane,
    slot off-plane and context; returns the median shares over worlds."""
    ws = worlds5(d, split); pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV); Q = []
    for w in range(len(ws)):
        X = Cw[w] - Cw[w].mean(0); U, sv, _ = torch.linalg.svd(X.T, full_matrices=False); Q.append(U[:, sv > 1e-6 * sv.max()].float())
    E = torch.zeros(len(ws), 3, device=DEV, dtype=torch.float64)
    for s in S.states(d):
        c = cache5(bb, d, split, s); h, m = c['h'].to(DEV), c['m'].to(DEV)
        for op in ('plus', 'minus'):
            dl = (ops[op](h, m).float() - h.float()) * m[..., None]; ds = dl[ar, pos]
            for w in range(len(ws)):
                pin = (ds[w] @ Q[w]).square().sum(); tot_s = ds[w].square().sum(); E[w, 0] += pin; E[w, 1] += tot_s - pin
            E[:, 2] += dl.square().sum((1, 2)).double() - ds.square().sum(1).double()
    Sh = (E / E.sum(1, keepdim=True).clamp_min(1e-30)).cpu().numpy()
    return dict(zip(('slot_in_plane', 'slot_off_plane', 'context'), np.median(Sh, 0).tolist()))


def ws_verdict(cells):
    adm = [c for c in cells if c['admitted']]
    if len(adm) < 2: return dict(verdict='not learned', admitted=len(adm))
    stay = sum(1 for c in adm if all(c['chains'][p]['R2N'] >= .90 for p in ('plus', 'minus', 'alt'))); leave = sum(1 for c in adm if c['chains']['plus']['R2N'] <= .20)
    return dict(verdict='H-ws-stay' if stay >= 2 else 'H-ws-leave' if leave >= 2 else 'mixed', admitted=len(adm), stay_seeds=stay, leave_seeds=leave)


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]
    if '--smoke' in sys.argv: return smoke(bb)
    part = sys.argv[sys.argv.index('--part') + 1]; assert lock_ok()
    t0 = time.time(); eng = engine8(bb); d = WS_D; n = len(worlds5(d, SPLIT)); N = len(S.states(d)); fits, _ = rrr16_refit(bb)
    rrr = {op: RRRop(fits[op]) for op in ('plus', 'minus')}
    if part == 'gate':
        R = {}
        for path in ('plus', 'minus'):
            run_chain12(eng, bb, d, 'RRR16ref', rrr, path, PATHS12(N)[path], SPLIT); R[path] = cell_summary_path(bb, d, 'RRR16ref', path, n)
        g = dict(backbone=bb, split=SPLIT, R2N=R, holds=all(v >= .95 for v in R.values()), seconds=time.time() - t0)
        dump(ROOT / f'results/g12_0_{bb}.json', g); print('G12-0', bb, g, flush=True); return
    for b in ('bart', 't5'):
        f = ROOT / f'results/g12_0_{b}.json'; assert f.exists() and read(f)['holds'], f'G12-0 has not passed on {b} (stop rule)'
    tr = read(ROOT / f'results/ws_train_{bb}.json'); out = dict(split=SPLIT, rrr16={}, editors={}, verdicts={})
    run_chain12(eng, bb, d, 'RRR16ref', rrr, 'alt', PATHS12(N)['alt'], SPLIT)
    out['rrr16'] = dict(chains=cell_summary(bb, d, 'RRR16ref', n), wl=wl_shares(bb, d, rrr, SPLIT))
    for key, r in tr.items():
        if '/' not in key: continue
        obj, s = key.split('/')[:2]; method = f"{obj}_{s}" + ('' if r['alpha'] == 1.0 else f"_a{r['alpha']:g}")
        ed = load_editor9(eng, ROOT / r['path']); ops = {op: ed[op] for op in ('plus', 'minus')}; t1 = time.time()
        for path, ol in PATHS12(N).items(): run_chain12(eng, bb, d, method, ops, path, ol, SPLIT)
        c = dict(objective=obj, seed=s, alpha=r['alpha'], admitted=bool(r['admitted_step1']), chains=cell_summary(bb, d, method, n), wl=wl_shares(bb, d, ops, SPLIT),
                 dist_from_init=r['dist_from_init'], train_ce=r['train_ce'])
        if obj == 'WS-C1U4':
            c['dev_R4'] = {p: [x['rate'] for x in dev_chain(eng, bb, d, 'natural', ops, [p] * 4)] for p in ('plus', 'minus')}
        out['editors'][method] = c
        print('ws', bb, method, {p: round(c['chains'][p]['R2N'], 3) for p in ('plus', 'minus', 'alt')}, 'D', c['chains']['D'], round(time.time() - t1), flush=True)
    for obj in WS_OBJ:
        out['verdicts'][obj] = ws_verdict([c for c in out['editors'].values() if c['objective'] == obj and c['alpha'] == 1.0])
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0; dump(ROOT / f'results/ws_{bb}.json', out); print('ws verdicts', bb, out['verdicts'], flush=True)


def smoke(bb):
    """Rule 10 smoke test (before the lock): one cell (WS-C1 seed 56), the first 8 dev worlds, 3 steps of each path; shards under local/smoke."""
    lib11.SHARDS = ROOT / 'local/smoke/shards'; lib11.SHARDS.mkdir(parents=True, exist_ok=True); eng = engine8(bb); d = WS_D
    r = read(ROOT / f'results/ws_train_{bb}.json')['WS-C1/s56']; ed = load_editor9(eng, ROOT / r['path']); ops = {op: ed[op] for op in ('plus', 'minus')}
    for path, ol in PATHS12(12).items(): run_chain12(eng, bb, d, 'WS-C1_s56', ops, path, ol[:3], 'dev', limit=8)
    recs = {p: [x for f in files('chain', bb, d, 'natural', 'WS-C1_s56', p, 8) for x in rows(f)] for p in PATHS12(12)}
    out = {p: dict(records=len(v), R3=float(np.mean([x['trajectory_success'] for x in v if x['step'] == 3])), keys=sorted(v[0])) for p, v in recs.items()}
    dump(ROOT / f'local/smoke/ws_chains_smoke_{bb}.json', out); print('ws smoke', bb, {p: (o['records'], o['R3']) for p, o in out.items()}, flush=True)


def cell_summary_path(bb, d, method, path, n):
    recs = [r for f in files('chain', bb, d, 'natural', method, path, n) for r in rows(f)]
    return float(np.mean([r['trajectory_success'] for r in recs if r['step'] == 24]))


if __name__ == '__main__':
    main()
