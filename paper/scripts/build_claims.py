"""W1 + W2 (CPU): resolve every number of claim_map.yaml from the locked results; write paper/claims.yaml and paper/generated/numbers.tex.
Numbers are read (file + JSON path) or computed by a named derivation below from locked files only; nothing is copied by hand. Each claim
records its evidence files (SHA256), the lock commit of every round it cites, and its numbers with their sources. Numbers marked pending
(v6 not merged yet) become \\TODO{v6} macros."""
import sys
import yaml
import numpy as np
from common import *

LOCK = {r: f'experiments/{d}/protocol_lock.json' for r, d in (('v1', 'symmetry_composability_v1'), ('v2', 'composability_mechanisms_v1'), ('v3', 'composability_mechanisms_v2'),
                                                             ('v4', 'composability_mechanisms_v3'), ('v5', 'composability_mechanisms_v4'), ('v6', 'composability_mechanisms_v5'), ('v7', 'composability_mechanisms_v6'),
                                                             ('v8', 'composability_mechanisms_v7'), ('v9', 'composability_mechanisms_v8'), ('v10', 'composability_mechanisms_v9'),
                                                             ('v11', 'composability_mechanisms_v10'), ('v12', 'composability_mechanisms_v11'),
                                                             ('v13', 'composability_mechanisms_v12'),       # round 14 B45: protocol_lock.json from tag v13-lock
                                                             ('v14', 'composability_mechanisms_v13'),       # round 19 B54: protocol_lock.json from tag v14-lock
                                                             ('v15', 'composability_mechanisms_v14'),       # round 20 B60: lock15's protocol_lock.json, lock_commit added from tag v15-lock (ledger15.py)
                                                             ('v16', 'composability_mechanisms_v15'),       # round 21 B65: lock16's protocol_lock.json, lock_commit added from tag v16-lock (ledger16.py)
                                                             ('v17', 'round27'),                            # round 28 B103
                                                             ('v18', 'round29'),
                                                             ('v19', 'round30'),
                                                             ('v20', 'round31'))}                           # round 30 v1: ledger29.py (first unit lock, A); was round 28 B103: ledger27.py (first unit lock, E1; every unit's commit inside)
P = {r: f'experiments/{d}/results/predictions.json' for r, d in (('v2', 'composability_mechanisms_v1'), ('v3', 'composability_mechanisms_v2'), ('v4', 'composability_mechanisms_v3'),
                                                                ('v5', 'composability_mechanisms_v4'))}
P['v1'] = 'experiments/symmetry_composability_v1/results/e1_predictions.json'
V5 = 'experiments/composability_mechanisms_v4'
V3ALG = 'experiments/composability_mechanisms_v2/results/algebra.json'
V3GATES = [f'experiments/composability_mechanisms_v2/results/gates_{b}.json' for b in ('bart', 't5')]
V6AUD = 'experiments/composability_mechanisms_v5/data/audit.json'
V7P = 'experiments/composability_mechanisms_v6/results/patch/p_posthoc7.json'
V7R = 'experiments/composability_mechanisms_v6/results/predictions.json'
VT = 'experiments/composability_mechanisms_v6/results/theory/t_theory.json'
E1 = 'experiments/composability_mechanisms_v7/results/e1.json'          # v8 E1 (exploratory, CPU, before the v8 lock; v7 confirm7 encodings only)
_e1 = lambda kind, op, fn: fn(v[op] for k, v in read(E1)['cells'].items() if k.split('/')[2] == kind)
P8 = 'experiments/composability_mechanisms_v7/results/predictions.json'; D8 = 'experiments/composability_mechanisms_v7/results/d_run.json'
E28 = 'experiments/composability_mechanisms_v7/results/e2_run.json'; E2B = 'experiments/composability_mechanisms_v7/results/e2b.json'; N8G = 'experiments/composability_mechanisms_v7/results/n_gate.json'
_n8 = lambda bb: read(P8)['N']['per_backbone'][bb]
_g8c = lambda k: read(P8)['G']['cells'][k]['obs_rate']
P9R = 'experiments/composability_mechanisms_v8/results/predictions.json'; P9A, P9B, P9C, P9D = (f'experiments/composability_mechanisms_v8/results/p9{x}.json' for x in 'abcd')
_b9all = lambda: [(bb, d) for bb in ('bart', 't5') for d in ('weekday', 'month')]
_b9 = lambda r: read(P9R)['B'][r[0]][r[1]]
_s9 = lambda: [v['S'] for bb in ('bart', 't5') for v in read(P9R)['B'][bb].values() if 'S' in v]
_do9 = lambda: read(P9R)['DO']['gemma']['weekday']
P5B = 'experiments/composability_mechanisms_v3/results/patch/p5_transplant_bart.json'; P5T = 'experiments/composability_mechanisms_v3/results/patch/p5_transplant_t5.json'
V3AUD = 'experiments/composability_mechanisms_v2/data/audit.json'
ROUND_DIRS = ['symmetry_composability_v1', 'composability_mechanisms_v1', 'composability_mechanisms_v2', 'composability_mechanisms_v3', 'composability_mechanisms_v4', 'composability_mechanisms_v5', 'composability_mechanisms_v6', 'composability_mechanisms_v7', 'composability_mechanisms_v8', 'composability_mechanisms_v9', 'composability_mechanisms_v10', 'composability_mechanisms_v11', 'composability_mechanisms_v12', 'composability_mechanisms_v13', 'composability_mechanisms_v14', 'composability_mechanisms_v15']


def _v3_sk():
    """v3 exploratory analysis _s_k_vs_entry_order: per-plane update energy s_k of the full-rank operator, per backbone / domain."""
    a = read(V3ALG)['_s_k_vs_entry_order']; return {k: v for k, v in a.items() if isinstance(v, dict) and 's_k' in v}


def _v3_amp():
    """v3 pre-lock gate files: per-plane amplitude a_k and one-step change s_k of the canonical slot code, per backbone / domain."""
    return {f'{b}/{d}': v for f in V3GATES for b in [f.split('_')[-1][:-5]] for d, v in read(f)['amplitudes'].items()}


def _v6_tmpl(d, k):
    """v6 confirm6: number of held-out templates of a multi-template domain with at least k worlds after deduplication."""
    return sum(1 for n in read(V6AUD)['domains'][d]['templates'].values() if n >= k)


def _p2_rb(field):
    """v7 P2: BART month under-trained state editors (v1 C3, v3 C3-l3 / C3-l10, v4 P2b, v6 C3n900), one-way paths."""
    return [v[field] for k, v in read(V7P)['P2'].items() if k.startswith('v6C/bart/month/') and k.split('/')[3] in ('C3v1', 'C3l3v3', 'C3l10v3', 'P2b', 'C3n900') and k.rsplit('/', 1)[1] in ('plus', 'minus')]


