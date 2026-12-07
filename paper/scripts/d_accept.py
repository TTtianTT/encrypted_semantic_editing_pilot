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
Writes paper/generated/d_accept.json (every unit, the group counts and the totals) and generated/tables/d_accept.tex (tabular only; the float,
caption and label tab:d-accept are in Appendix G; one row per round and editor group, both backbones pooled, closed-form groups apart). Records the inputs in generated/tables/manifest.json."""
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
    if re.match(r'C1', method): return 'C1 and unrolled C1'
    if re.match(r'(C3|P2)', method): return 'C3, C3-U4 and variants'
    if method.startswith('F_'): return 'closed form: frozen planes'
    if method.startswith(('RRR', 'FF')): return 'closed form: RRR-$r$, FF-$r$'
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
    for unit, grp in (('CV', 'CV, CV-best'), ('CVbest', 'CV, CV-best'), ('TF', 'TF (admitted seeds)')):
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
                    r = x['paths'][p]; add('v10', 'ORD-C1, ORD-C3-U4', bb, 'number words', f'{m}/{s}', p, r['D'], r['R6'])
        for m in ('RRR11', 'RRR16'):
            for p in ('plus', 'minus'):
                r = O[m]['paths'][p]; add('v10', 'closed form: RRR-11, RRR-16 (ordinal)', bb, 'number words', m, p, r['D'], r['R6'])
    for k, c in read(P11)['PC']['cells'].items():
        bb, dom, br, beta = k.split('/')
        if br == 'PConly': continue
        for s, x in c['seeds'].items():
            if not x['admitted']: continue
            for p in ('plus', 'minus'): add('v11', 'PC1, PC-U4', bb, dom, f'{br}/{beta}/{s}', p, x[f'D_{p}'], x[f'R2N_{p}'])
    for src, F in (('v12', WS12), ('v13', WS13)):
        for bb, f in F.items():
            for k, e in read(f)['editors'].items():
                obj = e['objective'].replace('WS-', '')
                grp = 'C3-U4' if obj == 'C3U4' else 'PC1, PC-U4' if obj.startswith('PC') else \
                      'C1, C1-U4' if obj.startswith('C1') else 'TFcyc, TFinv'
                for p in ('plus', 'minus'):
                    c = e['chains'][p]; add(src, grp, bb, e.get('domain', 'month'), k, p, c['D'], c['R2N'])
    return U


def main():
    require_slurm()
    U = units()
    plus5 = [u for u in U if u['source'] == 'v5' and u['path'] == 'plus' and not u['group'].startswith('C1')]
    da = read(DA10)['accept_P_main']
    assert (len(plus5), sum(u['accepted'] for u in plus5), sum(u['accepted'] and not u['composes'] for u in plus5)) == \
        (da['cells'], da['accepted'], da['accepted_not_composable']), 'v5 plus path does not reproduce da.json'
    # Round 15 (LEAD_ROUND15 D5, B50): groups pool both backbones; closed-form cells (operators of every rank, frozen planes), which do not
    # compose by construction below their rank threshold or with a plane frozen, are kept apart from the trained editors.
    G = {}
    for u in U:
        g = G.setdefault((u['source'], u['group']), dict(units=0, accepted=0, accepted_not_composing=0, trained=not u['group'].startswith('closed form')))
        g['units'] += 1; g['accepted'] += u['accepted']; g['accepted_not_composing'] += u['accepted'] and not u['composes']
    K = ('units', 'accepted', 'accepted_not_composing')
    tot = lambda src=None, trained=None: {k: sum(g[k] for (s, _), g in G.items() if src in (None, s) and trained in (None, g['trained'])) for k in K}
    out = dict(thresholds=dict(D=THR_D, R2N=THR_C), unit='(cell or seed-cell, one-way path)',
               check_v5_plus=dict(cells=da['cells'], accepted=da['accepted'], accepted_not_composable=da['accepted_not_composable']),
               by_source={s: tot(s) for s in SRC}, total=tot(), trained=tot(trained=True), closed_form=tot(trained=False),
               groups=[dict(source=s, group=g, **v) for (s, g), v in G.items()],
               accepted_units=[u for u in U if u['accepted']])
    (PAPER / 'generated/d_accept.json').write_text(json.dumps(out, indent=1))
    # tabular only: the float and its caption are in Appendix G (LEAD_ROUND15 D5)
    ORDN = {'v5': 'fifth', 'v10': 'tenth', 'v11': 'eleventh', 'v12': 'twelfth', 'v13': 'thirteenth'}
    L = ['% generated by paper/scripts/d_accept.py; do not edit', '\\begin{tabular}{llrrr}',
         '\\toprule round & editor group & units & accepted & not composing \\\\ \\midrule']
    for s in SRC:
        first = True
        for (s_, g), v in sorted(((k, v) for k, v in G.items() if k[0] == s), key=lambda kv: (not kv[1]['trained'], kv[0][1])):
            L.append(f"{ORDN[s] if first else ''} & {g} & {v['units']} & {v['accepted']} & {v['accepted_not_composing']} \\\\"); first = False
        L.append('\\addlinespace')
    L.pop()
    t, tt = tot(), tot(trained=True)
    L += ['\\midrule', f"all & trained editors & {tt['units']} & {tt['accepted']} & {tt['accepted_not_composing']} \\\\",
          f"all & all units & {t['units']} & {t['accepted']} & {t['accepted_not_composing']} \\\\", '\\bottomrule', '\\end{tabular}']
    (PAPER / 'generated/tables/d_accept.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['d_accept'] = dict(script='paper/scripts/d_accept.py', inputs={f: sha(f) for f in INPUTS}); m.write_text(json.dumps(man, indent=1))
    print('d_accept', json.dumps(dict(by_source=out['by_source'], total=out['total'], trained=out['trained'], check=out['check_v5_plus'])), flush=True)


if __name__ == '__main__':
    main()
