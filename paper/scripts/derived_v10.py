"""v10 derivations for build_claims.py (CL29-CL37 and the cross-cell ST ranges; INTEGRATION_v10 sections 2, 3 and 8).
Every function reads the merged v10 results (experiments/composability_mechanisms_v9/results) only."""
import numpy as np
from common import read

D10 = 'experiments/composability_mechanisms_v9'
P10 = f'{D10}/results/predictions.json'; PB10 = f'{D10}/results/pb_analysis.json'; DA10 = f'{D10}/results/da.json'; DR10 = f'{D10}/results/dr.json'
HP10 = [f'{D10}/results/hp_{bb}.json' for bb in ('bart', 't5')]; HS10 = [f'{D10}/results/hp_src_{bb}.json' for bb in ('bart', 't5')]
RD10 = [f'{D10}/results/tf_resid_{bb}_dev.json' for bb in ('bart', 't5')]
CVB10 = [f'{D10}/results/train10_{bb}_CVbest.json' for bb in ('bart', 't5')]
ST10 = f'{D10}/results/st.json'; ST2 = f'{D10}/results/st2.json'
NDOM = {'weekday': 7, 'month': 12}
PB_POPS = (('main/bart', 'state'), ('main/t5', 'state'), ('nat/bart', 'all'), ('nat/t5', 'all'), ('g9b/t5_9b', 'all'))

P = lambda: read(P10)
_seeds = lambda u: [(k, s, x) for k, v in P()[u].items() for s, x in v['seeds'].items()]
_pp = lambda x, ps=('plus', 'minus'): [x['paths'][p] for p in ps]
_best = lambda: _seeds('CVbest')
_cv = lambda: [(k, s, x) for k, s, x in _seeds('CV') if not k.endswith('CVst')]
_adm = lambda: [(k, s, x) for k, v in P()['TF'].items() for s, x in v['seeds'].items() if x['admitted']]
_ci = lambda: [(k, s, x) for k, s, x in _adm() if not k.endswith('TFcycU')]
_inv = lambda bb: [x['R2N_alt'] for k, s, x in _adm() if k.startswith(bb + '/') and k.endswith('TFinv')]
_c1o = lambda: [x for bb, r in P()['ORD'].items() for x in r['ORDC1']['seeds'].values()]
_c3o = lambda: [x for bb, r in P()['ORD'].items() for x in r['ORDC3U4']['seeds'].values()]
_J = lambda: [v for v in P()['RK'].values() if v['judged']]


def _rstar(c, fit):
    rs = sorted(int(n[len('RK' + fit):]) for n in c if n.startswith('RK' + fit)); ok = [r for r in rs if (c[f'RK{fit}{r}']['R2N'] or 0) >= .95]
    return min(ok) if ok else None


def _slot_below(rel):
    return max(x['R2N'] for v in P()['RK'].values() for n, x in v['cells'].items() if n.startswith('RKslot') and rel(int(n[6:]), v['N']))


def _pb(fn, pred, key):
    pb = read(PB10); return fn(key(pb[p][g][pred]) for p, g in PB_POPS)


def _hp_pool(files, objs, field, tsel):
    v = []
    for f in files:
        for k, o in read(f).items():
            if not isinstance(o, dict): continue
            d, name = k.split('/')
            if name not in objs: continue
            for L in o[field].values(): v += [x for i, x in enumerate(L) if tsel(i + 1, NDOM[d])]
    return float(np.median(v))


def _hp_max(objs, sel=lambda k: True, dom=None, bbs=('bart', 't5')):
    return max(x for f, bb in zip(HP10, ('bart', 't5')) if bb in bbs for k, o in read(f).items() if isinstance(o, dict) and k.split('/')[1] in objs
               and (dom is None or k.split('/')[0] == dom) for kk, L in o['median'].items() if sel(int(kk)) for x in L)