def _k7_surv():
    """v7 K: Att2L-U8 seeds whose bind3 one-way R_30 >= 0.90 on confirm7."""
    return [int(s) for s, v in read(V7R)['K']['table']['bind3/Att2LU8/R30'].items() if v >= .90]


def _k7_cont(s):
    return read(V7R)['K']['exploratory'][f'contraction/Att2LU8_s{s}']


def _ce_slot_stays(key):
    s = read(f"{V5}/results/simulate_{key.split('/')[1]}.json.gz")[key]
    return sum(1 for i in range(len(s['start'])) if s['argmax']['full'][i][0] == s['start'][i])


DO9 = 'experiments/composability_mechanisms_v8'
DO9_FILES = [f'{DO9}/logs/73816.out', f'{DO9}/results/do_tokens2.json', f'{DO9}/results/do_prep_smol.json']


def _do9_other_failed():
    """v9 DO (DEVIATIONS 5-7): second-family candidates that failed the tokenization or full-repetition gate (0.99). Qwen2.5-1.5B:
    repetition (dev gate printed in the log of job 73816, the only record); OLMo-2-1B and Phi-3.5-mini: tokenization (do_tokens2);
    SmolLM2-1.7B: full repetition gate on weekday (do_prep_smol). Mistral-7B was never downloaded (disk quota) and is not counted."""
    qwen = [float(l.split()[-1]) for l in (REPO / DO9_FILES[0]).read_text().splitlines() if l.startswith('DO gate qwen ')]
    failed = {'qwen': bool(qwen) and min(qwen) < 0.99}
    failed |= {m: not v['passes'] for m, v in read(DO9_FILES[1])['tokens'].items() if 'passes' in v and 'SmolLM2' not in m}
    failed['smol'] = read(DO9_FILES[2])['domains']['weekday']['gate']['rate'] < 0.99
    assert len(failed) == 4 and all(failed.values()), failed
    return len(failed)


def _v4_r1_t5_other():
    """FF-r one-way R_2N on the T5Gemma cells of v4 R1 (exploratory, not evaluable) with r >= N - 1 where RRR-r fails (< 0.90),
    excluding the four cells that v5 Q16 then locked (v5 PLAN: chosen because FF-r reached 1.0 there in v4)."""
    n_of = {'weekday': 7, 'month': 12, 'hour': 12, 'compass8': 8}; locked = set(get(read(P['v5']), 'F/cells'))
    out = []
    for k, v in get(read(P['v4']), 'R/R1/cells').items():
        bb, dom, r = k.split('/'); r = int(r[1:])
        if bb == 't5' and r >= n_of[dom] - 1 and v['RRR_plus'] < .90 and f'{dom}/r{r}' not in locked: out.append(v['FF_plus'])
    return out


