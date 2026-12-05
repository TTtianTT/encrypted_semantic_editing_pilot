"""v11 locked analysis (CPU; PLAN v11 sections 2-3; rules in protocol.json 'predictions' and 'operational'). [--gate | --dev]
Reads the chains11 shards (G11_0, PC, FA, TFB), cons11 (CONS), ds (DS), dx (DX) and wl (WL) outputs and the training records; writes
results/predictions.json with every unit's verdict, the raw values, and the classification of every locked test against the lead's
expectation (rule 8: as expected / against expectation / no expectation).
Definitions (operational, verbatim in the protocol):
- R_k: share of worlds decoded successfully at every step 1..k of the path (from the world start; ORD from start_plus / start_minus).
  One-way R_2N: the plus (or minus) path, 2N steps.
- D: among worlds with a parsable step-1 decode, the share whose locked step-1 readout (vote model 'full') differs from the decoded state.
  PC and TFB use the mean of the plus-path and minus-path D (both paths are judged for R_2N; as v10's CV).
- PC per (branch, combination, beta): the admitted seeds (PConly: all seeds, descriptive); fewer than 2 -> 'not learned'. A seed is
  'state' if plus and minus R_2N >= 0.90 and D <= 0.20; 'instr' if (PC1) plus and minus R_2 <= 0.20, (PCU4, PConly) plus and minus
  R_2N <= 0.20. H-label-state if >= 2 admitted seeds are 'state'; H-label-instr if >= 2 are 'instr'; otherwise mixed.
- TFB per (objective, combination) over the beta grid, admitted seeds only: H-tf-state if some beta has >= 2 admitted seeds with plus and
  minus R_2N >= 0.90 and D <= 0.20; H-tradeoff if no beta has >= 2 admitted seeds with plus and minus R_2N >= 0.90; otherwise mixed.
- FA per combination at r = N-1, plus and minus each: H-fit: FA-as <= 0.50 and FA-ss >= 0.95; H-apply: FA-as >= 0.95 and FA-aa <= 0.50;
  otherwise mixed; the unit: the hypothesis met by >= 3 of 5 combinations, otherwise mixed.
- G11_0: RRR-16 plus-path R_2N >= 0.95 on weekday and month, both backbones (as v10's G10-0); the minus path is reported.
--gate: G11_0 only -> results/g11_0.json. --dev: PC and TFB on the dev shards (local/dev/shards) -> results/devdec11.json (pre-check)."""
import gzip
from collections import defaultdict
import lib11
from symutil import *
import sym5_semantics as S

BBS = ('bart', 't5')
N_ = lambda d: len(S.states(d))


def tab(bb, d, name, path):
    by = defaultdict(dict)
    for r in lib11.chain_records(bb, d, 'natural', name, f'{path}_from_start'): by[r['world_id']][r['step']] = r
    return by


def R_at(by, k):
    return float(np.mean([st[k]['trajectory_success'] for st in by.values()])) if by else None


def pstats(bb, d, name, path):
    by = tab(bb, d, name, path)
    if not by: return None
    L = max(len(s) for s in by.values()); s1 = [st[1] for st in by.values()]; pr = [r for r in s1 if r['decoded_state'] is not None]
    o = dict(worlds=len(by), R1=R_at(by, 1), R2=R_at(by, 2), R_last=R_at(by, L), steps=L, R_curve=[R_at(by, k) for k in range(1, L + 1)],
             D=float(np.mean([r['argmax_full'] != r['decoded_state'] for r in pr])) if pr else None, parsable_step1=len(pr))
    if 'argmax_peval' in s1[0]:
        o['peval_step1_target'] = float(np.mean([r['argmax_peval'] == r['state'] for r in s1])); o['peval_step1_source'] = float(np.mean([r['argmax_peval'] == r['start'] for r in s1]))
        o['peval_chain_target'] = float(np.mean([r['argmax_peval'] == r['state'] for st in by.values() for r in st.values()]))
    return o


