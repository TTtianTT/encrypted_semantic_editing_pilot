"""W4 (CPU): every locked prediction of v1-v5 (and v6 when merged) with its verdict, from each round's results file; appendix table
(generated/tables/predictions_all.tex), Table 2 counts (generated/tables/table2.tex) and generated/predictions_all.json.
A prediction = a node of the round's predictions file carrying 'verdict', 'pass_' or 'holds' (per-cell tables, observed blocks and the
top-level 'verdicts' summary are not descended into / not double counted). Outcome classes: confirmed (pass / holds true), failed
(fail / holds false), decided (a named hypothesis won; which one the plan predicted is recorded by the lead in claim_map.yaml), mixed
(mixed / neither / no winner), not evaluable (not evaluable / not decidable / None)."""
from common import *

ROUNDS = [('v1', 'symmetry_composability_v1', 'results/e1_predictions.json'), ('v2', 'composability_mechanisms_v1', 'results/predictions.json'),
          ('v3', 'composability_mechanisms_v2', 'results/predictions.json'), ('v4', 'composability_mechanisms_v3', 'results/predictions.json'),
          ('v5', 'composability_mechanisms_v4', 'results/predictions.json'), ('v6', 'composability_mechanisms_v5', 'results/predictions.json'),
          ('v7', 'composability_mechanisms_v6', 'results/predictions.json'), ('v8', 'composability_mechanisms_v7', 'results/predictions.json'),
          ('v9', 'composability_mechanisms_v8', 'results/predictions.json'), ('v10', 'composability_mechanisms_v9', 'results/predictions.json'),
          ('v11', 'composability_mechanisms_v10', 'results/predictions.json'), ('v12', 'composability_mechanisms_v11', 'results/predictions.json'),
          ('v13', 'composability_mechanisms_v12', 'results/predictions.json'), ('v14', 'composability_mechanisms_v13', 'results/predictions.json'),
          ('v15', 'composability_mechanisms_v14', 'results/predictions.json'), ('v16', 'composability_mechanisms_v15', 'results/predictions.json'),
          ('v17', 'round27', 'results/predictions.json'),      # round 28 B103: the seventeenth round (ledger27.py)
          ('v18', 'round29', 'results/predictions.json'),      # round 30 v1: the eighteenth round (ledger29.py)
          ('v19', 'round30', 'results/predictions.json'),      # round 30 v2: the nineteenth round (ledger30.py)
          ('v20', 'round31', 'results/predictions.json')]      # round 31 v3: the twentieth round (ledger31.py)
GATES = {'v4': [('G4_0', 'g40')], 'v5': [('G5_0', 'g50')], 'v6': [('G6_0', 'g60')]}
# LEAD_ROUND12 B44: the third round's gate is a node of its predictions file whose verdict key is 'pass' (not 'pass_'), so walk() does not
# pick it up; it is read here and entered as v3/G3_0 in the same form as the other gates.
INLINE_GATES = {'v3': [('G3_0', 'G3_0', 'pass')]}
NOTES = {('v6', 'K/K2'): '(superseded: not replicated in v7 (K5/K7))', ('v6', 'K/Q17prime'): '(K2 not replicated in v7)'}   # B28
CONTROL = {('v2', 'B1'), ('v3', 'B/B1p'), ('v4', 'X/X1'), ('v5', 'B/B1'), ('v6', 'K/K4'), ('v7', 'K9 (secondary)')}   # name3 / bind3fix: no routing (a(i))
# LEAD_ROUND7 B5 (M4): the expectation written in each round's plan at its lock commit (git show <lock>:experiments/<dir>/PLAN.md, line
# numbers of that file). Written = an explicit expectation ('负责人的预期', '预期'), or a prediction table that names one hypothesis as the
# prediction against a rival ('预测' / '对立', '支持方' / '对立方', 'H-x | 对立假设', 'H-x: ...; 对立: ...'). A table that lists the competing
# hypotheses side by side without naming one is 'none'. Keys: (round, prediction id as in the table, prefix match on '/'-components).
EXPECT = {
    ('v3', 'T/T2'): ('H-instr', 'v3 plan l. 323'),
    ('v5', 'L/per_backbone'): ('H-latent', 'v5 plan l. 188-191'), ('v5', 'L/new'): ('H-latent', 'v5 plan l. 188-191'),
    ('v5', 'L/L1'): ('H-latent', 'v5 plan l. 188-190'), ('v5', 'L/L2'): ('H-latent', 'v5 plan l. 188-191'), ('v5', 'L/Q14'): ('H-latent', 'v5 plan l. 188-191'),
    ('v5', 'L/Q14prime'): ('H-detector', 'v5 plan l. 188, 192-194'), ('v5', 'L/L4'): ('H-shortcut', 'v5 plan l. 188, 195'),
    ('v6', 'K/K1'): ('H-representable', 'v6 plan l. 334-336'), ('v6', 'K/K2'): ('H-closure', 'v6 plan l. 334, 337'),
    ('v7', 'Q21'): ('H-fix', 'v7 plan l. 154, 316-320'), ('v7', 'Q22'): ('H-cycle', 'v7 plan l. 155, 336-340'),
    ('v7', 'K5'): ('H-closed', 'v7 plan l. 366-368'), ('v7', 'K7'): ('H-representable', 'v7 plan l. 366, 370'),
    ('v8', 'N/bart/Q24'): ('H-natural', 'v8 plan l. 492'), ('v8', 'N/t5/Q24'): ('H-natural', 'v8 plan l. 492'), ('v8', 'N/Q24'): ('H-natural', 'v8 plan l. 492'),
    ('v9', 'B/bart/weekday/B4'): ('H-counter', 'v9 plan l. 107-109'),
    ('v10', 'CV'): ('H-const-instr', 'v10 plan l. 110'), ('v10', 'CVbest'): ('H-const-instr', 'v10 protocol: rules as CV (lead decision at the lock; not in the plan)'),
    ('v10', 'TF/bart/weekday/TFcyc'): ('H-target-needed', 'v10 plan l. 133-134'), ('v10', 'TF/bart/weekday/TFinv'): ('H-target-needed', 'v10 plan l. 133-134'),
    ('v10', 'TF/bart/month/TFcyc'): ('H-target-needed', 'v10 plan l. 133-134'), ('v10', 'TF/bart/month/TFinv'): ('H-target-needed', 'v10 plan l. 133-134'),
    ('v10', 'TF/t5/weekday/TFcyc'): ('H-target-needed', 'v10 plan l. 133-134'), ('v10', 'TF/t5/weekday/TFinv'): ('H-target-needed', 'v10 plan l. 133-134'),
    ('v10', 'TF/t5/month/TFcyc'): ('H-target-needed', 'v10 plan l. 133-134'), ('v10', 'TF/t5/month/TFinv'): ('H-target-needed', 'v10 plan l. 133-134'),
    # v11 (LEAD_ROUND8 B19): the lead's expectations in the locked PLAN.md (git show 8758530:experiments/composability_mechanisms_v10/PLAN.md)
    ('v11', 'PC/PCU4/b1/2of3'): ('>= 2 of 3 state', 'v11 plan l. 108-109'), ('v11', 'PC/PCU4/b10/2of3'): ('>= 2 of 3 state', 'v11 plan l. 108-109'),
    **{('v11', f'PC/{c}/{b}/b0.1'): ('H-label-instr', 'v11 plan l. 108, 111') for c in ('bart/weekday', 'bart/month', 't5/month') for b in ('PC1', 'PCU4')},
    ('v11', 'PC/bart/weekday/PC1/b10'): ('H-label-state', 'v11 plan l. 108, 110'),
    ('v11', 'TFB'): ('H-tradeoff', 'v11 plan l. 132'), ('v11', 'FA'): ('H-fit', 'v11 plan l. 181'),
    **{('v11', f'CONS/{bb}/{f}'): ('H-het-state', 'v11 plan l. 225-226') for bb in ('bart', 't5') for f in ('RRR16', 'SRRR', 'C3U4')},
    ('v11', 'CONS/bart/C1'): ('H-het-instr', 'v11 plan l. 225, 227'), ('v11', 'CONS/t5/C1'): ('H-het-instr', 'v11 plan l. 225, 227'),
    ('v11', 'DS'): ('H-ds-same', 'v11 plan l. 246'), ('v11', 'DX'): ('H-dx-robust', 'v11 plan l. 263'), ('v11', 'DR'): ('H-dr-state', 'v11 plan l. 272'),
}
NONE_NOTE = {('v10', 'TF'): 'two-sided, v10 plan l. 135', ('v10', 'RK'): 'v10 plan l. 156-159: the hypotheses side by side',   # round 8: the renderer adds 'none (...)'
             ('v11', 'PC'): 'v11 plan l. 108-112'}
