"""Round 8 (LEAD_ROUND8 B21, B25b, B25c; v11 design rule 6: every cell that was run appears in the paper): generated/tables/v11.tex, one
longtable with every cell of the eleventh round (experiments/composability_mechanisms_v10), from its locked results only, in nine panels:
PC, TFbeta, FA, CONS, DS, DX, WL, DR and the world-cluster bootstrap intervals. Rows are grouped by combination (a group line, e.g.
'BART weekday'), one line per cell. Each entry is the range over seeds (one value when the seeds agree); n = worlds per seed and path.
Rule 11 (round 9, B27): an entry that is exactly 0 or 1 for every seed has its Clopper-Pearson 95% interval over its n distinct worlds in
the CP column, attached to the entry by name (B31: absolute TF residual, DS clean-encoding recovery); a locked proportion strictly between 0 and 1 has its world-cluster bootstrap 95% interval (results/boot11.json: seeds pooled,
worlds resampled, 2000 resamples, seed 3101) in the last panel. Descriptive columns and rows are marked with an asterisk. Records the
inputs in generated/tables/manifest.json."""
import re
from scipy.stats import beta as _beta
from common import *

E11 = 'experiments/composability_mechanisms_v10/results'
P11, BOOT11 = f'{E11}/predictions.json', f'{E11}/boot11.json'
DR11 = {bb: f'{E11}/dr_{bb}.json' for bb in ('bart', 't5')}
RES11 = {bb: f'{E11}/tfb_resid_{bb}_confirm.json' for bb in ('bart', 't5')}
DS11 = {bb: f'{E11}/ds_{bb}.json' for bb in ('bart', 't5')}         # B31: clean-encoding recovery per strategy and split
INPUTS = [P11, BOOT11, *DR11.values(), *RES11.values(), *DS11.values()]
BBN = {'bart': 'BART', 't5': 'T5Gemma'}
FAM = dict(RRR16='RRR-16', SRRR='S-RRR', C1='C1', C3U4='C3-U4')


def rng(v, f='{:.2f}'):
    v = [x for x in v if x is not None]
    if not v: return '--'
    # round 15 B47 (LEAD_ROUND15 D1): no 0.00 / 1.00 for a value that is not 0 / 1; both ends of a range get the same decimals
    if f == '{:.2f}': k = max(pdec(min(v)), pdec(max(v))); fm = lambda x: f'{x:.{k}f}'
    else: fm = f.format
    lo, hi = fm(min(v)), fm(max(v)); return lo if lo == hi else f'{lo}--{hi}'


def cp(k, n):
    lo = 0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)); hi = 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k)); return lo, hi


PM = ('+', '$-$')


def ci(groups):
    """Rule 11 (LEAD_ROUND9 B27): for each entry that is exactly 0 or exactly 1 for every seed, the exact Clopper-Pearson 95% interval over
    its n distinct worlds (the seeds share the worlds, so they are not pooled as independent records), attached to the entry by name;
    groups = [(entry, path or None, values over seeds, n distinct worlds)]. Entries with the same interval share it, and an entry whose
    plus and minus paths both have it is named once: '$R_1$: [0.977, 1]; $R_2$, alt: [0, 0.023]'."""
    out = {}
    for lab, path, vals, n in groups:
        vals = [x for x in vals if x is not None]
        if not vals or n is None: continue
        if all(x == 0 for x in vals): s = fmt_ci(*cp(0, n), 0.0, cp=True)
        elif all(x == 1 for x in vals): s = fmt_ci(*cp(n, n), 1.0, cp=True)
        else: continue
        out.setdefault(s, {}).setdefault(lab, []).append(path)
    def name(lab, paths): return lab if None in paths or set(paths) >= set(PM) else f'{lab} {paths[0]}'
    return '; '.join(', '.join(name(l, ps) for l, ps in labs.items()) + f': {s}' for s, labs in out.items()) or '--'


def pm(a, b, f='{:.2f}'): return f'{rng(a, f)} / {rng(b, f)}'


def tex(s): return str(s).replace('_', '\\_').replace('&', '\\&').replace('%', '\\%')


def beta_(b): return f'$\\beta={float(b):g}$'


