"""v13 analysis (CPU; after the runs): results/predictions.json with one entry per locked test (verdict, raw values, the lead's
expectation and the three-way class of v12 analyze12.cls: as expected / against expectation / no expectation; a 'mixed' verdict against a
written expectation counts as against expectation), the gate, and the descriptive units (RC, WSC-ref, ALT, LC per family).
Locked tests (protocol.json THRESHOLDS): WS per (objective, domain, backbone) (WSC: WS-C3U4 month; WSP: WS-PCU4 month; WSD: WS-C1 and
WS-C3U4 weekday); WSS (one test over both backbones); LC (one test over all 199 units). Expectations: WSC stay, WSP leave, WSD WS-C1 leave,
WSD WS-C3U4 stay, WSS none, LC H-2N-holds.
Rules 9 and 11: every proportion with n; a proportion of 0 or 1 gets the exact Clopper-Pearson interval with n = distinct worlds, any
other a world-cluster percentile bootstrap (2000 resamples, seed 3101) over the per-world records (shards)."""
import gzip
from collections import Counter, defaultdict
from scipy.stats import beta as _beta
from lib13 import *

EXPECT = {('WS-C3U4', 'month'): 'H-ws-stay', ('WS-PCU4', 'month'): 'H-ws-leave', ('WS-C1', 'weekday'): 'H-ws-leave', ('WS-C3U4', 'weekday'): 'H-ws-stay'}
UNIT = {('WS-C3U4', 'month'): 'WSC', ('WS-PCU4', 'month'): 'WSP', ('WS-C1', 'weekday'): 'WSD', ('WS-C3U4', 'weekday'): 'WSD'}


def cls(verdict, expected):                       # v12 analyze12.cls, verbatim
    if expected is None: return 'no expectation'
    return 'as expected' if verdict == expected else 'against expectation'


def ci(x):
    x = np.asarray(x, dtype=float); n = len(x); v = float(x.mean()); k = int(round(v * n))
    if k in (0, n): return dict(value=v, n=n, ci95=[0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k))], interval='Clopper-Pearson')
    I = np.random.default_rng(3101).integers(0, n, size=(2000, n)); b = x[I].mean(1)
    return dict(value=v, n=n, ci95=[float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))], interval='world bootstrap')


def ws_world(bb, d, method, path):
    T = 2 * len(S.states(d)); n = len(worlds5(d, WS13_SPLIT))
    return [r['trajectory_success'] for f in files('chain', bb, d, 'natural', method, path, n) for r in rows(f) if r['step'] == T]


