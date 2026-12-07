"""Round 14 (LEAD_ROUND13 B45): generated/tables/v13.tex, the thirteenth round (experiments/composability_mechanisms_v12) from its locked
results, in panels with one caption and \\label{tab:v13-all} (the panels are one table, as v12.tex):
1. WS13: every warm-started editor (WSC, WSP, WSD; 24), the untrained RRR-16 reference and WSC-ref (the stored fifth-round chains of the
   C3-U4 editors of Table 1, descriptive): R_1 and R_2N of the plus / minus / alternating chains, D, distance from the start, in-plane share;
2. WSS: decoded and predicted R_2N of every (editor, one-way path), with the locked verdict;
3. LC: units per (family, backbone, domain, path), units holding (R_4N >= 0.90), and the median first-failure step of the failing units
   (in units of N; range over the units);
4. ALT (descriptive): seed-cells per (training regime, backbone, domain), failing (alternating R_2N < 0.90) and the minimum;
5. world-cluster bootstrap intervals of every entry strictly between 0 and 1 (2000 resamples of the n worlds, seed 3101; with one
   indicator per world this is Binomial(n, p) / n, as v12_tables.py). Entries of exactly 0 or 1 have the Clopper-Pearson interval over
   the n worlds (stated once in the caption for n = 160; the ALT and LC minima on other n are listed with their n).
Training regime (as derived_v13.py): unrolled = a C3-U4 family name, else one-step. Records the inputs in generated/tables/manifest.json."""
import re
import numpy as np
from scipy.stats import beta as _beta
from common import *

E13 = 'experiments/composability_mechanisms_v12/results'
P13 = f'{E13}/predictions.json'
WS13 = {bb: f'{E13}/ws13_{bb}.json' for bb in ('bart', 't5')}
LC13 = {bb: f'{E13}/lc_{bb}.json' for bb in ('bart', 't5')}
ALT13 = {bb: f'{E13}/alt_{bb}.json' for bb in ('bart', 't5')}
WSS13, REF13 = f'{E13}/wss.json', f'{E13}/wscref.json'
INPUTS = [P13, *WS13.values(), *LC13.values(), *ALT13.values(), WSS13, REF13]
BBN = {'bart': 'BART', 't5': 'T5Gemma'}
OBJN = {'WS-C3U4': 'C3-U4', 'WS-PCU4': 'PC-U4', 'WS-C1': 'C1'}
UNITS = (('WSC', 'WS-C3U4', 'month'), ('WSP', 'WS-PCU4', 'month'), ('WSD', 'WS-C1', 'weekday'), ('WSD', 'WS-C3U4', 'weekday'))
FAMN = {'closed-form RRR-16': 'base operator (closed form; RRR-32 on T5Gemma hour)',   # round 17 B53 (PLAN v14 section 6 item 3)
        'closed-form S-RRR (N-1)': 'S-RRR, rank $N-1$ (closed form)'}
PATHS = ('plus', 'minus', 'alt')
N_WORLDS = 160
LABEL = 'tab:v13-all'
BOOT = []


def f2(x): return '--' if x is None else f'{x:.2f}'


def tex(s): return str(s).replace('_', '\\_').replace('&', '\\&').replace('%', '\\%')


def regime(name): return 'unrolled' if re.search(r'c3u4', name.lower()) else 'one-step'


def boot_ci(p, n):
    k = round(p * n); b = np.random.default_rng(3101).binomial(n, k / n, 2000) / n
    return fmt_ci(float(np.quantile(b, .025)), float(np.quantile(b, .975)), nd=pdec(p))   # round 15 B47 (D1)


def note(name, p, n=N_WORLDS):
    """A proportion of n distinct worlds; entries strictly between 0 and 1 get a bootstrap interval in the last panel, 0 and 1 on n != 160 too."""
    if p is not None and (0 < round(p * n) < n or n != N_WORLDS): BOOT.append((name, p, n))
    return "--" if p is None else pnum(p)   # round 15 B47 (LEAD_ROUND15 D1)