def panel(title, note, head):
    """Starts a panel: its own longtable (B25b: each panel sizes its own columns), first the note, then the column heads."""
    nc = len(head); CPW = 'p{2.2cm}'          # B27: the CP column names its entries, so it wraps
    spec = ''.join(CPW if h.startswith('CP') else 'l' for h in head)
    return [f'\\begin{{longtable}}{{{spec}}}', f'\\multicolumn{{{nc}}}{{l}}{{Table~\\ref{{tab:v11-all}}, continued}} \\\\ \\toprule \\endhead', '\\bottomrule \\endfoot',
            f'\\multicolumn{{{nc}}}{{p{{0.9\\linewidth}}}}{{\\textbf{{{title}.}} {note}}} \\\\', '\\midrule', ' & '.join(head) + ' \\\\', '\\midrule'], nc


def end(): return ['\\end{longtable}']


def group(name, nc): return f'\\multicolumn{{{nc}}}{{l}}{{\\textit{{{name}}}}} \\\\'


def row(cells): return ' & '.join(str(c) for c in cells) + ' \\\\'


def span(label, text, nc): return f'{label} & \\multicolumn{{{nc - 1}}}{{l}}{{{text}}} \\\\'


def grouped(items, nc):
    """items: [(group name, row)] in order -> lines with a group line whenever the group changes."""
    L, last = [], None
    for g, r in items:
        if g != last: L.append(group(g, nc)); last = g
        L.append(r)
    return L


def compact(L, nc):
    """Drops the columns that are empty in the head and in every regular row of a panel, and fixes the column count."""
    reg = [i for i, x in enumerate(L) if x.endswith('\\\\') and not x.startswith('\\multicolumn') and len(x[:-2].split(' & ')) == nc]
    cells = {i: [c.strip() for c in L[i][:-2].split(' & ')] for i in reg}
    keep = [j for j in range(nc) if any(cells[i][j] for i in reg)]
    if len(keep) == nc: return L
    m = len(keep); out = []
    for i, x in enumerate(L):
        if i in cells: x = ' & '.join(cells[i][j] for j in keep) + ' \\\\'
        elif x.startswith('\\begin{longtable}'):
            cols = re.findall(r'p\{[^{}]*\}|l', x[len('\\begin{longtable}') + 1:-1]); assert len(cols) == nc, (cols, nc)
            x = '\\begin{longtable}{' + ''.join(cols[j] for j in keep) + '}'
        else: x = re.sub(r'\\multicolumn\{(\d+)\}', lambda q: f'\\multicolumn{{{m if int(q.group(1)) == nc else m - 1 if int(q.group(1)) == nc - 1 else q.group(1)}}}', x)
        out.append(x)
    return out


