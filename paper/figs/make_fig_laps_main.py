"""Paper v4: figs/fig_laps_main.pdf, one column (3.3 in, 8 pt), for Section 5.
(a) One scene of the twentieth round's locked test (Qwen3 32B, layer 28, C3-U4 seed 87, scene b114), chosen after the data were seen and
    shown as an illustration: steps 1 and 8 have the same prompt, codebooks and target day; COPY is right at both, both lookups give the
    target's codes at step 1 and the source day's at step 8; the clean target and S-RRR-6 give the target's codes at both. Values from
    paper/generated/r31_v4_checks.json (re-scored from the saved texts by scripts/r31_v4_checks.py, which also checks the repeat decoding).
(b) The locked counts per editor and model: scenes of G whose lookups pass lap 1 and fail lap 2 (L, up, solid) and the reverse (W, down,
    hatched); from experiments/round31/results/a31_verdicts.json. Values written to generated/fig_laps_main.json."""
import json
from _style import *

CK = 'paper/generated/r31_v4_checks.json'
AV = 'experiments/round31/results/a31_verdicts.json'
MN = dict(qwen3_32b='Qwen3 32B', gemma='Gemma 2 2B')
H = 2.45
AB = dict(Monday='Mon', Tuesday='Tue', Wednesday='Wed', Thursday='Thu', Friday='Fri', Saturday='Sat', Sunday='Sun')


def main():
    require_slurm(); main_style(); ex = read(CK)['example']; V = read(AV)['models']
    from matplotlib.patches import Patch
    fig = plt.figure(figsize=(COL_W, H))
    at = fig.add_axes([0.0, 0.555, 1.0, 0.445]); at.axis('off'); at.set_xlim(0, 1); at.set_ylim(0, 1)
    seed = ex['editor'].split('_s')[1]
    at.text(0.01, 0.97, f"(a) {MN[ex['model']]}, C3-U4 seed {seed}; source day {ex['source']}", va='top', weight='bold')
    cols = [0.01, 0.235, 0.42, 0.575, 0.79]; y = 0.76
    for c, h in zip(cols, ('step', 'target', 'COPY', 'table A', 'table B')): at.text(c, y, h, va='top', style='italic')
    at.plot([0.01, 0.99], [y - 0.13, y - 0.13], color='0.6', lw=.5)
    out = dict(example=ex['scene'], rows=[])
    for s in ex['steps']:
        y -= 0.19; ok = s['LKA'] == s['LKA_right_code'] and s['LKB'] == s['LKB_right_code']; colr = 'black' if ok else OKABE['vermillion']
        cells = [f"{s['step']} (lap {s['lap']})", AB[s['target']], 'right' if s['COPY_right'] else 'wrong',
                 f"{s['LKA']} = {AB[s['LKA_day']]}", f"{s['LKB']} = {AB[s['LKB_day']]}"]
        for c, t in zip(cols, cells): at.text(c, y, t, va='top', color=colr if c >= 0.5 else 'black', weight='normal' if ok or c < 0.5 else 'bold')
        out['rows'].append(cells + [ok])
    s1, s2 = ex['steps']
    y -= 0.21; at.text(0.01, y, f"clean target and S-RRR-6: {s1['clean_LKA']}, {s1['clean_LKB']} at both steps", va='top', color='0.3')
    assert s1['clean_LKA'] == s2['clean_LKA'] == s1['SRRR6_LKA'] == s2['SRRR6_LKA'] and s1['clean_LKB'] == s2['clean_LKB'] == s1['SRRR6_LKB'] == s2['SRRR6_LKB']
    ax = fig.add_axes([0.13, 0.095, 0.86, 0.36])
    x = 0; ticks = []; labs = []; out['bars'] = {}
    for m in ('qwen3_32b', 'gemma'):
        r = V[m]; x0 = x
        for n in r['editors']:
            L_, W_ = r['editors'][n]['L'], r['editors'][n]['W']; col = '0.55' if n == 'SRRR6' else OKABE['vermillion']
            ax.bar(x, L_, width=.72, color=col, edgecolor='white', linewidth=.5)
            ax.bar(x, -W_, width=.72, color='white', edgecolor=col, linewidth=.8, hatch='/////')
            ax.text(x, L_ + 2, str(L_), ha='center', va='bottom'); ax.text(x, -W_ - 2, str(W_), ha='center', va='top')
            ticks.append(x); labs.append('S-RRR' if n == 'SRRR6' else 's' + n.split('_s')[1]); out['bars'][f'{m}/{n}'] = [L_, W_]; x += 1
        ax.text((x0 + x - 1) / 2, 114, f"{MN[m]}, $|G|={r['G']}$", ha='center', va='top')
        x += .7
    ax.axhline(0, color='black', lw=.6); ax.set_xticks(ticks); ax.set_xticklabels(labs)
    ax.set_ylim(-22, 114); ax.set_yticks([0, 40, 80]); ax.set_xlim(-.55, x - 1.15); ax.set_ylabel('scenes in $G$'); ax.spines[['top', 'right']].set_visible(False)
    at.text(0.01, -0.02, '(b) per editor (C3-U4 seeds; S-RRR = S-RRR-6)', va='top', weight='bold')
    ax.legend(handles=[Patch(facecolor='0.4', edgecolor='white', label='$L$: lap 1 passes, lap 2 fails'),
                       Patch(facecolor='white', edgecolor='0.3', hatch='/////', label='$W$: the reverse')], loc='upper right',
              bbox_to_anchor=(1.0, 0.86), frameon=False, handlelength=1.4, borderaxespad=0.1)
    (PAPER / 'generated/fig_laps_main.json').write_text(json.dumps(out, indent=1))
    save_main(fig, 'fig_laps_main', [CK, AV], width=COL_W, max_h=H)


if __name__ == '__main__':
    main()
