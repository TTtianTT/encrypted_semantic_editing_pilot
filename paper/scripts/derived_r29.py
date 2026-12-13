"""Derived values of the eighteenth round (experiments/round29) and of the Qwen3 32B use test (experiments/round27 E1b, E3), for
build_claims.py (round 30 v1). Values come from paper/generated/r29_audit.json and r29_prefix.json (re-computed from the per-world records
by r29_audit.py / r29_prefix.py, which check the locked A1 values bit for bit) and from the locked verdict files.
Cells: Q = Qwen3 32B weekday, layer 28 (unit A); GW / GM = Gemma 2 2B weekday / month, layer 5 (unit A', chosen on dev by Amendment 1);
the Gemma layer-10 run of unit A is descriptive (its dev gate failed for the clean target)."""
from common import read

AUD = 'paper/generated/r29_audit.json'
PRE = 'paper/generated/r29_prefix.json'
R29 = 'experiments/round29/results'
BV = f'{R29}/b29_verdicts.json'
BT = f'{R29}/b29_train.json'
CV = f'{R29}/c29_verdicts_confirm7.json'
DV = f'{R29}/d29.json'
GATE = f'{R29}/a29_gate_gemma.json'
E1Q = 'experiments/round27/results/e1_verdicts_qwen3_32b.json'
E3V = 'experiments/round27/results/e3_verdicts.json'
CELL = {'Q': 'qwen3_32b/weekday', 'GW': 'gemma_A2/weekday', 'GM': 'gemma_A2/month', 'TW': 'gemma_L10/weekday', 'TM': 'gemma_L10/month'}
SEEDS = {'Q': (87, 88, 89), 'GW': (84, 85, 86), 'GM': (84, 85, 86)}


def a(c): return read(AUD)['cells'][CELL[c]]


def s1(c, ed, k): return a(c)['step1'][ed][k]


def c1sum(c, k): return sum(s1(c, f'C1_s{s}', k) for s in SEEDS[c])


def c1n(c): return sum(s1(c, f'C1_s{s}', 'n') for s in SEEDS[c])


def last(c, ed, k): return a(c)['editors'][ed]['steps'][-1][k]


def ce(c, s, k): return a(c)['counterexample_post_hoc'][f's{s}'][k]


def dl(c, k, strict=False): return a(c)['delta_M1']['strict' if strict else 'locked_parser'][k]


def lk_src_share(c):
    """share of C1's wrong first lookups (LKA) that give the source state's code, per seed: (min, max)."""
    v = []
    for s in SEEDS[c]:
        cl = s1(c, f'C1_s{s}', 'LKA_classes'); wrong = sum(n for k, n in cl.items() if k != 'correct'); v.append(cl.get('source', 0) / wrong)
    return min(v), max(v)


def _b(eff, k='mean', chk='1200'): return read(BV)['by_checkpoint'][chk]['effects']['J_end'][eff][k]


def _arm_j(arm):
    v = [x['J2N'] / x['n'] for k, x in read(AUD)['B'].items() if k.startswith(f'{arm}-u1200_')]; return sum(v) / len(v)


def _cost(arm, key):
    E = read(BT)['editors']; v = [e['checkpoints']['1200']['cost'][key] if key != 'peak_memory_gb' else e['checkpoints']['1200']['peak_memory_gb'] for k, e in E.items() if e['arm'] == arm]
    return sum(v) / len(v)


def _sweep(d, pred):
    sw = read(GATE)['domains'][d]['sweep']['by_layer']; return [int(l) for l, v in sw.items() if pred(v['rates'])]


def _c3u4(tag, bb, k, f=max):
    return f(v[k] for kk, v in read(E3V)['c3u4'].items() if kk.startswith(f'C3U4-{tag}_{bb}_'))


