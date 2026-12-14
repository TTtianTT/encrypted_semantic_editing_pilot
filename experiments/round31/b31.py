"""Experiment B (PLAN section 3): Gemma 2 2B weekday, test30, C3 and C3-U4 (1,200 updates, seeds 90-92) at layers 5 and 10, plus path 14 steps,
COPY PREV NEXT (round-30 decoding lengths and parsers, full records). Controlled re-test, not blind.
--part run (GPU, after protocol.json): layer-10 editors (round-29 b29 files), layer-5 editors (round-30 P1-A files) rerun with the same code,
  the clean slot at both layers and the true target sentence, every step. results/b31/<cell>.json.gz.
--part analyze (CPU): results/b31_verdicts.json."""
import argparse
import gzip
import os
from lib31 import *
import prep31 as P
from p1a import load_step30          # round 30, read only: loads a slot-pair editor file (round-29 b29 files have the same format)

LOCK = R31 / 'protocol.json'
SEEDS = (90, 91, 92)
ARMS = ('C3', 'C3U4')
TASKS_B = ('COPY', 'PREV', 'NEXT')


def efile(layer, arm, s):
    return R29 / f'local/b29_{arm}_s{s}_u1200.pt' if layer == 10 else R30 / read(R30 / 'results/p1a_train.json')['editors'][f'{arm}/s{s}']['checkpoints']['1200']['path']


def shard(cell): return R31 / f'results/b31/{cell}.json.gz'


def put(f, v):
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(f.suffix + '.tmp')
    with gzip.open(tmp, 'wt') as g: json.dump(v, g)
    os.replace(tmp, f)


def getz(f):
    with gzip.open(f, 'rt') as g: return json.load(g)


def run_tasks(eng, scs, targets, pos=None, layer=None, V=None):
    """round-30 prompts (source sentence when patched, target sentence otherwise) and parsers, plus tokens, EOS, stop reason and length."""
    out = {}; x0 = [s['start_state'] for s in scs]
    for t in TASKS_B:
        o = gen_full(eng, t, scs, x0 if V is not None else targets, pos, layer, V, max_new=MAXNEW30[t])
        out[t] = [dict(parse(t, oo, s, tg, a), tokens=oo['tokens'], length=oo['length'], stop=oo['stop'], ended=oo['ended']) for oo, s, tg, a in zip(o, scs, targets, x0)]
    return out


def part_run():
    assert LOCK.exists() and read(LOCK).get('locked') is True; lk = read(LOCK)
    for k, h in lk['experiment_B']['editors'].items(): assert sha(efile(int(k.split('/')[0][1:]), k.split('/')[1], int(k.split('/')[2][1:]))) == h, k
    eng = A29Engine('gemma'); scs = lib30.scenes('test30'); t0 = time.time(); n = len(scs); ar = torch.arange(n); x0 = [s['start_state'] for s in scs]
    codes = {5: load(R30 / 'local/gemma_test30_codes.pt'), 10: load(P.lat_file('gemma', 'test30', 10))}
    assert sha(P.lat_file('gemma', 'test30', 10)) == lk['experiment_B']['L10_codes'] and sha(R30 / 'local/gemma_test30_codes.pt') == lk['experiment_B']['L5_codes']
    for c in codes.values(): assert list(c['scene_ids']) == [s['scene_id'] for s in scs]
    pos = list(codes[5]['pos']); assert list(codes[10]['pos']) == pos
    f = shard('true_target')
    if not f.exists():
        put(f, dict(steps=[dict(states=[(x + k) % N for x in x0], recs=run_tasks(eng, scs, [(x + k) % N for x in x0])) for k in range(1, 2 * N + 1)]))
    for layer in (5, 10):
        X = codes[layer]['codes'].double(); f = shard(f'clean_L{layer}')
        if not f.exists():
            steps = []
            for k in range(1, 2 * N + 1):
                tg = [(x + k) % N for x in x0]; steps.append(dict(states=tg, recs=run_tasks(eng, scs, tg, pos, layer, X[ar, torch.tensor(tg)])))
            put(f, dict(steps=steps)); print('B31 clean', layer, round(time.time() - t0), flush=True)
        for arm in ARMS:
            for s in SEEDS:
                f = shard(f'L{layer}_{arm}_s{s}')
                if f.exists(): continue
                ef = efile(layer, arm, s); c = load(ef); assert int(c['layer']) == layer and int(c['updates']) == 1200 and c['arm'] == arm and int(c['seed']) == s
                fn = load_step30(ef); V = X[ar, torch.tensor(x0)]; steps = []
                for k in range(1, 2 * N + 1):
                    V = fn('plus', V); tg = [(x + k) % N for x in x0]; steps.append(dict(states=tg, recs=run_tasks(eng, scs, tg, pos, layer, V)))
                put(f, dict(steps=steps, editor=str(ef), editor_sha256=sha(ef)))
                print('B31', layer, arm, s, 'R14', int(np.logical_and.reduce([np.array([r['ok'] for r in st['recs']['COPY']]) for st in steps]).sum()), round(time.time() - t0), flush=True)
    dump(R31 / 'results/b31_complete.json', dict(resources=eng.resources(), seconds=time.time() - t0))


# ---------------------------------------------------------------- analysis (flags rebuilt from texts)
def flags(x, scs):
    out = []
    for st in x['steps']:
        R = st['recs']; tg = st['states']
        c = np.array([copy_ok(r, s, t) for r, s, t in zip(R['COPY'], scs, tg)])
        pv = np.array([lib27d.answer(r['text'], D) == (t - 1) % N for r, t in zip(R['PREV'], tg)])
        nx = np.array([lib27d.answer(r['text'], D) == (t + 1) % N for r, t in zip(R['NEXT'], tg)])
        out.append(dict(COPY=c, PREV=pv, NEXT=nx, J=c & pv & nx))
    return out


