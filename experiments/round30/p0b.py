"""P0-B (PLAN section 4): Qwen3 32B PREV after S-RRR-6 on the 160 confirm29 weekday scenes, plus path, 14 steps.
--part rescore (CPU): the saved round-29 texts (S-RRR-6 and the clean target), three scorings -> results/p0b_rescore.json.
--part replay (GPU, after protocol_lock.json): arms srrr6 / clean / true_text at 16 new tokens (reproduction check against the saved
  texts), then at 64 new tokens; the constrained readout (seven candidates) per record. results/p0b/<arm>_<limit>.json.gz.
--part analyze (CPU): results/p0b_verdicts.json. The U1' verdict of round 27 stays failed whatever this unit finds."""
import argparse
import gzip
import os
from lib30 import *
import a29

MODEL = 'qwen3_32b'
LOCK = R30 / 'protocol_lock.json'
DAYW = [d.lower() for d in DAYS]
WORD = re.compile(r'\b(' + '|'.join(DAYW) + r')\b', re.I)
ARMS = ('srrr6', 'clean', 'true_text')


# ---------------------------------------------------------------- scorings (fixed in PLAN section 4 before the replay)
def sc_old(t): return lib27d.answer(t, D)


def sc_strict(t):
    s = t.strip()
    if s.endswith('.'): s = s[:-1].strip()
    return DAYW.index(s.lower()) if s.lower() in DAYW else None


def days_in(t): return [DAYW.index(m.group(1).lower()) for m in WORD.finditer(t)]


def sc_last(t, ended):
    d = days_in(t); return d[-1] if (d and ended) else None


def sc_unique(t, queried):
    ds = set(days_in(t))
    if len(ds) == 1: return next(iter(ds))
    rest = ds - {queried}
    return next(iter(rest)) if len(rest) == 1 else None


def score_all(t, ended, queried):
    return dict(old=sc_old(t), strict=sc_strict(t), last=sc_last(t, ended), unique=sc_unique(t, queried))


def saved_texts():
    run = json.load(gzip.open(R29 / 'results/a29_run_qwen3_32b.json.gz', 'rt'))
    return {arm: run[k] for arm, k in (('srrr6', 'weekday/SRRR6/plus'), ('clean', 'weekday/oracle/plus'))}


def summarise(per_step, want):
    """per_step: list over steps of lists over worlds of parsed answers; want: same shape, the right answers."""
    ok = np.array([[a == w for a, w in zip(A, W)] for A, W in zip(per_step, want)], dtype=bool)   # (steps, worlds)
    return dict(U1=int(ok[0].sum()), Ubar=int(np.logical_and.reduce(ok, 0).sum()), per_step=[int(x) for x in ok.sum(1)], n=int(ok.shape[1]))


def part_rescore():
    out = {}
    for arm, x in saved_texts().items():
        st = [s['states'] for s in x['steps']]; recs = [s['recs']['PREV'] for s in x['steps']]
        want = [[(q - 1) % N for q in S_] for S_ in st]; r = {}
        for key in ('old', 'strict', 'last', 'unique'):
            ans = [[score_all(rr['text'], True, q)[key] for rr, q in zip(R_, S_)] for R_, S_ in zip(recs, st)]
            r[key] = summarise(ans, want)
        r['note'] = 'saved round-29 records keep the text only (no EOS flag): last-word scoring treats every saved output as ended'
        out[arm] = r
    dump(R30 / 'results/p0b_rescore.json', out); print('P0B rescore', json.dumps({a: {k: (v['U1'], v['Ubar']) for k, v in r.items() if k != 'note'} for a, r in out.items()}), flush=True)


# ---------------------------------------------------------------- replay
def shard(arm, lim): return R30 / f'results/p0b/{arm}_{lim}.json.gz'


def put(f, v):
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(f.suffix + '.tmp')
    with gzip.open(tmp, 'wt') as g: json.dump(v, g)
    os.replace(tmp, f)


