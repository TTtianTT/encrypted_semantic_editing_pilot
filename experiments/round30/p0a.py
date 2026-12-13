"""P0-A and P1-B (PLAN sections 2 and 3). --model M --part run|analyze.
run (GPU, after protocol_lock.json): conf30 scenes; per condition the four controls (step 1) and every frozen editor (plus path);
  ID and both_new: chains to 2N=14 steps for the clean-slot transplant, S-RRR-6, S-RRR-5 and C3-U4 seeds (C1 to step 2); new_item and
  new_template: step 1 only. Every record keeps its decoded text. Shards per (condition, cell): results/p0a/<M>/<cond>__<cell>.json.gz.
analyze (CPU): results/p0a_verdicts_<M>.json (primary, secondary, P1-B)."""
import argparse
import gzip
import os
from lib30 import *
import prep30 as P

LOCK = R30 / 'protocol_lock.json'
LONG = ('ID', 'both_new')


def shard(model, cond, cell): return R30 / f'results/p0a/{model}/{cond}__{cell}.json.gz'


def put(f, v):
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(f.suffix + '.tmp')
    with gzip.open(tmp, 'wt') as g: json.dump(v, g)
    os.replace(tmp, f)


def get(f):
    with gzip.open(f, 'rt') as g: return json.load(g)


def check_lock(model):
    assert LOCK.exists() and read(LOCK).get('locked') is True, 'confirmation decodes only after protocol_lock.json'
    lk = read(LOCK); P.editor_records(model)
    assert sha(scene_file('conf30')) == lk['data']['conf30'], 'scene file changed'
    assert sha(P.lat_file(model, 'conf30')) == lk['data'][f'{model}_conf30_codes'], 'codes changed'
    for k, r in P.editor_records(model).items(): assert r['sha256'] == lk['editors'][model][k], (model, k)


def part_run(model):
    check_lock(model); eng = A29Engine(model); layer = LAYER[model]; t0 = time.time()
    allsc = scenes('conf30'); L = load(P.lat_file(model, 'conf30')); idx = {s: i for i, s in enumerate(L['scene_ids'])}
    eds = P.editors(model)
    for c in CONDS:
        scs = [s for s in allsc if s['cond'] == c]; ii = [idx[s['scene_id']] for s in scs]; X = L['codes'][ii].double(); pos = [L['pos'][i] for i in ii]
        for p, s in zip(pos, scs): assert p == slot_pos(eng, s)
        x0 = [s['start_state'] for s in scs]; ar = torch.arange(len(scs)); ids = [s['scene_id'] for s in scs]
        f = shard(model, c, 'controls')
        if not f.exists():
            put(f, dict(scene_ids=ids, recs=P.controls(eng, scs, pos, X, layer))); print('P0A controls', model, c, round(time.time() - t0), flush=True)
        n_long = 2 * N if c in LONG else 1
        f = shard(model, c, 'transplant')
        if not f.exists():
            steps = []
            for k in range(1, n_long + 1):
                tg = [(x + k) % N for x in x0]; steps.append(dict(states=tg, recs=eval_tasks(eng, scs, x0, tg, x0, pos, layer, X[ar, torch.tensor(tg)])))
            put(f, dict(scene_ids=ids, steps=steps)); print('P0A transplant', model, c, round(time.time() - t0), flush=True)
        for name, (fp, _) in eds.items():
            f = shard(model, c, name)
            if f.exists(): continue
            n = (2 if name.startswith('C1') else 2 * N) if c in LONG else 1
            V = X[ar, torch.tensor(x0)]; st = list(x0); steps = []
            for k in range(n):
                st = [(x + 1) % N for x in st]; V = fp('plus', V)            # the edit vector is iterated; the prompt text stays at x0
                steps.append(dict(states=list(st), recs=eval_tasks(eng, scs, x0, st, x0, pos, layer, V)))
            put(f, dict(scene_ids=ids, steps=steps)); r1 = steps[0]['recs']
            print('P0A', model, c, name, 'step1 COPY', round(okv(r1, 'COPY').mean(), 3), 'M1', round(m_of(r1).mean(), 3), round(time.time() - t0), flush=True)
    dump(R30 / f'results/p0a_{model}_complete.json', dict(model=model, layer=layer, resources=eng.resources(), seconds=time.time() - t0,
                                                          shards=sorted(str(p.relative_to(R30)) for p in (R30 / f'results/p0a/{model}').glob('*.json.gz'))))


# ---------------------------------------------------------------- analysis
def seeds_of(model): return (87, 88, 89) if model == 'qwen3_32b' else (84, 85, 86)


def traj(steps, fn):
    """per block: fn true at every step 1..k, for each k (list of arrays)."""
    acc = None; out = []
    for s in steps:
        v = fn(s['recs']); acc = v if acc is None else acc & v; out.append(acc.copy())
    return out


