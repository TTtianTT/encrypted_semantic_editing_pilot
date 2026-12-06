"""Derived values of the twelfth round (composability_mechanisms_v11), for build_claims.py.

Each entry maps a derived name to (function, [source files]). Written by the lead in round 10 and checked against the result files
of the v12 lock (tag v12-lock) before use. Units: WS (warm starts, CL47), MP (minus path and latent screen, CL48), DXP (other
readouts on the label-target cells, CL49), CONS2 (two attributes over 2N steps each, CL50).
"""
from common import read

E12 = 'experiments/composability_mechanisms_v11/results'
P12 = f'{E12}/predictions.json'
WS12 = {bb: f'{E12}/ws_{bb}.json' for bb in ('bart', 't5')}
C212 = {bb: f'{E12}/cons2_{bb}.json' for bb in ('bart', 't5')}
WSS12 = f'{E12}/ws_screen.json'      # B37 (round 11): post hoc, descriptive latent screen of the WS editors
BB = ('bart', 't5')
NO_STATE_OBJ = ('WS-C1', 'WS-C1U4', 'WS-PC1')   # no constraint term
PATHS = ('plus', 'minus', 'alt')


def _tests(prefix):
    return {k: t for k, t in read(P12)['tests'].items() if k.startswith(prefix)}


def _ws(objs=None, bbs=BB, alpha=1.0):
    """Admitted WS editors (alpha 1 unless stated) as (backbone, record) pairs."""
    for bb in bbs:
        for e in read(WS12[bb])['editors'].values():
            if e['alpha'] == alpha and e['admitted'] and (objs is None or e['objective'] in objs):
                yield bb, e


def _ws_r(objs, paths, fn, bbs=BB):
    return fn(e['chains'][p]['R2N'] for bb, e in _ws(objs, bbs) for p in paths)


def _ws_verdicts(v):
    """Objectives whose verdict is v on both backbones."""
    t = _tests('WS/')
    objs = {k.split('/')[1] for k in t}
    return sum(1 for o in objs if all(t[f'WS/{o}/{bb}']['verdict'] == v for bb in BB))


def _ws_inplane(objs, fn, bbs=BB):
    return fn(e['wl']['slot_in_plane'] for bb, e in _ws(objs, bbs))


def _ws_ref_inplane(fn):
    return fn(read(WS12[bb])['rrr16']['wl']['slot_in_plane'] for bb in BB)


def _mp(key):
    return read(P12)['tests']['MP/screen']['detail'][key]


def _mp_fail_cells():
    return {k: v for k, v in read(P12)['tests']['MP/screen']['cells'].items() if v['decoded'] < .90}


def _mp_fail_domain(domains):
    return sum(1 for k in _mp_fail_cells() if k.split('/')[1] in domains)


def _mp_missed():
    return [v for v in _mp_fail_cells().values() if v['predicted'] >= .90]


def _ws_screen_fail():
    """B37: alpha-1 WS editors, both backbones, one-way plus and minus paths, (editor, path) pairs whose decoded R_2N < 0.90."""
    return [v for B in read(WSS12)['backbones'].values() for c in B.values() if c['alpha'] == 1.0
            for p, v in c['paths'].items() if p in ('plus', 'minus') and v['R2N_decoded'] < .90]


def _dxp(x):
    return read(P12)['tests'][f'DXP/{x}']['detail']


def _c2_decode(fams, fn, bbs=BB, pats=('pp', 'mm', 'pm'), skip=()):
    """R after the last step (48) of two-attribute chains; cell value under 'R_het' (last entry when a curve)."""
    vals = []
    for bb in bbs:
        for k, c in read(C212[bb])['cells'].items():
            fam, seed, pat = k.split('/')
            if fam in fams and pat in pats and (bb, fam, pat) not in skip:
                r = c['R_het']
                vals.append(r[-1] if isinstance(r, list) else r)
    return fn(vals)


def _c2_read(fams, attr, fn, bbs=BB, pats=('pp', 'mm', 'pm')):
    return fn(c['reader'][-1][attr] if isinstance(c['reader'], list) else c['reader'][attr]
              for bb in bbs for k, c in read(C212[bb])['cells'].items()
              if k.split('/')[0] in fams and k.split('/')[2] in pats)


