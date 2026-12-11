"""v10 tables (CPU; INTEGRATION_v10 section 4): generated/tables/instr_compact.tex and instr_full.tex (evidence of instruction writes), rank.tex (RK),
readout.tex (PB) and removed.tex (DR); round 9 (LEAD_ROUND9 B26, B27): Table 2 keeps C1, CV-best, LoReFT-C1, TFcyc, TFinv; the other
editors go to instr_more.tex; boundary Clopper-Pearson intervals over the distinct worlds; from the merged locked results only. Records the inputs (SHA256) in generated/tables/manifest.json.
Round 16 (B52): instr_compact.tex (compact Table 2) and instr_full.tex (appendix: the five, then the others). Round 17 (B53): instr.tex and
instr_more.tex are no longer written (the text uses the two files above; the row lists out[True] / out[False] below are the old tables' bodies)."""
from scipy.stats import beta as _beta
from common import *


def cp(k, n):
    return (0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k)))

D9, D10 = 'experiments/composability_mechanisms_v8', 'experiments/composability_mechanisms_v9'
P9, P10 = f'{D9}/results/predictions.json', f'{D10}/results/predictions.json'
PB10, DR10 = f'{D10}/results/pb_analysis.json', f'{D10}/results/dr.json'
ST3 = f'{D10}/results/st3.json'             # round 7 (B7): pooled values, n and intervals of Table 2
BBN = {'bart': 'BART', 't5': 'T5Gemma'}
DOM = ('weekday', 'month')


def rng(v, f='{:.2f}'):
    v = [x for x in v if x is not None]
    if not v: return '--'
    lo, hi = f.format(min(v)), f.format(max(v)); return lo if lo == hi else f'{lo}--{hi}'


