"""Derived values of the twentieth round (experiments/round31) for build_claims.py (round 31 v3). Values come from the verdict files
(a31_verdicts.json, b31_verdicts.json), the post hoc file (posthoc31.json) and the descriptive diagnostic (diag31.json); r31_audit.py
re-computes the locked quantities from the raw texts."""
from common import read

R = 'experiments/round31/results'
A = f'{R}/a31_verdicts.json'
B = f'{R}/b31_verdicts.json'
PH = f'{R}/posthoc31.json'
DG = f'{R}/diag31.json'
AUD = 'paper/generated/r31_audit.json'
M = dict(Q='qwen3_32b', G='gemma')
SEEDS = dict(Q=(87, 88, 89), G=(84, 85, 86))
ORDW = ('a', 'b', 'c')


def a(m): return read(A)['models'][M[m]]


def ed(m, i): return f'C3U4_s{SEEDS[m][i]}'


def src_share(m):
    d = read(DG)[M[m]]; return 100 * sum(v['source_day'] for v in d.values()) / sum(v['n'] for v in d.values())


def intab_share(m):
    e = a(m)['lookup_errors_G']; tot = sum(sum(v['lap2_of_L_scenes'].values()) for k, v in e.items() if k != 'SRRR6')
    return 100 * sum(v['lap2_of_L_scenes'].get('in_table_wrong', 0) for k, v in e.items() if k != 'SRRR6') / tot


DERIVED_R31 = {
    'r31_n': (lambda: a('Q')['n'], [A]),
    'r31_audit_mismatches': (lambda: len(read(AUD)['mismatches']), [AUD]),
    'r31_reps': (lambda: a('Q')['D']['reps'], [A]),
}
for m in 'QG':
    DERIVED_R31[f'r31_{m}_G'] = ((lambda m=m: a(m)['G']), [A])
    DERIVED_R31[f'r31_{m}_D'] = ((lambda m=m: a(m)['D']['value']), [A])
    DERIVED_R31[f'r31_{m}_D_lo'] = ((lambda m=m: a(m)['D']['ci95_item'][0]), [A])
    DERIVED_R31[f'r31_{m}_D_hi'] = ((lambda m=m: a(m)['D']['ci95_item'][1]), [A])
    DERIVED_R31[f'r31_{m}_srrr_L'] = ((lambda m=m: a(m)['editors']['SRRR6']['L']), [A])
    DERIVED_R31[f'r31_{m}_srrr_W'] = ((lambda m=m: a(m)['editors']['SRRR6']['W']), [A])
    for i, w in enumerate(ORDW):
        DERIVED_R31[f'r31_{m}_L_{w}'] = ((lambda m=m, i=i: a(m)['editors'][ed(m, i)]['L']), [A])
        DERIVED_R31[f'r31_{m}_W_{w}'] = ((lambda m=m, i=i: a(m)['editors'][ed(m, i)]['W']), [A])
    DERIVED_R31[f'r31_{m}_lw_differ'] = ((lambda m=m: a(m)['repeat']['material']['lookup_differ']), [A])
    DERIVED_R31[f'r31_{m}_lw_total'] = ((lambda m=m: a(m)['repeat']['material']['lookup_total']), [A])
    DERIVED_R31[f'r31_{m}_src_share'] = ((lambda m=m: src_share(m)), [DG])
    DERIVED_R31[f'r31_{m}_intab_share'] = ((lambda m=m: intab_share(m)), [A])
    # post hoc, round-30 both new
    DERIVED_R31[f'r31_post_{m}_G'] = ((lambda m=m: read(PH)['models'][M[m]]['both_new']['G']), [PH])
    for i, w in enumerate(ORDW):
        DERIVED_R31[f'r31_post_{m}_L_{w}'] = ((lambda m=m, i=i: read(PH)['models'][M[m]]['both_new']['editors'][ed(m, i)]['L']), [PH])
DERIVED_R31['r31_post_Q_srrr_ID_only'] = (lambda: read(PH)['models']['qwen3_32b']['srrr6_ID_vs_both_new']['only_ID'], [PH])
DERIVED_R31['r31_post_Q_srrr_blocks'] = (lambda: read(PH)['models']['qwen3_32b']['srrr6_ID_vs_both_new']['blocks'], [PH])
DERIVED_R31['r31_post_Q_joint'] = (lambda: read(PH)['models']['qwen3_32b']['both_new']['step1_joint_copy']['n'], [PH])
DERIVED_R31['r31_post_Q_joint_srrr'] = (lambda: read(PH)['models']['qwen3_32b']['both_new']['step1_joint_copy']['SRRR6_M1'], [PH])
DERIVED_R31['r31_post_Q_joint_c1max'] = (lambda: max(read(PH)['models']['qwen3_32b']['both_new']['step1_joint_copy']['C1_M1']), [PH])
DERIVED_R31['r31_erratum_clean16_old'] = (lambda: read(PH)['p0b_erratum']['clean/16']['unique_old']['Ubar'], [PH])
DERIVED_R31['r31_erratum_clean16_plan'] = (lambda: read(PH)['p0b_erratum']['clean/16']['unique_plan']['Ubar'], [PH])
# Experiment B
DERIVED_R31.update({
    'r31_B_did': (lambda: read(B)['DiD']['value'], [B]),
    'r31_B_did_lo': (lambda: read(B)['DiD']['ci95_scene'][0], [B]),
    'r31_B_did_hi': (lambda: read(B)['DiD']['ci95_scene'][1], [B]),
    'r31_B_gap5': (lambda: read(B)['gap_C3U4_minus_C3']['L5']['value'], [B]),
    'r31_B_gap10': (lambda: read(B)['gap_C3U4_minus_C3']['L10']['value'], [B]),
})
for L in (5, 10):
    for arm in ('C3', 'C3U4'):
        for f in (min, max):
            DERIVED_R31[f'r31_B_J_L{L}_{arm}_{f.__name__}'] = ((lambda L=L, arm=arm, f=f: f(read(B)['J14'][f'L{L}/{arm}'])), [B])
    DERIVED_R31[f'r31_B_clean_L{L}'] = ((lambda L=L: read(B)[f'clean_L{L}']['J']), [B])
