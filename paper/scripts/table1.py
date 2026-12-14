"""Table 1 (CPU): main results on both backbones, from locked results only. Since v10 (INTEGRATION_v10 section 4): values, n and 95% CIs
from the v10 ST unit (experiments/composability_mechanisms_v9/results/st.json; pooled over worlds and seeds, world-cluster bootstrap), and the
decided hypothesis per row. Earlier description: Editor rows: month, v5's confirm5 worlds (v5 L cells,
experiments/composability_mechanisms_v4/results/chains.csv), seed medians; one-way plus R_2N unless stated. Prediction row: v5 L1
per-world agreement. Held-out templates: v6 M1 (S-RRR-16, month-mt). Natural text: v8 N1, N3 (confirm8). Binding: v7 K (bind3, Att2L-U8 over 8 seeds: median R_30, max R_100; BART only).
Round 7 (LEAD_ROUND7 B6, M6): a pooled proportion of exactly 0 or 1 gets a Clopper-Pearson 95% interval on its n records (marked with a
dagger; the records are treated as independent) instead of the degenerate bootstrap interval; the former 'decided' column is split into
the status of the row (confirmed, decided, gate, reference) and the hypothesis that the locked rule named.
Round 9 (LEAD_ROUND9 B26, B27): Table 1 keeps 13 rows (one-way rows name the path; row 7, C3-U4 one-way minus, descriptive, from
generated/c3u4_minus_v5.json); the other rows go to generated/tables/table1_more.tex (Appendix D); a boundary proportion's
Clopper-Pearson interval is over the distinct worlds (rule 11), n stays the number of world-seed records.
Round 24 B79 (LEAD_ROUND24 section 4): no hypothesis column (the caption names the status only); the Latent prediction row is the
fifth round's locked L1 statistic (main cells, as locked) with its world-cluster interval, from generated/latent_l1_v5.json (latent_l1_v5.py),
instead of the later pooled ST value.
Round 25 B84 (LEAD_ROUND25 section 4): the one-step gate row of RRR-16 (R_1) moves to table1_more; the Naive step-1 prediction row of
table1_more is the naive agreement of the same locked L1 records (generated/latent_l1_v5.json), with its interval and n.
Round 27 B95 (LEAD_ROUND27 section 5): the readout-indexed steering row moves to table1_more, labelled oracle-indexed; a row that pools a
trained editor over seeds prints the two-level interval of two_level.py (seeds, then worlds) instead of the world-cluster interval.
Round 28 B103 (LEAD_ROUND28 section 5): the latent and naive agreement rows print the two-level interval of latent_l1_v5.py (the cell's operator,
then worlds), as the other pooled rows; the locked world-cluster interval of L1 stays in the seed-ci table (seed_ci.py).
Writes generated/tables/table1.tex, table1_more.tex and records the inputs (SHA256) in generated/tables/manifest.json."""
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
    TL = read('paper/generated/two_level.json')['rows']     # round 27 B95.3: two-level (seeds, then worlds) interval for rows pooled over seeds (two_level.py)
    OW = 'one-way plus $\\Rk{2N}$'
    rows = [  # (label, ST key, status, hypothesis; status of the locked verdict behind the row, codes as in the hypothesis table of Appendix A)
        # round 25 B84: the one-step gate row of RRR-16 moved to table1_more
        ('Closed-form RRR-16, ' + OW, 'RRR16_R2N', 'gate', '--'),
        ('CE editor C1, one-step $R_1$', 'C1_R1', 'decided', 'H-instr'),
        ('CE editor C1, ' + OW, 'C1_R2N', 'decided', 'H-instr'),
        ('Unrolled CE C1-U4, ' + OW, 'C1U4_R2N', 'decided', 'H-shortcut'),
        ('Unrolled CE + $L_2$ C3-U4, ' + OW, 'C3U4_R2N', 'confirmed', '--'),
        ('Unrolled CE + $L_2$ C3-U4, one-way minus $\\Rk{2N}$', 'C3U4_minus_R2N', 'descriptive', '--'),     # LEAD_ROUND9 B26: same editors, minus path
        ('Fundamental frozen $F\\{1\\}$, ' + OW, 'F1_plus_R2N', 'decided', 'H-ms'),
        ('Fundamental frozen $F\\{1\\}$, alternating $\\Rk{2N}$', 'F1_alt_R2N', 'decided', 'H-ms'),
        ('Latent prediction, per-(world, cell) agreement', 'latent_agreement', 'decided', 'H-latent'),
        ('Constant steering vector (mean difference), $R_1$', 'B1a_R1', 'confirmed', 'H-cancel'),
        ('LoReFT, one-step CE, $\\Rk{2}$', 'LoReFTC1_R2', 'confirmed', 'H-objective'),
    ]
    more = [  # B26: the further rows (Appendix D, tab:table1-more); binding R_100 before R_30
        ('Closed-form RRR-16, one-step $R_1$', 'RRR16_R1', 'gate', '--'),       # round 25 B84: moved here from Table 1
        ('Naive step-1 prediction, agreement', 'naive_agreement', 'reference', '--'),
        ('Unseen templates, slot-only S-RRR-16, ' + OW, 'unseen_SRRR16_R2N', 'decided', 'H-general'),
        ('Natural text (WikiText), slot-only S-RRR-16, ' + OW, 'nat_SRRR_R2N', 'decided', 'H-natural'),
        ('Natural text, CE editor C1, $\\Rk{2}$', 'nat_C1_R2', 'decided', 'H-natural'),
        ('Decode and re-encode every step (reference), ' + OW, 'reencode_R2N', 'reference', '--'),
        ('Readout-indexed steering (oracle-indexed: the locked readout picks the vector at each step), ' + OW, 'B1c_R2N', 'confirmed', 'H-state-aware'),   # round 27 B95.2: moved here from Table 1
        ('Binding (bind3), two-layer editor, $\\Rk{100}$ (8 seeds)', 'bind_R100', 'decided', 'H-slow-decay'),
        ('Binding (bind3), two-layer editor, $\\Rk{30}$ (8 seeds)', 'bind_R30', 'decided', 'H-slow-decay'),
    ]
    # LEAD_ROUND11 B41: the C3-U4 minus row is read from the ledger (claims.yaml, CL4 macros CLfourCThreeMinus{Bart,Tfive}Pooled*, whose
    # source is generated/c3u4_minus_v5.json); the json is only checked against it. build_claims.py must run after c3u4_minus_v5.py.
    import yaml
    L4 = {n['macro']: n for c in yaml.safe_load((PAPER / 'claims.yaml').read_text())['claims'] if c['id'] == 'CL4' for n in c['numbers']}
    mv = read('paper/generated/c3u4_minus_v5.json')['rows']
    for bb, tag in (('bart', 'Bart'), ('t5', 'Tfive')):
        g = lambda k: L4[f'CLfourCThreeMinus{tag}Pooled{k}']['value']
        x = dict(value=g(''), n=g('N'), worlds=mv[bb]['worlds'], ci95=[g('Lo'), mv[bb]['ci95'][1] if bb == 't5' else g('Hi')])
        assert abs(x['value'] - mv[bb]['value']) < 1e-12 and x['n'] == mv[bb]['n'], (bb, x, mv[bb])
        st.setdefault(bb, {})['C3U4_minus_R2N'] = x
    f = lambda k: '{:.3f}' if 'agreement' in k else '{:.2f}'
    from scipy.stats import beta
    def cp(k, n):
        return (0.0 if k == 0 else float(beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(beta.ppf(.975, k + 1, n - k)))
    # Round 15 B49 (LEAD_ROUND15 D4): per-seed range from the ledger (claims.yaml, META macros CLseedTabOne..., paper/scripts/seed_ranges.py),
    # shown as "(n; lo--hi)" only in a cell whose seeds differ (lo and hi print differently).
    import seed_ranges as SR
    SEED = {n['macro']: n['value'] for c in yaml.safe_load((PAPER / 'claims.yaml').read_text())['claims'] for n in c.get('numbers', []) if n['macro'].startswith('CLseedTabOne')}
    def nseed(bb, k, n):
        lo, hi = (SEED.get(SR.macro(1, k, bb, e)) for e in ('Lo', 'Hi')) if k in SR.TAB1_KEYS else (None, None)
        if lo is None or f'{lo:.2f}' == f'{hi:.2f}': return f'({n:,})'
        SEEDCELLS.append((k, bb, lo, hi)); return f'({n:,}; {lo:.2f}--{hi:.2f})'
    SEEDCELLS = []; TLUSED = []
    L1 = read('paper/generated/latent_l1_v5.json')['per_backbone']       # round 24 B79: the locked v5 L1 statistic (latent_l1_v5.py)
    for bb in ('bart', 't5'):
        assert L1[bb]['latent'] == p5[bb]['L1']['latent'] and L1[bb]['records'] == p5[bb]['L1']['records'] and L1[bb]['naive'] == p5[bb]['L1']['naive'], bb
    def cell(bb, k):
        if k == 'latent_agreement':
            x = L1[bb]; t = x['two_level']['latent']; return f"{x['latent']:.3f} {fmt_ci(t[0], t[1], nd=3)} ({x['records']:,})"   # round 28 B103: two-level (operator, then world)
        if k == 'naive_agreement':                               # round 25 B84: the same locked L1 records as the latent row
            x = L1[bb]; t = x['two_level']['naive']; return f"{x['naive']:.3f} {fmt_ci(t[0], t[1], nd=3)} ({x['records']:,})"     # round 28 B103: two-level
        x = st.get(bb, {}).get(k)
        if not x: return '--'
        if x['value'] in (0.0, 1.0):                                   # B27 (rule 11): boundary proportion -> Clopper-Pearson over the distinct worlds
            W = x.get('worlds', x['n']); lo, hi = cp(round(x['value'] * W), W)
            return f"{f(k).format(x['value'])} {fmt_ci(lo, hi, x['value'], cp=True)}$^\\dagger$ {nseed(bb, k, x['n'])}"           # B15
        # Round 15 B47 (LEAD_ROUND15 D1): a value strictly between 0 and 1 that would print as 0.00 or 1.00 (e.g. 239/240) keeps its
        # bootstrap interval; value and interval get three decimals (four if still 0.000 / 1.000): common.pnum / pdec.
        nd = 3 if 'agreement' in k else 2; nd = pdec(x['value'], nd)
        ci = x['ci95']
        if f'{bb}/{k}' in TL:                                          # round 27 B95.3
            t = TL[f'{bb}/{k}']; assert abs(t['value'] - x['value']) < 1e-12 and t['n'] == x['n'], (bb, k); ci = t['two_level_ci']; TLUSED.append(f'{bb}/{k}')
        return f"{x['value']:.{nd}f} {fmt_ci(ci[0], ci[1], nd=nd)} {nseed(bb, k, x['n'])}"
    def table(rs, name):
        L = [f'% generated by paper/scripts/table1.py from locked results; do not edit', '\\resizebox{\\linewidth}{!}{%', '\\begin{tabular}{llll}',
             '\\toprule & BART-base & T5Gemma & status \\\\', '& value [95\\% CI] ($n$; seed range) & value [95\\% CI] ($n$; seed range) & \\\\ \\midrule']
        for lab, k, status, hyp in rs:
            L.append(lab + ' & ' + ' & '.join(cell(bb, k) for bb in ('bart', 't5')) + f' & {status} \\\\')   # round 24 B79: no hypothesis column
        L += ['\\bottomrule', '\\end{tabular}}']   # B16: no footnote row in the table; its content is in the caption
        (PAPER / f'generated/tables/{name}.tex').write_text('\n'.join(L) + '\n'); return L
    L = table(rows, 'table1') + table(more, 'table1_more')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man["table1"] = dict(script="paper/scripts/table1.py", inputs={f: sha(f) for f in (ST, 'paper/generated/latent_l1_v5.json', 'paper/generated/c3u4_minus_v5.json', 'paper/claims.yaml', 'paper/generated/two_level.json')}); m.write_text(json.dumps(man, indent=1))
    assert sorted(TLUSED) == sorted(TL), (TLUSED, sorted(TL))
    print('\n'.join(L), flush=True); print('seed ranges shown', SEEDCELLS, 'two-level rows', TLUSED, flush=True)


if __name__ == '__main__':
    main()
