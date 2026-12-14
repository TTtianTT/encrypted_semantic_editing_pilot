"""Round 30 v2: an independent re-computation of the nineteenth round (experiments/round30) from the raw output texts.

It does not import the round's analysis code. From the scene files and the saved texts it rebuilds the expected sentence (COPY) and the two
codebooks (LKA, LKB), re-scores COPY and both lookups with its own strict rule (the stripped output is exactly one upper-case letter, the
code of the target state), recomputes every locked quantity of P0-A, P1-B and P1-A, re-derives each locked verdict, and redoes the
bootstraps with its own code and another seed. Point values must agree exactly with the verdict files; intervals within 0.03 (resampling
noise). PREV and NEXT flags (used only by J) are taken from the records. Writes paper/generated/r30_audit.json; exits 1 on a mismatch.
CPU only."""
import gzip
import json
import random
import sys

import numpy as np

from common import REPO, PAPER, read, require_slurm

R = REPO / 'experiments/round30'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
CODES = list('BCDEFGHJKLMNPQRSTUVWXYZ')
N = 7
CONDS = ('ID', 'new_item', 'new_template', 'both_new')
SEEDS = dict(qwen3_32b=(87, 88, 89), gemma=(84, 85, 86))
TOL = 0.03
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
        if all(a != b for a, b in zip(A, B)): break
    la = rng.sample(range(N), N); lb = rng.sample(range(N), N)   # the orders (unused for scoring; drawn to keep the stream)
    return dict(LKA=A, LKB=B)


def norm(t): return ' '.join(t.split())


def score(recs, scs, targets):
    """own flags: COPY (ended and whitespace-normalised equality), LKA, LKB (strict); PREV / NEXT from the records."""
    cp = np.array([bool(r.get('ended', True)) and norm(r['text']) == norm(sentence(s, t)) for r, s, t in zip(recs['COPY'], scs, targets)])
    lk = {k: np.array([r['text'].strip() == books(s)[k][t] for r, s, t in zip(recs[k], scs, targets)]) for k in ('LKA', 'LKB')}
    out = dict(COPY=cp, LKA=lk['LKA'], LKB=lk['LKB'], PREV=np.array([r['ok'] for r in recs['PREV']]), NEXT=np.array([r['ok'] for r in recs['NEXT']]))
    out['M'] = out['COPY'] & out['LKA'] & out['LKB']; out['J'] = out['COPY'] & out['PREV'] & out['NEXT']
    agree = {k: float(np.mean(out[k] == np.array([r['ok'] for r in recs[k]]))) for k in ('COPY', 'LKA', 'LKB')}
    return out, agree


def boot(diffs, alpha, seed=7301, reps=2000, clusters=None):
    A = np.asarray(diffs, float); K, W = A.shape; g = np.random.default_rng(seed)
    grp = [np.array([j]) for j in range(W)] if clusters is None else [np.flatnonzero(np.array(clusters) == c) for c in sorted(set(clusters))]
    est = [A[g.integers(K, size=K)][:, np.concatenate([grp[i] for i in g.integers(len(grp), size=len(grp))])].mean() for _ in range(reps)]
    return dict(mean=float(A.mean()), ci=[float(np.quantile(est, alpha / 2)), float(np.quantile(est, 1 - alpha / 2))])


def same(tag, a, b, tol=0.0):
    ok = (a is None and b is None) or (a is not None and b is not None and abs(float(a) - float(b)) <= tol + 1e-12)
    if not ok: BAD.append(f'{tag}: audit {a} vs locked {b}')
    return ok


def run_all(steps, scs):
    """per step: own flags (targets from the record's states)."""
    out = []; agr = []
    for st in steps:
        f, a = score(st['recs'], scs, st['states']); out.append(f); agr.append(a)
    return out, agr


def cum(flags, k): v = flags[0][k].copy(); r = [v.copy()]; [r.append((v := v & f[k]).copy()) for f in flags[1:]]; return r


