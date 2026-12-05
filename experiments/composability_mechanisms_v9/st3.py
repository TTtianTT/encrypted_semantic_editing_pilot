"""v10 ST addition for the paper's round 7 (LEAD_ROUND7 B7 and 1.5 items 1-2; DEVIATIONS 19; CPU; existing data only; descriptive).
Table 2 of the paper (editors trained through the decoder) gave per (editor, backbone) the range of per-seed values. This script gives, for
every row, the pooled value over all (world, seed, cell, path) records, n, and a 95% interval: Clopper-Pearson when the pooled proportion
is exactly 0 or 1 (records treated as independent, so the interval is narrower than a cluster interval would be; labelled), otherwise the
world-cluster bootstrap of st.py (2000 replicates, seed 3101; worlds are clustered across seeds, cells and paths). It also keeps the
per-seed range (min, max over the per-(seed, cell, path) rates) and the seed medians, so that the macros of both statistics exist.
Rows and records (as paper/scripts/v10_tables.py instr()):
- v9 editors (C1 = v9 S, new seeds 45-49; LoReFT-C1 = B2; full-rank, MLP = B3): plus path only (v9 ran the one-way chains on plus);
  shards composability_mechanisms_v8/results/shards, D from the locked sim9_<bb>_confirm readout;
- v10 editors (CV = CVc1 and CVslot, CV-best, TFcyc, TFinv, TFcycU admitted seeds only, ORD-C1): plus and minus paths; shards
  results/shards, D from sim10_<bb>_confirm; ORD-C1 chains have 6 steps (R_6 in the R_2N column).
D: per world, 1 if the step-1 readout differs from the parsed step-1 decoded state; worlds with an unparsable step-1 decode are excluded
(n of D counts only the parsable ones). Output: results/st3.json."""
import gzip
from collections import defaultdict
from scipy.stats import beta
import lcore
from symutil import *

V9 = EXP / 'composability_mechanisms_v8'
DOM = ('weekday', 'month')
N_ = {'weekday': 7, 'month': 12, 'ord': 12}


def shard_tab(rdir, bb, d, name, path):
    by = defaultdict(dict)
    for f in sorted((rdir / 'results/shards').glob(f'chain_{bb}_{d}_natural_{name}_{path}_from_start_*.jsonl')):
        for r in rows(f): by[r['world_id']][r['step']] = r
    return by


def sims(rdir, tag, bb):
    with gzip.open(rdir / f'results/{tag}_{bb}_confirm.json.gz', 'rt') as g: return json.load(g)


def cp(k, n):
    lo = 0.0 if k == 0 else float(beta.ppf(.025, k, n - k + 1)); hi = 1.0 if k == n else float(beta.ppf(.975, k + 1, n - k)); return [lo, hi]


def pooled(recs):
    """recs: list of (world_id, value in {0, 1}, unit key). Pooled value, n, interval, per-unit rates."""
    if not recs: return None
    wid = [r[0] for r in recs]; val = np.array([float(r[1]) for r in recs]); k, n = int(val.sum()), len(val)
    unit = defaultdict(list)
    for w, v, u in recs: unit[u].append(v)
    rates = [float(np.mean(v)) for v in unit.values()]
    if k in (0, n): ci, how = cp(k, n), 'Clopper-Pearson (records)'
    else:
        _, rm = lcore.cluster_boot(wid, val[:, None]); ci, how = np.quantile(rm[:, 0], [.025, .975]).tolist(), 'world-cluster bootstrap'
    return dict(value=k / n, k=k, n=n, worlds=len(set(wid)), ci95=ci, interval=how, unit_min=min(rates), unit_max=max(rates),
                unit_median=float(np.median(rates)), units=len(rates))


