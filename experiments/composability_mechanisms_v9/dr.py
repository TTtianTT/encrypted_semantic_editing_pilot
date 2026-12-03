"""v10 DR (CPU; existing data only; PLAN v10 section 3, DR; review M3). Every locked prediction that was dropped or demoted before its lock
(the 17 'demoted' rows of the paper's predictions table, paper/composability ce1b1cc..20b1043, generated/predictions_all.json), with its
locked wording, the reason (dev simulation value or rule), the observed result and whether the observed result meets the original locked
threshold. Confirmation rate (confirmed + decided over all rows) without and with these conditions, a demoted condition counting as passed or
failed by its original threshold, or as not evaluable. Also lists the one condition of an exploratory unit dropped the same way (v8 ladder
G2/t5_ll/month/hi), which is not a locked prediction and not counted.
Inputs: the paper table (snapshot data/dr_predictions_all.json, copied from the paper branch, SHA256 recorded), the v7-v9 protocol.json
(locked wording, demotion strings) and predictions.json (observed results). Output: results/dr.json."""
from symutil import *

V7, V8, V9 = (EXP / f'composability_mechanisms_v{i}' for i in (6, 7, 8))


def main():
    require_slurm(); tab = read(ROOT / 'data/dr_predictions_all.json'); p7, p8, p9 = (read(D / 'protocol.json') for D in (V7, V8, V9))
    r7, r8, r9 = (read(D / 'results/predictions.json') for D in (V7, V8, V9)); dem8 = {s.split(':')[0]: s for s in p8['demotions']}; dem9 = {s.split(':')[0]: s for s in p9['demotions']}
    rows = []
    add = lambda rnd, pid, locked, kind, reason, observed, passes: rows.append(dict(round=rnd, id=pid, locked=locked, kind=kind, reason=reason, observed=observed, meets_locked_threshold=passes))
    for k in ('U1', 'U2'):
        add('v7', f'{k} (exploratory)', p7['predictions'][k], 'demoted to exploratory before the lock',
            f"dev pre-check: the checked predictor reduces to the slot readout (gain {p7['precheck_U']['pooled_gain']:.3f}; precheck_U)", 'gain over the slot readout 0 (U = slot readout)', False)
    k8 = r7['K']['K8']
    add('v7', 'K8 (exploratory)', p7['predictions']['K8'], 'demoted to exploratory before the lock', 'decided by construction (precheck_K)', f"median R_30 {k8['median']:.2f} ({k8['verdict']})", True)
    for bb in ('bart', 't5'):
        n2 = r8['N']['per_backbone'][bb]['N2']
        add('v8', f'N/{bb}/N2 (descriptive)', p8['predictions']['N2'], 'descriptive', dem8[f'N2/{bb}'], f"R_2N {n2['R2N']:.3f} ({n2['verdict']})", n2['R2N'] >= .80)
    n4 = r8['N']['per_backbone']['t5']['N4']['observed']['F1_plus']
    add('v8', 'N4/t5/month-nat/F1_plus', p8['predictions']['N4'] + ' [condition: F{1} one-way <= 0.20]', 'dropped', dem8['N4/t5/month-nat/F1_plus'], f'F{{1}} one-way R_2N {n4:.3f}', n4 <= .20)
    g3 = r8['G']['domains']['month']['G3']['observed']['F1_plus']
    add('v8', 'G3/t5_9b/month/F1_plus', p8['predictions']['G3'] + ' [condition: F{1} one-way <= 0.20]', 'dropped', dem8['G3/t5_9b/month/F1_plus'], f'F{{1}} one-way R_2N {g3:.3f}', g3 <= .20)
    for bb in ('bart', 't5'):
        for d in ('weekday', 'month', 'month-nat'):
            b5 = r9['B'][bb][d]['B5']
            add('v9', f'B/{bb}/{d}/B5 (descriptive)', p9['predictions']['B5'], 'descriptive', dem9[f'{bb}/B5/{d}/R2N'], f"R_2N {b5['R2N']:.3f} ({b5['verdict']})", b5['R2N'] >= .95)
    for bb, d in (('bart', 'month'), ('t5', 'weekday'), ('t5', 'month')):
        b4 = r9['B'][bb][d]['B4']; adm = sum(1 for e in b4['editors'].values() for s in e['seeds'].values() if not s.get('cannot_learn'))
        add('v9', f'B/{bb}/{d}/B4', p9['predictions']['B4'], 'descriptive', 'fewer than 2 admitted editors per variant (DEVIATIONS 5)', f'{adm} admitted editors', None)
    lc = r9['B']['t5']['month']['B2']['LoReFTC3U4']['median_R2N']
    add('v9', 't5/LoReFTC3U4/month/R2N', p9['predictions']['B2'] + ' [condition: LoReFT-C3U4 R_2N >= 0.95]', 'dropped', dem9['t5/LoReFTC3U4/month/R2N'], f'median R_2N {lc:.3f}', lc >= .95)
    ids = {r['id'] for r in tab if r['outcome'] == 'demoted'}; mine = {r['id'] for r in rows}
    assert ids == mine and len(rows) == 17, (sorted(ids - mine), sorted(mine - ids))
    n = len(tab); ok = sum(r['outcome'] in ('confirmed', 'decided') for r in tab)
    passed = sum(r['meets_locked_threshold'] is True for r in rows); failed = sum(r['meets_locked_threshold'] is False for r in rows); ne = sum(r['meets_locked_threshold'] is None for r in rows)
    res = dict(source=dict(file='data/dr_predictions_all.json', sha256=sha(ROOT / 'data/dr_predictions_all.json'), rows=n), conditions=rows,
               counts=dict(demoted=len(rows), dropped=sum(r['kind'] == 'dropped' for r in rows), meets=passed, misses=failed, not_evaluable=ne),
               rate_without=dict(k=ok, n=n, rate=ok / n, note='demoted rows count as not confirmed (the table as published)'),
               rate_with=dict(k=ok + passed, n=n, rate=(ok + passed) / n, note='demoted rows judged by their original thresholds; not evaluable ones count as not confirmed'),
               rate_evaluated_only=dict(without=dict(k=ok, n=n - len(rows), rate=ok / (n - len(rows))), with_=dict(k=ok + passed, n=n - ne, rate=(ok + passed) / (n - ne))),
               dropped_dropped_only=[r['id'] for r in rows if r['kind'] == 'dropped'],
               exploratory_unit_drop=[s for s in p8['demotions'] if s.startswith('G2/t5_ll')])
    dump(ROOT / 'results/dr.json', res); print(json.dumps(res['counts']), json.dumps(res['rate_without']), json.dumps(res['rate_with']), flush=True)


if __name__ == '__main__':
    main()
