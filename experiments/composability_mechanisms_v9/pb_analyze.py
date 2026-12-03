"""v10 PB analysis (CPU, after the lock; PLAN v10 section 3, PB; a preregistered estimate, no directional verdict).
Per population (main / P_main and main / CE per backbone; nat per backbone; g9b), every (world, cell) of the confirmation split, 2N steps:
observed = the decoded trajectory success at 2N in the original round's shards; predictors:
 1 naive    : the decoded step-1 success (original shards);
 2 majority : the cell's majority observed outcome (uses the outcomes; reference, exploratory);
 3 dev      : the cell's dev chain rate >= 0.5 (binary), and the expected agreement r * obs + (1 - r) * (1 - obs) with r the dev rate;
 4 probe    : the linear state probe equals the gold state at every step (pb gz);
 5 nn_full  : the full-sequence nearest clean encoding equals the gold state at every step (pb gz);
 6 equal    : the equal-weight harmonic readout equals the gold state at every step (pb gz);
 7 main     : the locked-weight readout of the original round (v5 simulate 'full'; v8 simulate8 argmax).
Metrics: agreement with the observed outcome; precision and recall of the success class and of the failure class; the paired difference
(predictor - main) of per-(world, cell) agreement; all with the 95% world-cluster bootstrap (lcore.cluster_boot, 2000 replicates).
Also: cells and chains per population. Output: results/pb_analysis.json."""
import gzip
from collections import defaultdict
import lcore
from symutil import *

V5, V8 = EXP / 'composability_mechanisms_v4', EXP / 'composability_mechanisms_v7'
PRED = ('naive', 'majority', 'dev', 'dev_expected', 'probe', 'nn_full', 'equal', 'main')


def shards(D, bb, d, method, path):
    by = defaultdict(dict)
    for f in sorted((D / 'results/shards').glob(f'chain_{bb}_{d}_natural_{method}_{path}_from_start_*.jsonl')):
        for r in rows(f): by[r['world_id']][r['step']] = r
    return by


def allok(rd, gold):
    return all(a == g for a, g in zip(rd, gold))


def metrics(recs):
    if not recs: return None
    wid = [r['w'] for r in recs]; obs = np.array([r['obs'] for r in recs], float); out = dict(records=len(recs), worlds=len(set(wid)), cells=len({r['cell'] for r in recs}))
    agree = {}
    for p in PRED:
        if p == 'dev_expected': agree[p] = np.array([r['dev_rate'] * o + (1 - r['dev_rate']) * (1 - o) for r, o in zip(recs, obs)])
        else: agree[p] = np.array([float(r[p] == bool(o)) for r, o in zip(recs, obs)])
    est, rm = lcore.cluster_boot(wid, np.stack([agree[p] for p in PRED], 1)); q = lambda v: np.quantile(v, [.025, .975]).tolist()
    for j, p in enumerate(PRED):
        o = dict(agreement=float(est[j]), ci95=q(rm[:, j]))
        if p != 'dev_expected':
            pr = np.array([float(r[p]) for r in recs])
            for cls, a, b in (('success', pr, obs), ('failure', 1 - pr, 1 - obs)):
                tp = float((a * b).sum()); o[f'precision_{cls}'] = tp / a.sum() if a.sum() else None; o[f'recall_{cls}'] = tp / b.sum() if b.sum() else None
        if p != 'main':
            dd = rm[:, j] - rm[:, PRED.index('main')]; o['minus_main'] = dict(diff=float(est[j] - est[PRED.index('main')]), ci95=q(dd))
        out[p] = o
    return out


def build(pop, bb, pb, simmain, D, keyfmt):
    import sym5_semantics as S; recs = defaultdict(list)
    for key, c in pb.items():
        parts = key.split('/'); path = parts[-1]; d = c['domain']; method = c['method']; N = len(S.states(d))
        sh = shards(D, bb if pop != 'g9b' else 't5_9b', d, method, path); sm = simmain.get(keyfmt(key, d, method, path))
        if not sh or sm is None: continue
        ix = {w: i for i, w in enumerate(sm['world_ids'])}; main_rd = sm['argmax']['full'] if isinstance(sm['argmax'], dict) else sm['argmax']
        maj = float(np.mean([st[2 * N]['trajectory_success'] for st in sh.values()])) >= .5; r_dev = c['dev_R'][-1]
        grp = c['family'] if pop == 'main' else ('ref' if c['family'] == 'ref' else 'all')
        for i, w in enumerate(c['world_ids']):
            st = sh.get(w)
            if not st or 2 * N not in st: continue
            g = c['states'][i]
            recs[grp].append(dict(w=w, cell=key, obs=bool(st[2 * N]['trajectory_success']), naive=bool(st[1]['success']), majority=maj, dev=r_dev >= .5, dev_rate=r_dev,
                                  probe=allok(c['probe'][i], g), nn_full=allok(c['nn_full'][i], g), equal=allok(c['equal'][i], g), main=allok(main_rd[ix[w]], g)))
    return recs


def main():
    require_slurm(); assert (ROOT / 'protocol.json').exists() and read(ROOT / 'protocol.json').get('locked'); out = {}
    for pop, bb in (('main', 'bart'), ('main', 't5'), ('nat', 'bart'), ('nat', 't5'), ('g9b', 't5_9b')):
        f = ROOT / f'results/pb_{pop}_{bb}.json.gz'
        if not f.exists(): continue
        with gzip.open(f, 'rt') as g: pb = json.load(g)
        if pop == 'main':
            with gzip.open(V5 / f'results/simulate_{bb}.json.gz', 'rt') as g: sm = json.load(g)
            recs = build(pop, bb, pb, sm, V5, lambda key, d, m, p: key)
        else:
            tag = f'N_{bb}' if pop == 'nat' else 'G_t5_9b'
            with gzip.open(V8 / f'results/simulate8_{tag}.json.gz', 'rt') as g: sm = json.load(g)
            recs = build(pop, bb, pb, sm, V8, lambda key, d, m, p: f'{d}/{m}/{p}')
        out[f'{pop}/{bb}'] = {grp: metrics(r) for grp, r in recs.items()}
        print('pb_analyze', pop, bb, {grp: (len(r), round(out[f'{pop}/{bb}'][grp]['main']['agreement'], 3)) for grp, r in recs.items()}, flush=True)
    dump(ROOT / 'results/pb_analysis.json', out)


if __name__ == '__main__':
    main()
