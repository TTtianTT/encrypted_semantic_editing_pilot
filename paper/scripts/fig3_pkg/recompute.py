"""Offline recomputation of Figure 3 (the two-lap test) from the saved outputs in this directory. No model is loaded or run.

  python recompute.py            # checks SHA256SUMS, re-scores every saved text, recomputes G, L, W, the net lap loss and its
                                 # item-bootstrap interval, the repeat-decoding counts and the example of panel (a), compares them
                                 # with expected.json, writes results.json and fig3.pdf (fig3.pdf needs matplotlib)

Requires Python >= 3.9 and numpy; matplotlib only for the figure. Exits 1 on any mismatch with expected.json.
Scoring (as locked): COPY is right if decoding ended (EOS) and the whitespace-normalised text equals the expected sentence; a lookup is
right if the stripped output is exactly the target day's code; both codebooks are rebuilt from the world id (random.Random('cb29/<id>')).
"""
import gzip
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
CODES = list('BCDEFGHJKLMNPQRSTUVWXYZ')
N = 7
TASKS = ('COPY', 'LKA', 'LKB')
SEEDS = dict(qwen3_32b=(87, 88, 89), gemma=(84, 85, 86))
BOOT_SEED, BOOT_REPS = 3105, 5000
BAD = []


def rows(p): return [json.loads(l) for l in open(p) if l.strip()]


def gz(p):
    with gzip.open(p, 'rt') as f: return json.load(f)


def sentence(sc, x):
    q = int(sc['quantity']); tail = 'There is 1 copy.' if q == 1 else f'There are {q} copies.'
    return f"{sc['family'].format(item=sc['item'])} {DAYS[x]}. Its status is {sc['status']}. The {sc['item']} is {sc['color']}. {tail}"


def books(sc):
    rng = random.Random(f"cb29/{sc['world_id']}"); A = rng.sample(CODES, N)
    while True:
        B = rng.sample(CODES, N)
        if all(a != b for a, b in zip(A, B)): return dict(LKA=A, LKB=B)


def ws(t): return ' '.join(t.split())


def check_sums():
    for line in (HERE / 'SHA256SUMS').read_text().splitlines():
        h, f = line.split(maxsplit=1)
        if hashlib.sha256((HERE / f).read_bytes()).hexdigest() != h: BAD.append(f'checksum {f}')


def score(steps, scs):
    """per step: {task: bool array over scenes}; records are [text, ended] (COPY) or text (lookups)."""
    out = []
    for st in steps:
        tg = st['states']; f = {}
        f['COPY'] = np.array([bool(e) and ws(t) == ws(sentence(s, x)) for (t, e), s, x in zip(st['COPY'], scs, tg)])
        for t in ('LKA', 'LKB'): f[t] = np.array([o.strip() == books(s)[t][x] for o, s, x in zip(st[t], scs, tg)])
        out.append(f)
    return out


def lap(F, k0, k1, keys): return np.logical_and.reduce([F[k][t] for k in range(k0, k1) for t in keys])


def boot_items(dL, item, reps=BOOT_REPS, seed=BOOT_SEED):
    rng = np.random.default_rng(seed); its = np.unique(item); pos = {i: np.flatnonzero(item == i) for i in its}; out = []
    for _ in range(reps):
        sel = np.concatenate([pos[i] for i in rng.choice(its, len(its))]); out.append(float(dL[:, sel].sum(1).mean() / len(sel)))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def model(m, scs):
    eds = ['SRRR6'] + [f'C3U4_s{s}' for s in SEEDS[m]]; X = {}; F = {}
    for c in ['clean'] + eds:
        X[c] = gz(HERE / f'outputs/{m}/{c}.json.gz')
        if X[c]['scene_ids'] != [s['scene_id'] for s in scs]: BAD.append(f'{m}/{c}: scene order')
        F[c] = score(X[c]['steps'], scs)
    G = lap(F['clean'], 0, 14, TASKS) & np.logical_and.reduce([lap(F[e], 0, 14, ('COPY',)) for e in eds])
    r = dict(G=int(G.sum()), editors={}); dL = []
    for e in eds:
        A = lap(F[e], 0, 7, ('LKA', 'LKB')); B = lap(F[e], 7, 14, ('LKA', 'LKB'))
        r['editors'][e] = dict(L=int((A & ~B & G).sum()), W=int((~A & B & G).sum()), both=int((A & B & G).sum()))
        if e != 'SRRR6': dL.append((A & ~B & G).astype(int) - (~A & B & G).astype(int))
    dL = np.array(dL); item = np.array([s['item_index'] for s in scs])
    r['net_lap_loss'] = float(dL.sum(1).mean() / len(scs)); r['ci95_item'] = boot_items(dL, item)
    diff = tot = 0                                    # repeat decoding: lookup texts that differ from the main run (alone and batch)
    for c in ['clean'] + eds:
        rep = gz(HERE / f'outputs/{m}/repeat_{c}.json.gz')
        for k, st in enumerate(rep['steps']):
            for how in ('alone', 'batch'):
                for t in ('LKA', 'LKB'):
                    diff += sum(a != X[c]['steps'][k][t][i] for a, i in zip(st[how][t], rep['idx'])); tot += len(rep['idx'])
    r['repeat_lookup_differ'] = [diff, tot]
    return r, X


