"""Derived values of the thirteenth round (composability_mechanisms_v12), for build_claims.py.

Each entry maps a derived name to (function, [source files]). Written by the lead in round 13 and checked against the result files
of the v13 lock (tag v13-lock) before use. Units: WS13 (warm starts: WSC positive control, WSP, WSD; WSC-ref descriptive; CL51),
WSS (locked latent screen of the warm starts, CL52), LC (one-way chains to 4N, CL53), ALT (alternating chains of state-supervised
editors, descriptive, CL54), RC (reader controls, descriptive, CL50).
"""
import math
import re

from common import read

E13 = 'experiments/composability_mechanisms_v12/results'
E12 = 'experiments/composability_mechanisms_v11/results'
P13 = f'{E13}/predictions.json'
WS13 = {bb: f'{E13}/ws13_{bb}.json' for bb in ('bart', 't5')}
WS12 = {bb: f'{E12}/ws_{bb}.json' for bb in ('bart', 't5')}
LC13 = {bb: f'{E13}/lc_{bb}.json' for bb in ('bart', 't5')}
ALT13 = {bb: f'{E13}/alt_{bb}.json' for bb in ('bart', 't5')}
RC13 = {bb: f'{E13}/rc_{bb}.json' for bb in ('bart', 't5')}
WSS13 = f'{E13}/wss.json'
REF13 = f'{E13}/wscref.json'
BB = ('bart', 't5')
ONEWAY = ('plus', 'minus')
NO_STATE_12 = ('WS-C1', 'WS-C1U4', 'WS-PC1')       # v12 objectives without a state target or a constraint term
NO_STATE_13 = ('WS-PCU4', 'WS-C1')                 # v13 objectives without a state target


def _tests(prefix=''):
    return {k: t for k, t in read(P13)['tests'].items() if k.startswith(prefix)}


def _count(cls):
    return sum(1 for t in _tests().values() if t['cls'] == cls)


def _ed13(objs=None, doms=None, bbs=BB):
    """Admitted v13 warm-started editors as (backbone, record) pairs."""
    for bb in bbs:
        for e in read(WS13[bb])['editors'].values():
            if e['admitted'] and (objs is None or e['objective'] in objs) and (doms is None or e['domain'] in doms):
                yield bb, e


def _ed12(objs, bbs=BB):
    for bb in bbs:
        for e in read(WS12[bb])['editors'].values():
            if e['alpha'] == 1.0 and e['admitted'] and e['objective'] in objs:
                yield bb, e


def _r(objs, doms, paths, fn, bbs=BB):
    return fn(e['chains'][p]['R2N'] for bb, e in _ed13(objs, doms, bbs) for p in paths)


def _inplane(e):
    return e['wl']['slot_in_plane']


def _dist(e):
    return e['dist_from_init']['plus']['delta']


def _nostate(fn, key):
    vals = [key(e) for bb, e in _ed12(NO_STATE_12)] + [key(e) for bb, e in _ed13(NO_STATE_13)]
    return fn(vals)


def _wsc_t5_month_both_oneway():
    return sum(1 for bb, e in _ed13(('WS-C3U4',), ('month',), ('t5',)) if all(e['chains'][p]['R2N'] >= 0.90 for p in ONEWAY))


def _ref(bb, path, fn):
    return fn(v[path]['R2N'] for k, v in read(REF13)['editors'].items() if k.startswith(bb + '/'))


def _ref_rrr16(fn):
    return fn(read(WS13[bb])['rrr16'][d]['wl']['slot_in_plane'] for bb in BB for d in read(WS13[bb])['rrr16'])


def _wss_pairs():
    for bb, eds in read(WSS13)['backbones'].items():
        for k, e in eds.items():
            for p in ONEWAY:
                d = e['paths'][p]
                yield e['objective'], d['R2N_decoded'], d['R2N_predicted']


def _wss(objective=None, which='fail'):
    out = 0
    for obj, dec, pred in _wss_pairs():
        if objective is not None and obj != objective:
            continue
        if which == 'fail' and dec < 0.90:
            out += 1
        elif which == 'caught' and dec < 0.90 and pred < 0.90:
            out += 1
        elif which == 'missed' and dec < 0.90 and pred >= 0.90:
            out += 1
        elif which == 'composing' and dec >= 0.90:
            out += 1
        elif which == 'composing_ok' and dec >= 0.90 and pred >= 0.90:
            out += 1
    return out