def cum(F, key): return np.logical_and.reduce([f[key] for f in F])


def first_err(F):
    out = []
    for i in range(len(F[0]['J'])):
        out.append(next((k + 1 for k in range(len(F)) if not F[k]['J'][i]), None))
    return out


def err_classes(x, task):
    cls = {}
    for st in x['steps']:
        for r, t in zip(st['recs'][task], st['states']):
            want = (t - 1) % N if task == 'PREV' else (t + 1) % N; a = lib27d.answer(r['text'], D)
            if a == want: continue
            k = 'truncated' if not r.get('ended', True) else 'no_day' if a is None else 'echo' if a == t else 'wrong_day'
            cls[k] = cls.get(k, 0) + 1
    return cls


def boot(d, reps, seed, clusters=None):
    rng = np.random.default_rng(seed); n = len(d); out = []
    if clusters is None:
        for _ in range(reps): out.append(float(d[rng.integers(0, n, n)].mean()))
    else:
        cl = np.unique(clusters); idx = {c: np.flatnonzero(clusters == c) for c in cl}
        for _ in range(reps): sel = np.concatenate([idx[c] for c in rng.choice(cl, len(cl))]); out.append(float(d[sel].mean()))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def part_analyze(reps=5000):
    scs = lib30.scenes('test30'); n = len(scs); res = dict(n=n, note='controlled re-test on test30 (layer 5 seen); flags rebuilt from texts')
    tt = getz(shard('true_target')); res['true_target'] = {k: int(cum(flags(tt, scs), k).sum()) for k in ('COPY', 'PREV', 'NEXT', 'J')}
    J = {}; per = {}
    for layer in (5, 10):
        cl = flags(getz(shard(f'clean_L{layer}')), scs); res[f'clean_L{layer}'] = {k: int(cum(cl, k).sum()) for k in ('COPY', 'PREV', 'NEXT', 'J')}
        for arm in ARMS:
            for s in SEEDS:
                x = getz(shard(f'L{layer}_{arm}_s{s}')); F = flags(x, scs); J[layer, arm, s] = cum(F, 'J').astype(float)
                fe = [v for v in first_err(F) if v is not None]
                per[f'L{layer}/{arm}/s{s}'] = dict(R14=int(cum(F, 'COPY').sum()), PREV14=int(cum(F, 'PREV').sum()), NEXT14=int(cum(F, 'NEXT').sum()), J14=int(cum(F, 'J').sum()),
                                                  J_by_step=[int(np.logical_and.reduce([F[j]['J'] for j in range(k + 1)]).sum()) for k in range(14)],
                                                  first_error_median=float(np.median(fe)) if fe else None, first_error_counts={int(k): fe.count(k) for k in sorted(set(fe))},
                                                  PREV_errors=err_classes(x, 'PREV'), NEXT_errors=err_classes(x, 'NEXT'),
                                                  truncated={t: int(sum(not r['ended'] for st in x['steps'] for r in st['recs'][t])) for t in TASKS_B})
    res['per_seed'] = per
    gap = {L: np.mean([J[L, 'C3U4', s] - J[L, 'C3', s] for s in SEEDS], 0) for L in (5, 10)}
    d = gap[5] - gap[10]; item = np.array([s['item'] for s in scs])
    res['gap_C3U4_minus_C3'] = {f'L{L}': dict(value=float(gap[L].mean()), ci95=boot(gap[L], reps, BOOT_B + L), per_seed=[float((J[L, 'C3U4', s] - J[L, 'C3', s]).mean()) for s in SEEDS]) for L in (5, 10)}
    res['DiD'] = dict(value=float(d.mean()), ci95_scene=boot(d, reps, BOOT_B), ci95_item=boot(d, reps, BOOT_B + 1, item), reps=reps,
                      per_seed=[float(((J[5, 'C3U4', s] - J[5, 'C3', s]) - (J[10, 'C3U4', s] - J[10, 'C3', s])).mean()) for s in SEEDS])
    res['J14'] = {f'L{L}/{a}': [int(J[L, a, s].sum()) for s in SEEDS] for L in (5, 10) for a in ARMS}
    # agreement of the layer-5 rerun with the round-30 P1-A records (texts)
    agree = {}
    for arm in ARMS:
        for s in SEEDS:
            a = getz(shard(f'L5_{arm}_s{s}')); b = getz(R30 / f'results/p1a/{arm}-u1200_s{s}.json.gz')
            agree[f'{arm}/s{s}'] = {t: int(sum(p['text'] == q['text'] for sa, sb in zip(a['steps'], b['steps']) for p, q in zip(sa['recs'][t], sb['recs'][t]))) for t in TASKS_B}
    res['L5_rerun_vs_round30'] = dict(per_cell=agree, records_per_task=14 * n)
    dump(R31 / 'results/b31_verdicts.json', res)
    print('B31 J14', json.dumps(res['J14']), 'DiD', round(res['DiD']['value'], 4), [round(v, 4) for v in res['DiD']['ci95_scene']], 'gap', json.dumps({k: round(v['value'], 3) for k, v in res['gap_C3U4_minus_C3'].items()}), flush=True)


def main():
    require_slurm(); ap = argparse.ArgumentParser(); ap.add_argument('--part', required=True); ap.add_argument('--reps', type=int, default=5000); a = ap.parse_args()
    {'run': part_run, 'analyze': lambda: part_analyze(a.reps)}[a.part]()


if __name__ == '__main__':
    main()