def panel(title, text, head):
    nc = len(head)
    return [f'\\begin{{longtable}}{{{"l" * nc}}}', f'\\multicolumn{{{nc}}}{{l}}{{Table~\\ref{{{LABEL}}}, continued}} \\\\ \\toprule \\endhead', '\\bottomrule \\endfoot',
            f'\\multicolumn{{{nc}}}{{p{{0.95\\linewidth}}}}{{\\textbf{{{title}.}} {text}}} \\\\', '\\midrule', ' & '.join(head) + ' \\\\', '\\midrule'], nc


def end(): return ['\\end{longtable}']


def group(name, nc): return f'\\multicolumn{{{nc}}}{{l}}{{\\textit{{{name}}}}} \\\\'


def row(cells): return ' & '.join(str(c) for c in cells) + ' \\\\'


def trip(c, key, tag):
    for p in PATHS: assert c[p]['worlds'] == N_WORLDS, (tag, p)
    return ' / '.join(note(f'{tag} {p} {key}', c[p][key]) for p in PATHS)


def ws():
    t = read(P13)['tests']
    L, nc = panel('WS13, warm starts (locked)', 'Each editor trained from the factored RRR-16 operator of its domain with the objective named (C3-U4 and C1 with their original recipes, PC-U4 with $\\beta = 1$), '
                  'seeds 59--61, all admitted; fifth-round confirmation worlds, $2N = 24$ steps (month) or 14 (weekday). Entries are plus / minus / alternating. $D$: step-1 disagreement, mean of the '
                  'two one-way paths. $\\delta$: relative distance of the trained plus / minus operator from its start. In-plane: share of the step-1 write energy in the slot planes (world median). '
                  'Verdict per (objective, domain, backbone) in the group line. RRR-16: the untrained start$^*$. WSC-ref$^*$: the C3-U4 editors of Table~\\ref{tab:table1}, trained from the '
                  'identity, on the same worlds (their stored fifth-round chains; only $\\Rk{2N}$ was kept). $^*$: descriptive.',
                  ['editor', 'seed', '$R_1$', '$\\Rk{2N}$', '$D$', '$\\delta$ (+ / $-$)', 'in-plane'])
    ref = read(REF13)
    for bb in ('bart', 't5'):
        w = read(WS13[bb])
        for d in ('month', 'weekday'):
            r = w['rrr16'][d]; c = r['chains']; tag = f'WS13 {BBN[bb]} {d} RRR-16'
            L.append(group(f'{BBN[bb]} {d}: untrained RRR-16$^*$', nc))
            L.append(row(['RRR-16', '--', trip(c, 'R1', tag), trip(c, 'R2N', tag), '--', '--', f2(r['wl']['slot_in_plane'])]))
            if d == 'month':
                E = [(k, e) for k, e in ref['editors'].items() if k.startswith(bb + '/')]
                L.append(group(f'{BBN[bb]} month: WSC-ref, C3-U4 from the identity$^*$', nc))
                for k, e in E:
                    for p in PATHS: assert e[p]['n'] == N_WORLDS
                    s = k.rsplit('_s', 1)[1]
                    L.append(row(['C3-U4', s, '--', ' / '.join(note(f'WSC-ref {BBN[bb]} s{s} {p} R2N', e[p]['R2N']) for p in PATHS), '--', '--', '--']))
            for u, obj, dd in UNITS:
                if dd != d: continue
                vd = t[f'WS/{u}/{obj}/{d}/{bb}']['verdict']
                L.append(group(f'{BBN[bb]} {d}: {OBJN[obj]} ({u}) -- {vd}', nc))
                for k, e in w['editors'].items():
                    if e['objective'] != obj or e['domain'] != d: continue
                    assert e['admitted']; c = e['chains']; tag = f'WS13 {BBN[bb]} {d} {OBJN[obj]} s{e["seed"]}'; dfi = e['dist_from_init']
                    L.append(row([OBJN[obj], e['seed'], trip(c, 'R1', tag), trip(c, 'R2N', tag), f2(c['D']),
                                  f"{f2(dfi['plus']['delta'])} / {f2(dfi['minus']['delta'])}", f2(e['wl']['slot_in_plane'])]))
    return L + end()


