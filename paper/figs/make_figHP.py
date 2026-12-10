"""Figure HP (candidate figure 5; v10 HP, descriptive): along one-way plus chains (2N steps, month), the median over worlds of the per-plane
deviation from the gold code d_k(t) = ||P_k (h_t - c(gold_t))|| / a_k (rows 1-2: RRR-16, C3-U4, C1 and LoReFT-C3U4 on BART and T5Gemma
month), and the distance to the source code q_k(t) (s_k(t) before round 26) = ||P_k (h_t - c(x0))|| / a_k (rows 3-4; added after the lock: C1, TFcyc / TFcycU,
TFinv, CV-best), with the chord 2|sin(pi k t / N)| of a slot that stays at the source (grey, per plane). Colour: harmonic k."""
import numpy as np
from _style import *
HP = {bb: f'experiments/composability_mechanisms_v9/results/hp_{bb}.json' for bb in ('bart', 't5')}
HS = {bb: f'experiments/composability_mechanisms_v9/results/hp_src_{bb}.json' for bb in ('bart', 't5')}
N = 12


def draw(ax, o, field, ref=False):
    ks = sorted(o[field], key=int); cm = plt.get_cmap('viridis')
    for k in ks:
        L = o[field][k]; t = np.arange(1, len(L) + 1); col = cm((int(k) - 1) / max(1, len(ks) - 1))
        ax.plot(t, L, c=col, lw=1, label=f'$k={k}$')
        if ref: ax.plot(t, [2 * abs(np.sin(np.pi * int(k) * x / N)) for x in t], c=col, lw=.6, ls=':', alpha=.7)
    ax.axvline(N, c='grey', lw=.5)


def main():
    require_slurm(); hp = {bb: read(f) for bb, f in HP.items()}; hs = {bb: read(f) for bb, f in HS.items()}
    fig, axs = plt.subplots(4, 4, figsize=(8.2, 8))
    for i, bb in enumerate(('bart', 't5')):
        for j, (name, lab) in enumerate((('RRR16', 'RRR-16'), ('C3U4', 'C3-U4'), ('C1', 'C1'), ('LoReFTC3U4', 'LoReFT-C3U4'))):
            ax = axs[i, j]; o = hp[bb].get(f'month/{name}')
            if o: draw(ax, o, 'median')
            else: ax.text(.5, .5, 'not available', ha='center', transform=ax.transAxes)
            ax.set_title(f'$d_k(t)$: {lab}, {BB_NAME[bb]} month', fontsize=7)
        for j, (names, lab) in enumerate(((['C1'], 'C1'), (['TFcyc', 'TFcycU'], 'TFcyc / TFcycU'), (['TFinv'], 'TFinv'), (['CVbest'], 'CV-best'))):
            ax = axs[2 + i, j]; os_ = [hs[bb][f'month/{n}'] for n in names if f'month/{n}' in hs[bb]]
            if os_:
                draw(ax, os_[0], 's_median', ref=True)
                for o in os_[1:]:
                    for k, L in o['s_median'].items(): ax.plot(range(1, len(L) + 1), L, c=plt.get_cmap('viridis')((int(k) - 1) / 5), lw=1, ls='--')
            else: ax.text(.5, .5, 'not available', ha='center', transform=ax.transAxes)
            ax.set_title(f'$q_k(t)$: {lab}, {BB_NAME[bb]} month', fontsize=7)
    for ax in axs[3]: ax.set_xlabel('step $t$')
    for ax in axs[:, 0]: ax.set_ylabel('median over worlds')
    axs[0, 0].legend(fontsize=5, ncol=2); axs[2, 1].text(.03, .95, 'dashed: TFcycU\ndotted: chord $2|\\sin(\\pi k t/N)|$', transform=axs[2, 1].transAxes, va='top', fontsize=5.5)
    finish(fig, 'figHP', [*HP.values(), *HS.values()])


if __name__ == '__main__':
    main()
