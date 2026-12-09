"""v16 locked analysis (CPU, after the lock; PLAN v16 sections 1, 2 and 4; rules in protocol.json). Writes results/predictions.json:
- G16-0;
- SS-P (per cell, admitted seeds): per seed R_2N (plus, minus, alternating), R_4N, D; one-way H-ssp-oneway (>= 2 seeds with both
  one-way R_2N >= 0.90) / H-ssp-oneway-fails (>= 2 with one <= 0.50) / mixed; alternating H-ssp-alt (>= 2 with >= 0.90) / H-ssp-noalt
  (>= 2 with <= 0.50) / mixed; fewer than 2 admitted seeds: not evaluable. Expected: H-ssp-oneway and H-ssp-alt in all four cells.
- DO-M / DO-Q: round 9's analyze9.unit_do (verbatim as in analyze15.py; the pre-check summary is results/do_sim16_<m>_summary.json, the
  confirm7 predictions results/do_sim_<m>.json.gz); 'replicates' per (model, domain); expected: replicates.
- for every quantity pooled over seeds: every seed's value, the number of seeds meeting the threshold, the world-cluster bootstrap
  (lcore.cluster_boot, 2000, seed 3101) and the seed-then-world bootstrap (2000, seed 3101); Clopper-Pearson over distinct worlds when
  the pooled value is 0 or 1 (rule 11). DO single-cell quantities (DO1a, DO1b, DO2): world interval only (one cell, no seeds).
- counts: as expected / against / no expectation / not evaluable; mixed with an expectation counts as against; mixed listed separately.
- descriptive: SS-P against v15's SS per seed (same seeds 65-67; composability_mechanisms_v14/results/ss_<bb>.json); DO-M against v15's
  Mistral item by item (composability_mechanisms_v14/results/predictions.json); write shares, per-plane gain and angle error."""
import gzip
from collections import defaultdict
from scipy.stats import beta as _beta
from lib16 import *
import lcore

REPS, BSEED = 2000, 3101
V15 = EXP / 'composability_mechanisms_v14'


def med(xs):
    xs = [x for x in xs if x is not None]; return float(np.median(xs)) if xs else None


def cp(k, n): return [0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k))]


def two_level(recs):
    by = defaultdict(lambda: defaultdict(list))
    for s, w, v in recs: by[s][w].append(float(v))
    S_ = sorted(by); ws = [(np.array([sum(by[s][w]) for w in sorted(by[s])]), np.array([len(by[s][w]) for w in sorted(by[s])], float)) for s in S_]
    rng = np.random.default_rng(BSEED); out = np.empty(REPS)
    for b in range(REPS):
        num = den = 0.0
        for j in rng.integers(len(S_), size=len(S_)):
            x, c = ws[j]; d = rng.integers(len(x), size=len(x)); num += x[d].sum(); den += c[d].sum()
        out[b] = num / den
    return np.quantile(out, [.025, .975]).tolist()


def intervals(recs, thr=None, ge=True):
    """recs: (seed, world, value). pooled, per seed, seeds meeting the threshold, world-cluster CI, seed-then-world CI (CP at 0 / 1)."""
    if not recs: return None
    v = np.array([float(x) for _, _, x in recs]); W = len({w for _, w, _ in recs}); pooled = float(v.mean()); sv = defaultdict(list)
    for s, _, x in recs: sv[s].append(float(x))
    if pooled in (0.0, 1.0): c = cp(round(pooled * W), W); wci = sci = c; how = 'Clopper-Pearson over the distinct worlds'
    else:
        _, rm = lcore.cluster_boot([w for _, w, _ in recs], v[:, None], reps=REPS, seed=BSEED); wci = np.quantile(rm[:, 0], [.025, .975]).tolist()
        sci = two_level(recs) if len(sv) > 1 else None; how = 'bootstrap'
    ps = {str(s): float(np.mean(x)) for s, x in sorted(sv.items())}
    meet = None if thr is None else sum((x >= thr) if ge else (x <= thr) for x in ps.values())
    return dict(pooled=pooled, worlds=W, n=len(v), seeds=len(ps), per_seed=ps, threshold=None if thr is None else (('>= ' if ge else '<= ') + f'{thr:g}'), seeds_meeting=meet,
                world_ci=wci, seed_ci=sci, interval=how)


