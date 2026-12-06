"""v11 DX (PLAN v11 DX). --part a|b [--backbone bart|t5] [--selftest | --smoke | --run].
DX(a) (CPU): on the 198 DA cells (33 decoder-trained, 165 other; v10 DA population), D_probe and D_equal = among worlds with a parsable
  step-1 decode, the share whose step-1 readout differs from the decoded state; readouts from the v10 PB inputs (pb_main_<bb>.json.gz:
  'probe' = the v9 A.5 linear state probe, 'equal' = the equal-weight harmonic readout), decoded states from the fifth round's L shards.
  --selftest: planted readouts and decoded states (no real data read beyond the cell list); --run: after the lock only.
DX(b) (GPU, encoder forward only): D_re = share of worlds whose ratio ||h'_s - E(y)_s'|| / ||c_w(x+1)_s - c_w(x)_s|| exceeds 0.5, with h' the
  step-1 edit (plus) of the cell, y the decoded step-1 text and s' the position of the state word in the re-encoded y (the token whose text
  is one of the domain's state words; a world where no single such token exists is excluded; a cell with more than 10% excluded is not
  evaluable). --smoke: a few cells on dev (y decoded here, greedy); --run: all DA cells on confirm5 after the lock, y from the L shards.
Hypothesis per D_x (lib11.dx_verdict). Output: results/dx_a.json, results/dx_b_<bb>.json, results/dx_selftest.json, results/dx_smoke_<bb>.json."""
import gzip
import time
from collections import defaultdict
from lib11 import *


def step1_decoded(bb, d, method):
    """{world_id: (decoded_state, text)} at step 1 of the one-way plus chain of a fifth-round L cell (extracted shards)."""
    out = {}
    for f in sorted((V5DIR / 'results/shards').glob(f'chain_{bb}_{d}_natural_{method}_plus_from_start_*.jsonl')):
        for r in rows(f):
            if r['step'] == 1: out[r['world_id']] = (r['decoded_state'], r['text'])
    return out


def D_of(readout1, decoded):
    v = [readout1[w] != decoded[w][0] for w in readout1 if w in decoded and decoded[w][0] is not None]; return float(np.mean(v)) if v else None


def part_a(selftest):
    cells = da_cells(); out = dict(cells=len(cells), D={}); ce = {k: c['ce'] for k, c in cells.items()}
    if selftest:
        rng = np.random.default_rng(1); D = {}
        for x in ('probe', 'equal'):
            for k, c in cells.items():
                ws = [f'w{i}' for i in range(160)]; st = rng.integers(0, 7, 160)
                dec = {w: (int(s), '') for w, s in zip(ws, st)}; flip = .9 if c['ce'] else .02
                r1 = {w: (int(s) + (1 if rng.random() < flip else 0)) % 7 for w, s in zip(ws, st)}; D.setdefault(x, {})[k] = D_of(r1, dec)
        out['verdicts'] = {x: dx_verdict(D[x], ce) for x in D}; out['planted'] = 'CE cells flip 90% of the readouts, others 2%: expected H-dx-robust for both'
        assert all(v['verdict'] == 'H-dx-robust' for v in out['verdicts'].values()); dump(ROOT / 'results/dx_selftest.json', out); print('dx selftest', out['verdicts'], flush=True); return
    assert lock_ok(), 'DX(a) --run only after the lock'
    pb = {bb: json.load(gzip.open(V10DIR / f'results/pb_main_{bb}.json.gz', 'rt')) for bb in ('bart', 't5')}; D = defaultdict(dict)
    for k, c in cells.items():
        _, bb, d, method, _ = k.split('/'); p = pb[bb][k]; dec = step1_decoded(bb, d, method)
        for x in ('probe', 'equal'): D[x][k] = D_of({w: seq[0] for w, seq in zip(p['world_ids'], p[x])}, dec)
    out['D'] = D; out['verdicts'] = {x: dx_verdict(D[x], ce) for x in D}
    out['misplaced'] = {x: sum(1 for k in cells if D[x][k] is not None and D[x][k] <= .20 and cells[k]['obs_rate'] < .90) for x in D}
    dump(ROOT / 'results/dx_a.json', out); print('dx a', out['verdicts'], out['misplaced'], flush=True)