def pc(p):
    L, nc = panel('PC, label-only state target (locked)', 'Per (combination, branch, $\\beta$), 3 seeds, all admitted, confirmation worlds. $R_2$ and one-way $\\Rk{2N}$ on the plus / minus path; alt: the alternating path. $R_4$: PC-U4 only. $D$: mean of the two paths. PC-only-U4 (the probe term alone) is a descriptive branch. $P_{\\mathrm{eval}}$: share of worlds whose step-1 latent the frozen evaluation probe reads as the target state.',
              ['cell', '$n$', '$R_1$', '$R_2$ (+ / $-$)', '$\\Rk{2N}$ (+ / $-$)', 'alt$^*$', '$R_4$ (+ / $-$)$^*$', '$D$', 'CP 95\\%', 'verdict'])
    items = []
    for k, c in p['PC']['cells'].items():
        bb, dom, br, b = k.split('/'); S = list(c['seeds'].values()); n = S[0]['paths']['plus']['worlds']
        name = {'PC1': 'PC1', 'PCU4': 'PC-U4', 'PConly': 'PC-only-U4$^*$'}[br] + ('' if b == 'bNone' else ', ' + beta_(b[1:]))
        g = lambda f: [f(s) for s in S]
        r1 = g(lambda s: s['R1']); r2p, r2m = g(lambda s: s['R2_plus']), g(lambda s: s['R2_minus'])
        rnp, rnm, rna = g(lambda s: s['R2N_plus']), g(lambda s: s['R2N_minus']), g(lambda s: s['R2N_alt'])
        u4 = br != 'PC1'; r4p, r4m = (g(lambda s: s['paths']['plus']['R_curve'][3]), g(lambda s: s['paths']['minus']['R_curve'][3])) if u4 else ([None], [None])
        d = g(lambda s: s['D'])
        items.append((f'{BBN[bb]} {dom}', row([name, n, rng(r1), pm(r2p, r2m), pm(rnp, rnm), rng(rna), pm(r4p, r4m) if u4 else '--', rng(d),
                                                ci([('$R_1$', None, r1, n), ('$R_2$', '+', r2p, n), ('$R_2$', '$-$', r2m, n), ('$\\Rk{2N}$', '+', rnp, n), ('$\\Rk{2N}$', '$-$', rnm, n), ('alt', None, rna, n), ('$R_4$', '+', r4p, n), ('$R_4$', '$-$', r4m, n)]), c['verdict'] + ('$^*$' if br == 'PConly' else '')])))
    L += grouped(items, nc)
    pe = [s['peval_step1_target'] for c in p['PC']['cells'].values() if c['branch'] != 'PConly' for s in c['seeds'].values()]
    dec = p['PC']['decision']; L.append(group('All PC1 and PC-U4 cells', nc))
    L.append(row(['$P_{\\mathrm{eval}}$ step 1$^*$', 160, rng(pe), '', '', '', '', '', ci([('$P_{\\mathrm{eval}}$', None, pe, 160)]), '']))
    L.append(span('unit decision', f"{dec['decision']} (PC-U4: {dec['state_combos']['PCU4/b1']} of 3 at $\\beta=1$, {dec['state_combos']['PCU4/b10']} of 3 at $\\beta=10$)", nc))
    return compact(L + end(), nc)


def tfb(p):
    res = {bb: read(RES11[bb])['cells'] for bb in ('bart', 't5')}
    L, nc = panel('TF$\\beta$, target-free weight (locked)', 'Per (combination, objective, $\\beta$), seeds 53--55, month, confirmation worlds. Entries over the admitted seeds; at a $\\beta$ with fewer than two admitted seeds the row is descriptive$^*$ and gives all seeds. Residual$^*$: closure (TFcyc) or inverse (TFinv) residual $r$; relative: $\\|r\\| / \\|T(h) - h\\|$, median over worlds and seeds (it tends to $\\approx N$ for an editor that has not learned the step); absolute: the masked token MSE of $r$ in the units of the training constraint, median over seeds.',
              ['cell', 'admitted', '$n$', '$R_1$', '$R_2$', '$\\Rk{2N}$ (+ / $-$)', '$D$', 'residual$^*$ (rel.\\ / abs.)', 'CP 95\\%', 'verdict'])
    items = []
    for k, e in p['TFB'].items():
        bb, dom, obj = k.split('/')
        for b, bd in e['betas'].items():
            S = [s for s in bd['seeds'].values() if s['admitted']] if bd['judged'] else list(bd['seeds'].values()); n = S[0]['paths']['plus']['worlds']
            g = lambda f: [f(s) for s in S]; r1, r2, rp, rm, d = g(lambda s: s['R1']), g(lambda s: s['R2']), g(lambda s: s['R2N_plus']), g(lambda s: s['R2N_minus']), g(lambda s: s['D'])
            rc = res[bb].get(f'{obj}/{dom}/b{b}', {}); rr, ra = rc.get('rel_median'), rc.get('loss_units')
            items.append((f'{BBN[bb]} {dom}', row([f"{obj}, {beta_(b)}" + ('' if bd['judged'] else '$^*$'), f"{bd['n_admitted']} of 3", n, rng(r1), rng(r2), pm(rp, rm), rng(d),
                                                    '--' if rr is None else f'{rr:.2f} / {ra:.1e}'.replace('e-0', 'e-'), ci([('$R_1$', None, r1, n), ('$R_2$', None, r2, n), ('$\\Rk{2N}$', '+', rp, n), ('$\\Rk{2N}$', '$-$', rm, n)]), (e['verdict'] + ' (judged)') if bd['judged'] else 'not judged'])))
    return compact(L + grouped(items, nc) + end(), nc)


