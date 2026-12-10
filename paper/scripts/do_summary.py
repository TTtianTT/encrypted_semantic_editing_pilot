"""Round 22 B73 (CPU): generated/tables/do_summary.tex, Table 3 of the main text: the decoder-only combinations run in the model's own
prompt format, one row each (8 rows): Gemma 2 2B weekday (ninth round), Gemma 3 12B weekday and month (fifteenth), Mistral-Small 24B weekday
and month (sixteenth), Qwen3 32B weekday and month (sixteenth), and Gemma 2 2B month (fifteenth, descriptive: marked). The fifteenth round's
Mistral-Small units (prompts without the model's control tokens) are not rows.
Every number is read from the round's results/predictions.json (ninth round: ['DO'][model][domain]; fifteenth: ['tests'] or
['descriptive']['DO/<model>/<domain>']; sixteenth: ['tests']['DO-M|DO-Q/<model>/<domain>']), except the layer, which no predictions.json
records: it is read from the round's locked protocol.json (ninth round: do_sim/<model>/layer; later rounds: do/<model>/layer).
Columns: layer; S-RRR one-way plus R_2N at ranks N-1 and N-2 (cells SRRR<r>/plus); the decoder-target slot editor C1: largest R_2N over its
3 seeds and the seed median of D (cells C1_s<seed>/plus); the state-supervised slot editor C3-U4: seeds whose R_2N >= 0.95 (cells
C3U4_s<seed>/plus), k of 3; readout agreement and the naive baseline (DO6); and whether every locked test (DO1a, DO1b, DO2-DO6; tests marked
exploratory are not counted) holds: a check mark, else the names of the failed tests; a test the pre-check removed (holds = null) is
marked with a dagger. The per-seed values are written to generated/do_summary.json."""
import statistics
from common import *

R = {'v9': ('experiments/composability_mechanisms_v8/results/predictions.json', 'experiments/composability_mechanisms_v8/protocol.json'),
     'v15': ('experiments/composability_mechanisms_v14/results/predictions.json', 'experiments/composability_mechanisms_v14/protocol.json'),
     'v16': ('experiments/composability_mechanisms_v15/results/predictions.json', 'experiments/composability_mechanisms_v15/protocol.json')}
ROWS = [('v9', 'gemma', 'weekday', False), ('v15', 'gemma3_12b', 'weekday', False), ('v15', 'gemma3_12b', 'month', False),
        ('v16', 'mistral_small', 'weekday', False), ('v16', 'mistral_small', 'month', False), ('v16', 'qwen3_32b', 'weekday', False),
        ('v16', 'qwen3_32b', 'month', False), ('v15', 'gemma', 'month', True)]
NAME = {'gemma': 'Gemma 2', 'gemma3_12b': 'Gemma 3', 'mistral_small': 'Mistral', 'qwen3_32b': 'Qwen3'}   # round 23 B76: sizes in the caption (icml2027 footnotesize is 9 pt; the column 3.25 in)
FULL = 'Gemma 2 2B, Gemma 3 12B, Mistral-Small 24B and Qwen3 32B'


def tnum(v):
    """pnum without the leading zero (round 23 B76: column width)."""
    s = pnum(v); return s[1:] if s.startswith('0.') else s

NS = {'weekday': 7, 'month': 12}
TESTS = ('DO1a', 'DO1b', 'DO2', 'DO3', 'DO4', 'DO5', 'DO6')
SS_THR = 0.95


def record(rnd, m, d, desc):
    p = read(R[rnd][0])
    if rnd == 'v9': return p['DO'][m][d]
    if rnd == 'v15': return (p['descriptive'] if desc else p['tests'])[f'DO/{m}/{d}']
    return p['tests'][f"{'DO-M' if m == 'mistral_small' else 'DO-Q'}/{m}/{d}"]


def layer(rnd, m):
    pr = read(R[rnd][1]); return pr['do_sim'][m]['layer'] if rnd == 'v9' else pr['do'][m]['layer']


