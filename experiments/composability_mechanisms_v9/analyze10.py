"""v10 locked analysis (CPU, after the lock; PLAN v10 sections 3-4; rules in protocol.json 'operational'). Reads the confirmation shards
(chains10.py) and the locked simulations (sim10_<bb>_confirm.json.gz: the step-1 readout for D), the RK fits' rho table (rk_stats_<bb>.json)
and the training records. Writes results/predictions.json. Units: G10-0 (gate), CV, TF, RK, ORD (confirmatory); CVst, RRR-11 on ORD,
RK-world and every RK rank outside the judged cells (descriptive). PB, HP, DA, DR and ST have their own scripts.
Definitions (operational, verbatim in the protocol):
- R_k: share of the worlds whose decoded output is a success at every step 1..k of the path (paths from the world start; ORD from
  start_plus / start_minus). 'One-way R_2N' = plus path, 2N steps.
- D: among worlds with a parsable step-1 decode, the share whose locked step-1 readout differs from the decoded state (cyclic: the vote
  model; ORD: the nearest clean slot code).
- CV, CV-best and ORD-C1 (lead decision 2026-12-04, DEVIATIONS 12): judged per path. A seed satisfies H-const-instr / H-const-weak / ORD_C1
  only if the condition holds on the plus path and on the minus path; when it holds on one path only the seed is 'mixed (paths disagree)'.
  A cell holds with >= 2 of its 3 seeds (CV and CV-best as before; ORD_C1: the seed-level form of the former median rule, since with three
  seeds the median meets a threshold iff >= 2 seeds do). The plus / minus mean and each path's values are reported as well.
- TF and RK use the plus path. TF: judgement over the admitted seeds; the editors that were not admitted are run and reported
  descriptively; 'single seed' when one seed was admitted; 'closure not reached' when the cell's relative closure residual on dev (locked,
  tf_resid_<bb>_dev.json) is > 0.5; the confirm residual (tf_resid_<bb>_confirm.json) is reported next to it.
--gate: G10-0 only (base chains), results/g10_0.json; the other units' chains run only when it holds (chains10.py)."""
import gzip
from collections import defaultdict
from symutil import *

BBS = ('bart', 't5')


def shard_tab(bb, d, name, path):
    import lib10
    by = defaultdict(dict)
    for r in lib10.chain_records(bb, d, 'natural', name, f'{path}_from_start'): by[r['world_id']][r['step']] = r
    return by


def R_at(by, k):
    return float(np.mean([st[k]['trajectory_success'] for st in by.values()])) if by else None


def D_of(by, sim):
    ix = {w: i for i, w in enumerate(sim['world_ids'])}; v = [sim['argmax'][ix[w]][0] != st[1]['decoded_state'] for w, st in by.items() if st[1]['decoded_state'] is not None]
    return float(np.mean(v)) if v else None


def stats(bb, d, name, path, sim, ks):
    by = shard_tab(bb, d, name, path)
    if not by: return None
    L = max(len(s) for s in by.values())
    return dict(worlds=len(by), D=D_of(by, sim) if sim else None, **{f'R{k}': R_at(by, k) for k in ks if k <= L},
                R_curve=[R_at(by, k) for k in range(1, L + 1)], R1_by_start={str(s): float(np.mean([st[1]['success'] for st in by.values() if st[1]['start'] == s]))
                                                                               for s in sorted({st[1]['start'] for st in by.values()})})


def med(xs):
    xs = [x for x in xs if x is not None]; return float(np.median(xs)) if xs else None


def mean2(a, b, k):
    return None if a is None or b is None or a.get(k) is None or b.get(k) is None else (a[k] + b[k]) / 2


def majority(flags):
    return sum(flags) > len(flags) / 2


def gate():
    import sym5_semantics as S; g = {}
    for bb in BBS:
        for d in ('weekday', 'month'):
            N = len(S.states(d)); r = stats(bb, d, 'RRR16', 'plus', None, (2 * N,)); g[f'{bb}/{d}'] = dict(R2N=r and r[f'R{2 * N}'], worlds=r and r['worlds'], holds=bool(r and r[f'R{2 * N}'] >= .95))
    g['holds'] = all(v['holds'] for v in g.values()); dump(ROOT / 'results/g10_0.json', g); print('G10_0', json.dumps(g), flush=True)