NONE_EXACT = {}
# Round 9 (LEAD_ROUND9 B28): the PC unit decision counts against expectation (the PC-U4 expectation, >= 2 of 3 combinations state at
# beta 1 and 10, implied the decision 'can'); the optional DR unit's operational choices were written after the lock: its rows stay in the
# table as exploratory and are not counted (Table 4, expectations.json, CL38).
EXPECT[('v11', 'PC/unit')] = ('can', 'v11 plan l. 104-112: implied by the PC-U4 expectation')
EXCLUDED = {'v11': ('DR/',)}
EXCLUDED_OUTCOME = 'exploratory (operational choices written after the lock)'
ORD = {f'v{i}': w for i, w in enumerate(('', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth', 'twentieth')) if i}


def render_source(r, pid, s):
    """B29: the rendered source names the round and the unit, not the plan's line numbers or internal file names."""
    import re
    unit = pid.split(' ')[0].split('/')[0]
    s = re.sub(r'\b(v\d+) plan l\. [\d, \-]+(:?)', lambda m: f'{ORD[m[1]]}-round plan, unit {unit}' + m[2], s)
    s = re.sub(r'\b(v\d+) protocol\b', lambda m: f'{ORD[m[1]]}-round protocol', s)
    s = s.replace('lead decision at the lock', 'decided at the lock').replace('the lead', 'the authors')
    return s


EXPECT_RULE = ('written = an explicit expectation or a prediction table that names one hypothesis as the prediction against a rival, in the '
               'plan at the lock commit; a table listing the hypotheses side by side = none; directional predictions = prediction')
STRICT = ('v3 plan l. 323', 'v10 plan l. 110', 'v10 plan l. 133', 'v11 plan l. 108', 'v11 plan l. 132', 'v11 plan l. 181', 'v11 plan l. 225',
          'v11 plan l. 246', 'v11 plan l. 263', 'v11 plan l. 272', 'v12 plan l. 105', 'v12 plan l. 136', 'v12 plan l. 151', 'v12 plan l. 168',
          'v13 plan l. 78', 'v13 plan l. 90', 'v13 plan l. 102', 'v13 plan l. 115', 'v13 plan l. 138',
          'v14 plan l. 80', 'v14 plan l. 92', 'v14 plan l. 106', 'v14 plan l. 117', 'v15 plan l. 57', 'v15 plan l. 83', 'v15 plan l. 88', 'v15 plan l. 123',
          'v16 plan l. 32', 'v16 plan l. 47', 'v16 plan l. 69', 'v16 plan l. 74',
          'v17 plan l. 171', 'v17 plan l. 211', 'v17 plan l. 212', 'v17 plan l. 213', 'v17 plan l. 215', 'v17 plan l. 223', 'v17 plan l. 117', 'v18 plan l. 139', 'v18 plan l. 224', 'v18 plan l. 277', 'v19 plan l. 95', 'v19 plan l. 107', 'v19 plan l. 146', 'v20 plan l. 66', 'v20 plan l. 98')   # round 30 v1: v18; round 28 B103   # round 21 B65: v16; round 20 B60: v14 (omitted in B54) and v15   # strict reading: the plan line itself says 'expectation' (预期 / 负责人的预期)


def expectation(r, pid):
    comps = pid.split(' ')[0].split('/')
    for n in range(len(comps), 0, -1):
        k = (r, '/'.join(comps[:n]))
        if k in EXPECT: return EXPECT[k]
    return None


def decided_class(x):
    """B5: 'decided' split by the written expectation: as expected / against expectation / no expectation."""
    e = expectation(x['round'], x['id'])
    if e is None: return 'no expectation'
    tok = str(x['verdict']).split(' ')[0]; ok = tok == e[0] if e[0] == 'can' else tok.startswith(e[0])      # 'cannot' is not 'can'
    return 'as expected' if ok and not str(x['verdict']).startswith('parts') else 'against expectation'


SKIP = {'cells', 'table', 'observed', 'S2_table', 'S3_cells', 'verdicts', 'per_seed', 'exploratory', 'lock', 'admission', 'confirm_geometry', 'consistency', 'g60'}


def outcome(n):
    if "verdict" not in n and "pass_" not in n and "holds" not in n:
        if isinstance(n.get("frozen"), bool): v = n["frozen"]             # v3 HS2 / HS3: frozen-plane signature (True = as predicted)
        elif "winner" in n: v = n["winner"] or "no winner"                 # v3 HS4: scored comparison without a unique winner
        else: v = None
    else: v = n.get("verdict", n.get("pass_", n.get("holds")))
    if v is True or v == 'pass': return 'confirmed', v
    if v is False or v == 'fail': return 'failed', v
    if v is None: return 'not evaluable', v
    s = str(v)
    if s.startswith(('not evaluable', 'not decidable')): return 'not evaluable', v
    if s in ('mixed', 'neither', 'no winner') or s.startswith(('mixed', 'tie')): return 'mixed', v
    return 'decided', v


def v7_rows(d):
    """v7 (and later): results/paper_export.json lists every locked prediction once with its kind; predictions demoted to exploratory by a
    pre-lock discriminability check are their own class. R4 combines its two parts; U4 holds iff the precision of a predicted failure is
    >= 0.90 in every family."""
    exp = read(f"experiments/{d}/results/paper_export.json"); pr = read(f"experiments/{d}/results/predictions.json"); out = []
    for e in exp:
        pid, v, kind = e["id"].split("/", 1)[1], e["verdict"], e["kind"] or ""
        if pid == "R4": v = f"A {pr['R']['R4']['A']['status']}; B {pr['R']['R4']['B']['status']}"; cls = "confirmed" if v.count("confirmed") == 2 else "failed" if "confirmed" not in v else "mixed"
        elif pid == "U4": prec = pr["U"]["U4"]["precision"]; v = all(x is not None and x >= .90 for x in prec.values()); cls = "confirmed" if v else "failed"
        elif pid == "K9": v = pr["K"]["K9"]["holds"]; cls = "confirmed" if all(v.values()) else "failed" if not any(v.values()) else "mixed"
        elif kind.startswith("exploratory"): cls = "demoted"
        else: cls = outcome(dict(verdict=v))[0]
        out.append(dict(id=pid + ("" if kind in ("primary", "") else f" ({kind.split(' (')[0]})"), verdict=v, outcome=cls))
    return out




def v8_rows(d):
    """v8: N1-N5 and Q24 per backbone, Q24 overall; G1-G4, G6 per domain, G5, Q25; conditions dropped by the pre-lock checks and N2 (descriptive)
    are their own class ('demoted'); G8_0 is the post-lock sanity gate computed from the same chains (AMENDMENT_03)."""
    p = read(f"experiments/{d}/results/predictions.json"); pr = read(f"experiments/{d}/protocol.json"); out = []
    tf = lambda v: 'confirmed' if v is True else 'failed' if v is False else 'not evaluable'
    for bb, r in p['N']['per_backbone'].items():
        out.append(dict(id=f'N/{bb}/N1', verdict=r['N1']['verdict'], outcome={'holds': 'confirmed', 'opposing': 'failed'}.get(r['N1']['verdict'], 'mixed')))
        out.append(dict(id=f'N/{bb}/N2 (descriptive)', verdict=r['N2']['verdict'], outcome='demoted'))
        for k in ('N3', 'N4', 'N5'): out.append(dict(id=f'N/{bb}/{k}', verdict=r[k]['holds'], outcome=tf(r[k]['holds'])))
        out.append(dict(id=f'N/{bb}/Q24', verdict=r['Q24'], outcome='mixed' if r['Q24'] == 'mixed' else 'decided'))
    out.append(dict(id='N/Q24', verdict=p['N']['Q24'], outcome='mixed' if p['N']['Q24'].startswith('mixed') else 'decided'))
    for dm, r in p['G']['domains'].items():
        for k in ('G1', 'G2', 'G3', 'G4', 'G6'): out.append(dict(id=f'G/{dm}/{k}', verdict=r[k]['holds'], outcome=tf(r[k]['holds'])))
    out.append(dict(id='G/G5', verdict=p['G']['G5']['holds'], outcome=tf(p['G']['G5']['holds'])))
    q = p['G']['Q25']; out.append(dict(id='G/Q25', verdict=q if isinstance(q, str) else 'not holding: ' + ', '.join(q['not_holding']), outcome='decided' if isinstance(q, str) else 'mixed'))
    for dm in pr['demotions']:
        if dm.startswith(('N4/', 'G3/')): out.append(dict(id=dm.split(':')[0], verdict='dropped before the lock', outcome='demoted'))
    g = [p['N']['per_backbone'][bb]['N1']['R2N'] for bb in ('bart', 't5')] + [p['G']['cells'][f'{dm}/F_empty/plus']['obs_rate'] for dm in ('weekday', 'month')]
    out.append(dict(id='G8_0 (post-lock gate, third amendment)', verdict=min(g) >= .95, outcome=tf(min(g) >= .95)))
    return out




def v9_rows(d):
    """v9: per backbone and domain B1a-B1c, B2, B3, B4, B5 (descriptive), S; DO1a-DO6 and 'replicates' per (model, domain); G9_0; the
    conditions dropped by the pre-lock check are demoted."""
    p = read(f"experiments/{d}/results/predictions.json"); pr = read(f"experiments/{d}/protocol.json"); out = []
    tf = lambda v: 'confirmed' if v is True else 'failed' if v is False else 'not evaluable'
    dec = lambda v, good: 'confirmed' if v == good else 'mixed' if v in ('mixed', None) else 'failed'
    for bb, doms in p['B'].items():
        for dm, r in doms.items():
            if 'B1a' in r: out.append(dict(id=f'B/{bb}/{dm}/B1a', verdict=r['B1a']['verdict'], outcome=dec(r['B1a']['verdict'], 'H-cancel')))
            if 'B1b' in r: out.append(dict(id=f'B/{bb}/{dm}/B1b', verdict=r['B1b']['holds'], outcome=tf(r['B1b']['holds'])))
            if 'B1c' in r: out.append(dict(id=f'B/{bb}/{dm}/B1c', verdict=r['B1c']['verdict'], outcome=dec(r['B1c']['verdict'], 'H-state-aware')))
            for k, good in (('B2', 'H-objective'), ('B3', 'H-objective')):
                if k in r: out.append(dict(id=f'B/{bb}/{dm}/{k}', verdict=r[k]['verdict'], outcome=dec(r[k]['verdict'], good)))
            if 'B4' in r: out.append(dict(id=f'B/{bb}/{dm}/B4', verdict=r['B4']['verdict'], outcome='demoted' if r['B4']['verdict'] == 'descriptive' else 'decided' if r['B4']['verdict'] in ('H-counter', 'H-state') else 'mixed'))
            if 'B5' in r: out.append(dict(id=f'B/{bb}/{dm}/B5 (descriptive)', verdict=r['B5']['verdict'], outcome='demoted'))
            if 'S' in r:
                for v in ('C1', 'C3U4'): out.append(dict(id=f'S/{bb}/{dm}/{v}', verdict=f"{r['S'][v]['passing']}/5", outcome=tf(r['S'][v]['holds'])))
    for m, doms in p['DO'].items():
        for dm, r in doms.items():
            if 'skipped' in r: out.append(dict(id=f'DO/{m}/{dm}', verdict=f"not evaluated ({r['skipped']})", outcome='not evaluable')); continue
            for k in ('DO1a', 'DO2', 'DO3', 'DO4', 'DO5', 'DO6'): out.append(dict(id=f'DO/{m}/{dm}/{k}', verdict=r[k]['holds'], outcome=tf(r[k]['holds'])))
            out.append(dict(id=f'DO/{m}/{dm}/DO1b (secondary)', verdict=r['DO1b']['holds'], outcome=tf(r['DO1b']['holds'])))
            out.append(dict(id=f'DO/{m}/{dm}/replicates', verdict=r['replicates'], outcome=tf(r['replicates'])))
    for dm in pr['demotions']:
        if 'dropped' in dm: out.append(dict(id=dm.split(':')[0], verdict='dropped before the lock', outcome='demoted'))
    out.append(dict(id='G9_0 (post-lock gate)', verdict=p['G9_0'], outcome=tf(p['G9_0'])))
    return out



def v10_rows(d):
    """v10: G10_0 (post-lock gate); CV per (backbone, domain, placement CVc1 / CVslot) and CV-best per (backbone, domain) against the
    lead's expectation H-const-instr; TF per (objective, backbone, domain): TFcyc and TFinv against H-target-needed, TFcycU two-sided
    (a named hypothesis = decided), 'not learned' (no admitted seed) = not evaluable; RK only in the judged combinations (r* of RK-full
    > N - 1; the prediction is not defined elsewhere), a named hypothesis = decided; RK_fund; ORD_C1 per backbone and ORD_state per
    (backbone, editor). Descriptive units (CVst, HP, PB, DA, DR, ST) and the non-admitted TF editors carry no verdict and are not rows."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    tf = lambda v: 'confirmed' if v is True else 'failed' if v is False else 'not evaluable'
    dec = lambda v, good: 'confirmed' if v == good else 'mixed' if str(v).startswith('mixed') else 'not evaluable' if v in (None, 'not learned') else 'failed'
    out.append(dict(id='G10_0 (post-lock gate)', verdict=p['G10_0']['holds'], outcome=tf(p['G10_0']['holds'])))
    for k, r in p['CV'].items():
        if not k.endswith('CVst'): out.append(dict(id=f'CV/{k}', verdict=r['verdict'], outcome=dec(r['verdict'], 'H-const-instr')))
    for k, r in p['CVbest'].items(): out.append(dict(id=f'CVbest/{k.rsplit("/", 1)[0]}', verdict=r['verdict'], outcome=dec(r['verdict'], 'H-const-instr')))
    for k, r in p['TF'].items():
        v = r['verdict']
        cls = dec(v, 'H-target-needed') if not k.endswith('TFcycU') else ('not evaluable' if v == 'not learned' else 'mixed' if str(v).startswith('mixed') else 'decided')
        out.append(dict(id=f'TF/{k}' + (' (single seed)' if r.get('single_seed') else ''), verdict=v, outcome=cls))
    for k, r in p['RK'].items():
        if r['judged']: out.append(dict(id=f'RK/{k}', verdict=r['verdict'], outcome='mixed' if str(r['verdict']).startswith('mixed') else 'decided'))
    rf = p['RK_fund']; out.append(dict(id='RK_fund', verdict=f"{rf['verdict']} ({rf['fund_smallest']}/{rf['judged_cells']})", outcome=dec(rf['verdict'], 'H-fund-first-real')))
    for bb, r in p['ORD'].items():
        out.append(dict(id=f'ORD/{bb}/ORD_C1', verdict=r['ORD_C1']['holds'], outcome=tf(r['ORD_C1']['holds'])))
        for e, v in r['ORD_state'].items(): out.append(dict(id=f'ORD/{bb}/ORD_state/{e}', verdict=v, outcome=tf(v)))
    return out


def v11_rows(d):
    """v11 (LEAD_ROUND8 B19): G11_0; the 18 PC cells (PC1, PC-U4; PC-only-U4 is descriptive), the two PC-U4 aggregates (>= 2 of 3
    combinations H-label-state at beta 1 and 10) and the PC unit decision; TFbeta per (backbone, objective); FA per combination and the
    unit; CONS per (backbone, family); DS; DX per readout; the optional DR per backbone ('not learned' = not evaluable, otherwise a
    named non-H-dr-state verdict = failed). A named hypothesis = decided; mixed = mixed."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    tf = lambda v: 'confirmed' if v is True else 'failed' if v is False else 'not evaluable'
    hyp = lambda v: 'mixed' if str(v).startswith('mixed') else 'not evaluable' if v in (None, 'not learned') else 'decided'
    b = lambda s: s.replace('b1.0', 'b1').replace('b10.0', 'b10')
    out.append(dict(id='G11_0 (post-lock gate)', verdict=p['G11_0']['holds'], outcome=tf(p['G11_0']['holds'])))
    for k, r in p['PC']['cells'].items():
        if '/PConly/' not in k: out.append(dict(id=f'PC/{b(k)}', verdict=r['verdict'], outcome=hyp(r['verdict'])))
    for beta in ('b1', 'b10'):
        n = p['PC']['decision']['state_combos'][f'PCU4/{beta}']; out.append(dict(id=f'PC/PCU4/{beta}/2of3', verdict=f'{n} of 3', outcome='decided'))
    out.append(dict(id='PC/unit', verdict=p['PC']['decision']['decision'], outcome='decided'))
    for k, r in p['TFB'].items(): out.append(dict(id=f'TFB/{k}', verdict=r['verdict'], outcome=hyp(r['verdict'])))
    for k, r in p['FA']['combos'].items(): out.append(dict(id=f'FA/{k}', verdict=r['verdict'], outcome=hyp(r['verdict'])))
    out.append(dict(id='FA/unit', verdict=p['FA']['unit'], outcome=hyp(p['FA']['unit'])))
    for bb, r in p['CONS'].items():
        for f, x in r['families'].items(): out.append(dict(id=f'CONS/{bb}/{f}', verdict=x['verdict'], outcome=hyp(x['verdict'])))
    out.append(dict(id='DS', verdict=p['DS']['verdict'], outcome=hyp(p['DS']['verdict'])))
    for k in ('D_probe', 'D_equal', 'D_re'): out.append(dict(id=f'DX/{k}', verdict=p['DX'][k]['verdict'], outcome=hyp(p['DX'][k]['verdict'])))
    for bb in ('bart', 't5'):
        r = read(f"experiments/{d}/results/dr_{bb}.json"); v = r['verdict']
        out.append(dict(id=f"DR/{bb}/{r['domain']} (optional)", verdict=v, outcome='not evaluable' if v == 'not learned' else 'decided' if v == 'H-dr-state' else 'failed'))
    return out


V12_SOURCE = {'WS': 'v12 plan l. 105-107', 'MP': 'v12 plan l. 136', 'DXP': 'v12 plan l. 151-153', 'CONS2': 'v12 plan l. 168-172'}


def v12_rows(d):
    """v12 (LEAD_ROUND10 B35): G12_0, then one entry per test of analyze12's predictions.json (id = the tests key, cited as v12/<key>):
    WS per (objective, backbone), MP/screen, DXP per readout, CONS2 per (backbone, family, direction, decode / read). The expectation and its
    three-way class are the ones analyze12 recorded from the locked plan (cls); a named hypothesis = decided, mixed = mixed."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    g = all(v['holds'] for v in p['gate'].values()); out.append(dict(id='G12_0 (post-lock gate)', verdict=g, outcome='confirmed' if g else 'failed'))
    cls = {'as expected': 'as expected', 'against expectation': 'against expectation', 'no expectation': 'no expectation'}
    for k, t in p['tests'].items():
        v = t['verdict']; oc = 'mixed' if v == 'mixed' else 'not evaluable' if str(v).startswith('not evaluable') else 'decided'
        src = V12_SOURCE[k.split('/')[0]]
        out.append(dict(id=k, verdict=v, outcome=oc, v12_expected=(t['expected'], src) if t['expected'] else ('none', src), v12_cls=cls[t['cls']]))
    return out


# Round 14 (B45): the thirteenth round; expectation lines of the plan at the lock (git show <v13-lock>:experiments/composability_mechanisms_v12/PLAN.md)
V13_SOURCE = {'WS/WSC': 'v13 plan l. 78', 'WS/WSP': 'v13 plan l. 90', 'WS/WSD/WS-C1': 'v13 plan l. 102-103', 'WS/WSD/WS-C3U4': 'v13 plan l. 102, 104',
              'WSS': 'v13 plan l. 115', 'LC': 'v13 plan l. 138'}


def v13_rows(d):
    """v13 (round 14 B45): G13_0, then one entry per test of analyze13's predictions.json (id = the tests key, cited as v13/<key>): WS per
    (unit, objective, domain, backbone), WSS, LC. Expectation and three-way class as analyze13 recorded them (v12 rule: mixed against a
    written expectation = against expectation); a named hypothesis = decided, mixed = mixed."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    g = all(v['holds'] for v in p['gate'].values()); out.append(dict(id='G13_0 (post-lock gate)', verdict=g, outcome='confirmed' if g else 'failed'))
    for k, t in p['tests'].items():
        v = t['verdict']; oc = 'mixed' if v == 'mixed' else 'not evaluable' if str(v).startswith('not evaluable') else 'decided'
        src = next(s for kk, s in V13_SOURCE.items() if k == kk or k.startswith(kk + '/'))
        out.append(dict(id=k, verdict=v, outcome=oc, v12_expected=(t['expected'], src) if t['expected'] else ('none', src), v12_cls=t['cls']))
    return out


# Round 19 (B54): the fourteenth round; expectation lines of paper/PLAN_v14.md (ledger14.py writes them into predictions.json)
V14_SOURCE = {'AU/bart/hour': 'v14 plan l. 80-81', 'AU/t5/month': 'v14 plan l. 80, 82', 'WL2-ws/bart/month': 'v14 plan l. 92', 'WL2-ws/t5/month': 'v14 plan l. 92',
              'LC2a': 'v14 plan l. 106', 'LC2b/S-RRR': 'v14 plan l. 117'}


def v14_rows(d):
    """v14 (round 19 B54): G14_0, then one entry per test of ledger14's predictions.json (id = the tests key, cited as v14/<key>): AU per
    cell, WL2-ws per backbone, LC2a, LC2b/S-RRR. The gate holds with the retest on T5Gemma hour (base operator RRR-32, DEVIATIONS 9).
    Expectation and three-way class as recorded (mixed against a written expectation = against expectation); a named hypothesis = decided."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    g = p['gate']['holds']; out.append(dict(id='G14_0 (post-lock gate; T5Gemma hour retested with the base operator)', verdict=g, outcome='confirmed' if g else 'failed'))
    for k, t in p['tests'].items():
        v = t['verdict']; oc = 'mixed' if v == 'mixed' else 'not evaluable' if str(v).startswith('not evaluable') else 'decided'
        src = V14_SOURCE[k]
        out.append(dict(id=k, verdict=v, outcome=oc, v12_expected=(t['expected'], src) if t['expected'] not in (None, 'none') else ('none', src), v12_cls=t['cls']))
    return out


# Round 20 (B60): the fifteenth round; expectation lines of paper/PLAN_v15.md. results/predictions.json (analyze15) is read as written.
V15_SOURCE = {'SL': 'v15 plan l. 57', 'SS-oneway': 'v15 plan l. 83', 'SS-alt': 'v15 plan l. 88', 'DO': 'v15 plan l. 123'}
V15_DO_SUB = (('DO1a', 'DO1a'), ('DO2', 'DO2'), ('DO3', 'DO3'), ('DO4', 'DO4'), ('DO5', 'DO5'), ('DO6', 'DO6'), ('DO1b', 'DO1b (secondary)'))


def v15_removed(d):
    """The DO conditions the ninth round's latent pre-check removed before the lock (results/do_sim_<model>_summary.json, keep false),
    for the locked (model, domain) combinations, with the dev prediction, the decoded value and whether the decoded value meets the
    original locked threshold. DO2 F{1} alternating: F{1} alt >= F_empty alt - 0.10; DO1a and DO5: R_2N >= 0.95 (DO5: seed median)."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    for k, t in p['tests'].items():
        if not k.startswith('DO/'): continue
        _, m, dm = k.split('/'); pc = read(f"experiments/{d}/results/do_sim_{m}_summary.json")['precheck'][dm]
        for c, x in pc.items():
            if x['keep']: continue
            if c == 'DO2_F1_alt':
                o = t['DO2']['observed']; ref = o['Fempty_alt'] - 0.10
                out.append(dict(test=k, sub='DO2', condition='F{1} alternating', rule='F{1} alt >= F_empty alt - 0.10', pred=x['pred'], pred_ref=x['ref'] - 0.10,
                                decoded=o['F1_alt'], decoded_ref=ref, meets=o['F1_alt'] >= ref - 1e-12))
            elif c == 'DO1a':
                out.append(dict(test=k, sub='DO1a', condition=f"S-RRR-{t['DO1a']['rstar_pred']} one-way", rule='R_2N >= 0.95', pred=x['pred'], decoded=t['DO1a']['R2N'],
                                meets=t['DO1a']['R2N'] >= .95))
            elif c == 'DO5':
                seeds = {s.split('_s')[1].split('/')[0]: v['R2N'] for s, v in t['cells'].items() if s.startswith('C3U4_s')}
                out.append(dict(test=k, sub='DO5', condition='slot C3-U4 one-way (seed median)', rule='R_2N >= 0.95', pred=x['pred'], decoded=t['DO5']['R2N'],
                                per_seed=seeds, seeds_meeting=sum(v >= .95 for v in seeds.values()), meets=t['DO5']['R2N'] >= .95))
            else: raise KeyError(c)
    return out


def v15_rows(d):
    """v15 (round 20 B60): G15_0 (both backbones), then one entry per locked test of analyze15's predictions.json (id = the tests key, cited
    as v15/<key>): SL, SS-oneway, SS-alt per (backbone, domain), DO per locked (model, domain) with verdict replicates / does not replicate.
    Expectation and three-way class as analyze15 recorded them (mixed against a written expectation = against; none was mixed). The DO
    sub-tests are entered as in the ninth round (DO1a, DO2-DO6, DO1b secondary; the locked rule); conditions removed by the pre-check
    before the lock are demoted ('dropped before the lock') with the dev prediction and the decoded value. Gemma 2 2B month is
    descriptive and not entered."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    tf = lambda v: 'confirmed' if v is True else 'failed' if v is False else 'not evaluable'
    g = all(x['holds'] for x in p['G15_0'].values()); out.append(dict(id='G15_0 (post-lock gate)', verdict=g, outcome='confirmed' if g else 'failed'))
    rem = {}
    for r in v15_removed(d): rem.setdefault((r['test'], r['sub']), []).append(r)
    f3 = lambda v: f'{v:.3f}'
    for k, t in p['tests'].items():
        v = t['verdict']; oc = 'mixed' if v == 'mixed' else 'not evaluable' if str(v).startswith('not evaluable') else 'decided'
        src = V15_SOURCE[k.split('/')[0]]
        out.append(dict(id=k, verdict=v, outcome=oc, v12_expected=(t['expected'], src) if t['expected'] else ('none', src), v12_cls=t['cls']))
        if not k.startswith('DO/'): continue
        for sk, name in V15_DO_SUB:
            for r in rem.get((k, sk), []):
                dec = f"decoded {f3(r['decoded'])}" + (f" (seeds {', '.join(f3(x) for x in r['per_seed'].values())})" if 'per_seed' in r else '')
                out.append(dict(id=f"{k}/{sk} {r['condition']}", verdict=f"dropped before the lock (dev prediction {f3(r['pred'])}; {dec})", outcome='demoted',
                                removed=r))
            h = t[sk]['holds']
            if h is None or t[sk].get('exploratory'): continue          # removed as a whole: entered above
            label = name + (' (kept conditions)' if sk == 'DO2' and (k, sk) in rem else '')
            out.append(dict(id=f'{k}/{label}', verdict=h, outcome=tf(h)))
    return out


# Round 21 (B65): the sixteenth round; expectation lines of paper/PLAN_v16.md (= experiments/composability_mechanisms_v15/PLAN_v16.md).
# results/predictions.json (analyze16) is read as written.
V16_SOURCE = {'SS-P-oneway': 'v16 plan l. 69', 'SS-P-alt': 'v16 plan l. 74', 'DO-M': 'v16 plan l. 32', 'DO-Q': 'v16 plan l. 47'}
V16_DO = ('DO-M/', 'DO-Q/')


def v16_removed(d):
    """As v15_removed, for the sixteenth round: the DO conditions the ninth round's latent pre-check (precheck16, first 32 dev worlds)
    removed before the lock (results/do_sim16_<model>_summary.json, keep false), with the dev prediction, the decoded value (per seed and
    the number of seeds meeting the threshold for DO5) and whether the decoded value meets the original locked threshold."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    for k, t in p['tests'].items():
        if not k.startswith(V16_DO): continue
        _, m, dm = k.split('/'); pc = read(f"experiments/{d}/results/do_sim16_{m}_summary.json")['precheck'][dm]
        for c, x in pc.items():
            if x['keep']: continue
            if c == 'DO2_F1_alt':
                o = t['DO2']['observed']; ref = o['Fempty_alt'] - 0.10
                out.append(dict(test=k, sub='DO2', condition='F{1} alternating', rule='F{1} alt >= F_empty alt - 0.10', pred=x['pred'], pred_ref=x['ref'] - 0.10,
                                decoded=o['F1_alt'], decoded_ref=ref, meets=o['F1_alt'] >= ref - 1e-12))
            elif c == 'DO1a':
                out.append(dict(test=k, sub='DO1a', condition=f"S-RRR-{t['DO1a']['rstar_pred']} one-way", rule='R_2N >= 0.95', pred=x['pred'], decoded=t['DO1a']['R2N'],
                                meets=t['DO1a']['R2N'] >= .95))
            elif c == 'DO5':
                seeds = {s.split('_s')[1].split('/')[0]: v['R2N'] for s, v in t['cells'].items() if s.startswith('C3U4_s')}
                out.append(dict(test=k, sub='DO5', condition='slot C3-U4 one-way (seed median)', rule='R_2N >= 0.95', pred=x['pred'], pred_per_seed=x.get('per_seed'),
                                decoded=t['DO5']['R2N'], per_seed=seeds, seeds_meeting=sum(v >= .95 for v in seeds.values()), meets=t['DO5']['R2N'] >= .95))
            else: raise KeyError(c)
    return out


def v16_rows(d):
    """v16 (round 21 B65): G16_0 (both backbones), then one entry per locked test of analyze16's predictions.json (id = the tests key,
    cited as v16/<key>): SS-P-oneway and SS-P-alt per (backbone, domain), DO-M and DO-Q per (model, domain) with verdict replicates /
    does not replicate. Expectation and three-way class as analyze16 recorded them (PLAN v16: mixed against a written expectation =
    against; SS-P-alt/t5/weekday is mixed and enters the mixed column as in v12-v15). The DO sub-tests are entered as in the ninth and
    fifteenth rounds (DO1a, DO2-DO6, DO1b secondary); conditions removed by the pre-check before the lock are demoted ('dropped before the
    lock') with the dev prediction and the decoded value."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    tf = lambda v: 'confirmed' if v is True else 'failed' if v is False else 'not evaluable'
    g = all(x['holds'] for x in p['G16_0'].values()); out.append(dict(id='G16_0 (post-lock gate)', verdict=g, outcome='confirmed' if g else 'failed'))
    rem = {}
    for r in v16_removed(d): rem.setdefault((r['test'], r['sub']), []).append(r)
    f3 = lambda v: f'{v:.3f}'
    for k, t in p['tests'].items():
        v = t['verdict']; oc = 'mixed' if v == 'mixed' else 'not evaluable' if str(v).startswith('not evaluable') else 'decided'
        src = V16_SOURCE[k.split('/')[0]]
        out.append(dict(id=k, verdict=v, outcome=oc, v12_expected=(t['expected'], src) if t['expected'] else ('none', src), v12_cls=t['cls']))
        if not k.startswith(V16_DO): continue
        for sk, name in V15_DO_SUB:
            for r in rem.get((k, sk), []):
                dec = f"decoded {f3(r['decoded'])}" + (f" (seeds {', '.join(f3(x) for x in r['per_seed'].values())}; {r['seeds_meeting']} of {len(r['per_seed'])} at the threshold)" if 'per_seed' in r else '')
                out.append(dict(id=f"{k}/{sk} {r['condition']}", verdict=f"dropped before the lock (dev prediction {f3(r['pred'])}; {dec})", outcome='demoted',
                                removed=r))
            h = t[sk]['holds']
            if h is None or t[sk].get('exploratory'): continue          # removed as a whole: entered above
            label = name + (' (kept conditions)' if sk == 'DO2' and (k, sk) in rem else '')
            out.append(dict(id=f'{k}/{label}', verdict=h, outcome=tf(h)))
    return out


def v17_rows(d):
    """v17 (round 28 B103): the seventeenth round (experiments/round27), one entry per locked test of ledger27's predictions.json (id = the
    tests key): E2 cells (C1-P no expectation; C1-R expected not H-P-state), E1 U1-U5 per domain on Gemma 2 2B, E1b U1'/U2/U3/U5' on the
    second model, E3 C1-LR per backbone and learning rate. Boolean verdicts enter as confirmed / failed (expected: holds, written in the plan);
    class verdicts as decided (split by the written expectation) or mixed. Units are locked separately; the lock date shown is the first."""
    p = read(f"experiments/{d}/results/predictions.json"); out = []
    for k, t in p['tests'].items():
        v = t['verdict']; src = t['source']
        if isinstance(v, bool) or v is None:
            oc = 'confirmed' if v is True else 'failed' if v is False else 'not evaluable'
            out.append(dict(id=k, verdict=v, outcome=oc, v12_expected=(t['expected'], src)))
        else:
            oc = 'mixed' if v == 'mixed' else 'decided'
            out.append(dict(id=k, verdict=v, outcome=oc, v12_expected=(t['expected'], src) if t['expected'] else ('none', src), v12_cls=None if oc == 'mixed' else t['cls']))
    return out


def walk(node, path, out):
    if isinstance(node, dict):
        if path and (any(k in node for k in ("verdict", "pass_", "holds")) or isinstance(node.get("frozen"), bool) or "winner" in node): out.append((path, node))
        for k, v in node.items():
            if k in SKIP: continue
            walk(v, f'{path}/{k}' if path else k, out)


def tex_escape(s):
    if isinstance(s, dict): s = ', '.join(f"{k} {'yes' if v is True else 'no' if v is False else v}" for k, v in s.items())   # no raw dictionaries in the table
    return str(s).replace('\\', '/').replace('_', '\\_').replace('&', '\\&').replace('%', '\\%').replace('#', '\\#').replace('{', '\\{').replace('}', '\\}')


TEX_MARK = {('v20', 'B/DiD'): '$^{\\ddagger}$'}   # paper v7 (P0 4): v20-B pass rule recorded after the lock, before its outputs (DEVIATIONS 6 of round 31); note in the caption
def main():
    require_slurm(); rows_ = []
    for r, d, f in ROUNDS:
        p = REPO / 'experiments' / d / f
        if not p.exists(): continue
        lock = __import__('subprocess').run(['git', '-C', str(REPO), 'show', '-s', '--format=%cs', read(f"experiments/{d}/protocol_lock.json")["lock_commit"]],
                                            capture_output=True, text=True, check=True).stdout.strip()          # B2: the lock date, not the hash
        if r in ("v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v20"):   # one entry per locked prediction, with its kind
            for e in {"v7": v7_rows, "v8": v8_rows, "v9": v9_rows, "v10": v10_rows, "v11": v11_rows, "v12": v12_rows, "v13": v13_rows, "v14": v14_rows, "v15": v15_rows, "v16": v16_rows, "v17": v17_rows, "v18": v17_rows, "v19": v17_rows, "v20": v17_rows}[r](d): rows_.append(dict(round=r, experiment=d, lock=lock, **e))
            continue
        found = []; walk(read(p), "", found)
        for path, node in found:
            cls, v = outcome(node); rows_.append(dict(round=r, experiment=d, id=path, verdict=v, outcome=cls, lock=lock))
        for gi, key, vk in INLINE_GATES.get(r, ()):           # sanity gates inside the predictions file under a key walk() does not read
            v = read(p)[key][vk] is True; rows_.append(dict(round=r, experiment=d, id=gi, verdict=v, outcome="confirmed" if v else "failed", lock=lock))
        for gi, gname in GATES.get(r, ()):                     # sanity gates kept in separate result files
            gs = [read(f"experiments/{d}/results/{gname}_{bb}.json") for bb in ("bart", "t5") if (REPO / f"experiments/{d}/results/{gname}_{bb}.json").exists()]
            v = all(g.get("pass") for g in gs); rows_.append(dict(round=r, experiment=d, id=gi, verdict=v, outcome="confirmed" if v else "failed", lock=lock))
    for x in rows_:
        if (x["round"], x["id"]) in NOTES: x["id"] = x["id"] + " " + NOTES[x["round"], x["id"]]
        if (x["round"], x["id"]) in CONTROL: x["id"] = x["id"] + " (control, no routing)"
        e = x.pop("v12_expected", None) or expectation(x["round"], x["id"])
        if e: x["expected"], x["expected_source"] = e
        else:
            note = NONE_EXACT.get((x["round"], x["id"])) or next((v for (r, k), v in NONE_NOTE.items() if r == x["round"] and x["id"].startswith(k + "/")), None)
            x["expected"], x["expected_source"] = ("prediction", "the locked rule (Table 8)") if x["outcome"] in ("confirmed", "failed") else ("none", note or "")
        if any(x["id"].startswith(k) for k in EXCLUDED.get(x["round"], ())): x["outcome"], x["excluded"] = EXCLUDED_OUTCOME, True
        c12 = x.pop("v12_cls", None)
        if c12 == "against": c12 = "against expectation"   # round 21 B65: analyze15 and analyze16 write "against"; before this line the v15 entry fell out of Table 2
        if x["outcome"] == "decided": x["decided_class"] = c12 or decided_class(x)
    (PAPER / 'generated').mkdir(exist_ok=True); (PAPER / 'generated/predictions_all.json').write_text(json.dumps(rows_, indent=1, ensure_ascii=False, default=str))
    L = ['% generated by paper/scripts/predictions_table.py', '\\begin{longtable}{lp{0.26\\linewidth}p{0.2\\linewidth}p{0.13\\linewidth}p{0.22\\linewidth}}',
         '\\caption{Every locked prediction of every round with its verdict (generated from the results file of each round). Outcome classes: confirmed (pass), failed, decided (one of the named hypotheses won; split by the expectation written in the plan at the lock: as expected, against expectation, no expectation), mixed, not evaluable, demoted (made exploratory or descriptive before the lock). Expected: the hypothesis the plan named as its prediction, with the line of the plan at the lock; ``prediction\'\' for a directional prediction (its rule is in Table~\\ref{tab:thresholds} for v1--v16 and in Appendices~\\ref{app:v17}, \\ref{app:v18}, \\ref{app:v19} and~\\ref{app:v20} for v17--v20); ``none\'\' when the plan listed the hypotheses side by side. Controls on name3 and bind3fix need no routing. $^{\\ddagger}$v20, B/DiD: the expected direction of the effect and the bootstrap analysis were specified at the lock; the pass rule (95\\% scene-bootstrap interval of the difference in differences above zero and at least two of three seed-wise values positive) was recorded after the lock and before any Experiment~B output was generated; a controlled re-test on previously used scenes, whose layer-5 results had been seen (Appendix~\\ref{app:v20}). The verdict is the one obtained under that rule.}\\label{tab:predictions-all} \\\\',
         '\\toprule round & prediction & verdict & outcome & expected (source) \\\\ \\midrule \\endfirsthead', '\\toprule round & prediction & verdict & outcome & expected (source) \\\\ \\midrule \\endhead']
    brk = lambda k, v: v.replace('/', '/\\allowbreak{}') if k in ('id', 'verdict') else v
    for x in rows_:
        oc = x['outcome'] + (f", {x['decided_class']}" if x['outcome'] == 'decided' else '')
        ex = x['expected'] + (f" ({render_source(x['round'], x['id'], x['expected_source'])})" if x['expected'] not in ('prediction',) and x['expected_source'] else '')
        vd = {True: 'holds', False: 'does not hold', None: 'not evaluable'}.get(x['verdict'], x['verdict']) if not isinstance(x['verdict'], (dict, list)) else x['verdict']   # B29: no Python booleans
        L.append(' & '.join([x['round'], brk('id', tex_escape(x['id'])), brk('verdict', tex_escape(vd)), oc, tex_escape(ex) + TEX_MARK.get((x['round'], x['id']), '')]) + ' \\\\')
    L += ['\\bottomrule', '\\end{longtable}']; (PAPER / 'generated/tables').mkdir(parents=True, exist_ok=True); (PAPER / 'generated/tables/predictions_all.tex').write_text('\n'.join(L) + '\n')
    cls = ['confirmed', 'decided, as expected', 'decided, against expectation', 'decided, no expectation', 'failed', 'mixed', 'not evaluable', 'demoted']
    key = lambda x: x['outcome'] + (f", {x['decided_class']}" if x['outcome'] == 'decided' else '')
    T = ['% generated by paper/scripts/predictions_table.py', '\\resizebox{\\linewidth}{!}{%', '\\begin{tabular}{l' + 'r' * (len(cls) + 1) + '}',
         '\\toprule & & \\multicolumn{3}{c}{decided} & & & & & \\\\ \\cmidrule(lr){3-5}',
         'round & confirmed & as expected & against & no expectation & failed & mixed & not evaluable & demoted & total \\\\ \\midrule']
    exp = dict(rule=EXPECT_RULE, rounds={})
    for r in sorted({x['round'] for x in rows_}, key=lambda r: int(r[1:])):
        c = [sum(1 for x in rows_ if x['round'] == r and key(x) == k) for k in cls]; T.append(f'{r} & ' + ' & '.join(map(str, c)) + f' & {sum(c)} \\\\')
        rr = [x for x in rows_ if x['round'] == r and not x.get('excluded')]
        exp['rounds'][r] = dict(total=len(rr), written=sum(1 for x in rr if x['expected'] not in ('none', 'prediction')), **{k.replace(', ', '_').replace(' ', '_'): v for k, v in zip(cls, c)})
    c = [sum(1 for x in rows_ if key(x) == k) for k in cls]; T += ['\\midrule', 'all & ' + ' & '.join(map(str, c)) + f' & {sum(c)} \\\\', '\\bottomrule', '\\end{tabular}}']
    (PAPER / 'generated/tables/table2.tex').write_text('\n'.join(T) + '\n')
    tot = dict(zip([k.replace(', ', '_').replace(' ', '_') for k in cls], c)); n = sum(c); ne = tot['decided_no_expectation']
    tot.update(total=n, written=sum(1 for x in rows_ if not x.get('excluded') and x['expected'] not in ('none', 'prediction')),
               rate_published=(tot['confirmed'] + tot['decided_as_expected'] + tot['decided_against_expectation'] + ne) / n,
               rate_expected=(tot['confirmed'] + tot['decided_as_expected']) / n,
               rate_expected_excl_none=(tot['confirmed'] + tot['decided_as_expected']) / (n - ne),
               strict_written=sum(1 for x in rows_ if not x.get('excluded') and x['expected'] not in ('none', 'prediction') and x['expected_source'].startswith(STRICT)),
               excluded=sum(1 for x in rows_ if x.get('excluded')))
    exp['all'] = tot; (PAPER / 'generated/expectations.json').write_text(json.dumps(exp, indent=1, ensure_ascii=False))
    print('predictions', len(rows_), {k: sum(1 for x in rows_ if x['outcome'] == k) for k in cls}, flush=True)


if __name__ == '__main__':
    main()