def fa(p):
    L, nc = panel('FA, fit and apply (locked at $r = N - 1$)', 'One-way $\\Rk{2N}$, plus / minus, closed-form fits (one operator per cell), confirmation worlds. FA-$xy$: fitted on $x$, applied to $y$ (a: all tokens, s: the slot); FA-w: the slot weighted like the context. Ranks other than $N - 1$, FA-sa, FA-w and ORD $\\times$ T5Gemma are descriptive$^*$.',
              ['rank', '$n$', 'FA-as', 'FA-ss', 'FA-aa', 'FA-sa$^*$', 'FA-w$^*$', '', 'CP 95\\%', 'verdict'])
    items, n = [], 160
    for c, e in p['FA']['combos'].items():
        bb, dom = c.split('/')
        for r in e['ranks']:
            v = {k: (e['R2N'][f'{k}{r}']['plus'], e['R2N'][f'{k}{r}']['minus']) for k in ('FAas', 'FAss', 'FAaa', 'FAsa', 'FAw')}
            items.append((f"{BBN[bb]} {dom} ($N = {e['N']}$)", row([f"$r={r}$" + ('' if r == e['r'] else '$^*$'), n, *[f'{a:.2f} / {b:.2f}' for a, b in v.values()], '',
                                                                   ci([(k[2:], q, [a], n) for k, x in v.items() for q, a in zip(PM, x)]), e['verdict'] if r == e['r'] else ''])))
    L += grouped(items, nc); o = p['FA']['ORD_t5_descriptive']; L.append(group('ORD $\\times$ T5Gemma$^*$ (RK-slot: slot-only fit on the slot; RK-full: full-sequence fit on all tokens)', nc))
    L.append(row(['rank', '$n$', 'FA-as', 'RK-slot', 'RK-full', '', '', '', 'CP 95\\%', '']))
    for r in sorted({int(k[-2:]) for k in o}):
        L.append(row([f'$r={r}$', n, *[f"{o[f'{k}{r}']['plus']:.2f} / {o[f'{k}{r}']['minus']:.2f}" for k in ('FAas', 'RKslot', 'RKfull')], '', '', '',
                      ci([({'FAas': 'as', 'RKslot': 'RK-slot', 'RKfull': 'RK-full'}[k], pq, [o[f'{k}{r}'][q]], n) for k in ('FAas', 'RKslot', 'RKfull') for pq, q in zip(PM, ('plus', 'minus'))]), '']))
    L.append(group('All combinations', nc))
    L.append(span('unit decision', f"{p['FA']['unit']} ({p['FA']['counts'].get('H-fit', 0)} of {len(p['FA']['combos'])})", nc))
    return compact(L + end(), nc)


def cons(p):
    L, nc = panel('CONS, two attributes in alternation (locked)', 'Alternating chain $(M^+, W^+)^{12}$, 24 steps, confirmation worlds of the weekday-month domain. $R_{\\mathrm{het}}(t)$: every step up to $t$ decoded exactly. Reader$^*$: accuracy of the frozen downstream reader after step 24 (weekday / month). Gate G-wm: single-attribute RRR-16 one-way $\\Rk{2N}$ on the weekday and the month attribute.',
              ['family', 'seeds', '$n$', '$R_{\\mathrm{het}}(2)$', '$R_{\\mathrm{het}}(3)$', '$R_{\\mathrm{het}}(24)$', 'reader$^*$', '', 'CP 95\\%', 'verdict'])
    for bb, r in p['CONS'].items():
        L.append(group(BBN[bb], nc)); g = r['G_wm']
        L.append(row(['gate G-wm', '', g['wm-w']['n'], '', '', '', '', '', ci([({'wm-w': 'weekday', 'wm-m': 'month'}.get(v, v), None, [g[v]['R2N']], g[v]['n']) for v in g]), f"{g['wm-w']['R2N']:.2f} / {g['wm-m']['R2N']:.2f}"]))
        for f, e in r['families'].items():
            S = list(e['seeds'].values()); n = S[0]['n']; h = lambda t: [s['R_het'][t - 1] for s in S]
            L.append(row([FAM[f], len(S), n, rng(h(2)), rng(h(3)), rng(h(24)), pm([s['reader'][-1]['weekday'] for s in S], [s['reader'][-1]['month'] for s in S]), '',
                          ci([(f'$t={t}$', None, h(t), n) for t in (2, 3, 24)]), e['verdict']]))
    return compact(L + end(), nc)