S = [AUD]
DERIVED_R29 = {
    # unit A / A': step 1, plus path
    **{f'r29_{c}_c1_m1': (lambda c=c: c1sum(c, 'M1'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_c1_m1_strict': (lambda c=c: c1sum(c, 'M1_strict'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_c1_n': (lambda c=c: c1n(c), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_c1_copy': (lambda c=c: c1sum(c, 'COPY'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_srrr_m1': (lambda c=c: s1(c, 'SRRR_N1', 'M1'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_ntwo_m1': (lambda c=c: s1(c, 'SRRR_N2', 'M1'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_ntwo_mbar': (lambda c=c: last(c, 'SRRR_N2', 'Mbar'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_srrr_mbar': (lambda c=c: last(c, 'SRRR_N1', 'Mbar'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_n': (lambda c=c: s1(c, 'SRRR_N1', 'n'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_delta': (lambda c=c: dl(c, 'mean'), S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_delta_lo': (lambda c=c: dl(c, 'ci95')[0], S) for c in ('Q', 'GW', 'GM')},
    **{f'r29_{c}_delta_hi': (lambda c=c: dl(c, 'ci95')[1], S) for c in ('Q', 'GW', 'GM')},
    'r29_delta_seed_min': (lambda: min(min(dl(c, 'per_seed')) for c in ('Q', 'GW', 'GM')), S),
    'r29_srrr_cf_min': (lambda: min(s1(c, 'SRRR_N1', 'CF') for c in ('Q', 'GW', 'GM')), S),
    'r29_c1_cf_max': (lambda: max(s1(c, f'C1_s{s}', 'CF') for c in ('Q', 'GW', 'GM') for s in SEEDS[c]), S),
    'r29_c1_change_min': (lambda: min(s1(c, f'C1_s{s}', 'LKA_answer_changes_plus_vs_minus') for c in ('Q', 'GW', 'GM') for s in SEEDS[c]), S),
    'r29_c1_change_max': (lambda: max(s1(c, f'C1_s{s}', 'LKA_answer_changes_plus_vs_minus') for c in ('Q', 'GW', 'GM') for s in SEEDS[c]), S),
    'r29_Q_c1_src_lo': (lambda: lk_src_share('Q')[0], S), 'r29_Q_c1_src_hi': (lambda: lk_src_share('Q')[1], S),
    'r29_G_c1_src_lo': (lambda: min(lk_src_share('GW')[0], lk_src_share('GM')[0]), S),
    'r29_G_c1_src_hi': (lambda: max(lk_src_share('GW')[1], lk_src_share('GM')[1]), S),
    'r29_c3_m1_min': (lambda: min(s1(c, f'C3U4_s{s}', 'M1') for c in ('Q', 'GW', 'GM') for s in SEEDS[c]), S),
    'r29_oracle_m1_min': (lambda: min(a(c)['editors']['oracle']['steps'][0]['m'] for c in ('Q', 'GW', 'GM')), S),
    'r29_unedited_lk_min': (lambda: min(a(c)['controls']['unedited']['LK'] for c in ('Q', 'GW', 'GM')), S),
    # Gemma, layer 10 (descriptive): the dev gate and the layer sweep
    'r29_l10_oracle_lk_wd': (lambda: read(GATE)['domains']['weekday']['gate']['oracle']['joint_LK']['k'], [GATE]),
    'r29_l10_dev_wd': (lambda: read(GATE)['domains']['weekday']['gate']['oracle']['joint_LK']['n'], [GATE]), 'r29_l10_dev_mo': (lambda: read(GATE)['domains']['month']['gate']['oracle']['joint_LK']['n'], [GATE]),
    'r29_l10_oracle_lk_mo': (lambda: read(GATE)['domains']['month']['gate']['oracle']['joint_LK']['k'], [GATE]),
    'r29_l10_oracle_copy_min': (lambda: min(read(GATE)['domains'][d]['gate']['oracle']['COPY']['rate'] for d in ('weekday', 'month')), [GATE]),
    'r29_sweep_lk_pass_max': (lambda: max(max(_sweep(d, lambda r: r['joint_LK'] >= .80)) for d in ('weekday', 'month')), [GATE]),
    'r29_sweep_lk_pass_min_both': (lambda: min(max(_sweep(d, lambda r: r['joint_LK'] >= .80)) for d in ('weekday', 'month')), [GATE]),
    'r29_sweep_lk_zero_from': (lambda: max(min(_sweep(d, lambda r: r['joint_LK'] == 0)) for d in ('weekday', 'month')), [GATE]),
    'r29_sweep_max_layer': (lambda: max(int(l) for d in ('weekday', 'month') for l in read(GATE)['domains'][d]['sweep']['by_layer']), [GATE]),
    'r29_sweep_copy_min': (lambda: min(v['rates']['COPY'] for d in ('weekday', 'month') for v in read(GATE)['domains'][d]['sweep']['by_layer'].values()), [GATE]),
    'r29_l10_lk_all': (lambda: max(s1(c, e, 'LK') for c in ('TW', 'TM') for e in a(c)['step1']), S),
    # post hoc counterexample (weekday)
    **{f'r29_ce_{c}_s{s}_ef': (lambda c=c, s=s: ce(c, s, 'E_and_F'), S) for c in ('Q', 'GW') for s in SEEDS[c]},
    **{f'r29_ce_{c}_s{s}_e': (lambda c=c, s=s: ce(c, s, 'E'), S) for c in ('Q', 'GW') for s in SEEDS[c]},
    **{f'r29_ce_{c}_mbar_lo': (lambda c=c: min(ce(c, s, 'Mbar2N_unfiltered') for s in SEEDS[c]), S) for c in ('Q', 'GW')},
    **{f'r29_ce_{c}_mbar_hi': (lambda c=c: max(ce(c, s, 'Mbar2N_unfiltered') for s in SEEDS[c]), S) for c in ('Q', 'GW')},
    **{f'r29_ce_{c}_r_min': (lambda c=c: min(ce(c, s, 'R2N_unfiltered') for s in SEEDS[c]), S) for c in ('Q', 'GW')},
    # unit B (2 x 2, Gemma 2 2B weekday, layer 10, 1200 updates, J_2N plus)
    'r29_b_state_h1': (lambda: _b('state_h1'), [BV]), 'r29_b_state_h1_lo': (lambda: _b('state_h1', 'ci95')[0], [BV]),
    'r29_b_state_h4': (lambda: _b('state_h4'), [BV]), 'r29_b_state_h4_lo': (lambda: _b('state_h4', 'ci95')[0], [BV]),
    'r29_b_state_h4_hi': (lambda: _b('state_h4', 'ci95')[1], [BV]),
    'r29_b_unroll_ce': (lambda: _b('unroll_ce'), [BV]), 'r29_b_unroll_l2': (lambda: _b('unroll_l2'), [BV]),
    'r29_b_unroll_l2_lo': (lambda: _b('unroll_l2', 'ci95')[0], [BV]), 'r29_b_unroll_l2_hi': (lambda: _b('unroll_l2', 'ci95')[1], [BV]),
    'r29_b_j_c1': (lambda: _arm_j('C1'), S), 'r29_b_j_c3': (lambda: _arm_j('C3'), S), 'r29_b_j_c1u4': (lambda: _arm_j('C1U4'), S), 'r29_b_j_c3u4': (lambda: _arm_j('C3U4'), S),
    'r29_b_c1u4_r2_lo': (lambda: min(x['R2'] / x['n'] for k, x in read(AUD)['B'].items() if k.startswith('C1U4-u1200_')), S),
    'r29_b_c1u4_r2_hi': (lambda: max(x['R2'] / x['n'] for k, x in read(AUD)['B'].items() if k.startswith('C1U4-u1200_')), S),
    'r29_b_c1u4_r2n_max': (lambda: max(x['R2N'] / x['n'] for k, x in read(AUD)['B'].items() if k.startswith('C1U4-u1200_')), S),
    'r29_b_c1u4_prev_max': (lambda: max(x['PREV1'] / x['n'] for k, x in read(AUD)['B'].items() if k.startswith('C1U4-u1200_')), S),
    'r29_b_ce_ratio': (lambda: _cost('C3U4', 'ce_calls') / _cost('C3', 'ce_calls'), [BT]),
    'r29_b_mem_ratio': (lambda: _cost('C3U4', 'peak_memory_gb') / _cost('C3', 'peak_memory_gb'), [BT]),
    'r29_b_updates': (lambda: read(BT)['updates'], [BT]),
    # unit C (confirm7; minimum rank for a shift by s, month)
    'r29_c_rdec_one': (lambda: read(CV)['C2']['r_dec']['1'], [CV]), 'r29_c_rdec_five': (lambda: read(CV)['C2']['r_dec']['5'], [CV]),
    'r29_c_rdec_six': (lambda: read(CV)['C2']['r_dec']['6'], [CV]), 'r29_c_rmin_five': (lambda: read(CV)['C3']['5']['r_min'], [CV]),
    'r29_c_rmin_six': (lambda: read(CV)['C3']['6']['r_min'], [CV]),
    'r29_c_equal_n': (lambda: sum(v['equal'] for v in read(CV)['C3'].values()), [CV]),
    # unit D (post hoc): long chains, trained BART editors
    'r29_d_sel': (lambda: read(DV)['D2']['bart_trained']['selected'], [DV]), 'r29_d_alt': (lambda: read(DV)['D2']['bart_trained']['alt_4N'], [DV]),
    'r29_d_both': (lambda: read(DV)['D2']['bart_trained']['both_oneway_4N'], [DV]), 'r29_d_below': (lambda: read(DV)['D2']['bart_trained']['both_oneway_alt_below'], [DV]),
    # E3 (round 27): C1 learning-rate rule and the C3-U4 sweep (descriptive)
    'r29_e3_hold': (lambda: sum(v['holds'] is True for v in read(E3V)['c1lr'].values()), [E3V]),
    'r29_e3_eval': (lambda: sum(v['holds'] is not None for v in read(E3V)['c1lr'].values()), [E3V]),
    'r29_e3_c3_lrlow_r2n_max': (lambda: max(_c3u4('lr0.3', bb, 'plus_R2N') for bb in ('bart', 't5')), [E3V]),
    'r29_e3_t5_alt_max': (lambda: max(v['alt_R2N'] for k, v in read(E3V)['c3u4'].items() if '_t5_' in k), [E3V]),
    # E1b (Qwen3 32B) and the scoring audit
    'r29_e1b_u1': (lambda: read(E1Q)['verdicts']['weekday']["U1'"]['U1'], [E1Q]),
    'r29_e1b_ubar': (lambda: read(E1Q)['verdicts']['weekday']["U1'"]['Ubar2N'], [E1Q]),
    'r29_tue_old_err': (lambda: read(AUD)['tuesday']['old_confirm']['errors'], S),
    'r29_tue_old_tue': (lambda: read(AUD)['tuesday']['old_confirm']['errors_by_edited_state'].get('1', 0), S),
    'r29_tue_new_err': (lambda: read(AUD)['tuesday']['confirm29']['errors'], S),
    'r29_tue_new_tue': (lambda: read(AUD)['tuesday']['confirm29']['errors_by_edited_state'].get('1', 0), S),
    'r29_tue_new_mon': (lambda: read(AUD)['tuesday']['confirm29']['classes'].get('last_day_word_correct', 0), S),
    'r29_tue_new_trunc': (lambda: read(AUD)['tuesday']['confirm29']['classes'].get('truncated', 0), S),
    'r29_tue_lw_ubar': (lambda: read(AUD)['tuesday']['confirm29_last_word']['Ubar2N'], S),
    'r29_tue_lk_ubar': (lambda: read(AUD)['tuesday']['confirm29_locked_parser']['Ubar2N'], S),
    # how new are the confirm29 inputs (token prefixes up to the slot)
    'r29_prefix_conf': (lambda: max(read(PRE)[m][d]['confirm29']['unique_pre_slot'] for m in read(PRE) for d in read(PRE)[m]), [PRE]),
    'r29_prefix_seen': (lambda: min(read(PRE)[m][d]['confirm29_pre_slot_seen_in_train'] for m in read(PRE) for d in read(PRE)[m]), [PRE]),
}


# Round 30 v1: the E2 class thresholds, read from the locked rule text (they replace bare decimals in the appendix text of app:v17)
P_E2 = 'experiments/round27/protocol_E2.json'


def _e2_rule():
    import re as _re
    r = read(P_E2)['rule']; k = next(k for k in r if k.startswith('per seed')); return r[k]


DERIVED_R29.update({
    'e2_thr_learn': (lambda: float(__import__('re').search(r'R_1 >= (\d\.\d+) on both', _e2_rule()['H-P-instr'])[1]), [P_E2]),
    'e2_thr_mid': (lambda: float(__import__('re').search(r'R_2N <= (\d\.\d+)', _e2_rule()['H-P-instr'])[1]), [P_E2]),
    'e2_thr_state': (lambda: float(__import__('re').search(r'plus R_2N >= (\d\.\d+)', _e2_rule()['H-P-state'])[1]), [P_E2]),
    'e2_thr_none': (lambda: float(__import__('re').search(r'R_1 < (\d\.\d+)', _e2_rule()['H-P-none'])[1]), [P_E2]),
})

# Round 30 v1: S-RRR-(N-2) on Gemma 2 2B (layer 5): share of worlds answering PREV right at step 1, minimum over weekday and month
DERIVED_R29['r29_G_ntwo_prev1_min'] = (lambda: min(read(AUD)['cells'][c]['editors']['SRRR_N2']['steps'][0]['PREV'] / read(AUD)['cells'][c]['editors']['SRRR_N2']['n']
                                                   for c in ('gemma_A2/weekday', 'gemma_A2/month')), [AUD])
