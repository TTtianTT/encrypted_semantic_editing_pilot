"""Figure 2 of the main text (round 7 B14): one row of four panels of Figure 4 (BART-base month and hour, T5Gemma month and hour), full
width, about half the height; one-way plus R_2N against the rank for RRR-r (all tokens) and S-RRR-r (slot), same confirmation worlds per
panel, vertical line at N - 1, FF-r overlaid on hour. The eight-panel fig4.pdf is kept for the appendix."""
from _style import *
from make_fig4 import P10, P5, panel

PANELS = (('bart', 'month'), ('bart', 'hour'), ('t5', 'month'), ('t5', 'hour'))


def main():
    require_slurm(); rk = read(P10)['RK']; L = read(P5)['L']['cells']
    fig, axs = plt.subplots(1, 4, figsize=(8, 2.15), sharey=True)
    for j, (bb, d) in enumerate(PANELS): panel(axs[j], rk, L, bb, d, xlabel=True, ylabel=j == 0, ff_note_fs=5)
    axs[1].legend(fontsize=5.5, loc='lower right')
    finish(fig, 'fig4_main', [P10, P5])


if __name__ == '__main__':
    main()
