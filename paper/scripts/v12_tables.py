"""Round 11 (LEAD_ROUND10 B36): generated/tables/v12.tex, every cell of the twelfth round (experiments/composability_mechanisms_v11) from its
locked results (and the post hoc WS screen, marked), in panels: WS (warm starts), MP (locked population, its 12 non-composing seed-cells,
the inventory by editor family, backbone and domain), DXP, CONS2, and the intervals. The first panel carries the caption and
\\label{tab:v12-all}; the panels are one table.
Intervals (paper convention, rule 11): every proportion here is a share of n = 160 distinct worlds of one seed and one path (asserted);
an entry that is exactly 0 or 1 has the Clopper-Pearson 95% interval over those worlds, stated once in the caption; an entry strictly
between 0 and 1 has its world-cluster bootstrap 95% interval (2000 resamples, seed 3101) in the last panel. With one indicator per world
(R_k of a chain, a reader's accuracy, a predicted R_2N) the cluster bootstrap resamples the n worlds, i.e. Binomial(n, p) / n. DXP cell
values are means over 3 seeds and 2 paths whose per-world records were not kept: their non-boundary values have no interval (stated).
Records the inputs in generated/tables/manifest.json."""
import numpy as np
from scipy.stats import beta as _beta
from common import *

E12 = 'experiments/composability_mechanisms_v11/results'
P12 = f'{E12}/predictions.json'
WS12 = {bb: f'{E12}/ws_{bb}.json' for bb in ('bart', 't5')}
WT12 = {bb: f'{E12}/ws_train_{bb}.json' for bb in ('bart', 't5')}
WSS12 = f'{E12}/ws_screen.json'
MPS, MPG, MPGD = f'{E12}/mp_screen.json', f'{E12}/mp_gemma_screen.json', f'{E12}/mp_gemma_decode.json'
POP, INV = f'{E12}/mp_population.json', f'{E12}/mp_inventory.json'
MPW = {bb: f'{E12}/mp_wm_{bb}.json' for bb in ('bart', 't5')}
MPB = f'{E12}/mp_bind.json'
DXP = {bb: f'{E12}/dxp_{bb}.json' for bb in ('bart', 't5')}
C2 = {bb: f'{E12}/cons2_{bb}.json' for bb in ('bart', 't5')}
INPUTS = [P12, *WS12.values(), *WT12.values(), WSS12, MPS, MPG, MPGD, POP, INV, *MPW.values(), MPB, *DXP.values(), *C2.values()]
BBN = {'bart': 'BART', 't5': 'T5Gemma', 't5_9b': 'T5Gemma 9B', 'gemma': 'Gemma'}
FAMN = dict(RRR16='RRR-16', SRRR='S-RRR', C1='C1', C3U4='C3-U4')
OBJN = {'WS-C1': 'C1', 'WS-C1U4': 'C1-U4', 'WS-TFcyc': 'TFcyc', 'WS-TFinv': 'TFinv', 'WS-PC1': 'PC1'}
N_WORLDS = 160
LABEL = 'tab:v12-all'
BOOT = []          # (entry name, value) for the interval panel, in order of appearance


def f2(x): return '--' if x is None else f'{x:.2f}'


def rng(v, f='{:.2f}'):
    v = [x for x in v if x is not None]
    if not v: return '--'
    lo, hi = f.format(min(v)), f.format(max(v)); return lo if lo == hi else f'{lo}--{hi}'


def boot_ci(p, n=N_WORLDS):
    k = round(p * n); b = np.random.default_rng(3101).binomial(n, k / n, 2000) / n
    return fmt_ci(float(np.quantile(b, .025)), float(np.quantile(b, .975)), nd=pdec(p))   # round 15 B47 (D1)


def note(name, p, n=N_WORLDS):
    """Registers a locked or descriptive proportion; entries strictly between 0 and 1 get a bootstrap interval in the last panel."""
    assert n == N_WORLDS, (name, n)
    if p is not None and 0 < round(p * n) < n: BOOT.append((name, p))
    return "--" if p is None else pnum(p)   # round 15 B47 (LEAD_ROUND15 D1)


def tex(s): return str(s).replace('_', '\\_').replace('&', '\\&').replace('%', '\\%')


