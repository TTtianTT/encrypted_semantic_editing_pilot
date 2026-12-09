"""Figure 1. (a) Schematic (stage-2 instructions, section 3): two rows from the same encoding h0 of a sentence containing "March"; latents
drawn as rows of token boxes with the slot highlighted and labelled with the slot readout. Top, instruction write (C1): the slot readout
stays "Mar", an added instruction (red "+instr." tag) sits beside the latent; h1 decodes to "April" (correct), h2 is wrong. Bottom, state
write (RRR-16 / C3-U4): the slot reads Mar -> Apr -> May and both decodes are correct. Intermediate decodes in dashed boxes, "decoded here
only to score".
(b) BART-base, month, one-way plus R_k of v1 C1 (CE), the closed-form RRR-16 and v4 C3-U4 on v5 confirm5 (v5 L cells).
Round 19 B59: in (b) RRR-16 is drawn thick and light underneath and C3-U4 dashed with open markers on top, labelled at the curve ends
(they coincide at 1.00); panel (b) text >= 8 pt at the printed width; Okabe-Ito colours; data unchanged.
Round 20 B62: every text of panel (a) at 9 pt (>= 8 pt at the printed width of 6.75 in; the script reads back the PDF width and asserts
it); fewer, wider token boxes so the slot label fits; the note '(rank-16 affine map)' moved into the panel title; the instruction drawn
as a tag on the latent. Panel (b) and the data unchanged."""
import os
from matplotlib.patches import FancyArrowPatch, Rectangle
from _style import *
V5 = 'experiments/composability_mechanisms_v4/results/chains.csv'
INK, SLOT, ACC = '#333333', '#1f4e79', '#c0504d'
FA = 9          # panel (a) text size in the 7.2 in figure
FS = 9          # panel (b) text size (round 19 B59)
PRINTED = 6.75  # the figure is printed at the text width


def latent(ax, x, y, label, slot_txt, n=5, slot=2, w=.12, ws=.36, h=.2):
    xs = x
    for i in range(n):
        s = i == slot; wi = ws if s else w
        ax.add_patch(Rectangle((xs, y), wi * .92, h, fc=SLOT if s else 'white', ec=INK, lw=.6))
        if s: ax.text(xs + wi * .46, y + h / 2, slot_txt, ha='center', va='center', fontsize=FA, color='white', fontweight='bold')
        xs += wi
    ax.text(x, y + h + .03, label, ha='left', va='bottom', fontsize=FA)
    return x, xs, y, y + h


def arrow(ax, x0, y0, x1, y1, **kw):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=8, lw=.8, color=kw.pop('color', INK), **kw))


def row(ax, y, title, slots, decodes, instruction):
    ax.text(-.05, y + .45, title, ha='left', va='center', fontsize=FA, fontweight='bold')
    xs = [.0, 1.3, 2.6]; boxes = []
    for i, (x, s) in enumerate(zip(xs, slots)): boxes.append(latent(ax, x, y, f'$h_{i}$', s))
    for i in range(2):
        arrow(ax, boxes[i][1] + .03, y + .07, boxes[i + 1][0] - .03, y + .07); ax.text((boxes[i][1] + boxes[i + 1][0]) / 2, y + .11, 'edit', ha='center', va='bottom', fontsize=FA)
        if instruction:
            bx = boxes[i + 1]; ax.text(bx[1], bx[3] + .03, '+instr.', fontsize=FA, color=ACC, va='bottom', ha='right', fontweight='bold')   # the added instruction beside the latent
    for i, (txt, ok) in enumerate(decodes):
        bx = boxes[i + 1]; cx = (bx[0] + bx[1]) / 2
        ax.add_patch(Rectangle((cx - .36, y - .38), .72, .19, fc='white', ec=INK, lw=.6, ls='--'))
        ax.text(cx, y - .285, f"{txt} {'✓' if ok else '✗'}", ha='center', va='center', fontsize=FA, color=INK if ok else ACC)
        arrow(ax, cx, y - .02, cx, y - .18, linestyle=':')


def main():
    require_slurm(); ch = chains(V5); fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6), gridspec_kw=dict(width_ratios=[1.55, 1]))
    ax = axs[0]; ax.set_xlim(-.1, 3.55); ax.set_ylim(-1.0, 1.1); ax.axis('off')
    row(ax, .55, 'instruction write (C1)', ['Mar', 'Mar', 'Mar'], [('April', True), ('', False)], True)
    row(ax, -.45, 'state write (RRR-16 / C3-U4)', ['Mar', 'Apr', 'May'], [('April', True), ('May', True)], False)
    ax.text(3.5, -.97, 'dashed: decoded here only to score', ha='right', fontsize=FA, style='italic')
    ax.set_title('(a) same edit rank (rank-16 affine map), different writes', fontsize=FA)
    ax = axs[1]
    # RRR-16 thick and light underneath; C3-U4 dashed with open markers on top (both at 1.00, so they overlap); labels at the curve ends.
    # Okabe-Ito colours (colour-blind safe). Data unchanged.
    x = curve(ch, ('bart', 'month', 'F_empty', 'plus'))
    if x: ax.plot(*x, c='#b3b3b3', lw=5, solid_capstyle='butt', zorder=1)
    ends = {}
    for stem, c, kw in (('C1v1', '#CC79A7', dict(ls='-', lw=1.6)), ('C3U4v4', '#009E73', dict(ls='--', lw=1.4, marker='o', mfc='white', ms=3.5, markevery=2))):
        y = seed_median(ch, 'bart', 'month', stem, 'plus')
        if y: ax.plot(*y, c=c, zorder=3, **kw); ends[stem] = (y[0][-1], y[1][-1])
    xe = max(v[0] for v in ends.values())
    ax.text(xe, ends['C3U4v4'][1] - .07, 'C3-U4 (dashed, seed median)\nand RRR-16 (thick grey):\nboth 1.00, the lines overlap', ha='right', va='top', fontsize=FS, color='#1a1a1a')
    ax.text(xe, ends['C1v1'][1] + .05, 'C1 (one-step CE, seed median)', ha='right', va='bottom', fontsize=FS, color='#a0527f')
    ax.set_xlabel('chain length $k$', fontsize=FS); ax.set_ylabel('$R_k$ (trajectory success)', fontsize=FS); ax.set_ylim(-.03, 1.06)
    ax.tick_params(labelsize=FS); ax.set_title('(b) BART-base, month, one-way plus', fontsize=FS)
    if os.environ.get('PREVIEW_DIR'):        # review copy outside paper/
        fig.tight_layout(); fig.savefig(Path(os.environ['PREVIEW_DIR']) / 'fig1.png', bbox_inches='tight', dpi=110)
    finish(fig, 'fig1', [V5])
    from pypdf import PdfReader
    w = float(PdfReader(str(FIG / 'fig1.pdf')).pages[0].mediabox.width) / 72; scale = PRINTED / w
    print('fig1 pdf width in', round(w, 3), 'printed scale', round(scale, 3), 'smallest printed font pt: (a)', round(FA * scale, 2), '(b)', round(FS * scale, 2), flush=True)
    assert FA * scale >= 8 and FS * scale >= 8


if __name__ == '__main__':
    main()
