"""v11 world-cluster bootstrap intervals for Table 12 of the paper (CPU; LEAD_ROUND8 B25c; descriptive, after the lock; design rule 9).
Reads the per-world chain records that the locked analysis used (results/shards for PC, TFbeta, FA, ORD and DR; results/cons_shards;
results/ds_shards; all local, not in git) and writes results/boot11.json: for every cell and locked measure the pooled proportion over
all (seed, world) records, the number of records and worlds, and, when the pooled value lies strictly between 0 and 1, the 95%
percentile interval of a world-cluster bootstrap (worlds resampled with replacement, a resampled world brings all its seeds' records;
2000 resamples; one index matrix drawn with seed 3101 and shared by every cell of the same world count). Measures:
- PC (PC1, PC-U4; admitted seeds): R_2 and one-way R_2N on the plus and minus paths, D (mean of the plus-path and minus-path D);
- TFbeta (judged betas, admitted seeds): one-way R_2N plus / minus, D;
- FA and ORD x T5Gemma (one closed-form operator per cell): one-way R_2N plus / minus at every rank and variant;
- CONS (every family, seeds pooled): R_het(2), R_het(3), R_het(24) of the alternating chain;
- DS (every editor, path and decoding strategy): R_2 for C1, one-way R_2N otherwise;
- DR (every seed pooled, per backbone): R_2 and one-way R_2N plus / minus.
D of a world: its step-1 decode is parsable and the locked readout (vote model 'full') differs from the decoded state.
Usage: srun -p defq python boot11.py (require_slurm)."""
import gzip
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
from symutil import require_slurm, ROOT

B, SEED = 2000, 3101
SH, CSH, DSH = ROOT / 'results/shards', ROOT / 'results/cons_shards', ROOT / 'results/ds_shards'
_IDX = {}


def idx(W):
    if W not in _IDX: _IDX[W] = np.random.default_rng(SEED).integers(0, W, size=(B, W))
    return _IDX[W]


def chain(bb, d, method, path):
    by = defaultdict(dict)
    for f in sorted(SH.glob(f'chain_{bb}_{d}_natural_{method}_{path}_from_start_*.jsonl')):
        for line in open(f):
            r = json.loads(line); by[r['world_id']][r['step']] = r
    return by


def gz(f):
    by = defaultdict(dict)
    with gzip.open(f, 'rt') as fh:
        for line in fh:
            if line.strip(): r = json.loads(line); by[r['world_id']][r['step']] = r
    return by


def traj(by, k):
    """world -> trajectory_success at step k (k = -1: the last step)."""
    return {w: float(st[max(st) if k == -1 else k]['trajectory_success']) for w, st in by.items()}


def dvals(by):
    out = {}
    for w, st in by.items():
        r = st[1]; out[w] = np.nan if r['decoded_state'] is None else float(r['argmax_full'] != r['decoded_state'])
    return out


def stat(seed_maps):
    """seed_maps: list of {world: value} (one per seed). Returns (sums, counts) per world, worlds sorted."""
    ws = sorted(set().union(*[m.keys() for m in seed_maps])); V = np.array([[m.get(w, np.nan) for m in seed_maps] for w in ws])
    return np.nansum(V, 1), np.sum(~np.isnan(V), 1)


def measure(seed_maps, parts=None):
    """Pooled proportion and world-cluster bootstrap interval. parts: list of seed_maps lists whose pooled values are averaged (D)."""
    groups = parts or [seed_maps]; sc = [stat(g) for g in groups]; W = len(sc[0][0]); assert all(len(s) == W for s, _ in sc)
    val = float(np.mean([s.sum() / c.sum() for s, c in sc])); rec = int(sum(c.sum() for _, c in sc))
    o = dict(value=val, records=rec, worlds=W, seeds=len(groups[0]))
    if 0 < val < 1:
        I = idx(W); bs = np.mean([s[I].sum(1) / np.maximum(c[I].sum(1), 1) for s, c in sc], 0)
        o['ci95'] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    return o


