"""v11 editors (GPU, before the lock; train worlds only; dev only for admission; PLAN v11 section 2). --backbone bart|t5 --part PC|TFB|CONS
[--domain d] [--branch b]. Idempotent (an editor already saved is not retrained). Seeds 53-55 (seed_registry11.py).
PC  : PC1 (600 updates), PCU4 (1200), PConly (1200) x beta {0.1, 1, 10} x seeds (lib11.train_pc); combinations PC_DOMAINS.
      Admission: PC1 dev single-step success >= 0.90; PCU4 dev R_4 on the plus path >= 0.90 (R_4 is trajectory success, so steps 1-4 are
      all >= 0.90); otherwise one retrain with twice the updates. PConly: no admission (dev measures recorded).
TFB : TFcyc and TFinv (lib10.train_tf, v10 definitions, rank 16, all tokens, 600 updates) x beta {0.1, 1, 10, 100, 1000} x seeds, BART
      month and T5Gemma month. Budget rule (PLAN v11, fixed before the lock): on T5Gemma the first job times 50 updates of each objective
      (seed 53, beta 1, not saved) and one dev admission pass; if the projected T5Gemma TFB cost exceeds 10 GPU h, T5Gemma uses seeds 53
      and 54 only. Admission: dev single >= 0.90, otherwise one retrain with 1200 updates; unadmitted editors are kept (descriptive).
CONS: per attribute view (wm-w, wm-m): C1 (one-step CE, 600 updates) and C3-U4 (unrolled CE + L2, lambda 1, S in 1..4, 1200 updates),
      trained on wm train worlds with single steps of that attribute only (the other attribute of each batch item uniform over the
      pool). Admission as v10: C1 dev single >= 0.90; C3-U4 dev R_4 (plus) >= 0.90; otherwise one retrain with twice the updates.
Output: local/n11_<bb>_<v>_<d>_s<s>_u<upd>[_b<beta>].pt, results/train11_<bb>_<part>.json, results/train_new/*.jsonl,
results/tfb_timing_t5.json."""
import time
from lib11 import *


def save_ed(f, ed, hist, **meta):
    save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, **meta)); write(ROOT / f'results/train_new/{f.stem}.jsonl', hist)


def ops_of(ed):
    return {op: ed[op] for op in ('plus', 'minus')}


def dev_measures(eng, bb, d, ed, unrolled):
    pp = {op: dev_single(eng, bb, d, 'natural', ops_of(ed), op_only=op) for op in ('plus', 'minus')}
    k, n = pp['plus']['k'] + pp['minus']['k'], pp['plus']['n'] + pp['minus']['n']
    rec = dict(single=dict(n=n, k=k, rate=k / n, ci95=wilson(k, n)), single_plus=pp['plus'], single_minus=pp['minus'])
    if unrolled: rec['R_plus'] = dev_chain(eng, bb, d, 'natural', ops_of(ed), ['plus'] * 4)
    return rec


def train_one(eng, bb, v, d, s, upd, beta=None):
    f = path11(bb, v, d, s, upd, beta)
    if f.exists(): return load(f)['rec']
    t1 = time.time()
    if v in PC_BRANCH: ed, hist = train_pc(eng, bb, d, s, v, beta, upd); scale = None
    elif v in TFB_OBJ: ed, hist, scale = train_tf(eng, bb, d, s, v, beta, upd)
    elif v == 'C1': ed, hist, scale = train_editor(eng, bb, d, 'natural', 'C1', s, updates=upd)
    elif v == 'C3U4': ed, hist, scale = train_unrolled(eng, bb, d, s, (1, 2, 3, 4), updates=upd, l2_weight=1.0)
    else: raise KeyError(v)
    tt = time.time() - t1; unrolled = v in ('PCU4', 'PConly', 'C3U4'); rec = dev_measures(eng, bb, d, ed, unrolled)
    rec['admit_measure'] = rec['R_plus'][3] if unrolled else rec['single']; rec['train_seconds'] = tt; rec['seconds'] = time.time() - t1
    save_ed(f, ed, hist, seed=s, kind='rank16', variant=v, beta=beta, updates=upd, l2_scale=scale, rec=rec); return rec