def _chord_ref():
    cells = {}
    for f, bb in zip(HS10, ('bart', 't5')):
        for k, o in read(f).items():
            if isinstance(o, dict):
                for kk, L in o['chord'].items():
                    for i, x in enumerate(L): cells[bb, k.split('/')[0], kk, i] = x
    return float(np.median(list(cells.values())))


def _instr_d():
    D = [x['paths'][p]['D'] for k, s, x in _best() + _adm() for p in ('plus', 'minus', 'alt')] + [p['D'] for x in _c1o() for p in _pp(x)]
    return D


def _st_range(keys, fn):
    st = read(ST2); return fn(st[k]['value'] for k in keys)


ST_S_C1 = [f'S/{c}/C1_R2' for c in ('bart/weekday', 'bart/month', 't5/month')]
ST_S_C3 = [f'S/{c}/C3U4_R2N' for c in ('bart/weekday', 'bart/month', 't5/month')]
ST_G_C1 = [f'g9b/{d}/C1_R2' for d in ('weekday', 'month')]
ST_G_C3 = [f'g9b/{d}/C3U4_R2N' for d in ('weekday', 'month')]

DERIVED_V10 = {
    # CL29
    'v10_best_r1_min': (lambda: min(p['R1'] for _, _, x in _best() for p in _pp(x)), [P10]),
    'v10_best_r2_max': (lambda: max(p['R2'] for _, _, x in _best() for p in _pp(x)), [P10]),
    'v10_best_d_min': (lambda: min(p['D'] for _, _, x in _best() for p in _pp(x)), [P10]),
    'v10_best_seeds': (lambda: len(_best()), [P10]),
    'v10_best_cells': (lambda: len(P()['CVbest']), [P10]),
    'v10_best_lr': (lambda: (lambda s: s.pop() if len(s) == 1 else None)({read(f)[f'select/CVbest/{d}']['lr'] for f in CVB10 for d in NDOM}), CVB10),
    'v10_c1_lr': (lambda: min(float(g.split('_')[0][2:]) for f in CVB10 for d in NDOM for g in read(f)[f'select/CVbest/{d}']['grid']) / 10, CVB10),
    'v10_def_plus_max': (lambda: max(x['paths']['plus']['R1'] for k, s, x in _cv() if k.startswith('bart/')), [P10]),
    'v10_def_minus_min': (lambda: min(x['paths']['minus']['R1'] for k, s, x in _cv() if k.startswith('bart/')), [P10]),
    'v10_def_t5_max': (lambda: max(p['R1'] for k, s, x in _cv() if k.startswith('t5/') for p in _pp(x)), [P10]),
    'v10_st_max': (lambda: max(p['R1'] for k, s, x in _seeds('CV') if k.endswith('CVst') for p in _pp(x)), [P10]),
    # CL30
    'v10_tf_cells': (lambda: sum(1 for v in P()['TF'].values() if v['admitted'] > 0), [P10]),
    'v10_tf_r2n_max': (lambda: max(x['R2N'] for _, _, x in _adm()), [P10]),
    'v10_tf_r1_min': (lambda: min(x['paths']['plus']['R1'] for _, _, x in _ci()), [P10]),
    'v10_tf_r2_max': (lambda: max(x['paths']['plus']['R2'] for _, _, x in _ci()), [P10]),
    'v10_tf_d_min': (lambda: min(x['D'] for _, _, x in _ci()), [P10]),
    'v10_tf_resid_max': (lambda: max(e['rel_median'] for f in RD10 for e in read(f)['editors'].values() if e['admitted']), RD10),
    'v10_inv_alt_bart_lo': (lambda: min(_inv('bart')), [P10]), 'v10_inv_alt_bart_hi': (lambda: max(_inv('bart')), [P10]),
    'v10_inv_alt_t5_lo': (lambda: min(_inv('t5')), [P10]), 'v10_inv_alt_t5_hi': (lambda: max(_inv('t5')), [P10]),
    'v10_cycu_t5_r2': (lambda: min(x['paths']['plus']['R2'] for k, s, x in _adm() if k.startswith('t5/') and k.endswith('TFcycU')), [P10]),
    'v10_cycu_bart_adm': (lambda: sum(v['admitted'] for k, v in P()['TF'].items() if k.startswith('bart/') and k.endswith('TFcycU')), [P10]),
    'v10_cycu_bart_tried': (lambda: sum(len(v['seeds']) for k, v in P()['TF'].items() if k.startswith('bart/') and k.endswith('TFcycU')), [P10]),
    # CL31
    'v10_slot_cells': (lambda: sum(1 for v in P()['RK'].values() if _rstar(v['cells'], 'slot') == v['N'] - 1), [P10]),
    'v10_slot_below_max': (lambda: _slot_below(lambda r, N: r <= N - 2), [P10]),
    'v10_slot_nm2_max': (lambda: _slot_below(lambda r, N: r == N - 2), [P10]),
    'v10_rk_judged': (lambda: len(_J()), [P10]),
    'v10_rk_tokens': (lambda: sum(v['verdict'] == 'H-tokens' for v in _J()), [P10]),
    'v10_rk_t5_month_full': (lambda: P()['RK']['t5/month']['cells']['RKfull11']['R2N'], [P10]),
    # CL32
    'v10_fund_cells': (lambda: P()['RK_fund']['judged_cells'], [P10]), 'v10_fund_n': (lambda: P()['RK_fund']['fund_smallest'], [P10]),
    'v10_rho1_lo': (lambda: min(v['rho_full_at_N_minus_1']['1'] for v in _J()), [P10]), 'v10_rho1_hi': (lambda: max(v['rho_full_at_N_minus_1']['1'] for v in _J()), [P10]),
    'v10_rho_other_min': (lambda: min(x for v in _J() for k, x in v['rho_full_at_N_minus_1'].items() if k != '1'), [P10]),
    # CL33
    'v10_ord_c1_r1': (lambda: min(p['R1'] for x in _c1o() for p in _pp(x)), [P10]),
    'v10_ord_c1_r2': (lambda: max(p['R2'] for x in _c1o() for p in _pp(x)), [P10]),
    'v10_ord_c1_d': (lambda: min(p['D'] for x in _c1o() for p in _pp(x)), [P10]),
    'v10_ord_rrr_bart': (lambda: min(P()['ORD']['bart']['RRR16'][k] for k in ('R6_plus', 'R6_minus')), [P10]),
    'v10_ord_rrr_t5': (lambda: max(P()['ORD']['t5']['RRR16'][k] for k in ('R6_plus', 'R6_minus')), [P10]),
    'v10_ord_rrr_t5_r1': (lambda: min(P()['ORD']['t5']['RRR16']['paths'][p]['R1'] for p in ('plus', 'minus')), [P10]),
    'v10_ord_rrr_t5_d': (lambda: max(P()['ORD']['t5']['RRR16']['paths'][p]['D'] for p in ('plus', 'minus')), [P10]),
    'v10_ord_c3_med': (lambda: min(r['ORDC3U4']['median'][k] for r in P()['ORD'].values() for k in ('R6_plus', 'R6_minus')), [P10]),
    'v10_ord_c3_min': (lambda: min(min(x['R6_plus'], x['R6_minus']) for x in _c3o()), [P10]),
    # CL34
    'v10_pb_dev_gain_lo': (lambda: _pb(min, 'dev', lambda r: -r['minus_main']['diff']), [PB10]),
    'v10_pb_dev_gain_hi': (lambda: _pb(max, 'dev', lambda r: -r['minus_main']['diff']), [PB10]),
    'v10_pb_probe_9b': (lambda: read(PB10)['g9b/t5_9b']['all']['probe']['minus_main']['diff'], [PB10]),
    'v10_pb_probe_absmax': (lambda: max(abs(read(PB10)[p][g]['probe']['minus_main']['diff']) for p, g in PB_POPS[:4]), [PB10]),
    'v10_pb_step1_lo': (lambda: _pb(min, 'naive', lambda r: -r['minus_main']['diff']), [PB10]),
    'v10_pb_step1_hi': (lambda: _pb(max, 'naive', lambda r: -r['minus_main']['diff']), [PB10]),
    'v10_pb_main_lo': (lambda: _pb(min, 'main', lambda r: r['agreement']), [PB10]),
    'v10_pb_main_hi': (lambda: _pb(max, 'main', lambda r: r['agreement']), [PB10]),
    # CL35
    'v10_hp_state_max': (lambda: _hp_max(('RRR16', 'C3U4')), HP10),
    'v10_hp_lbart_low': (lambda: _hp_max(('LoReFTC3U4',), lambda k: k <= 2, 'month', ('bart',)), HP10),
    'v10_hp_lbart_high': (lambda: _hp_max(('LoReFTC3U4',), lambda k: k >= 3, 'month', ('bart',)), HP10),
    'v10_hp_lt5_fund': (lambda: _hp_max(('LoReFTC3U4',), lambda k: k == 1, 'month', ('t5',)), HP10),
    'v10_hp_c1_med': (lambda: _hp_pool(HP10, ('C1',), 'median', lambda t, N: t >= 2), HP10),
    'v10_hp_c1_end': (lambda: _hp_pool(HP10, ('C1',), 'median', lambda t, N: t == 2 * N), HP10),
    'v10_hp_cyc_other': (lambda: _hp_pool(HP10, ('TFcyc', 'TFcycU'), 'median', lambda t, N: t >= 2 and t % N), HP10),
    'v10_hp_cyc_mult': (lambda: _hp_pool(HP10, ('TFcyc', 'TFcycU'), 'median', lambda t, N: t % N == 0), HP10),
    'v10_hp_inv_med': (lambda: _hp_pool(HP10, ('TFinv',), 'median', lambda t, N: t >= 2), HP10),
    'v10_hp_inv_end': (lambda: _hp_pool(HP10, ('TFinv',), 'median', lambda t, N: t == 2 * N), HP10),
    'v10_src_c1': (lambda: _hp_pool(HS10, ('C1',), 's_median', lambda t, N: t >= 1), HS10),
    'v10_src_cyc': (lambda: _hp_pool(HS10, ('TFcyc', 'TFcycU'), 's_median', lambda t, N: t >= 1), HS10),
    'v10_src_inv': (lambda: _hp_pool(HS10, ('TFinv',), 's_median', lambda t, N: t >= 1), HS10),
    'v10_src_cvbest': (lambda: _hp_pool(HS10, ('CVbest',), 's_median', lambda t, N: t >= 1), HS10),
    'v10_chord_ref': (_chord_ref, HS10),
    'v10_cvbest_d_med': (lambda: _hp_pool(HS10, ('CVbest',), 'd_median', lambda t, N: t >= 2), HS10),
    # CL36
    'v10_instr_d_min': (lambda: min(_instr_d()), [P10]), 'v10_instr_paths': (lambda: len(_instr_d()), [P10]),
    # CL37
    'v10_dr_conditions': (lambda: len(read(DR10)['conditions']), [DR10]),
    # ST cross-cell ranges (CL18, CL24)
    'st_s_c1_max': (lambda: _st_range(ST_S_C1, max), [ST2]), 'st_s_c1_min': (lambda: _st_range(ST_S_C1, min), [ST2]),
    'st_s_c3_max': (lambda: _st_range(ST_S_C3, max), [ST2]), 'st_s_c3_min': (lambda: _st_range(ST_S_C3, min), [ST2]),
    'st_s_cells': (lambda: len(ST_S_C1), [ST2]),
    'st_g_c1_max': (lambda: _st_range(ST_G_C1, max), [ST2]), 'st_g_c1_min': (lambda: _st_range(ST_G_C1, min), [ST2]),
    'st_g_c3_max': (lambda: _st_range(ST_G_C3, max), [ST2]), 'st_g_c3_min': (lambda: _st_range(ST_G_C3, min), [ST2]),
    'st_g_cells': (lambda: len(ST_G_C1), [ST2]),
}
