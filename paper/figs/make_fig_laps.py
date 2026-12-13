"""Round 31 (v3): figs/fig_laps.pdf, full width (6.75 in, 8 pt). Top: two real same-weekday contrasts from the round-30 records (examples
selected from existing data, post hoc; experiments/round31/results/posthoc31_examples.json): the same edited day at step k and k+7, COPY
right both times, the lookups right in lap 1 and wrong in lap 2. Bottom: Experiment A (locked, new scenes), per editor and model, the scenes of
G whose lookups are right at every step of lap 1 and wrong somewhere in lap 2 (L, up) and the reverse (W, down); S-RRR-6 and the clean slot
marked. Values written to generated/fig_laps.json."""
import json
from _style import *

EX = 'experiments/round31/results/posthoc31_examples.json'
AV = 'experiments/round31/results/a31_verdicts.json'
MN = dict(qwen3_32b='Qwen3 32B', gemma='Gemma 2 2B')
H = 3.3


def main():
    require_slurm(); main_style(); ex = {e['model']: e for e in read(EX)}; V = read(AV)['models']
    from matplotlib.patches import Patch
    fig = plt.figure(figsize=(TEXT_W, H))
    axt = fig.add_axes([0.0, 0.60, 1.0, 0.40]); axt.axis('off')
    ax = fig.add_axes([0.075, 0.08, 0.915, 0.44])
    out = dict(examples=[], bars={})
    for col, m in zip((0.0, 0.51), ('qwen3_32b', 'gemma')):
        e = ex[m]; s1, s2 = e['steps']; y = 0.96
        axt.text(col, y, f"{MN[m]}, C3-U4 seed {e['editor'].split('_s')[1]} (round-30 scene, new item and template)", fontsize=8, weight='bold', va='top'); y -= 0.17
        axt.text(col, y, f"source day {e['source_day']}; target {s1['target_day']} at steps {s1['step']} and {s2['step']}", fontsize=8, va='top'); y -= 0.15
        for s in (s1, s2):
            ok = s['LKA'] == s['right_LKA'] and s['LKB'] == s['right_LKB']
            txt = f"step {s['step']} (lap {1 if s['step'] <= 7 else 2}): COPY right; lookups {s['LKA']}, {s['LKB']} " + ('(right)' if ok else f"= {s['LKA_day']}'s codes (wrong)")
            axt.text(col, y, txt, fontsize=8, va='top', color='black' if ok else OKABE['vermillion']); y -= 0.15
        axt.text(col, y, f"clean slot: {s1['clean_slot']['LKA']}, {s1['clean_slot']['LKB']} at both steps", fontsize=8, va='top', color='0.35')
        out['examples'].append(dict(model=m, scene=e['scene_id'], editor=e['editor'], steps=[(s['step'], s['LKA'], s['LKB'], s['right_LKA'], s['right_LKB']) for s in (s1, s2)]))
    axt.text(0.0, 0.0, 'Examples selected from existing data (post hoc): same prompt, same codebooks and same target day at both steps.', fontsize=8, va='bottom',
             color='0.35', style='italic')
    x = 0; ticks = []; labs = []
    for m in ('qwen3_32b', 'gemma'):
        r = V[m]; names = list(r['editors']) + ['clean']; x0 = x
        for n in names:
            if n == 'clean': L_, W_ = 0, 0; col = '0.6'
            else: L_, W_ = r['editors'][n]['L'], r['editors'][n]['W']; col = OKABE['blue'] if n == 'SRRR6' else OKABE['vermillion']
            ax.bar(x, L_, width=.7, color=col, edgecolor='white', linewidth=.6)
            ax.bar(x, -W_, width=.7, color='white', edgecolor=col, linewidth=.8, hatch='////')
            ax.text(x, L_ + 1.5, str(L_), ha='center', va='bottom', fontsize=7); ax.text(x, -W_ - 1.5, str(W_), ha='center', va='top', fontsize=7)
            ticks.append(x); labs.append('S-RRR-6' if n == 'SRRR6' else 'clean slot' if n == 'clean' else 'C3-U4 s' + n.split('_s')[1]); out['bars'][f'{m}/{n}'] = [L_, W_]; x += 1
        ax.text((x0 + x - 1) / 2, 97, f"{MN[m]} ($|G|={r['G']}$ of {r['n']})", ha='center', va='top', fontsize=8)
        x += 1
    ax.axhline(0, color='black', lw=.6); ax.set_xticks(ticks); ax.set_xticklabels(labs, fontsize=7)
    ax.set_ylim(-20, 100); ax.set_xlim(-.6, x - 1.4); ax.set_ylabel('scenes in $G$'); ax.spines[['top', 'right']].set_visible(False)
    ax.legend(handles=[Patch(facecolor='0.5', edgecolor='white', label='$L$: lookups right in lap 1, wrong in lap 2 (up)'),
                       Patch(facecolor='white', edgecolor='0.4', hatch='////', label='$W$: the reverse (down)')], loc='upper right', bbox_to_anchor=(1.0, .86), frameon=False, fontsize=7)
    (PAPER / 'generated/fig_laps.json').write_text(json.dumps(out, indent=1))
    fig.savefig(FIG / 'fig_laps.pdf'); plt.close(fig)
    m_ = FIG / 'manifest.json'; man = json.loads(m_.read_text()) if m_.exists() else {}
    man['fig_laps'] = dict(script='paper/figs/make_fig_laps.py', inputs={f: sha(f) for f in (EX, AV)}); m_.write_text(json.dumps(man, indent=1)); print('wrote fig_laps', flush=True)


if __name__ == '__main__':
    main()
