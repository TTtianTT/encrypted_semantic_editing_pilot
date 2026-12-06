"""Figure 5: (a) unrolled CE editors (C1-U4, trained with S <= 4; v4 U unit, BART) - R_k along the one-way plus path: perfect inside
the training horizon, collapse after it; (b) step-1 disagreement D against one-way R_2N per (editor, domain, direction) (v5 L3)."""
from _style import *
V4 = 'experiments/composability_mechanisms_v3/results/chains.csv'; P5 = 'experiments/composability_mechanisms_v4/results/predictions.json'


def chains4(f):
    out = defaultdict(dict)
    with open(REPO / f) as g:
        for r in csv.DictReader(g):
            if r['map'] == 'natural': out[(r['backbone'], r['domain'], r['method'], r['path'].replace('_from_start', ''))][int(r['t'])] = dict(A=float(r['A_t']), R=float(r['R_t']))
    return out


def panel_a(ax, ch):
    for d, c in (('compass', '#ff7f0e'), ('weekday', '#2ca02c'), ('month', '#9467bd')):
        x = seed_median(ch, 'bart', d, 'C1U4', 'plus')
        if x: ax.plot(*x, c=c, label=f'C1-U4, {d} (seed median)')
    ax.axvline(4, c='grey', lw=.6, ls=':'); ax.set_xlabel('chain length $k$'); ax.set_ylabel('$R_k$'); ax.set_title('(a) unrolled CE, training horizon $S\\leq4$'); ax.legend()


def panel_b(ax, title='(b) $D$ separates the two families', legend_fs=None):
    cells = read(P5)['L']['L3']['cells']
    for fam, c, mk, lab in (('CE', '#9467bd', 'o', 'decoder-trained'), ('state', '#2ca02c', 's', 'state-supervised family')):
        pts = [(v['D'], v['R2N']) for v in cells.values() if v['D'] is not None and (v['family'] == 'CE') == (fam == 'CE')]
        ax.scatter(*zip(*pts), c=c, marker=mk, s=10, alpha=.7, label=f'{lab} ({len(pts)} cells)')
    ax.axvline(.5, c='k', ls=':', lw=.6); ax.set_xlabel('step-1 disagreement $D$'); ax.set_ylabel('one-way $R_{2N}$'); ax.set_title(title); ax.legend(fontsize=legend_fs)


def main():
    require_slurm(); ch = chains4(V4); fig, axs = plt.subplots(1, 2, figsize=(7, 2.6))
    panel_a(axs[0], ch); panel_b(axs[1])
    ax = axs[1]; ce = [v for v in read(P5)['L']['L3']['cells'].values() if v['D'] is not None and v['family'] == 'CE']   # round 9 (B33): self-contained panel
    at = sorted({(v['D'], v['R2N']) for v in ce})
    if len(at) == 1:
        ax.annotate(f'all {len(ce)} decoder-trained cells\n($D={at[0][0]:g}$, $R_{{2N}}={at[0][1]:g}$)', xy=at[0], xytext=(.72, .3), fontsize=6.5, ha='center', arrowprops=dict(arrowstyle='->', lw=.6))
    ax.text(.51, .62, 'flag: $D \\geq 0.5$', fontsize=6.5, rotation=90, va='center')
    ax.legend(fontsize=6.5, loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False); axs[0].legend(fontsize=6.5, loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False)
    fig.set_size_inches(7, 3.1)
    finish(fig, 'fig5', [V4, P5])


if __name__ == '__main__':
    main()
