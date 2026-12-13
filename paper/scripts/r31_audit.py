"""Round 31 (v3): an independent re-computation of the twentieth round (experiments/round31) from the raw output texts.

It does not import the round's code. From the scene files and the saved texts it rebuilds the expected sentence and both codebooks (the
round-29 rule, seeded by the world id), re-scores COPY (EOS reached and whitespace-normalised equality), the lookups (stripped output is
exactly the target's code) and PREV / NEXT (first day word), and recomputes Experiment A (G, the four cells, L, W, D per model) and
Experiment B (J14 per cell, the layer gaps, DiD), plus the post hoc round-30 two-lap counts (section 1). Point values must equal the
verdict files; intervals are redone with its own bootstrap and another seed, within 0.03. Writes paper/generated/r31_audit.json; exits 1 on
a mismatch. CPU only."""
import gzip
import json
import random
import re
import sys

import numpy as np

from common import REPO, PAPER, read, require_slurm

R = REPO / 'experiments/round31'
R30 = REPO / 'experiments/round30'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
CODES = list('BCDEFGHJKLMNPQRSTUVWXYZ')
N = 7
TOL = 0.03
BAD = []
DAYRE = re.compile(r'\b(' + '|'.join(DAYS) + r')\b', re.I)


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


def day(t):
    m = DAYRE.search(t); return None if m is None else [d.lower() for d in DAYS].index(m.group(1).lower())


def same(key, a, b, tol=0.0):
    if a is None or b is None:
        if a != b: BAD.append(f'{key}: {a} vs {b}')
    elif abs(float(a) - float(b)) > tol + 1e-12: BAD.append(f'{key}: {a} vs {b}')


def score(steps, scs, tasks):
    out = []
    for st in steps:
        f = {}
        for t in tasks:
            R_ = st['recs'][t]; tg = st['states']
            if t == 'COPY': f[t] = np.array([bool(r['ended']) and ws(r['text']) == ws(sentence(s, x)) for r, s, x in zip(R_, scs, tg)])
            elif t in ('LKA', 'LKB'): f[t] = np.array([r['text'].strip() == books(s)[t][x] for r, s, x in zip(R_, scs, tg)])
            else: f[t] = np.array([day(r['text']) == (x + (-1 if t == 'PREV' else 1)) % N for r, x in zip(R_, tg)])
        out.append(f)
    return out


def all_steps(F, k0, k1, keys): return np.logical_and.reduce([F[k][t] for k in range(k0, k1) for t in keys])


def boot_items(dL, item, reps=3000, seed=31031):
    rng = np.random.default_rng(seed); its = np.unique(item); idx = {i: np.flatnonzero(item == i) for i in its}; out = []
    for _ in range(reps):
        sel = np.concatenate([idx[i] for i in rng.choice(its, len(its))]); out.append(dL[:, sel].sum(1).mean() / len(sel))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def expA():
    V = read('experiments/round31/results/a31_verdicts.json'); scs = rows(R / 'data/conf31.jsonl'); n = len(scs); out = {}
    item = np.array([s['item_index'] for s in scs])
    for m, seeds in (('qwen3_32b', (87, 88, 89)), ('gemma', (84, 85, 86))):
        eds = ['SRRR6'] + [f'C3U4_s{s}' for s in seeds]; F = {}
        for c in ['clean'] + eds:
            x = gz(R / f'results/a31/{m}/{c}.json.gz'); assert x['scene_ids'] == [s['scene_id'] for s in scs]; F[c] = score(x['steps'], scs, ('COPY', 'LKA', 'LKB'))
        G = all_steps(F['clean'], 0, 14, ('COPY', 'LKA', 'LKB')) & np.logical_and.reduce([all_steps(F[e], 0, 14, ('COPY',)) for e in eds])
        v = V['models'][m]; same(f'A/{m}/G', int(G.sum()), v['G']); r = dict(G=int(G.sum()), L={}, W={})
        dL = []
        for e in eds:
            A = all_steps(F[e], 0, 7, ('LKA', 'LKB')); B = all_steps(F[e], 7, 14, ('LKA', 'LKB')); L = int((A & ~B & G).sum()); W = int((~A & B & G).sum())
            r['L'][e] = L; r['W'][e] = W; same(f'A/{m}/{e}/L', L, v['editors'][e]['L']); same(f'A/{m}/{e}/W', W, v['editors'][e]['W'])
            same(f'A/{m}/{e}/11', int((A & B & G).sum()), v['editors'][e]['cells']['11'])
            if e != 'SRRR6': dL.append((A & ~B & G).astype(int) - (~A & B & G).astype(int))
        dL = np.array(dL); D = float(dL.sum(1).mean() / n); r['D'] = D
        if v.get('D'):
            same(f'A/{m}/D', D, v['D']['value']); ci = boot_items(dL, item); r['ci'] = ci
            same(f'A/{m}/D/lo', ci[0], v['D']['ci95_item'][0], TOL); same(f'A/{m}/D/hi', ci[1], v['D']['ci95_item'][1], TOL)
            conf = v['gate']['passes'] and ci[0] > 0 and sum(r['L'][e] > r['W'][e] for e in eds[1:]) >= 2
            if (conf and v['D']['ci95_item'][0] > 0) != v['confirmed_model'] and abs(ci[0]) > TOL: BAD.append(f'A/{m}: confirmation {conf} vs {v["confirmed_model"]}')
        out[m] = r
    return out


