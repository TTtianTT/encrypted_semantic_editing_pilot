"""Round 22 B73 / round 24 B79 (CPU): generated/tables/do_summary.tex, the decoder-only table of the main text (Table 2 since round 24):
the decoder-only combinations run in the model's own prompt format, one row each (8 rows): Gemma 2 2B weekday (ninth round), Gemma 3
12B weekday and month (fifteenth), Mistral-Small 24B weekday and month (sixteenth), Qwen3 32B weekday and month (sixteenth), and Gemma 2
2B month (fifteenth, descriptive: marked). The fifteenth round's Mistral-Small units (prompts without the model's control tokens) are
not rows.
Every number is read from the round's results/predictions.json (ninth round: ['DO'][model][domain]; fifteenth: ['tests'] or
['descriptive']['DO/<model>/<domain>']; sixteenth: ['tests']['DO-M|DO-Q/<model>/<domain>']); the layer, which no predictions.json
records, from the round's locked protocol.json (ninth round: do_sim/<model>/layer; later rounds: do/<model>/layer); the conditions the
latent pre-check removed, with their decoded values, from the ledger (generated/predictions_all.json, field 'removed', as
derived_r24._removed reads it).
Round 24 B79 (LEAD_ROUND24 section 4): columns model, domain, S-RRR one-way plus R_2N at rank N-2 (cell SRRR<N-2>/plus), the
decoder-target slot editor C1: seed median of D (cells C1_s<seed>/plus), the state-supervised slot editor C3-U4: seeds whose
R_2N >= 0.90 (the main text's 'composes'; cells C3U4_s<seed>/plus), k of 3, readout agreement / naive baseline (DO6), the locked tests
(a check mark if every locked, non-exploratory test held, else the failed ones) and the removed conditions (DO2a: the alternating half
of DO2; a cross if the condition fails when decoded). The two constant columns of round 22 (S-RRR at N-1, 1.00 in every row; C1 R_2N,
0.00 in every row) are asserted and stated in the caption. Width (icml2027: footnotesize 9 pt, column 234.88 pt): with the full model
names, or with the layer column, the table does not fit at any usable column separation (measured with the paper's own preamble), so
the layer and the model sizes are in the caption, the names are short, and a cell with two removed conditions is set on two lines.
Leading zeros are kept. The per-seed values are written to generated/do_summary.json.
Round 25 B84 (LEAD_ROUND25 section 4): the caption is the lead's text (layers listed as 'model layer'), every threshold and definition kept."""
import statistics
from common import *

R = {'v9': ('experiments/composability_mechanisms_v8/results/predictions.json', 'experiments/composability_mechanisms_v8/protocol.json'),
     'v15': ('experiments/composability_mechanisms_v14/results/predictions.json', 'experiments/composability_mechanisms_v14/protocol.json'),
     'v16': ('experiments/composability_mechanisms_v15/results/predictions.json', 'experiments/composability_mechanisms_v15/protocol.json')}
PA = 'paper/generated/predictions_all.json'
ROWS = [('v9', 'gemma', 'weekday', False), ('v15', 'gemma3_12b', 'weekday', False), ('v15', 'gemma3_12b', 'month', False),
        ('v16', 'mistral_small', 'weekday', False), ('v16', 'mistral_small', 'month', False), ('v16', 'qwen3_32b', 'weekday', False),
        ('v16', 'qwen3_32b', 'month', False), ('v15', 'gemma', 'month', True)]
NAME = {'gemma': 'Gemma 2', 'gemma3_12b': 'Gemma 3', 'mistral_small': 'Mistral', 'qwen3_32b': 'Qwen3'}
FULL = {'gemma': 'Gemma 2 2B', 'gemma3_12b': 'Gemma 3 12B', 'mistral_small': 'Mistral-Small 24B', 'qwen3_32b': 'Qwen3 32B'}
NS = {'weekday': 7, 'month': 12}
TESTS = ('DO1a', 'DO1b', 'DO2', 'DO3', 'DO4', 'DO5', 'DO6')
SS_THR = 0.90
XMARK = '{\\usefont{U}{pzd}{m}{n}\\char55}'          # the ballot cross of pifont (ding 55), without loading a package


