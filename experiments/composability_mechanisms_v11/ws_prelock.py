"""v12 WS before the lock (GPU; PLAN v12 section 3 step 1): --backbone bart|t5 [--obj WS-...] [--alpha 0.5].
1. RRR-16 refit with the Table-1 recipe and comparison with the Table-1 fit (relative Frobenius < 1e-4, else reported);
2. the warm-started editor (alpha = 1 and 0.5) against RRR-16 on every dev (world, state) and op, latents only, before any training;
3. training of the five objectives x seeds 56-58 (alpha 1) and WS-C1 x seeds 56-58 (alpha 0.5); idempotent;
4. dev admission (rule 10: step 1 only): plus single-step success >= 0.90. WS-C1U4's planned admission (dev R_4 on the plus path) needs
   dev steps 2-4, which rule 10 forbids before the lock: its step-1 rate is recorded and the R_4 admission is left to the lead.
   Not admitted editors are not retrained (descriptive).
Recorded per editor: dev step-1 success (plus, minus), distance from the initialisation, training CE at start / end, seconds.
Output: local/ws_*.pt, results/ws_train_<bb>.json, results/train_new/ws_*.jsonl."""
import time
from lib12 import *


def ops_of(ed):
    return {op: ed[op] for op in ('plus', 'minus')}


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]
    only = sys.argv[sys.argv.index('--obj') + 1] if '--obj' in sys.argv else None
    t0 = time.time(); eng = engine8(bb); out = ROOT / f'results/ws_train_{bb}.json'; res = read(out) if out.exists() else {}
    fits = None
    if 'refit' not in res:
        res['refit'] = refit_check(bb); dump(out, res); print('refit', bb, json.dumps(res['refit']), flush=True)
    fits, _ = rrr16_refit(bb)
    for a in (1.0, 0.5):
        k = f'init_match_a{a:g}'
        if k not in res:
            with warm_start(fits, a): ed = lib11.make_editors('rank16', eng.d, SEEDS12[0])
            ref = fits if a == 1.0 else {op: dict(left=fits[op]['left'] * a, right=fits[op]['right'], bias=fits[op]['bias'] * a) for op in fits}
            res[k] = init_match(ed, ref, bb); dump(out, res); print(k, bb, json.dumps(res[k]), flush=True)
    jobs = [(o, s, 1.0) for o in WS_OBJ for s in SEEDS12] + [('WS-C1', s, 0.5) for s in SEEDS12]
    for obj, s, a in jobs:
        if only and obj != only: continue
        key = f'{obj}/s{s}' + ('' if a == 1.0 else f'/a{a:g}'); res = read(out) if out.exists() else {}
        if key in res: continue
        f = ws_path(bb, obj, s, a); t1 = time.time(); ed, hist, scale, beta = ws_train(eng, bb, obj, s, fits, a); tt = time.time() - t1
        pp = {op: dev_single(eng, bb, WS_D, 'natural', ops_of(ed), op_only=op) for op in ('plus', 'minus')}
        rec = dict(objective=obj, seed=s, alpha=a, beta=beta, updates=WS_UPDATES[obj], dev_step1=pp, admit_measure='dev plus step-1 success' if obj != 'WS-C1U4' else
                   'dev plus step-1 success (recorded); planned R_4 admission needs dev steps 2-4 (rule 10: after the lock, lead to decide)',
                   admitted=(pp['plus']['rate'] >= .90) if obj != 'WS-C1U4' else None, admitted_step1=pp['plus']['rate'] >= .90,
                   dist_from_init=dist_from_init(ed, fits, a), train_ce=ce_ends(hist), train_seconds=tt, seconds=time.time() - t1,
                   path=str(f.relative_to(ROOT)))
        save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, seed=s, kind='rank16', variant=obj, beta=beta, alpha=a,
                     updates=WS_UPDATES[obj], l2_scale=scale, rec=rec))
        write(ROOT / f'results/train_new/{f.stem}.jsonl', hist)
        res = read(out) if out.exists() else {}; res[key] = rec; dump(out, res)
        print('ws', bb, key, 'plus', round(pp['plus']['rate'], 4), 'minus', round(pp['minus']['rate'], 4), 'dist', json.dumps(rec['dist_from_init']),
              'ce', json.dumps(rec['train_ce']), round(tt), flush=True)
    res = read(out) if out.exists() else {}; res.setdefault('_jobs', []).append(dict(job=os.environ['SLURM_JOB_ID'], obj=only, seconds=time.time() - t0,
                                                                                     resources=eng.resources()))
    dump(out, res)


if __name__ == '__main__':
    main()
