"""v14 editors before the lock (GPU; PLAN v14 section 3 step 1): AU and WL2 (lib14.UNITS14), seeds 62-64. --backbone bart|t5 and one of
--time: per unit, wall time of single updates at the smallest and the largest S of its set (one warm-up update, then 3 timed updates at
  each; nothing saved), and the implied time of the 1200-update run (linear in S, at the set's mean S). Output: results/time14_<bb>.json.
--train [--only UNIT@SEED,...] (UNIT = AU, WL2-ws or WL2-id): idempotent (an editor already recorded is not retrained). Before the first
  WL2-ws editor of a backbone: the month RRR-16 refit against the Table-1 fit (lib12.refit_check) and the initialised editor against the
  RRR-16 operator on dev (lib12.init_match, latents only). Per editor: dev admission (rule 10: step 1 only; plus and minus single-step
  success both >= 0.90, as C3-U4 / WS), distance from the start (WL2-ws: lib12.dist_from_init; identity starts: ||Delta||_F and ||b||),
  training terms at start / end (first, mean of the first and of the last 50 updates), seconds.
Outputs: results/train14/<unit>_<bb>_<d>_s<s>.json, results/train14_init_<bb>.json, local/<unit>_<bb>_<d>_s<s>_u1200.pt,
results/train_new/<...>.jsonl (per-update history), results/train14_jobs_<bb>.jsonl."""
import time
from lib14 import *


def sync(): torch.cuda.synchronize()


def timing(eng, bb):
    out = {}
    for name, u in UNITS14.items():
        if u['backbone'] != bb: continue
        r = {}
        for S_ in (min(u['Sset']), max(u['Sset'])):
            train14(eng, name, SEEDS14[0], max_updates=1, Sset=(S_,)); sync(); t1 = time.time()
            train14(eng, name, SEEDS14[0], max_updates=3, Sset=(S_,)); sync(); r[S_] = (time.time() - t1) / 3
        a, b = min(r), max(r); slope = (r[b] - r[a]) / (b - a) if b > a else 0.; mean_S = float(np.mean(u['Sset']))
        per = r[a] + slope * (mean_S - a); out[name] = dict(sec_per_update={str(k): v for k, v in r.items()}, mean_S=mean_S, sec_per_update_mean_S=per,
                                                          est_seconds_1200=per * UPD14, est_hours_3_seeds=per * UPD14 * 3 / 3600)
        print('time', name, json.dumps(out[name]), flush=True)
    out['resources'] = eng.resources(); dump(ROOT / f'results/time14_{bb}.json', out)


def init_part(eng, bb):
    f = ROOT / f'results/train14_init_{bb}.json'
    if f.exists(): return read(f)
    t1 = time.time(); fits, _ = rrr16_refit(bb, 'month'); r = dict(refit_vs_table1=refit_check(bb, 'month'))
    with warm_start(fits): ed = lib11.make_editors('rank16', eng.d, SEEDS14[0])
    r['init_match_dev'] = init_match(ed, fits, bb, 'month'); r['seconds'] = time.time() - t1; dump(f, r); print('init', bb, json.dumps(r), flush=True); return r


def term_ends_steps(hist, key, k=50):
    """lib13.term_ends by update step: first = first logged value, first_k / last_k = mean over the logged values in the first / last k
    updates (every update for AU; WL2's CE monitor is logged every CE_EVERY updates, i.e. 2 values per window)."""
    v = [(h['step'], h[key]) for h in hist if key in h]
    if not v: return None
    T = hist[-1]['step']; a = [x for s, x in v if s <= k]; b = [x for s, x in v if s > T - k]
    return dict(first=v[0][1], first_k=float(np.mean(a)), last_k=float(np.mean(b)), k=k, logged_first=len(a), logged_last=len(b))


def dist_identity(ed):
    return {op: dict(delta_fro=float((ed[op].v.weight.T.double() @ ed[op].u.weight.T.double()).norm()), bias=float(ed[op].b.double().norm()))
            for op in ('plus', 'minus')}


def train(eng, bb, only):
    done = []
    for name, u in UNITS14.items():
        if u['backbone'] != bb: continue
        for s in SEEDS14:
            if only is not None and not any(q[0] == u['unit'] and (len(q) == 1 or int(q[1]) == s) for q in only): continue
            rf = rec_path(name, s)
            if rf.exists(): continue
            if u['init'] == 'RRR-16': init_part(eng, bb)
            d = u['domain']; f = ed_path(name, s); t1 = time.time(); ed, hist, scale, fits = train14(eng, name, s); tt = time.time() - t1
            ops = {op: ed[op] for op in ('plus', 'minus')}
            pp = {op: dev_single(eng, bb, d, 'natural', ops, op_only=op) for op in ('plus', 'minus')}
            rec = dict(name=name, **{k: v for k, v in u.items() if k != 'Sset'}, Sset=list(u['Sset']), seed=s, updates=upd_of(name), dev_step1=pp,
                       admitted=bool(pp['plus']['rate'] >= .90 and pp['minus']['rate'] >= .90),
                       dist_from_init=dist_from_init(ed, fits) if fits is not None else dist_identity(ed),
                       train_terms={k: term_ends_steps(hist, k) for k in ('ce', 'l2', 'loss')}, S_drawn_mean=float(np.mean([h['S'] for h in hist])),
                       train_seconds=tt, seconds=time.time() - t1, job=os.environ['SLURM_JOB_ID'], path=str(f.relative_to(ROOT)))
            save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, seed=s, kind='rank16', variant=name, domain=d, updates=upd_of(name),
                         l2_scale=scale, rec=rec))
            write(ROOT / f'results/train_new/{f.stem}.jsonl', hist); rf.parent.mkdir(parents=True, exist_ok=True); dump(rf, rec); done.append(f'{name}@{s}')
            print('train14', name, s, 'admitted', rec['admitted'], 'plus', round(pp['plus']['rate'], 4), 'minus', round(pp['minus']['rate'], 4),
                  'terms', json.dumps({k: v and {kk: round(vv, 5) for kk, vv in v.items() if kk != 'k'} for k, v in rec['train_terms'].items()}),
                  'sec', round(tt), flush=True)
    return done


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb)
    if '--time' in sys.argv: timing(eng, bb); return
    assert '--train' in sys.argv
    only = [x.split('@') for x in sys.argv[sys.argv.index('--only') + 1].split(',')] if '--only' in sys.argv else None
    done = train(eng, bb, only)
    with open(ROOT / f'results/train14_jobs_{bb}.jsonl', 'a') as g:
        g.write(json.dumps(dict(job=os.environ['SLURM_JOB_ID'], only=only, trained=done, seconds=time.time() - t0, resources=eng.resources())) + '\n')


if __name__ == '__main__':
    main()
