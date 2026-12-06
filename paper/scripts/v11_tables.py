"""Round 8 (LEAD_ROUND8 B21; v11 design rule 6: every cell that was run appears in the paper): generated/tables/v11.tex, one longtable with
every cell of the eleventh round (experiments/composability_mechanisms_v10), from its locked results only, in eight panels: PC, TFbeta, FA,
CONS, DS, DX, WL, DR. Each entry is the range over seeds (one value when the seeds agree); n = worlds per seed and path. Rule 9: a value
that is exactly 0 or 1 for every seed is a proportion over n x seeds records, and its Clopper-Pearson 95% interval (fmt_ci) is given in
the row's last-but-one column. Descriptive columns and rows are marked with an asterisk. Records the inputs in generated/tables/manifest.json."""
from scipy.stats import beta as _beta
from common import *

E11 = 'experiments/composability_mechanisms_v10/results'
P11, WL = f'{E11}/predictions.json', None
DR11 = {bb: f'{E11}/dr_{bb}.json' for bb in ('bart', 't5')}
RES11 = {bb: f'{E11}/tfb_resid_{bb}_confirm.json' for bb in ('bart', 't5')}
INPUTS = [P11, *DR11.values(), *RES11.values()]
BBN = {'bart': 'BART', 't5': 'T5Gemma'}
NC = 10                                                   # columns of the longtable
WIDTHS = (0.15, 0.055, 0.06, 0.08, 0.08, 0.08, 0.08, 0.08, 0.12, 0.10)   # fractions of \linewidth (sum 0.885; the rest is column padding)


def rng(v, f='{:.2f}'):
    v = [x for x in v if x is not None]
    if not v: return '--'
    lo, hi = f.format(min(v)), f.format(max(v)); return lo if lo == hi else f'{lo}--{hi}'


def cp(k, n):
    lo = 0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)); hi = 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k)); return lo, hi


def ci(groups):
    """Rule 9: Clopper-Pearson intervals of the entries that are exactly 0 or exactly 1 for every seed; groups = [(values, n per seed)]."""
    out = set()
    for vals, n in groups:
        vals = [x for x in vals if x is not None]
        if not vals or n is None: continue
        N = n * len(vals)
        if all(x == 0 for x in vals): out.add(('0', N, fmt_ci(*cp(0, N), 0.0, cp=True)))
        if all(x == 1 for x in vals): out.add(('1', N, fmt_ci(*cp(N, N), 1.0, cp=True)))
    byN = {}
    for v, N, c in sorted(out, key=lambda t: (t[1], t[0])): byN.setdefault(N, []).append(f'{v}: {c}')
    return '; '.join(', '.join(xs) + f' ($n={N:,}$)' for N, xs in byN.items()) or '--'


def pm(a, b, f='{:.2f}'): return f'{rng(a, f)} / {rng(b, f)}'


def tex(s): return str(s).replace('_', '\\_').replace('&', '\\&').replace('%', '\\%')


def panel(title, note, head):
    assert len(head) == NC, (title, len(head))
    return ['\\midrule', f'\\multicolumn{{{NC}}}{{p{{0.93\\linewidth}}}}{{\\textbf{{{title}.}} {note}}} \\\\', '\\midrule', ' & '.join(head) + ' \\\\', '\\midrule']


def row(cells):
    assert len(cells) == NC, cells
    return ' & '.join(str(c) for c in cells) + ' \\\\'