DERIVED = {
    'v9_do_other_failed': (_do9_other_failed, DO9_FILES),
    'v1_c1_r2_max': (lambda: max(v['rate'] for v in get(read(P['v1']), 'predictions/P5/observed/C1_R2').values()), [P['v1']]),
    'v2_g20_rrr16_min': (lambda: min(v['rate'] for v in get(read(P['v2']), 'G2_0/RRR16_R2N').values()), [P['v2']]),
    'v5_g50_c1_max': (lambda: max(v['rate'] for v in read(f'{V5}/results/g50_bart.json')['C1'].values()), [f'{V5}/results/g50_bart.json']),
    'v5_c1v1_r1_min': (lambda: min(v['naive_rate'] for k, v in get(read(P['v5']), 'L/cells').items() if k.split('/')[3].startswith('C1v1') and k.split('/')[4] in ('plus', 'minus')), [P['v5']]),
    'v5_g50_base_min': (lambda: min(v['rate'] for bb in ('bart', 't5') for v in read(f'{V5}/results/g50_{bb}.json')['base'].values()),
                        [f'{V5}/results/g50_bart.json', f'{V5}/results/g50_t5.json']),
    'v5_ce_slot_stays_bart': (lambda: _ce_slot_stays('L/bart/weekday/C1v1_s42/plus'), [f'{V5}/results/simulate_bart.json.gz']),
    'v5_ce_slot_stays_t5': (lambda: _ce_slot_stays('L/t5/month/C1U4n_s42/plus'), [f'{V5}/results/simulate_t5.json.gz']),
    'v4_u1_median_max': (lambda: max(get(read(P['v4']), 'U/U1/seed_median_R2N').values()), [P['v4']]),
    'v5_l4_c1u4_max': (lambda: max(v['R2N'] for k, v in get(read(P['v5']), 'L/L4/cells').items() if k.startswith('C1U4')), [P['v5']]),
    'v5_l4_c3u4_min': (lambda: min(v['R2N'] for k, v in get(read(P['v5']), 'L/L4/cells').items() if k.startswith('C3U4')), [P['v5']]),
    'v2_r1_sharp_count': (lambda: sum(1 for v in get(read(P['v2']), 'R1/observed').values() if v.get('sharp')), [P['v2']]),
    'v4_v0_s1_smallest': (lambda: sum(1 for v in get(read(P['v4']), 'V/V0/cells').values() if v['s1_smallest']), [P['v4']]),
    'v4_v0_a1_largest': (lambda: sum(1 for v in get(read(P['v4']), 'V/V0/cells').values() if v['a1_largest']), [P['v4']]),
    'v4_v0_cells': (lambda: len(get(read(P['v4']), 'V/V0/cells')), [P['v4']]),
    'v4_v0_a1_evaluable': (lambda: sum(1 for v in get(read(P['v4']), 'V/V0/cells').values() if v['a1_largest'] is not None), [P['v4']]),
    'v3_sk_s1_smallest': (lambda: sum(1 for v in _v3_sk().values() if min(v['s_k'], key=lambda k: v['s_k'][k]) == '1'), [V3ALG]),
    'v3_sk_cells': (lambda: len(_v3_sk()), [V3ALG]),
    'v34_s1_smallest_total': (lambda: DERIVED['v3_sk_s1_smallest'][0]() + DERIVED['v4_v0_s1_smallest'][0](), [V3ALG, P['v4']]),
    'v34_cells_total': (lambda: DERIVED['v3_sk_cells'][0]() + DERIVED['v4_v0_cells'][0](), [V3ALG, P['v4']]),
    'v3_a1_largest': (lambda: sum(1 for v in _v3_amp().values() if max(v, key=lambda k: v[k]['a']) == '1'), V3GATES),
    'v3_a_cells': (lambda: len(_v3_amp()), V3GATES),
    'v34_a1_largest_total': (lambda: DERIVED['v3_a1_largest'][0]() + DERIVED['v4_v0_a1_largest'][0](), V3GATES + [P['v4']]),
    'v34_a_cells_total': (lambda: DERIVED['v3_a_cells'][0]() + DERIVED['v4_v0_a1_evaluable'][0](), V3GATES + [P['v4']]),
    'v2_r1_domains': (lambda: len(get(read(P['v2']), 'R1/observed')), [P['v2']]),
    't1_p1_holds': (lambda: sum(x['holds'] for x in read(VT)['T1_1']), [VT]),
    't1_p1_cases': (lambda: len(read(VT)['T1_1']), [VT]),
    't2b_agree': (lambda: sum(v['agree'] for v in read(VT)['T2']['b'].values()), [VT]),
    't2b_n': (lambda: sum(v['n'] for v in read(VT)['T2']['b'].values()), [VT]),
    't2a_worst': (lambda: sum(v['worst_is_predicted'] for k, v in read(VT)['T2']['a'].items() if k.endswith('per_dim')), [VT]),
    't2a_ranks': (lambda: sum(v['ranks'] for k, v in read(VT)['T2']['a'].items() if k.endswith('per_dim')), [VT]),
    'v7_a1_n1_min': (lambda: min(v['plus_N_over_1'] for v in read(V7R)['A']['A1'].values()), [V7R]),
    'v7_a1_n1_max': (lambda: max(v['plus_N_over_1'] for v in read(V7R)['A']['A1'].values()), [V7R]),
    'v7_a1_alt_min': (lambda: min(v['alt_over_plus_2N'] for v in read(V7R)['A']['A1'].values()), [V7R]),
    'v7_a1_alt_max': (lambda: max(v['alt_over_plus_2N'] for v in read(V7R)['A']['A1'].values()), [V7R]),
    'v7_a2_cyc_min': (lambda: min(v['cycle_sum_ratio_median'] for v in read(V7R)['A']['A2'].values()), [V7R]),
    'v7_a2_cyc_max': (lambda: max(v['cycle_sum_ratio_median'] for v in read(V7R)['A']['A2'].values()), [V7R]),
    'v7_a2_dev_min': (lambda: min(v['train_template_dev']['cycle_sum_ratio_median'] for v in read(V7R)['A']['A2'].values()), [V7R]),
    'v7_a2_dev_max': (lambda: max(v['train_template_dev']['cycle_sum_ratio_median'] for v in read(V7R)['A']['A2'].values()), [V7R]),
    'v7_a3_max': (lambda: max(v['R2N']['rate'] for v in read(V7R)['A']['A3'].values()), [V7R]),
    'v8_e1_slot_P_min': (lambda: _e1('slot', 'P', min), [E1]),
    'v8_e1_slot_P_max': (lambda: _e1('slot', 'P', max), [E1]),
    'v8_e1_slot_M_min': (lambda: _e1('slot', 'M', min), [E1]),
    'v8_e1_slot_M_max': (lambda: _e1('slot', 'M', max), [E1]),
    'v8_e1_slot_Pinv_min': (lambda: _e1('slot', 'Pinv', min), [E1]),
    'v8_e1_slot_Pinv_max': (lambda: _e1('slot', 'Pinv', max), [E1]),
    'v8_e1_rrr_P_min': (lambda: _e1('rrr', 'P', min), [E1]),
    'v8_e1_rrr_P_max': (lambda: _e1('rrr', 'P', max), [E1]),
    'v8_e1_rrr_M_min': (lambda: _e1('rrr', 'M', min), [E1]),
    'v8_e1_rrr_M_max': (lambda: _e1('rrr', 'M', max), [E1]),
    'v8_e1_rrr_Pinv_min': (lambda: _e1('rrr', 'Pinv', min), [E1]),
    'v8_e1_rrr_Pinv_max': (lambda: _e1('rrr', 'Pinv', max), [E1]),
    'v9_b1a_r1_max': (lambda: max(_b9(r)['B1a']['R1'] for r in _b9all()), [P9R]), 'v9_b1b_x0_min': (lambda: min(_b9(r)['B1b']['R1_x0'] for r in _b9all()), [P9R]),
    'v9_b1b_other_max': (lambda: max(_b9(r)['B1b']['R1_other'] for r in _b9all()), [P9R]), 'v9_b1c_min': (lambda: min(_b9(r)['B1c']['R2N'] for r in _b9all()), [P9R]),
    'v9_lc1_r1_min': (lambda: min(_b9(r)['B2']['LoReFTC1']['median']['R1'] for r in _b9all()), [P9R]), 'v9_lc1_r2_max': (lambda: max(_b9(r)['B2']['LoReFTC1']['median']['R2'] for r in _b9all()), [P9R]),
    'v9_lc1_d_min': (lambda: min(_b9(r)['B2']['LoReFTC1']['median']['D'] for r in _b9all()), [P9R]), 'v9_lc1_r2n_max': (lambda: max(_b9(r)['B2']['LoReFTC1']['median']['R2N'] for r in _b9all()), [P9R]),
    'v9_lc3_min_kept': (lambda: min(_b9(r)['B2']['LoReFTC3U4']['median_R2N'] for r in _b9all() if r != ('t5', 'month')), [P9R]),
    'v9_lc3_t5_month': (lambda: _b9(('t5', 'month'))['B2']['LoReFTC3U4']['median_R2N'], [P9R]),
    'v9_b3_r2_max': (lambda: max(m['R2'] for r in _b9all() for m in _b9(r)['B3']['median'].values()), [P9R]), 'v9_b3_d_min': (lambda: min(m['D'] for r in _b9all() for m in _b9(r)['B3']['median'].values()), [P9R]),
    'v9_b3_r2n_max': (lambda: max(m['R2N'] for r in _b9all() for m in _b9(r)['B3']['median'].values()), [P9R]),
    'v9_b4_admitted': (lambda: sum(len(x['admitted']) for r in _b9all() for x in _b9(r)['B4']['editors'].values()), [P9R]),
    'v9_b4_trained': (lambda: sum(len(x['seeds']) for r in _b9all() for x in _b9(r)['B4']['editors'].values()), [P9R]),
    'v9_b4_u8_bart_wd': (lambda: _b9(('bart', 'weekday'))['B4']['editors']['U8']['median_admitted'], [P9R]),
    'v9_b4_r4n_max': (lambda: max((x['R4N_max_admitted'] or 0) for r in _b9all() for x in _b9(r)['B4']['editors'].values()), [P9R]),
    'v9_b5_t0_min': (lambda: min(read(P9R)['B'][bb][d]['B5']['R2N'] for bb in ('bart', 't5') for d in ('weekday', 'month')), [P9R]),
    'v9_b5_nat_min': (lambda: min(read(P9R)['B'][bb]['month-nat']['B5']['R2N'] for bb in ('bart', 't5')), [P9R]),
    'v9_s_c1_r2_max': (lambda: max([x['R2'] for r in _s9() for x in r['C1']['seeds'].values()] + [v for r in _s9() for v in r['v5_seeds']['C1_R2'].values()]), [P9R]),
    'v9_s_c3_min': (lambda: min([x['R2N'] for r in _s9() for x in r['C3U4']['seeds'].values()] + [v for r in _s9() for v in r['v5_seeds']['C3U4_R2N'].values()]), [P9R]),
    'v9_s_cells': (lambda: len(_s9()), [P9R]),
    'v9_do_r2n': (lambda: _do9()['DO1a']['R2N'], [P9R]), 'v9_do_rstar': (lambda: _do9()['DO1a']['rstar_pred'], [P9R]),
    'v9_do_f1p': (lambda: _do9()['DO2']['observed']['F1_plus'], [P9R]), 'v9_do_f1a': (lambda: _do9()['DO2']['observed']['F1_alt'], [P9R]),
    'v9_do_c1_r2': (lambda: _do9()['DO4']['R2'], [P9R]), 'v9_do_c1_d': (lambda: _do9()['DO4']['D'], [P9R]), 'v9_do_c3': (lambda: _do9()['DO5']['R2N'], [P9R]),
    'v9_do_agree': (lambda: _do9()['DO6']['agreement'], [P9R]), 'v9_do_naive': (lambda: _do9()['DO6']['naive'], [P9R]),
    'v9_b6_bart_re': (lambda: read(P9R)['B6']['bart']['month']['reencode']['seconds_per_step'], [P9R]), 'v9_b6_bart_lat': (lambda: read(P9R)['B6']['bart']['month']['latent']['seconds_per_step'], [P9R]),
    'v9_b6_t5_re': (lambda: read(P9R)['B6']['t5']['month']['reencode']['seconds_per_step'], [P9R]), 'v9_b6_t5_lat': (lambda: read(P9R)['B6']['t5']['month']['latent']['seconds_per_step'], [P9R]),
    'v9_b6_r2n_min': (lambda: min(v['reencode']['R2N'] for bb in ('bart', 't5') for v in read(P9R)['B6'][bb].values()), [P9R]),
    'v9_p9a_const_min': (lambda: min(v['constant_share_median'] for v in read(P9A).values()), [P9A]),
    'v9_p9a_cos_hi': (lambda: max(v['cos_canonical_abs_median'] for v in read(P9A).values()), [P9A]),
    'v9_p9a_null_hi': (lambda: max(v['null_cos_abs_median'] for v in read(P9A).values()), [P9A]), 'v9_p9a_null_lo': (lambda: min(v['null_cos_abs_median'] for v in read(P9A).values()), [P9A]),
    'v9_p9a_src_min': (lambda: min(v['probe']['source'] for v in read(P9A).values()), [P9A]), 'v9_p9a_tgt_max': (lambda: max(v['probe']['target'] for v in read(P9A).values()), [P9A]),
    'v9_p9b_ell_lo': (lambda: min(x['ellipticity_median'] for v in read(P9B).values() for x in v['natural'].values() if 'ellipticity_median' in x), [P9B]),
    'v9_p9b_ang_hi': (lambda: max(x['angle_dev_median_rad'] for v in read(P9B).values() for k, x in v['natural'].items() if k == '1'), [P9B]),
    'v9_p9b_scr_ang_lo': (lambda: min(v['scrmax']['1']['angle_dev_median_rad'] for v in read(P9B).values() if '1' in v.get('scrmax', {})), [P9B]),
    'v9_p9b_f1share_lo': (lambda: min(v['natural']['1']['energy_share_median'] for v in read(P9B).values()), [P9B]), 'v9_p9b_f1share_hi': (lambda: max(v['natural']['1']['energy_share_median'] for v in read(P9B).values()), [P9B]),
    'v9_p9c_v5_bart': (lambda: read(P9C)['v5_L/bart']['per_world']['latent_minus_majority']['diff'], [P9C]), 'v9_p9c_v5_t5': (lambda: read(P9C)['v5_L/t5']['per_world']['latent_minus_majority']['diff'], [P9C]),
    'v9_p9c_v5_lo': (lambda: min(read(P9C)[k]['per_world']['latent_minus_majority']['ci95'][0] for k in ('v5_L/bart', 'v5_L/t5')), [P9C]),
    'v9_p9c_nat_t5': (lambda: read(P9C)['v8_N/t5']['per_world']['latent_minus_majority']['diff'], [P9C]), 'v9_p9c_nat_t5_lo': (lambda: read(P9C)['v8_N/t5']['per_world']['latent_minus_majority']['ci95'][0], [P9C]),
    'v9_p9c_lb_lo': (lambda: min(v['learned_baseline']['accuracy'] for v in read(P9C).values() if isinstance(v, dict) and 'learned_baseline' in v), [P9C]),
    'v9_p9c_lb_hi': (lambda: max(v['learned_baseline']['accuracy'] for v in read(P9C).values() if isinstance(v, dict) and 'learned_baseline' in v), [P9C]),
    'v9_p9d_v5_min': (lambda: min(read(P9D)[k]['min'] for k in ('v5_L_CE/bart', 'v5_L_CE/t5')), [P9D]), 'v9_p9d_v8_min': (lambda: min(v['min'] for k, v in read(P9D).items() if k.startswith('v8')), [P9D]),
    'v8_n1_bart': (lambda: _n8('bart')['N1']['R2N'], [P8]), 'v8_n1_t5': (lambda: _n8('t5')['N1']['R2N'], [P8]),
    'v8_n2_bart': (lambda: _n8('bart')['N2']['R2N'], [P8]), 'v8_n2_t5': (lambda: _n8('t5')['N2']['R2N'], [P8]),
    'v8_n3_r1_min': (lambda: min(_n8(b)['N3']['R1'] for b in ('bart', 't5')), [P8]), 'v8_n3_r2_max': (lambda: max(_n8(b)['N3']['R2'] for b in ('bart', 't5')), [P8]),
    'v8_n3_d_min': (lambda: min(_n8(b)['N3']['D'] for b in ('bart', 't5')), [P8]),
    'v8_n4_f1p_bart': (lambda: _n8('bart')['N4']['observed']['F1_plus'], [P8]), 'v8_n4_f1p_t5': (lambda: _n8('t5')['N4']['observed']['F1_plus'], [P8]),
    'v8_n4_f1a_min': (lambda: min(_n8(b)['N4']['observed']['F1_alt'] for b in ('bart', 't5')), [P8]),
    'v8_n4_fn_max': (lambda: max(_n8(b)['N4']['observed']['Fnot1_plus'] for b in ('bart', 't5')), [P8]),
    'v8_n5_bart': (lambda: _n8('bart')['N5']['latent'], [P8]), 'v8_n5_t5': (lambda: _n8('t5')['N5']['latent'], [P8]),
    'v8_n5_naive_bart': (lambda: _n8('bart')['N5']['naive'], [P8]), 'v8_n5_naive_t5': (lambda: _n8('t5')['N5']['naive'], [P8]),
    'v8_n5_maj_bart': (lambda: _n8('bart')['N5']['majority_reference'], [P8]), 'v8_n5_maj_t5': (lambda: _n8('t5')['N5']['majority_reference'], [P8]),
    'v8_n_worlds': (lambda: read(N8G)['pools']['confirm8']['kept'], [N8G]),
    'v8_g1_r2_max': (lambda: max(v['G1']['R2'] for v in read(P8)['G']['domains'].values()), [P8]),
    'v8_g2_rstar_wd': (lambda: read(P8)['G']['domains']['weekday']['G2']['rstar_pred'], [P8]), 'v8_g2_rstar_mo': (lambda: read(P8)['G']['domains']['month']['G2']['rstar_pred'], [P8]),
    'v8_g2_r9_mo': (lambda: _g8c('month/RRR9/plus'), [P8]), 'v8_g2_r10_mo': (lambda: _g8c('month/RRR10/plus'), [P8]),
    'v8_g_ff9_mo': (lambda: _g8c('month/FF9/plus'), [P8]), 'v8_g_ff10_mo': (lambda: _g8c('month/FF10/plus'), [P8]),
    'v8_g6_min': (lambda: min(v['G6']['R2N'] for v in read(P8)['G']['domains'].values()), [P8]),
    'v8_g5_agree': (lambda: read(P8)['G']['G5']['prediction']['latent'], [P8]), 'v8_g5_naive': (lambda: read(P8)['G']['G5']['prediction']['naive'], [P8]),
    'v8_g5_dsep_n': (lambda: read(P8)['G']['G5']['D_separation']['n'], [P8]),
    'v8_ll_month16': (lambda: read(P8)['ladder']['t5_ll']['cells']['month/F_empty/plus']['obs_rate'], [P8]),
    'v8_bb_month_recon': (lambda: read('experiments/composability_mechanisms_v7/results/g_prep_t5_bb.json')['domains']['month']['reconstruction']['rate'], ['experiments/composability_mechanisms_v7/results/g_prep_t5_bb.json']),
    'v8_d_layer': (lambda: read(D8)['primary'], [D8]),
    'v8_d_rstar': (lambda: min(int(k[4:].split('/')[0]) for k, v in read(D8)['layer10']['cells'].items() if k.startswith('SRRR') and v['R2N'] >= .95), [D8]),
    'v8_d_f1p': (lambda: read(D8)['layer10']['cells']['F_{1}/plus']['R2N'], [D8]), 'v8_d_f1a': (lambda: read(D8)['layer10']['cells']['F_{1}/alt']['R2N'], [D8]),
    'v8_d_c1_r2_max': (lambda: max(v['R2'] for k, v in read(D8)['layer10']['cells'].items() if k.startswith('C1_')), [D8]),
    'v8_d_c1_d_min': (lambda: min(v['D'] for k, v in read(D8)['layer10']['cells'].items() if k.startswith('C1_')), [D8]),
    'v8_d_agree_min': (lambda: min(v['agree'] for k, v in read(D8)['layer10']['cells'].items() if not k.startswith('C1_')), [D8]),
    'v8_e2_r30_max': (lambda: max(v['R30'] for v in read(E28)['_summary'].values()), [E28]),
    'v8_e2_d100_r32_lo': (lambda: min(read(E28)[f'OR32/s{s}']['distance'][99] for s in (42, 43, 44)), [E28]),
    'v8_e2_d100_r32_hi': (lambda: max(read(E28)[f'OR32/s{s}']['distance'][99] for s in (42, 43, 44)), [E28]),
    'v8_e2_d100_full_lo': (lambda: min(read(E28)[f'ORfull/s{s}']['distance'][99] for s in (42, 43, 44)), [E28]),
    'v8_e2_d100_full_hi': (lambda: max(read(E28)[f'ORfull/s{s}']['distance'][99] for s in (42, 43, 44)), [E28]),
    'v8_e2b_dir_min': (lambda: min(v['direction_1-8'] for v in read(E2B)['_summary'].values()), [E2B]),
    'v7_a_combos': (lambda: len(read(V7R)['A']['A1']), [V7R]),
    'v7_k_survivors': (lambda: len(_k7_surv()), [V7R]),
    'v7_k_dist10_med': (lambda: float(np.median([_k7_cont(s)[9] for s in range(42, 50)])), [V7R]),
    'v7_k_dist30_min': (lambda: min(_k7_cont(s)[29] for s in _k7_surv()), [V7R]),
    'v7_k_dist30_max': (lambda: max(_k7_cont(s)[29] for s in _k7_surv()), [V7R]),
    'v7_k_dist100_min': (lambda: min(_k7_cont(s)[99] for s in _k7_surv()), [V7R]),
    'v7_k_dist100_max': (lambda: max(_k7_cont(s)[99] for s in _k7_surv()), [V7R]),
    'v7_k_l1next_min': (lambda: min(read(V7R)['K']['exploratory'][f'attention/Att2LU8_s{s}']['layer1']['next'] for s in _k7_surv()), [V7R]),
    'v7_k_l1next_count': (lambda: sum(1 for k, v in read(V7R)['K']['exploratory'].items() if k.startswith('attention/Att2LU8_') and v['layer1']['next'] >= .85), [V7R]),
    'v7_k_l1next_max': (lambda: max(read(V7R)['K']['exploratory'][f'attention/Att2LU8_s{s}']['layer1']['next'] for s in _k7_surv()), [V7R]),
    'v7_k5_r100_max': (lambda: max(read(V7R)['K']['table']['bind3/Att2LU8/R100'].values()), [V7R]),
    'rounds_locked': (lambda: sum(1 for f in LOCK.values() if (REPO / f).exists()), list(LOCK.values())),
    'v4_p5_t5_rel_min': (lambda: min(v['classes']['relative'] for k, v in read(P5T).items() if k.endswith('/median')), [P5T]),
    'v4_p5_bart_other_rel_max': (lambda: max(v['classes']['relative'] for k, v in read(P5B).items() if k.endswith('/median') and k.split('/')[0] not in ('weekday', 'month')), [P5B]),
    'v2_reuse_min_pct': (lambda: 100 * min(v['confirm2_worlds_with_text_in_v1_train_dev'] / v['confirm2_worlds'] for v in read(V3AUD)['v2_confirm2_text_reuse_report'].values()), [V3AUD]),
    'v2_reuse_max_pct': (lambda: 100 * max(v['confirm2_worlds_with_text_in_v1_train_dev'] / v['confirm2_worlds'] for v in read(V3AUD)['v2_confirm2_text_reuse_report'].values()), [V3AUD]),
    'gpu_total': (lambda: sum(read(f'experiments/{d}/run_ledger.json')['total_gpu_hours'] for d in ROUND_DIRS), [f'experiments/{d}/run_ledger.json' for d in ROUND_DIRS]),
    'v7_p1_precfail_min': (lambda: min(v['prec_pred_fail'] for k, v in read(V7P)['P1_by_domain'].items() if not k.endswith('/all')), [V7P]),
    'v7_p1_precfail_max': (lambda: max(v['prec_pred_fail'] for k, v in read(V7P)['P1_by_domain'].items() if not k.endswith('/all')), [V7P]),
    'v7_p1_over_total': (lambda: sum(v['over'] for k, v in read(V7P)['P1_by_domain'].items() if k.endswith('/all')), [V7P]),
    'v7_p1_under_total': (lambda: sum(v['under'] for k, v in read(V7P)['P1_by_domain'].items() if k.endswith('/all')), [V7P]),
    'v7_p2_prev_min': (lambda: 100 * min(_p2_rb('prev')), [V7P]),
    'v7_p2_prev_max': (lambda: 100 * max(_p2_rb('prev')), [V7P]),
    'v7_p2_start_min': (lambda: 100 * min(v['start'] for k, v in read(V7P)['P2'].items() if k.startswith('v6M/') and '/F_{1}/' in k and k.rsplit('/', 1)[1] in ('plus', 'minus')), [V7P]),
    'v7_p2_start_max': (lambda: 100 * max(v['start'] for k, v in read(V7P)['P2'].items() if k.startswith('v6M/') and '/F_{1}/' in k and k.rsplit('/', 1)[1] in ('plus', 'minus')), [V7P]),
    'v6_probes_total': (lambda: sum(read('experiments/composability_mechanisms_v5/results/calib_ctx_bart.json')['domains'][d]['probes'] for d in ('weekday', 'month')), ['experiments/composability_mechanisms_v5/results/calib_ctx_bart.json']),
    'v6_tmpl_used_weekday': (lambda: _v6_tmpl('weekday-mt', 10), [V6AUD]),
    'v6_tmpl_used_month': (lambda: _v6_tmpl('month-mt', 10), [V6AUD]),
    'v6_tmpl_used_hour': (lambda: _v6_tmpl('hour-mt', 10), [V6AUD]),
    'v6_tmpl_sparse': (lambda: sum(len(read(V6AUD)['domains'][d]['templates']) - _v6_tmpl(d, 10) for d in ('weekday-mt', 'month-mt', 'hour-mt')), [V6AUD]),
    'v6_tmpl_sparse_max_worlds': (lambda: max(n for d in ('weekday-mt', 'month-mt', 'hour-mt') for n in read(V6AUD)['domains'][d]['templates'].values() if n < 10), [V6AUD]),
    'v5_l3_state_cells': (lambda: sum(1 for v in get(read(P['v5']), 'L/L3/cells').values() if v['family'] != 'CE' and v['D'] is not None), [P['v5']]),
    'v5_f_rrr_max': (lambda: max(v['RRR'] for v in get(read(P['v5']), 'F/cells').values()), [P['v5']]),
    'v5_f_ff_min': (lambda: min(v['FF'] for v in get(read(P['v5']), 'F/cells').values()), [P['v5']]),
    'v2_a2_scrambled_composable': (lambda: sum(1 for k, v in get(read(P['v2']), 'A2/observed').items() if '/scr' in k and v['R_2N'] >= .90), [P['v2']]),
    'v2_a2_scrambled_total': (lambda: sum(1 for k in get(read(P['v2']), 'A2/observed') if '/scr' in k), [P['v2']]),
    'v4_v2b_held': (lambda: sum(1 for v in get(read(P['v4']), 'V/V2b/cells').values() if v['cls'] == 'H-ms'), [P['v4']]),
    'v4_r1_t5_other_n': (lambda: len(_v4_r1_t5_other()), [P['v4'], P['v5']]),
    'v4_r1_t5_other_ffmax': (lambda: max(_v4_r1_t5_other()), [P['v4'], P['v5']]),
    'v5_d_up': (lambda: sum(1 for v in get(read(P['v5']), 'D/cells').values() if v['std'] != v['ideal'] and v['dcp_R'] > v['std_R'] + .05), [P['v5']]),
    'v5_d_c': (lambda: sum(1 for v in get(read(P['v5']), 'D/cells').values() if v['std'] != v['ideal']), [P['v5']]),
}