def key(rnd, m, d):
    if rnd in ('v9', 'v15'): return f'DO/{m}/{d}'
    return f"{'DO-M' if m == 'mistral_small' else 'DO-Q'}/{m}/{d}"


def record(rnd, m, d, desc):
    p = read(R[rnd][0])
    if rnd == 'v9': return p['DO'][m][d]
    if rnd == 'v15': return (p['descriptive'] if desc else p['tests'])[key(rnd, m, d)]
    return p['tests'][key(rnd, m, d)]


def layer(rnd, m):
    pr = read(R[rnd][1]); return pr['do_sim'][m]['layer'] if rnd == 'v9' else pr['do'][m]['layer']


def removed_conditions():
    """(round, test key) -> [(name, meets, decoded)] in test order; DO2's alternating condition is named DO2a"""
    out = {}
    for e in read(PA):
        r = e.get('removed')
        if not r: continue
        name = r['sub'] + ('a' if r['sub'] == 'DO2' and 'alternating' in r['condition'] else '')
        assert r['sub'] != 'DO2' or name == 'DO2a', r
        out.setdefault((e['round'], r['test']), []).append((name, bool(r['meets']), r['decoded']))
    return {k: sorted(v, key=lambda x: TESTS.index(x[0][:4] if x[0].startswith('DO1') else x[0][:3])) for k, v in out.items()}


def num(v):
    return pnum(v)