def ds_name(name): return name.replace('C3U4v9_s', 'C3-U4 v9 s').replace('C3U4v5_s', 'C3-U4 v5 s').replace('C1_s', 'C1 s').replace('RRR16', 'RRR-16')


def ds(p):
    ch = p['DS']['chains']; eds = sorted({k.rsplit('/', 2)[0] for k in ch}, key=lambda k: list(ch).index(k + '/greedy/plus'))
    L, nc = panel('DS, decoding strategy (locked: beam 4)', 'Per editor, plus / minus path, confirmation worlds. Measure: $R_2$ for C1, one-way $\\Rk{2N}$ otherwise. Sampling at $T = 0.7$ is exploratory$^*$. C3-U4 v9: the five further seeds of the ninth round; v5: the fifth-round editors. Clean$^*$ (post hoc): share of the clean encodings of every (world, state) of a confirmation split that the strategy decodes to their own sentence; $n$: world--state records, interval over the distinct worlds.',
              ['editor', 'measure', '$n$', 'greedy (+ / $-$)', 'beam 4 (+ / $-$)', 'sampling$^*$ (+ / $-$)', '', '', 'CP 95\\%', 'note'])
    items, n = [], 160
    for e in eds:
        bb, dom, name = e.split('/'); m = 'R2' if name.startswith('C1') else 'R_last'
        v = {s: (ch[f'{e}/{s}/plus'][m], ch[f'{e}/{s}/minus'][m]) for s in ('greedy', 'beam4', 'sample07')}
        viol = [x for x in p['DS']['violations'] if x.startswith(e + '/')]
        items.append((f'{BBN[bb]} {dom}', row([ds_name(name), '$R_2$' if m == 'R2' else '$\\Rk{2N}$', n, *[f'{a:.3f} / {b:.3f}' for a, b in v.values()], '', '',
                                               ci([({'greedy': 'greedy', 'beam4': 'beam 4'}[k], q, [a], n) for k in ('greedy', 'beam4') for q, a in zip(PM, v[k])]), 'violation (' + viol[0].split(': ')[0].rsplit('/', 1)[1] + ')' if viol else ''])))
    NST = {'weekday': 7, 'month': 12}; byg = {}
    for g, r in items: byg.setdefault(g, []).append((g, r))
    for bb in ('bart', 't5'):
        dd = read(DS11[bb])
        for dom in (k for k in dd if k in NST):
            g = f'{BBN[bb]} {dom}'
            for sp in sorted({k.split('/')[2] for k in dd[dom] if k.startswith('clean/')}):
                c = {s: dd[dom][f'clean/{s}/{sp}'] for s in ('greedy', 'beam4', 'sample07')}; N = c['greedy']['n']; W = N // NST[dom]
                assert all(x['n'] == N for x in c.values())
                byg.setdefault(g, []).append((g, row([f'clean$^*$, {sp}', 'recovery', f'{N:,}', *[f"{c[s]['rate']:.3f}" for s in ('greedy', 'beam4', 'sample07')], '', '',
                                                      ci([({'greedy': 'greedy', 'beam4': 'beam 4', 'sample07': 'sampling'}[s], None, [c[s]['rate']], W) for s in c]), ''])))
    items = [x for g in byg for x in byg[g]]
    L += grouped(items, nc); L.append(group('All editors', nc)); L.append(span('unit verdict', p['DS']['verdict'], nc))
    return compact(L + end(), nc)