from derived_v10 import DERIVED_V10
DERIVED.update(DERIVED_V10)
from derived_v11 import DERIVED_V11          # round 8 (lead): the eleventh round
DERIVED.update(DERIVED_V11)
from derived_v12 import DERIVED_V12          # round 10 (lead): the twelfth round
DERIVED.update(DERIVED_V12)
from derived_v13 import DERIVED_V13          # round 13 (lead): the thirteenth round
DERIVED.update(DERIVED_V13)
from derived_v14 import DERIVED_V14          # round 18 (lead): the fourteenth round
DERIVED.update(DERIVED_V14)
from derived_r19 import DERIVED_R19          # round 19 B56: sixth-round evidence (M2, M5 SC3U4)
DERIVED.update(DERIVED_R19)
from derived_v15 import DERIVED_V15          # round 20 (lead): the fifteenth round and the round-19 B-line (B55, B57, B58)
DERIVED.update(DERIVED_V15)
from derived_v16 import DERIVED_V16          # round 21 (lead): the sixteenth round and B63
DERIVED.update(DERIVED_V16)
from derived_r22 import DERIVED_R22          # round 23 (lead): the round-22 B-line (B70, CL77)
DERIVED.update(DERIVED_R22)
from derived_r24 import DERIVED_R24          # round 24 (lead): counts the R7 review asked for
DERIVED.update(DERIVED_R24)
from derived_r25 import DERIVED_R25          # round 25 (lead): the round-24 B-line B80 (CL78, CL79)
DERIVED.update(DERIVED_R25)
from derived_r26 import DERIVED_R26          # round 26 (lead): the round-25 B-line B85 (CL80)
DERIVED.update(DERIVED_R26)
from derived_r27 import DERIVED_R27          # round 27 (lead): latent replay, vote readout (CL76; R7d F5)
DERIVED.update(DERIVED_R27)
from derived_r28 import DERIVED_R28          # round 28 (lead): seventeenth round E1 and E2 (CL81, CL82)
DERIVED.update(DERIVED_R28)
from derived_r29 import DERIVED_R29          # round 30 v1 (Claude Code): the eighteenth round (experiments/round29), E1b and E3 (CL83-CL89)
DERIVED.update(DERIVED_R29)
from derived_r30 import DERIVED_R30          # round 30 v2: the nineteenth round (experiments/round30), CL90-CL93
DERIVED.update(DERIVED_R30)
from derived_r31 import DERIVED_R31          # round 31 v3: the twentieth round (experiments/round31), CL94-CL96
DERIVED.update(DERIVED_R31)
from derived_r26b import DERIVED_R26B        # round 26 B90 (Claude Code): the numerical check of Remark 2 (THEORY, CLtheoryRtwo*)
DERIVED.update(DERIVED_R26B)