def instr():
    """Round 7 (LEAD_ROUND7 B7): per (editor, backbone) the pooled value over all (world, seed, cell, path) records with its 95% interval
    (st3.py: world-cluster bootstrap; Clopper-Pearson, marked with a dagger, when the pooled value is exactly 0 or 1) and, in parentheses,
    the range over the per-(seed, cell, path) rates when it is not a single value; n = records of R_1 (D counts parsable worlds only).
    Before: the range over cells and seeds of per-seed values. v9 editors (C1 = v9 S new seeds; LoReFT-C1 = B2; full-rank,
    MLP = B3): plus path only (v9 recorded one-way chains on the plus path). v10 editors: both one-way paths (plus, minus). TF rows use
    admitted seeds only. ORD-C1 chains have 6 steps (R_6 in the R_2N column)."""
    p9, p10 = read(P9)['B'], read(P10); rows = []
    def v9(bb, get):
        recs = [x for d in DOM if d in p9[bb] for x in get(p9[bb][d])]; return recs, len({d for d in DOM if d in p9[bb] and get(p9[bb][d])})
    def v10(unit, bb, pick):
        recs, cells = [], set()
        for k, v in p10[unit].items():
            if not k.startswith(bb + '/') or not pick(k): continue
            for s, x in v['seeds'].items():
                if unit == 'TF' and not x['admitted']: continue
                cells.add(k); recs += [dict(R1=x['paths'][p]['R1'], R2=x['paths'][p]['R2'], R2N=x['R2N'] if p == 'plus' else x.get('R2N_minus', x.get('R2N')), D=x['paths'][p]['D'], seed=(k, s)) for p in ('plus', 'minus')]
        return recs, len(cells)
    def ordc1(bb):
        x = p10['ORD'][bb]['ORDC1']['seeds']; recs = []
        for s, r in x.items(): recs += [dict(R1=r['paths'][p]['R1'], R2=r['paths'][p]['R2'], R2N=r[f'R6_{p}'], D=r['paths'][p]['D'], seed=s) for p in ('plus', 'minus')]
        return recs, 1
    spec = [('C1 (one-step CE)', lambda bb: v9(bb, lambda c: list(c.get('S', {}).get('C1', {}).get('seeds', {}).values()))),
            ('CV, constant vector (C1 setting)', lambda bb: v10('CV', bb, lambda k: not k.endswith('CVst'))),
            ('CV-best, constant vector (lr chosen on dev)', lambda bb: v10('CVbest', bb, lambda k: True)),
            ('LoReFT-C1', lambda bb: v9(bb, lambda c: list(c['B2']['LoReFTC1']['seeds'].values()))),
            ('Full-rank linear, one-step CE', lambda bb: v9(bb, lambda c: list(c['B3']['seeds']['FullC1'].values()))),
            ('MLP, one-step CE', lambda bb: v9(bb, lambda c: list(c['B3']['seeds']['MLPC1'].values()))),
            ('TFcyc (closure, no target)', lambda bb: v10('TF', bb, lambda k: k.endswith('/TFcyc'))),
            ('TFinv (inverse, no target)', lambda bb: v10('TF', bb, lambda k: k.endswith('/TFinv'))),
            ('TFcycU (unrolled closure)', lambda bb: v10('TF', bb, lambda k: k.endswith('/TFcycU'))),
            ('ORD-C1 (non-cyclic ordinal)', ordc1)]
    st3 = read(ST3)['rows']; KEY = {'C1 (one-step CE)': 'C1', 'CV, constant vector (C1 setting)': 'CV', 'CV-best, constant vector (lr chosen on dev)': 'CVbest',
                                    'LoReFT-C1': 'LoReFTC1', 'Full-rank linear, one-step CE': 'FullC1', 'MLP, one-step CE': 'MLPC1', 'TFcyc (closure, no target)': 'TFcyc',
                                    'TFinv (inverse, no target)': 'TFinv', 'TFcycU (unrolled closure)': 'TFcycU', 'ORD-C1 (non-cyclic ordinal)': 'ORDC1'}
    def pooled(x):
        if x is None: return '--'
        f = lambda v: f'{v:.2f}'; c = x['interval'].startswith('Clopper')                                         # B15: fmt_ci
        lo, hi = x['ci95']
        if c: W = x['worlds']; lo, hi = cp(round(x['value'] * W), W)                                       # B27 (rule 11): over the distinct worlds
        if c: s_ = f"{f(x['value'])} {fmt_ci(lo, hi, x['value'], cp=c)}$^\\dagger$"
        else:   # round 15 B47 (LEAD_ROUND15 D1): a pooled value that would print as 0.00 / 1.00 without being 0 or 1 gets 3 (or 4) decimals
            nd = pdec(x['value']); s_ = f"{pnum(x['value'])} {fmt_ci(lo, hi, nd=nd)}"
        return s_ + ('' if f(x['unit_min']) == f(x['unit_max']) else f" ({f(x['unit_min'])}--{f(x['unit_max'])})")
    MAIN2 = ('C1 (one-step CE)', 'CV-best, constant vector (lr chosen on dev)', 'LoReFT-C1', 'TFcyc (closure, no target)', 'TFinv (inverse, no target)')   # B26
    head = lambda: ['% generated by paper/scripts/v10_tables.py; do not edit', '\\begin{tabular}{llllllrrl}',
                    '\\toprule editor & backbone & $R_1$ & $R_2$ & one-way $\\Rk{2N}$ & $D$ & $n$ & cells & seeds \\\\ \\midrule']
    out = {True: head(), False: head()}
    SHORT = {'C1 (one-step CE)': 'C1', 'CV-best, constant vector (lr chosen on dev)': 'CV-best', 'LoReFT-C1': 'LoReFT-C1', 'TFcyc (closure, no target)': 'TFcyc',
             'TFinv (inverse, no target)': 'TFinv'}
    compact = ['% generated by paper/scripts/v10_tables.py; do not edit', '\\begin{tabular}{lccc}', '\\toprule editor & $R_1$ & $R_2$ & $D$ \\\\ \\midrule']
    for name in MAIN2:   # round 16 B52 (LEAD_ROUND16 D8): compact Table 2, "BART / T5Gemma" per cell, boundary rule, no interval, range or dagger
        x = {bb: st3[f'{bb}/{KEY[name]}'] for bb in ('bart', 't5')}
        assert all(x[bb]['R2N']['value'] == 0 for bb in x), ('one-way R_2N not exactly 0', name, {bb: x[bb]['R2N']['value'] for bb in x})
        compact.append(f"{SHORT[name]} & " + ' & '.join(f"{pnum(x['bart'][k]['value'])} / {pnum(x['t5'][k]['value'])}" for k in ('R1', 'R2', 'D')) + ' \\\\')
    compact += ['\\bottomrule', '\\end{tabular}']
    for name, fn in spec:
        L = out[name in MAIN2]
        for i, bb in enumerate(('bart', 't5')):
            recs, cells = fn(bb); nseed = len({str(r.get('seed', id(r))) for r in recs}) if recs and 'seed' in recs[0] else len(recs)
            if name.startswith('TFcycU') and not recs:
                tried = sum(len(v['seeds']) for k, v in p10['TF'].items() if k.startswith(bb + '/') and k.endswith('TFcycU'))
                L.append(f"{name if i == 0 else ''} & {BBN[bb]} & \\multicolumn{{5}}{{l}}{{target not learned (0 of {tried} seeds admitted)}} & 0 & 0 \\\\"); continue
            if not recs: L.append(f"{name if i == 0 else ''} & {BBN[bb]} & -- & -- & -- & -- & 0 & 0 & 0 \\\\"); continue
            x = st3[f'{bb}/{KEY[name]}']; assert x['cells'] == cells, (name, bb, x['cells'], cells)
            L.append(f"{name if i == 0 else ''} & {BBN[bb]} & " + ' & '.join(pooled(x[k]) for k in ('R1', 'R2', 'R2N', 'D')) + f" & {x['R1']['n']:,} & {cells} & {nseed} \\\\")
        L.append('\\addlinespace')
    for L in out.values():
        if L[-1] == '\\addlinespace': L.pop()
        L += ['\\bottomrule', '\\end{tabular}']
    full = out[True][:-2] + ['\\addlinespace'] + out[False][3:]   # round 16 B52: the five of Table 2 (labels as in instr.tex), then instr_more's rows
    return out[True], out[False], compact, full