def pc(p):
    L = panel('PC, label-only state target (locked)', 'Per (backbone, combination, branch, $\\beta$), 3 seeds, all admitted, confirmation worlds. $R_2$ and one-way $\\Rk{2N}$ on the plus / minus path; alt: the alternating path. $R_4$: PC-U4 only. $D$: mean of the two paths. $P_{\\mathrm{eval}}$: share of worlds whose step-1 latent the frozen evaluation probe reads as the target state. PC-only-U4 (the probe term alone) is a descriptive branch.',
              ['cell', '$n$', '$R_1$', '$R_2$ (+ / $-$)', '$\\Rk{2N}$ (+ / $-$)', 'alt$^*$', '$R_4$ (+ / $-$)$^*$', '$D$', 'CP 95\\% (0, 1)', 'verdict'])
    for k, c in p['PC']['cells'].items():
        bb, dom, br, b = k.split('/'); S = list(c['seeds'].values()); n = S[0]['paths']['plus']['worlds']
        name = {'PC1': 'PC1', 'PCU4': 'PC-U4', 'PConly': 'PC-only-U4$^*$'}[br] + ('' if b == 'bNone' else f", $\\beta = {float(b[1:]):g}$")
        g = lambda f: [f(s) for s in S]
        r1 = g(lambda s: s['R1']); r2p, r2m = g(lambda s: s['R2_plus']), g(lambda s: s['R2_minus'])
        rnp, rnm, rna = g(lambda s: s['R2N_plus']), g(lambda s: s['R2N_minus']), g(lambda s: s['R2N_alt'])
        u4 = br != 'PC1'; r4p, r4m = (g(lambda s: s['paths']['plus']['R_curve'][3]), g(lambda s: s['paths']['minus']['R_curve'][3])) if u4 else ([None], [None])
        d = g(lambda s: s['D']); pe = g(lambda s: s['peval_step1_target'])
        L.append(row([f"{BBN[bb]} {dom} {name}", n, rng(r1), pm(r2p, r2m), pm(rnp, rnm), rng(rna), pm(r4p, r4m) if u4 else '--', rng(d),
                      ci([(x, n) for x in (r1, r2p, r2m, rnp, rnm, rna, r4p, r4m)]), c['verdict'] + ('$^*$' if br == 'PConly' else '')]))
    L.append(row(['$P_{\\mathrm{eval}}$ step 1$^*$', '', rng([s['peval_step1_target'] for c in p['PC']['cells'].values() for s in c['seeds'].values() if '/PConly/' not in '/' + c['branch'] + '/']), '', '', '', '', '', '', 'all PC1 and PC-U4']))
    dec = p['PC']['decision']
    L.append(row(['unit decision', '', '', '', '', '', '', '', '', f"{dec['decision']} (PC-U4 $\\beta = 1$: {dec['state_combos']['PCU4/b1']} of 3; $\\beta = 10$: {dec['state_combos']['PCU4/b10']} of 3)"]))
    return L


def tfb(p):
    res = {bb: read(RES11[bb])['cells'] for bb in ('bart', 't5')}
    L = panel('TF$\\beta$, target-free weight (locked)', 'Per (backbone, objective, $\\beta$), seeds 53--55, month, confirmation worlds. Entries over the admitted seeds; at a $\\beta$ with fewer than two admitted seeds the row is descriptive$^*$ and gives all seeds. Residual$^*$: relative closure (TFcyc) or inverse (TFinv) residual, median over worlds and seeds.',
              ['cell', 'admitted', '$n$', '$R_1$', '$R_2$', '$\\Rk{2N}$ (+ / $-$)', '$D$', 'residual$^*$', 'CP 95\\% (0, 1)', 'verdict'])
    for k, e in p['TFB'].items():
        bb, dom, obj = k.split('/')
        for b, bd in e['betas'].items():
            S = [s for s in bd['seeds'].values() if s['admitted']] if bd['judged'] else list(bd['seeds'].values()); n = S[0]['paths']['plus']['worlds']
            g = lambda f: [f(s) for s in S]; r1, r2, rp, rm, d = g(lambda s: s['R1']), g(lambda s: s['R2']), g(lambda s: s['R2N_plus']), g(lambda s: s['R2N_minus']), g(lambda s: s['D'])
            rr = res[bb].get(f'{obj}/{dom}/b{b}', {}).get('rel_median')
            L.append(row([f"{BBN[bb]} {obj}, $\\beta = {float(b):g}$" + ('' if bd['judged'] else '$^*$'), f"{bd['n_admitted']} of 3", n, rng(r1), rng(r2), pm(rp, rm), rng(d),
                          '--' if rr is None else f'{rr:.2f}', ci([(x, n) for x in (r1, r2, rp, rm)]), (e['verdict'] + ' (judged)') if bd['judged'] else 'not judged']))
    return L


