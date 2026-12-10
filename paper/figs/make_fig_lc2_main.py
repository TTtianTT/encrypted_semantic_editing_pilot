"""Round 22 B71 (LEAD_ROUND22 section 4): Figure 4 of the rewrite, figs/fig_lc2_main.pdf: the appendix figure generated/figs/lc2_survival.pdf
(make_lc2_survival.py, kept unchanged) redrawn at one column (3.3 in), its two panels stacked: top, one-way chains to 10N (LC2 b);
bottom, alternating chains to 4N (LC2 a). Same data and the same loaders (the per-step R_k of LC2 (a) recomputed from the shards and checked
against the result files), the same families, colours and medians; every text 8 pt at the printed width.
Round 23 B75 (LEAD_ROUND23 section 4): height 3.0 in; no panel titles, a label inside each panel at the lower left ('one-way, to 10N',
'alternating, to 4N'); one legend for both panels (the unit counts per panel go to generated/fig_lc2_main.json); the family medians are
drawn base operator and learned editors first, then S-RRR on top, thinner and dashed, so that where both stay at 1 (top panel, to about
9N) the S-RRR line lies visibly on the base operator's thicker solid line; the thin unit lines lie under every median."""
import math
import numpy as np
from _style import *
import make_lc2_survival as LC

H = 2.7         # round 25 B84 (LEAD_ROUND25 section 4): 3.0 -> 2.7 in
SR = 'closed-form S-RRR (N-1)'


def panel(ax, units, fams, xmax, label):
    """LC.panel's curves (same units, grid and medians), drawn in the B75 order; returns the unit count per family."""
    grid = np.arange(1, int(xmax * 20) + 1) / 20; counts = {}; med = {}
    for fam in fams:
        us = [u for u in units.values() if u['family'] == fam and u.get('curves')]
        if not us: continue
        G = []
        for u in us:
            R = u['curves']['R']; N = u['N']; assert len(R) == round(xmax * N), (fam, len(R), N)
            ax.plot(np.arange(1, len(R) + 1) / N, R, color=LC.COL[fam], lw=.35, alpha=.4, zorder=1)
            G.append([R[min(len(R), math.ceil(x * N - 1e-9)) - 1] for x in grid])
        counts[fam] = len(us); med[fam] = np.median(G, 0)
    for fam in [f for f in fams if f != SR] + [SR]:              # S-RRR last: on top of the base operator where both are at 1
        if fam not in med: continue
        top = fam == SR
        ax.plot(grid, med[fam], color=LC.COL[fam], lw=1.1 if top else 2.2, ls=(0, (3.5, 1.8)) if top else '-', zorder=6 if top else 3,
                solid_capstyle='butt')
    ax.set_xlim(0, xmax); ax.set_ylim(-.03, 1.04); ax.set_ylabel('$R_k$'); ax.set_yticks([0, .5, 1]); ax.set_yticklabels(['0', '0.5', '1'])
    ax.text(.02, .05, label, transform=ax.transAxes, ha='left', va='bottom', zorder=8, bbox=dict(fc='white', ec='none', pad=1.2, alpha=.85))
    return counts


def main():
    require_slurm(); main_style()
    A, B = {}, {}
    for f in LC.LC2A: A.update(read(f)['units'])
    for f in LC.LC2B: B.update(read(f)['units'])
    files = LC.lc2a_curves(A)
    fig, axs = plt.subplots(2, 1, figsize=(COL_W, H)); fig.subplots_adjust(left=.13, right=.97, top=.84, bottom=.15, hspace=.36)
    cb = panel(axs[0], B, (SR, 'closed-form RRR-16', 'Table-1 C3-U4'), 10, 'one-way, to $10N$')
    ca = panel(axs[1], A, (SR, 'closed-form RRR-16', 'state-supervised'), 4, 'alternating, to $4N$')
    axs[0].set_xticks(range(0, 11, 2)); axs[1].set_xticks(range(0, 5)); axs[1].set_xlabel('step / $N$')
    order = (SR, 'closed-form RRR-16', 'Table-1 C3-U4', 'state-supervised')
    hs = [plt.Line2D([], [], color=LC.COL[f], lw=1.1 if f == SR else 2.2, ls=(0, (3.5, 1.8)) if f == SR else '-') for f in order]
    labs = ['S-RRR ($N-1$)', 'base operator', 'Table 1 C3-U4 (top)', 'state-supervised (bottom)']
    fig.legend(hs, labs, loc='upper left', bbox_to_anchor=(.0, 1.0), ncol=2, frameon=False, handlelength=2.0, columnspacing=1.0, labelspacing=.3, handletextpad=.5)
    rec = dict(note=__doc__, one_way_to_10N_units={LC.NAME[k]: v for k, v in cb.items()}, alternating_to_4N_units={LC.NAME[k]: v for k, v in ca.items()})
    (PAPER / 'generated/fig_lc2_main.json').write_text(json.dumps(rec, indent=1) + '\n')
    print('one-way units', rec['one_way_to_10N_units'], 'alternating units', rec['alternating_to_4N_units'], flush=True)
    save_main(fig, 'fig_lc2_main', LC.LC2A + LC.LC2B, extra=dict(shards=dict(dir=str(LC.SHARDS.relative_to(LC.MAIN)), files=len(files))), max_h=H)


if __name__ == '__main__':
    main()