def rstar(c, fit):
    rs = sorted(int(n[len('RK' + fit):]) for n in c if n.startswith('RK' + fit)); ok = [r for r in rs if (c[f'RK{fit}{r}']['R2N'] or 0) >= .95]
    return str(min(ok)) if ok else f'$>{max(rs)}$'


def rank():
    p = read(P10)['RK']; L = ['% generated by paper/scripts/v10_tables.py; do not edit', '\\begin{tabular}{llrrrrrrrll}',
                             '\\toprule backbone & domain & $N$ & $r^*$ RRR & $r^*$ S-RRR & RRR-$(N{-}1)$ & S-RRR-$(N{-}1)$ & S-RRR-$(N{-}2)$ & $\\rho_1$ & $\\min_{k>1}\\rho_k$ & verdict \\\\ \\midrule']
    for k, v in p.items():
        bb, d = k.split('/'); N = v['N']; c = v['cells']; g = lambda n: f"{c[n]['R2N']:.2f}" if n in c else '--'
        rho = v['rho_full_at_N_minus_1']; j = v['judged']
        L.append(f"{BBN[bb]} & {d} & {N} & {rstar(c, 'full')} & {rstar(c, 'slot')} & {g(f'RKfull{N - 1}')} & {g(f'RKslot{N - 1}')} & {g(f'RKslot{N - 2}')} & "
                 + (f"{rho['1']:.2f} & {min(x for kk, x in rho.items() if kk != '1'):.2f} & {v['verdict']}" if j else '-- & -- & not judged') + ' \\\\')
    L += ['\\bottomrule', '\\end{tabular}']; return L


POPS = (('main/bart', 'state', 'v5 L, BART (state editors)'), ('main/t5', 'state', 'v5 L, T5Gemma (state editors)'), ('nat/bart', 'all', 'v8 natural text, BART'),
        ('nat/t5', 'all', 'v8 natural text, T5Gemma'), ('g9b/t5_9b', 'all', 'v8 T5Gemma 9B-9B'))
PREDS = (('naive', 'step-1 rule'), ('majority', 'cell majority (reference)'), ('dev', 'dev-chain rate $\\geq 0.5$'), ('probe', 'linear state probe'),
         ('nn_full', 'nearest clean encoding (full sequence)'), ('equal', 'equal-weight harmonic readout'), ('main', 'locked readout (main)'))


