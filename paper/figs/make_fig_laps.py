"""Paper v4: figs/fig_laps.pdf, full width (6.75 in, 8 pt), appendix D.15. Two real same-weekday contrasts from the round-30 (nineteenth-round)
records, selected after the records were seen (post hoc; experiments/round31/results/posthoc31_examples.json): the same edited day at step k
and k+7, COPY right both times, the lookups right in lap 1 and wrong in lap 2. The locked counts of the twentieth round are in the main-text
figure (make_fig_laps_main.py). Values written to generated/fig_laps.json."""
import json
from _style import *

EX = 'experiments/round31/results/posthoc31_examples.json'
AV = 'experiments/round31/results/a31_verdicts.json'
MN = dict(qwen3_32b='Qwen3 32B', gemma='Gemma 2 2B')
H = 1.35


def main():
    require_slurm(); main_style(); ex = {e['model']: e for e in read(EX)}
    fig = plt.figure(figsize=(TEXT_W, H))
    axt = fig.add_axes([0.0, 0.0, 1.0, 1.0]); axt.axis('off')
    out = dict(examples=[])
    for col, m in zip((0.0, 0.51), ('qwen3_32b', 'gemma')):
        e = ex[m]; s1, s2 = e['steps']; y = 0.95
        axt.text(col, y, f"{MN[m]}, C3-U4 seed {e['editor'].split('_s')[1]} (nineteenth-round scene, new item and template)", fontsize=8, weight='bold', va='top'); y -= 0.17
        axt.text(col, y, f"source day {e['source_day']}; target {s1['target_day']} at steps {s1['step']} and {s2['step']}", fontsize=8, va='top'); y -= 0.15
        for s in (s1, s2):
            ok = s['LKA'] == s['right_LKA'] and s['LKB'] == s['right_LKB']
            txt = f"step {s['step']} (lap {1 if s['step'] <= 7 else 2}): COPY right; lookups {s['LKA']}, {s['LKB']} " + ('(right)' if ok else f"= {s['LKA_day']}'s codes (wrong)")
            axt.text(col, y, txt, fontsize=8, va='top', color='black' if ok else OKABE['vermillion'], weight='normal' if ok else 'bold'); y -= 0.15
        axt.text(col, y, f"clean slot: {s1['clean_slot']['LKA']}, {s1['clean_slot']['LKB']} at both steps", fontsize=8, va='top', color='0.35')
        out['examples'].append(dict(model=m, scene=e['scene_id'], editor=e['editor'], steps=[(s['step'], s['LKA'], s['LKB'], s['right_LKA'], s['right_LKB']) for s in (s1, s2)]))
    axt.text(0.0, 0.02, 'Examples selected from the nineteenth round\'s records after they were seen (post hoc): same prompt, codebooks and target day at both steps.',
             fontsize=8, va='bottom', color='0.35', style='italic')
    (PAPER / 'generated/fig_laps.json').write_text(json.dumps(out, indent=1))
    fig.savefig(FIG / 'fig_laps.pdf'); plt.close(fig)
    m_ = FIG / 'manifest.json'; man = json.loads(m_.read_text()) if m_.exists() else {}
    man['fig_laps'] = dict(script='paper/figs/make_fig_laps.py', inputs={EX: sha(EX)}); m_.write_text(json.dumps(man, indent=1)); print('wrote fig_laps', flush=True)


if __name__ == '__main__':
    main()