def panel(title, text, head):
    nc = len(head)
    return [f'\\begin{{longtable}}{{{"l" * nc}}}', f'\\multicolumn{{{nc}}}{{l}}{{Table~\\ref{{{LABEL}}}, continued}} \\\\ \\toprule \\endhead', '\\bottomrule \\endfoot',
            f'\\multicolumn{{{nc}}}{{p{{0.95\\linewidth}}}}{{\\textbf{{{title}.}} {text}}} \\\\', '\\midrule', ' & '.join(head) + ' \\\\', '\\midrule'], nc


def end(): return ['\\end{longtable}']


def group(name, nc): return f'\\multicolumn{{{nc}}}{{l}}{{\\textit{{{name}}}}} \\\\'


def row(cells): return ' & '.join(str(c) for c in cells) + ' \\\\'


def trip(c, key, tag):
    return ' / '.join(note(f'{tag} {key} {p}', c[p][key], c[p]['worlds']) for p in ('plus', 'minus', 'alt'))


def ws(p):
    L, nc = panel('WS, warm starts (locked)', 'Each editor trained from the closed-form RRR-16 operator with the objective named, 3 seeds per (objective, backbone), all admitted; month, '
                  'fifth-round confirmation worlds, chains of $2N = 24$ steps. Entries are plus / minus / alternating. $D$: step-1 disagreement, mean of the two one-way paths. '
                  '$\\delta$: relative distance of the trained plus / minus operator from its start. In-plane$^*$: share of the step-1 write energy in the slot planes (world median). '
                  'Verdict per (objective, backbone) in the group line. $^*$: descriptive.',
                  ['editor', 'seed', '$R_1$', '$R_2$', '$\\Rk{2N}$', '$D$', '$\\delta$ (+ / $-$)$^*$', 'in-plane$^*$'])
    t = read(P12)['tests']
    for bb in ('bart', 't5'):
        w = read(WS12[bb]); r = w['rrr16']; c = r['chains']; tag = f'WS {BBN[bb]} RRR-16'
        L.append(group(f'{BBN[bb]}: untrained RRR-16 (the start)$^*$', nc))
        L.append(row(['RRR-16', '--', trip(c, 'R1', tag), trip(c, 'R2', tag), trip(c, 'R2N', tag), '--', '--', f2(r['wl']['slot_in_plane'])]))
        for obj in OBJN:
            for alpha in (1.0, .5):
                E = [(k, e) for k, e in w['editors'].items() if e['objective'] == obj and e['alpha'] == alpha]
                if not E: continue
                vd = t[f'WS/{obj}/{bb}']['verdict'] if alpha == 1.0 else 'descriptive'
                L.append(group(f'{BBN[bb]}: {OBJN[obj]}' + ('' if alpha == 1.0 else ' started from half the write ($\\alpha = 0.5$)$^*$') + f' -- {vd}', nc))
                for k, e in E:
                    c = e['chains']; tag = f'WS {BBN[bb]} {OBJN[obj]}{"" if alpha == 1.0 else " a0.5"} s{e["seed"][1:]}'
                    dfi = e['dist_from_init']
                    L.append(row([OBJN[obj], e['seed'][1:], trip(c, 'R1', tag), trip(c, 'R2', tag), trip(c, 'R2N', tag), f2(c['D']),
                                  f"{f2(dfi['plus']['delta'])} / {f2(dfi['minus']['delta'])}", f2(e['wl']['slot_in_plane'])]))
    return L + end()


def ws_screen():
    s = read(WSS12); L, nc = panel('WS latent screen (post hoc, descriptive)', 'The same chains simulated in latent space and read with the backbone\'s locked month vote readout; '
                                   'predicted $\\Rk{2N}$ = share of worlds read as the gold state at every step. Decoded / predicted $\\Rk{2N}$ per path; editors with $\\alpha = 1$. '
                                   'Not a locked test; run after the round (Appendix~\\ref{app:deviations}).',
                                   ['editor', 'seed', 'plus', 'minus', 'alt'])
    for bb, B in s['backbones'].items():
        L.append(group(BBN[bb], nc))
        for m, c in B.items():
            if c['alpha'] not in (None, 1.0): continue
            nm, sd = ('RRR-16$^*$', '--') if m == 'RRR16ref' else (OBJN[m.rsplit('_', 1)[0]], m.rsplit('_s', 1)[1])
            L.append(row([nm, sd] + [f"{note(f'WS screen {BBN[bb]} {m} {p} decoded', v['R2N_decoded'], v['worlds'])} / {note(f'WS screen {BBN[bb]} {m} {p} predicted', v['R2N_predicted'], v['worlds'])}"
                                     for p, v in c['paths'].items()]))
    sm = s['summary']
    L.append(f"\\multicolumn{{{nc}}}{{p{{0.95\\linewidth}}}}{{One-way plus and minus, $\\alpha = 1$, both backbones: {sm['decoded_fail']} of {sm['pairs_alpha1_oneway']} (editor, path) pairs fail when decoded; "
             f"the screen predicts {sm['fail_predicted_ok']} of these to compose, and all {sm['ok_predicted_ok']} of the {sm['decoded_ok']} composing pairs.}} \\\\")
    return L + end()