def main():
    require_slurm(); out = []
    for rnd, m, d, desc in ROWS:
        x = record(rnd, m, d, desc); N = NS[d]; c = x['cells']
        assert x['DO1a']['rstar_pred'] == N - 1, (rnd, m, d)
        c1 = {k.split('/')[0][4:]: v for k, v in c.items() if k.startswith('C1_s') and k.endswith('/plus')}
        ss = {k.split('/')[0][6:]: v for k, v in c.items() if k.startswith('C3U4_s') and k.endswith('/plus')}
        assert len(c1) == 3 and len(ss) == 3, (rnd, m, d, list(c))
        failed = [t for t in TESTS if x[t].get('holds') is False and not x[t].get('exploratory')]
        removed = [t for t in TESTS if x[t].get('holds') is None]
        exploratory = [t for t in TESTS if x[t].get('exploratory')]
        out.append(dict(round=rnd, model=m, domain=d, descriptive=desc, N=N, layer=layer(rnd, m),
                        srrr={f'N-{j}': c[f'SRRR{N - j}/plus']['R2N'] for j in (1, 2)},
                        c1_per_seed={s: dict(R2N=v['R2N'], D=v['D']) for s, v in sorted(c1.items())}, c1_max_R2N=max(v['R2N'] for v in c1.values()),
                        c1_median_D=statistics.median(v['D'] for v in c1.values()),
                        ss_per_seed={s: v['R2N'] for s, v in sorted(ss.items())}, ss_seeds_ge=sum(v['R2N'] >= SS_THR for v in ss.values()),
                        agreement=x['DO6']['agreement'], naive=x['DO6']['naive'], failed=failed, removed=removed, exploratory=exploratory,
                        cls=x.get('cls')))
    (PAPER / 'generated/do_summary.json').write_text(json.dumps(dict(note=__doc__, ss_threshold=SS_THR, rows=out), indent=1) + '\n')
    for r in out: print(r['round'], r['model'], r['domain'], {k: r[k] for k in ('layer', 'srrr', 'c1_max_R2N', 'c1_median_D', 'ss_per_seed', 'ss_seeds_ge', 'agreement', 'naive', 'failed', 'removed', 'exploratory', 'cls')}, flush=True)
    dag = '$^\\dagger$'
    rem = sorted({t for r in out for t in r['removed']})
    def tests(r):                                       # failed locked tests, else a check mark; a dagger if the pre-check removed a test of the row
        return (', '.join(r['failed']) or '\\checkmark') + (dag if r['removed'] else '')
    L = ['% generated by paper/scripts/do_summary.py from the rounds\' predictions.json; do not edit', '\\begin{table}[t]', '\\centering',
         '\\caption{Decoder-only models in their own prompt format. S-RRR: the closed-form slot fit at ranks $N-1$ and $N-2$, one-way '
         '$\\Rk{2N}$; C1: the decoder-target slot editor, largest $\\Rk{2N}$ over its three seeds and the seed median of $D$; C3-U4: the '
         'state-supervised slot editor, seeds with $\\Rk{2N} \\ge ' + f'{SS_THR:.2f}' + '$; readout: agreement of the plane readout with the '
         'decoded state, and the naive baseline. Locked tests: \\checkmark{} if all hold, else the failed ones; $^\\dagger$' + ', '.join(rem) +
         ' removed by the pre-check before decoding; $^\\ast$descriptive (not locked). $\\ell$: layer; wd/mo: weekday ($N = 7$) / month ($N = 12$); '
         'models: ' + FULL + '.}\\label{tab:do-summary}',
         '{\\footnotesize\\setlength{\\tabcolsep}{1.2pt}', '\\begin{tabular}{@{}llrccccccl@{}}', '\\toprule',
         '& & & \\multicolumn{2}{c}{S-RRR} & \\multicolumn{2}{c}{C1} & C3-U4 & & \\\\',
         '\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}',
         'model & & $\\ell$ & $N{-}1$ & $N{-}2$ & $\\Rk{2N}$ & $D$ & seeds & readout & tests \\\\', '\\midrule']
    for r in out:
        if r['descriptive']: L.append('\\midrule')
        L.append(' & '.join([NAME[r['model']] + ('$^\\ast$' if r['descriptive'] else ''), {'weekday': 'wd', 'month': 'mo'}[r['domain']], str(r['layer']),
                             tnum(r['srrr']['N-1']), tnum(r['srrr']['N-2']), tnum(r['c1_max_R2N']), tnum(r['c1_median_D']), f"{r['ss_seeds_ge']}/3",
                             f"{tnum(r['agreement'])}/{tnum(r['naive'])}", tests(r)]) + ' \\\\')
    L += ['\\bottomrule', '\\end{tabular}}', '\\end{table}']
    (PAPER / 'generated/tables/do_summary.tex').write_text('\n'.join(L) + '\n')
    mf = PAPER / 'generated/tables/manifest.json'; man = json.loads(mf.read_text()) if mf.exists() else {}
    man['do_summary'] = dict(script='paper/scripts/do_summary.py', outputs=['paper/generated/tables/do_summary.tex', 'paper/generated/do_summary.json'],
                             inputs={f: sha(f) for v in R.values() for f in v})
    mf.write_text(json.dumps(man, indent=1))


if __name__ == '__main__':
    main()