DERIVED_R31['r31_B_true'] = (lambda: read(B)['true_target']['J'], [B])

# ---- paper v4 (post hoc, descriptive; scripts/r31_v4_checks.py re-scores the saved texts) ----
CK = 'paper/generated/r31_v4_checks.json'


def ck(*path):
    v = read(CK)
    for p in path: v = v[p]
    return v


_Q = ('models', 'qwen3_32b')
DERIVED_R31.update({
    'r31v4_Q_copy14': (lambda: ck(*_Q, 'srrr6', 'copy14'), [CK]),
    'r31v4_Q_full14': (lambda: ck(*_Q, 'srrr6', 'copy_and_lookups14'), [CK]),
    'r31v4_Q_copyonly': (lambda: ck(*_Q, 'srrr6', 'copy14_with_lookup_error'), [CK]),
    'r31v4_Q_copy_pct': (lambda: 100 * ck(*_Q, 'srrr6', 'copy14') / ck(*_Q, 'srrr6', 'n'), [CK]),
    'r31v4_Q_exc_scenes': (lambda: len(ck(*_Q, 'srrr6', 'copy_exception_scenes')), [CK]),
    'r31v4_Q_exc_records': (lambda: ck(*_Q, 'srrr6', 'copy_error_records'), [CK]),
    'r31v4_Q_exc_ended': (lambda: ck(*_Q, 'srrr6', 'copy_error_records_ended'), [CK]),
    'r31v4_Q_exc_dayonly': (lambda: ck(*_Q, 'srrr6', 'copy_error_records_only_day'), [CK]),
    'r31v4_Q_G_both': (lambda: ck(*_Q, 'srrr6', 'G_both_laps_lookup_error'), [CK]),
    'r31v4_Q_drop87': (lambda: 100 * ck(*_Q, 'drop_seed', 'without_C3U4_s87', 'value'), [CK]),
    'r31v4_Q_drop87_lo': (lambda: 100 * ck(*_Q, 'drop_seed', 'without_C3U4_s87', 'ci95_item')[0], [CK]),
    'r31v4_Q_drop87_hi': (lambda: 100 * ck(*_Q, 'drop_seed', 'without_C3U4_s87', 'ci95_item')[1], [CK]),
    'r31v4_Q_cond87': (lambda: 100 * ck(*_Q, 'drop_seed', 'condit_fail', 'C3U4_s87', 'rate'), [CK]),
    'r31v4_Q_cond89': (lambda: 100 * ck(*_Q, 'drop_seed', 'condit_fail', 'C3U4_s89', 'rate'), [CK]),
    'r31v4_Q_src_all': (lambda: ck(*_Q, 'source_day', 'all_editors_all_scenes', 'source'), [CK]),
    'r31v4_Q_intab_all': (lambda: ck(*_Q, 'source_day', 'all_editors_all_scenes', 'in_table_wrong'), [CK]),
    'r31v4_Q_GL_err': (lambda: ck(*_Q, 'source_day', 'G_L_scenes_lap2', 'errors'), [CK]),
    'r31v4_Q_GL_intab': (lambda: ck(*_Q, 'source_day', 'G_L_scenes_lap2', 'in_table_wrong'), [CK]),
    'r31v4_Q_GL_src': (lambda: ck(*_Q, 'source_day', 'G_L_scenes_lap2', 'source'), [CK]),
    'r31v4_Q_GL_trunc': (lambda: ck(*_Q, 'source_day', 'G_L_scenes_lap2', 'truncated'), [CK]),
    'r31v4_B_gain5': (lambda: 100 * ck('B', 'gain_L5'), [CK]),
    'r31v4_B_loss10': (lambda: -100 * ck('B', 'gain_L10'), [CK]),
    'r31v4_B_did': (lambda: 100 * ck('B', 'DiD'), [CK]),
    'r31v4_B_did_lo': (lambda: 100 * ck('B', 'DiD_ci')[0], [CK]),
    'r31v4_B_did_hi': (lambda: 100 * ck('B', 'DiD_ci')[1], [CK]),
    'r31v4_B_abbr': (lambda: sum(v for k, v in ck('B', 'errors_total', 'NEXT').items() if k.startswith('abbreviation')), [CK]),
    'r31v4_B_abbr_right': (lambda: ck('B', 'errors_total', 'NEXT').get('abbreviation_of_right_day', 0), [CK]),
    'r31v4_B_abbr_prev': (lambda: sum(v for k, v in ck('B', 'errors_total', 'PREV').items() if k.startswith('abbreviation')), [CK]),
})
for m in 'QG':
    DERIVED_R31[f'r31v4_{m}_D_pt'] = ((lambda m=m: 100 * a(m)['D']['value']), [A])
    DERIVED_R31[f'r31v4_{m}_D_pt_lo'] = ((lambda m=m: 100 * a(m)['D']['ci95_item'][0]), [A])
    DERIVED_R31[f'r31v4_{m}_D_pt_hi'] = ((lambda m=m: 100 * a(m)['D']['ci95_item'][1]), [A])