def mp_name(c):
    e = {'C3U4n': 'C3-U4', 'LoReFTC3U4': 'LoReFT C3-U4', 'n9_C3U4': 'C3-U4', 'u_C3U4': 'C3-U4', 'C3U4': 'C3-U4'}.get(c['editor'], tex(c['editor']))
    return f"{BBN[c['backbone']]} {c['domain']}, {e}"


def mp():
    t = read(P12)['tests']['MP/screen']; d = read(P12)['mp_descriptive']; sc = read(MPS)['cells']; gs, gd = read(MPG)['cells'], read(MPGD)['cells']
    L, nc = panel('MP, latent screen of the minus path (locked)', 'Locked population: unique state-supervised seed-cells with a decoded one-way minus chain, decoded plus $\\Rk{2N} \\geq 0.90$ and a vote '
                  'readout used in an earlier locked test (fixed before any prediction). Non-composing: decoded minus $\\Rk{2N} < 0.90$. Descriptive: every seed-cell with a readout.',
                  ['population', 'seed-cells', 'non-composing', 'of these predicted $< 0.90$', 'composing', 'of these predicted $\\geq 0.90$', 'verdict'])
    x = t['detail']; L.append(row(['locked', x['non_composing'] + x['composing'], x['non_composing'], x['noncomposing_predicted_below'], x['composing'], x['composing_predicted_above'], t['verdict']]))
    L.append(row(['all with a readout$^*$', d['non_composing'] + d['composing'], d['non_composing'], d['noncomposing_predicted_below'], d['composing'], d['composing_predicted_above'], d['verdict']]))
    L += end()
    L2, nc = panel('MP, the non-composing seed-cells of the locked population', 'Decoded and predicted one-way minus $\\Rk{2N}$ on the confirmation worlds of the round that trained the editor.',
                   ['seed-cell', 'round', 'seed', 'decoded', 'predicted', 'screen'])
    ORD = {f'v{i}': w for i, w in enumerate(('', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth')) if i}
    for k, v in sorted(t['cells'].items(), key=lambda kv: kv[1]['decoded']):
        if v['decoded'] >= .90: continue
        c = sc.get(k) or dict(backbone='gemma', domain='weekday', editor='C3U4', round='v9', seed=int(k.rsplit('s', 1)[1]))
        assert c.get('worlds', N_WORLDS) == N_WORLDS
        nm = mp_name(c)
        L2.append(row([nm, ORD[c['round']], c['seed'], note(f'MP {nm} s{c["seed"]} decoded', v['decoded']), note(f'MP {nm} s{c["seed"]} predicted', v['predicted']),
                       'caught' if v['predicted'] < .90 else 'missed']))
    return L, L2 + end()  # two longtables: main() gives each its own part, so each continuation steps the table counter back


FAMILY = [('one-step state target (C3 and variants)', ('C3', 'C3_l3', 'C3_l10', 'C3_rrrinit', 'P2C3', 'P2b', 'P2c'), ('C3n',)),
          ('unrolled state target (C3-U4 and variants)', ('C3U4', 'C3U4n', 'LoReFTC3U4', 'SC3U4', 'SC3U4nat', 'ORDC3U4'), ('CONS single-attribute',)),
          ('token-wise / attention unrolled (binding editors)', ('Att1U', 'Att2LU', 'TokU', 'Att1U8', 'Att2LU4', 'Att2LU8', 'ORU4', 'ORU8'), ()),
          ('binding editor, layer-2 ablation$^*$', (), ('Att2LU8-abl',)),
          ('decoded re-encoded target (DR, exploratory)$^*$', ('DR',), ())]


def family(e):
    for name, exact, pref in FAMILY:
        if e in exact or e.startswith(pref): return name
    raise KeyError(e)


def inventory():
    """Unique seed-cells of the inventory (duplicates of a checkpoint dropped), with the minus chains decoded in v12 (completion)."""
    add = {}
    for bb, f in MPW.items():
        for k, c in read(f)['cells'].items():
            v, s = k.split('/'); att = 'weekday' if v == 'wm-w' else 'month'
            add[f"{bb}/wm ({att} attribute)/CONS single-attribute C3U4 ({att} editor)/{s}"] = (c['plus']['R2N'], c['minus']['R2N'])
    for k, c in read(MPGD)['cells'].items(): add[f"gemma/weekday/C3U4/s{k.split('_s')[1]}"] = (None, c['minus_R2N'])
    for k, c in read(MPB)['cells'].items():
        dd, nm = k.split('/'); ed, s = nm.rsplit('_s', 1); add[f'bart/{dd}/{ed}/s{s}'] = (None, c['R30'])
    G = {}
    for r in read(INV)['rows']:
        if r.get('duplicate_of'): continue
        a = add.get(r['editor_id']); plus = r.get('R_plus_last') if r.get('R_plus_last') is not None else (a[0] if a else None)
        minus = r.get('R_minus_last') if r['minus_decoded'] else (a[1] if a else None)
        dom = r['domain'].split(' (')[0]
        g = G.setdefault((family(r['editor']), BBN.get(r['backbone'], r['backbone']), dom), dict(n=0, plus=0, fail=0, undec=0))
        g['n'] += 1
        if plus is not None and plus >= .90:
            g['plus'] += 1
            if minus is None: g['undec'] += 1
            elif minus < .90: g['fail'] += 1
    L, nc = panel('MP, inventory of the minus path by editor family (descriptive)', 'Every unique state-supervised seed-cell of all rounds (a checkpoint decoded again in a later round counted once), with the minus '
                  'chains that had not been decoded decoded in this round. Plus composing: decoded plus $R \\geq 0.90$ at the last step of its chain; minus failing: of these, decoded minus $R < 0.90$ '
                  '(the chain length of each round: $2N$ for cyclic domains). wm: the two-attribute sentences, each attribute on its own.',
                  ['family', 'backbone', 'domain', 'seed-cells', 'plus composing', 'minus failing'])
    last = None
    for (fam, bb, dom), g in sorted(G.items(), key=lambda kv: ([f[0] for f in FAMILY].index(kv[0][0]), kv[0][1], kv[0][2])):
        if fam != last: L.append(group(fam, nc)); last = fam
        assert not g['undec'], (fam, bb, dom)
        L.append(row(['', bb, tex(dom), g['n'], g['plus'], g['fail']]))
    tot = lambda k: sum(g[k] for g in G.values())
    L.append('\\midrule'); L.append(row(['all', '', '', tot('n'), tot('plus'), tot('fail')]))
    return L + end()


def dxp():
    t = read(P12)['tests']
    L, nc = panel('DXP, other readouts on the label-target cells (locked)', 'Per cell, $D_x$ is the mean over 3 seeds of the mean of the one-way plus and minus values, on the eleventh round\'s '
                  'confirmation worlds; a cell is flagged if $D_x \\geq 0.5$. Excl.: share of $D_{\\mathrm{re}}$ records whose decoded text has no single state-word token. '
                  'Values strictly between 0 and 1 have no interval (the per-world records were not kept). PC-only-U4$^*$: descriptive. '
                  f"Flagged among the 18 locked cells: probe {t['DXP/probe']['detail']['flagged']} ({t['DXP/probe']['verdict']}), equal {t['DXP/equal']['detail']['flagged']} ({t['DXP/equal']['verdict']}), "
                  f"re {t['DXP/re']['detail']['flagged']} ({t['DXP/re']['verdict']}).",
                  ['cell', '$D_{\\mathrm{probe}}$', '$D_{\\mathrm{equal}}$', '$D_{\\mathrm{re}}$', 'excl.'])
    for bb in ('bart', 't5'):
        last = None
        for k, c in read(DXP[bb])['cells'].items():
            b_, dom, br, beta = k.split('/')
            if (b_, dom) != last: L.append(group(f'{BBN[b_]} {dom}', nc)); last = (b_, dom)
            nm = {'PC1': 'PC1', 'PCU4': 'PC-U4', 'PConly': 'PC-only-U4$^*$'}[br] + ('' if beta == 'bNone' else f', $\\beta={float(beta[1:]):g}$')
            L.append(row([nm, f2(c['D_probe']), f2(c['D_equal']), f2(c['D_re']), f2(c['re_excluded'])]))
    return L + end()


def cons2():
    t = read(P12)['tests']
    L, nc = panel('CONS2, two attributes over 48 alternating steps (locked)', 'Eleventh-round two-attribute worlds, 24 steps per attribute; directions: both plus (pp), both minus (mm), plus on one '
                  'attribute and minus on the other (pm). $R_{48}$: decoded success at every step. Reader: a frozen downstream reader\'s accuracy on weekday / month at step 48. '
                  'Trained families: one entry per seed (53, 54, 55); verdicts per family as locked (at least 2 seeds).',
                  ['family', 'direction', '$R_{48}$', 'reader weekday', 'reader month', 'decoding', 'reading'])
    for bb in ('bart', 't5'):
        c2 = read(C2[bb]); L.append(group(BBN[bb], nc))
        for fam in ('RRR16', 'SRRR', 'C3U4', 'C1'):
            for dr in ('pp', 'mm', 'pm'):
                cs = [(k.split('/')[1], c) for k, c in c2['cells'].items() if k.split('/')[0] == fam and k.endswith('/' + dr)]
                for s, c in cs: assert c['n'] == N_WORLDS
                lab = lambda s: f'CONS2 {BBN[bb]} {FAMN[fam]} {dr}' + ('' if s == 'closed' else f' s{s[1:]}')
                R = ', '.join(note(lab(s) + ' R48', c['R_het'][-1]) for s, c in cs)
                rw = ', '.join(note(lab(s) + ' reader weekday', c['reader'][-1]['weekday']) for s, c in cs)
                rm = ', '.join(note(lab(s) + ' reader month', c['reader'][-1]['month']) for s, c in cs)
                tt = t[f'CONS2/{bb}/{fam}/{dr}/decode'], t[f'CONS2/{bb}/{fam}/{dr}/read']
                L.append(row([FAMN[fam], dr, R, rw, rm, tt[0]['verdict'], tt[1]['verdict']]))
    return L + end()


def intervals():
    K = 3                                   # entries per row
    L, nc = panel('World-cluster bootstrap 95\\% intervals', 'Every entry above strictly between 0 and 1, in order of appearance (value and 95\\% interval; 2000 resamples of the 160 worlds, seed 3101).',
                  ['entry', 'value [95\\% interval]'] * K)
    L[0] = '\\begin{longtable}{' + 'p{0.16\\linewidth}l' * K + '}'          # entry names wrap
    cells = [[tex(name), f'{pnum(p)} {boot_ci(p)}'] for name, p in BOOT]
    for i in range(0, len(cells), K):
        chunk = cells[i:i + K]; chunk += [['', '']] * (K - len(chunk)); L.append(row([x for c in chunk for x in c]))
    return L + end()


def main():
    require_slurm()
    cp0 = fmt_ci(0.0, float(_beta.ppf(.975, 1, N_WORLDS)), 0.0, cp=True); cp1 = fmt_ci(float(_beta.ppf(.025, N_WORLDS, 1)), 1.0, 1.0, cp=True)
    cap = ('Every cell of the twelfth round (locked results; descriptive entries and the post hoc screen marked $^*$), in panels. Every proportion is a share of $n = 160$ distinct '
           f'worlds of one seed and one path: an entry of 0 has the Clopper--Pearson 95\\% interval {cp0} and an entry of 1 the interval {cp1}; entries strictly between 0 and 1 '
           'have world-cluster bootstrap intervals in the last panel.')
    parts = [ws(read(P12)), ws_screen(), *mp(), inventory(), dxp(), cons2()]
    parts.append(intervals())
    first = parts[0]; first[1:1] = [f'\\caption{{{cap}}}\\label{{{LABEL}}} \\\\', '\\toprule \\endfirsthead']
    L = ['% generated by paper/scripts/v12_tables.py; do not edit', '{\\scriptsize\\setlength{\\tabcolsep}{2pt}']
    for i, part in enumerate(parts): L += (['\\addtocounter{table}{-1}'] if i else []) + part
    L += ['}']
    nlt, nback = sum(x.startswith('\\begin{longtable}') for x in L), L.count('\\addtocounter{table}{-1}')
    assert nlt == nback + 1, f'v12.tex: {nlt} longtables but {nback} table-counter step-backs (every continuation must step back once)'
    (PAPER / 'generated/tables/v12.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['v12_tables'] = dict(script='paper/scripts/v12_tables.py', inputs={f: sha(f) for f in INPUTS}); m.write_text(json.dumps(man, indent=1))
    print('v12 table rows', sum(1 for x in L if x.endswith('\\\\')), 'bootstrap entries', len(BOOT), flush=True)


if __name__ == '__main__':
    main()
