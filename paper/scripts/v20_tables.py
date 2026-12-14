"""Round 31 (v3): appendix tables of the twentieth round (experiments/round31), from its verdict files (re-computed by r31_audit.py):
generated/v20_a.tex (Experiment A, four cells per editor and model, D), generated/v20_a_extra.tex (full sample, in-table subset, error
classes, repeat decoding), generated/v20_post.tex (post hoc two-lap counts on round-30 records), generated/v20_b.tex (Experiment B),
generated/v20_erratum.tex (P0-B strict / unique scoring erratum). CPU."""
from common import PAPER, read, require_slurm

A = 'experiments/round31/results/a31_verdicts.json'
B = 'experiments/round31/results/b31_verdicts.json'
PH = 'experiments/round31/results/posthoc31.json'
MN = dict(qwen3_32b='Qwen3 32B (L28)', gemma='Gemma 2 2B (L5)')
SEEDS = dict(qwen3_32b=(87, 88, 89), gemma=(84, 85, 86))


def ed_name(e): return 'S-RRR-6' if e == 'SRRR6' else 'clean slot' if e == 'clean' else f"C3-U4 s{e.split('_s')[1]}"


def f2(x): return '--' if x is None else f'{x:.2f}'


def f3(x): return '--' if x is None else f'{x:.3f}'


def ci(c): return f'[{c[0]:.3f}, {c[1]:.3f}]'


def table_a(V):
    L = ['\\begin{table}[H]\\centering\\footnotesize', '\\caption{Experiment A (locked; new items, templates and codebooks; 168 scenes per model). Inside $G$ (clean slot right '
         'on COPY and both lookups at every step 1--14, and S-RRR-6 and the three C3-U4 seeds copying right at every step), the scenes by whether both lookups are right at every '
         'step of lap 1 (steps 1--7) and of lap 2 (8--14). $L$ = both lookups right at every step of lap 1 and at least one wrong at some step of lap 2 (a loss of perfect lookup performance); $W$ = the reverse (a recovery); cond.\\ = $L/(\\#(1,1)+L)$. $\\Delta_{\\mathrm{lap}}$ (result-file key \\texttt{D}) = mean over the C3-U4 seeds of '
         '$(L-W)/168$ with the item-bootstrap 95\\% interval (5,000 replicates).}\\label{tab:v20-a}',
         '\\begin{tabular}{llrrrrrrr}\\toprule model & editor & $|G|$ & (1,1) & $L$ & $W$ & (0,0) & cond. & $(L-W)/168$ \\\\ \\midrule']
    for m in ('qwen3_32b', 'gemma'):
        r = V['models'][m]
        for e, x in r['editors'].items():
            c = x['cells']; L.append(f"{MN[m]} & {ed_name(e)} & {r['G']} & {c['11']} & {c['10']} & {c['01']} & {c['00']} & {f2(x['cond_rate_L'])} & {f3(x['LW_over_n'])} \\\\")
        d = r.get('D')
        if d:
            L.append(f"\\multicolumn{{9}}{{p{{.95\\linewidth}}}}{{\\quad $\\Delta_{{\\mathrm{{lap}}}}={d['value']:.3f}$ {ci(d['ci95_item'])}; two-way {ci(d['ci95_twoway'])}; leave one family out "
                     f"{min(d['leave_one_family_out'].values()):.3f}--{max(d['leave_one_family_out'].values()):.3f}; $D$ minus S-RRR-6 "
                     f"{r['D_minus_SRRR6']['value']:.3f} {ci(r['D_minus_SRRR6']['ci95_item'])}; gate {'passed' if r['gate']['passes'] else 'failed'}; verdict: {r['verdict']}}} \\\\")
        L.append('\\midrule' if m == 'qwen3_32b' else '\\bottomrule')
    L += ['\\end{tabular}', '\\end{table}']
    return '\n'.join(L) + '\n'