def meanD(p):
    v = [p[x]['D'] for x in ('plus', 'minus') if p.get(x) and p[x]['D'] is not None]; return float(np.mean(v)) if len(v) == 2 else None


def pc_unit(bb_list):
    out = {}
    for bb in bb_list:
        tf = ROOT / f'results/train11_{bb}_PC.json'
        if not tf.exists(): continue
        tr = read(tf); g = defaultdict(dict)
        for key, r in tr.items():
            if key.startswith('_'): continue
            v, d, b, s = key.split('/'); g[(v, d, b)][s] = r
        for (v, d, b), seeds in g.items():
            N = N_(d); rows = {}
            for s, r in seeds.items():
                nm = f'{v}_{s}' if b == 'bNone' else f'{v}_b{float(b[1:]):g}_{s}'; p = {path: pstats(bb, d, nm, path) for path in ('plus', 'minus', 'alt')}
                if p['plus'] is None or p['minus'] is None: rows[s] = dict(missing=True); continue
                R2N = {x: p[x]['R_last'] for x in ('plus', 'minus')}; D = meanD(p)
                state = bool(min(R2N.values()) >= .90 and D is not None and D <= .20)
                instr = bool(max(p[x]['R2'] for x in ('plus', 'minus')) <= .20) if v == 'PC1' else bool(max(R2N.values()) <= .20)
                rows[s] = dict(admitted=r['admitted'], dev_admit=r['dev']['admit_measure']['rate'], R1=(p['plus']['R1'] + p['minus']['R1']) / 2,
                               R2_plus=p['plus']['R2'], R2_minus=p['minus']['R2'], R2N_plus=R2N['plus'], R2N_minus=R2N['minus'], R2N_alt=p['alt'] and p['alt']['R_last'],
                               D=D, D_plus=p['plus']['D'], D_minus=p['minus']['D'], state=state, instr=instr,
                               peval_step1_target=p['plus'].get('peval_step1_target'), peval_step1_source=p['plus'].get('peval_step1_source'), paths=p)
            adm = [x for x in rows.values() if not x.get('missing') and (v == 'PConly' or x['admitted'])]
            verdict = ('incomplete' if any(x.get('missing') for x in rows.values()) else 'not learned' if len(adm) < 2 else 'H-label-state' if sum(x['state'] for x in adm) >= 2 else 'H-label-instr' if sum(x['instr'] for x in adm) >= 2 else 'mixed')
            out[f'{bb}/{d}/{v}/{b}'] = dict(branch=v, beta=None if b == 'bNone' else float(b[1:]), n_admitted=len(adm), seeds=rows, verdict=verdict, descriptive=v == 'PConly')
    return out


def pc_decision(cells):
    st = lambda v, b: sum(1 for k, c in cells.items() if c['branch'] == v and c['beta'] == b and c['verdict'] == 'H-label-state')
    can = any(st(v, b) >= 2 for v in ('PC1', 'PCU4') for b in PC_BETAS_)
    none = not any(c['verdict'] == 'H-label-state' for c in cells.values() if c['branch'] in ('PC1', 'PCU4'))
    return dict(decision='can' if can else 'cannot' if none else 'mixed', state_combos={f'{v}/b{b:g}': st(v, b) for v in ('PC1', 'PCU4') for b in PC_BETAS_})


PC_BETAS_ = (0.1, 1.0, 10.0)


