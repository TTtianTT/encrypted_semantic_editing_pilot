"""Derived values of the fourteenth round (composability_mechanisms_v13), for build_claims.py.

Each entry maps a derived name to (function, [source files]). Written by the lead in round 18 and checked against the result files
of the v14 lock (tag v14-lock, results 5d1aca6) before use. Units: AU (longer unrolls, CL57), WL2 (the state target alone, CL58),
LC2 (a) alternating chains to 4N (CL59), LC2 (b) one-way chains to 10N with (c) the drift curves (CL60), DRE (the readout-free check
on warm-started editors, CL61), SM (where C1 started from a state write moves, CL62), AU-train and SIM-vs-DEC (CL57, CL63).
Locked verdicts and their classes come from results/analysis14.json; a mixed verdict counts against an expectation where the plan
named one (the rule of the earlier rounds).
"""
from derived_v13 import _ws_all, _ws_all_cls
from common import read

E14 = 'experiments/composability_mechanisms_v13/results'
A14 = f'{E14}/analysis14.json'
BB = ('bart', 't5')
ONEWAY = ('plus', 'minus')
AU = {bb: f'{E14}/au_{bb}.json' for bb in BB}
AUT = {bb: f'{E14}/aut_{bb}.json' for bb in BB}
WL2 = {bb: f'{E14}/wl2_{bb}.json' for bb in BB}
LC2A = {bb: f'{E14}/lc2a_{bb}.json' for bb in BB}
LC2B = {bb: f'{E14}/lc2b_{bb}.json' for bb in BB}
DRE = {bb: f'{E14}/dre_{bb}.json' for bb in BB}
SM = {bb: f'{E14}/sm_{bb}.json' for bb in BB}
P12 = 'experiments/composability_mechanisms_v11/results/predictions.json'
P13 = 'experiments/composability_mechanisms_v12/results/predictions.json'
DRE_FLAG = 0.5          # D_re at or above the instruction-write threshold flags a unit
COMPOSE = 0.90


def _verdicts():
    return read(A14)['verdicts']


def _judged(cls):
    return sum(1 for v in _verdicts().values() if v['judged'] == cls)


def _wl2_ws_verdicts():
    return [v for k, v in _verdicts().items() if k.startswith('WL2-ws/')]


# ---- AU (CL57)
def _au_seeds(bb=None):
    for b in BB if bb is None else (bb,):
        for k, e in read(AU[b])['editors'].items():
            if e['admitted']:
                yield b, k, e


def _au_alt(fn, bb=None):
    return fn(e['chains']['alt']['R2N'] for b, k, e in _au_seeds(bb))


def _au_ref(bb, fn):
    return fn(v['R2N_alt'] for v in read(AU[bb])['reference_alt_v13'].values())


def _au_path_fail(path):
    return sum(1 for b, k, e in _au_seeds() if e['chains'][path]['R2N'] < COMPOSE)


def _aut(kind, fn, bb=None):
    return fn(e['R2N_alt'] for b in (BB if bb is None else (bb,)) for k, e in read(AUT[b])['editors'].items() if e['kind'] == kind)


# ---- WL2 (CL58)
def _wl2(prefix, path, fn, bb=None):
    return fn(e['chains'][path]['R2N'] for b in (BB if bb is None else (bb,)) for k, e in read(WL2[b])['editors'].items()
              if k.startswith(prefix) and e['admitted'])


def _wl2_oneway_min():
    return min(e['chains'][p]['R2N'] for b in BB for k, e in read(WL2[b])['editors'].items() if e['admitted'] for p in ONEWAY)


# ---- LC2 (a) (CL59)
FAM_SS, FAM_BASE, FAM_SRRR = 'state-supervised', 'closed-form RRR-16', 'closed-form S-RRR (N-1)'   # RRR-16 = the base operator


def _lc2a_units():
    out = {}
    for bb in BB:
        out.update(read(LC2A[bb])['units'])
    return out


def _lc2a(family=None, which='n'):
    U = [u for u in _lc2a_units().values() if family is None or u['family'] == family]
    if which == 'n':
        return len(U)
    if which == 'hold':
        return sum(1 for u in U if u['R_4N'] >= COMPOSE)
    if which == 'min':
        return min(u['R_4N'] for u in U)
    raise ValueError(which)


def _lc2a_base(bb, domain, which):
    u = _lc2a_units()[f'{bb}/{domain}/RRR16/alt']
    return u['R_4N_latent'] if which == 'latent' else u['R_4N']


# ---- LC2 (b) and (c) (CL60)
def _lc2b_units():
    out = {}
    for bb in BB:
        out.update(read(LC2B[bb])['units'])
    return out


