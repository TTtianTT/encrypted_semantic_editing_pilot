"""Figure 5: (a) unrolled CE editors (C1-U4, trained with S <= 4; v4 U unit, BART) - R_k along the one-way plus path: perfect inside
the training horizon, collapse after it; (b) step-1 disagreement D against one-way R_2N per (editor, domain, direction) (v5 L3).
Round 23 B75 (LEAD_ROUND23 section 4): the main-text style of figs/_style.py (STIX serif, every text 8 pt at the printed width, Okabe-Ito
colours), drawn at the text width 6.75 in and 2.2 in high, legends inside the panels; data, curves, labels and annotations unchanged."""
from _style import *
V4 = 'experiments/composability_mechanisms_v3/results/chains.csv'; P5 = 'experiments/composability_mechanisms_v4/results/predictions.json'
H = 1.9         # round 25 B84 (LEAD_ROUND25 section 4): 2.2 -> 1.9 in
DOM_COL = (('compass', OKABE['orange']), ('weekday', OKABE['green']), ('month', OKABE['purple']))
FAM_COL = {'CE': OKABE['vermillion'], 'state': OKABE['blue']}


def chains4(f):
    out = defaultdict(dict)
    with open(REPO / f) as g:
        for r in csv.DictReader(g):
            if r['map'] == 'natural': out[(r['backbone'], r['domain'], r['method'], r['path'].replace('_from_start', ''))][int(r['t'])] = dict(A=float(r['A_t']), R=float(r['R_t']))
    return out


def panel_a(ax, ch, legend_kw=None):
    for d, c in DOM_COL:
        x = seed_median(ch, 'bart', d, 'C1U4', 'plus')
        if x: ax.plot(*x, c=c, lw=1.2, label=f'C1-U4, {d} (seed median)')
    ax.axvline(4, c='grey', lw=.6, ls=':'); ax.set_xlabel('chain length $k$'); ax.set_ylabel('$R_k$'); ax.set_title('(a) unrolled CE, training horizon $S\\leq4$')
    ax.legend(**(legend_kw or {}))


def panel_b(ax, title='(b) $D$ separates the two families', legend_fs=None, legend_kw=None):
    cells = read(P5)['L']['L3']['cells']
    for fam, mk, lab in (('CE', 'o', 'decoder-trained'), ('state', 's', 'state-supervised family')):
        pts = [(v['D'], v['R2N']) for v in cells.values() if v['D'] is not None and (v['family'] == 'CE') == (fam == 'CE')]
        ax.scatter(*zip(*pts), c=FAM_COL[fam], marker=mk, s=10, alpha=.7, lw=0, label=f'{lab}\n({len(pts)} cells)')
    ax.axvline(.5, c='k', ls=':', lw=.6); ax.set_xlabel('step-1 disagreement $D$'); ax.set_ylabel('one-way $R_{2N}$'); ax.set_title(title)
    ax.legend(fontsize=legend_fs, **(legend_kw or {}))


def main():
    require_slurm(); main_style(); ch = chains4(V4)
    fig, axs = plt.subplots(1, 2, figsize=(TEXT_W, H)); fig.subplots_adjust(left=.065, right=.99, bottom=.215, top=.89, wspace=.2)
    panel_a(axs[0], ch, legend_kw=dict(loc='upper right', frameon=False, handlelength=1.6, labelspacing=.3))
    panel_b(axs[1], legend_kw=dict(loc='upper right', frameon=False, handletextpad=.3, labelspacing=.15, borderaxespad=.3))   # round 25 B84: tighter, the note below stays clear
    ax = axs[1]; ce = [v for v in read(P5)['L']['L3']['cells'].values() if v['D'] is not None and v['family'] == 'CE']   # round 9 (B33): self-contained panel
    at = sorted({(v['D'], v['R2N']) for v in ce})
    if len(at) == 1:
        ax.annotate(f'all {len(ce)} decoder-trained cells\n($D={at[0][0]:g}$, $R_{{2N}}={at[0][1]:g}$)', xy=at[0], xytext=(.75, .13), ha='center', arrowprops=dict(arrowstyle='->', lw=.6))
    ax.text(.485, .62, 'flag: $D \\geq 0.5$', rotation=90, va='center', ha='right')   # left of the line: the legend is on the right
    for a in axs: a.set_yticks([0, .5, 1]); a.set_yticklabels(['0', '0.5', '1'])
    save_main(fig, 'fig5', [V4, P5], width=TEXT_W, max_h=H)


if __name__ == '__main__':
    main()