# ---------------------------------------------------------------- round 7 (LEAD_ROUND7 B8): r*, protocol constants, item-19 numbers
P8 = 'experiments/composability_mechanisms_v7/results/predictions.json'
B4T = [f'experiments/composability_mechanisms_v8/results/train9_{b}_B4.json' for b in ('bart', 't5')]
PROT10 = 'experiments/composability_mechanisms_v9/protocol.json'


def _ll_month_rstar():
    """v8 ladder (exploratory), T5Gemma L-L month: smallest grid rank (incl. 16) with one-way R_2N >= 0.95, as scale_table.py; '$>16$' if none."""
    c = read(P8)['ladder']['t5_ll']['cells']; grid = sorted({int(k.split('/')[1][3:]) for k in c if k.startswith('month/RRR') and k.endswith('/plus')} | {16})
    ob = lambda q: c[f'month/{"F_empty" if q == 16 else f"RRR{q}"}/plus']['obs_rate']; r = next((q for q in grid if ob(q) >= .95), None)
    return '$>16$' if r is None else r


def _rk_rule_bound():
    """The 50% bound of the locked v10 RK rule ('RK-full <= 0.50' at r = N - 1), read from the protocol text."""
    import re as _re
    return float(_re.search(r'RK-full ≤ (\d\.\d+)', read(PROT10)['predictions']['RK']).group(1))


