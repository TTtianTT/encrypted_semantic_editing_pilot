"""Round 22 B71 (LEAD_ROUND22 section 4): Figure 4 of the rewrite, figs/fig_lc2_main.pdf: the appendix figure generated/figs/lc2_survival.pdf
(make_lc2_survival.py, kept unchanged) redrawn at one column (3.3 in), its two panels stacked: top, one-way chains to 10N (LC2 b);
bottom, alternating chains to 4N (LC2 a). Same data and the same loaders (the per-step R_k of LC2 (a) recomputed from the shards and checked
against the result files), the same families, colours and medians; every text 8 pt at the printed width."""
import numpy as np
from _style import *
import make_lc2_survival as LC


def main():
    require_slurm(); main_style(); LC.FS = 8
    A, B = {}, {}
    for f in LC.LC2A: A.update(read(f)['units'])
    for f in LC.LC2B: B.update(read(f)['units'])
    files = LC.lc2a_curves(A)
    fig, axs = plt.subplots(2, 1, figsize=(COL_W, 4.3)); fig.subplots_adjust(left=.15, right=.97, top=.95, bottom=.10, hspace=.55)
    LC.panel(axs[0], B, ('closed-form S-RRR (N-1)', 'closed-form RRR-16', 'Table-1 C3-U4'), 10, 'one-way chains to $10N$')
    LC.panel(axs[1], A, ('closed-form S-RRR (N-1)', 'closed-form RRR-16', 'state-supervised'), 4, 'alternating chains to $4N$')
    for ax in axs:
        lg = ax.get_legend(); lg.set_loc('lower left'); [t.set_fontsize(8) for t in lg.get_texts()]
        ax.set_yticks([0, .5, 1])
    print('LC2 b units', len(B), 'LC2 a units with curves', sum(1 for u in A.values() if u.get('curves')), flush=True)
    save_main(fig, 'fig_lc2_main', LC.LC2A + LC.LC2B, extra=dict(shards=dict(dir=str(LC.SHARDS.relative_to(LC.MAIN)), files=len(files))))


if __name__ == '__main__':
    main()
