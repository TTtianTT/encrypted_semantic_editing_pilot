"""Table 1 (CPU): main results on both backbones, from locked results only. Since v10 (INTEGRATION_v10 section 4): values, n and 95% CIs
from the v10 ST unit (experiments/composability_mechanisms_v9/results/st.json; pooled over worlds and seeds, world-cluster bootstrap), and the
decided hypothesis per row. Earlier description: Editor rows: month, v5's confirm5 worlds (v5 L cells,
experiments/composability_mechanisms_v4/results/chains.csv), seed medians; one-way plus R_2N unless stated. Prediction row: v5 L1
per-world agreement. Held-out templates: v6 M1 (S-RRR-16, month-mt). Natural text: v8 N1, N3 (confirm8). Binding: v7 K (bind3, Att2L-U8 over 8 seeds: median R_30, max R_100; BART only).
Round 7 (LEAD_ROUND7 B6, M6): a pooled proportion of exactly 0 or 1 gets a Clopper-Pearson 95% interval on its n records (marked with a
dagger; the records are treated as independent) instead of the degenerate bootstrap interval; the former 'decided' column is split into
the status of the row (confirmed, decided, gate, reference) and the hypothesis that the locked rule named.
Writes generated/tables/table1.tex and records the inputs (SHA256) in generated/tables/manifest.json."""
import csv
from collections import defaultdict
import numpy as np
from common import *

V5C = 'experiments/composability_mechanisms_v4/results/chains.csv'; V5P = 'experiments/composability_mechanisms_v4/results/predictions.json'
V6P = 'experiments/composability_mechanisms_v5/results/predictions.json'; V7P = 'experiments/composability_mechanisms_v6/results/predictions.json'; V8P = 'experiments/composability_mechanisms_v7/results/predictions.json'; V9P = 'experiments/composability_mechanisms_v8/results/predictions.json'
ST = 'experiments/composability_mechanisms_v9/results/st.json'


def main():
    require_slurm(); R = defaultdict(dict)
    with open(REPO / V5C) as f:
        for r in csv.DictReader(f):
            if r['domain'] == 'month': R[r['backbone'], r['method'], r['path'].replace('_from_start', '')][int(r['t'])] = float(r['R_t'])
    def med(bb, stems, path, t):
        v = [d[t] for (b, m, p), d in R.items() if b == bb and p == path and any(m == s or m.startswith(s + '_s') for s in stems) and t in d]
        return float(np.median(v)) if v else None
    p5 = read(V5P)['L']['per_backbone']; p6 = read(V6P); p7 = read(V7P); p8 = read(V8P)['N']['per_backbone']; p9 = read(V9P)
    st = read(ST)
    rows = [  # (label, ST key, status, hypothesis; status of the locked verdict behind the row, codes as in the hypothesis table of Appendix A)
        ('Closed-form RRR-16, one-step $R_1$', 'RRR16_R1', 'gate', '--'),
        ('Closed-form RRR-16, one-way $\\Rk{2N}$', 'RRR16_R2N', 'gate', '--'),
        ('CE editor C1, one-step $R_1$', 'C1_R1', 'decided', 'H-instr'),
        ('CE editor C1, one-way $\\Rk{2N}$', 'C1_R2N', 'decided', 'H-instr'),
        ('Unrolled CE C1-U4, one-way $\\Rk{2N}$', 'C1U4_R2N', 'decided', 'H-shortcut'),
        ('Unrolled CE + $L_2$ C3-U4, one-way $\\Rk{2N}$', 'C3U4_R2N', 'confirmed', '--'),
        ('Fundamental frozen $F\\{1\\}$, one-way $\\Rk{2N}$', 'F1_plus_R2N', 'decided', 'H-ms'),
        ('Fundamental frozen $F\\{1\\}$, alternating $\\Rk{2N}$', 'F1_alt_R2N', 'decided', 'H-ms'),
        ('Latent prediction, per-(world, cell) agreement', 'latent_agreement', 'decided', 'H-latent'),
        ('Naive step-1 prediction, agreement', 'naive_agreement', 'reference', '--'),
        ('Unseen templates, slot-only S-RRR-16, one-way $\\Rk{2N}$', 'unseen_SRRR16_R2N', 'decided', 'H-general'),
        ('Natural text (WikiText), slot-only S-RRR-16, one-way $\\Rk{2N}$', 'nat_SRRR_R2N', 'decided', 'H-natural'),
        ('Natural text, CE editor C1, $\\Rk{2}$', 'nat_C1_R2', 'decided', 'H-natural'),
        ('Constant steering vector (mean difference), $R_1$', 'B1a_R1', 'confirmed', 'H-cancel'),
        ('Readout-indexed steering, one-way $\\Rk{2N}$', 'B1c_R2N', 'confirmed', 'H-state-aware'),
        ('LoReFT, one-step CE, $\\Rk{2}$', 'LoReFTC1_R2', 'confirmed', 'H-objective'),
        ('Decode and re-encode every step (reference), one-way $\\Rk{2N}$', 'reencode_R2N', 'reference', '--'),
        ('Binding (bind3), two-layer editor, $\\Rk{30}$ (8 seeds)', 'bind_R30', 'decided', 'H-slow-decay'),
        ('Binding (bind3), two-layer editor, $\\Rk{100}$ (8 seeds)', 'bind_R100', 'decided', 'H-slow-decay'),
    ]
    f = lambda k: '{:.3f}' if 'agreement' in k else '{:.2f}'
    from scipy.stats import beta
    def cp(k, n):
        return (0.0 if k == 0 else float(beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(beta.ppf(.975, k + 1, n - k)))
    def cell(bb, k):
        x = st.get(bb, {}).get(k)
        if not x: return '--'
        if x['value'] in (0.0, 1.0):                                   # B6: boundary proportion -> Clopper-Pearson on the n records
            lo, hi = cp(round(x['value'] * x['n']), x['n'])
            return f"{f(k).format(x['value'])} [{f(k).format(lo)}, {f(k).format(hi)}]$^\\dagger$ ({x['n']:,})"
        return f"{f(k).format(x['value'])} [{f(k).format(x['ci95'][0])}, {f(k).format(x['ci95'][1])}] ({x['n']:,})"
    L = ['% generated by paper/scripts/table1.py from locked results; do not edit', '\\resizebox{\\linewidth}{!}{%', '\\begin{tabular}{lllll}',
         '\\toprule & BART-base & T5Gemma & status & hypothesis \\\\', '& value [95\\% CI] ($n$) & value [95\\% CI] ($n$) & & \\\\ \\midrule']
    for name, k, status, hyp in rows:
        L.append(name + ' & ' + ' & '.join(cell(bb, k) for bb in ('bart', 't5')) + f' & {status} & {hyp} \\\\')
    L += ['\\bottomrule', '\\multicolumn{5}{p{1.3\\linewidth}}{\\footnotesize Values pooled over worlds and seeds; 95\\% world-cluster bootstrap intervals (decode and re-encode: Wilson, aggregate only); $^\\dagger$ the pooled value is exactly 0 or 1, and the interval is Clopper--Pearson on the $n$ records (treated as independent); $n$ = world $\\times$ seed records. Status: confirmed (a directional prediction held), decided (the named hypothesis won the locked rule), gate (sanity gate of every round), reference (not a prediction).}\\\\', '\\end{tabular}}']
    (PAPER / 'generated/tables/table1.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man["table1"] = dict(script="paper/scripts/table1.py", inputs={f: sha(f) for f in (ST,)}); m.write_text(json.dumps(man, indent=1))
    print('\n'.join(L), flush=True)


if __name__ == '__main__':
    main()