def dx(p):
    L, nc = panel('DX, readouts of $D$ (locked)', 'Flagged: cells with $D_x \\geq 0.5$, among the 33 decoder-trained (CE) cells and among the 165 others. AUROC and misplaced cells ($D \\leq 0.2$ without composing) are descriptive$^*$.',
              ['readout', 'CE flagged', 'other flagged', 'AUROC$^*$', 'misplaced$^*$', '', '', '', 'CP 95\\%', 'verdict'])
    x = p['DX']
    for k in ('D_probe', 'D_equal', 'D_re'):
        e = x[k]; mis = x['misplaced'].get(k.split('_')[1], '--'); k1 = round(e['ce_flagged'] * e['n_ce']); k2 = round(e['other_flagged'] * e['n_other'])
        L.append(row([f"$D_{{\\mathrm{{{k.split('_')[1]}}}}}$", f"{k1} of {e['n_ce']}", f"{k2} of {e['n_other']}", f"{e['auroc']:.2f}", mis, '', '', '',
                      ci([('CE', None, [e['ce_flagged']], e['n_ce']), ('other', None, [e['other_flagged']], e['n_other'])]), e['verdict']]))
    return compact(L + end(), nc)


def wl(p):
    L, nc = panel('WL, where the step-1 write goes (descriptive$^*$)', 'Share of the step-1 write energy in the slot planes / in the slot outside the planes / on the context tokens; median over worlds, seeds pooled; confirmation worlds. $n$: worlds $\\times$ seeds.',
              ['family', '$n$', 'in plane', 'off plane', 'context', '$n$', 'in plane', 'off plane', 'context'])
    L.insert(len(L) - 2, ' & \\multicolumn{4}{l}{BART} & \\multicolumn{4}{l}{T5Gemma} \\\\')
    a, b = p['WL']['wl_bart_confirm'], p['WL']['wl_t5_confirm']
    for f in list(a) + [f for f in b if f not in a]:
        def part(e): return ['--'] * 4 if e is None else [f"{e['n_worlds']:,}", *[f"{e['median'][k]:.2f}" for k in ('slot_in_plane', 'slot_off_plane', 'context')]]
        L.append(row([tex(f).replace('\\_b', ', $\\beta=$').replace('\\_v10', ' (v10)'), *part(a.get(f)), *part(b.get(f))]))
    return compact(L + end(), nc)


def dr():
    L, nc = panel('DR, decoded and re-encoded state target (optional; trained after the lock)', 'Month, seeds 53--55. Admission: dev $R_4$ on the plus path $\\geq 0.90$, otherwise one retraining with 2,400 updates. $\\hat y_k \\neq$ gold$^*$: share of (item, step) pairs during training whose greedy decode differs from the gold sentence. Chains on the confirmation worlds, plus / minus.',
              ['seed', 'updates', '$n$', 'dev $R_4$', 'admitted', '$\\hat y_k \\neq$ gold$^*$', '$R_2$ (+ / $-$)', '$\\Rk{2N}$ (+ / $-$)', 'CP 95\\%', 'verdict'])
    for bb in ('bart', 't5'):
        r = read(DR11[bb]); n = 160; L.append(group(f'{BBN[bb]} month', nc))
        for s, e in r['seeds'].items():
            v = [e['R2_plus'], e['R2_minus'], e['R2N_plus'], e['R2N_minus']]
            L.append(row([s, f"{e['updates']:,}", n, f"{e['dev']['admit_measure']['rate']:.2f}", 'yes' if e['admitted'] else 'no', f"{e['dev']['yk']['y_ne_gold']:.2f}",
                          f'{v[0]:.2f} / {v[1]:.2f}', f'{v[2]:.2f} / {v[3]:.2f}', ci([(m, q, [x], n) for (m, q), x in zip([('$R_2$', '+'), ('$R_2$', '$-$'), ('$\\Rk{2N}$', '+'), ('$\\Rk{2N}$', '$-$')], v)]), '']))
        L.append(span('unit', r['verdict'], nc))
    return compact(L + end(), nc)