def shard_world(bb, d, method, path, k):
    n = len(worlds5(d, SPLIT)); out = {}
    for f in files('chain', bb, d, 'natural', method, path, n):
        for r in rows(f):
            if r['step'] == k: out[r['world_id']] = float(r['trajectory_success'])
    return out


def verdict(labels, a, b, A, B):
    return A if sum(x == a for x in labels) >= 2 else B if sum(x == b for x in labels) >= 2 else 'mixed'


def unit_ssp(bb):
    R = read(ROOT / f'results/ssp_{bb}.json')['editors']; v15 = read(V15 / f'results/ss_{bb}.json')['editors']; out = {}
    for d in ('weekday', 'month'):
        N = len(S.states(d)); E = {k: v for k, v in R.items() if v['domain'] == d and v['admitted']}; seeds = {}
        for k, v in E.items():
            c = v['chains']; r = {p: c[p]['R2N'] for p in ('plus', 'minus', 'alt')}
            seeds[v['seed']] = dict(R2N=r, R4N={p: c[p].get('R4N') for p in ('plus', 'minus', 'alt')}, R1={p: c[p]['R1'] for p in ('plus', 'minus', 'alt')}, D=c['D'], name=k,
                                    oneway='holds' if min(r['plus'], r['minus']) >= .90 else 'fails' if min(r['plus'], r['minus']) <= .50 else 'mixed',
                                    alt='alt' if r['alt'] >= .90 else 'noalt' if r['alt'] <= .50 else 'mixed')
        ev = len(seeds) >= 2
        v1 = verdict([x['oneway'] for x in seeds.values()], 'holds', 'fails', 'H-ssp-oneway', 'H-ssp-oneway-fails') if ev else 'not evaluable'
        v2 = verdict([x['alt'] for x in seeds.values()], 'alt', 'noalt', 'H-ssp-alt', 'H-ssp-noalt') if ev else 'not evaluable'
        iv = {p: intervals([(s, w, x) for s, e in seeds.items() for w, x in shard_world(bb, d, e['name'], p, 2 * N).items()], .90) for p in ('plus', 'minus', 'alt')}
        iv |= {f'{p}_R4N': intervals([(s, w, x) for s, e in seeds.items() for w, x in shard_world(bb, d, e['name'], p, 4 * N).items()], .90) for p in ('plus', 'minus', 'alt')}
        pair = {}
        for s in sorted(seeds):
            o = next((e for e in v15.values() if e['domain'] == d and e['seed'] == s), None)
            pair[str(s)] = dict(SSP={p: seeds[s]['R2N'][p] for p in ('plus', 'minus', 'alt')}, SS_v15=None if o is None else {p: o['chains'][p]['R2N'] for p in ('plus', 'minus', 'alt')},
                                SS_v15_admitted=None if o is None else o['admitted'], off_span_SSP=R[seeds[s]['name']]['wl'].get('slot_off_plane'), off_span_SS_v15=None if o is None else o['wl'].get('slot_off_plane'))
        out[d] = dict(seeds=seeds, admitted=len(seeds), oneway=dict(verdict=v1, expected='H-ssp-oneway', seeds_holding=sum(x['oneway'] == 'holds' for x in seeds.values())),
                      alt=dict(verdict=v2, expected='H-ssp-alt', seeds_alt=sum(x['alt'] == 'alt' for x in seeds.values())), intervals=iv, vs_v15_SS=pair)
    return out