def _lc_units():
    for bb in BB:
        for k, u in read(LC13[bb])['units'].items():
            yield bb, k, u


def _regime(name):
    """Training regime of a state-supervised editor from its unit or family name: unrolled (C3-U4 family) or one-step (C3)."""
    return 'unrolled' if re.search(r'c3u4', name.lower()) else 'one-step'


def _lc(family=None, regime=None, which='n'):
    n = hold = 0
    for bb, k, u in _lc_units():
        if family is not None and u['family'] != family:
            continue
        if regime is not None and _regime(k) != regime:
            continue
        n += 1
        hold += u['R_T'] >= 0.90
    return {'n': n, 'hold': hold, 'fail': n - hold}[which]


def _lc_firstfail(fn):
    """Median first-failure step over N, for units with R_4N < 0.90; min or max over those units."""
    vals = []
    for bb, k, u in _lc_units():
        if u['R_T'] < 0.90 and u['first_fail_steps']:
            n = u['steps'] // 4
            s = sorted(u['first_fail_steps'])
            med = s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2
            vals.append(med / n)
    return fn(vals)


def _lc_rrr_fail_domains():
    return sorted({u['domain'] for bb, k, u in _lc_units() if u['family'] == 'closed-form RRR-16' and u['R_T'] < 0.90})


def _alt_cells():
    for bb in BB:
        for k, c in read(ALT13[bb])['cells'].items():
            yield bb, c


def _alt(regime=None, which='n', bb_=None, dom=None):
    vals = [c['R2N_alt'] for bb, c in _alt_cells()
            if (regime is None or _regime(c['family_tag']) == regime) and (bb_ is None or bb == bb_) and (dom is None or c['domain'] == dom)]
    if which == 'n':
        return len(vals)
    if which == 'fail':
        return sum(1 for v in vals if v < 0.90)
    if which == 'max':
        return max(vals)
    raise ValueError(which)


def _rc_clean_min():
    return min(min(read(RC13[bb])['clean'][h] for h in ('weekday', 'month')) for bb in BB)


def _rc_reenc_gap_max():
    """Largest shortfall of re-encoded reading below the decoding accuracy, over cells, steps and heads (0 = never below)."""
    gap = 0.0
    for bb in BB:
        for cell in read(RC13[bb])['reencode'].values():
            for v in cell.values():
                gap = max(gap, max(v['decoded_correct'] - v['reencoded'][h] for h in ('weekday', 'month')))
    return gap


def _rc_reenc_min():
    return min(v['reencoded'][h] for bb in BB for cell in read(RC13[bb])['reencode'].values() for v in cell.values()
               for h in ('weekday', 'month'))


P12 = f'{E12}/predictions.json'


def _ws_all(which):
    """Locked warm-start tests of both rounds (v12 WS, v13 WSC/WSP/WSD): number of tests or of mixed verdicts."""
    tests = [t for k, t in read(P12)['tests'].items() if k.startswith('WS/')] + list(_tests('WS/').values())
    return len(tests) if which == 'n' else sum(1 for t in tests if t['verdict'] == 'mixed')


def _ws_all_cls(cls):
    tests = [t for k, t in read(P12)['tests'].items() if k.startswith('WS/')] + list(_tests('WS/').values())
    return sum(1 for t in tests if t['cls'] == cls)


def _dists(objs=None, rounds=('v12', 'v13')):
    """Relative distance from the start over both one-way editors (plus and minus), alpha-1 warm starts of both rounds."""
    vals = []
    if 'v12' in rounds:
        for bb, e in _ed12(objs or ('WS-C1', 'WS-C1U4', 'WS-PC1', 'WS-TFcyc', 'WS-TFinv')):
            vals += [e['dist_from_init'][p]['delta'] for p in ('plus', 'minus') if p in e['dist_from_init']]
    if 'v13' in rounds:
        for bb, e in _ed13(objs):
            vals += [e['dist_from_init'][p]['delta'] for p in ('plus', 'minus')]
    return vals