def part_analyze(model):
    S6, S5 = 'SRRR6', 'SRRR5'; seeds = seeds_of(model); gate = read(R30 / f'results/prep30_gate_{model}.json'); res = dict(model=model, gate={c: gate['conds'][c]['passes'] for c in CONDS})
    res['conds'] = {}
    for c in CONDS:
        G = lambda cell: get(shard(model, c, cell)); ctl = G('controls'); ids = ctl['scene_ids']; blocks = [int(i.split('_b')[1][:3]) for i in ids]
        allsc = {s['scene_id']: s for s in scenes('conf30')}; items = [allsc[i]['item'] for i in ids]; fams = [allsc[i]['family'] for i in ids]
        r = dict(n=len(ids), controls={k: {t: float(okv(v, t).mean()) for t in v} | dict(M=float(m_of(v).mean())) for k, v in ctl['recs'].items()})
        cells = {name: G(name) for name in [S6, S5] + [f'{v}_s{s}' for v in ('C1', 'C3U4') for s in seeds] + ['transplant']}
        st1 = {}
        for name, x in cells.items():
            r1 = x['steps'][0]['recs']
            st1[name] = dict(COPY=float(okv(r1, 'COPY').mean()), LKA=float(okv(r1, 'LKA').mean()), LKB=float(okv(r1, 'LKB').mean()),
                             M1=float(m_of(r1).mean()), M1_first=float(m_of(r1, 'ok_first').mean()), PREV=float(okv(r1, 'PREV').mean()),
                             NEXT=float(okv(r1, 'NEXT').mean()), M1_k=int(m_of(r1).sum()))
        r['step1'] = st1
        m6 = m_of(cells[S6]['steps'][0]['recs']); c1 = [m_of(cells[f'C1_s{s}']['steps'][0]['recs']) for s in seeds]
        diff = [m6.astype(float) - v.astype(float) for v in c1]
        r['delta_M1'] = dict(blocks=boot_blocks(diff), item_clusters=boot_blocks(diff, clusters=items), family_clusters=boot_blocks(diff, clusters=fams))
        cp6 = okv(cells[S6]['steps'][0]['recs'], 'COPY'); sub = []
        for s, v in zip(seeds, c1):
            cp = okv(cells[f'C1_s{s}']['steps'][0]['recs'], 'COPY'); msk = cp6 & cp
            sub.append(dict(seed=s, n=int(msk.sum()), delta=float((m6[msk].astype(float) - v[msk].astype(float)).mean()) if msk.any() else None))
        r['delta_M1_joint_copy'] = sub
        diff_first = [m_of(cells[S6]['steps'][0]['recs'], 'ok_first').astype(float) - m_of(cells[f'C1_s{s}']['steps'][0]['recs'], 'ok_first').astype(float) for s in seeds]
        r['delta_M1_first_letter'] = boot_blocks(diff_first)
        if c in LONG:
            tr = traj(cells['transplant']['steps'], m_of); r['long'] = {}
            for name in [S6, S5] + [f'C3U4_s{s}' for s in seeds] + ['transplant']:
                stp = cells[name]['steps']; M = traj(stp, m_of); R = traj(stp, lambda rr: okv(rr, 'COPY'))
                J = traj(stp, lambda rr: okv(rr, 'COPY') & okv(rr, 'PREV') & okv(rr, 'NEXT'))
                r['long'][name] = dict(Mbar=[int(v.sum()) for v in M], R=[int(v.sum()) for v in R], J=[int(v.sum()) for v in J],
                                       m=[int(m_of(s_['recs']).sum()) for s_ in stp])
            # P1-B (PLAN section 3)
            r['p1b'] = {}
            for name in [f'C3U4_s{s}' for s in seeds] + [S6]:
                stp = cells[name]['steps']; R = traj(stp, lambda rr: okv(rr, 'COPY'))[-1]; lk1 = okv(stp[0]['recs'], 'LKA') & okv(stp[0]['recs'], 'LKB')
                E = tr[-1] & R & lk1
                lk = [okv(s_['recs'], 'LKA') & okv(s_['recs'], 'LKB') for s_ in stp]; F = np.zeros(len(ids), bool); first = {}
                for b in range(len(ids)):
                    bad = [k + 1 for k in range(1, len(stp)) if not lk[k][b]]
                    if bad: F[b] = True
                    if E[b] and bad: first[bad[0]] = first.get(bad[0], 0) + 1
                ex = [ids[b] for b in range(len(ids)) if E[b] and F[b]][:5]
                r['p1b'][name] = dict(n=len(ids), clean_all=int(tr[-1].sum()), E=int(E.sum()), E_and_F=int((E & F).sum()),
                                      share=float((E & F).sum() / E.sum()) if E.sum() else None, first_error_step=first, examples=ex,
                                      Mbar14_unfiltered=int(traj(stp, m_of)[-1].sum()), R14_unfiltered=int(R.sum()))
        res['conds'][c] = r
    # primary (PLAN section 2): both-new
    b = res['conds']['both_new']; d = b['delta_M1']['blocks']
    cond_i = res['gate']['both_new']; cond_ii = b['step1'][S6]['COPY'] >= .90 and all(b['step1'][f'C1_s{s}']['COPY'] >= .90 for s in seeds)
    cond_iii = d['ci'][0] > 0; cond_iv = all(x['delta'] is not None and x['delta'] > 0 for x in b['delta_M1_joint_copy'])
    res['primary'] = dict(delta=d, conditions=dict(gate=cond_i, copy_ge_090=cond_ii, ci_above_0=cond_iii, joint_copy_positive=cond_iv),
                          holds=bool(cond_i and cond_ii and cond_iii and cond_iv),
                          verdict=('not evaluable' if not cond_i else 'as expected' if (cond_ii and cond_iii and cond_iv) else 'against expectation'))
    # P1-B expectation per condition: |E and F| >= 1 for at least one C3-U4 seed
    res['p1b_expectation'] = {c: any(res['conds'][c]['p1b'][f'C3U4_s{s}']['E_and_F'] >= 1 for s in seeds) for c in LONG}
    dump(R30 / f'results/p0a_verdicts_{model}.json', res); print('P0A primary', model, json.dumps(res['primary'])[:500], flush=True)


def main():
    require_slurm(); ap = argparse.ArgumentParser(); ap.add_argument('--model', required=True); ap.add_argument('--part', required=True); a = ap.parse_args()
    {'run': part_run, 'analyze': part_analyze}[a.part](a.model)


if __name__ == '__main__':
    main()