def expB():
    V = read('experiments/round31/results/b31_verdicts.json'); scs = rows(R30 / 'data/test30.jsonl'); n = len(scs); J = {}; out = {}
    for L in (5, 10):
        for arm in ('C3', 'C3U4'):
            for s in (90, 91, 92):
                F = score(gz(R / f'results/b31/L{L}_{arm}_s{s}.json.gz')['steps'], scs, ('COPY', 'PREV', 'NEXT'))
                J[L, arm, s] = all_steps(F, 0, 14, ('COPY', 'PREV', 'NEXT')).astype(float)
                same(f'B/L{L}/{arm}/s{s}/J14', int(J[L, arm, s].sum()), V['per_seed'][f'L{L}/{arm}/s{s}']['J14'])
                same(f'B/L{L}/{arm}/s{s}/R14', int(all_steps(F, 0, 14, ('COPY',)).sum()), V['per_seed'][f'L{L}/{arm}/s{s}']['R14'])
    d = np.mean([(J[5, 'C3U4', s] - J[5, 'C3', s]) - (J[10, 'C3U4', s] - J[10, 'C3', s]) for s in (90, 91, 92)], 0)
    same('B/DiD', float(d.mean()), V['DiD']['value']); rng = np.random.default_rng(31032); bs = [d[rng.integers(0, n, n)].mean() for _ in range(3000)]
    ci = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]; same('B/DiD/lo', ci[0], V['DiD']['ci95_scene'][0], TOL); same('B/DiD/hi', ci[1], V['DiD']['ci95_scene'][1], TOL)
    out['DiD'] = float(d.mean()); out['ci'] = ci; out['J14'] = {f'L{L}/{a}': [int(J[L, a, s].sum()) for s in (90, 91, 92)] for L in (5, 10) for a in ('C3', 'C3U4')}
    return out


def posthoc():
    """round-30 both new: G and L / W (section 1.1 of the round-31 brief) against posthoc31.json."""
    P = read('experiments/round31/results/posthoc31.json'); allsc = {s['scene_id']: s for s in rows(R30 / 'data/conf30.jsonl')}; out = {}
    for m, seeds in (('qwen3_32b', (87, 88, 89)), ('gemma', (84, 85, 86))):
        eds = ['SRRR6'] + [f'C3U4_s{s}' for s in seeds]; F = {}
        for c in ['transplant'] + eds:
            x = gz(R30 / f'results/p0a/{m}/both_new__{c}.json.gz'); scs = [allsc[i] for i in x['scene_ids']]; F[c] = score(x['steps'], scs, ('COPY', 'LKA', 'LKB'))
        G = all_steps(F['transplant'], 0, 14, ('COPY', 'LKA', 'LKB')) & np.logical_and.reduce([all_steps(F[e], 0, 14, ('COPY',)) for e in eds])
        v = P['models'][m]['both_new']; same(f'post/{m}/G', int(G.sum()), v['G']); out[m] = dict(G=int(G.sum()))
        for e in eds:
            A = all_steps(F[e], 0, 7, ('LKA', 'LKB')); B = all_steps(F[e], 7, 14, ('LKA', 'LKB'))
            same(f'post/{m}/{e}/L', int((A & ~B & G).sum()), v['editors'][e]['L']); same(f'post/{m}/{e}/W', int((~A & B & G).sum()), v['editors'][e]['W'])
            out[m][e] = [int((A & ~B & G).sum()), int((~A & B & G).sum())]
    return out


def main():
    require_slurm(); out = dict(A=expA(), B=expB(), posthoc=posthoc(), mismatches=BAD, tolerance=TOL)
    (PAPER / 'generated/r31_audit.json').write_text(json.dumps(out, indent=1, default=float))
    print('r31_audit mismatches', len(BAD), json.dumps({m: (v['G'], v['L'], v['W'], round(v['D'], 4)) for m, v in out['A'].items()}), 'DiD', round(out['B']['DiD'], 4), flush=True)
    for b in BAD[:40]: print('  ', b)
    sys.exit(1 if BAD else 0)


if __name__ == '__main__':
    main()
