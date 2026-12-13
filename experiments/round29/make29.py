"""Round 29 figures (vector PDF, one column 3.3 in, 8 pt, Okabe-Ito; the paper's _style.main_style) and LaTeX tables, from the round-29
result files only. Writes experiments/round29/figs/*.pdf, figs/*.tex, figs/manifest.json (input SHA-256); PNG previews to $PREVIEW_DIR.
Skips any part whose results do not exist yet."""
import gzip
import os
from lib29 import *
sys.path.insert(0, str(R29.parents[1] / 'paper/figs'))
import _style as ST                       # noqa: E402
import matplotlib.pyplot as plt           # noqa: E402

FIGD = R29 / 'figs'; FIGD.mkdir(exist_ok=True); MAN = {}; O = ST.OKABE
PREV = os.environ.get('PREVIEW_DIR')


def out(fig, name, inputs):
    fig.savefig(FIGD / f'{name}.pdf'); MAN[name] = {str(Path(f).relative_to(R29)): sha(f) for f in inputs}
    if PREV: fig.savefig(Path(PREV) / f'{name}.png', dpi=200)
    plt.close(fig); print('wrote', name, flush=True)


def fig_sweep():
    g = R29 / 'results/a29_gate_gemma.json'
    if not g.exists(): return
    G = read(g); ST.main_style(); fig, axs = plt.subplots(1, 2, figsize=(ST.COL_W, 2.1), sharey=True)
    for ax, d in zip(axs, ('weekday', 'month')):
        sw = G['domains'][d].get('sweep')
        if not sw: continue
        L = [int(l) for l in sw['by_layer']]; R = [sw['by_layer'][str(l)]['rates'] for l in L]
        src = [sw['by_layer'][str(l)]['classes']['LKA'].get('source', 0) / sum(sw['by_layer'][str(l)]['classes']['LKA'].values()) for l in L]
        ax.plot(L, [r['COPY'] for r in R], color=O['blue'], lw=1, label='COPY'); ax.plot(L, [r['PREV'] for r in R], color=O['green'], lw=1, ls=(0, (3, 1.5)), label='PREV')
        ax.plot(L, [r['joint_LK'] for r in R], color=O['vermillion'], lw=1.4, marker='o', ms=2, label='lookup (both tables)')
        ax.plot(L, src, color=O['orange'], lw=1, ls=':', label='lookup = source code')
        ax.axvline(G['domains'][d]['layer'], color='0.6', lw=.6); ax.set_title(d); ax.set_xlabel('patch layer $\\ell$'); ax.set_ylim(-.03, 1.03)
    axs[0].set_ylabel('dev accuracy / share'); fig.legend(*axs[0].get_legend_handles_labels(), loc='upper center', ncol=2, frameon=False, fontsize=7)
    fig.subplots_adjust(left=.14, right=.98, top=.70, bottom=.19, wspace=.08); out(fig, 'fig29_sweep', [g])


def a_summary(tag):
    f = R29 / f'results/a29_verdicts_{tag}.json'
    return (read(f), f) if f.exists() else (None, f)


def fig_a(tag):
    V, f = a_summary(tag)
    if V is None: return
    ST.main_style(); doms = list(V['domains']); fig, axs = plt.subplots(1, len(doms), figsize=(ST.COL_W, 2.5), sharey=True, squeeze=False); axs = axs[0]
    for ax, d in zip(axs, doms):
        c = V['domains'][d]['cells']; N = len(S.states(d)); seeds = lib27d.SEEDS[V['model']]
        med = lambda stem, key: np.median([[s[key] for s in c[f'{stem}_s{x}/plus']] for x in seeds], 0)
        K = np.arange(1, 2 * N + 1)
        for lab, ys, col in ((f'S-RRR-$(N{{-}}1)$', [s['M1'] for s in c[f'SRRR{N - 1}/plus']], O['blue']), (f'S-RRR-$(N{{-}}2)$', [s['M1'] for s in c[f'SRRR{N - 2}/plus']], O['sky']),
                             ('C3-U4 (median)', med('C3U4', 'M1'), O['green']), ('C1 (median)', med('C1', 'M1'), O['vermillion'])):
            ax.plot(K, ys, color=col, lw=1.1, label=lab)
        ax.plot(K, med('C1', 'COPY'), color=O['vermillion'], lw=.8, ls=(0, (3, 1.5)), label='C1 COPY (median)')
        ax.set_title(d); ax.set_xlabel('step $k$'); ax.set_ylim(-.03, 1.03)
    axs[0].set_ylabel('$M1_k$ (COPY and both lookups)'); fig.legend(*axs[0].get_legend_handles_labels(), loc='upper center', ncol=2, frameon=False, fontsize=7)
    fig.subplots_adjust(left=.14, right=.98, top=.64, bottom=.17, wspace=.08); out(fig, f'fig29_a_{tag}', [f])