def fa(p):
    L = panel('FA, fit and apply (locked at $r = N - 1$)', 'One-way $\\Rk{2N}$, plus / minus, closed-form fits (one operator per cell), confirmation worlds. FA-$xy$: fitted on $x$, applied to $y$ (a: all tokens, s: the slot); FA-w: the slot weighted like the context. Ranks other than $N - 1$, FA-sa and FA-w are descriptive$^*$.',
              ['combination', '$r$', '$n$', 'FA-as', 'FA-ss', 'FA-aa', 'FA-sa$^*$', 'FA-w$^*$', 'CP 95\\% (0, 1)', 'verdict'])
    n = 160
    for c, e in p['FA']['combos'].items():
        bb, dom = c.split('/')
        for r in e['ranks']:
            v = {k: (e['R2N'][f'{k}{r}']['plus'], e['R2N'][f'{k}{r}']['minus']) for k in ('FAas', 'FAss', 'FAaa', 'FAsa', 'FAw')}
            L.append(row([f"{BBN[bb]} {dom} ($N = {e['N']}$)", f"{r}" + ('' if r == e['r'] else '$^*$'), n, *[f'{a:.2f} / {b:.2f}' for a, b in v.values()],
                          ci([([a], n) for x in v.values() for a in x]), e['verdict'] if r == e['r'] else '']))
    o = p['FA']['ORD_t5_descriptive']
    for r in sorted({int(k[-2:]) for k in o}):
        L.append(row([f'ORD $\\times$ T5Gemma$^*$', r, n, f"{o[f'FAas{r}']['plus']:.2f} / {o[f'FAas{r}']['minus']:.2f}", '', '', '', '',
                      ci([([o[f'{k}{r}'][q]], n) for k in ('FAas', 'RKslot', 'RKfull') for q in ('plus', 'minus')]),
                      f"RK-slot {o[f'RKslot{r}']['plus']:.2f} / {o[f'RKslot{r}']['minus']:.2f}; RK-full {o[f'RKfull{r}']['plus']:.2f} / {o[f'RKfull{r}']['minus']:.2f}"]))
    L.append(row(['unit decision', '', '', '', '', '', '', '', '', f"{p['FA']['unit']} ({p['FA']['counts'].get('H-fit', 0)} of {len(p['FA']['combos'])})"]))
    return L


def cons(p):
    L = panel('CONS, two attributes in alternation (locked)', 'Alternating chain $(M^+, W^+)^{12}$, 24 steps, confirmation worlds of the weekday-month domain. $R_{\\mathrm{het}}(t)$: every step up to $t$ decoded exactly. Reader$^*$: accuracy of the frozen downstream reader after step 24 (weekday / month). Gate G-wm: single-attribute RRR-16 one-way $\\Rk{2N}$ on both attributes.',
              ['backbone, family', 'seeds', '$n$', '$R_{\\mathrm{het}}(2)$', '$R_{\\mathrm{het}}(3)$', '$R_{\\mathrm{het}}(24)$', 'reader wd.$^*$', 'reader mo.$^*$', 'CP 95\\% (0, 1)', 'verdict'])
    for bb, r in p['CONS'].items():
        g = r['G_wm']; L.append(row([f'{BBN[bb]} gate G-wm', '', g['wm-w']['n'], '', '', '', '', '', ci([([g[v]['R2N']], g[v]['n']) for v in g]), f"weekday {g['wm-w']['R2N']:.2f}, month {g['wm-m']['R2N']:.2f}"]))
        for f, e in r['families'].items():
            S = list(e['seeds'].values()); n = S[0]['n']; h = lambda t: [s['R_het'][t - 1] for s in S]
            L.append(row([f"{BBN[bb]} {dict(RRR16='RRR-16', SRRR='S-RRR', C1='C1', C3U4='C3-U4')[f]}", len(S), n, rng(h(2)), rng(h(3)), rng(h(24)),
                          rng([s['reader'][-1]['weekday'] for s in S]), rng([s['reader'][-1]['month'] for s in S]), ci([(h(t), n) for t in (2, 3, 24)]), e['verdict']]))
    return L