def table_a_extra(V):
    L = ['\\begin{table}[H]\\centering\\footnotesize', '\\caption{Experiment A, reported alongside (no decision rule). Full sample: lap tables of the three tasks (COPY, LKA, LKB '
         'right at every step of the lap) on all 168 scenes, as $L$/$W$; own filter: clean slot and the editor\'s own COPY right at every step; in-table subset: inside $G$, scenes '
         'where every lookup answer of the four editors is a code of the scene\'s tables (depends on the tested answers). Lap-2 errors of the $L$ scenes by class: in-table wrong '
         'code / out-of-table letter / not a single letter / no end of sequence within 8 tokens. Repeat: lookup records of the repeat subset (21 scenes, 14 steps, both lookups, '
         'batch size 1 and subset batch) that differ from the main run.}\\label{tab:v20-a-extra}',
         '\\begin{tabular}{llrrrrl}\\toprule model & editor & full $L$/$W$ & own filter $n$, $L$/$W$ & in-table $n$, $L$/$W$ & k$\\to$k+7 $L$/$W$ & lap-2 errors of $L$ scenes \\\\ \\midrule']
    for m in ('qwen3_32b', 'gemma'):
        r = V['models'][m]; H = r['in_table_subset']
        for e in r['editors']:
            a = r['all168'][e]['three_task']; o = r['per_editor_filter'][e]; h = H['cells'][e]; kk = r['k_to_k7'][e]
            kl = sum(c['10'] for c in kk); kw = sum(c['01'] for c in kk); cl = r['lookup_errors_G'][e]['lap2_of_L_scenes']
            err = '/'.join(str(cl.get(k, 0)) for k in ('in_table_wrong', 'out_of_table_letter', 'not_single_letter', 'truncated'))
            L.append(f"{MN[m]} & {ed_name(e)} & {a['10']}/{a['01']} & {o['n']}, {o['cells']['10']}/{o['cells']['01']} & {H['n']}, {h['10']}/{h['01']} & {kl}/{kw} & {err} \\\\")
        mat = r['repeat'].get('material', {})
        if isinstance(mat, dict):
            L.append(f"\\multicolumn{{7}}{{p{{.95\\linewidth}}}}{{\\quad repeat: {mat['lookup_differ']} of {mat['lookup_total']} lookup records differ; $L$ or $W$ changed: {'yes' if mat['LW_changed'] else 'no'}; "
                     f"clean slot $k$ vs $k{{+}}7$ identical: {min(r['clean_k_k7_identical'].values())} of {r['clean_k_k7_pairs']} per task}} \\\\")
        L.append('\\midrule' if m == 'qwen3_32b' else '\\bottomrule')
    L += ['\\end{tabular}', '\\end{table}']
    return '\n'.join(L) + '\n'


def table_post(P):
    L = ['\\begin{table}[H]\\centering\\footnotesize', '\\caption{Post hoc, round-30 P0-A records (nineteenth round), flags rebuilt from the texts. $G$ and $L$/$W$ as in '
         'Table~\\ref{tab:v20-a} (both lookups right at every step of lap 1 versus lap 2, on the 168 scenes of a condition); in-table: the subset of $G$ whose 28 lookup answers '
         'of every editor are codes of the tables. These scenes were seen before Experiment A was planned; they are not a confirmation.}\\label{tab:v20-post}',
         '\\begin{tabular}{llrlll}\\toprule model & condition & $|G|$ & $L$/$W$: S-RRR-6; C3-U4 seeds & in-table $n$ & in-table $L$: S-RRR-6; C3-U4 \\\\ \\midrule']
    for m in ('qwen3_32b', 'gemma'):
        for c in ('ID', 'both_new'):
            r = P['models'][m][c]; e = list(r['editors']); s = '; '.join(f"{r['editors'][x]['L']}/{r['editors'][x]['W']}" for x in e)
            L.append(f"{MN[m]} & {c.replace('_', ' ')} & {r['G']} & {s} & {r['in_table_subset']['n']} & {'; '.join(str(r['in_table_subset']['L'][x]) for x in e)} \\\\")
    L += ['\\bottomrule', '\\end{tabular}', '\\end{table}']
    return '\n'.join(L) + '\n'