def wss():
    s = read(WSS13); te = read(P13)['tests']['WSS']; x = te['detail']
    L, nc = panel('WSS, latent screen of the warm starts (locked)', 'The one-way chains of every admitted warm-started editor simulated in latent space and read with the locked vote '
                  'readout of the backbone and domain; predicted $\\Rk{2N}$ = share of worlds read as the gold state at every step. Decoded / predicted $\\Rk{2N}$; the test counts the '
                  '(editor, path) pairs that fail when decoded ($< 0.90$).',
                  ['editor', 'domain', 'seed', 'plus', 'minus'])
    for bb, B in s['backbones'].items():
        L.append(group(BBN[bb], nc))
        for m, c in B.items():
            assert c['paths']['plus']['worlds'] == N_WORLDS
            sd = m.rsplit('_s', 1)[1]
            nm = f"WSS {BBN[bb]} {OBJN[c['objective']]} {c['domain']} s{sd}"
            L.append(row([OBJN[c['objective']], c['domain'], sd] + [f"{note(f'{nm} {p} decoded', c['paths'][p]['R2N_decoded'])} / {note(f'{nm} {p} predicted', c['paths'][p]['R2N_predicted'])}"
                                                             for p in ('plus', 'minus')]))
    L.append(f"\\multicolumn{{{nc}}}{{p{{0.95\\linewidth}}}}{{{x['failing']} pairs fail when decoded; the screen predicts {x['failing_predicted_fail']} of them to fail and "
             f"{x['failing_predicted_ok']} to compose; it predicts all {x['composing_predicted_ok']} of the {x['composing']} composing pairs to compose. Verdict: {te['verdict']}.}} \\\\")
    return L + end()


def lc():
    t = read(P13)['tests']['LC']; G = {}
    for bb in ('bart', 't5'):
        for k, u in read(LC13[bb])['units'].items():
            fam = FAMN.get(u['family']) or f"state target, {regime(k)}"
            g = G.setdefault((fam, BBN[bb], u['domain'], u['path']), dict(n=0, hold=0, ff=[]))
            g['n'] += 1; g['hold'] += u['R_T'] >= .90
            if u['R_T'] < .90 and u['first_fail_steps']:
                s = sorted(u['first_fail_steps']); N = u['steps'] // 4
                g['ff'].append((s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2) / N)
    L, nc = panel('LC, chains of four cycles (locked)', 'Every one-way unit that composed over $2N$ steps (stored decoded $\\Rk{2N} \\geq 0.90$): state-supervised seed-cells of the minus-path inventory '
                  '(BART-base and T5Gemma; unrolled = C3-U4 family, one-step = C3 family) and the closed-form operators, on their original confirmation worlds. Holding: $R_{4N} \\geq 0.90$. '
                  'First failure: median first-failure step of each failing unit, over $N$ (range over the failing units).',
                  ['family', 'backbone', 'domain', 'path', 'units', 'holding', 'first failure ($\\times N$)'])
    order = ['state target, one-step', 'state target, unrolled', FAMN['closed-form RRR-16'], FAMN['closed-form S-RRR (N-1)']]
    last = None
    for (fam, bb, dom, path), g in sorted(G.items(), key=lambda kv: (order.index(kv[0][0]), kv[0][1], kv[0][2], kv[0][3])):
        if fam != last: L.append(group(fam, nc)); last = fam
        ff = '--' if not g['ff'] else (f"{min(g['ff']):.1f}" if f"{min(g['ff']):.1f}" == f"{max(g['ff']):.1f}" else f"{min(g['ff']):.1f}--{max(g['ff']):.1f}")
        L.append(row(['', bb, tex(dom), path, g['n'], g['hold'], ff]))
    L.append('\\midrule'); L.append(row(['all', '', '', '', t['units'], t['units_R4N_ge_090'], '']))
    L.append(f"\\multicolumn{{{nc}}}{{p{{0.95\\linewidth}}}}{{{t['units_R4N_ge_090']} of {t['units']} units hold; verdict: {t['verdict']} (H-2N-holds needs 90\\%, H-2N-fails below 70\\%).}} \\\\")
    return L + end()


