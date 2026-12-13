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