def part_replay():
    assert LOCK.exists() and read(LOCK).get('locked') is True, 'replay only after protocol_lock.json'
    lk = read(LOCK); f_lat = a29.lconf(MODEL, D); assert sha(f_lat) == lk['data']['p0b_confirm29_latents'] and sha(lib29.wfile29(D)) == lk['data']['p0b_confirm29_worlds']
    eng = A29Engine(MODEL); layer = LAYER[MODEL]; L = load(f_lat); X = L['latents'].double(); pos = L['pos']
    wmap = {w['world_id']: w for w in worlds29(D, CONF)}; ws = [wmap[i] for i in L['world_ids']]; x0 = [w['start_state'] for w in ws]; ar = torch.arange(len(ws))
    fp = a29.cells(MODEL, D, 'A')['SRRR6'][0]; saved = saved_texts(); t0 = time.time(); cands = DAYS
    for lim in (16, 64):
        for arm in ARMS:
            f = shard(arm, lim)
            if f.exists(): continue
            V = X[ar, torch.tensor(x0)]; steps = []
            for k in range(1, 2 * N + 1):
                tg = [(x + k) % N for x in x0]
                if arm == 'srrr6': V = fp('plus', V); texts = [content29('PREV', w, s, D) for w, s in zip(ws, x0)]; Vk = V
                elif arm == 'clean': Vk = X[ar, torch.tensor(tg)]; texts = [content29('PREV', w, s, D) for w, s in zip(ws, x0)]
                else: Vk = None; texts = [content29('PREV', w, s, D) for w, s in zip(ws, tg)]
                o = gen_texts(eng, texts, pos if Vk is not None else None, layer if Vk is not None else None, Vk, max_new=lim)
                lp = cand_logprob(eng, texts, cands, pos if Vk is not None else None, layer if Vk is not None else None, Vk) if lim == 64 else None
                recs = []
                for i, oo in enumerate(o):
                    r = dict(oo, day=tg[i], **score_all(oo['text'], oo['ended'], tg[i]))
                    if lp is not None: r['logprob'] = [round(float(v), 4) for v in lp[i]]; r['constrained'] = int(lp[i].argmax())
                    recs.append(r)
                steps.append(dict(states=tg, recs=recs))
            res = dict(arm=arm, limit=lim, world_ids=L['world_ids'], steps=steps, seconds=time.time() - t0)
            if lim == 16 and arm in saved:
                same = [[a['text'] == b['text'] for a, b in zip(s['recs'], sv['recs']['PREV'])] for s, sv in zip(steps, saved[arm]['steps'])]
                res['reproduction'] = dict(records=int(sum(map(len, same))), identical=int(sum(map(sum, same))))
                print('P0B reproduction', arm, res['reproduction'], flush=True)
            put(f, res); print('P0B', arm, lim, round(time.time() - t0), flush=True)
            if 'reproduction' in res and res['reproduction']['identical'] < .99 * res['reproduction']['records']:
                dump(R30 / 'results/p0b_stopped.json', dict(reason='16-token replay does not reproduce the saved texts (PLAN section 4)', arm=arm, **res['reproduction']))
                raise SystemExit('P0-B stopped: reproduction below 99%')
    dump(R30 / 'results/p0b_complete.json', dict(resources=eng.resources(), seconds=time.time() - t0))


def part_analyze():
    out = {}
    for lim in (16, 64):
        for arm in ARMS:
            x = json.load(gzip.open(shard(arm, lim), 'rt')); st = [s['states'] for s in x['steps']]; want = [[(q - 1) % N for q in S_] for S_ in st]; r = {}
            for key in ('old', 'strict', 'unique', 'last') + (('constrained',) if lim == 64 else ()):
                r[key] = summarise([[rr[key] for rr in s['recs']] for s in x['steps']], want)
            flat = [(rr, q) for s in x['steps'] for rr, q in zip(s['recs'], s['states'])]
            err = [(rr, q) for rr, q in flat if rr['old'] != (q - 1) % N]
            r['errors_old'] = dict(n=len(err), by_day={DAYS[d]: sum(1 for _, q in err if q == d) for d in range(N)},
                                   by_stop={k: sum(1 for rr, _ in err if rr['stop'] == k) for k in ('eos', 'length')},
                                   cls=dict(truncation=sum(1 for rr, q in err if rr['stop'] == 'length' and rr['unique'] in (None, (q - 1) % N)),
                                            format=sum(1 for rr, q in err if rr['stop'] == 'eos' and rr['unique'] == (q - 1) % N),
                                            semantic=sum(1 for rr, q in err if rr['unique'] is not None and rr['unique'] != (q - 1) % N),
                                            ambiguous=sum(1 for rr, q in err if rr['stop'] == 'eos' and rr['unique'] is None)))
            r['length'] = dict(mean=float(np.mean([rr['length'] for rr, _ in flat])), at_limit=sum(1 for rr, _ in flat if rr['stop'] == 'length'))
            if 'reproduction' in x: r['reproduction'] = x['reproduction']
            out[f'{arm}/{lim}'] = r
    out['note'] = "the U1' verdict of round 27 stays failed (PLAN section 4); no expectation for this unit"
    dump(R30 / 'results/p0b_verdicts.json', out); print('P0B', json.dumps({k: {s: (v[s]['U1'], v[s]['Ubar']) for s in v if isinstance(v.get(s), dict) and 'Ubar' in v[s]} for k, v in out.items() if k != 'note'}), flush=True)


def main():
    require_slurm(); ap = argparse.ArgumentParser(); ap.add_argument('--part', required=True); a = ap.parse_args()
    {'rescore': part_rescore, 'replay': part_replay, 'analyze': part_analyze}[a.part]()


if __name__ == '__main__':
    main()