def tfb_unit(bb_list):
    out = {}
    for bb in bb_list:
        tf = ROOT / f'results/train11_{bb}_TFB.json'
        if not tf.exists(): continue
        tr = read(tf); g = defaultdict(lambda: defaultdict(dict))
        for key, r in tr.items():
            if key.startswith('_'): continue
            v, d, b, s = key.split('/'); g[(v, d)][float(b[1:])][s] = r
        for (v, d), betas in g.items():
            per = {}
            for beta, seeds in sorted(betas.items()):
                rows = {}
                for s, r in seeds.items():
                    nm = f'{v}_b{beta:g}_{s}'; p = {path: pstats(bb, d, nm, path) for path in ('plus', 'minus')}
                    if p['plus'] is None or p['minus'] is None: rows[s] = dict(missing=True, admitted=r['admitted']); continue
                    D = meanD(p); both = bool(min(p[x]['R_last'] for x in ('plus', 'minus')) >= .90)
                    rows[s] = dict(admitted=r['admitted'], descriptive=not r['admitted'], dev_admit=r['dev']['admit_measure']['rate'], updates=r['updates'],
                                   R1=(p['plus']['R1'] + p['minus']['R1']) / 2, R2=(p['plus']['R2'] + p['minus']['R2']) / 2,
                                   R2N_plus=p['plus']['R_last'], R2N_minus=p['minus']['R_last'], D=D, D_plus=p['plus']['D'], D_minus=p['minus']['D'],
                                   both_paths=both, state=bool(both and D is not None and D <= .20), paths=p)
                adm = [x for x in rows.values() if x['admitted'] and not x.get('missing')]
                per[f'{beta:g}'] = dict(seeds=rows, n_admitted=len(adm), judged=len(adm) >= 2, n_both=sum(x['both_paths'] for x in adm), n_state=sum(x['state'] for x in adm))
            judged = [x for x in per.values() if x['judged']]
            miss = any(x.get('missing') for b in per.values() for x in b['seeds'].values())
            verdict = ('incomplete' if miss else 'not learned' if not judged else 'H-tf-state' if any(x['n_state'] >= 2 for x in judged) else 'H-tradeoff' if not any(x['n_both'] >= 2 for x in judged) else 'mixed')
            out[f'{bb}/{d}/{v}'] = dict(betas=per, verdict=verdict, judged_betas=[b for b, x in per.items() if x['judged']])
    return out


def g11():
    g = {}
    for bb in BBS:
        for d in ('weekday', 'month'):
            p = {x: pstats(bb, d, 'RRR16', x) for x in ('plus', 'minus')}
            g[f'{bb}/{d}'] = dict(R2N=p['plus'] and p['plus']['R_last'], R2N_minus=p['minus'] and p['minus']['R_last'], worlds=p['plus'] and p['plus']['worlds'],
                                  holds=bool(p['plus'] and p['plus']['R_last'] >= .95))
    g['holds'] = all(v['holds'] for v in g.values()); return g


def fa_unit():
    out = {}
    for bb, d in FA_COMBOS_:
        N = N_(d); ranks = fa_ranks_(bb, d); cell = {}
        for v in ('FAaa', 'FAas', 'FAsa', 'FAss', 'FAw'):
            for r in ranks:
                p = {x: pstats(bb, d, f'{v}{r}', x) for x in ('plus', 'minus')}; cell[f'{v}{r}'] = {x: p[x] and p[x]['R_last'] for x in ('plus', 'minus')}
        g = lambda v: cell[f'{v}{N - 1}']
        if any(g(v)[x] is None for v in ('FAas', 'FAss', 'FAaa') for x in ('plus', 'minus')): verdict = 'missing'
        elif all(g('FAas')[x] <= .50 and g('FAss')[x] >= .95 for x in ('plus', 'minus')): verdict = 'H-fit'
        elif all(g('FAas')[x] >= .95 and g('FAaa')[x] <= .50 for x in ('plus', 'minus')): verdict = 'H-apply'
        else: verdict = 'mixed'
        out[f'{bb}/{d}'] = dict(N=N, r=N - 1, ranks=ranks, R2N=cell, verdict=verdict)
    vs = [c['verdict'] for c in out.values()]
    unit = 'H-fit' if vs.count('H-fit') >= 3 else 'H-apply' if vs.count('H-apply') >= 3 else 'mixed'
    o = {}
    for r in (11, 12, 16):
        for v in ('RKslot', 'FAas', 'RKfull'):
            p = {x: pstats('t5', S.ORD, f'ORD_{v}{r}', x) for x in ('plus', 'minus')}; o[f'{v}{r}'] = {x: p[x] and p[x]['R_last'] for x in ('plus', 'minus')}
    return dict(combos=out, unit=unit, counts={h: vs.count(h) for h in set(vs)}, ORD_t5_descriptive=o)