def _lc2b(family, which):
    U = {k: u for k, u in _lc2b_units().items() if u['family'] == family}
    if which == 'n':
        return len(U)
    if which == 'min10':
        return min(u['R_10N'] for u in U.values())
    if which == 'max10':
        return max(u['R_10N'] for u in U.values())
    if which == 'fail':
        return sum(1 for u in U.values() if u['R_10N'] < COMPOSE)
    if which == 'dist_end_max':
        return max(u['curves']['dist_median_chords'][-1] for u in U.values())
    if which in ('combos', 'combos_fail'):      # backbone-domain combinations; one fails if either one-way path does
        combos = {}
        for k, u in U.items():
            bb, d = k.split('/')[:2]
            combos.setdefault((bb, d), []).append(u['R_10N'])
        return len(combos) if which == 'combos' else sum(1 for v in combos.values() if min(v) < COMPOSE)
    raise ValueError(which)


def _lc2b_firstfail_dist(fn):
    vals = []
    for u in _lc2b_units().values():
        if u['R_10N'] < COMPOSE and u['curves']['first_fail']:
            step = min(int(s) for s in u['curves']['first_fail'])
            vals.append(u['curves']['dist_median_chords'][step - 1])
    return fn(vals)


# ---- DRE (CL61)
def _dre_units():
    for bb in BB:
        for k, e in read(DRE[bb])['editors'].items():
            for p, x in e['paths'].items():
                if x['evaluable']:
                    yield bb, k, e['objective'], p, x


def _dre(which):
    U = list(_dre_units())
    comp = [u for u in U if u[4]['R2N_path'] >= COMPOSE]
    fail = [u for u in U if u[4]['R2N_path'] < COMPOSE]
    if which == 'n':
        return len(U)
    if which == 'composing':
        return len(comp)
    if which == 'fail':
        return len(fail)
    if which == 'caught':
        return sum(1 for u in fail if u[4]['D_re'] >= DRE_FLAG)
    if which == 'false':
        return sum(1 for u in comp if u[4]['D_re'] >= DRE_FLAG)
    if which == 'false_dre_max':
        return max(u[4]['D_re'] for u in comp)
    if which == 'tfinv_fail':
        return sum(1 for u in fail if u[2] == 'WS-TFinv')
    if which == 'tfinv_missed':
        return sum(1 for u in fail if u[2] == 'WS-TFinv' and u[4]['D_re'] < DRE_FLAG)
    if which == 'D_max':
        return max(u[4]['D_path'] for u in U)
    raise ValueError(which)


# ---- SM (CL62)
def _sm(bb, key, fn, step=None):
    vals = []
    for e in read(SM[bb])['editors'].values():
        steps = e['steps'] if step is None else [e['steps'][step]]
        vals += [s[key] for s in steps]
    return fn(vals)


# ---- SIM-vs-DEC (CL63)
def _svd(prefix, path, fn, key='agree'):
    sv = read(A14)['sim_vs_dec']
    return fn(v[path][key] for k, v in sv.items() if k.split('/')[1].startswith(prefix) and path in v)


