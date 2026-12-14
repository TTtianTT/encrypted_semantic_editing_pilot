"""Round 30 v1: figs/fig_reuse.pdf, the paper's Figure 1 (full width, 6.75 in, 8 pt). The eighteenth round, units A (Qwen3 32B, layer 28,
weekday) and A' (Gemma 2 2B, layer 5, weekday and month); confirm29, 160 worlds, plus path.
(a) One real world (its id is written to generated/fig_reuse.json and printed in the caption): the decoded outputs of C1 (seed 87) and of
    the closed-form S-RRR-6 after one edit Monday -> Tuesday, read by COPY and by two lookups with different random codebooks. The
    codebook rows shown are the ones the outputs refer to; the arrows and boxes are a schematic.
(b) M1 (COPY, LKA and LKB all right from the one edited vector, step 1) per editor and cell; bars: mean over seeds (single bar for the
    closed form and the clean target); dots: seeds. COPY at step 1 is 1.00 for every editor shown (generated/r29_audit.json).
(c, d) Mbar_k (all three readers right at every step 1..k) on Qwen3 32B weekday and Gemma 2 2B weekday; C1's R_k (COPY only) dashed.
Read only from paper/generated/r29_audit.json (r29_audit.py) and the run file for the example texts."""
import numpy as np
from matplotlib.patches import FancyBboxPatch
from _style import *

AUD = 'paper/generated/r29_audit.json'
QRUN = 'experiments/round29/results/a29_run_qwen3_32b.json.gz'
CELLS = [('qwen3_32b/weekday', 'Qwen\nweekday'), ('gemma_A2/weekday', 'Gemma\nweekday'), ('gemma_A2/month', 'Gemma\nmonth')]
H = 2.2
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def example():
    """first world (file order) with start Monday where C1 s87 copies Tuesday but its LKA answer is the source code, and S-RRR-6 gets all three."""
    run = read(QRUN); c1 = run['weekday/C1_s87/plus']; sr = run['weekday/SRRR6/plus']
    for i, (wid, x0) in enumerate(zip(c1['world_ids'], c1['start'])):
        a, b = c1['steps'][0]['recs'], sr['steps'][0]['recs']
        if x0 == 0 and a['COPY'][i]['ok'] and a['LKA'][i]['cls'] == 'source' and not a['LKB'][i]['ok'] and all(b[t][i]['ok'] for t in ('COPY', 'LKA', 'LKB')):
            return dict(world_id=wid, sentence=b['COPY'][i]['text'], copy_c1=a['COPY'][i]['text'], copy_srrr=b['COPY'][i]['text'],
                        lka=dict(c1=a['LKA'][i]['ans'], srrr=b['LKA'][i]['ans']), lkb=dict(c1=a['LKB'][i]['ans'], srrr=b['LKB'][i]['ans']),
                        lka_c1_cls=a['LKA'][i]['cls'], lkb_c1_cls=a['LKB'][i]['cls'])
    raise RuntimeError('no example world')


def panel_a(ax, ex):
    ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    src = ex['sentence'].replace('Tuesday', 'Monday').split('. ')[0] + '.'
    SYM = dict(fontfamily='DejaVu Sans', fontsize=8)
    ax.text(0, 1, '(a)', fontweight='bold', va='top'); ax.text(.08, 1, f'“{src}”', va='top')
    ax.text(.08, .89, 'one edit of the slot: Monday $\\rightarrow$ Tuesday; the same', va='top', color='#444444')
    ax.text(.08, .79, 'edited vector goes to three readers', va='top', color='#444444')
    ax.text(.625, .64, 'C1', ha='center', fontweight='bold'); ax.text(.885, .64, 'S-RRR-6', ha='center', fontweight='bold')
    rows = [('repeat the sentence', 'Tuesday.', 'Tuesday.', True, True),
            (f'table A (Tuesday = {ex["lka"]["srrr"]})', f'“{ex["lka"]["c1"]}”', f'“{ex["lka"]["srrr"]}”', False, True),
            (f'table B (Tuesday = {ex["lkb"]["srrr"]})', f'“{ex["lkb"]["c1"]}”', f'“{ex["lkb"]["srrr"]}”', False, True)]
    for j, (lab, a, b, oka, okb) in enumerate(rows):
        y = .50 - j * .15
        ax.add_patch(FancyBboxPatch((.015, y - .056), .43, .112, boxstyle='round,pad=0.004,rounding_size=0.02', fc='#f2f2f2', ec='#999999', lw=.5))
        ax.text(.23, y, lab, ha='center', va='center')
        for x, s, ok in ((.66, a, oka), (.93, b, okb)):
            ax.text(x + .005, y, s, ha='right', va='center')
            ax.text(x + .02, y, '✓' if ok else '✗', ha='left', va='center', **SYM)
    ax.text(.08, .02, f'real outputs, world {ex["world_id"]}, C1 seed 87;', va='bottom', color='#444444')
    ax.text(.08, -.09, f'C1’s “{ex["lka"]["c1"]}” is Monday’s code in table A', va='bottom', color='#444444')