def boot():
    """B25c: world-cluster bootstrap 95% intervals of the locked proportions strictly between 0 and 1 (results/boot11.json)."""
    b = read(BOOT11); c = b['cells']
    L, nc = panel('World-cluster bootstrap 95\\% intervals', f"Every locked proportion of the panels above whose value pooled over seeds lies strictly between 0 and 1: the pooled value over all (seed, world) records and the percentile interval of a bootstrap that resamples worlds with all their seeds' records ({b['resamples']:,} resamples, seed {b['seed']}). Records: seeds $\\times$ worlds ($\\times$ 2 paths for $D$, parsable step-1 decodes only).",
              ['cell', 'measure', 'records', 'value', '95\\% interval', '', '', '', '', ''])
    MN = {'R2_plus': '$R_2$ (+)', 'R2_minus': '$R_2$ ($-$)', 'R2N_plus': '$\\Rk{2N}$ (+)', 'R2N_minus': '$\\Rk{2N}$ ($-$)', 'D': '$D$', 'R2': '$R_2$', 'R2N': '$\\Rk{2N}$',
          'Rhet2': '$R_{\\mathrm{het}}(2)$', 'Rhet3': '$R_{\\mathrm{het}}(3)$', 'Rhet24': '$R_{\\mathrm{het}}(24)$'}
    items = []
    for k, ms in c.items():
        parts = k.split('/'); u = parts[0]
        if u == 'PC': grp, cell = f'PC, {BBN[parts[1]]} {parts[2]}', {'PC1': 'PC1', 'PCU4': 'PC-U4'}[parts[3]] + ', ' + beta_(parts[4][1:])
        elif u == 'TFB': grp, cell = f'TF$\\beta$, {BBN[parts[1]]} {parts[2]}', f'{parts[3]}, {beta_(parts[4][1:])}'
        elif u == 'FA':
            v, r = re.fullmatch(r'([A-Za-z]+?)(\d+)', parts[3]).groups(); v = {'FAas': 'FA-as', 'FAss': 'FA-ss', 'FAaa': 'FA-aa', 'FAsa': 'FA-sa', 'FAw': 'FA-w', 'RKslot': 'RK-slot', 'RKfull': 'RK-full'}[v]
            grp, cell = (f'FA, {BBN[parts[1]]} {parts[2]}' if parts[2] != 'ord' else 'FA, ORD $\\times$ T5Gemma$^*$'), f'{v}, $r={r}$'
        elif u == 'CONS': grp, cell = f'CONS, {BBN[parts[1]]}', FAM[parts[2]]
        elif u == 'DS': grp, cell = f'DS, {BBN[parts[1]]} {parts[2]}', f"{ds_name(parts[3])}, {dict(greedy='greedy', beam4='beam 4', sample07='sampling$^*$')[parts[4]]}, {'+' if parts[5] == 'plus' else '$-$'}"
        elif u == 'DR': grp, cell = f'DR, {BBN[parts[1]]} month', 'seeds 53--55'
        for m, x in ms.items():
            if 'ci95' in x: items.append((grp, row([cell, MN[m], f"{x['records']:,}", pnum(x['value'], 3), fmt_ci(x['ci95'][0], x['ci95'][1], x['value'], nd=pdec(x['value'], 3)), '', '', '', '', ''])))
    return compact(L + grouped(items, nc) + end(), nc)


def main():
    require_slurm(); p = read(P11)
    cap = ('Every cell of the eleventh round (locked results; descriptive columns marked), grouped by combination, one line per cell. Entries are ranges over seeds (one value when the seeds agree); '
           '$n$ is the number of worlds per seed and path. CP 95\\%: exact Clopper--Pearson 95\\% interval over the distinct worlds ($n$) of each entry that is 0 (or 1) for every seed, '
           'named by its column (the seeds share the worlds and are not counted as independent records). Locked proportions strictly between 0 and 1 have world-cluster bootstrap 95\\% intervals '
           '(seeds pooled) in the last panel. $^*$: descriptive.')
    first = pc(p); first[1:1] = [f'\\caption{{{cap}}}\\label{{tab:v11-all}} \\\\', '\\toprule \\endfirsthead']   # the caption heads the first panel
    L = ['% generated by paper/scripts/v11_tables.py; do not edit', '{\\scriptsize\\setlength{\\tabcolsep}{2pt}']
    for i, part in enumerate((first, tfb(p), fa(p), cons(p), ds(p), dx(p), wl(p), dr(), boot())):
        L += (['\\addtocounter{table}{-1}'] if i else []) + part                 # longtable steps the table counter; the panels are one table
    L += ['}']
    (PAPER / 'generated/tables/v11.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['v11_tables'] = dict(script='paper/scripts/v11_tables.py', inputs={f: sha(f) for f in INPUTS}); m.write_text(json.dumps(man, indent=1))
    print('v11 table rows', sum(1 for x in L if x.endswith('\\\\')), flush=True)


if __name__ == '__main__':
    main()