def p0a(model):
    V = read(f'experiments/round30/results/p0a_verdicts_{model}.json'); allsc = {s['scene_id']: s for s in rows(R / 'data/conf30.jsonl')}
    seeds = SEEDS[model]; res = dict(conds={}); agree_min = 1.0
    for c in CONDS:
        G = lambda n: gz(R / f'results/p0a/{model}/{c}__{n}.json.gz'); ids = G('controls')['scene_ids']; scs = [allsc[i] for i in ids]
        names = ['SRRR6', 'SRRR5'] + [f'C1_s{s}' for s in seeds] + [f'C3U4_s{s}' for s in seeds] + ['transplant']
        fl = {}
        for n in names:
            x = G(n); assert x['scene_ids'] == ids; fl[n], ag = run_all(x['steps'], scs); agree_min = min([agree_min] + [v for a in ag for v in a.values()])
        L = V['conds'][c]; out = dict(step1={})
        for n in names:
            f1 = fl[n][0]; out['step1'][n] = {k: float(f1[k].mean()) for k in ('COPY', 'LKA', 'LKB', 'M')}
            for k, lk in (('COPY', 'COPY'), ('LKA', 'LKA'), ('LKB', 'LKB'), ('M', 'M1')): same(f'{model}/{c}/{n}/{k}', out['step1'][n][k], L['step1'][n][lk])
        m6 = fl['SRRR6'][0]['M']; diffs = [m6.astype(float) - fl[f'C1_s{s}'][0]['M'].astype(float) for s in seeds]
        items = [s['item'] for s in scs]; fams = [s['family'] for s in scs]
        for key, cl in (('blocks', None), ('item_clusters', items), ('family_clusters', fams)):
            b = boot(diffs, 0.05, clusters=cl); out[f'delta_{key}'] = b; lb = L['delta_M1'][key]
            same(f'{model}/{c}/delta/{key}/mean', b['mean'], lb['mean']); same(f'{model}/{c}/delta/{key}/lo', b['ci'][0], lb['ci'][0], TOL); same(f'{model}/{c}/delta/{key}/hi', b['ci'][1], lb['ci'][1], TOL)
        jc = []
        for s, d in zip(seeds, diffs):
            msk = fl['SRRR6'][0]['COPY'] & fl[f'C1_s{s}'][0]['COPY']; jc.append(float(d[msk].mean()) if msk.any() else None)
        out['joint_copy'] = jc
        for a, b in zip(jc, L['delta_M1_joint_copy']): same(f'{model}/{c}/joint_copy', a, b['delta'])
        if c in ('ID', 'both_new'):
            tr = cum(fl['transplant'], 'M')[-1]; out['p1b'] = {}
            for n in [f'C3U4_s{s}' for s in seeds] + ['SRRR6']:
                f = fl[n]; R14 = cum(f, 'COPY')[-1]; E = tr & R14 & f[0]['LKA'] & f[0]['LKB']
                F = np.zeros(len(ids), bool)
                for k in range(1, len(f)): F |= ~(f[k]['LKA'] & f[k]['LKB'])
                out['p1b'][n] = dict(clean_all=int(tr.sum()), E=int(E.sum()), E_and_F=int((E & F).sum()), Mbar14=int(cum(f, 'M')[-1].sum()), R14=int(R14.sum()))
                lp = L['p1b'][n]
                for k, lk in (('clean_all', 'clean_all'), ('E', 'E'), ('E_and_F', 'E_and_F'), ('Mbar14', 'Mbar14_unfiltered'), ('R14', 'R14_unfiltered')):
                    same(f'{model}/{c}/p1b/{n}/{k}', out['p1b'][n][k], lp[lk])
            exp = any(out['p1b'][f'C3U4_s{s}']['E_and_F'] >= 1 for s in seeds); out['p1b_expectation'] = exp
            if exp != V['p1b_expectation'][c]: BAD.append(f'{model}/{c}/p1b_expectation')
        res['conds'][c] = out
    b = res['conds']['both_new']; gate = read(f'experiments/round30/results/prep30_gate_{model}.json')['conds']['both_new']['passes']
    cond = dict(gate=bool(gate), copy_ge_090=b['step1']['SRRR6']['COPY'] >= .9 and all(b['step1'][f'C1_s{s}']['COPY'] >= .9 for s in seeds),
                ci_above_0=b['delta_blocks']['ci'][0] > 0, joint_copy_positive=all(x is not None and x > 0 for x in b['joint_copy']))
    verdict = 'not evaluable' if not cond['gate'] else 'as expected' if all(cond.values()) else 'against expectation'
    res['primary'] = dict(conditions=cond, verdict=verdict, copy_c1=[b['step1'][f'C1_s{s}']['COPY'] for s in seeds])
    if verdict != V['primary']['verdict'] or cond != V['primary']['conditions']: BAD.append(f'{model}/primary verdict {verdict} {cond} vs {V["primary"]}')
    res['text_flag_agreement_min'] = agree_min
    return res


