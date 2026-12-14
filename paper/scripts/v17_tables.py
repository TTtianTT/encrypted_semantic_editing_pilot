"""Round 28 B102 (LEAD_ROUND28 section 5): generated/tables/v17.tex, complete floats of the seventeenth round (experiments/round27); generated
only, not \\input by the lead yet.
tab:v17-e2: E2 (protocol_E2.json), one row per editor (C1-P / C1-R x BART-base / T5Gemma x weekday / month x seeds 81-83) on confirm5
  (160 worlds): R_1 (plus / minus), R_2 (plus / minus), R_2N (plus / minus / alternating), D, admitted (dev R_1 >= 0.90 in both directions,
  one retrain at 1200 updates), the seed's class under the locked rule ('other': none of the three classes) and, on the first row of each
  cell, the cell's verdict (>= 2 of 3 seeds in one class, else mixed). Read from results/e2_verdicts.json (written by e2.py --part analyze).
tab:v17-e1: E1 (protocol_E1.json; the second model, if run, protocol_E1b.json), one row per editor (S-RRR closed form, or trained seed) x
  domain x direction on confirm7: R_1, R_2N (COPY, trajectory), U_1, U_{2N-1} (PREV per step), Ubar_2N (PREV right at every step 1..2N),
  and at step 1 the shares of PREV answers naming the echo x0 +- 1 (the word COPY prints) and the source pred(x0). Read from the per-path
  records of results/e1_verdicts_<model>.json (e1.py --part analyze, from the per-world answers in e1_run_<model>.json.gz). On the minus path
  the step-1 echo x0 - 1 is the source pred(x0), so the two shares coincide.
Records the inputs in generated/tables/manifest.json."""
from common import *

E = 'experiments/round27/results'
E2V = f'{E}/e2_verdicts.json'
E1V = {'gemma': f'{E}/e1_verdicts_gemma.json', 'qwen3_32b': f'{E}/e1_verdicts_qwen3_32b.json', 'gemma3_12b': f'{E}/e1_verdicts_gemma3_12b.json'}
BBN = {'bart': 'BART', 't5': 'T5Gemma'}
MN = {'gemma': 'Gemma 2 2B', 'qwen3_32b': 'Qwen3 32B', 'gemma3_12b': 'Gemma 3 12B'}
NST = {'weekday': 7, 'month': 12}
KINDS = ('C1-P', 'C1-R')
CAP_E2 = ('The seventeenth round, E2: the slot editor C1 with its update projected onto the span $S$ of the clean codes (C1-P) or onto a '
          'random subspace of the same dimension (C1-R), per editor on confirm5 (160 worlds). Admitted: dev $R_1 \\geq 0.90$ in both directions '
          '(one retrain at 1200 updates); every editor is evaluated as trained. Class: the locked rule per seed (H-P-state: both one-way '
          '$\\Rk{2N} \\geq 0.90$ and $D \\leq 0.20$; H-P-instr: $R_1 \\geq 0.90$ both ways, $D \\geq 0.50$ and both one-way $\\Rk{2N} \\leq 0.50$; '
          'H-P-none: $R_1 < 0.50$ both ways; other: none of them); cell: the class of at least two of the three seeds, else mixed.')
CAP_E1 = ('The seventeenth round, E1: the same slot residual asked two ways in a decoder-only model (COPY: repeat the sentence; PREV: name '
          'the state before the one in the sentence), per editor, domain and direction on confirm7. $R_1$, $\\Rk{2N}$: COPY chain success; '
          '$U_1$, $U_{2N-1}$: PREV answers the state before the edited one at that step; $\\bar U_{2N}$: PREV right at every step $1..2N$; echo and '
          'source: step-1 PREV answers naming the edited state itself (the word COPY prints) or the state before the unedited one. On the minus '
          'path the step-1 echo is the source, so the two shares coincide. C1-P: Gemma 2 2B only.')


def p(v): return '--' if v is None else pnum(v)