def main():
    require_slurm(); main_style(); A = read(AUD)['cells']; ex = example()
    fig = plt.figure(figsize=(TEXT_W, H))
    axa = fig.add_axes([.0, .1, .37, .88]); panel_a(axa, ex)
    axb = fig.add_axes([.44, .2, .20, .55]); axc = fig.add_axes([.70, .2, .135, .55]); axd = fig.add_axes([.86, .2, .135, .55], sharey=axc)
    eds = [('C1', OKABE['vermillion']), ('SRRR_N2', OKABE['sky']), ('SRRR_N1', OKABE['blue']), ('C3U4', OKABE['green']), ('oracle', '#777777')]
    lab = {'C1': 'C1', 'SRRR_N2': 'S-RRR-$(N{-}2)$', 'SRRR_N1': 'S-RRR-$(N{-}1)$', 'C3U4': 'C3-U4', 'oracle': 'clean target'}
    w = .16; out = dict(example=ex, M1={})
    for i, (cell, name) in enumerate(CELLS):
        C = A[cell]; seeds = C['seeds']; out['M1'][cell] = {}
        for j, (e, col) in enumerate(eds):
            x = i + (j - 2) * w
            if e in ('C1', 'C3U4'): v = [C['step1'][f'{e}_s{s}']['M1'] / C['step1'][f'{e}_s{s}']['n'] for s in seeds]
            elif e == 'oracle': v = [C['editors']['oracle']['steps'][0]['m'] / C['editors']['oracle']['n']]
            else: v = [C['step1'][e]['M1'] / C['step1'][e]['n']]
            out['M1'][cell][e] = v
            axb.bar(x, np.mean(v), w * .9, color=col, label=lab[e] if i == 0 else None, zorder=2)
            if len(v) > 1: axb.scatter([x] * len(v), v, s=4, color='black', zorder=3, lw=0)
    axb.set_xticks(range(3)); axb.set_xticklabels([n for _, n in CELLS]); axb.set_ylim(0, 1.04); axb.set_yticks([0, .5, 1]); axb.set_yticklabels(['0', '0.5', '1'])
    axb.set_ylabel('$M_1$ (step 1)', labelpad=1); axb.grid(axis='y', lw=.4, color='#cccccc', zorder=0); axb.tick_params(axis='x', length=0)
    axb.text(-.24, 1.13, '(b)', transform=axb.transAxes, fontweight='bold')
    pass
    out['Mbar'] = {}
    for ax, cell, tit, tag in ((axc, 'qwen3_32b/weekday', 'Qwen3 32B', '(c)'), (axd, 'gemma_A2/weekday', 'Gemma 2 2B', '(d)')):
        C = A[cell]; N = C['N']; ks = np.arange(1, 2 * N + 1); out['Mbar'][cell] = {}
        for e, col in eds:
            names = [f'{e}_s{s}' for s in C['seeds']] if e in ('C1', 'C3U4') else [e]
            for nm in names:
                c = C['editors'][nm]; y = [s['Mbar'] / c['n'] for s in c['steps']]; out['Mbar'][cell][nm] = y
                ax.plot(ks, y, color=col, lw=.9 if len(names) > 1 else 1.2, zorder=3 if e != 'oracle' else 2, ls=(0, (1, 1)) if e == 'oracle' else '-')
                if e == 'C1': ax.plot(ks, [s['R'] / c['n'] for s in c['steps']], color=col, lw=.8, ls=(0, (3, 1.5)))
        ax.set_xlim(.5, 2 * N + .5); ax.set_xticks([1, N, 2 * N]); ax.set_ylim(-.04, 1.04); ax.set_yticks([0, .5, 1]); ax.grid(axis='y', lw=.4, color='#cccccc')
        ax.set_title(tit, pad=2); ax.set_xlabel('step $k$', labelpad=1); ax.text(-.3 if ax is axc else -.12, 1.13, tag, transform=ax.transAxes, fontweight='bold', va='bottom')
    axc.set_yticklabels(['0', '0.5', '1']); axc.set_ylabel('$\\bar M_k$', labelpad=1); plt.setp(axd.get_yticklabels(), visible=False)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    hs = [Patch(color=c, label=lab[e]) for e, c in eds] + [Line2D([], [], color='black', lw=0, marker='o', ms=2, label='seed'), Line2D([], [], color=OKABE['vermillion'], lw=.8, ls=(0, (3, 1.5)), label='C1, copy only ($R_k$)')]
    fig.legend(handles=hs, loc='upper left', bbox_to_anchor=(.40, 1.0), ncol=4, frameon=False, handlelength=1.2, columnspacing=.9, handletextpad=.35, borderaxespad=0)
    (PAPER / 'generated/fig_reuse.json').write_text(json.dumps(dict(note=__doc__, **out), indent=1) + '\n')
    save_main(fig, 'fig_reuse', [AUD, QRUN], extra=dict(example_world=ex['world_id']), width=TEXT_W, max_h=H)


if __name__ == '__main__':
    main()