def ds(p):
    ch = p['DS']['chains']; eds = sorted({k.rsplit('/', 2)[0] for k in ch}, key=lambda k: list(ch).index(k + '/greedy/plus'))
    L = panel('DS, decoding strategy (locked: beam 4)', 'Per editor, plus / minus path, confirmation worlds. Measure: $R_2$ for C1, one-way $\\Rk{2N}$ otherwise. Sampling at $T = 0.7$ is exploratory$^*$. C3-U4 v9: the five further seeds of the ninth round; v5: the fifth-round editors.',
              ['combination, editor', 'measure', '$n$', 'greedy (+ / $-$)', 'beam 4 (+ / $-$)', 'sampling$^*$ (+ / $-$)', '', '', 'CP 95\\% (0, 1)', 'note'])
    n = 160
    for e in eds:
        bb, dom, name = e.split('/'); m = 'R2' if name.startswith('C1') else 'R_last'
        v = {s: (ch[f'{e}/{s}/plus'][m], ch[f'{e}/{s}/minus'][m]) for s in ('greedy', 'beam4', 'sample07')}
        nm = name.replace('C3U4v9_s', 'C3-U4 v9 s').replace('C3U4v5_s', 'C3-U4 v5 s').replace('C1_s', 'C1 s').replace('RRR16', 'RRR-16')
        viol = [x for x in p['DS']['violations'] if x.startswith(e + '/')]
        L.append(row([f'{BBN[bb]} {dom} {nm}', '$R_2$' if m == 'R2' else '$\\Rk{2N}$', n, *[f'{a:.3f} / {b:.3f}' for a, b in v.values()], '', '',
                      ci([([a], n) for k in ('greedy', 'beam4') for a in v[k]]), 'violation (' + viol[0].split(': ')[0].rsplit('/', 1)[1] + ')' if viol else '']))
    L.append(row(['unit verdict', '', '', '', '', '', '', '', '', p['DS']['verdict']]))
    return L


def dx(p):
    L = panel('DX, readouts of $D$ (locked)', 'Flagged: share of cells with $D_x \\geq 0.5$, among the decoder-trained cells and among the others. AUROC and misplaced cells ($D \\leq 0.2$ without composing) are descriptive$^*$.',
              ['readout', 'cells (CE / other)', '', 'CE flagged', 'other flagged', 'AUROC$^*$', 'misplaced$^*$', '', 'CP 95\\% (0, 1)', 'verdict'])
    x = p['DX']
    for k in ('D_probe', 'D_equal', 'D_re'):
        e = x[k]; mis = x['misplaced'].get(k.split('_')[1], '--'); k1 = round(e['ce_flagged'] * e['n_ce']); k2 = round(e['other_flagged'] * e['n_other'])
        L.append(row([f"$D_{{\\mathrm{{{k.split('_')[1]}}}}}$", f"{e['n_ce']} / {e['n_other']}", '', f"{k1} of {e['n_ce']}", f"{k2} of {e['n_other']}", f"{e['auroc']:.2f}", mis, '',
                      ci([([e['ce_flagged']], e['n_ce']), ([e['other_flagged']], e['n_other'])]), e['verdict']]))
    return L


