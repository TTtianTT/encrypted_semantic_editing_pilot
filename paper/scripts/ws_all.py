"""Round 15 (LEAD_ROUND14 B48; round 19 B54 added the fourteenth round's WL2-ws editors and, for comparison, WL2-id from the identity,
with CE monitored only and L_2 from prelock14_summary.json): generated/tables/ws_all.tex, \\label{tab:ws-all}: every warm-started editor of the twelfth round
(experiments/composability_mechanisms_v11: C1, C1-U4, TFcyc, TFinv, PC1 on month, seeds 56-58, and C1 started from half the write,
alpha = 0.5) and of the thirteenth round (experiments/composability_mechanisms_v12: C3-U4 and PC-U4 on month, C1 and C3-U4 on weekday,
seeds 59-61), one row per editor, in two panels of one table:
(a) outcomes: relative distance of the trained plus / minus operator from its start, share of the step-1 write energy in the slot
    planes (world median), R_1 (plus / minus), R_2N (plus / minus / alternating), D (mean of the two one-way paths);
(b) training losses: mean of the first and of the last k = 50 updates of each term the objective contains (CE, L2 to the target state,
    probe cross-entropy, constraint); a term the objective does not contain is '--'; the twelfth round recorded only the CE term of its
    objectives (its probe and constraint terms: 'n.r.').
Values only: their intervals are in tab:v12-all and tab:v13-all (same records). Every R is over 160 confirmation worlds (asserted).
Sources: ws_{bart,t5}.json and ws_train_{bart,t5}.json (v12), ws13_{bart,t5}.json and ws13_train/*.json (v13).
Records the inputs in generated/tables/manifest.json."""
import glob
from common import *

E12 = 'experiments/composability_mechanisms_v11/results'
E13 = 'experiments/composability_mechanisms_v12/results'
WS12 = {bb: f'{E12}/ws_{bb}.json' for bb in ('bart', 't5')}
WT12 = {bb: f'{E12}/ws_train_{bb}.json' for bb in ('bart', 't5')}
WS13 = {bb: f'{E13}/ws13_{bb}.json' for bb in ('bart', 't5')}
WT13 = sorted(str(Path(p).relative_to(REPO)) for p in glob.glob(str(REPO / E13 / 'ws13_train' / '*.json')))
E14 = 'experiments/composability_mechanisms_v13/results'
WL14 = {bb: f'{E14}/wl2_{bb}.json' for bb in ('bart', 't5')}
SUM14 = f'{E14}/prelock14_summary.json'
INPUTS = [*WS12.values(), *WT12.values(), *WS13.values(), *WT13, *WL14.values(), SUM14]
BBN = {'bart': 'BART', 't5': 'T5Gemma'}
OBJN = {'WS-C1': 'C1', 'WS-C1U4': 'C1-U4', 'WS-TFcyc': 'TFcyc', 'WS-TFinv': 'TFinv', 'WS-PC1': 'PC1', 'WS-C3U4': 'C3-U4', 'WS-PCU4': 'PC-U4', 'WL2-ws': 'WL2-ws', 'WL2-id': 'WL2-id'}
TERMS = {'WS-C1': ('ce',), 'WS-C1U4': ('ce',), 'WS-TFcyc': ('ce', 'cons'), 'WS-TFinv': ('ce', 'cons'), 'WS-PC1': ('ce', 'probe'),
         'WS-C3U4': ('ce', 'l2'), 'WS-PCU4': ('ce', 'probe'), 'WL2-ws': ('ce', 'l2'), 'WL2-id': ('ce', 'l2')}
LABEL = 'tab:ws-all'
N_WORLDS = 160


def f2(x): return '--' if x is None else f'{x:.2f}'


def sci(x):
    if x is None: return 'n.r.'
    if x == 0: return '0'
    m, e = f'{x:.1e}'.split('e'); return f'${m}{{\\times}}10^{{{int(e)}}}$'


def panel(title, text, head):
    nc = len(head)
    return [f'\\begin{{longtable}}{{{"l" * nc}}}', f'\\multicolumn{{{nc}}}{{l}}{{Table~\\ref{{{LABEL}}}, continued}} \\\\ \\toprule \\endhead', '\\bottomrule \\endfoot',
            f'\\multicolumn{{{nc}}}{{p{{0.95\\linewidth}}}}{{\\textbf{{{title}.}} {text}}} \\\\', '\\midrule', ' & '.join(head) + ' \\\\', '\\midrule'], nc


def row(cells): return ' & '.join(str(c) for c in cells) + ' \\\\'


