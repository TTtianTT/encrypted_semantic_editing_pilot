"""v14 analysis (CPU, after the runs): reads results/{g14_0,wl2,au,aut,lc2a,lc2b,dre,sm}_<bb>.json and the shards; no GPU, no decoding.
- locked verdicts: G14-0; WL2-ws per backbone (from wl2_<bb>.json); AU per cell (au_<bb>.json); LC2 (a) over its 79 units (H-alt4N-holds
  if >= 72 units R_4N >= 0.90, H-alt4N-fails if < 56, else mixed); LC2 (b) S-RRR over its 16 units (H-exact-holds if all R_10N >= 0.90,
  H-exact-fails if >= 3 below, else mixed); each against the lead's expectation (protocol.json): as expected / against / none;
- intervals (rule 9 / 11): per editor and path, the decoded R_2N (AU also R_4N) with n = distinct worlds; 0 or 1: Clopper-Pearson; else
  world bootstrap (2000, seed 3101) over the per-world outcomes (chains are one per world on confirm5);
- AU-train against confirm5 (alternating R_2N per editor) and SIM-vs-DEC (simulated against decoded R_2N, per-world agreement);
- GPU hours of the v14 jobs (sacct is read by the caller; here only the seconds recorded in the result files).
Output: results/analysis14.json."""
from scipy.stats import beta as _beta
from lib14 import *
import ws13_chains as WC

BB = ('bart', 't5')


def cp(k, n): return (0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k)))


def interval(x):
    x = [bool(v) for v in x]; n = len(x); k = sum(x)
    if k in (0, n): lo, hi = cp(k, n); return dict(value=k / n, n=n, ci95=[lo, hi], interval='Clopper-Pearson')
    b = boot_mean([float(v) for v in x]); return dict(value=k / n, n=n, ci95=b['ci95'], interval='world bootstrap 2000, seed 3101')


def per_world(bb, d, method, path, n, T):
    by = defaultdict(dict)
    for f in files('chain', bb, d, 'natural', method, path, n):
        for r in rows(f): by[r['world_id']][r['step']] = r['trajectory_success']
    return [v[T] for v in by.values()]


FAMNAME = {'closed-form RRR-16': 'base operator (RRR-32 on T5Gemma hour)', 'closed-form S-RRR (N-1)': 'S-RRR (N-1)'}   # PLAN v14 section 6 item 3


def aut_interval(f):
    """AU-train alternating R_2N with a world-clustered bootstrap (2000, seed 3101; DEVIATIONS 7, PLAN v14 section 6 item 2): chains grouped by world."""
    import gzip
    by = defaultdict(dict)
    with gzip.open(f, 'rt') as g:
        for line in g:
            if line.strip(): r = json.loads(line); by[r['key']][r['step']] = (r['world_id'], r['trajectory_success'])
    T = max(max(v) for v in by.values()); W = defaultdict(list)
    for v in by.values(): W[v[T][0]].append(float(v[T][1]))
    ws = sorted(W); x = np.array([sum(W[w]) for w in ws]); c = np.array([len(W[w]) for w in ws]); idx = boot_idx(len(ws))
    b = x[idx].sum(1) / c[idx].sum(1); k = int(x.sum()); n = int(c.sum())
    return dict(value=k / n, chains=n, distinct_worlds=len(ws), ci95=np.quantile(b, [.025, .975]).tolist(), interval='world-clustered bootstrap 2000, seed 3101')


def judge(verdict, expected):
    if expected in (None, 'none'): return 'none'
    return 'as expected' if verdict == expected else 'against'


