"""Round 28 B102 (LEAD_ROUND28 section 5): figs/fig_use.pdf, one column (3.3 x 2.3 in, 8 pt): E1 on Gemma 2 2B (seventeenth round), the
same slot residual asked two ways. Two panels (weekday, month); x: chain step k = 1..2N on the plus path (confirm7); solid: U_k, the share of
worlds whose PREV answer at step k is the state before the edited one (per step); dashed: R_k, COPY chain success (every step 1..k right).
Curves: S-RRR-(N-1), S-RRR-(N-2) (closed form), C3-U4 and C1 (median over seeds 84-86 at each k). Read from the per-path records of
experiments/round27/results/e1_verdicts_gemma.json (e1.py --part analyze); the plotted values are written to generated/fig_use.json.
Not \\input by the lead yet."""
import numpy as np
from _style import *

E1V = 'experiments/round27/results/e1_verdicts_gemma.json'
NST = {'weekday': 7, 'month': 12}
SEEDS = (84, 85, 86)
H = 2.3


def curves(M, d):
    N = NST[d]
    def one(name): s = M[f'{name}/plus']['steps']; return [x['U'] for x in s], [x['R'] for x in s]
    def med(v):
        us, rs = zip(*[one(f'{v}_s{s}') for s in SEEDS]); return list(np.median(us, 0)), list(np.median(rs, 0))
    return {'S-RRR-$(N{-}1)$': one(f'SRRR{N - 1}'), 'S-RRR-$(N{-}2)$': one(f'SRRR{N - 2}'), 'C3-U4 (median)': med('C3U4'), 'C1 (median)': med('C1')}


def main():
    require_slurm(); main_style(); V = read(E1V)['cells']
    COL = [OKABE['blue'], OKABE['sky'], OKABE['green'], OKABE['vermillion']]
    LW = [1.0, 1.0, 2.6, 1.0]; Z = [4, 3, 1, 2]           # C3-U4 wide and underneath: it coincides with S-RRR-(N-1) at 1.00 on most steps
    fig, axes = plt.subplots(1, 2, figsize=(COL_W, H), sharey=True)
    fig.subplots_adjust(left=.13, right=.98, top=.755, bottom=.17, wspace=.08)
    out = {}
    for ax, d in zip(axes, ('weekday', 'month')):
        C = curves(V[d], d); out[d] = {k: dict(U=u, R=r) for k, (u, r) in C.items()}; N = NST[d]; ks = np.arange(1, 2 * N + 1)
        for (lab, (u, r)), col, lw, z in zip(C.items(), COL, LW, Z):
            assert len(u) == 2 * N
            ax.plot(ks, u, color=col, lw=lw, label=lab, zorder=z, alpha=.55 if lw > 2 else 1); ax.plot(ks, r, color=col, lw=lw, ls=(0, (3, 1.5)), zorder=z, alpha=.55 if lw > 2 else 1)
        ax.set_xlim(.5, 2 * N + .5); ax.set_xticks([1, N, 2 * N]); ax.set_ylim(-.04, 1.04); ax.set_yticks([0, .5, 1]); ax.set_yticklabels(['0', '0.5', '1'])
        ax.set_title(f'{d} ($N = {N}$)', pad=2); ax.set_xlabel('step $k$', labelpad=1); ax.grid(axis='y', lw=.4, color='#cccccc')
    axes[0].set_ylabel('share of worlds', labelpad=2)
    h, l = axes[0].get_legend_handles_labels()
    from matplotlib.lines import Line2D
    h += [Line2D([], [], color='k', lw=1.1), Line2D([], [], color='k', lw=1.1, ls=(0, (3, 1.5)))]; l += ['$U_k$ (PREV)', '$R_k$ (COPY)']
    fig.legend(h, l, loc='upper center', ncol=3, frameon=False, bbox_to_anchor=(.55, 1.01), handlelength=1.8, columnspacing=.9, handletextpad=.4, borderaxespad=.1)
    (PAPER / 'generated/fig_use.json').write_text(json.dumps(dict(note=__doc__, curves=out), indent=1) + '\n')
    save_main(fig, 'fig_use', [E1V], max_h=H)


if __name__ == '__main__':
    main()