def readout():
    pb = read(PB10); ci = lambda x, f='{:.3f}': f"{f.format(x[0])}, {f.format(x[1])}"
    L = ['% generated by paper/scripts/v10_tables.py; do not edit', '\\begin{longtable}{lllrrrr}',
         '\\caption{Readout and baselines on five populations (tenth round; locked estimate, no directional verdict). Agreement with the decoded outcome at $2N$ and the paired difference to the locked readout, with 95\\% world-cluster bootstrap intervals; precision (P) and recall (R) of the success (s) and failure (f) classes. $n$: (world, cell) pairs.}\\label{tab:readout} \\\\',
         '\\toprule population ($n$) & predictor & agreement [95\\% CI] & $\\Delta$ to main [95\\% CI] & P$_s$ / R$_s$ & P$_f$ / R$_f$ \\\\ \\midrule \\endfirsthead',
         '\\toprule population ($n$) & predictor & agreement [95\\% CI] & $\\Delta$ to main [95\\% CI] & P$_s$ / R$_s$ & P$_f$ / R$_f$ \\\\ \\midrule \\endhead']
    L[1] = '\\setlength{\\tabcolsep}{2.5pt}\\begin{longtable}{p{0.17\\linewidth}p{0.17\\linewidth}llll}'
    for pop, grp, label in POPS:
        r = pb[pop][grp]
        for i, (k, name) in enumerate(PREDS):
            x = r[k]; dm = x.get('minus_main'); pr = lambda a, b: f"{x[a]:.2f} / {x[b]:.2f}" if x.get(a) is not None and x.get(b) is not None else '--'
            L.append(f"{(label + ' (' + format(r['records'], ',') + ')') if i == 0 else ''} & {name} & {x['agreement']:.3f} [{ci(x['ci95'])}] & "
                     + (f"{dm['diff']:+.3f} [{ci(dm['ci95'], '{:+.3f}')}]" if dm else '--') + f" & {pr('precision_success', 'recall_success')} & {pr('precision_failure', 'recall_failure')} \\\\")
        L.append('\\addlinespace')
    L += ['\\bottomrule', '\\end{longtable}']; return L


LOCKED_EN = {
    'U1': 'Predictor U: per-world agreement gain over the slot-only readout with CI lower bound $>0$, and category accuracy $\\geq 0.85$ (F1).',
    'U2': 'As U1, on F2.',
    'K8': 'Att2L-U8 (8 seeds) with the second attention layer removed, $\\Rk{30}$: H-layer2-needed if the median $\\leq 0.50$; H-layer2-redundant if $\\geq 0.90$.',
    'N2': 'Zero-shot S-RRR$_{\\mathrm{syn}}$, one-way $\\Rk{2N}$: H-transfer $\\geq 0.80$; H-no-transfer $\\leq 0.30$ (descriptive if dev is already $\\geq 0.95$ or $\\leq 0.05$).',
    'N4': 'Freeze signature (relative thresholds), condition F\\{1\\} one-way $\\Rk{2N} \\leq 0.20$; cells where the dev latent prediction falls on the other side are dropped.',
    'G3': 'Freeze signature as N4 (9B-9B), condition F\\{1\\} one-way $\\Rk{2N} \\leq 0.20$.',
    'B5': 'Analytic rotation in the harmonic planes: H-sufficient if one-way $\\Rk{2N} \\geq 0.95$; opposite if $\\leq 0.50$.',
    'B4': 'Unroll horizon: H-counter if $R_{S_{\\max}+2} \\leq 0.50$ for U8 and U16 and $\\Rk{4N} \\leq 0.50$ for Urand; H-state if any editor has $\\Rk{4N} \\geq 0.90$ (admitted editors only).',
    'LoReFT': 'H-objective, condition LoReFT-C3U4 one-way $\\Rk{2N} \\geq 0.95$ (with LoReFT-C1 $R_1 \\geq 0.90$, $R_2 \\leq 0.20$, $D \\geq 0.80$).',
}


