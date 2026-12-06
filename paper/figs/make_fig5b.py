"""Round 9 (LEAD_ROUND9 B33): not part of the build any more (the main text cites the appendix panel); kept to regenerate figs/fig5b.pdf.
Figure 4 of the main text (round 7 B14): panel (b) of Figure 5 alone, single column - step-1 disagreement D against one-way R_2N per
(editor, domain, direction) (v5 L3). The two-panel fig5.pdf is kept for the appendix."""
from _style import *
from make_fig5 import P5, panel_b


def main():
    require_slurm(); fig, ax = plt.subplots(1, 1, figsize=(3.3, 2.3))
    panel_b(ax, title='$D$ separates the two families', legend_fs=6)
    finish(fig, 'fig5b', [P5])


if __name__ == '__main__':
    main()
