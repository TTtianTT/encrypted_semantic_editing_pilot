"""v13 warm starts before the lock (GPU; PLAN v13 section 3 step 1): --backbone bart|t5 [--only OBJ@DOMAIN[@SEED],...].
1. init (once per backbone): RRR-16 refit (lib12.rrr16_refit, the v4 gates.py recipe) on month and weekday; each compared with the Table-1
   fit (relative Frobenius of Delta and of the bias; PLAN: < 1e-4, else reported) and, for month, with v12's refit; the warm-started editor
   against the RRR-16 operator on every dev (world, state) and op, latents only (lib12.init_match), before any training.
2. training of WSC (WS-C3U4 month), WSP (WS-PCU4 month) and WSD (WS-C1 and WS-C3U4 weekday) x seeds 59-61; idempotent (an editor
   already saved is not retrained).
3. dev admission (rule 10: step 1 only): plus and minus single-step success on dev both >= 0.90. Not admitted editors are not retrained.
Recorded per editor: dev step-1 success per op, distance from the initialisation, training terms at start / end (CE; L2 for WS-C3U4; probe
CE for WS-PCU4; fields first, first_k, last_k, k), seconds. Output: results/ws13_init_<bb>.json, results/ws13_train/<bb>_<obj>_<d>_s<s>.json,
local/ws13_*.pt, results/train_new/ws13_*.jsonl."""
import time
from lib13 import *


def init_part(eng, bb):
    out = ROOT / f'results/ws13_init_{bb}.json'; res = read(out) if out.exists() else {}
    for d in ('month', 'weekday'):
        if d in res: continue
        t1 = time.time(); r = dict(refit_vs_table1=refit_check(bb, d)); fits, _ = rrr16_refit(bb, d)
        if d == 'month': r['refit_vs_v12'] = fit_diff(v12_refit(bb, d), fits)
        with warm_start(fits): ed = lib11.make_editors('rank16', eng.d, SEEDS13[0])
        r['init_match_dev'] = init_match(ed, fits, bb, d); r['seconds'] = time.time() - t1
        res[d] = r; dump(out, res); print('init', bb, d, json.dumps(r), flush=True)
    return res


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb); init_part(eng, bb)
    only = [x.split('@') for x in sys.argv[sys.argv.index('--only') + 1].split(',')] if '--only' in sys.argv else None
    jobs = [(u, o, d, s) for u, o, d in WS13 for s in SEEDS13
            if only is None or any(q[0] == o and q[1] == d and (len(q) == 2 or int(q[2]) == s) for q in only)]
    done = []
    for u, obj, d, s in jobs:
        rf = ws13_rec(bb, obj, d, s)
        if rf.exists(): continue
        fits, _ = rrr16_refit(bb, d); f = ws13_path(bb, obj, d, s); t1 = time.time()
        ed, hist, scale, beta = ws13_train(eng, bb, obj, d, s, fits); tt = time.time() - t1
        ops = {op: ed[op] for op in ('plus', 'minus')}
        pp = {op: dev_single(eng, bb, d, 'natural', ops, op_only=op) for op in ('plus', 'minus')}
        rec = dict(unit=u, objective=obj, domain=d, seed=s, beta=beta, updates=UPD13[obj], dev_step1=pp,
                   admitted=bool(pp['plus']['rate'] >= .90 and pp['minus']['rate'] >= .90), dist_from_init=dist_from_init(ed, fits),
                   train_terms={k: term_ends(hist, k) for k in ('ce', 'l2', 'probe', 'loss')}, train_seconds=tt, seconds=time.time() - t1,
                   job=os.environ['SLURM_JOB_ID'], path=str(f.relative_to(ROOT)))
        save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, seed=s, kind='rank16', variant=obj, domain=d, beta=beta,
                     updates=UPD13[obj], l2_scale=scale, rec=rec))
        write(ROOT / f'results/train_new/{f.stem}.jsonl', hist); rf.parent.mkdir(parents=True, exist_ok=True); dump(rf, rec); done.append(f'{obj}@{d}@{s}')
        print('ws13', bb, obj, d, s, 'admitted', rec['admitted'], 'plus', round(pp['plus']['rate'], 4), 'minus', round(pp['minus']['rate'], 4),
              'dist', json.dumps(rec['dist_from_init']), 'ce', json.dumps(rec['train_terms']['ce']), round(tt), flush=True)
    jf = ROOT / f'results/ws13_jobs_{bb}.jsonl'
    with open(jf, 'a') as g: g.write(json.dumps(dict(job=os.environ['SLURM_JOB_ID'], only=only, trained=done, seconds=time.time() - t0, resources=eng.resources())) + '\n')


if __name__ == '__main__':
    main()