# ---- paper v5: Experiment B per seed (J_2N out of 168) and the copy-only example (layer 5, C3 seed 91) ----
for L in (5, 10):
    for arm in ('C3', 'C3U4'):
        for i, w in enumerate(ORDW):
            DERIVED_R31[f'r31_B_J_L{L}_{arm}_{w}'] = ((lambda L=L, arm=arm, i=i: read(B)['J14'][f'L{L}/{arm}'][i]), [B])
DERIVED_R31['r31_B_L5_C3_s91_R'] = (lambda: read(B)['per_seed']['L5/C3/s91']['R14'], [B])
DERIVED_R31['r31_B_L5_C3_s91_J'] = (lambda: read(B)['per_seed']['L5/C3/s91']['J14'], [B])

def one(vals):
    """the single value shared by every condition (fails if the conditions differ)."""
    s = set(vals); assert len(s) == 1, s; return s.pop()


# ---- paper v6: the anatomy of the lap losses (post hoc, r31_v6_checks.json) and the repeat subset per condition (locked verdict file) ----
V6 = 'paper/generated/r31_v6_checks.json'
for m in ('Q', 'G'):
    for k in ('pairs', 'only_A', 'only_B', 'both_tables', 'both_same_step', 'distinct_scenes'):
        DERIVED_R31[f'r31v6_anat_{m}_{k}'] = ((lambda m=m, k=k: read(V6)['models'][M[m]]['loss_anatomy']['all_seeds'][k]), [V6])
    for h in ('alone', 'batch'):
        DERIVED_R31[f'r31v6_rep_{m}_{h}'] = ((lambda m=m, h=h: sum(v['differ'][h][t] for e, v in a(m)['repeat'].items() if e != 'material' and e != 'subset_cells'
                                                                       for t in ('LKA', 'LKB'))), [A])
        for i, w in enumerate(ORDW):
            for c, lw in (('10', 'L'), ('01', 'W')):
                DERIVED_R31[f'r31v6_rep_{m}_{w}_{h}_{lw}'] = ((lambda m=m, h=h, i=i, c=c: a(m)['repeat']['subset_cells'][h][ed(m, i)][c]), [A])
    for i, w in enumerate(ORDW):
        for c, lw in (('10', 'L'), ('01', 'W')):
            DERIVED_R31[f'r31v6_rep_{m}_{w}_main_{lw}'] = ((lambda m=m, i=i, c=c: a(m)['repeat']['subset_cells']['main'][ed(m, i)][c]), [A])
    DERIVED_R31[f'r31v6_rep_{m}_subG'] = ((lambda m=m: one(a(m)['repeat']['subset_cells'][h]['G'] for h in ('main', 'alone', 'batch'))), [A])
DERIVED_R31['r31v6_rep_per_condition'] = (lambda: read(V6)['models']['qwen3_32b']['repeat']['lookup_differ']['alone'][1], [V6])
DERIVED_R31['r31v6_rep_copy_records'] = (lambda: sum(v['repeat']['records']['copy'] for v in read(V6)['models'].values()), [V6])
DERIVED_R31['r31v6_rep_copy_differ'] = (lambda: sum(v['repeat']['text_differ'][h]['COPY'] + v['repeat']['copy_eos_differ'][h]
                                                    for v in read(V6)['models'].values() for h in ('alone', 'batch')), [V6])
DERIVED_R31['r31v6_rep_rules_agree'] = (lambda: int(all(v['repeat']['rules_agree'] for v in read(V6)['models'].values())), [V6])
for m in ('Q',):
    for i, w in enumerate(ORDW):
        DERIVED_R31[f'r31v6_{m}_R14_{w}'] = ((lambda m=m, i=i: read(V6)['models'][M[m]]['per_editor'][ed(m, i)]['R14']), [V6])
        DERIVED_R31[f'r31v6_{m}_Mbar14_{w}'] = ((lambda m=m, i=i: read(V6)['models'][M[m]]['per_editor'][ed(m, i)]['Mbar14']), [V6])