def main():
    require_slurm(); out = []; RM = removed_conditions()
    for rnd, m, d, desc in ROWS:
        x = record(rnd, m, d, desc); N = NS[d]; c = x['cells']
        assert x['DO1a']['rstar_pred'] == N - 1, (rnd, m, d)
        c1 = {k.split('/')[0][4:]: v for k, v in c.items() if k.startswith('C1_s') and k.endswith('/plus')}
        ss = {k.split('/')[0][6:]: v for k, v in c.items() if k.startswith('C3U4_s') and k.endswith('/plus')}
        assert len(c1) == 3 and len(ss) == 3, (rnd, m, d, list(c))
        assert c[f'SRRR{N - 1}/plus']['R2N'] == 1.0 and max(v['R2N'] for v in c1.values()) == 0.0, (rnd, m, d)   # the caption's constants
        failed = [t for t in TESTS if x[t].get('holds') is False and not x[t].get('exploratory')]
        whole_removed = [t for t in TESTS if x[t].get('holds') is None]
        rm = [] if desc else RM.get((rnd, key(rnd, m, d)), [])
        assert set(whole_removed) <= {n for n, _, _ in rm}, (rnd, m, d, whole_removed, rm)
        out.append(dict(round=rnd, model=m, domain=d, descriptive=desc, N=N, layer=layer(rnd, m),
                        srrr={f'N-{j}': c[f'SRRR{N - j}/plus']['R2N'] for j in (1, 2)},
                        c1_per_seed={s: dict(R2N=v['R2N'], D=v['D']) for s, v in sorted(c1.items())},
                        c1_median_D=statistics.median(v['D'] for v in c1.values()),
                        ss_per_seed={s: v['R2N'] for s, v in sorted(ss.items())}, ss_seeds_ge=sum(v['R2N'] >= SS_THR for v in ss.values()),
                        agreement=x['DO6']['agreement'], naive=x['DO6']['naive'], failed=failed,
                        removed=[dict(condition=n, meets=mt, decoded=dv) for n, mt, dv in rm],
                        exploratory=[t for t in TESTS if x[t].get('exploratory')], cls=x.get('cls')))
    (PAPER / 'generated/do_summary.json').write_text(json.dumps(dict(note=__doc__, ss_threshold=SS_THR, rows=out), indent=1) + '\n')
    for r in out: print(r['round'], r['model'], r['domain'], {k: r[k] for k in ('layer', 'srrr', 'c1_median_D', 'ss_per_seed', 'ss_seeds_ge', 'agreement', 'naive', 'failed', 'removed', 'exploratory', 'cls')}, flush=True)
    lay = {}
    for r in out: lay.setdefault(r['model'], set()).add(r['layer'])
    assert all(len(v) == 1 for v in lay.values()), lay
    models = list(dict.fromkeys(r['model'] for r in out))
    models_txt = ', '.join(f'{FULL[mm]} {next(iter(lay[mm]))}' for mm in models)     # round 25 B84: the lead's caption form

    def removed_cell(r):
        items = [n + ('' if mt else XMARK) for n, mt, _ in ((e['condition'], e['meets'], e['decoded']) for e in r['removed'])]
        if not items: return '--'
        if len(items) == 1: return items[0]
        return '\\begin{tabular}[t]{@{}l@{}}' + ',\\\\'.join(items) + '\\end{tabular}'

    L = ['% generated by paper/scripts/do_summary.py from the rounds\' predictions.json and the ledger; do not edit', '\\begin{table}[t]', '\\centering',
         # round 25 B84 (LEAD_ROUND25 section 4): the lead's caption, verbatim up to the macros of this table
         '\\caption{Decoder-only models in their own prompt format (edited layer $\\ell$: ' + models_txt + '; wd/mo: weekday, $N = 7$ / month, '
         '$N = 12$). In every row S-RRR composes at rank $N-1$ and C1 has $\\Rk{2N} = 0.00$. Columns: one-way $\\Rk{2N}$ of S-RRR at $N-2$; '
         'seed-median $D$ of C1; C3-U4 seeds with $\\Rk{2N} \\ge ' + f'{SS_THR:.2f}' + '$; agreement of the plane readout with the decoded '
         'state / naive baseline. Locked tests (\\checkmark: all held, else the failed ones): DO1a/b S-RRR composes at $N-1$ / fails at $N-3$; '
         'DO2 freeze signature (DO2a: its alternating half); DO3 $s_1$ smallest; DO4 C1 writes an instruction; DO5 C3-U4 composes (seed median '
         '$\\Rk{2N} \\ge 0.95$); DO6 readout agrees. Removed: conditions dropped by the latent pre-check before the lock (' + XMARK + ': fails '
         'when decoded). $^\\ast$Descriptive (not locked).}\\label{tab:do-summary}',
         '{\\footnotesize\\setlength{\\tabcolsep}{1.2pt}', '\\begin{tabular}{@{}llcccccl@{}}', '\\toprule',
         '& & S-RRR & C1 & C3-U4 & & & \\\\',
         'model & dom & $N{-}2$ & $D$ & seeds & readout & locked & removed \\\\', '\\midrule']
    for r in out:
        if r['descriptive']: L.append('\\midrule')
        L.append(' & '.join([NAME[r['model']] + ('$^\\ast$' if r['descriptive'] else ''), {'weekday': 'wd', 'month': 'mo'}[r['domain']],
                             num(r['srrr']['N-2']), num(r['c1_median_D']), f"{r['ss_seeds_ge']}/3",
                             f"{num(r['agreement'])}/{num(r['naive'])}", '--' if r['descriptive'] else (', '.join(r['failed']) or '\\checkmark'), removed_cell(r)]) + ' \\\\')   # round 26 B88: '--' (no locked test) in a descriptive row
    L += ['\\bottomrule', '\\end{tabular}}', '\\end{table}']
    (PAPER / 'generated/tables/do_summary.tex').write_text('\n'.join(L) + '\n')
    mf = PAPER / 'generated/tables/manifest.json'; man = json.loads(mf.read_text()) if mf.exists() else {}
    man['do_summary'] = dict(script='paper/scripts/do_summary.py', outputs=['paper/generated/tables/do_summary.tex', 'paper/generated/do_summary.json'],
                             inputs={f: sha(f) for f in [x for v in R.values() for x in v] + [PA]})
    mf.write_text(json.dumps(man, indent=1))


if __name__ == '__main__':
    main()