def admitted(eng, bb, v, d, s, upd, beta=None, admission=True, retrain_updates=None):
    r = train_one(eng, bb, v, d, s, upd, beta); ok = r['admit_measure']['rate'] >= .90; out = dict(updates=upd, beta=beta, dev=r, admitted=ok if admission else None)
    if admission and not ok:
        u2 = retrain_updates or 2 * upd; r2 = train_one(eng, bb, v, d, s, u2, beta); ok2 = r2['admit_measure']['rate'] >= .90
        out = dict(updates=u2, beta=beta, dev=r2, first=r, admitted=ok2, note=None if ok2 else 'not admitted')
    out['path'] = str(path11(bb, v, d, s, out['updates'], beta).relative_to(ROOT)); return out


def tfb_timing(eng, bb, d):
    """50 updates of each objective (seed 53, beta 1; not saved) and one dev admission pass; projection of the TFB cost on this backbone."""
    f = ROOT / f'results/tfb_timing_{bb}.json'
    if f.exists(): return read(f)
    per = {}
    for v in TFB_OBJ:
        torch.cuda.synchronize(); t1 = time.time(); ed, _, _ = train_tf(eng, bb, d, 53, v, 1.0, 50); torch.cuda.synchronize(); per[v] = (time.time() - t1) / 50
    t1 = time.time(); dev_measures(eng, bb, d, ed, False); t_dev = time.time() - t1
    n_ed = len(TFB_BETAS) * len(SEEDS11)
    base = sum(n_ed * (600 * per[v] + t_dev) for v in TFB_OBJ) / 3600
    worst = sum(n_ed * (600 * per[v] + 1200 * per[v] + 2 * t_dev) for v in TFB_OBJ) / 3600
    res = dict(backbone=bb, domain=d, seconds_per_update=per, dev_admission_seconds=t_dev, editors_per_objective=n_ed,
               projected_gpu_hours_training=base, projected_gpu_hours_if_every_editor_retrains=worst,
               rule='PLAN v11 TFbeta: if the projected T5Gemma part exceeds 10 GPU h, T5Gemma uses seeds 53 and 54 only (both must pass)',
               triggered=bool(bb == 't5' and base > 10), seeds=[53, 54] if bb == 't5' and base > 10 else list(SEEDS11))
    dump(f, res); print('tfb_timing', json.dumps(res), flush=True); return res


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; part = sys.argv[sys.argv.index('--part') + 1]
    only_d = sys.argv[sys.argv.index('--domain') + 1] if '--domain' in sys.argv else None
    only_b = sys.argv[sys.argv.index('--branch') + 1] if '--branch' in sys.argv else None
    t0 = time.time(); eng = engine8(bb); out = ROOT / f'results/train11_{bb}_{part}.json'; res = read(out) if out.exists() else {}
    log = lambda key, rec: print('train11', bb, part, key, rec['updates'], rec.get('beta'), round(rec['dev']['admit_measure']['rate'], 4), rec['admitted'],
                                 round(rec['dev']['seconds']), flush=True)
    def run(key, *a, **kw):
        nonlocal res
        res = read(out) if out.exists() else {}
        if key not in res: r = admitted(eng, *a, **kw); res = read(out) if out.exists() else {}; res[key] = r; dump(out, res); log(key, r)
    if part == 'PC':
        for b, d in PC_DOMAINS:
            if b != bb or (only_d and d != only_d): continue
            for v, upd in (('PC1', 600), ('PCU4', 1200), ('PConly', 1200)):
                if only_b and v != only_b: continue
                for beta in ((None,) if v == 'PConly' else PC_BETAS):
                    for s in SEEDS11: run(f'{v}/{d}/b{beta}/s{s}', bb, v, d, s, upd, beta, admission=v != 'PConly')
    elif part == 'TFB':
        d = 'month'; seeds = tfb_timing(eng, bb, d)['seeds']
        for v in TFB_OBJ:
            if only_b and v != only_b: continue
            for beta in TFB_BETAS:
                for s in seeds: run(f'{v}/{d}/b{beta:g}/s{s}', bb, v, d, s, 600, beta, retrain_updates=1200)
    elif part == 'CONS':
        for d in WM_VIEWS:
            if only_d and d != only_d: continue
            for v, upd in (('C1', 600), ('C3U4', 1200)):
                if only_b and v != only_b: continue
                for s in SEEDS11: run(f'{v}/{d}/s{s}', bb, v, d, s, upd)
    res = read(out) if out.exists() else {}; res.setdefault('_jobs', []).append(dict(job=os.environ['SLURM_JOB_ID'], part=part, domain=only_d, branch=only_b,
                                                                                     seconds=time.time() - t0, resources=eng.resources()))
    dump(out, res)


if __name__ == '__main__':
    main()
