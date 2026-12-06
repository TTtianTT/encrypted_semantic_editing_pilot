"""v12 DXP (PLAN v12 DXP; GPU for the editors and the re-encoding). --backbone bart|t5 (--smoke | --run).
Population: the v11 PC cells (V11DIR results/train11_<bb>_PC.json): 18 locked cells (PC1, PC-U4 x beta in {0.1, 1, 10} x (BART weekday,
BART month, T5Gemma month)) and 9 PC-only-U4 cells (descriptive), seeds 53-55 pooled per cell. Definitions as v11 DX (dx.py):
- step 1 of the one-way plus chain from each confirmation world's start state (v11 split: confirm7), the edited latent h1;
- D_probe / D_equal: among worlds with a parsable step-1 decode, the share whose step-1 readout differs from the decoded state;
  probe = the v9 A.5 linear state probe (lib11.probe: logistic regression on the clean train slot codes), equal = the equal-weight
  harmonic plane readout (argmin_y sum_k d_k(slot, c_w(y)));
- D_re: share of worlds whose ratio ||h1_s - E(y)_s'|| / ||c_w(x+1)_s - c_w(x)_s|| exceeds 0.5 (y = the decoded step-1 text, s' the
  single token of y that is a state word; worlds without one are excluded; a cell with more than 10% excluded is not evaluable);
- decoded step-1 states and texts from v11's PC chain shards (V11DIR results/shards, step 1 of the plus path).
Decision quantity (PLAN v12 section 5 item 4, as v11 PC's D): per seed the mean of the one-way plus and one-way minus D_x, per cell
the mean over seeds; a cell is flagged if that value >= 0.5. Per-path values are descriptive. D_re: per seed and path the share of the
located worlds with ratio > 0.5; a cell is not evaluable for D_re if more than 10% of its records (seeds and both paths pooled) are excluded.
Hypotheses (per readout x, 18 locked cells): H-dxp-flag(x) if >= 16 cells are flagged; H-dxp-miss(x) if <= 9; otherwise mixed.
--smoke (before the lock, rule 10): one cell (BART weekday PC1 beta = 1, seed 53) on the first 8 dev worlds, its step-1 decoded here.
--run: after the lock only. Output: results/dxp_smoke_<bb>.json | results/dxp_<bb>.json."""
import time
from collections import defaultdict
from lib12 import *

SMOKE_CELL = ('PC1/weekday/b1.0/s53', 'weekday')
SMOKE_WORLDS = 8


def method_name(key):
    v, _, b, s = key.split('/'); return f'{v}_{s}' if b == 'bNone' else f'{v}_b{float(b[1:]):g}_{s}'


def pc_editors(bb):
    r = read(V11DIR / f'results/train11_{bb}_PC.json'); return {k: v for k, v in r.items() if not k.startswith('_')}


def shard_step1(bb, d, method, path):
    out = {}
    for f in sorted((V11DIR / 'results/shards').glob(f'chain_{bb}_{d}_natural_{method}_{path}_from_start_*.jsonl')):
        for r in rows(f):
            if r['step'] == 1: out[r['world_id']] = (r['decoded_state'], r['text'])
    return out


@torch.no_grad()
def step1_readouts(bb, d, ed, op, split, idx, prb):
    ws = worlds5(d, split); st = S.states(d); C = {s: cache5(bb, d, split, s) for s in st}; x0 = [ws[i]['start_state'] for i in idx]
    h = torch.stack([C[s]['h'][i] for i, s in zip(idx, x0)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in zip(idx, x0)]).to(DEV)
    pos = slots(bb, d, split)[idx].to(DEV); ar = torch.arange(len(idx), device=DEV)
    h1 = ed[op](h, m).float(); z = h1[ar, pos].double()
    Cw = slot_matrix(bb, d, split)[idx].to(DEV); P = [(k, B.double().to(DEV)) for k, B in planes(bb, d)]
    eq = [st[i] for i in plane_dists(z, Cw, P).sum(-1).argmin(-1).tolist()]
    return dict(h1=h1, m=m, pos=pos, x0=x0, probe=prb(z), equal=eq)


@torch.no_grad()
def re_ratio(eng, bb, d, split, idx, x0, op, h1, pos, texts):
    """v11 DX d_re: per world the ratio, None when the decoded text has no single state-word token."""
    st = S.states(d); C = {s: cache5(bb, d, split, s) for s in st}; words = {S.word(d, s).lower() for s in st}
    he, _ = eng.encode(texts); out = []
    for a, (i, x, t) in enumerate(zip(idx, x0, texts)):
        ids = eng.tok(eng.wrap(t), add_special_tokens=not eng.chat)['input_ids']; hit = [q for q, tk in enumerate(ids) if eng.tok.decode([tk]).strip().lower() in words]
        if len(hit) != 1: out.append(None); continue
        y = S.advance(d, x, op); p = int(pos[a]); den = (C[y]['h'][i, p] - C[x]['h'][i, p]).float().norm()
        out.append(float((h1[a, p] - he[a, hit[0]].float()).norm().cpu() / den))
    return out