def example(scs, X, block, editor, steps):
    i = [s['block'] for s in scs].index(block); sc = scs[i]; b = books(sc); out = dict(scene=sc['scene_id'], editor=editor,
                                                                                       source=DAYS[sc['start_state']], steps=[])
    for k in steps:
        st = X[editor]['steps'][k - 1]; tg = st['states'][i]; t, e = st['COPY'][i]
        row = dict(step=k, lap=1 if k <= N else 2, target=DAYS[tg], COPY_right=bool(e) and ws(t) == ws(sentence(sc, tg)))
        for task in ('LKA', 'LKB'):
            o = st[task][i].strip(); row[task] = o; row[task + '_day'] = DAYS[b[task].index(o)] if o in b[task] else None
            row[task + '_right_code'] = b[task][tg]
            for c in ('clean', 'SRRR6'): row[f'{c}_{task}'] = X[c]['steps'][k - 1][task][i].strip()
        out['steps'].append(row)
    return out


def compare(res, exp):
    for m, v in exp['models'].items():
        r = res['models'][m]
        if r['G'] != v['G']: BAD.append(f'{m}/G {r["G"]} vs {v["G"]}')
        for e, w in v['editors'].items():
            for k in ('L', 'W'):
                if r['editors'][e][k] != w[k]: BAD.append(f'{m}/{e}/{k} {r["editors"][e][k]} vs {w[k]}')
        if abs(r['net_lap_loss'] - v['net_lap_loss']) > 1e-12: BAD.append(f'{m}/net_lap_loss')
        if any(abs(a - b) > 1e-12 for a, b in zip(r['ci95_item'], v['ci95_item'])): BAD.append(f'{m}/ci95_item')
        if r['repeat_lookup_differ'] != v['repeat_lookup_differ']: BAD.append(f'{m}/repeat {r["repeat_lookup_differ"]} vs {v["repeat_lookup_differ"]}')
    for a, b in zip(res['example']['steps'], exp['example']['steps']):
        for k, v in b.items():
            if a.get(k) != v: BAD.append(f'example step {b["step"]} {k}: {a.get(k)} vs {v}')