def main():
    require_slurm(); P = dict(tests={}, gate={bb: read(ROOT / f'results/g13_0_{bb}.json') for bb in ('bart', 't5')}, descriptive={})
    # WS
    for bb in ('bart', 't5'):
        o = read(ROOT / f'results/ws13_{bb}.json')
        for (obj, d), exp in EXPECT.items():
            v = o['verdicts'][f'{obj}/{d}']; eds = {k: c for k, c in o['editors'].items() if c['objective'] == obj and c['domain'] == d}
            seeds = {k: {p: dict(**ci(ws_world(bb, d, k, p)), R1=c['chains'][p]['R1']) for p in ('plus', 'minus', 'alt')} | dict(admitted=c['admitted'], D=c['chains']['D'],
                     in_plane=c['wl']['slot_in_plane']) for k, c in eds.items()}
            P['tests'][f'WS/{UNIT[obj, d]}/{obj}/{d}/{bb}'] = dict(verdict=v['verdict'], detail=v, expected=exp, cls=cls(v['verdict'], exp), seeds=seeds)
        P['descriptive'][f'WS/RRR16ref/{bb}'] = {d: {p: ci(ws_world(bb, d, 'RRR16ref', p)) for p in ('plus', 'minus', 'alt')} | dict(wl=r['wl']) for d, r in o['rrr16'].items()}
        P['descriptive'][f'WS/comparison/{bb}'] = o['comparison']
    # WSS
    w = read(ROOT / 'results/wss.json'); P['tests']['WSS'] = dict(verdict=w['test']['verdict'], detail=w['test'], expected=None, cls=cls(w['test']['verdict'], None),
                                                                 pairs=w['pairs'], alt={f'{bb}/{m}': c['paths']['alt'] for bb, B in w['backbones'].items() for m, c in B.items()})
    # LC
    U = {}; pop = {LC_name(u): u for u in read(ROOT / 'results/lc_population.json')['units'] if u['include']}
    for bb in ('bart', 't5'):
        f = ROOT / f'results/lc_{bb}.json'
        if f.exists(): U.update(read(f)['units'])
    done = len(U); ok = sum(1 for u in U.values() if u['R_T'] >= .90); share = ok / done if done else None
    v = 'not evaluable' if done < len(pop) else 'H-2N-holds' if share >= .90 else 'H-2N-fails' if share < .70 else 'mixed'
    fam = defaultdict(list)
    for k, u in U.items(): p = pop[k]; fam[f"{u['family']}/{p['backbone']}/{u['domain']}/{u['path']}"].append(u['R_T'])
    low = {k: dict(R_4N=u['R_T'], R2N_redecoded=u['R2N_redecoded'], stored_R2N=u['stored_R2N'], first_fail=dict(Counter(u['first_fail_steps'])), n=u['n'], latent_R_4N=u['latent_R_T'])
           for k, u in U.items() if u['R_T'] < .90}
    mism = {k: u['per_world_check'] for k, u in U.items() if u['per_world_check'] and u['per_world_check']['mismatches']}
    P['tests']['LC'] = dict(verdict=v, expected='H-2N-holds', cls=cls(v, 'H-2N-holds'), units=done, population=len(pop), units_R4N_ge_090=ok, share=share,
                            by_family={k: dict(units=len(x), min=min(x), mean=float(np.mean(x)), ge_090=sum(y >= .90 for y in x)) for k, x in sorted(fam.items())},
                            below_090=low, per_world_mismatch_units=mism, latent_R4N_ge_090=sum(1 for u in U.values() if u['latent_R_T'] >= .90))
    # descriptive: RC, WSC-ref, ALT
    for bb in ('bart', 't5'):
        f = ROOT / f'results/rc_{bb}.json'
        if f.exists(): r = read(f); P['descriptive'][f'RC/{bb}'] = dict(clean=r['clean'], reencode=r['reencode'])
    if (ROOT / 'results/wscref.json').exists(): P['descriptive']['WSC-ref'] = read(ROOT / 'results/wscref.json')
    A = {}
    for bb in ('bart', 't5'):
        f = ROOT / f'results/alt_{bb}.json'
        if f.exists(): A.update(read(f)['cells'])
    g = defaultdict(list)
    for k, c in A.items(): g[f"{c['family_tag']}/{c['backbone']}/{c['domain']}"].append(c['R2N_alt'])
    P['descriptive']['ALT'] = dict(cells=len(A), population=89, reused=sum(c['source'] == 'reused' for c in A.values()), decoded=sum(c['source'] == 'decoded' for c in A.values()),
                                   ge_090=sum(c['R2N_alt'] >= .90 for c in A.values()),
                                   by_family_backbone_domain={k: dict(cells=len(x), min=min(x), median=float(np.median(x)), max=max(x), ge_090=sum(y >= .90 for y in x)) for k, x in sorted(g.items())},
                                   below_090={k: dict(R2N_alt=c['R2N_alt'], n=c['n'], source=c['source'], split=c['split'], first_fail=c['first_fail']) for k, c in sorted(A.items()) if c['R2N_alt'] < .90})
    P['counts'] = {c: sum(1 for t in P['tests'].values() if t['cls'] == c) for c in ('as expected', 'against expectation', 'no expectation')}; P['n_tests'] = len(P['tests'])
    dump(ROOT / 'results/predictions.json', P)
    for k, t in P['tests'].items(): print(k, t['verdict'], '| expected', t['expected'], '|', t['cls'], flush=True)
    print('counts', P['counts'], flush=True)


def LC_name(u):
    import lc
    return lc.unit_name(u)


if __name__ == '__main__':
    main()