def _c2_cls(cls):
    return sum(1 for t in _tests('CONS2/').values() if t['cls'] == cls)


def _ws_ce_orders(obj):
    """Orders of magnitude by which the training cross-entropy fell (first update to the mean of the last 50), min over seeds and
    backbones, rounded down (ws_train_<bb>.json, alpha 1)."""
    import math
    vals = [math.log10(e['train_ce']['first'] / e['train_ce']['last_k'])
            for bb in BB for k, e in read(f'{E12}/ws_train_{bb}.json').items()
            if '/' in k and e.get('objective') == obj and e.get('alpha') == 1.0]
    return math.floor(min(vals))


DERIVED_V12 = {
    # round totals (CL38)
    'v12_tests': (lambda: read(P12)['n_tests'], [P12]),
    'v12_as_expected': (lambda: read(P12)['counts']['as expected'], [P12]),
    'v12_against': (lambda: read(P12)['counts']['against expectation'], [P12]),
    'v12_none': (lambda: read(P12)['counts']['no expectation'], [P12]),
    # CL47 WS
    'v12_ws_leave_objs': (lambda: _ws_verdicts('H-ws-leave'), [P12]),
    'v12_ws_seeds': (lambda: min(sum(1 for bb2, e in _ws((o,), (bb,))) for o in NO_STATE_OBJ + ('WS-TFcyc', 'WS-TFinv') for bb in BB), list(WS12.values())),
    'v12_ws_r1_min': (lambda: min(e['chains'][p]['R1'] for bb, e in _ws() for p in PATHS), list(WS12.values())),
    'v12_ws_d_max': (lambda: max(e['chains']['D'] for bb, e in _ws()), list(WS12.values())),
    'v12_ws_nostate_max': (lambda: _ws_r(NO_STATE_OBJ, PATHS, max), list(WS12.values())),
    'v12_ws_tfcyc_oneway_min': (lambda: _ws_r(('WS-TFcyc',), ('plus', 'minus'), min), list(WS12.values())),
    'v12_ws_tfcyc_alt_max': (lambda: _ws_r(('WS-TFcyc',), ('alt',), max), list(WS12.values())),
    'v12_ws_tfinv_oneway_max': (lambda: _ws_r(('WS-TFinv',), ('plus', 'minus'), max), list(WS12.values())),
    'v12_ws_tfinv_alt_t5_lo': (lambda: _ws_r(('WS-TFinv',), ('alt',), min, ('t5',)), [WS12['t5']]),
    'v12_ws_tfinv_alt_t5_hi': (lambda: _ws_r(('WS-TFinv',), ('alt',), max, ('t5',)), [WS12['t5']]),
    'v12_ws_tfinv_alt_bart_max': (lambda: _ws_r(('WS-TFinv',), ('alt',), max, ('bart',)), [WS12['bart']]),
    'v12_ws_c1_inplane_max': (lambda: _ws_inplane(('WS-C1',), max), list(WS12.values())),
    'v12_ws_ref_inplane_lo': (lambda: _ws_ref_inplane(min), list(WS12.values())),
    'v12_ws_ref_inplane_hi': (lambda: _ws_ref_inplane(max), list(WS12.values())),
    'v12_ws_alpha_half_max': (lambda: max(e['chains'][p]['R2N'] for bb in BB for e in read(WS12[bb])['editors'].values()
                                          if e['alpha'] == .5 for p in PATHS), list(WS12.values())),
    # CL48 MP (locked population: plus-composing state-supervised seed-cells with a vote readout)
    'v12_mp_pop': (lambda: _mp('non_composing') + _mp('composing'), [P12]),
    'v12_mp_fail': (lambda: _mp('non_composing'), [P12]),
    'v12_mp_caught': (lambda: _mp('noncomposing_predicted_below'), [P12]),
    'v12_mp_composing': (lambda: _mp('composing'), [P12]),
    'v12_mp_composing_ok': (lambda: _mp('composing_predicted_above'), [P12]),
    'v12_mp_fail_month_hour': (lambda: _mp_fail_domain(('month', 'hour')), [P12]),
    'v12_mp_missed_min_dec': (lambda: min(v['decoded'] for v in _mp_missed()), [P12]),
    'v12_mp_missed_max_dec': (lambda: max(v['decoded'] for v in _mp_missed()), [P12]),
    'v12_mp_all_fail': (lambda: read(P12)['mp_descriptive']['non_composing'], [P12]),
    'v12_mp_all_caught': (lambda: read(P12)['mp_descriptive']['noncomposing_predicted_below'], [P12]),
    'v12_mp_all_composing': (lambda: read(P12)['mp_descriptive']['composing'], [P12]),
    'v12_mp_all_composing_ok': (lambda: read(P12)['mp_descriptive']['composing_predicted_above'], [P12]),
    # CL49 DXP
    'v12_dxp_n': (lambda: _dxp('re')['evaluable'], [P12]),
    'v12_dxp_probe': (lambda: _dxp('probe')['flagged'], [P12]),
    'v12_dxp_equal': (lambda: _dxp('equal')['flagged'], [P12]),
    'v12_dxp_re': (lambda: _dxp('re')['flagged'], [P12]),
    # CL50 CONS2 (48 steps, 24 per attribute)
    'v12_c2_state_min': (lambda: _c2_decode(('RRR16', 'SRRR'), min), list(C212.values())),
    'v12_c2_c3_other_min': (lambda: _c2_decode(('C3U4',), min, skip=(('bart', 'C3U4', 'mm'),)), list(C212.values())),
    'v12_c2_c3_mm_bart_lo': (lambda: _c2_decode(('C3U4',), min, ('bart',), ('mm',)), [C212['bart']]),
    'v12_c2_c3_mm_bart_hi': (lambda: _c2_decode(('C3U4',), max, ('bart',), ('mm',)), [C212['bart']]),
    'v12_c2_c1_max': (lambda: _c2_decode(('C1',), max), list(C212.values())),
    'v12_c2_read_rrr_bart_lo': (lambda: _c2_read(('RRR16',), 'weekday', min, ('bart',)), [C212['bart']]),
    'v12_c2_read_rrr_bart_hi': (lambda: _c2_read(('RRR16',), 'weekday', max, ('bart',)), [C212['bart']]),
    'v12_c2_read_srrr_bart_lo': (lambda: _c2_read(('SRRR',), 'weekday', min, ('bart',)), [C212['bart']]),
    'v12_c2_read_srrr_bart_hi': (lambda: _c2_read(('SRRR',), 'weekday', max, ('bart',)), [C212['bart']]),
    'v12_c2_read_srrr_t5_lo': (lambda: _c2_read(('SRRR',), 'weekday', min, ('t5',)), [C212['t5']]),
    'v12_c2_read_srrr_t5_hi': (lambda: _c2_read(('SRRR',), 'weekday', max, ('t5',)), [C212['t5']]),
    'v12_c2_read_rrr_t5_min': (lambda: min(_c2_read(('RRR16',), a, min, ('t5',)) for a in ('weekday', 'month')), [C212['t5']]),
    'v12_c2_read_month_state_min': (lambda: _c2_read(('RRR16', 'SRRR'), 'month', min), list(C212.values())),
    'v12_c2_read_rrr_bart_step1': (lambda: min(c['reader'][0]['weekday'] for k, c in read(C212['bart'])['cells'].items()
                                               if k.startswith('RRR16/')), [C212['bart']]),
    'v12_c2_read_c3_wd_min': (lambda: _c2_read(('C3U4',), 'weekday', min), list(C212.values())),
    'v12_ws_c1_ce_orders': (lambda: _ws_ce_orders('WS-C1'), [f'{E12}/ws_train_{bb}.json' for bb in BB]),
    'v12_c2_against': (lambda: _c2_cls('against expectation'), [P12]),
    # B37 (round 11): WS latent screen, post hoc and descriptive
    'v12_ws_screen_fail': (lambda: len(_ws_screen_fail()), [WSS12]),
    'v12_ws_screen_predok': (lambda: sum(1 for v in _ws_screen_fail() if v['R2N_predicted'] >= .90), [WSS12]),
}