def locked_key(cid):
    for k in ('U1', 'U2', 'K8', 'N2', 'N4', 'G3', 'B5', 'B4'):
        if f'{k}' in cid.replace('/', ' ').replace('(', ' ').split() or cid.startswith(k + '/') or f'/{k}' in cid: return k
    if 'LoReFT' in cid: return 'LoReFT'
    raise KeyError(cid)


BBL = {'bart': 'BART', 't5': 'T5Gemma', 't5_9b': 'T5Gemma 9B-9B'}
DOML = {'month-nat': 'natural text', 'weekday': 'weekday', 'month': 'month'}


def plain_condition(c):
    """LEAD_ROUND7 B3: the removed-conditions table in plain words (no file names, pre-check keys or deviation numbers)."""
    i, why, obs = c['id'], c['reason'].split(': ', 1)[-1], c['observed']
    num = lambda s: __import__('re').search(r'(\d+\.\d+)', s).group(1)
    mathobs = lambda s: s.replace('R_2N', '$\\Rk{2N}$').replace('R_30', '$\\Rk{30}$').replace('F{1}', '$F\\{1\\}$')
    if i.startswith(('U1', 'U2')):
        return f"{i[:2]}", f"demoted to exploratory before the lock: on dev, the predictor reduced to the slot readout (gain {num(why)})", 'gain over the slot readout 0 (the predictor equals the slot readout)'
    if i.startswith('K8'):
        return 'K8', 'demoted to exploratory before the lock: the outcome was fixed by construction', mathobs(obs)
    if '/N2' in i:
        bb = i.split('/')[1]; return f"N2, {BBL[bb]}", f"made descriptive before the lock: the dev value ({num(why)}) was already above the rule's range", mathobs(obs)
    if i.startswith(('N4/', 'G3/')):
        u, bb, d, _ = i.split('/'); return f"{u}, {BBL[bb]}, {DOML.get(d, d)}, $F\\{{1\\}}$ one-way", f"dropped before the lock: the dev latent prediction ({num(why)}) fell on the other side of the threshold", mathobs(obs)
    if '/B5' in i:
        _, bb, d, _ = i.split(' ')[0].split('/'); return f"B5, {BBL[bb]}, {DOML.get(d, d)}", f"made descriptive before the lock: the dev latent simulation gave {num(why)}", mathobs(obs)
    if i.endswith('/B4'):
        _, bb, d, _ = i.split('/'); return f"B4, {BBL[bb]}, {d}", 'made descriptive: fewer than 2 editors per variant passed admission', 'no admitted editor'
    if 'LoReFTC3U4' in i:
        return 'B2, T5Gemma, month, LoReFT with state supervision', f"dropped before the lock: the dev latent simulation gave {num(why)}", mathobs(obs).replace('median', 'seed median')
    raise KeyError(i)


# round 27 B95.1 (LEAD_ROUND27 section 5): the seven decoder-only conditions that the latent pre-check removed before the lock (fifteenth
# round five, including Mistral-Small with the prompt encoded without its control tokens; sixteenth round two), from the ledger
# (generated/predictions_all.json, field 'removed', as do_summary.py reads it): rule, dev prediction, decoded value, met or not.
DO_LOCKED = {'DO1a': 'DO1a: S-RRR at rank $N-1$ composes, one-way $\\Rk{2N} \\geq 0.95$.',
             'DO2a': 'DO2, alternating half of the freeze signature: $F\\{1\\}$ alternating $\\Rk{2N} \\geq$ $F_\\emptyset$ alternating $\\Rk{2N} - 0.10$.',
             'DO5': 'DO5: slot C3-U4 composes, seed-median one-way $\\Rk{2N} \\geq 0.95$.'}
DO_MODEL = {'mistral_small': 'Mistral-Small 24B', 'gemma3_12b': 'Gemma 3 12B'}
DO_BLOCK = {'v15': 'fifteenth round', 'v16': 'sixteenth round'}