def collect(rdir, sim, unit, bb, d, name, paths, k2n):
    out = {m: [] for m in ('R1', 'R2', 'R2N', 'D')}
    for p in paths:
        by = shard_tab(rdir, bb, d, name, p)
        if not by: continue
        sm = sim.get(f'{unit}/{d}/{name}/{p}'); ix = {w: i for i, w in enumerate(sm['world_ids'])} if sm else {}
        key = (d, name, p)
        for w, st in by.items():
            for m, t in (('R1', 1), ('R2', 2), ('R2N', k2n)): out[m].append((w, st[t]['trajectory_success'], key))
            if sm and st[1]['decoded_state'] is not None: out['D'].append((w, sm['argmax'][ix[w]][0] != st[1]['decoded_state'], key))
    return out


def main():
    require_slurm(); p9 = read(V9 / 'results/predictions.json')['B']; p10 = read(ROOT / 'results/predictions.json'); res = {}
    for bb in ('bart', 't5'):
        s9, s10 = sims(V9, 'sim9', bb), sims(ROOT, 'sim10', bb)
        def v9row(unit, stem, seeds_of):
            acc = {m: [] for m in ('R1', 'R2', 'R2N', 'D')}; cells = 0
            for d in DOM:
                if d not in p9[bb]: continue
                ss = seeds_of(p9[bb][d])
                if not ss: continue
                cells += 1
                for s in ss:
                    for m, v in collect(V9, s9, unit, bb, d, f'{stem}_{s}', ('plus',), 2 * N_[d]).items(): acc[m] += v
            return acc, cells
        def v10row(unitkey, pick, simunit):
            acc = {m: [] for m in ('R1', 'R2', 'R2N', 'D')}; cells = set()
            for key, rec in p10[unitkey].items():
                if not key.startswith(bb + '/') or not pick(key): continue
                d, v = key.split('/')[1], key.split('/')[2]
                for s, x in rec['seeds'].items():
                    if unitkey == 'TF' and not x['admitted']: continue
                    cells.add(key)
                    for m, vv in collect(ROOT, s10, simunit, bb, d, f'{v}_{s}', ('plus', 'minus'), 2 * N_[d]).items(): acc[m] += vv
            return acc, len(cells)
        def ordrow():
            acc = {m: [] for m in ('R1', 'R2', 'R2N', 'D')}
            for s, x in p10['ORD'][bb]['ORDC1']['seeds'].items():
                if not x['admitted']: continue
                for m, vv in collect(ROOT, s10, 'ORD', bb, 'ord', f'ORDC1_{s}', ('plus', 'minus'), 6).items(): acc[m] += vv
            return acc, 1
        spec = {'C1': lambda: v9row('S', 'C1', lambda c: [s for s in c.get('S', {}).get('C1', {}).get('seeds', {})]),
                'CV': lambda: v10row('CV', lambda k: not k.endswith('CVst'), 'CV'),
                'CVbest': lambda: v10row('CVbest', lambda k: True, 'CVbest'),
                'LoReFTC1': lambda: v9row('B2', 'LoReFTC1', lambda c: list(c['B2']['LoReFTC1']['seeds'])),
                'FullC1': lambda: v9row('B3', 'FullC1', lambda c: list(c['B3']['seeds']['FullC1'])),
                'MLPC1': lambda: v9row('B3', 'MLPC1', lambda c: list(c['B3']['seeds']['MLPC1'])),
                'TFcyc': lambda: v10row('TF', lambda k: k.endswith('/TFcyc'), 'TF'),
                'TFinv': lambda: v10row('TF', lambda k: k.endswith('/TFinv'), 'TF'),
                'TFcycU': lambda: v10row('TF', lambda k: k.endswith('/TFcycU'), 'TF'),
                'ORDC1': ordrow}
        for name, fn in spec.items():
            acc, cells = fn(); res[f'{bb}/{name}'] = dict(cells=cells, **{m: pooled(v) for m, v in acc.items()})
            r = res[f'{bb}/{name}']; print('st3', bb, name, cells, {m: r[m] and (round(r[m]['value'], 3), r[m]['n'], [round(x, 3) for x in r[m]['ci95']]) for m in ('R1', 'R2', 'R2N', 'D')}, flush=True)
    dump(ROOT / 'results/st3.json', dict(note=__doc__.split('\n')[0], rows=res))


if __name__ == '__main__':
    main()