def wl(p):
    L = panel('WL, where the step-1 write goes (descriptive$^*$)', 'Share of the step-1 write energy in the slot planes / in the slot outside the planes / on the context tokens; median over worlds, seeds pooled; confirmation worlds. $n$: worlds $\\times$ seeds.',
              ['family', '$n$ (BART)', 'BART in plane', 'off plane', 'context', '$n$ (T5Gemma)', 'T5Gemma in plane', 'off plane', 'context', ''])
    a, b = p['WL']['wl_bart_confirm'], p['WL']['wl_t5_confirm']
    for f in list(a) + [f for f in b if f not in a]:
        def part(e): return ['--'] * 4 if e is None else [f"{e['n_worlds']:,}", *[f"{e['median'][k]:.2f}" for k in ('slot_in_plane', 'slot_off_plane', 'context')]]
        L.append(row([tex(f).replace('\\_b', ', $\\beta = $').replace('\\_v10', ' (v10)'), *part(a.get(f)), *part(b.get(f)), '']))
    return L


def dr():
    L = panel('DR, decoded and re-encoded state target (optional; trained after the lock)', 'Month, seeds 53--55. Admission: dev $R_4$ on the plus path $\\geq 0.90$, otherwise one retraining with 2,400 updates. $\\hat y_k \\neq$ gold$^*$: share of (item, step) pairs during training whose greedy decode differs from the gold sentence. Chains on the confirmation worlds, plus / minus.',
              ['backbone, seed', 'updates', '$n$', 'dev $R_4$', 'admitted', '$\\hat y_k \\neq$ gold$^*$', '$R_2$ (+ / $-$)', '$\\Rk{2N}$ (+ / $-$)', 'CP 95\\% (0, 1)', 'verdict'])
    for bb in ('bart', 't5'):
        r = read(DR11[bb]); n = 160
        for s, e in r['seeds'].items():
            v = [e['R2_plus'], e['R2_minus'], e['R2N_plus'], e['R2N_minus']]
            L.append(row([f'{BBN[bb]} {s}', f"{e['updates']:,}", n, f"{e['dev']['admit_measure']['rate']:.2f}", 'yes' if e['admitted'] else 'no', f"{e['dev']['yk']['y_ne_gold']:.2f}",
                          f'{v[0]:.2f} / {v[1]:.2f}', f'{v[2]:.2f} / {v[3]:.2f}', ci([([x], n) for x in v]), '']))
        L.append(row([f'{BBN[bb]} unit', '', '', '', '', '', '', '', '', r['verdict']]))
    return L


def main():
    require_slurm(); p = read(P11)
    L = ['% generated by paper/scripts/v11_tables.py; do not edit', '{\\scriptsize\\setlength{\\tabcolsep}{2.5pt}',
         '\\begin{longtable}{' + ''.join(f'p{{{w}\\linewidth}}' for w in WIDTHS) + '}',
         '\\caption{Every cell of the eleventh round (locked results; descriptive columns marked). Entries are ranges over seeds; $n$ is the number of worlds per seed and path. A proportion that is 0 or 1 for every seed has its Clopper--Pearson 95\\% interval over all its records in the column CP. $^*$: descriptive.}\\label{tab:v11-all} \\\\',
         '\\toprule \\endfirsthead', '\\toprule \\multicolumn{%d}{l}{Table~\\ref{tab:v11-all}, continued} \\\\ \\endhead' % NC, '\\bottomrule \\endfoot']
    parts = [pc(p), tfb(p), fa(p), cons(p), ds(p), dx(p), wl(p), dr()]; parts[0] = parts[0][1:]          # no rule doubled under the top rule
    for part in parts: L += part
    L += ['\\end{longtable}}']
    (PAPER / 'generated/tables/v11.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['v11_tables'] = dict(script='paper/scripts/v11_tables.py', inputs={f: sha(f) for f in INPUTS}); m.write_text(json.dumps(man, indent=1))
    print('v11 table rows', sum(1 for x in L if x.endswith('\\\\')), flush=True)


if __name__ == '__main__':
    main()
