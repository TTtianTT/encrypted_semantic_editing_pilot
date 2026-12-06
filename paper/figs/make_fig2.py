"""Figure 2: (a) rank-deficient RRR (BART month, r = N - 4 .. N - 2, v5 L grid): per-step A_t on the one-way plus path (revival at t = N)
and the alternating path; (b) freezing the fundamental F{1} vs every other plane F_not1, plus path, A_t, both backbones (v5 L cells)."""
from _style import *
V5 = 'experiments/composability_mechanisms_v4/results/chains.csv'


def panel_a(ax, ch):
    for r, c in ((8, '#c6dbef'), (9, '#6baed6'), (10, '#08519c')):
        for path, ls in (('plus', '-'), ('alt', ':')):
            x = curve(ch, ('bart', 'month', f'RRR{r}', path), 'A')
            if x: ax.plot(*x, c=c, ls=ls, label=f'RRR-{r}, {"one-way plus" if path == "plus" else "alternating"}')
    ax.axvline(12, c='grey', lw=.6); ax.set_xlabel('step $t$'); ax.set_ylabel('$A_t$'); ax.set_title('(a) BART month, rank below $N-1=11$'); ax.legend(fontsize=5.5)


def panel_b(ax, ch, title="(b) month, one-way plus", legend_fs=7.5):
    for bb in ('bart', 't5'):
        for m, ls in (('F_{1}', '-'), ('F_not1', '--')):
            x = curve(ch, (bb, 'month', m, 'plus'), 'A')
            if x: ax.plot(*x, c=BB_COL[bb], ls=ls, label=f'{BB_NAME[bb]}, {"freeze fundamental $F_{\\{1\\}}$" if m == "F_{1}" else "freeze all others $F_{\\neg 1}$"}')
    ax.set_xlabel('step $t$'); ax.set_ylabel('$A_t$'); ax.set_title(title); ax.legend(fontsize=legend_fs)


def main():
    require_slurm(); ch = chains(V5); fig, axs = plt.subplots(1, 2, figsize=(7, 3.1))
    panel_a(axs[0], ch); panel_b(axs[1], ch)
    for ax, nc in zip(axs, (2, 1)):   # round 9 (B33): legends below the axes, so that the curves of each panel stay visible on their own
        ax.legend(fontsize=6.5, loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=nc, frameon=False, columnspacing=1.0, handlelength=1.8)
    finish(fig, 'fig2', [V5])


if __name__ == '__main__':
    main()