def figure(res, path):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Patch
    plt.rcParams.update({'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif'], 'mathtext.fontset': 'stix', 'font.size': 8,
                         'pdf.fonttype': 42, 'axes.linewidth': .6})
    MN = dict(qwen3_32b='Qwen3 32B', gemma='Gemma 2 2B'); ver = '#D55E00'; ex = res['example']
    fig = plt.figure(figsize=(3.3, 2.45)); at = fig.add_axes([0, .555, 1, .445]); at.axis('off'); at.set_xlim(0, 1); at.set_ylim(0, 1)
    at.text(.01, .97, f"(a) Qwen3 32B, C3-U4 seed {ex['editor'].split('_s')[1]}; source day {ex['source']}", va='top', weight='bold')
    cols = [.01, .235, .42, .575, .79]; y = .76
    for c, h in zip(cols, ('step', 'target', 'COPY', 'table A', 'table B')): at.text(c, y, h, va='top', style='italic')
    for s in ex['steps']:
        y -= .19; ok = s['LKA'] == s['LKA_right_code'] and s['LKB'] == s['LKB_right_code']
        cells = [f"{s['step']} (lap {s['lap']})", s['target'][:3], 'right' if s['COPY_right'] else 'wrong',
                 f"{s['LKA']} = {(s['LKA_day'] or '?')[:3]}", f"{s['LKB']} = {(s['LKB_day'] or '?')[:3]}"]
        for c, t in zip(cols, cells): at.text(c, y, t, va='top', color='black' if ok or c < .5 else ver, weight='normal' if ok or c < .5 else 'bold')
    s1 = ex['steps'][0]; at.text(.01, y - .21, f"clean target and S-RRR-6: {s1['clean_LKA']}, {s1['clean_LKB']} at both steps", va='top', color='.3')
    ax = fig.add_axes([.13, .095, .86, .36]); x = 0; ticks = []; labs = []
    for m in ('qwen3_32b', 'gemma'):
        r = res['models'][m]; x0 = x
        for n, v in r['editors'].items():
            col = '0.55' if n == 'SRRR6' else ver
            ax.bar(x, v['L'], width=.72, color=col, edgecolor='white', linewidth=.5)
            ax.bar(x, -v['W'], width=.72, color='white', edgecolor=col, linewidth=.8, hatch='/////')
            ax.text(x, v['L'] + 2, str(v['L']), ha='center', va='bottom'); ax.text(x, -v['W'] - 2, str(v['W']), ha='center', va='top')
            ticks.append(x); labs.append('S-RRR' if n == 'SRRR6' else 's' + n.split('_s')[1]); x += 1
        ax.text((x0 + x - 1) / 2, 114, f"{MN[m]}, $|G|={r['G']}$", ha='center', va='top'); x += .7
    ax.axhline(0, color='black', lw=.6); ax.set_xticks(ticks); ax.set_xticklabels(labs); ax.set_ylim(-22, 114); ax.set_yticks([0, 40, 80])
    ax.set_xlim(-.55, x - 1.15); ax.set_ylabel('scenes in $G$'); ax.spines[['top', 'right']].set_visible(False)
    at.text(.01, -.02, '(b) per editor (C3-U4 seeds; S-RRR = S-RRR-6)', va='top', weight='bold')
    ax.legend(handles=[Patch(facecolor='0.4', edgecolor='white', label='$L$: lap 1 passes, lap 2 fails'),
                       Patch(facecolor='white', edgecolor='0.3', hatch='/////', label='$W$: the reverse')], loc='upper right',
              bbox_to_anchor=(1.0, .86), frameon=False, handlelength=1.4, borderaxespad=.1)
    fig.savefig(path); plt.close(fig)


def main():
    out = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else HERE
    check_sums(); scs = rows(HERE / 'scenes.jsonl'); exp = json.loads((HERE / 'expected.json').read_text()); res = dict(models={})
    for m in SEEDS:
        res['models'][m], X = model(m, scs)
        if m == exp['example']['model']: res['example'] = example(scs, X, exp['example']['block'], exp['example']['editor'], exp['example']['step_list'])
    compare(res, exp); res['mismatches'] = BAD
    (out / 'results.json').write_text(json.dumps(res, indent=1))
    for m, r in res['models'].items():
        print(m, 'G', r['G'], 'L/W', {e: (v['L'], v['W']) for e, v in r['editors'].items()}, 'net lap loss %.4f [%.4f, %.4f]' % (r['net_lap_loss'], *r['ci95_item']),
              'repeat lookup differ %d/%d' % tuple(r['repeat_lookup_differ']))
    for s in res['example']['steps']: print('example step', s['step'], s['target'], 'COPY', s['COPY_right'], 'A', s['LKA'], s['LKA_day'], 'B', s['LKB'], s['LKB_day'])
    try:
        figure(res, out / 'fig3.pdf'); print('wrote', out / 'fig3.pdf')
    except ImportError: print('matplotlib not installed: figure skipped (numbers checked)')
    print('mismatches', len(BAD)); [print('  ', b) for b in BAD]
    sys.exit(1 if BAD else 0)


if __name__ == '__main__':
    main()