DERIVED.update({
    'v8_ll_month_rstar': (_ll_month_rstar, [P8]),
    'v9_b4_updates': (lambda: (lambda u: u.pop() if len(u) == 1 else u)({v['updates'] for f in B4T for v in read(f).values() if isinstance(v, dict) and 'updates' in v}), B4T),
    'v5_f_bart_ff_max': (lambda: max(v['FF'] for v in get(read(P['v5']), 'F/exploratory_bart_grid').values()), [P['v5']]),
    'v10_rk_rule_bound': (_rk_rule_bound, [PROT10]),
    'v7_confirm7_worlds': (lambda: sum(1 for l in (REPO / 'experiments/composability_mechanisms_v6/data/weekday/worlds.jsonl').read_text().split('\n') if '"confirm7"' in l), ['experiments/composability_mechanisms_v6/data/weekday/worlds.jsonl']),
    'r7_decided_total': (lambda: sum(read('paper/generated/expectations.json')['all'][k] for k in ('decided_as_expected', 'decided_against_expectation', 'decided_no_expectation')), ['paper/generated/expectations.json']),
})


# ---------- Round 9 (LEAD_ROUND9 B30): ledger additions ----------
V8R = 'experiments/composability_mechanisms_v8/results'
ROT_TARS = [f'{V8R}/shards_{bb}_{d}.tar.xz' for bb in ('bart', 't5') for d in ('weekday', 'month', 'month-nat')]


