"""Round 22 B71 (LEAD_ROUND22 section 4): Figure 3 of the rewrite, figs/fig_rank.pdf, one column (3.3 in): the rank threshold of the real slot
fit S-RRR, decoded and replayed in latent space, from generated/latent_replay.json (B66).
Combinations (16), each run in the model's own prompt format: the 8 encoder-decoder ones (BART-base and T5Gemma x weekday, month, hour,
compass8; the tenth round's rank split) and Gemma 2 2B weekday (ninth round) and month (fifteenth, descriptive), Gemma 3 12B weekday and
month (fifteenth), Mistral-Small 24B weekday and month (sixteenth) and Qwen3 32B weekday and month (sixteenth). The fifteenth round's
Mistral-Small units (prompts without the model's control tokens) are not drawn.
x = rank - (N - 1) in {-2, ..., 2} (ranks N-3 to N+1); y = one-way plus R_2N. One line per combination: solid with filled dots = decoded
(the decoder-only rounds did not decode rank N+1, so those lines stop at x = 1), dashed with small open dots = latent replay read by the
nearest clean code of the same world. Colour = model family (Okabe-Ito). The families are drawn at small horizontal offsets (at most
+-0.1) so that coinciding lines stay visible; the offsets carry no meaning."""
import numpy as np
from _style import *

LR = 'paper/generated/latent_replay.json'
FAM = {'bart': ('BART-base', OKABE['blue']), 't5': ('T5Gemma', OKABE['vermillion']), 'gemma': ('Gemma 2 2B', OKABE['green']),
       'gemma3_12b': ('Gemma 3 12B', OKABE['purple']), 'mistral_small': ('Mistral-Small 24B', OKABE['orange']), 'qwen3_32b': ('Qwen3 32B', OKABE['sky'])}
KEYS = [f'{bb}/{d}' for bb in ('bart', 't5') for d in ('weekday', 'month', 'hour', 'compass8')] + [
    'v9/gemma/weekday', 'v15/gemma/month', 'v15/gemma3_12b/weekday', 'v15/gemma3_12b/month',
    'v16/mistral_small/weekday', 'v16/mistral_small/month', 'v16/qwen3_32b/weekday', 'v16/qwen3_32b/month']
XS = (-2, -1, 0, 1, 2)
H = 2.3         # round 25 B84 (LEAD_ROUND25 section 4): 2.6 -> 2.3 in; family legend in two rows below, line-style legend inside the axes


def main():
    require_slurm(); main_style(); cells = read(LR)['cells']; assert all(k in cells for k in KEYS) and len(KEYS) == 16
    fams = list(FAM); off = {f: (i - (len(fams) - 1) / 2) * .04 for i, f in enumerate(fams)}
    fig, ax = plt.subplots(figsize=(COL_W, H)); fig.subplots_adjust(left=.14, right=.98, top=.97, bottom=.34)   # round 25 B84: 2.3 in high
    rec = {}
    for key in KEYS:
        c = cells[key]; fam = key.split('/')[-2] if key.count('/') == 2 else key.split('/')[0]; col = FAM[fam][1]
        byx = {v['offset']: v for v in c['ranks'].values()}; assert sorted(byx) == list(XS), (key, sorted(byx))
        dec = [None if byx[x]['decoded']['plus'] is None else byx[x]['decoded']['plus']['R2N'] for x in XS]
        lat = [byx[x]['latent']['plus']['nearest']['R2N'] for x in XS]
        xd = [x + off[fam] for x, v in zip(XS, dec) if v is not None]; yd = [v for v in dec if v is not None]
        ax.plot(xd, yd, color=col, lw=1.0, marker='o', ms=3.2, zorder=3)
        ax.plot(np.array(XS) + off[fam], lat, color=col, lw=.9, ls=(0, (3, 2)), marker='o', ms=2.4, mfc='white', mew=.7, zorder=4)
        rec[key] = dict(N=c['N'], decoded=dict(zip(map(str, XS), dec)), latent_nearest=dict(zip(map(str, XS), lat)))
    ax.set_xticks(XS); ax.set_xticklabels(['$N-3$', '$N-2$', '$N-1$', '$N$', '$N+1$']); ax.set_xlim(-2.35, 2.35)
    ax.set_xlabel('rank of the slot fit'); ax.set_ylabel('one-way plus $R_{2N}$'); ax.set_ylim(-.04, 1.04); ax.set_yticks([0, .5, 1])
    hf = [plt.Line2D([], [], color=FAM[f][1], lw=1.6) for f in fams]
    l1 = fig.legend(hf, [FAM[f][0] for f in fams], loc='lower center', bbox_to_anchor=(.5, 0.0), ncol=3, frameon=False, handlelength=1.4, columnspacing=.8, labelspacing=.2)
    hl = [plt.Line2D([], [], color='black', lw=1.0, marker='o', ms=3.2), plt.Line2D([], [], color='black', lw=.9, ls=(0, (3, 2)), marker='o', ms=2.4, mfc='white', mew=.7)]
    ax.legend(hl, ['decoded', 'latent replay'], loc='upper left', ncol=1, frameon=False, handlelength=2.2, labelspacing=.2)   # round 25 B84: inside, in the empty upper left
    (PAPER / 'generated/fig_rank.json').write_text(json.dumps(dict(note=__doc__, cells=rec), indent=1) + '\n')
    for k, v in rec.items(): print(k, 'dec', v['decoded'], 'lat', v['latent_nearest'], flush=True)
    save_main(fig, 'fig_rank', [LR], max_h=H)


if __name__ == '__main__':
    main()
