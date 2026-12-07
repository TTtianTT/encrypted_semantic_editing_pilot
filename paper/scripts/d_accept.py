"""Round 15 (LEAD_ROUND14 B50, item 1; descriptive, existing records only): the step-1 check used as an acceptance rule, 'D <= 0.20
=> composes', over every round that recorded D per path.

Unit: one (cell or seed-cell, one-way path) pair, with the D of that path (locked vote readout, step 1) and the decoded one-way R_2N of
that path's chain; accepted = D <= 0.20; composes = R_2N >= 0.90 (the paper's thresholds). Sources:
- fifth round, locked L cells (composability_mechanisms_v4 predictions L/cells; cells pooled over their seeds as stored), plus and minus.
  The plus path alone is the grid behind CL36 (165 non-CE cells; 157 accepted, 92 not composing): asserted against da.json;
- tenth round (composability_mechanisms_v9 predictions): CV, CV-best, the admitted TF editors and the ORD cells (ORD-C1, ORD-C3-U4 seeds,
  closed-form RRR-11 and RRR-16; R_6 on the six-step ordinal chain); the RK rank grid recorded no D and is not included;
- eleventh round (composability_mechanisms_v10 predictions PC/cells): the 18 locked label-target cells (PC1, PC-U4 at three beta;
  PC-only-U4 is descriptive and left out), admitted seeds;
- twelfth and thirteenth rounds: every warm-started editor (ws_*.json, ws13_*.json; twelfth-round alpha = 0.5 included).
Writes paper/generated/d_accept.json (every unit, the group counts and the totals) and generated/tables/d_accept.tex (\\label{tab:d-accept}:
one row per source, editor group and backbone). Records the inputs in generated/tables/manifest.json."""
import re
from common import *

THR_D, THR_C = 0.20, 0.90
P5 = 'experiments/composability_mechanisms_v4/results/predictions.json'
DA10 = 'experiments/composability_mechanisms_v9/results/da.json'
P10 = 'experiments/composability_mechanisms_v9/results/predictions.json'
P11 = 'experiments/composability_mechanisms_v10/results/predictions.json'
WS12 = {bb: f'experiments/composability_mechanisms_v11/results/ws_{bb}.json' for bb in ('bart', 't5')}
WS13 = {bb: f'experiments/composability_mechanisms_v12/results/ws13_{bb}.json' for bb in ('bart', 't5')}
INPUTS = [P5, DA10, P10, P11, *WS12.values(), *WS13.values()]
SRC = {'v5': 'fifth round, locked L cells', 'v10': 'tenth round, CV, TF and ORD', 'v11': 'eleventh round, label-target cells',
       'v12': 'twelfth round, warm starts', 'v13': 'thirteenth round, warm starts'}
BBN = {'bart': 'BART', 't5': 'T5Gemma'}


def v5_group(method):
    if re.match(r'C1', method): return 'decoder objective (C1, C1-U4, C1-UN)'
    if re.match(r'(C3|P2)', method): return 'state target (C3, C3-U4 and variants)'
    if method.startswith('F_'): return 'frozen planes (surgeries)'
    if method.startswith(('RRR', 'FF')): return 'closed-form operators (RRR-$r$, FF-$r$)'
    raise KeyError(method)


def rkey(path_rec):
    """The R_2N key of a tenth-round path record (R14 on weekday, R24 on month, R6 on the ordinal chain)."""
    ks = [int(m[1]) for k in path_rec if (m := re.fullmatch(r'R(\d+)', k)) and int(m[1]) > 2]
    return f'R{max(ks)}'


def units():
    U = []
    def add(src, group, bb, dom, name, path, D, R):
        U.append(dict(source=src, group=group, backbone=bb, domain=dom, editor=name, path=path, D=D, R2N=R, accepted=D <= THR_D, composes=R >= THR_C))
    for k, c in read(P5)['L']['cells'].items():
        _, bb, dom, m, path = k.split('/')
        if path in ('plus', 'minus') and c.get('D') is not None: add('v5', v5_group(m), bb, dom, m, path, c['D'], c['obs_rate'])
    p10 = read(P10)
    for unit, grp in (('CV', 'constant vector (CV)'), ('CVbest', 'constant vector, lr chosen on dev (CV-best)'), ('TF', 'target-free constraints (TF, admitted)')):
        for k, v in p10[unit].items():
            bb, dom, cfg = k.split('/')
            for s, x in v['seeds'].items():
                if unit == 'TF' and not x['admitted']: continue
                for p in ('plus', 'minus'):
                    r = x['paths'][p]; add('v10', grp, bb, dom, f'{cfg}/{s}', p, r['D'], r[rkey(r)])
    for bb, O in p10['ORD'].items():
        for m in ('ORDC1', 'ORDC3U4'):
            for s, x in O[m]['seeds'].items():
                if 'admitted' in x and not x['admitted']: continue
                for p in ('plus', 'minus'):
                    r = x['paths'][p]; add('v10', 'ordinal attribute, trained (ORD-C1, ORD-C3-U4)', bb, 'number words', f'{m}/{s}', p, r['D'], r['R6'])
        for m in ('RRR11', 'RRR16'):
            for p in ('plus', 'minus'):
                r = O[m]['paths'][p]; add('v10', 'ordinal attribute, closed form (RRR-11, RRR-16)', bb, 'number words', m, p, r['D'], r['R6'])
    for k, c in read(P11)['PC']['cells'].items():
        bb, dom, br, beta = k.split('/')
        if br == 'PConly': continue
        for s, x in c['seeds'].items():
            if not x['admitted']: continue
            for p in ('plus', 'minus'): add('v11', 'label target (PC1, PC-U4)', bb, dom, f'{br}/{beta}/{s}', p, x[f'D_{p}'], x[f'R2N_{p}'])
    for src, F in (('v12', WS12), ('v13', WS13)):
        for bb, f in F.items():
            for k, e in read(f)['editors'].items():
                obj = e['objective'].replace('WS-', '')
                grp = 'warm start, state target (C3-U4)' if obj == 'C3U4' else 'warm start, label target (PC1, PC-U4)' if obj.startswith('PC') else \
                      'warm start, decoder objective (C1, C1-U4)' if obj.startswith('C1') else 'warm start, constraints (TFcyc, TFinv)'
                for p in ('plus', 'minus'):
                    c = e['chains'][p]; add(src, grp, bb, e.get('domain', 'month'), k, p, c['D'], c['R2N'])
    return U


