"""Figure 2: (a) rank-deficient RRR (BART month, r = N - 4 .. N - 2, v5 L grid): per-step A_t on the one-way plus path (revival at t = N)
and the alternating path; (b) freezing the fundamental F{1} vs every other plane F_not1, plus path, A_t, both backbones (v5 L cells).
Round 23 B75 (LEAD_ROUND23 section 4): the main-text style of figs/_style.py (STIX serif, every text 8 pt at the printed width, Okabe-Ito
colours), drawn at the text width 6.75 in and 2.0 in high; each panel's legend beside it, split into colour (rank; backbone) and line style
(path; frozen planes). Data and curves unchanged."""
from _style import *
V5 = 'experiments/composability_mechanisms_v4/results/chains.csv'
H = 2.0
RANK_COL = ((8, OKABE['sky']), (9, OKABE['blue']), (10, OKABE['black']))
B_COL = {'bart': OKABE['blue'], 't5': OKABE['vermillion']}
PATH_LS = (('plus', '-', 'one-way plus'), ('alt', ':', 'alternating'))
FREEZE_LS = (('F_{1}', '-', 'freeze fundamental\n$F_{\\{1\\}}$'), ('F_not1', '--', 'freeze all others\n$F_{\\neg 1}$'))


def panel_a(ax, ch):
    for r, c in RANK_COL:
        for path, ls, lab in PATH_LS:
            x = curve(ch, ('bart', 'month', f'RRR{r}', path), 'A')
            if x: ax.plot(*x, c=c, ls=ls, lw=1.1, label=f'RRR-{r}, {lab}')
    ax.axvline(12, c='grey', lw=.6); ax.set_xlabel('step $t$'); ax.set_ylabel('$A_t$'); ax.set_title('(a) BART month, rank below $N-1=11$')


def panel_b(ax, ch, title="(b) month, one-way plus", legend_fs=None):
    for bb in ('bart', 't5'):
        for m, ls, lab in FREEZE_LS:
            x = curve(ch, (bb, 'month', m, 'plus'), 'A')
            if x: ax.plot(*x, c=B_COL[bb], ls=ls, lw=1.1, label=f'{BB_NAME[bb]}, {lab.replace(chr(10), " ")}')
    ax.set_xlabel('step $t$'); ax.set_ylabel('$A_t$'); ax.set_title(title)
    if legend_fs: ax.legend(fontsize=legend_fs)


def side_legend(ax, cols, styles):
    hs = [plt.Line2D([], [], color=c, lw=1.4) for _, c in cols] + [plt.Line2D([], [], color='#666666', ls=ls, lw=1.1) for ls, _ in styles]
    ax.legend(hs, [l for l, _ in cols] + [l for _, l in styles], loc='center left', bbox_to_anchor=(1.02, .5), frameon=False, handlelength=1.6, handletextpad=.5, labelspacing=.45, borderaxespad=0)


def main():
    require_slurm(); main_style(); ch = chains(V5)
    fig = plt.figure(figsize=(TEXT_W, H))
    axa = fig.add_axes([.06, .2, .25, .68]); axb = fig.add_axes([.555, .2, .25, .68])
    panel_a(axa, ch); panel_b(axb, ch)
    side_legend(axa, [(f'RRR-{r}', c) for r, c in RANK_COL], [(ls, lab) for _, ls, lab in PATH_LS])
    side_legend(axb, [(BB_NAME[bb], B_COL[bb]) for bb in ('bart', 't5')], [(ls, lab) for _, ls, lab in FREEZE_LS])
    for a in (axa, axb): a.set_ylim(-.03, 1.04); a.set_yticks([0, .5, 1]); a.set_yticklabels(['0', '0.5', '1'])
    save_main(fig, 'fig2', [V5], width=TEXT_W, max_h=H)


if __name__ == '__main__':
    main()