def main():
    require_slurm(); p = json.loads((ROOT / 'results/predictions.json').read_text()); out = {}
    for k, c in p['PC']['cells'].items():
        bb, d, br, b = k.split('/')
        if br == 'PConly': continue
        nm = [f'{br}_b{float(b[1:]):g}_{s}' for s, x in c['seeds'].items() if x['admitted']]
        ch = {path: [chain(bb, d, n, path) for n in nm] for path in ('plus', 'minus')}
        out[f'PC/{k}'] = {f'R2_{x}': measure([traj(m, 2) for m in ch[x]]) for x in ('plus', 'minus')} | \
                         {f'R2N_{x}': measure([traj(m, -1) for m in ch[x]]) for x in ('plus', 'minus')} | \
                         dict(D=measure(None, parts=[[dvals(m) for m in ch[x]] for x in ('plus', 'minus')]))
    for k, e in p['TFB'].items():
        bb, d, obj = k.split('/')
        for b, bd in e['betas'].items():
            if not bd['judged']: continue
            nm = [f'{obj}_b{float(b):g}_{s}' for s, x in bd['seeds'].items() if x['admitted']]
            ch = {path: [chain(bb, d, n, path) for n in nm] for path in ('plus', 'minus')}
            out[f'TFB/{k}/b{b}'] = {f'R2N_{x}': measure([traj(m, -1) for m in ch[x]]) for x in ('plus', 'minus')} | \
                                   dict(D=measure(None, parts=[[dvals(m) for m in ch[x]] for x in ('plus', 'minus')]))
    for k, e in p['FA']['combos'].items():
        bb, d = k.split('/')
        for v in e['R2N']:
            out[f'FA/{k}/{v}'] = {f'R2N_{x}': measure([traj(chain(bb, d, v, x), -1)]) for x in ('plus', 'minus')}
    for v in p['FA']['ORD_t5_descriptive']:
        out[f'FA/t5/ord/{v}'] = {f'R2N_{x}': measure([traj(chain('t5', 'ord', f'ORD_{v}', x), -1)]) for x in ('plus', 'minus')}
    for bb, r in p['CONS'].items():
        for fam, e in r['families'].items():
            fs = [CSH / f'{bb}_{fam}_{s}_alt24.jsonl.gz' for s in e['seeds']]; ms = [gz(f) for f in fs]
            out[f'CONS/{bb}/{fam}'] = {f'Rhet{t}': measure([traj(m, t) for m in ms]) for t in (2, 3, 24)}
    for k in p['DS']['chains']:
        bb, d, ed, strat, path = k.split('/'); m = gz(DSH / f'{bb}_{d}_{ed}_{strat}_{path}.jsonl.gz')
        out[f'DS/{k}'] = {'R2' if ed.startswith('C1') else 'R2N': measure([traj(m, 2 if ed.startswith('C1') else -1)])}
    for bb in ('bart', 't5'):
        r = json.loads((ROOT / f'results/dr_{bb}.json').read_text()); nm = [f'DR_{s}' for s in r['seeds']]
        ch = {path: [chain(bb, 'month', n, path) for n in nm] for path in ('plus', 'minus')}
        out[f'DR/{bb}/month'] = {f'R2_{x}': measure([traj(m, 2) for m in ch[x]]) for x in ('plus', 'minus')} | \
                                {f'R2N_{x}': measure([traj(m, -1) for m in ch[x]]) for x in ('plus', 'minus')}
    res = dict(resamples=B, seed=SEED, method='world-cluster percentile bootstrap; seeds pooled; one index matrix per world count', cells=out)
    (ROOT / 'results/boot11.json').write_text(json.dumps(res, indent=1))
    n = sum(len(v) for v in out.values()); k = sum('ci95' in m for v in out.values() for m in v.values())
    print('boot11 cells', len(out), 'measures', n, 'with interval', k, flush=True)


if __name__ == '__main__':
    main()