def main():
    require_slurm(); P = read(ROOT / 'protocol.json'); E = P['expectations_of_the_lead']; out = dict(verdicts={}, intervals={}, aut={}, sim_vs_dec={}, seconds={})
    out['G14_0'] = {bb: read(ROOT / f'results/g14_0_{bb}.json') for bb in BB}; out['G14_0_retest_t5_hour'] = read(ROOT / 'results/g14_0b_t5.json')   # DEVIATIONS 9
    for bb in BB:
        f = ROOT / f'results/wl2_{bb}.json'
        if f.exists():
            w = read(f); v = w['verdict_ws']['verdict']; out['verdicts'][f'WL2-ws/{bb}/month'] = dict(verdict=v, expected=E[f'WL2-ws/{bb}/month'], judged=judge(v, E[f'WL2-ws/{bb}/month']), **w['verdict_ws'])
            for k, c in w['editors'].items():
                out['intervals'][f'wl2/{bb}/{k}'] = {p: interval(per_world(bb, 'month', k, p, 160, 24)) for p in ('plus', 'minus', 'alt')}
                out['sim_vs_dec'][f'{bb}/{k}'] = c['sim_vs_dec']
            out['sim_vs_dec'][f'{bb}/RRR16ref_month'] = w['rrr16']['sim_vs_dec']; out['seconds'][f'wl2_{bb}'] = sum(c['seconds'] for c in w['editors'].values())
        f = ROOT / f'results/au_{bb}.json'
        if f.exists():
            a = read(f); cell = 'AU/bart/hour' if bb == 'bart' else 'AU/t5/month'; v = a['verdict']['verdict']
            out['verdicts'][cell] = dict(verdict=v, expected=E[cell], judged=judge(v, E[cell]), **a['verdict'])
            for k, c in a['editors'].items():
                d = c['domain']; N = len(S.states(d))
                out['intervals'][f'au/{bb}/{k}'] = {f'{p}_{t}': interval(per_world(bb, d, k, p, 160, T)) for p in ('plus', 'minus', 'alt') for t, T in (('2N', 2 * N), ('4N', 4 * N))}
                out['sim_vs_dec'][f'{bb}/{k}'] = c['sim_vs_dec']
            out['au_reference_v13_alt'] = out.get('au_reference_v13_alt', {}) | {bb: a['reference_alt_v13']}; out['seconds'][f'au_{bb}'] = sum(c['seconds'] for c in a['editors'].values())
        f = ROOT / f'results/aut_{bb}.json'
        if f.exists():
            t = read(f); a = read(ROOT / f'results/au_{bb}.json')['editors'] if (ROOT / f'results/au_{bb}.json').exists() else {}
            out['aut'][bb] = dict(chains=len(t['chains']), distinct_worlds=t['distinct_worlds'],
                                  editors={k: dict(kind=e['kind'], train_alt_R2N=e['R2N_alt'], train_alt_ci=aut_interval(ROOT / f'results/shards/aut/{bb}_{k}.jsonl.gz'), train_alt_R2N_latent=e['R2N_alt_latent'], first_fail=e['first_fail'],
                                                   confirm5_alt_R2N=a[k]['chains']['alt']['R2N'] if k in a else None) for k, e in t['editors'].items()})
    U = {}
    for bb in BB:
        f = ROOT / f'results/lc2a_{bb}.json'
        if f.exists(): U.update({k: v for k, v in read(f)['units'].items()})
    if U:
        ok = sum(1 for v in U.values() if v['R_4N'] >= .90); n = len(U); v = 'H-alt4N-holds' if ok >= 72 else 'H-alt4N-fails' if ok < 56 else 'mixed'
        if n < 79: v = f'incomplete ({n} of 79 units)'
        out['verdicts']['LC2a'] = dict(verdict=v, expected=E['LC2a'], judged=judge(v, E['LC2a']), units=n, R4N_ge_090=ok,
                                       by_family={FAMNAME.get(fam, fam): dict(units=sum(1 for x in U.values() if x['family'] == fam), ok=sum(1 for x in U.values() if x['family'] == fam and x['R_4N'] >= .90))
                                                  for fam in sorted({x['family'] for x in U.values()})},
                                       below=sorted([(k, round(x['R_4N'], 4)) for k, x in U.items() if x['R_4N'] < .90], key=lambda z: z[1]),
                                       check_mismatches=sum((x['per_world_check'] or {}).get('mismatches', 0) or 0 for x in U.values()))
    B = {}
    for bb in BB:
        f = ROOT / f'results/lc2b_{bb}.json'
        if f.exists(): B.update({k: v for k, v in read(f)['units'].items()})
    if B:
        L = {k: v for k, v in B.items() if v['locked']}; bad = sum(1 for v in L.values() if v['R_10N'] < .90)
        v = 'H-exact-holds' if len(L) == 16 and bad == 0 else 'H-exact-fails' if bad >= 3 else 'mixed' if len(L) == 16 else f'incomplete ({len(L)} of 16)'
        out['verdicts']['LC2b S-RRR'] = dict(verdict=v, expected=E['LC2b S-RRR'], judged=judge(v, E['LC2b S-RRR']), units=len(L), below_090=bad,
                                             R_10N={k: x['R_10N'] for k, x in L.items()})
        out['lc2b_descriptive'] = {k: dict(family=FAMNAME.get(x['family'], x['family']), R_2N=x['R_2N'], R_4N=x['R_4N'], R_10N=x['R_10N'], v13_R4N=x['v13_R4N'], first_fail=x['curves']['first_fail'],
                                           dist_median_chords_at=[x['curves']['dist_median_chords'][i] for i in (0, 2 * x['N'] - 1, 4 * x['N'] - 1, 10 * x['N'] - 1)],
                                           check=x['per_world_check'] and {q: x['per_world_check'].get(q) for q in ('source', 'steps', 'mismatches')}) for k, x in B.items()}
    out['count'] = dict(Counter(v['judged'] for v in out['verdicts'].values()))
    for bb in BB:
        for k in ('dre', 'sm'):
            f = ROOT / f'results/{k}_{bb}.json'
            if f.exists(): out[f'{k}_{bb}_seconds'] = read(f)['seconds']
    dump(ROOT / 'results/analysis14.json', out)
    print(json.dumps(dict(verdicts={k: {q: v[q] for q in ('verdict', 'expected', 'judged')} for k, v in out['verdicts'].items()}, count=out['count']), indent=1), flush=True)


if __name__ == '__main__':
    main()