_med = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else sum(sorted(v)[len(v) // 2 - 1:len(v) // 2 + 1]) / 2

DERIVED_V14 = {
    # locked verdict counts (gate aside)
    'v14_tests': (lambda: len(_verdicts()), [A14]),
    'v14_as_expected': (lambda: _judged('as expected'), [A14]),
    'v14_against': (lambda: _judged('against'), [A14]),
    'v14_none': (lambda: _judged('none'), [A14]),
    'v14_mixed': (lambda: sum(1 for v in _verdicts().values() if v['verdict'] == 'mixed'), [A14]),
    # warm-start verdicts of the twelfth to fourteenth rounds (v13 counts plus WL2-ws)
    'v14_ws_all_tests': (lambda: _ws_all('n') + len(_wl2_ws_verdicts()), [P12, P13, A14]),
    'v14_ws_all_against': (lambda: _ws_all_cls('against expectation') + sum(1 for v in _wl2_ws_verdicts() if v['judged'] == 'against'), [P12, P13, A14]),
    'v14_ws_all_mixed': (lambda: _ws_all('mixed') + sum(1 for v in _wl2_ws_verdicts() if v['verdict'] == 'mixed'), [P12, P13, A14]),
    # AU
    'v14_au_alt_lo': (lambda: _au_alt(min), list(AU.values())),
    'v14_au_alt_hi': (lambda: _au_alt(max), list(AU.values())),
    'v14_au_alt_bart_lo': (lambda: _au_alt(min, 'bart'), [AU['bart']]),
    'v14_au_alt_bart_hi': (lambda: _au_alt(max, 'bart'), [AU['bart']]),
    'v14_au_alt_t5_lo': (lambda: _au_alt(min, 't5'), [AU['t5']]),
    'v14_au_alt_t5_hi': (lambda: _au_alt(max, 't5'), [AU['t5']]),
    'v14_au_ref_bart_lo': (lambda: _au_ref('bart', min), [AU['bart']]),
    'v14_au_ref_bart_hi': (lambda: _au_ref('bart', max), [AU['bart']]),
    'v14_au_ref_t5_lo': (lambda: _au_ref('t5', min), [AU['t5']]),
    'v14_au_ref_t5_hi': (lambda: _au_ref('t5', max), [AU['t5']]),
    'v14_au_seeds': (lambda: sum(1 for _ in _au_seeds()), list(AU.values())),
    'v14_au_minus_fail': (lambda: _au_path_fail('minus'), list(AU.values())),
    'v14_au_plus_fail': (lambda: _au_path_fail('plus'), list(AU.values())),
    'v14_aut_alt_lo': (lambda: _aut('AU', min), list(AUT.values())),
    'v14_aut_alt_hi': (lambda: _aut('AU', max), list(AUT.values())),
    'v14_aut_ref_bart_lo': (lambda: _aut('reference C3-U4', min, 'bart'), [AUT['bart']]),
    'v14_aut_ref_bart_hi': (lambda: _aut('reference C3-U4', max, 'bart'), [AUT['bart']]),
    'v14_aut_worlds': (lambda: min(read(AUT[bb])['distinct_worlds'] for bb in BB), list(AUT.values())),
    'v14_aut_chains': (lambda: min(len(read(AUT[bb])['chains']) for bb in BB), list(AUT.values())),
    # WL2
    'v14_wl2_oneway_min': (lambda: _wl2_oneway_min(), list(WL2.values())),
    'v14_wl2_ws_alt_lo': (lambda: _wl2('WL2-ws', 'alt', min), list(WL2.values())),
    'v14_wl2_ws_alt_hi': (lambda: _wl2('WL2-ws', 'alt', max), list(WL2.values())),
    'v14_wl2_ws_alt_bart_hi': (lambda: _wl2('WL2-ws', 'alt', max, 'bart'), [WL2['bart']]),
    'v14_wl2_id_alt_bart_lo': (lambda: _wl2('WL2-id', 'alt', min, 'bart'), [WL2['bart']]),
    'v14_wl2_id_alt_bart_hi': (lambda: _wl2('WL2-id', 'alt', max, 'bart'), [WL2['bart']]),
    'v14_wl2_id_alt_t5_lo': (lambda: _wl2('WL2-id', 'alt', min, 't5'), [WL2['t5']]),
    'v14_wl2_id_alt_t5_hi': (lambda: _wl2('WL2-id', 'alt', max, 't5'), [WL2['t5']]),
    'v14_wl2_start_alt_bart': (lambda: read(WL2['bart'])['rrr16']['chains']['alt']['R2N'], [WL2['bart']]),
    'v14_wl2_start_alt_t5': (lambda: read(WL2['t5'])['rrr16']['chains']['alt']['R2N'], [WL2['t5']]),
    'v14_wl2_ws_stay_t5': (lambda: sum(1 for k, e in read(WL2['t5'])['editors'].items() if k.startswith('WL2-ws') and e['admitted']
                                       and min(e['chains'][p]['R2N'] for p in ('plus', 'minus', 'alt')) >= COMPOSE), [WL2['t5']]),
    # LC2 (a)
    'v14_lc2a_units': (lambda: _lc2a(), list(LC2A.values())),
    'v14_lc2a_hold': (lambda: _lc2a(which='hold'), list(LC2A.values())),
    'v14_lc2a_ss_n': (lambda: _lc2a(FAM_SS), list(LC2A.values())),
    'v14_lc2a_ss_hold': (lambda: _lc2a(FAM_SS, 'hold'), list(LC2A.values())),
    'v14_lc2a_base_n': (lambda: _lc2a(FAM_BASE), list(LC2A.values())),
    'v14_lc2a_base_hold': (lambda: _lc2a(FAM_BASE, 'hold'), list(LC2A.values())),
    'v14_lc2a_srrr_n': (lambda: _lc2a(FAM_SRRR), list(LC2A.values())),
    'v14_lc2a_srrr_hold': (lambda: _lc2a(FAM_SRRR, 'hold'), list(LC2A.values())),
    'v14_lc2a_srrr_min': (lambda: _lc2a(FAM_SRRR, 'min'), list(LC2A.values())),
    'v14_lc2a_mismatch': (lambda: sum((u.get('per_world_check') or {}).get('mismatches', 0) or 0 for u in _lc2a_units().values()), list(LC2A.values())),
    'v14_lc2a_base_bart_month_dec': (lambda: _lc2a_base('bart', 'month', 'dec'), [LC2A['bart']]),
    'v14_lc2a_base_bart_hour_dec': (lambda: _lc2a_base('bart', 'hour', 'dec'), [LC2A['bart']]),
    'v14_lc2a_base_bart_latent_min': (lambda: min(_lc2a_base('bart', d, 'latent') for d in ('month', 'hour')), [LC2A['bart']]),
    # LC2 (b), (c)
    'v14_lc2b_srrr_n': (lambda: _lc2b(FAM_SRRR, 'n'), list(LC2B.values())),
    'v14_lc2b_srrr_min': (lambda: _lc2b(FAM_SRRR, 'min10'), list(LC2B.values())),
    'v14_lc2b_srrr_dist_max': (lambda: _lc2b(FAM_SRRR, 'dist_end_max'), list(LC2B.values())),
    'v14_lc2b_base_combos': (lambda: _lc2b(FAM_BASE, 'combos'), list(LC2B.values())),
    'v14_lc2b_base_combos_fail': (lambda: _lc2b(FAM_BASE, 'combos_fail'), list(LC2B.values())),
    'v14_lc2b_c3_n': (lambda: _lc2b('Table-1 C3-U4', 'n'), list(LC2B.values())),
    'v14_lc2b_c3_fail': (lambda: _lc2b('Table-1 C3-U4', 'fail'), list(LC2B.values())),
    'v14_lc2b_c3_max': (lambda: _lc2b('Table-1 C3-U4', 'max10'), list(LC2B.values())),
    'v14_lc2b_ff_dist_lo': (lambda: _lc2b_firstfail_dist(min), list(LC2B.values())),
    'v14_lc2b_ff_dist_hi': (lambda: _lc2b_firstfail_dist(max), list(LC2B.values())),
    # DRE
    'v14_dre_units': (lambda: _dre('n'), list(DRE.values())),
    'v14_dre_composing': (lambda: _dre('composing'), list(DRE.values())),
    'v14_dre_fail': (lambda: _dre('fail'), list(DRE.values())),
    'v14_dre_caught': (lambda: _dre('caught'), list(DRE.values())),
    'v14_dre_false': (lambda: _dre('false'), list(DRE.values())),
    'v14_dre_false_max': (lambda: _dre('false_dre_max'), list(DRE.values())),
    'v14_dre_tfinv_fail': (lambda: _dre('tfinv_fail'), list(DRE.values())),
    'v14_dre_tfinv_missed': (lambda: _dre('tfinv_missed'), list(DRE.values())),
    'v14_dre_d_max': (lambda: _dre('D_max'), list(DRE.values())),
    # SM
    'v14_sm_ctx_t5_lo': (lambda: _sm('t5', 'share_context', min), [SM['t5']]),
    'v14_sm_ctx_t5_hi': (lambda: _sm('t5', 'share_context', max), [SM['t5']]),
    'v14_sm_ctx_bart_lo': (lambda: _sm('bart', 'share_context', min), [SM['bart']]),
    'v14_sm_ctx_bart_hi': (lambda: _sm('bart', 'share_context', max), [SM['bart']]),
    'v14_sm_dist_end_t5': (lambda: _sm('t5', 'slot_distance_chords', _med, step=-1), [SM['t5']]),
    'v14_sm_dist_end_bart': (lambda: _sm('bart', 'slot_distance_chords', _med, step=-1), [SM['bart']]),
    'v14_sm_gold_min': (lambda: min(_sm(bb, 'read_gold', min) for bb in BB), list(SM.values())),
    # G14-0 on T5Gemma hour: the rank-16 refit as written in the plan, and the retest with the base operator (RRR-32; DEVIATIONS 9)
    'v14_gate_r16_plus': (lambda: read(f'{E14}/g14_0_t5.json')['R2N']['hour/plus'], [f'{E14}/g14_0_t5.json']),
    'v14_gate_r16_minus': (lambda: read(f'{E14}/g14_0_t5.json')['R2N']['hour/minus'], [f'{E14}/g14_0_t5.json']),
    'v14_gate_retest_min': (lambda: min(read(f'{E14}/g14_0b_t5.json')['R2N'].values()), [f'{E14}/g14_0b_t5.json']),
    # SIM-vs-DEC
    'v14_svd_au_alt_lo': (lambda: _svd('AU', 'alt', min), [A14]),
    'v14_svd_wl2_alt_lo': (lambda: _svd('WL2', 'alt', min), [A14]),
    'v14_svd_simok_decfail_max': (lambda: max(v[p]['sim_ok_dec_fail'] for v in read(A14)['sim_vs_dec'].values() for p in v), [A14]),
}