def alt():
    G = {}
    for bb in ('bart', 't5'):
        for k, c in read(ALT13[bb])['cells'].items():
            g = G.setdefault((regime(c['family_tag']), BBN[bb], c['domain']), dict(n=0, fail=0, vals=[]))
            g['n'] += 1; g['fail'] += c['R2N_alt'] < .90; g['vals'].append((c['R2N_alt'], c['n'], k))
    L, nc = panel('ALT, alternating chains of the state-supervised editors (descriptive)', 'The seed-cells of the state-supervised LC units, alternating chain (plus first) of $2N$ steps on the '
                  'original confirmation worlds; stored chains reused where they cover the same worlds and steps, the rest decoded. Failing: $\\Rk{2N} < 0.90$.',
                  ['training', 'backbone', 'domain', 'seed-cells', 'failing', 'minimum'])
    last = None
    for (rg, bb, dom), g in sorted(G.items(), key=lambda kv: (kv[0][0] != 'one-step', kv[0][1], kv[0][2])):
        if rg != last: L.append(group(rg, nc)); last = rg
        v, n, k = min(g['vals'])
        L.append(row(['', bb, tex(dom), g['n'], g['fail'], note(f'ALT {rg} {bb} {dom} min', v, n)]))
    L.append('\\midrule'); L.append(row(['all', '', '', sum(g['n'] for g in G.values()), sum(g['fail'] for g in G.values()), '']))
    return L + end()


def intervals():
    K = 3
    L, nc = panel('World-cluster bootstrap 95\\% intervals', 'Every entry above strictly between 0 and 1, in order of appearance (value [95\\% interval]; 2000 resamples of the $n$ worlds, '
                  'seed 3101; $n = 160$ unless stated). Entries of 0 or 1 on $n \\neq 160$ worlds: Clopper--Pearson.', ['entry', 'value [95\\% interval]'] * K)
    L[0] = '\\begin{longtable}{' + 'p{0.16\\linewidth}l' * K + '}'
    def ci(p, n):
        k = round(p * n)
        if 0 < k < n: return boot_ci(p, n)
        return fmt_ci(0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k)), p, cp=True)
    cells = [[tex(name) + ('' if n == N_WORLDS else f' ($n={n}$)'), f'{pnum(p)} {ci(p, n)}'] for name, p, n in BOOT]
    for i in range(0, len(cells), K):
        chunk = cells[i:i + K]; chunk += [['', '']] * (K - len(chunk)); L.append(row([x for c in chunk for x in c]))
    return L + end()


def main():
    require_slurm()
    cp0 = fmt_ci(0.0, float(_beta.ppf(.975, 1, N_WORLDS)), 0.0, cp=True); cp1 = fmt_ci(float(_beta.ppf(.025, N_WORLDS, 1)), 1.0, 1.0, cp=True)
    cap = ('The thirteenth round (locked results; descriptive entries marked $^*$ or named so), in panels. Unless stated, every proportion is a share of $n = 160$ distinct worlds of one '
           f'seed and one path: an entry of 0 has the Clopper--Pearson 95\\% interval {cp0} and an entry of 1 the interval {cp1}; entries strictly between 0 and 1 have world-cluster '
           'bootstrap intervals in the last panel.')
    parts = [ws(), wss(), lc(), alt()]
    parts.append(intervals())
    first = parts[0]; first[1:1] = [f'\\caption{{{cap}}}\\label{{{LABEL}}} \\\\', '\\toprule \\endfirsthead']
    L = ['% generated by paper/scripts/v13_tables.py; do not edit', '{\\scriptsize\\setlength{\\tabcolsep}{2pt}']
    for i, part in enumerate(parts): L += (['\\addtocounter{table}{-1}'] if i else []) + part
    L += ['}']
    (PAPER / 'generated/tables/v13.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['v13_tables'] = dict(script='paper/scripts/v13_tables.py', inputs={f: sha(f) for f in INPUTS}); m.write_text(json.dumps(man, indent=1))
    print('v13 table rows', sum(1 for x in L if x.endswith('\\\\')), 'bootstrap entries', len(BOOT), flush=True)


if __name__ == '__main__':
    main()