def fig_b():
    f = R29 / 'results/b29_verdicts.json'
    if not f.exists(): return
    V = read(f); ST.main_style(); fig, axs = plt.subplots(1, 2, figsize=(ST.COL_W, 2.1))
    for ax, m, lab in zip(axs, ('J2N', 'R2N'), ('$J_{2N}$ (COPY, PREV, NEXT)', '$R_{2N}$ (COPY)')):
        per = V['by_checkpoint']['1200']['per_seed']
        for x, (arms, col) in enumerate(((('C1', 'C3'), O['vermillion']), (('C1U4', 'C3U4'), O['green']))):
            for j, a in enumerate(arms):
                ys = [v[m] for v in per[a].values()]; xs = [j + .04 * (i - 1) for i in range(len(ys))]
                ax.scatter(xs, ys, s=6, color=col, zorder=3)
            ax.plot([0, 1], [np.mean([v[m] for v in per[arms[0]].values()]), np.mean([v[m] for v in per[arms[1]].values()])], color=col, lw=1.2,
                    label='horizon 1' if x == 0 else 'horizon 1--4')
        ax.set_xticks([0, 1]); ax.set_xticklabels(['CE only', 'CE + L2']); ax.set_ylim(-.03, 1.03); ax.set_title(lab); ax.set_xlim(-.3, 1.3)
    fig.legend(*axs[0].get_legend_handles_labels(), loc='upper center', ncol=2, frameon=False); fig.subplots_adjust(left=.12, right=.98, top=.76, bottom=.14, wspace=.35)
    out(fig, 'fig29_b', [f])


def fig_c():
    f = R29 / 'results/c29_verdicts_confirm7.json'; g = R29 / 'results/c29_fit.json'   # Amendment 2: decoded on confirm7
    if not f.exists(): return
    V = read(f); ST.main_style(); fig, ax = plt.subplots(figsize=(ST.COL_W, 2.2)); s = list(range(1, 7))
    ax.plot(s, [V['C3'][str(x)]['r_min'] for x in s], color='0.3', lw=1, marker='s', ms=3, label='theory $N-\\gcd(N,s)$')
    ax.plot(s, [V['C3'][str(x)]['r_dec'] or 13 for x in s], color=O['blue'], lw=1.2, marker='o', ms=3, label='BART decode threshold')
    ax.plot(s, [V['C3'][str(x)]['r_fit'] or 13 for x in s], color=O['orange'], lw=1, ls=(0, (3, 1.5)), marker='^', ms=3, label='fit residual $\\leq$ 5%')
    pr = {int(k.split('_g')[1]): v for k, v in V['maps'].items() if k.startswith('perm')}
    ax.scatter([x for x in s if math_gcd(12, x) in pr], [pr[math_gcd(12, x)]['r_dec'] or 13 for x in s if math_gcd(12, x) in pr], marker='x', s=14, color=O['vermillion'],
               label='random perm., same cycle type', zorder=4)
    lo = min(int(r) for r in V['maps']['s6']['by_rank']); cen = [x for x in s if V['C3'][str(x)]['r_dec'] == lo]
    ax.scatter(cen, [lo - .35] * len(cen), marker='v', s=10, color=O['blue'], zorder=4)   # censored: passes at the smallest tested rank
    ax.set_xlabel('shift $s$ (month, $N=12$)'); ax.set_ylabel('rank'); ax.set_ylim(3.5, 13.5); ax.set_yticks([4, 6, 8, 10, 12]); ax.legend(frameon=False, fontsize=6.5, loc='lower left')
    fig.subplots_adjust(left=.13, right=.98, top=.97, bottom=.18); out(fig, 'fig29_c', [f, g])


def math_gcd(a, b):
    import math; return math.gcd(a, b)


def main():
    require_slurm(); fig_sweep()
    for tag in ('gemma', 'gemma_A2', 'qwen3_32b', 'qwen3_32b_A2'): fig_a(tag)
    fig_b(); fig_c(); man = FIGD / 'manifest.json'; old = read(man) if man.exists() else {}; old.update(MAN); dump(man, old)


if __name__ == '__main__':
    main()