def editors():
    """(round, backbone, objective, domain, seed label, outcome record, training-term dict) in table order."""
    out = []
    for bb in ('bart', 't5'):
        w, tr = read(WS12[bb])['editors'], read(WT12[bb])
        for obj in ('WS-C1', 'WS-C1U4', 'WS-TFcyc', 'WS-TFinv', 'WS-PC1'):
            for alpha in (1.0, .5):
                for k, e in w.items():
                    if e['objective'] != obj or e['alpha'] != alpha: continue
                    s = int(str(e['seed']).lstrip('s')); t = tr[f'{obj}/s{s}' + ('' if alpha == 1.0 else '/a0.5')]
                    assert t['objective'] == obj and t['alpha'] == alpha
                    terms = dict(ce=t['train_ce'], l2=None, probe=None, cons=None)
                    out.append(('twelfth', bb, obj, 'month', f'{s}', f'{alpha:g}', e, terms))
    for bb in ('bart', 't5'):
        w = read(WS13[bb])['editors']
        for obj, dom in (('WS-C3U4', 'month'), ('WS-PCU4', 'month'), ('WS-C1', 'weekday'), ('WS-C3U4', 'weekday')):
            for k, e in w.items():
                if e['objective'] != obj or e['domain'] != dom: continue
                s = int(str(e['seed']).lstrip('s')); t = read(f'{E13}/ws13_train/{bb}_{obj}_{dom}_s{s}.json')
                assert t['objective'] == obj and t['domain'] == dom and t['seed'] == s
                tt = t['train_terms']; terms = dict(ce=tt['ce'], l2=tt['l2'], probe=tt['probe'], cons=None)
                out.append(('thirteenth', bb, obj, dom, f'{s}', '1', e, terms))
    for bb in ('bart', 't5'):                                   # round 19 B54 (LEAD_ROUND18 4.5): the fourteenth round's WL2 editors
        w, sm = read(WL14[bb])['editors'], read(SUM14)
        for obj in ('WL2-ws', 'WL2-id'):
            for k, e in w.items():
                if not k.startswith(obj + '_'): continue
                s = int(e['seed']); t = sm[k]['terms']          # recomputed per update step (v14 DEVIATIONS 2)
                assert sm[k]['seed'] == s and sm[k]['backbone'] == bb
                out.append(('fourteenth', bb, obj, 'month', f'{s}', '1' if obj == 'WL2-ws' else 'identity', e, dict(ce='monitored', l2=t['l2'], probe=None, cons=None)))
    return out


def main():
    require_slurm()
    E = editors()
    # Round 19 B54 (LEAD_ROUND18 section 4 item 5): the caption is the lead's text, verbatim.
    cap = ('All warm-started editors of the twelfth to fourteenth rounds and, for comparison, the fourteenth round\'s WL2 editors trained from the identity '
           '(WL2-id), one row per editor and seed. $\\alpha$: the starting update is $\\alpha$ times that of RRR-16. (a) Relative distance from the start on '
           'the plus and minus editors, share of the step-1 write in the slot\'s planes, $R_1$, one-way and alternating $\\Rk{2N}$, and $D$. (b) Training loss '
           'per term, mean over the first and the last 50 updates; n.r.: not recorded (the twelfth round logged only the cross-entropy term); WL2 trains on '
           '$L_2$ alone and only monitors the cross-entropy.')
    A, nc = panel('(a) Outcomes', '$\\delta$: plus / minus (--: WL2-id starts from the identity, a zero update, so a relative distance is not defined). '
                  '$R_1$: plus / minus. $\\Rk{2N}$: plus / minus / alternating. $D$: mean of the two one-way paths.',
                  ['round', 'objective', 'backbone', 'domain', 'seed', '$\\alpha$', '$\\delta$ (+ / $-$)', 'in-plane', '$R_1$', '$\\Rk{2N}$', '$D$'])
    A[1:1] = [f'\\caption{{{cap}}}\\label{{{LABEL}}} \\\\', '\\toprule \\endfirsthead']
    B, nb = panel('(b) Training losses', 'CE: cross-entropy of the decoded target; $L_2$: distance to the target state (C3-U4, WL2); probe: probe cross-entropy (PC); '
                  'constraint: closure or inverse term (TF). --: not part of the objective; monitored: computed without gradient, not part of the objective (WL2).',
                  ['round', 'objective', 'backbone', 'domain', 'seed', '$\\alpha$', 'CE first', 'CE last', '$L_2$ first', '$L_2$ last', 'probe first', 'probe last', 'constraint first', 'constraint last'])
    last = None
    for rnd, bb, obj, dom, s, alpha, e, terms in E:
        c = e['chains']
        for p in ('plus', 'minus', 'alt'): assert c[p]['worlds'] == N_WORLDS, (rnd, bb, obj, s, p)
        if (rnd, bb) != last and last is not None: A.append('\\addlinespace'); B.append('\\addlinespace')
        last = (rnd, bb); dfi = e['dist_from_init']; idc = [rnd, OBJN[obj], BBN[bb], dom, s, alpha]
        dl = '--' if obj == 'WL2-id' else f"{f2(dfi['plus']['delta'])} / {f2(dfi['minus']['delta'])}"
        A.append(row(idc + [dl, f2(e['wl']['slot_in_plane']),     # proportions: pnum (round 15 D1)
                            f"{pnum(c['plus']['R1'])} / {pnum(c['minus']['R1'])}", ' / '.join(pnum(c[p]['R2N']) for p in ('plus', 'minus', 'alt')), pnum(c['D'])]))
        def tc(term):
            if term not in TERMS[obj]: return ['--', '--']
            x = terms[term]
            if x is None: return ['n.r.', 'n.r.']
            if x == 'monitored': return ['monitored', 'monitored']
            return [sci(x['first_k']), sci(x['last_k'])]
        B.append(row(idc + tc('ce') + tc('l2') + tc('probe') + tc('cons')))
    L = ['% generated by paper/scripts/ws_all.py; do not edit', '{\\scriptsize\\setlength{\\tabcolsep}{2pt}'] + A + ['\\end{longtable}', '\\addtocounter{table}{-1}'] + B + ['\\end{longtable}', '}']
    (PAPER / 'generated/tables/ws_all.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['ws_all'] = dict(script='paper/scripts/ws_all.py', inputs={f: sha(f) for f in INPUTS}); m.write_text(json.dumps(man, indent=1))
    print('ws_all editors', len(E), 'by round', {r: sum(1 for x in E if x[0] == r) for r in ('twelfth', 'thirteenth', 'fourteenth')}, flush=True)


if __name__ == '__main__':
    main()