def removed_do():
    out = []
    for e in read('paper/generated/predictions_all.json'):
        r = e.get('removed')
        if not r: continue
        _, m, d = r['test'].split('/'); name = r['sub'] + ('a' if r['sub'] == 'DO2' else '')
        assert r['sub'] in ('DO1a', 'DO5') or (r['sub'] == 'DO2' and 'alternating' in r['condition']), r
        model = DO_MODEL[m] + (' (prompt without its control tokens)' if e['round'] == 'v15' and m == 'mistral_small' else '')
        if name == 'DO2a':
            why = f"dropped before the lock: the dev latent pre-check gave $F\\{{1\\}}$ alt. {r['pred']:.3f} against $F_\\emptyset$ alt. {r['pred_ref']:.3f}"
            obs = f"$F\\{{1\\}}$ alt. $\\Rk{{2N}}$ {r['decoded']:.3f} ($F_\\emptyset$ {r['decoded_ref']:.3f})"
        elif name == 'DO5':
            why = f"dropped before the lock: the dev latent pre-check gave a seed median of {r['pred']:.3f}"
            obs = f"seed median $\\Rk{{2N}}$ {r['decoded']:.3f} (seeds " + ', '.join(f'{v:.2f}' for _, v in sorted(r['per_seed'].items())) + ')'
        else:
            why = f"dropped before the lock: the dev latent pre-check gave {r['pred']:.3f}"; obs = f"$\\Rk{{2N}}$ {r['decoded']:.3f}"
        out.append((e['round'], f'{name}, {model}, {d}', DO_LOCKED[name], why, obs, 'met' if r['meets'] else 'not met'))
    assert len(out) == 7 and [x[0] for x in out].count('v15') == 5, [x[:2] for x in out]
    return out


def removed():
    dr = read(DR10); do = removed_do()
    judge = {True: 'met', False: 'not met', None: 'not evaluable'}
    L = ['% generated by paper/scripts/v10_tables.py; do not edit', '\\begin{longtable}{p{0.04\\linewidth}p{0.15\\linewidth}p{0.28\\linewidth}p{0.18\\linewidth}p{0.12\\linewidth}p{0.07\\linewidth}}',
         ('\\caption{The %d locked conditions that were removed (dropped before the lock), demoted to exploratory, or made descriptive, with the reason, the observed value and the verdict by the original locked threshold. '
          'The last two blocks are the decoder-only conditions that the latent pre-check removed before the lock (fifteenth round %d, sixteenth round %d), with the dev prediction and the decoded value.}\\label{tab:removed} \\\\')
         % (len(dr['conditions']) + len(do), sum(x[0] == 'v15' for x in do), sum(x[0] == 'v16' for x in do)),
         '\\toprule round & condition & locked content & reason & observed & original rule \\\\ \\midrule \\endfirsthead', '\\toprule round & condition & locked content & reason & observed & original rule \\\\ \\midrule \\endhead']
    for c in dr['conditions']:
        cond, why, obs = plain_condition(c)
        L.append(f"{c['round']} & {cond} & {LOCKED_EN[locked_key(c['id'])]} & {why} & {obs} & {judge[c['meets_locked_threshold']]} \\\\")
    for rnd in ('v15', 'v16'):
        L.append(f'\\midrule \\multicolumn{{6}}{{l}}{{\\emph{{Decoder-only models, latent pre-check, {DO_BLOCK[rnd]}}}}} \\\\')
        L += [' & '.join(x) + ' \\\\' for x in do if x[0] == rnd]
    L += ['\\bottomrule', '\\end{longtable}']; return L


def main():
    require_slurm(); out = PAPER / 'generated/tables'; out.mkdir(parents=True, exist_ok=True)
    _, _, c, f = instr(); tabs = {'instr_compact': c, 'instr_full': f, 'rank': rank(), 'readout': readout(), 'removed': removed()}
    for name, L in tabs.items():
        if name in ('instr_full', 'rank'): L = [L[0], '\\resizebox{\\linewidth}{!}{%'] + L[1:] + ['}']
        (out / f'{name}.tex').write_text('\n'.join(L) + '\n'); print('wrote', name, flush=True)
    m = out / 'manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['v10_tables'] = dict(script='paper/scripts/v10_tables.py', inputs={f: sha(f) for f in (P9, P10, PB10, DR10, ST3, 'paper/generated/predictions_all.json')}); m.write_text(json.dumps(man, indent=1))


if __name__ == '__main__':
    main()
