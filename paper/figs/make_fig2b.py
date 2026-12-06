"""Round 9 (LEAD_ROUND9 B33): not part of the build any more (the main text cites the appendix panel); kept to regenerate figs/fig2b.pdf.
Figure 3 of the main text (round 7 B14): panel (b) of Figure 2 alone, single column - freezing the fundamental F{1} vs every other
plane F_not1, one-way plus path, A_t, both backbones, month (v5 L cells). The two-panel fig2.pdf is kept for the appendix."""
from _style import *
from make_fig2 import V5, panel_b


def main():
    require_slurm(); ch = chains(V5); fig, ax = plt.subplots(1, 1, figsize=(3.3, 2.7))
    panel_b(ax, ch, title='month, one-way plus', legend_fs=5.5)
    ax.legend(fontsize=5.5, loc='upper center', bbox_to_anchor=(0.5, -0.24), ncol=2, frameon=False)   # below the axes: the curves fill the panel
    finish(fig, 'fig2b', [V5])


if __name__ == '__main__':
    main()