# ---- verbatim from analyze9.py (composability_mechanisms_v8), unit_do; file names of v16: the pre-check summary do_sim16_<m>_summary.json
def unit_do(p, model):
    prep = read(ROOT / f'results/do_prep_{model}.json')
    if all(r.get('skipped') for r in prep['domains'].values()): return {d: dict(skipped=r['skipped']) for d, r in prep['domains'].items()}   # AMENDMENT_02
    runs = json.load(gzip.open(ROOT / f'results/do_run_{model}.json.gz', 'rt'))
    sims = json.load(gzip.open(ROOT / f'results/do_sim_{model}.json.gz', 'rt')); pc = read(ROOT / f'results/do_sim16_{model}_summary.json')['precheck']; out = {}
    for d, r in prep['domains'].items():
        if r.get('skipped'): out[d] = dict(skipped=r['skipped']); continue
        split = 'confirm8' if d == 'month-nat' else 'confirm7'; N = 7 if d == 'weekday' else 12; cells = {}
        for key, run in runs.items():
            sp, dd, name, path = key.split('/')
            if dd != d or sp != split: continue
            sim = sims[key]; ix = {w: i for i, w in enumerate(sim['world_ids'])}; ok = run['ok']; wid = run['world_ids']
            pred = [all(a == g for a, g in zip(sim['argmax'][ix[w]], sim['states'][ix[w]])) for w in wid]; obs = [o[-1] for o in ok]
            Dv = [sim['argmax'][ix[w]][0] != dc for w, dc in zip(wid, run['decoded_step1']) if dc is not None]
            cells[f'{name}/{path}'] = dict(R1=float(np.mean([o[0] for o in ok])), R2=float(np.mean([o[1] for o in ok])), R2N=float(np.mean(obs)), D=float(np.mean(Dv)) if Dv else None,
                                         tab={w: dict(pred=pv, obs=ov, naive=o[0]) for w, pv, ov, o in zip(wid, pred, obs, ok)})
        rp = r['rstar_pred']; P = pc[d]; g = lambda name, path='plus': (cells.get(f'{name}/{path}') or {}).get('R2N')
        do1a = g(f'SRRR{rp}'); do1b = g(f'SRRR{rp - 2}')
        c2 = dict(F1_plus=(g('F_{1}') <= .20) if P['DO2_F1_plus']['keep'] else None, F1_alt=(g('F_{1}', 'alt') >= g('F_empty', 'alt') - .10) if P['DO2_F1_alt']['keep'] else None,
                  Fnot1_plus=(g('F_not1') <= .10) if P['DO2_Fnot1_plus']['keep'] else None); k2 = [v for v in c2.values() if v is not None]
        X = load(ROOT / f'local/do_{model}_{d}_{split}.pt')['latents']; Pl = load(ROOT / f'local/do_{model}_{d}_srrr.pt')['planes']; nxt = [(s + 1) % N for s in range(N)]
        s = {k: float(((X[:, nxt] - X) @ B.double()).norm(dim=-1).mean()) for k, B in Pl}
        ed = lambda v, k: med([c[k] for n, c in cells.items() if n.startswith(f'{v}_') and n.endswith('/plus')])
        do4 = dict(R1=ed('C1', 'R1'), R2=ed('C1', 'R2'), D=ed('C1', 'D')); do4['holds'] = bool(do4['R1'] is not None and do4['R1'] >= .90 and (do4['R2'] <= .20 if P['DO4_R2']['keep'] else True) and (do4['D'] or 0) >= .80)
        do5 = ed('C3U4', 'R2N')
        tabs = {n: c['tab'] for n, c in cells.items()}; wid, lat, nai = [], [], []
        for n, t in tabs.items():
            for w, x in t.items(): wid.append(f'{n}|{w}'.split('|')[1]); lat.append(x['pred'] == x['obs']); nai.append(x['naive'] == x['obs'])
        ci = lcore.boot_diff_ci(wid, np.array(lat, float), np.array(nai, float)); cat = float(np.mean([lcore.category(float(np.mean([x['pred'] for x in t.values()]))) == lcore.category(float(np.mean([x['obs'] for x in t.values()]))) for t in tabs.values()]))
        do6 = dict(agreement=float(np.mean(lat)), naive=float(np.mean(nai)), ci=ci['ci95'], category_accuracy=cat, holds=bool(np.mean(lat) >= .85 and ci['ci95'][0] > 0 and cat >= .80))
        res = dict(DO1a=dict(rstar_pred=rp, R2N=do1a, holds=bool(do1a is not None and do1a >= .95), exploratory=not P['DO1a']['keep']),
                   DO1b=dict(R2N=do1b, holds=bool(do1b is not None and do1b <= .50), secondary=True, exploratory=not P['DO1b']['keep']),
                   DO2=dict(observed=dict(F1_plus=g('F_{1}'), F1_alt=g('F_{1}', 'alt'), Fempty_alt=g('F_empty', 'alt'), Fnot1_plus=g('F_not1')), conditions=c2, holds=None if not k2 else all(k2)),
                   DO3=dict(s=s, holds=min(s, key=s.get) == 1), DO4=do4, DO5=dict(R2N=do5, holds=(do5 is not None and do5 >= .95) if P['DO5']['keep'] else None), DO6=do6,
                   cells={n: {k: v for k, v in c.items() if k != 'tab'} for n, c in cells.items()})
        prim = [res['DO1a']['holds'] if not res['DO1a']['exploratory'] else True, res['DO2']['holds'], res['DO3']['holds'], res['DO4']['holds'], res['DO5']['holds'], res['DO6']['holds']]
        res['replicates'] = all(x is not False for x in prim) and all(x is not None for x in prim[1:3]); out[d] = res
    return out