@torch.no_grad()
def d_re(eng, bb, d, ops, ws, split, texts, starts):
    """Per world: the D_re ratio, or None when the state word cannot be located in the re-encoded decoded text."""
    pos = slots(bb, d, split); C = {s: cache5(bb, d, split, s) for s in S.states(d)}; words = {S.word(d, s).lower() for s in S.states(d)}; out = []
    for i in (0,):                                                              # one batch: slot editors hold the split's slot positions (DEVIATIONS 10)
        idx = list(range(len(ws))); h = torch.stack([C[starts[j]]['h'][j] for j in idx]).cuda(); m = torch.stack([C[starts[j]]['m'][j] for j in idx]).cuda()
        h1 = ops['plus'](h, m).float(); he, me = eng.encode([texts[j] for j in idx])
        for a, j in enumerate(idx):
            ids = eng.tok(eng.wrap(texts[j]), add_special_tokens=not eng.chat)['input_ids']; hit = [q for q, t in enumerate(ids) if eng.tok.decode([t]).strip().lower() in words]
            if len(hit) != 1: out.append(None); continue
            x = starts[j]; y = S.advance(d, x, 'plus'); den = (C[y]['h'][j, pos[j]] - C[x]['h'][j, pos[j]]).float().norm()
            out.append(float((h1[a, int(pos[j])] - he[a, hit[0]].float()).norm().cpu() / den))
    return out


def part_b(bb, smoke):
    t0 = time.time(); eng = engine8(bb); cells = {k: c for k, c in da_cells().items() if k.split('/')[1] == bb}; out = {}
    if not smoke: assert lock_ok(), 'DX(b) --run only after the lock'
    split = 'dev' if smoke else 'confirm5'; pick = {('weekday', 'F_empty'), ('weekday', 'C1v1_s42'), ('month', 'RRR8'), ('month', 'C3v1_s42')} if bb == 'bart' else {('month', 'F_empty'), ('month', 'C1v3_s42')}
    for d, method, thunk, fam in l_cells5(eng, bb, split):
        k = f'L/{bb}/{d}/{method}/plus'
        if k not in cells or (smoke and (d, method) not in pick): continue
        ops = thunk(); ws = worlds5(d, split); starts = [w['start_state'] for w in ws]
        if smoke:
            C = {s: cache5(bb, d, split, s) for s in S.states(d)}; h = torch.stack([C[s]['h'][i] for i, s in enumerate(starts)]).cuda(); m = torch.stack([C[s]['m'][i] for i, s in enumerate(starts)]).cuda()
            texts = [o['text'] for o in dec(eng, ops['plus'](h, m), m)]
        else:
            dd = step1_decoded(bb, d, method); texts = [dd[w['world_id']][1] for w in ws]
        r = d_re(eng, bb, d, ops, ws, split, texts, starts); ok = [x for x in r if x is not None]; exc = 1 - len(ok) / len(r)
        out[k] = dict(ce=cells[k]['ce'], excluded=exc, evaluable=exc <= .10, D_re=float(np.mean([x > .5 for x in ok])) if ok else None,
                      ratio_median=float(np.median(ok)) if ok else None, split=split)
        print('dx b', k, out[k], flush=True)
    res = dict(cells=out, resources=eng.resources(), seconds=time.time() - t0)
    if not smoke: res['verdict'] = dx_verdict({k: v['D_re'] if v['evaluable'] else None for k, v in out.items()}, {k: v['ce'] for k, v in out.items()})
    dump(ROOT / (f'results/dx_smoke_{bb}.json' if smoke else f'results/dx_b_{bb}.json'), res)


def main():
    require_slurm(); part = sys.argv[sys.argv.index('--part') + 1]
    if part == 'a': part_a('--selftest' in sys.argv)
    else: part_b(sys.argv[sys.argv.index('--backbone') + 1], '--smoke' in sys.argv)


if __name__ == '__main__':
    main()