WSF = list(WS13.values())
DERIVED_V13 = {
    # locked test counts (gate aside), mixed verdicts counted against an expectation where the plan named one
    'v13_tests': (lambda: len(_tests()), [P13]),
    'v13_as_expected': (lambda: _count('as expected'), [P13]),
    'v13_against': (lambda: _count('against expectation'), [P13]),
    'v13_none': (lambda: _count('no expectation'), [P13]),
    'v13_ws_tests': (lambda: len(_tests('WS/')), [P13]),
    'v13_ws_mixed': (lambda: sum(1 for t in _tests('WS/').values() if t['verdict'] == 'mixed'), [P13]),
    'v13_ws_all_tests': (lambda: _ws_all('n'), [P12, P13]),
    'v13_ws_all_mixed': (lambda: _ws_all('mixed'), [P12, P13]),
    'v13_ws_all_against': (lambda: _ws_all_cls('against expectation'), [P12, P13]),
    'v13_ws_dist_all_lo': (lambda: min(_dists()), WSF + list(WS12.values())),
    'v13_ws_dist_all_hi': (lambda: max(_dists()), WSF + list(WS12.values())),
    'v13_wsc_dist_both_lo': (lambda: min(_dists(('WS-C3U4',), ('v13',))), WSF),
    'v13_wsc_dist_both_hi': (lambda: max(_dists(('WS-C3U4',), ('v13',))), WSF),
    'v12_ws_tfinv_inplane_bart_min': (lambda: min(_inplane(e) for bb, e in _ed12(('WS-TFinv',), ('bart',))), [WS12['bart']]),
    'v12_ws_tfcyc_inplane_bart_lo': (lambda: min(_inplane(e) for bb, e in _ed12(('WS-TFcyc',), ('bart',))), [WS12['bart']]),
    'v12_ws_tfcyc_inplane_bart_hi': (lambda: max(_inplane(e) for bb, e in _ed12(('WS-TFcyc',), ('bart',))), [WS12['bart']]),
    'v13_wsd_c1_t5_inplane_max': (lambda: max(_inplane(e) for bb, e in _ed13(('WS-C1',), ('weekday',), ('t5',))), [WS13['t5']]),
    'v13_wsc_bart_month_alt_lo': (lambda: _r(('WS-C3U4',), ('month',), ('alt',), min, ('bart',)), [WS13['bart']]),
    'v13_wsc_bart_month_alt_hi': (lambda: _r(('WS-C3U4',), ('month',), ('alt',), max, ('bart',)), [WS13['bart']]),
    'v13_wsc_t5_month_alt_lo': (lambda: _r(('WS-C3U4',), ('month',), ('alt',), min, ('t5',)), [WS13['t5']]),
    'v13_wsc_t5_month_alt_hi': (lambda: _r(('WS-C3U4',), ('month',), ('alt',), max, ('t5',)), [WS13['t5']]),
    # WS13: every warm-started editor takes the first step as a state write
    'v13_ws_d_max': (lambda: max(e['chains']['D'] for bb, e in _ed13()), WSF),
    'v13_ws_r1_min': (lambda: min(e['chains'][p]['R1'] for bb, e in _ed13() for p in ('plus', 'minus', 'alt')), WSF),
    'v13_ws_seeds': (lambda: min(sum(1 for bb, e in _ed13((o,), (d,), (b,))) for o, d in (('WS-C3U4', 'month'), ('WS-PCU4', 'month'),
                                 ('WS-C1', 'weekday'), ('WS-C3U4', 'weekday')) for b in BB), WSF),
    # WSP and WSD C1
    'v13_wsp_max': (lambda: _r(('WS-PCU4',), None, ('plus', 'minus', 'alt'), max), WSF),
    'v13_wsd_c1_bart_max': (lambda: _r(('WS-C1',), ('weekday',), ('plus', 'minus', 'alt'), max, ('bart',)), WSF),
    'v13_wsd_c1_t5_plus_lo': (lambda: _r(('WS-C1',), ('weekday',), ('plus',), min, ('t5',)), WSF),
    'v13_wsd_c1_t5_plus_hi': (lambda: _r(('WS-C1',), ('weekday',), ('plus',), max, ('t5',)), WSF),
    'v13_wsd_c1_t5_other_max': (lambda: _r(('WS-C1',), ('weekday',), ('minus', 'alt'), max, ('t5',)), WSF),
    # WSC (C3-U4 from RRR-16), the positive control, month and weekday
    'v13_wsc_bart_oneway_min': (lambda: _r(('WS-C3U4',), None, ONEWAY, min, ('bart',)), WSF),
    'v13_wsc_t5_weekday_oneway_min': (lambda: _r(('WS-C3U4',), ('weekday',), ONEWAY, min, ('t5',)), WSF),
    'v13_wsc_t5_month_both_oneway': (_wsc_t5_month_both_oneway, WSF),
    'v13_wsc_t5_month_oneway_min': (lambda: _r(('WS-C3U4',), ('month',), ONEWAY, min, ('t5',)), WSF),
    'v13_wsc_bart_weekday_alt_min': (lambda: _r(('WS-C3U4',), ('weekday',), ('alt',), min, ('bart',)), WSF),
    'v13_wsc_alt_other_lo': (lambda: min(e['chains']['alt']['R2N'] for bb, e in _ed13(('WS-C3U4',))
                                         if not (bb == 'bart' and e['domain'] == 'weekday')), WSF),
    'v13_wsc_alt_other_hi': (lambda: max(e['chains']['alt']['R2N'] for bb, e in _ed13(('WS-C3U4',))
                                         if not (bb == 'bart' and e['domain'] == 'weekday')), WSF),
    'v13_wsc_inplane_lo': (lambda: min(_inplane(e) for bb, e in _ed13(('WS-C3U4',))), WSF),
    'v13_wsc_inplane_hi': (lambda: max(_inplane(e) for bb, e in _ed13(('WS-C3U4',))), WSF),
    'v13_wsc_dist_lo': (lambda: min(_dist(e) for bb, e in _ed13(('WS-C3U4',))), WSF),
    'v13_wsc_dist_hi': (lambda: max(_dist(e) for bb, e in _ed13(('WS-C3U4',))), WSF),
    'v13_nostate_inplane_max': (lambda: _nostate(max, _inplane), WSF + list(WS12.values())),
    'v13_nostate_r2n_max': (lambda: max([e['chains'][q]['R2N'] for bb, e in _ed12(NO_STATE_12) for q in ('plus', 'minus', 'alt')]
                                         + [e['chains'][q]['R2N'] for bb, e in _ed13(('WS-PCU4',)) for q in ('plus', 'minus', 'alt')]
                                         + [e['chains'][q]['R2N'] for bb, e in _ed13(('WS-C1',), None, ('bart',)) for q in ('plus', 'minus', 'alt')]),
                            WSF + list(WS12.values())),
    'v13_nostate_dist_lo': (lambda: _nostate(min, _dist), WSF + list(WS12.values())),
    'v13_nostate_dist_hi': (lambda: _nostate(max, _dist), WSF + list(WS12.values())),
    'v13_ref_inplane_lo': (lambda: _ref_rrr16(min), WSF),
    'v13_ref_inplane_hi': (lambda: _ref_rrr16(max), WSF),
    'v13_ref_t5_month_alt': (lambda: read(WS13['t5'])['rrr16']['month']['chains']['alt']['R2N'], [WS13['t5']]),
    # WSC-ref (descriptive): C3-U4 trained from the identity, Table 1 editors, confirm5 month
    'v13_wscref_alt_bart_lo': (lambda: _ref('bart', 'alt', min), [REF13]),
    'v13_wscref_alt_bart_hi': (lambda: _ref('bart', 'alt', max), [REF13]),
    'v13_wscref_alt_t5_lo': (lambda: _ref('t5', 'alt', min), [REF13]),
    'v13_wscref_alt_t5_hi': (lambda: _ref('t5', 'alt', max), [REF13]),
    # WSS: locked latent screen of the new warm starts (one-way pairs)
    'v13_wss_fail': (lambda: _wss(None, 'fail'), [WSS13]),
    'v13_wss_caught': (lambda: _wss(None, 'caught'), [WSS13]),
    'v13_wss_missed': (lambda: _wss(None, 'missed'), [WSS13]),
    'v13_wss_c1_fail': (lambda: _wss('WS-C1', 'fail'), [WSS13]),
    'v13_wss_c1_caught': (lambda: _wss('WS-C1', 'caught'), [WSS13]),
    'v13_wss_composing': (lambda: _wss(None, 'composing'), [WSS13]),
    'v13_wss_composing_ok': (lambda: _wss(None, 'composing_ok'), [WSS13]),
    'v13_wss_pcu4_miss_dec': (lambda: [d for o, d, q in _wss_pairs() if o == 'WS-PCU4' and d < 0.90 and q >= 0.90][0], [WSS13]),
    'v13_wss_pcu4_miss_pred': (lambda: [q for o, d, q in _wss_pairs() if o == 'WS-PCU4' and d < 0.90 and q >= 0.90][0], [WSS13]),
    # LC: one-way chains to 4N of units composing at 2N
    'v13_lc_units': (lambda: _lc(which='n'), list(LC13.values())),
    'v13_lc_hold': (lambda: _lc(which='hold'), list(LC13.values())),
    'v13_lc_fail': (lambda: _lc(which='fail'), list(LC13.values())),
    'v13_lc_ss_n': (lambda: _lc('state-supervised', which='n'), list(LC13.values())),
    'v13_lc_ss_fail': (lambda: _lc('state-supervised', which='fail'), list(LC13.values())),
    'v13_lc_ss_unrolled_n': (lambda: _lc('state-supervised', 'unrolled', 'n'), list(LC13.values())),
    'v13_lc_ss_unrolled_fail': (lambda: _lc('state-supervised', 'unrolled', 'fail'), list(LC13.values())),
    'v13_lc_ss_onestep_n': (lambda: _lc('state-supervised', 'one-step', 'n'), list(LC13.values())),
    'v13_lc_ss_onestep_fail': (lambda: _lc('state-supervised', 'one-step', 'fail'), list(LC13.values())),
    'v13_lc_srrr_n': (lambda: _lc('closed-form S-RRR (N-1)', which='n'), list(LC13.values())),
    'v13_lc_srrr_hold': (lambda: _lc('closed-form S-RRR (N-1)', which='hold'), list(LC13.values())),
    'v13_lc_rrr_n': (lambda: _lc('closed-form RRR-16', which='n'), list(LC13.values())),
    'v13_lc_rrr_fail': (lambda: _lc('closed-form RRR-16', which='fail'), list(LC13.values())),
    'v13_lc_rrr_fail_domains': (lambda: len(_lc_rrr_fail_domains()), list(LC13.values())),
    'v13_lc_firstfail_lo': (lambda: _lc_firstfail(min), list(LC13.values())),
    'v13_lc_firstfail_hi': (lambda: _lc_firstfail(max), list(LC13.values())),
    'v13_lc_mismatch': (lambda: sum(u['per_world_check']['mismatches'] for bb, k, u in _lc_units()), list(LC13.values())),
    'v13_lc_compared': (lambda: sum(u['per_world_check']['compared_worlds'] for bb, k, u in _lc_units()), list(LC13.values())),
    # ALT (descriptive): alternating chains of the state-supervised seed-cells of the MP population (BART-base, T5Gemma)
    'v13_alt_n': (lambda: _alt(which='n'), list(ALT13.values())),
    'v13_alt_fail': (lambda: _alt(which='fail'), list(ALT13.values())),
    'v13_alt_unrolled_n': (lambda: _alt('unrolled', 'n'), list(ALT13.values())),
    'v13_alt_unrolled_fail': (lambda: _alt('unrolled', 'fail'), list(ALT13.values())),
    'v13_alt_onestep_n': (lambda: _alt('one-step', 'n'), list(ALT13.values())),
    'v13_alt_onestep_fail': (lambda: _alt('one-step', 'fail'), list(ALT13.values())),
    'v13_alt_t5_month_n': (lambda: _alt(which='n', bb_='t5', dom='month'), [ALT13['t5']]),
    'v13_alt_t5_month_max': (lambda: _alt(which='max', bb_='t5', dom='month'), [ALT13['t5']]),
    # RC (descriptive): the CONS2 reader on clean encodings and on re-encoded decoded sentences
    'v13_rc_clean_min': (_rc_clean_min, list(RC13.values())),
    'v13_rc_reenc_min': (_rc_reenc_min, list(RC13.values())),
    'v13_rc_reenc_gap_max': (_rc_reenc_gap_max, list(RC13.values())),
}
