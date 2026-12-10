"""Round 22 B71 (LEAD_ROUND22 section 4): Figure 2 of the rewrite, figs/fig_write.pdf, one column (3.3 in): where the learned editors write,
and what that does to their chains.
Rows (10): editor x backbone, editors C1 (all tokens, 'C1-all'), C1-ctx, C1-slot (fifteenth round, sl_<bb>.json), C3-U4-slot (fifteenth round,
ss_<bb>.json, kind 'SS') and SS-P (sixteenth round, ssp_<bb>.json), backbones BART-base and T5Gemma; every editor has 2 domains (weekday,
month) x 3 seeds (65-67), all admitted.
Left: horizontal stacked bar of the first-step write shares 'wl' (slot inside the span of the clean codes, slot outside it, context tokens;
they sum to 1), mean over the 6 (domain, seed) units. Right: dot plot on [0, 1] in the same rows: filled = one-way R_2N, the plus and minus
chains pooled over the 6 units (each chain has the same number of worlds, so the pooled value is the mean of the 12 chain values); open =
alternating R_2N pooled over the 6 units. Every unit's values are written to generated/fig_write.json (per seed, with the number of units at
>= 0.90)."""
import numpy as np
from _style import *

E15, E16 = 'experiments/composability_mechanisms_v14/results', 'experiments/composability_mechanisms_v15/results'
SRC = {('C1 (all tokens)', 'C1-all'): 'sl', ('C1-ctx', 'C1-ctx'): 'sl', ('C1-slot', 'C1-slot'): 'sl', ('C3-U4-slot', 'SS'): 'ss', ('SS-P', 'SS-P'): 'ssp'}
FILE = {'sl': E15 + '/sl_{bb}.json', 'ss': E15 + '/ss_{bb}.json', 'ssp': E16 + '/ssp_{bb}.json'}
BBS = (('bart', 'BART-base'), ('t5', 'T5Gemma'))
PARTS = (('slot_in_plane', 'slot, in the span', OKABE['blue']), ('slot_off_plane', 'slot, off the span', OKABE['vermillion']),
         ('context', 'context tokens', OKABE['orange']))
H = 2.6         # round 25 B84 (LEAD_ROUND25 section 4): 2.9 -> 2.6 in, the legend in one row


def main():
    require_slurm(); main_style(); rows = []; inputs = set()
    for (label, kind), src in SRC.items():
        for bb, bname in BBS:
            f = FILE[src].format(bb=bb); inputs.add(f); eds = [e for e in read(f)['editors'].values() if e['kind'] == kind]
            assert len(eds) == 6 and all(e['admitted'] for e in eds), (f, kind, len(eds))
            units = [dict(domain=e['domain'], seed=e['seed'], wl=e['wl'], plus=e['chains']['plus']['R2N'], minus=e['chains']['minus']['R2N'], alt=e['chains']['alt']['R2N'])
                     for e in sorted(eds, key=lambda e: (e['domain'], e['seed']))]
            for u in units: assert abs(sum(u['wl'].values()) - 1) < 1e-2, u    # the stored shares sum to 1 up to ~2e-4; plotted as stored
            one = [u[p] for u in units for p in ('plus', 'minus')]
            rows.append(dict(editor=label, kind=kind, backbone=bb, label=f'{label}, {bname}', units=units,
                             wl={k: float(np.mean([u['wl'][k] for u in units])) for k, _, _ in PARTS}, oneway=float(np.mean(one)), alt=float(np.mean([u['alt'] for u in units])),
                             units_oneway_both_ge_090=sum(min(u['plus'], u['minus']) >= .9 for u in units), units_alt_ge_090=sum(u['alt'] >= .9 for u in units)))
    dev = max(abs(sum(u['wl'].values()) - 1) for r in rows for u in r['units'])
    (PAPER / 'generated/fig_write.json').write_text(json.dumps(dict(note=__doc__, max_abs_share_sum_minus_1=dev, rows=rows), indent=1) + '\n')
    print('largest |sum of the three shares - 1| over units', dev, flush=True)
    for r in rows:
        print(r['label'], {k: round(v, 3) for k, v in r['wl'].items()}, 'one-way', round(r['oneway'], 3), 'alt', round(r['alt'], 3),
              'units one-way>=.9', r['units_oneway_both_ge_090'], 'alt>=.9', r['units_alt_ge_090'], flush=True)
    fig, (a, b) = plt.subplots(1, 2, figsize=(COL_W, H), sharey=True, gridspec_kw=dict(width_ratios=[1.3, 1], wspace=.24))   # round 23 B75: wider gap, so the left '1' and the right '0' stay apart
    fig.subplots_adjust(left=.335, right=.975, top=.835, bottom=.15)   # round 25 B84: 2.6 in high, legend in one row
    y = -np.array([i + .6 * (i // 2) for i in range(len(rows))])                          # a gap between editors
    left = np.zeros(len(rows))
    for k, lab, col in PARTS:
        v = np.array([r['wl'][k] for r in rows]); a.barh(y, v, left=left, height=.8, color=col, label=lab, lw=0); left += v
    a.set_xlim(0, 1); a.set_xticks([0, .5, 1]); a.set_xticklabels(['0', '0.5', '1']); a.set_xlabel('share of the first write')
    a.set_yticks(y); a.set_yticklabels(['BART' if r['backbone'] == 'bart' else 'T5G' for r in rows]); a.tick_params(axis='y', length=0, pad=2)
    for i in range(0, len(rows), 2):                                                      # editor name once per pair of rows
        a.annotate(rows[i]['editor'].replace(' (all tokens)', '\n(all tokens)'), xy=(0, (y[i] + y[i + 1]) / 2), xycoords=('axes fraction', 'data'),
                   xytext=(-27, 0), textcoords='offset points', ha='right', va='center')
    a.set_title('where the edit writes', pad=3)
    b.plot([r['alt'] for r in rows], y, ls='none', marker='o', ms=5.5, mfc='white', mec=OKABE['black'], mew=.9, label='alternating')
    b.plot([r['oneway'] for r in rows], y, ls='none', marker='o', ms=3.2, color=OKABE['black'], label='one-way')
    b.set_xlim(-.06, 1.06); b.set_xticks([0, .5, 1]); b.set_xticklabels(['0', '0.5', '1']); b.set_xlabel('$R_{2N}$'); b.grid(axis='x', lw=.4, color='#cccccc')
    b.set_title('chains of $2N$ steps', pad=3); b.tick_params(axis='y', length=0)
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = b.get_legend_handles_labels()
    # round 25 B84: the five entries do not fit one row at 8 pt (4.37 in of 3.3); the write shares in one row above, the two chain markers
    # inside the right panel, upper right (empty: the top six rows have R_2N = 0)
    lg = fig.legend(h1, l1, loc='upper center', ncol=3, frameon=False, bbox_to_anchor=(.5, 1.0), handlelength=1.0, columnspacing=.8, handletextpad=.3)
    b.legend(h2[::-1], l2[::-1], loc='upper right', frameon=False, handlelength=.8, handletextpad=.3, labelspacing=.25, borderaxespad=.2)
    fig.canvas.draw(); bb = lg.get_window_extent().transformed(fig.dpi_scale_trans.inverted()); print('legend width in', round(bb.width, 3), 'of', COL_W, flush=True)
    assert bb.x0 >= -1e-3 and bb.x1 <= COL_W + 1e-3, (bb.x0, bb.x1)
    save_main(fig, 'fig_write', sorted(inputs), max_h=H)


if __name__ == '__main__':
    main()
