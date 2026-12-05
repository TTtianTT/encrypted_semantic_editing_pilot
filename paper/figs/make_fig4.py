"""Figure 4 (redrawn after v10, INTEGRATION_v10 section 4; round 7 B9: legend names RRR-r / S-RRR-r, no round labels): one-way plus R_2N against the rank, 2 backbones x 4 domains. Lines: v10 RK-full
(full-sequence reduced-rank fit) and RK-slot (fit on the slot only), same confirmation worlds per panel; vertical line at N - 1. The v5
fundamental-first FF-r is overlaid only in hour and compass8, where the v10 worlds are the v5 worlds (v10 refit and redecoded them); in
weekday and month the worlds differ and FF-r is not drawn."""
from _style import *
P10 = 'experiments/composability_mechanisms_v9/results/predictions.json'; P5 = 'experiments/composability_mechanisms_v4/results/predictions.json'
DOMS = ('weekday', 'month', 'hour', 'compass8')


def panel(ax, rk, L, bb, d, xlabel=True, ylabel=True, ff_note_fs=5.5):
    v = rk[f'{bb}/{d}']; N = v['N']; c = v['cells']
    for fit, ls, mk, lab in (('full', '-', 'o', 'RRR-$r$ (all tokens)'), ('slot', '--', 's', 'S-RRR-$r$ (slot)')):
        pts = sorted((int(k[len('RK' + fit):]), x['R2N']) for k, x in c.items() if k.startswith('RK' + fit))
        ax.plot(*zip(*pts), c=BB_COL[bb], ls=ls, marker=mk, ms=3, label=lab)
    if d in ('hour', 'compass8'):
        ff = sorted((int(k.split('/')[3][2:]), x['obs_rate']) for k, x in L.items() if k.startswith(f'L/{bb}/{d}/FF') and k.endswith('/plus') and k.split('/')[3][2:].isdigit())
        if ff: ax.plot(*zip(*ff), c='grey', ls=':', marker='^', ms=3, label='FF-$r$ (same worlds)')
    else:
        ax.text(.97, .5, 'FF-$r$ not drawn:\nother worlds', transform=ax.transAxes, ha='right', va='center', fontsize=ff_note_fs, color='grey')
    ax.axvline(N - 1, c='k', lw=.6, ls='-.'); ax.set_title(f'{BB_NAME[bb]}, {d} ($N={N}$)')
    if xlabel: ax.set_xlabel('rank $r$')
    if ylabel: ax.set_ylabel('one-way plus $R_{2N}$')


def main():
    require_slurm(); rk = read(P10)['RK']; L = read(P5)['L']['cells']
    fig, axs = plt.subplots(2, 4, figsize=(8, 4.2), sharey=True)
    for i, bb in enumerate(('bart', 't5')):
        for j, d in enumerate(DOMS): panel(axs[i, j], rk, L, bb, d, xlabel=i == 1, ylabel=j == 0)
        axs[i, 2].legend(fontsize=5.5, loc='lower right')
    finish(fig, 'fig4', [P10, P5])


if __name__ == '__main__':
    main()
