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
          ('v9', 'composability_mechanisms_v8', 'results/predictions.json'), ('v10', 'composability_mechanisms_v9', 'results/predictions.json')]
GATES = {'v4': [('G4_0', 'g40')], 'v5': [('G5_0', 'g50')], 'v6': [('G6_0', 'g60')]}
NOTES = {('v6', 'K/K2'): '(not replicated in v7)', ('v6', 'K/Q17prime'): '(K2 not replicated in v7)'}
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
    out.append(dict(id='G8_0 (post-lock gate, AMENDMENT_03)', verdict=min(g) >= .95, outcome=tf(min(g) >= .95)))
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


def walk(node, path, out):
    if isinstance(node, dict):
        if path and (any(k in node for k in ("verdict", "pass_", "holds")) or isinstance(node.get("frozen"), bool) or "winner" in node): out.append((path, node))
        for k, v in node.items():
            if k in SKIP: continue
            walk(v, f'{path}/{k}' if path else k, out)


def tex_escape(s):
    if isinstance(s, dict): s = ', '.join(f"{k} {'yes' if v is True else 'no' if v is False else v}" for k, v in s.items())   # no raw dictionaries in the table
    return str(s).replace('\\', '/').replace('_', '\\_').replace('&', '\\&').replace('%', '\\%').replace('#', '\\#').replace('{', '\\{').replace('}', '\\}')


def main():
    require_slurm(); rows_ = []
    for r, d, f in ROUNDS:
        p = REPO / 'experiments' / d / f
        if not p.exists(): continue
        lock = read(f"experiments/{d}/protocol_lock.json")["lock_commit"][:7]
        if r in ("v7", "v8", "v9", "v10"):                     # one entry per locked prediction, with its kind
            for e in {"v7": v7_rows, "v8": v8_rows, "v9": v9_rows, "v10": v10_rows}[r](d): rows_.append(dict(round=r, experiment=d, lock=lock, **e))
            continue
        found = []; walk(read(p), "", found)
        for path, node in found:
            cls, v = outcome(node); rows_.append(dict(round=r, experiment=d, id=path, verdict=v, outcome=cls, lock=lock))
        for gi, gname in GATES.get(r, ()):                     # sanity gates kept in separate result files
            gs = [read(f"experiments/{d}/results/{gname}_{bb}.json") for bb in ("bart", "t5") if (REPO / f"experiments/{d}/results/{gname}_{bb}.json").exists()]
            v = all(g.get("pass") for g in gs); rows_.append(dict(round=r, experiment=d, id=gi, verdict=v, outcome="confirmed" if v else "failed", lock=lock))
    for x in rows_:
        if (x["round"], x["id"]) in NOTES: x["id"] = x["id"] + " " + NOTES[x["round"], x["id"]]
    (PAPER / 'generated').mkdir(exist_ok=True); (PAPER / 'generated/predictions_all.json').write_text(json.dumps(rows_, indent=1, ensure_ascii=False, default=str))
    L = ['% generated by paper/scripts/predictions_table.py', '\\begin{longtable}{lp{0.35\\linewidth}p{0.26\\linewidth}ll}', '\\caption{Every locked prediction of every round with its verdict (generated from the results file of each round). Outcome classes: confirmed (pass), failed, decided (one of the named hypotheses won), mixed, not evaluable, demoted (made exploratory or descriptive before the lock). Secondary predictions are marked. Lock: short hash of the lock commit (Table~\\ref{tab:rounds}).}\\label{tab:predictions-all} \\\\', '\\toprule round & prediction & verdict & outcome & lock \\\\ \\midrule \\endfirsthead', '\\toprule round & prediction & verdict & outcome & lock \\\\ \\midrule \\endhead']
    brk = lambda k, v: v.replace('/', '/\\allowbreak{}') if k in ('id', 'verdict') else v
    for x in rows_: L.append(' & '.join(brk(k, tex_escape(x[k])) for k in ('round', 'id', 'verdict', 'outcome', 'lock')) + ' \\\\')
    L += ['\\bottomrule', '\\end{longtable}']; (PAPER / 'generated/tables').mkdir(parents=True, exist_ok=True); (PAPER / 'generated/tables/predictions_all.tex').write_text('\n'.join(L) + '\n')
    cls = ['confirmed', 'decided', 'failed', 'mixed', 'not evaluable', 'demoted']; T = ['% generated by paper/scripts/predictions_table.py', '\\begin{tabular}{l' + 'r' * (len(cls) + 1) + '}',
                                                                        '\\toprule round & ' + ' & '.join(cls) + ' & total \\\\ \\midrule']
    for r in sorted({x['round'] for x in rows_}, key=lambda r: int(r[1:])):
        c = [sum(1 for x in rows_ if x['round'] == r and x['outcome'] == k) for k in cls]; T.append(f'{r} & ' + ' & '.join(map(str, c)) + f' & {sum(c)} \\\\')
    T += ['\\bottomrule', '\\end{tabular}']; (PAPER / 'generated/tables/table2.tex').write_text('\n'.join(T) + '\n')
    print('predictions', len(rows_), {k: sum(1 for x in rows_ if x['outcome'] == k) for k in cls}, flush=True)


if __name__ == '__main__':
    main()