def table_b(V):
    L = ['\\begin{table}[H]\\centering\\footnotesize', '\\caption{Experiment B (controlled re-test; Gemma 2 2B weekday, the 168 test30 scenes; layer 5 seen before). '
         'C3 and C3-U4 at 1,200 updates, paired seeds 90--92 (same initialisation, batches and paths at both layers), plus path, 14 steps. $R_{14}$: COPY right at every step; '
         'PREV$_{14}$, NEXT$_{14}$: that question right at every step; $J_{14}$: all three. Per seed s90/s91/s92.}\\label{tab:v20-b}',
         '\\begin{tabular}{llllll}\\toprule layer & arm & $R_{14}$ & PREV$_{14}$ & NEXT$_{14}$ & $J_{14}$ \\\\ \\midrule']
    for Ly in (5, 10):
        for arm in ('C3', 'C3U4'):
            p = [V['per_seed'][f'L{Ly}/{arm}/s{s}'] for s in (90, 91, 92)]
            L.append(f"{Ly} & {arm.replace('C3U4', 'C3-U4')} & " + ' & '.join('/'.join(str(x[k]) for x in p) for k in ('R14', 'PREV14', 'NEXT14', 'J14')) + ' \\\\')
        c = V[f'clean_L{Ly}']; L.append(f"{Ly} & clean slot & {c['COPY']} & {c['PREV']} & {c['NEXT']} & {c['J']} \\\\")
    t = V['true_target']; L.append(f"-- & true sentence & {t['COPY']} & {t['PREV']} & {t['NEXT']} & {t['J']} \\\\ \\midrule")
    g = V['gap_C3U4_minus_C3']; d = V['DiD']
    L.append(f"\\multicolumn{{6}}{{p{{.9\\linewidth}}}}{{$J_{{14}}$(C3-U4)$-J_{{14}}$(C3): layer 5 {g['L5']['value']:.3f} {ci(g['L5']['ci95'])}, layer 10 {g['L10']['value']:.3f} {ci(g['L10']['ci95'])}}} \\\\")
    L.append(f"\\multicolumn{{6}}{{p{{.9\\linewidth}}}}{{difference in differences {d['value']:.3f} {ci(d['ci95_scene'])} (scenes; items {ci(d['ci95_item'])}); per seed "
             + ', '.join(f'{x:.3f}' for x in d['per_seed']) + '} \\\\ \\bottomrule')
    L += ['\\end{tabular}', '\\end{table}']
    return '\n'.join(L) + '\n'


def table_erratum(P):
    L = ['\\begin{table}[H]\\centering\\footnotesize', '\\caption{Erratum to the P0-B scoring (nineteenth round, Table~\\ref{tab:v19-p0b}): the locked plan counts an answer '
         'without end of sequence as wrong under the strict and unique rules; the round-30 code did not check it. Worlds (of 160) right at step 1 ($U_1$) and at every step to '
         '$2N$ ($\\bar U$), as computed then and under the plan. Only the 16-token clean slot changes; the locked verdicts are unchanged.}\\label{tab:v20-erratum}',
         '\\begin{tabular}{lrrrrr}\\toprule arm, limit & strict then & strict plan & unique then & unique plan & errors (old parser): truncated / format / semantic \\\\ \\midrule']
    for k, v in P['p0b_erratum'].items():
        c = v['errors_old_parser_classes']
        L.append(f"{k.replace('_', ' ')} & {v['strict_old']['U1']}, {v['strict_old']['Ubar']} & {v['strict_plan']['U1']}, {v['strict_plan']['Ubar']} & "
                 f"{v['unique_old']['U1']}, {v['unique_old']['Ubar']} & {v['unique_plan']['U1']}, {v['unique_plan']['Ubar']} & {c['truncation']} / {c['format']} / {c['semantic']} \\\\")
    L += ['\\bottomrule', '\\end{tabular}', '\\end{table}']
    return '\n'.join(L) + '\n'


def main():
    require_slurm(); V = read(A); W = read(B); P = read(PH); g = PAPER / 'generated'
    for name, txt in (('v20_a', table_a(V)), ('v20_a_extra', table_a_extra(V)), ('v20_post', table_post(P)), ('v20_b', table_b(W)), ('v20_erratum', table_erratum(P))):
        (g / f'{name}.tex').write_text(txt); print('wrote', name, flush=True)


if __name__ == '__main__':
    main()