def _rot_worlds(doms):
    """Worlds per cell of the ninth-round analytic rotation (B5, unit cell = backbone x domain x path), from the tracked shard archives."""
    import tarfile, re as _re
    ns = set()
    for bb in ('bart', 't5'):
        for d in doms:
            with tarfile.open(REPO / f'{V8R}/shards_{bb}_{d}.tar.xz', 'r:xz') as tf:
                per = {}
                for m in tf:
                    q = _re.search(rf'chain_{bb}_{_re.escape(d)}_natural_Rot_(plus|minus|alt)_from_start_\d+\.jsonl$', m.name)
                    if not q: continue
                    for line in tf.extractfile(m).read().decode().splitlines():
                        if line.strip(): per.setdefault(q[1], set()).add(json.loads(line)['world_id'])
                assert per, (bb, d); ns.update(len(v) for v in per.values())
    assert len(ns) == 1, ns
    return ns.pop()


P8L = 'experiments/composability_mechanisms_v7/results/predictions.json'


def _ladder_rstar(bb, d='weekday'):
    """Observed r* of the scale table (scale_table.py): smallest grid rank (16 included) with one-way R_2N >= 0.95."""
    cells = read(P8L)['ladder'][bb]['cells']; grid = sorted({int(k.split('/')[1][3:]) for k in cells if k.startswith(f'{d}/RRR') and k.endswith('/plus')} | {16})
    ob = lambda q: cells[f'{d}/{"F_empty" if q == 16 else f"RRR{q}"}/plus']['obs_rate']
    return next((q for q in grid if ob(q) >= .95), '>16')


def _proto_thr(f, path, pat):
    import re as _re
    return float(_re.search(pat, str(get(read(f), path)))[1])


PROT_V2, PROT_V1, PROT_V4 = ('experiments/composability_mechanisms_v2/protocol.json', 'experiments/composability_mechanisms_v1/protocol.json',
                             'experiments/composability_mechanisms_v4/protocol.json')
DR10F = 'experiments/composability_mechanisms_v9/results/dr.json'


def _dr_dev(cid):
    import re as _re
    c = next(c for c in read(DR10F)['conditions'] if c['id'] == cid); return float(_re.search(r'dev [a-z ]*?(\d\.\d+)', c['reason'])[1])