from lib11 import FA_COMBOS as FA_COMBOS_, fa_ranks as fa_ranks_, dx_verdict


def cons_unit():
    out = {}
    for bb in BBS:
        f = ROOT / f'results/cons_{bb}.json'
        if not f.exists(): continue
        c = read(f); gw = c['G_wm']; ev = all(v['R2N'] >= .95 for v in gw.values()); fams = {}
        for fam, rec in c['families'].items():
            S_ = list(rec['seeds'].values()); need = 1 if len(S_) == 1 else 2
            st = sum(x['R_het'][23] >= .90 for x in S_); ins = sum(x['R_het'][2] <= .20 for x in S_)
            verdict = 'not evaluable (G-wm)' if not ev else 'H-het-state' if st >= need else 'H-het-instr' if ins >= need else 'mixed'
            fams[fam] = dict(seeds=rec['seeds'], verdict=verdict, R_het2=[x['R_het'][1] for x in S_], R_het3=[x['R_het'][2] for x in S_], R_het24=[x['R_het'][23] for x in S_])
        out[bb] = dict(G_wm=gw, evaluable=ev, families=fams)
    return out


def ds_unit():
    out = {}; bad = []
    for bb in BBS:
        f = ROOT / f'results/ds_{bb}.json'
        if not f.exists(): continue
        r = read(f)
        for d, E in r.items():
            if d in ('resources', 'seconds'): continue
            for k, v in E.items():
                if k.startswith('clean/'): continue
                name, strat, path = k.split('/'); out[f'{bb}/{d}/{name}/{strat}/{path}'] = dict(R2=v['R'][1], R_last=v['R'][-1], steps=len(v['R']))
                if strat == 'beam4' and name.startswith('C1') and v['R'][1] > .20: bad.append(f'{bb}/{d}/{name}/{path}: C1 R_2 {v["R"][1]:.3f} > 0.20 (beam 4)')
                if strat == 'beam4' and not name.startswith('C1'):
                    gr = E.get(f'{name}/greedy/{path}')
                    if gr and gr['R'][-1] >= .90 and v['R'][-1] < .90: bad.append(f'{bb}/{d}/{name}/{path}: greedy {gr["R"][-1]:.3f} >= 0.90, beam 4 {v["R"][-1]:.3f}')
    return dict(chains=out, violations=bad, verdict=('H-ds-same' if not bad else 'depends on the decoding strategy') if out else 'missing')


def dx_unit():
    o = {}
    fa = ROOT / 'results/dx_a.json'
    if fa.exists(): a = read(fa); o['D_probe'] = a['verdicts']['probe']; o['D_equal'] = a['verdicts']['equal']; o['misplaced'] = a.get('misplaced')
    cells = {}
    for bb in BBS:
        fb = ROOT / f'results/dx_b_{bb}.json'
        if fb.exists(): cells.update(read(fb)['cells'])
    if cells:
        o['D_re'] = dx_verdict({k: v['D_re'] if v['evaluable'] else None for k, v in cells.items()}, {k: v['ce'] for k, v in cells.items()})
        o['D_re_not_evaluable'] = sorted(k for k, v in cells.items() if not v['evaluable'])
    return o


EXPECT = dict(
    PC='PC-U4: H-label-state in >= 2 of 3 combinations at beta 1 and at beta 10; PC1 beta 10 BART weekday H-label-state; beta 0.1: PC1 and PC-U4 H-label-instr',
    TFB='all four (objective, combination) H-tradeoff', FA='H-fit', CONS='RRR-16, S-RRR, C3-U4 H-het-state; C1 H-het-instr; C1 R_het(2) none',
    DS='H-ds-same', DX='D_probe, D_equal, D_re all H-dx-robust')