def p1a():
    V = read('experiments/round30/results/p1a_verdicts.json'); scs = rows(R / 'data/test30.jsonl'); res = dict(by_checkpoint={}); agree_min = 1.0
    for u in ('600', '1200'):
        vec = {}; per = {}
        for arm in ('C1', 'C3', 'C1U4', 'C3U4'):
            for s in (90, 91, 92):
                x = gz(R / f'results/p1a/{arm}-u{u}_s{s}.json.gz'); f, ag = run_all(x['steps'], scs); agree_min = min([agree_min] + [v for a in ag for v in a.values()])
                v = dict(Mbar=cum(f, 'M')[-1], J=cum(f, 'J')[-1], R=cum(f, 'COPY')[-1], M1=f[0]['M']); vec[arm, s] = v
                per[f'{arm}/s{s}'] = {k: int(a.sum()) for k, a in v.items()}
                for k in ('Mbar', 'J', 'R', 'M1'): same(f'p1a/{u}/{arm}/s{s}/{k}', per[f'{arm}/s{s}'][k], V['by_checkpoint'][u]['per_seed'][f'{arm}/s{s}'][k])
        eff = {}
        for k, (a, b) in {'state_h1': ('C3', 'C1'), 'state_h4': ('C3U4', 'C1U4'), 'unroll_ce': ('C1U4', 'C1'), 'unroll_l2': ('C3U4', 'C3')}.items():
            d = [vec[a, s]['Mbar'].astype(float) - vec[b, s]['Mbar'].astype(float) for s in (90, 91, 92)]
            e = boot(d, 0.025 if k.startswith('state') else 0.05) | dict(per_seed=[float(x.mean()) for x in d]); eff[k] = e; L = V['by_checkpoint'][u]['effects']['Mbar'][k]
            same(f'p1a/{u}/{k}/mean', e['mean'], L['mean']); same(f'p1a/{u}/{k}/lo', e['ci'][0], L['ci'][0], TOL); same(f'p1a/{u}/{k}/hi', e['ci'][1], L['ci'][1], TOL)
            pos = e['mean'] >= 0.20 and e['ci'][0] > 0 and sum(x > 0 for x in e['per_seed']) >= 2
            if pos != (L['cls'] == 'positive'): BAD.append(f'p1a/{u}/{k}: positive {pos} vs {L["cls"]}')
        res['by_checkpoint'][u] = dict(per_seed=per, effects=eff)
    res['text_flag_agreement_min'] = agree_min
    return res


def main():
    require_slurm()
    out = dict(p0a={m: p0a(m) for m in ('qwen3_32b', 'gemma')}, p1a=p1a())
    out['mismatches'] = BAD; out['tolerance'] = TOL; (PAPER / 'generated/r30_audit.json').write_text(json.dumps(out, indent=1, default=float))
    print('r30_audit', 'mismatches', len(BAD), 'agreement', {m: out['p0a'][m]['text_flag_agreement_min'] for m in out['p0a']}, out['p1a']['text_flag_agreement_min'], flush=True)
    for b in BAD[:40]: print('  ', b)
    sys.exit(1 if BAD else 0)


if __name__ == '__main__':
    main()