# ---- end of the verbatim part


def do_intervals(model, d, res):
    """per-seed values, seeds meeting the threshold and both intervals for DO4 (R_1, R_2, D) and DO5 (R_2N); world intervals of DO1a, DO1b, DO2."""
    runs = json.load(gzip.open(ROOT / f'results/do_run_{model}.json.gz', 'rt')); sims = json.load(gzip.open(ROOT / f'results/do_sim_{model}.json.gz', 'rt'))
    def recs(v, step):
        out = []
        for key, run in runs.items():
            sp, dd, name, path = key.split('/')
            if dd == d and path == 'plus' and name.startswith(f'{v}_'):
                for w, o in zip(run['world_ids'], run['ok']): out.append((name.split('_')[-1], w, float(o[step if step >= 0 else len(o) - 1])))
        return out
    def drecs():
        out = []
        for key, run in runs.items():
            sp, dd, name, path = key.split('/')
            if dd == d and path == 'plus' and name.startswith('C1_'):
                sim = sims[key]; ix = {w: i for i, w in enumerate(sim['world_ids'])}
                out += [(name.split('_')[-1], w, float(sim['argmax'][ix[w]][0] != dc)) for w, dc in zip(run['world_ids'], run['decoded_step1']) if dc is not None]
        return out
    one = lambda name, path='plus': (lambda run: intervals([('-', w, float(o[-1])) for w, o in zip(run['world_ids'], run['ok'])]) if run else None)(runs.get(f'confirm7/{d}/{name}/{path}'))
    rp = res['DO1a']['rstar_pred']
    return dict(DO4_R1=intervals(recs('C1', 0), .90), DO4_R2=intervals(recs('C1', 1), .20, ge=False), DO4_D=intervals(drecs(), .80), DO5_R2N=intervals(recs('C3U4', -1), .95),
                DO1a=one(f'SRRR{rp}'), DO1b=one(f'SRRR{rp - 2}'), DO2_F1_plus=one('F_{1}'), DO2_F1_alt=one('F_{1}', 'alt'), DO2_Fempty_alt=one('F_empty', 'alt'), DO2_Fnot1_plus=one('F_not1'))