def main():
    require_slurm()
    if '--gate' in sys.argv: return gate()
    import sym5_semantics as S; out = dict(G10_0={}, CV={}, CVbest={}, TF={}, RK={}, ORD={})
    for bb in BBS:
        with gzip.open(ROOT / f'results/sim10_{bb}_confirm.json.gz', 'rt') as g: sim = json.load(g)
        sm = lambda unit, d, name, path: sim.get(f'{unit}/{d}/{name}/{path}')
        N_ = lambda d: len(S.states(d))
        # G10-0
        for d in ('weekday', 'month'):
            r = stats(bb, d, 'RRR16', 'plus', None, (2 * N_(d),)); out['G10_0'][f'{bb}/{d}'] = dict(R2N=r and r[f'R{2 * N_(d)}'], holds=bool(r and r[f'R{2 * N_(d)}'] >= .95))
        # CV and CV-best
        for part, variants in (('CV', ('CVc1', 'CVslot', 'CVst')), ('CVbest', ('CVbest',))):
            tr = read(ROOT / f'results/train10_{bb}_{part}.json')
            for d in ('weekday', 'month'):
                for v in variants:
                    seeds = {}
                    for s in (50, 51, 52):
                        nm = f'{v}_s{s}'; p = {path: stats(bb, d, nm, path, sm(part, d, nm, path), (1, 2, 2 * N_(d))) for path in ('plus', 'minus', 'alt')}
                        R1, R2, D = (mean2(p['plus'], p['minus'], k) for k in ('R1', 'R2', 'D'))
                        ins = {path: None if p[path] is None or p[path]['D'] is None else bool(p[path]['R1'] >= .90 and p[path]['R2'] <= .20 and p[path]['D'] >= .80) for path in ('plus', 'minus')}
                        wk = {path: None if p[path] is None else bool(p[path]['R1'] <= .50) for path in ('plus', 'minus')}
                        status = 'instr' if all(ins.values()) else 'weak' if all(wk.values()) else 'mixed (paths disagree)' if (len(set(ins.values())) > 1 or len(set(wk.values())) > 1) else 'neither'
                        seeds[f's{s}'] = dict(R1=R1, R2=R2, D=D, R2N=p['plus'] and p['plus'][f'R{2 * N_(d)}'], paths=p, dev_single=tr[f'{v}/{d}/s{s}']['dev']['single']['rate'],
                                              instr_by_path=ins, weak_by_path=wk, status=status)
                    fl = list(seeds.values())
                    verdict = 'descriptive' if v == 'CVst' else 'H-const-instr' if sum(x['status'] == 'instr' for x in fl) >= 2 else 'H-const-weak' if sum(x['status'] == 'weak' for x in fl) >= 2 else 'mixed'
                    rec = dict(seeds=seeds, verdict=verdict)
                    if part == 'CVbest': rec['config'] = {k: tr[f'select/CVbest/{d}'][k] for k in ('lr', 'updates', 'grid')}
                    out['CV' if part == 'CV' else 'CVbest'][f'{bb}/{d}/{v}'] = rec
        # TF
        tr = read(ROOT / f'results/train10_{bb}_TF.json'); rd = read(ROOT / f'results/tf_resid_{bb}_dev.json')
        rcf = ROOT / f'results/tf_resid_{bb}_confirm.json'; rc = read(rcf) if rcf.exists() else None
        for d in ('weekday', 'month'):
            for v in ('TFcyc', 'TFinv', 'TFcycU'):
                seeds = {}
                for s in (50, 51, 52):
                    rec = tr[f'{v}/{d}/s{s}']; nm = f'{v}_s{s}'; p = {path: stats(bb, d, nm, path, sm('TF', d, nm, path), (1, 2, 2 * N_(d))) for path in ('plus', 'minus', 'alt')}
                    R2N = p['plus'] and p['plus'][f'R{2 * N_(d)}']; D = p['plus'] and p['plus']['D']
                    seeds[f's{s}'] = dict(admitted=rec['admitted'], descriptive=not rec['admitted'], dev=rec['dev']['admit_measure']['rate'], R2N=R2N,
                                          R2N_minus=p['minus'] and p['minus'][f'R{2 * N_(d)}'], R2N_alt=p['alt'] and p['alt'][f'R{2 * N_(d)}'], D=D, paths=p,
                                          needed=None if R2N is None else bool(R2N <= .20), suffices=None if R2N is None else bool(R2N >= .90 and D is not None and D <= .20),
                                          resid_dev=rd['editors'][f'{v}/{d}/s{s}'], resid_confirm=rc and rc['editors'][f'{v}/{d}/s{s}'])
                adm = [x for x in seeds.values() if x['admitted']]; cd = rd['cells'][f'{v}/{d}']
                verdict = 'not learned' if not adm else 'H-target-needed' if majority([x['needed'] for x in adm]) else 'H-closure-suffices' if majority([x['suffices'] for x in adm]) else 'mixed'
                out['TF'][f'{bb}/{d}/{v}'] = dict(beta=tr[f'select/{v}/{d}']['beta'], beta_any_qualifies=tr[f'select/{v}/{d}']['any_qualifies'], admitted=len(adm), seeds=seeds, verdict=verdict,
                                                  single_seed=len(adm) == 1, closure_not_reached=cd['closure_not_reached'], resid_dev_cell=cd, resid_confirm_cell=rc and rc['cells'][f'{v}/{d}'])
        # RK
        rs = read(ROOT / f'results/rk_stats_{bb}.json')
        for d in ('weekday', 'month', 'hour', 'compass8'):
            if d not in rs: continue
            N = N_(d); ranks = rs[d]['ranks']; cell = {}
            for fit in ('full', 'slot', 'world'):
                for r in (ranks if fit != 'world' else rs[d]['world_ranks']):
                    nm = f'RK{fit}{r}'; p = {path: stats(bb, d, nm, path, None, (2 * N,)) for path in ('plus', 'alt')}
                    cell[nm] = dict(R2N=p['plus'] and p['plus'][f'R{2 * N}'], R2N_alt=p['alt'] and p['alt'][f'R{2 * N}'])
            full = [r for r in ranks if (cell[f'RKfull{r}']['R2N'] or 0) >= .95]; rstar = min(full) if full else None
            judged = rstar is None or rstar > N - 1; g = lambda nm: cell.get(nm, {}).get('R2N')
            fN, sN, wN = g(f'RKfull{N - 1}'), g(f'RKslot{N - 1}'), g(f'RKworld{N - 1}')
            if not judged: verdict = 'not judged (r* <= N-1)'
            elif wN is not None and wN <= .50: verdict = 'H-neither'
            elif sN >= .95 and fN <= .50: verdict = 'H-tokens'
            elif sN <= .50 and wN is not None and wN >= .95: verdict = 'H-worlds'
            else: verdict = 'mixed'
            rho = {op: rs[d]['rho_full'][f'{op}/{N - 1}'] for op in ('plus', 'minus')}; rho_m = {k: (rho['plus'][k] + rho['minus'][k]) / 2 for k in rho['plus']}
            amin = min(rho_m, key=rho_m.get)
            out['RK'][f'{bb}/{d}'] = dict(N=N, rstar_full=rstar, judged=judged, verdict=verdict, cells=cell, rho_full_at_N_minus_1=rho_m, rho_min_plane=amin, fund_smallest=amin == '1')
        # ORD
        tr = read(ROOT / f'results/train10_{bb}_ORD.json'); d = S.ORD; o = {}
        for v in ('ORDC1', 'ORDC3U4'):
            seeds = {}
            for s in (50, 51, 52):
                rec = tr[f'{v}/{d}/s{s}']; nm = f'{v}_s{s}'
                if not rec['admitted']: seeds[f's{s}'] = dict(admitted=False, R1=0., R2=0., R6_plus=0., R6_minus=0., D=None); continue
                p = {path: stats(bb, d, nm, path, sm('ORD', d, nm, path), (1, 2, 6)) for path in ('plus', 'minus')}
                seeds[f's{s}'] = dict(admitted=True, R1=mean2(p['plus'], p['minus'], 'R1'), R2=mean2(p['plus'], p['minus'], 'R2'), D=mean2(p['plus'], p['minus'], 'D'),
                                      R6_plus=p['plus']['R6'], R6_minus=p['minus']['R6'], paths=p)
            for x in seeds.values():
                if x['admitted']:
                    x['c1_by_path'] = {path: None if x['paths'][path]['D'] is None else bool(x['paths'][path]['R1'] >= .90 and x['paths'][path]['R2'] <= .20 and x['paths'][path]['D'] >= .80) for path in ('plus', 'minus')}
                    x['c1_status'] = 'holds' if all(x['c1_by_path'].values()) else 'mixed (paths disagree)' if len(set(x['c1_by_path'].values())) > 1 else 'fails'
            o[v] = dict(seeds=seeds, median={k: med([x.get(k) for x in seeds.values()]) for k in ('R1', 'R2', 'D', 'R6_plus', 'R6_minus')})
        for r in (11, 16):
            p = {path: stats(bb, d, f'RRR{r}', path, sm('ORD', d, f'RRR{r}', path), (1, 2, 6)) for path in ('plus', 'minus')}
            o[f'RRR{r}'] = dict(R6_plus=p['plus']['R6'], R6_minus=p['minus']['R6'], paths=p)
        c1 = o['ORDC1']['median']; st1 = [x.get('c1_status') for x in o['ORDC1']['seeds'].values()]
        o['ORD_C1'] = dict(holds=sum(x == 'holds' for x in st1) >= 2, seed_status=st1,
                           median_rule_pooled=bool(c1['R1'] >= .90 and c1['R2'] <= .20 and c1['D'] is not None and c1['D'] >= .80))
        o['ORD_state'] = dict(RRR16=bool(o['RRR16']['R6_plus'] >= .90 and o['RRR16']['R6_minus'] >= .90),
                              C3U4=bool(o['ORDC3U4']['median']['R6_plus'] >= .90 and o['ORDC3U4']['median']['R6_minus'] >= .90))
        out['ORD'][bb] = o
    j = [v for v in out['RK'].values() if v['judged']]
    out['RK_fund'] = dict(judged_cells=len(j), fund_smallest=sum(v['fund_smallest'] for v in j),
                          verdict=None if not j else 'H-fund-first-real' if sum(v['fund_smallest'] for v in j) >= 2 * len(j) / 3 else 'not H-fund-first-real',
                          smallest_planes={k: v['rho_min_plane'] for k, v in out['RK'].items() if v['judged']})
    out['G10_0']['holds'] = all(v['holds'] for k, v in out['G10_0'].items() if isinstance(v, dict))
    dump(ROOT / 'results/predictions.json', out); print(json.dumps({k: (v if k in ('G10_0', 'RK_fund') else {kk: vv.get('verdict') if isinstance(vv, dict) else vv for kk, vv in v.items()}) for k, v in out.items()}, default=str)[:4000], flush=True)


if __name__ == '__main__':
    main()