def classify(o):
    """Rule 8: every locked test -> as expected / against expectation / no expectation."""
    L = []; add = lambda t, v, e: L.append(dict(test=t, verdict=v, expected=e, cls='no expectation' if e is None else 'as expected' if v == e else 'against expectation'))
    pc = o.get('PC', {}).get('cells', {})
    for b in (1.0, 10.0):
        n = sum(1 for c in pc.values() if c['branch'] == 'PCU4' and c['beta'] == b and c['verdict'] == 'H-label-state')
        add(f'PC-U4 beta {b:g}: >= 2 of 3 combinations H-label-state', f'{n} of 3', '>= 2 of 3'); L[-1]['cls'] = 'as expected' if n >= 2 else 'against expectation'
    for k, c in pc.items():
        if c['descriptive']: continue
        bb, d, v, b = k.split('/'); e = 'H-label-instr' if c['beta'] == 0.1 else 'H-label-state' if (v, bb, d, c['beta']) == ('PC1', 'bart', 'weekday', 10.0) else None
        if (v == 'PCU4' and c['beta'] in (1.0, 10.0)): e = None              # covered by the >= 2-of-3 expectation above
        add(f'PC cell {k}', c['verdict'], e)
    if 'PC' in o: add('PC unit decision', o['PC']['decision']['decision'], None)
    for k, c in o.get('TFB', {}).items(): add(f'TFB {k}', c['verdict'], 'H-tradeoff')
    if 'FA' in o:
        add('FA unit', o['FA']['unit'], 'H-fit')
        for k, c in o['FA']['combos'].items(): add(f'FA {k} (r = N-1)', c['verdict'], 'H-fit')
    for bb, c in o.get('CONS', {}).items():
        for fam, x in c['families'].items(): add(f'CONS {bb}/{fam}', x['verdict'], 'H-het-instr' if fam == 'C1' else 'H-het-state')
    if 'DS' in o and o['DS']['verdict'] != 'missing': add('DS (beam 4)', o['DS']['verdict'], 'H-ds-same')
    for x in ('D_probe', 'D_equal', 'D_re'):
        if x in o.get('DX', {}): add(f'DX {x}', o['DX'][x]['verdict'], 'H-dx-robust')
    return L


def main():
    require_slurm()
    if '--dev' in sys.argv:
        lib11.SHARDS = ROOT / 'local/dev/shards'; o = dict(PC=dict(cells=pc_unit(BBS)), TFB=tfb_unit(BBS)); o['PC']['decision'] = pc_decision(o['PC']['cells'])
        for c in list(o['PC']['cells'].values()) + list(o['TFB'].values()): c['dev_distinguishable'] = c['verdict'] not in ('mixed', 'not learned')
        o['note'] = ('dev decoding requested by the lead after the latent pre-check (DEVIATIONS 7); nothing is changed on its basis (design rule 1); '
                     'a test whose dev verdict is mixed is labelled indistinguishable on dev and still run'); o['classification_on_dev'] = classify(o)
        dump(ROOT / 'results/devdec11.json', o)
        for k, c in o['PC']['cells'].items(): print('dev PC', k, c['verdict'], c['n_admitted'], flush=True)
        for k, c in o['TFB'].items(): print('dev TFB', k, c['verdict'], c['judged_betas'], flush=True)
        print('dev PC decision', o['PC']['decision'], flush=True); return
    assert lib11.lock_ok()
    if '--gate' in sys.argv:
        g = g11(); dump(ROOT / 'results/g11_0.json', g); print('G11_0', json.dumps(g), flush=True); return
    o = dict(G11_0=g11(), PC=dict(cells=pc_unit(BBS)), TFB=tfb_unit(BBS), FA=fa_unit(), CONS=cons_unit(), DS=ds_unit(), DX=dx_unit(),
             WL={f.stem: read(f)['families'] for f in sorted((ROOT / 'results').glob('wl_*_confirm*.json'))})
    o['PC']['decision'] = pc_decision(o['PC']['cells']); o['expectations'] = EXPECT; o['classification'] = classify(o)
    o['class_counts'] = {c: sum(x['cls'] == c for x in o['classification']) for c in ('as expected', 'against expectation', 'no expectation')}
    dump(ROOT / 'results/predictions.json', o); print(json.dumps(o['class_counts']), flush=True)


if __name__ == '__main__':
    main()