def main():
    require_slurm(); p = read(ROOT / 'protocol.json'); assert p.get('locked') is True
    out = dict(G16_0={bb: read(ROOT / f'results/g16_0_{bb}.json') for bb in ('bart', 't5') if (ROOT / f'results/g16_0_{bb}.json').exists()}, tests={}, descriptive={})
    for bb in ('bart', 't5'):
        if (ROOT / f'results/ssp_{bb}.json').exists():
            for d, r in unit_ssp(bb).items():
                out['tests'][f'SS-P-oneway/{bb}/{d}'] = dict(r, verdict=r['oneway']['verdict'], expected='H-ssp-oneway')
                out['tests'][f'SS-P-alt/{bb}/{d}'] = dict(verdict=r['alt']['verdict'], expected='H-ssp-alt', seeds_alt=r['alt']['seeds_alt'], admitted=r['admitted'], ref=f'SS-P-oneway/{bb}/{d}')
            out['descriptive'][f'ssp/{bb}'] = {n: dict(domain=e['domain'], seed=e['seed'], admitted=e['admitted'], updates=e['updates'], R1={q: e['chains'][q]['R1'] for q in ('plus', 'minus', 'alt')},
                                                       R2={q: e['chains'][q]['R2'] for q in ('plus', 'minus', 'alt')}, R2N={q: e['chains'][q]['R2N'] for q in ('plus', 'minus', 'alt')},
                                                       R4N={q: e['chains'][q].get('R4N') for q in ('plus', 'minus', 'alt')}, D=e['chains']['D'], wl=e['wl'], planes=e['planes'])
                                               for n, e in read(ROOT / f'results/ssp_{bb}.json')['editors'].items()}
    v15p = read(V15 / 'results/predictions.json')
    for m, e in p['do_entry'].items():
        if not (ROOT / f'results/do_run_{m}.json.gz').exists(): continue
        for d, r in unit_do(p, m).items():
            key = f'{UNIT_OF[m]}/{m}/{d}'; r['intervals'] = do_intervals(m, d, r)
            out['tests'][key] = dict(r, verdict='replicates' if r.get('replicates') else 'does not replicate', expected='replicates')
            if m == 'mistral_small':
                o = v15p['tests'].get(f'DO/mistral_small/{d}')
                if o: out['descriptive'][f'DO-M_vs_v15/{d}'] = {k: dict(v16={kk: r[k].get(kk) for kk in ('R2N', 'R1', 'R2', 'D', 'holds', 'agreement', 'naive', 'category_accuracy', 's') if kk in r[k]},
                                                                         v15={kk: o[k].get(kk) for kk in ('R2N', 'R1', 'R2', 'D', 'holds', 'agreement', 'naive', 'category_accuracy', 's') if kk in o[k]})
                                                                 for k in ('DO1a', 'DO1b', 'DO3', 'DO4', 'DO5', 'DO6')} | dict(DO2=dict(v16=r['DO2'], v15=o['DO2']), verdict=dict(v16=r.get('replicates'), v15=o['verdict']),
                                                                                                                         per_seed=dict(v16={n: c for n, c in r['cells'].items() if n.startswith(('C1_', 'C3U4_'))},
                                                                                                                                       v15={n: c for n, c in o['cells'].items() if n.startswith(('C1_', 'C3U4_'))}))
    cls = {}
    for k, t in out['tests'].items():
        if t.get('verdict') == 'not evaluable': cls[k] = 'not evaluable'
        elif t.get('expected') is None: cls[k] = 'no expectation'
        else: cls[k] = 'as expected' if t['verdict'] == t['expected'] else 'against'
        t['cls'] = cls[k]
    out['counts'] = dict(as_expected=sum(v == 'as expected' for v in cls.values()), against=sum(v == 'against' for v in cls.values()), none=sum(v == 'no expectation' for v in cls.values()),
                         not_evaluable=sum(v == 'not evaluable' for v in cls.values()), mixed=sum(t.get('verdict') == 'mixed' for t in out['tests'].values()))
    dump(ROOT / 'results/predictions.json', out); print('analyze16', json.dumps(out['counts']), json.dumps({k: t['verdict'] for k, t in out['tests'].items()}), flush=True)


if __name__ == '__main__':
    main()