def main():
    require_slurm()
    U = units()
    plus5 = [u for u in U if u['source'] == 'v5' and u['path'] == 'plus' and not u['group'].startswith('decoder')]
    da = read(DA10)['accept_P_main']
    assert (len(plus5), sum(u['accepted'] for u in plus5), sum(u['accepted'] and not u['composes'] for u in plus5)) == \
        (da['cells'], da['accepted'], da['accepted_not_composable']), 'v5 plus path does not reproduce da.json'
    G = {}
    for u in U:
        g = G.setdefault((u['source'], u['group'], u['backbone']), dict(units=0, accepted=0, accepted_not_composing=0))
        g['units'] += 1; g['accepted'] += u['accepted']; g['accepted_not_composing'] += u['accepted'] and not u['composes']
    tot = lambda src=None: {k: sum(g[k] for (s, _, _), g in G.items() if src in (None, s)) for k in ('units', 'accepted', 'accepted_not_composing')}
    out = dict(thresholds=dict(D=THR_D, R2N=THR_C), unit='(cell or seed-cell, one-way path)',
               check_v5_plus=dict(cells=da['cells'], accepted=da['accepted'], accepted_not_composable=da['accepted_not_composable']),
               by_source={s: tot(s) for s in SRC}, total=tot(),
               groups=[dict(source=s, group=g, backbone=bb, **v) for (s, g, bb), v in G.items()],
               accepted_units=[u for u in U if u['accepted']])
    (PAPER / 'generated/d_accept.json').write_text(json.dumps(out, indent=1))
    L = ['% generated by paper/scripts/d_accept.py; do not edit', '{\\footnotesize\\setlength{\\tabcolsep}{3pt}', '\\begin{longtable}{llrrr}',
         '\\caption{The step-1 check used as an acceptance rule over all rounds that recorded $D$ per path (descriptive). Unit: one cell or seed-cell on one one-way path; '
         'accepted: $D \\leq 0.20$ on that path; not composing: decoded $\\Rk{2N} < 0.90$ on that path ($R_6$ on the ordinal chain). Fifth-round cells are pooled over their seeds as '
         'stored; its plus path alone is the grid of Section~\\ref{sec:prediction} (non-decoder cells: ' + f"{da['accepted']} accepted, {da['accepted_not_composable']} not composing). "
         'The tenth-round rank grid recorded no $D$. Every accepted unit is listed in the supplementary file d\\_accept.json.}\\label{tab:d-accept} \\\\',
         '\\toprule editors & backbone & units & accepted & of these not composing \\\\ \\midrule \\endfirsthead',
         '\\multicolumn{5}{l}{Table~\\ref{tab:d-accept}, continued} \\\\ \\toprule editors & backbone & units & accepted & of these not composing \\\\ \\midrule \\endhead',
         '\\bottomrule \\endfoot']
    for s, title in SRC.items():
        L.append(f'\\multicolumn{{5}}{{l}}{{\\textit{{{title}}}}} \\\\')
        for (s_, g, bb), v in G.items():
            if s_ == s: L.append(f"{g} & {BBN[bb]} & {v['units']} & {v['accepted']} & {v['accepted_not_composing']} \\\\")
        t = tot(s); L.append(f"\\textit{{all}} & & {t['units']} & {t['accepted']} & {t['accepted_not_composing']} \\\\ \\addlinespace")
    t = tot(); L += ['\\midrule', f"all rounds & & {t['units']} & {t['accepted']} & {t['accepted_not_composing']} \\\\", '\\end{longtable}', '}']
    (PAPER / 'generated/tables/d_accept.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['d_accept'] = dict(script='paper/scripts/d_accept.py', inputs={f: sha(f) for f in INPUTS}); m.write_text(json.dumps(man, indent=1))
    print('d_accept', json.dumps(dict(by_source=out['by_source'], total=out['total'], check=out['check_v5_plus'])), flush=True)


if __name__ == '__main__':
    main()