def D_share(readout, decoded):
    v = [r != dd for r, dd in zip(readout, decoded) if dd is not None]; return (float(np.mean(v)) if v else None), len(v)


def dxp_verdict(D):
    k = sum(1 for v in D.values() if v is not None and v >= .5); n = sum(1 for v in D.values() if v is not None)
    return dict(flagged=k, evaluable=n, verdict='H-dxp-flag' if k >= 16 else 'H-dxp-miss' if k <= 9 else 'mixed')


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv; t0 = time.time()
    if not smoke: assert lock_ok(), 'DXP --run only after the lock (rule 10)'
    eng = engine8(bb); eds = pc_editors(bb); probes = {}; recs = defaultdict(lambda: defaultdict(list))
    for key, r in eds.items():
        v, d, b, s = key.split('/')
        if smoke and (key, d) != SMOKE_CELL: continue
        split = 'dev' if smoke else 'confirm7'; ws = worlds5(d, split); idx = list(range(SMOKE_WORLDS if smoke else len(ws)))
        if d not in probes: probes[d] = probe(bb, d)
        ed = load_editor9(eng, V11DIR / r['path'])
        for op in ('plus', 'minus'):
            R = step1_readouts(bb, d, ed, op, split, idx, probes[d][1])
            if smoke:
                out = dec(eng, R['h1'], R['m']); texts = [o['text'] for o in out]
                dstate = [Ev_parse(o['text'], d, ws[i], S.advance(d, R['x0'][a], op)) for a, (i, o) in enumerate(zip(idx, out))]
            else:
                sh = shard_step1(bb, d, method_name(key), op); dstate = [sh[ws[i]['world_id']][0] for i in idx]; texts = [sh[ws[i]['world_id']][1] for i in idx]
            rr = re_ratio(eng, bb, d, split, idx, R['x0'], op, R['h1'], R['pos'], texts)
            cell = f'{bb}/{d}/{v}/{b}'
            recs[cell][op].append(dict(seed=s, probe=R['probe'], equal=R['equal'], decoded=dstate, re=rr))
        print('dxp', bb, key, 'worlds', len(idx), round(time.time() - t0), flush=True)
    cells = {}
    for cell, by in recs.items():
        o = dict(paths={}, seeds={})
        for op, L in by.items():
            pr = [a for x in L for a in x['probe']]; eq = [a for x in L for a in x['equal']]; dd = [a for x in L for a in x['decoded']]; rr = [a for x in L for a in x['re']]
            ok = [x for x in rr if x is not None]
            o['paths'][op] = dict(D_probe=D_share(pr, dd)[0], D_equal=D_share(eq, dd)[0], parsable=D_share(pr, dd)[1], records=len(dd), seeds=len(L),
                                  D_re=float(np.mean([x > .5 for x in ok])) if ok else None, re_excluded=1 - len(ok) / len(rr), re_ratio_median=float(np.median(ok)) if ok else None)
            for x in L:
                okx = [v for v in x['re'] if v is not None]
                o['seeds'].setdefault(x['seed'], {})[op] = dict(D_probe=D_share(x['probe'], x['decoded'])[0], D_equal=D_share(x['equal'], x['decoded'])[0],
                                                                D_re=float(np.mean([v > .5 for v in okx])) if okx else None)
        allre = [a for L in by.values() for x in L for a in x['re']]; exc = sum(a is None for a in allre) / len(allre)
        for k in ('probe', 'equal', 're'):
            per_seed = [np.mean([v[f'D_{k}'] for v in sd.values() if v[f'D_{k}'] is not None]) for sd in o['seeds'].values()
                        if any(v[f'D_{k}'] is not None for v in sd.values())]
            o[f'D_{k}'] = float(np.mean(per_seed)) if per_seed else None
        o['re_excluded'] = exc; o['re_evaluable'] = exc <= .10
        cells[cell] = dict(locked='/PConly/' not in cell, **o)
    res = dict(split='dev (smoke)' if smoke else 'confirm7', cells=cells, resources=eng.resources(), seconds=time.time() - t0)
    # the verdicts pool the 18 locked cells of both backbones (analyze12.py: BART 12, T5Gemma 6)
    dump(ROOT / (f'results/dxp_smoke_{bb}.json' if smoke else f'results/dxp_{bb}.json'), res)
    print('dxp done', json.dumps(res.get('verdicts', cells))[:600], flush=True)


def Ev_parse(text, d, w, gold):
    ps, _ = Ev.parse_state(text, d, None, gold=S.gold(w, gold)); return ps   # template 0 (v11 PC domains)


if __name__ == '__main__':
    main()