def e2_rows():
    V = read(E2V); ed = V['editors']; cells = V['cells']
    L = ['\\begin{tabular}{lllrrrrrrrrlll}', '\\toprule',
         'editor & backbone & domain & seed & \\multicolumn{2}{c}{$R_1$} & \\multicolumn{2}{c}{$\\Rk{2}$} & \\multicolumn{3}{c}{$\\Rk{2N}$} & $D$ & admitted & class / cell \\\\',
         '\\cmidrule(lr){5-6} \\cmidrule(lr){7-8} \\cmidrule(lr){9-11}',
         ' & & & & + & $-$ & + & $-$ & + & $-$ & alt. & & & \\\\', '\\midrule']
    n = 0
    for k in KINDS:
        for bb in ('bart', 't5'):
            for d in ('weekday', 'month'):
                cell = cells[f'{k}/{bb}/{d}']
                for i, s in enumerate((81, 82, 83)):
                    e = ed[f'{k}_{bb}_{d}_s{s}']; n += 1
                    L.append(' & '.join([k if i == 0 else '', BBN[bb] if i == 0 else '', d if i == 0 else '', str(s), p(e['R1']['plus']), p(e['R1']['minus']),
                                         p(e['R2']['plus']), p(e['R2']['minus']), p(e['R2N']['plus']), p(e['R2N']['minus']), p(e['R2N']['alt']), p(e['D']),
                                         'yes' if e['admitted'] else 'no', e['cls'] + (f"; cell: \\textbf{{{cell['verdict']}}}" if i == 0 else '')]) + ' \\\\')
                L.append('\\addlinespace')
    assert n == 24
    return L[:-1] + ['\\bottomrule', '\\end{tabular}']


def e1_rows(model):
    V = read(E1V[model]); L = []
    for d, M in V['cells'].items():
        N = NST[d]; names = {k.split('/')[0] for k in M}; order = [f'SRRR{N - 1}', f'SRRR{N - 2}'] + [x for v in ('C1', 'C3U4', 'C1P') for x in sorted(n for n in names if n.startswith(v + '_s'))]
        assert set(order) == names, (names, order)
        for i, name in enumerate(order):
            for op in ('plus', 'minus'):
                m = M[f'{name}/{op}']; s1 = m['steps'][0]
                lab = {f'SRRR{N - 1}': f'S-RRR-$({N - 1})$', f'SRRR{N - 2}': f'S-RRR-$({N - 2})$'}.get(name) or name.replace('C3U4', 'C3-U4').replace('C1P', 'C1-P').replace('_s', ', seed ')
                L.append(' & '.join([d if (i == 0 and op == 'plus') else '', lab if op == 'plus' else '', '+' if op == 'plus' else '$-$', p(m['R1']), p(m['R2N']), p(m['U1']),
                                     p(m['U2Nm1']), p(m['U2N_traj']), p(s1['echo']), p(s1['source'])]) + ' \\\\')
        L.append('\\addlinespace')
    return L[:-1]


def main():
    require_slurm(); inputs = [E2V]
    L = ['% generated by paper/scripts/v17_tables.py; do not edit', '\\begin{table}[H]', '\\centering', f'\\caption{{{CAP_E2}}}\\label{{tab:v17-e2}}',
         '{\\scriptsize\\setlength{\\tabcolsep}{2.5pt}'] + e2_rows() + ['}', '\\end{table}', '']
    models = [m for m in E1V if (REPO / E1V[m]).exists()]; inputs += [E1V[m] for m in models]
    for j, m in enumerate(models):
        cap = CAP_E1 if j == 0 else 'The seventeenth round, E1, continued from Table~\\ref{tab:v17-e1}; seeds 87--89, no C1-P; locked separately, with the trajectory share in place of $U_{2N}$.'
        L += ['\\begin{table}[H]', '\\centering', f'\\caption{{{cap} {MN[m]}.}}' + (f'\\label{{tab:v17-e1}}' if j == 0 else f'\\label{{tab:v17-e1-{m}}}'),
              '{\\scriptsize\\setlength{\\tabcolsep}{3pt}', '\\begin{tabular}{lllrrrrrrr}', '\\toprule',
              'domain & editor & dir. & $R_1$ & $\\Rk{2N}$ & $U_1$ & $U_{2N-1}$ & $\\bar U_{2N}$ & echo & source \\\\', '\\midrule'] + e1_rows(m) + ['\\bottomrule', '\\end{tabular}', '}', '\\end{table}', '']
    (PAPER / 'generated/tables/v17.tex').write_text('\n'.join(L))
    mf = PAPER / 'generated/tables/manifest.json'; man = json.loads(mf.read_text()) if mf.exists() else {}
    man['v17'] = dict(script='paper/scripts/v17_tables.py', inputs={f: sha(f) for f in inputs}); mf.write_text(json.dumps(man, indent=1))
    print('v17 tables: E2 24 editors; E1 models', models, flush=True)


if __name__ == '__main__':
    main()