DERIVED.update({
    'v9_b5_n_t0': (lambda: _rot_worlds(('weekday', 'month')), ROT_TARS), 'v9_b5_n_nat': (lambda: _rot_worlds(('month-nat',)), ROT_TARS),
    'v8_ladder_bb_rstar': (lambda: _ladder_rstar('t5_bb'), [P8L]), 'v8_ladder_ll_rstar': (lambda: _ladder_rstar('t5_ll'), [P8L]),
    'v8_ladder_bb_s1min': (lambda: 'yes' if read(P8L)['ladder']['t5_bb']['domains']['weekday']['G4']['holds'] else 'no', [P8L]),
    'v8_ladder_ll_s1min': (lambda: 'yes' if read(P8L)['ladder']['t5_ll']['domains']['weekday']['G4']['holds'] else 'no', [P8L]),
    'meta_thr_compose': (lambda: _proto_thr(PROT_V2, 'categories', r'composable >= (\d\.\d+)'), [PROT_V2]),
    'meta_thr_fail': (lambda: _proto_thr(PROT_V2, 'categories', r'fail <= (\d\.\d+)'), [PROT_V2]),
    'meta_thr_d_high': (lambda: _proto_thr(PROT_V4, 'predictions/L3a', r'D ≥ (\d\.\d+)'), [PROT_V4]),
    'meta_thr_d_low': (lambda: _proto_thr(PROT_V4, 'predictions/L3c', r'D ≤ (\d\.\d+)'), [PROT_V4]),
    'meta_thr_rstar': (lambda: _proto_thr(PROT_V1, 'predictions/R1/rule', r'R_2N >= (\d\.\d+)'), [PROT_V1]),
    'v10_dr_dev_n4': (lambda: _dr_dev('N4/t5/month-nat/F1_plus'), [DR10F]), 'v10_dr_dev_g3': (lambda: _dr_dev('G3/t5_9b/month/F1_plus'), [DR10F]),
    'v10_dr_dev_loreft': (lambda: _dr_dev('t5/LoReFTC3U4/month/R2N'), [DR10F]),
})



# Round 15 B47: the v1-v9 count and its two confirmation rates from the predictions table (generated/predictions_all.json, written by
# predictions_table.py before this script), so that the v3 gate G3_0 (added in round 13 B44) is counted. k without = confirmed + decided;
# k with = that plus the demoted rows that meet their original threshold (dr.json counts/meets, the removed-conditions table).
PALL = 'paper/generated/predictions_all.json'
V1_9 = tuple(f'v{i}' for i in range(1, 10))


def _v19(which):
    rows = [x for x in read(PALL) if x['round'] in V1_9 and not x.get('excluded')]
    k = sum(1 for x in rows if x['outcome'] in ('confirmed', 'decided'))
    if which == 'n': return len(rows)
    if which == 'without': return k / len(rows)
    if which == 'with': return (k + read(DR10F)['counts']['meets']) / len(rows)
    raise ValueError(which)


DERIVED.update({'v19_predictions': (lambda: _v19('n'), [PALL]), 'v19_rate_without': (lambda: _v19('without'), [PALL]),
                'v19_rate_with': (lambda: _v19('with'), [PALL, DR10F])})


def _seed_derived():
    """Round 15 B49 (LEAD_ROUND15 D4): per-seed ranges of the Table 1 rows (paper/scripts/seed_ranges.py), derived 'seed_<macro>'."""
    import seed_ranges as SR
    out = {}
    for key in SR.TAB1_KEYS:
        for bb in SR.BB:
            for end, i in (('Lo', 0), ('Hi', 1)):
                out[f'seed_{SR.macro(1, key, bb, end)}'] = ((lambda key=key, bb=bb, i=i: SR.seed_range(SR.tab1_seeds(bb, key))[i]), [SR.ST, SR.C3M])
    return out


DERIVED.update(_seed_derived())

def cp_worlds(f, path, v):
    """Rule 11 (LEAD_ROUND9 B27): an interval end (path .../ci95/0 or /1) of a proportion that is exactly 0 or 1 is the exact
    Clopper-Pearson bound over the distinct worlds of that record (its 'worlds' field, else its n), not the stored bootstrap / Wilson end."""
    import re
    from scipy.stats import beta as _beta
    m = re.fullmatch(r'(.*)/ci95/([01])', str(path))
    if not m: return v
    par = get(read(f), m[1])
    if not isinstance(par, dict) or par.get('value') not in (0, 1): return v
    W = int(par.get('worlds') or par['n']); k = round(par['value'] * W)
    lo = 0.0 if k == 0 else float(_beta.ppf(.025, k, W - k + 1)); hi = 1.0 if k == W else float(_beta.ppf(.975, k + 1, W - k))
    return (lo, hi)[int(m[2])]


def main():
    require_slurm(); cm = yaml.safe_load((PAPER / 'claim_map.yaml').read_text()); out = []; tex = ['% generated by paper/scripts/build_claims.py from the locked results; do not edit']
    locks = {r: read(f)['lock_commit'] if (REPO / f).exists() else None for r, f in LOCK.items()}
    for c in cm['claims']:
        rounds = sorted({p.split('/')[0] for p in c.get('predictions', []) + c.get('counter_predictions', [])}); nums = []; files = set()
        for n in c.get('numbers', []):
            name = macro_name(n['macro']); src = n.get('file')
            try:
                if 'derived' in n: fn, fs = DERIVED[n['derived']]; v = fn(); files.update(fs); src = f"derived:{n['derived']}"
                else: v = cp_worlds(n['file'], n['path'], get(read(n['file']), n['path'])); files.add(n['file'])
                if 'scale' in n: v = v * n['scale']
                txt = fmt_num(n['fmt'], v, n.get('round')); pend = False
            except (FileNotFoundError, KeyError):
                if not n.get('pending'): raise
                v, txt, pend = None, None, True
            nums.append(dict(macro=name, value=v, text=txt, source=src, path=n.get('path'), note=n.get('note'), pending=pend, **({'fmt': n['fmt'], 'round': n['round']} if n.get('round') else {})))
            tex.append(f'\\newcommand{{\\{name}}}{{\\TODO{{v6}}}}' if pend else f'\\newcommand{{\\{name}}}{{{txt}}}')
        out.append(dict(id=c['id'], zh=c['zh'], en=c['en'], nature=c['nature'], predictions=c.get('predictions', []),
                        counter_predictions=c.get('counter_predictions', []), exploratory_sources=c.get('exploratory_sources', []), figures=c.get('figures', []),
                        **({'notes': c['notes']} if c.get('notes') else {}), lock_commits={r: locks.get(r) for r in rounds}, evidence={f: sha(f) for f in sorted(files)}, numbers=nums))
    (PAPER / 'claims.yaml').write_text(yaml.safe_dump(dict(generated_by='paper/scripts/build_claims.py', lock_commits=locks, claims=out), allow_unicode=True, sort_keys=False))
    (PAPER / 'generated').mkdir(exist_ok=True); (PAPER / 'generated/numbers.tex').write_text('\n'.join(tex) + '\n')
    print('claims', len(out), 'numbers', sum(len(c['numbers']) for c in out), 'pending', sum(n['pending'] for c in out for n in c['numbers']), flush=True)


if __name__ == '__main__':
    main()
