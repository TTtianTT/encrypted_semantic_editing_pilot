"""P1-A (PLAN section 5): Gemma 2 2B weekday, layer 5, 2 x 2 (state target x horizon 1 / 1-4), seeds 90-92, rank 16, 1,200 updates,
checkpoints at 600 and 1,200. --part train|run|analyze [--smoke].
train (GPU, before the lock): round-29 b29.train29 verbatim except the layer (5), the files and the cost counters (prompt and target token
  lengths from separate caches). Every arm and seed is kept. results/p1a_train.json, local/p1a_<arm>_s<seed>_u<upd>.pt.
run (GPU, after protocol_lock.json): test30 (168 new ID worlds), plus path 14 steps (COPY PREV NEXT LKA LKB) and minus step 1, every arm x
  seed x checkpoint, plus the clean-slot transplant chain. results/p1a/<cell>.json.gz.
analyze (CPU): results/p1a_verdicts.json."""
import argparse
import gzip
import os
from lib30 import *
import do_prep as DP
import prep30 as P

MODEL = 'gemma'
SEEDS30 = (90, 91, 92)
ARMS = {'C1': dict(horizon=1, l2=False), 'C3': dict(horizon=1, l2=True), 'C1U4': dict(horizon=4, l2=False), 'C3U4': dict(horizon=4, l2=True)}
UPD, CKPT = 1200, (600, 1200)
LOCK = R30 / 'protocol_lock.json'
SMOKE = '--smoke' in sys.argv
if SMOKE: SEEDS30, UPD, CKPT = (90,), 4, (2, 4)
BOOT_P1A = 3005


def efile(arm, s, u): return R30 / f"local/p1a{'_smoke' if SMOKE else ''}_{arm}_s{s}_u{u}.pt"


def lat(sp): return load(R29 / f'local/a2_{MODEL}_{D}_{sp}.pt')


def train30(eng, ws, pos, X, layer, seed, horizon, l2, updates, ckpts, arm):
    """round-29 b29.train29 with the layer as an argument and separate prompt / target length caches (the cost record of b29 shared one)."""
    ed = slot_pair(eng.d, seed).cuda(); opt = torch.optim.AdamW(ed.parameters(), lr=1e-3, weight_decay=0); rb = random.Random(seed); rp = random.Random(seed + 1000)
    pool = [(i, x) for x in range(X.shape[1]) for i in range(len(ws))]; Xc = X.float().cuda(); hist = []; saved = {}
    scale = {op: float((X[:, next_idx(D, op)] - X).square().mean()) for op in ('plus', 'minus')}
    cost = dict(ce_calls=0, prompt_tokens=0, target_tokens=0, l2_terms=0); torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize(); t0 = time.time()
    plen, tlen = {}, {}
    for k in range(updates):
        if horizon == 1: seq = [('plus', 'minus')[k % 2]]
        else: pk = rp.choice(('plus', 'minus', 'alt')); S_ = rp.choice([1, 2, 3, 4]); seq = DP.path_seq(pk, S_)
        bt = [rb.choice(pool) for _ in range(8)]; opt.zero_grad(set_to_none=True); st = [x for _, x in bt]; v = torch.stack([Xc[i, x] for i, x in bt]); ce = 0.; l2t = 0.
        for op in seq:
            st = [S.advance(D, s, op) for s in st]; mod = ed[op]; v = v + mod.b + mod.u(mod.v(v))
            src = [lib27d.ren(ws[i], x) for i, x in bt]; tgt = [lib27d.ren(ws[i], s) for (i, _), s in zip(bt, st)]
            ce = ce + eng.ce(src, tgt, [pos[i] for i, _ in bt], layer, v); cost['ce_calls'] += 1
            for a, b in zip(src, tgt):
                if a not in plen: plen[a] = len(eng.ids(a))
                if b not in tlen: tlen[b] = len(eng.tok(b, add_special_tokens=False)['input_ids']) + 1
                cost['prompt_tokens'] += plen[a]; cost['target_tokens'] += tlen[b]
            if l2: l2t = l2t + (v - torch.stack([Xc[i, s] for (i, _), s in zip(bt, st)])).square().mean() / scale[op]; cost['l2_terms'] += 1
        loss = (ce + l2t) / len(seq); assert torch.isfinite(loss); loss.backward(); gn = torch.nn.utils.clip_grad_norm_(ed.parameters(), 1.0); opt.step()
        if k % 25 == 0 or k == updates - 1: hist.append(dict(step=k + 1, loss=float(loss), ce=float(ce) / len(seq), l2=float(l2t) / len(seq) if l2 else None, grad=float(gn), S=len(seq)))
        if k + 1 in ckpts:
            f = efile(arm, seed, k + 1); save(f, dict(editor={kk: x.detach().cpu().clone() for kk, x in ed.state_dict().items()}, seed=seed, layer=layer, arm=arm, horizon=horizon, l2=l2, updates=k + 1))
            saved[k + 1] = dict(path=str(f.relative_to(R30)), sha256=sha(f), cost=dict(cost), gpu_seconds=gpu_seconds(t0), peak_memory_gb=torch.cuda.max_memory_allocated() / 1e9)
    return saved, hist


def load_step30(f):
    c = load(f); ed = slot_pair(c['editor']['plus.b'].shape[0], c['seed']).cpu(); ed.load_state_dict(c['editor']); return lib27d.step_of(ed.eval().requires_grad_(False))


def part_train():
    eng = A29Engine(MODEL); layer = LAYER[MODEL]; of = R30 / ('results/p1a_smoke.json' if SMOKE else 'results/p1a_train.json')
    res = read(of) if of.exists() else dict(model=MODEL, domain=D, layer=layer, arms=ARMS, seeds=SEEDS30, updates=UPD, checkpoints=CKPT, editors={})
    W, Pp, X = {}, {}, {}
    for sp in ('train', 'dev'):
        L = lat(sp); assert L['layer'] == layer, L['layer']; wmap = {w['world_id']: w for w in worlds5(D, sp)}; W[sp] = [wmap[i] for i in L['world_ids']]; Pp[sp] = L['pos']; X[sp] = L['latents']
        res[f'{sp}_latents_sha256'] = sha(R29 / f'local/a2_{MODEL}_{D}_{sp}.pt')
    eng.set('COPY', D)
    for s in SEEDS30:
        for arm, cfg in ARMS.items():
            key = f'{arm}/s{s}'
            if key in res['editors']: continue
            t1 = time.time(); saved, hist = train30(eng, W['train'], Pp['train'], X['train'], layer, s, cfg['horizon'], cfg['l2'], UPD, CKPT, arm)
            write(R30 / f"results/train30/p1a{'_smoke' if SMOKE else ''}_{arm}_s{s}.jsonl", hist)
            for u, e in saved.items():
                step = load_step30(R30 / e['path'])
                e['dev_single'] = DP.single(eng, D, W['dev'], Pp['dev'], X['dev'], layer, step)['rate']
                e['dev_R4_plus'] = DP.chain_rate(eng, D, W['dev'], Pp['dev'], X['dev'], layer, step, ['plus'] * 4)['rate']
            res['editors'][key] = dict(arm=arm, seed=s, checkpoints={str(u): e for u, e in saved.items()}, wall_seconds=time.time() - t1, final_loss=hist[-1])
            print('P1A train', key, json.dumps({u: dict(dev=round(e['dev_single'], 3), R4=round(e['dev_R4_plus'], 3), gpu_s=round(e['gpu_seconds']), ce=e['cost']['ce_calls'],
                                                       ptok=e['cost']['prompt_tokens'], ttok=e['cost']['target_tokens']) for u, e in saved.items()}), flush=True)
            dump(of, res)
    res['resources'] = eng.resources(); dump(of, res)


# ---------------------------------------------------------------- run (after the lock)
def shard(cell): return R30 / f'results/p1a/{cell}.json.gz'


def put(f, v):
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(f.suffix + '.tmp')
    with gzip.open(tmp, 'wt') as g: json.dump(v, g)
    os.replace(tmp, f)


def part_run():
    assert LOCK.exists() and read(LOCK).get('locked') is True, 'confirmation decodes only after protocol_lock.json'; lk = read(LOCK)
    tr = read(R30 / 'results/p1a_train.json')
    for key, e in tr['editors'].items():
        for u, c in e['checkpoints'].items(): assert sha(R30 / c['path']) == lk['p1a_editors'][key][u], (key, u)
    assert sha(scene_file('test30')) == lk['data']['test30'] and sha(P.lat_file(MODEL, 'test30')) == lk['data']['gemma_test30_codes']
    eng = A29Engine(MODEL); layer = LAYER[MODEL]; t0 = time.time(); L = load(P.lat_file(MODEL, 'test30')); scs = scenes('test30')
    assert L['scene_ids'] == [s['scene_id'] for s in scs]; X = L['codes'].double(); pos = L['pos']; x0 = [s['start_state'] for s in scs]; ar = torch.arange(len(scs))
    f = shard('controls')
    if not f.exists(): put(f, dict(recs=P.controls(eng, scs, pos, X, layer)))
    f = shard('transplant')
    if not f.exists():
        steps = []
        for k in range(1, 2 * N + 1):
            tg = [(x + k) % N for x in x0]; steps.append(dict(states=tg, recs=eval_tasks(eng, scs, x0, tg, x0, pos, layer, X[ar, torch.tensor(tg)])))
        put(f, dict(steps=steps))
    for arm in ARMS:
        for s in SEEDS30:
            for u in CKPT:
                cell = f'{arm}-u{u}_s{s}'; f = shard(cell)
                if f.exists(): continue
                fn = load_step30(efile(arm, s, u)); V = X[ar, torch.tensor(x0)]; st = list(x0); steps = []
                for k in range(2 * N):
                    st = [(x + 1) % N for x in st]; V = fn('plus', V); steps.append(dict(states=list(st), recs=eval_tasks(eng, scs, x0, st, x0, pos, layer, V)))
                Vm = fn('minus', X[ar, torch.tensor(x0)]); xm = [(x - 1) % N for x in x0]
                minus1 = eval_tasks(eng, scs, x0, xm, x0, pos, layer, Vm)
                put(f, dict(steps=steps, minus1=minus1)); print('P1A run', cell, 'Mbar14', int(m_of(steps[0]['recs']).sum()), round(time.time() - t0), flush=True)
    dump(R30 / 'results/p1a_complete.json', dict(resources=eng.resources(), seconds=time.time() - t0))


# ---------------------------------------------------------------- analysis (PLAN section 5)
def classify(b):
    pos = b['mean'] >= .20 and b['ci'][0] > 0 and sum(x > 0 for x in b['per_seed']) >= 2
    null = abs(b['mean']) < .10 and b['ci'][0] > -.20 and b['ci'][1] < .20
    neg = b['mean'] <= -.20 and b['ci'][1] < 0 and sum(x < 0 for x in b['per_seed']) >= 2
    return 'positive' if pos else 'null' if null else 'negative' if neg else 'inconclusive'


def traj_end(steps, fn):
    acc = None
    for s in steps:
        v = fn(s['recs']); acc = v if acc is None else acc & v
    return acc


def part_analyze():
    gate = read(R30 / 'results/prep30_gate_gemma.json')['conds']['ID']['controls']['transplant']; gate_ok = bool(gate['COPY'] >= .95 and gate['joint'] >= .80)
    res = dict(gate=dict(transplant=gate, passes=gate_ok), by_checkpoint={})
    J = lambda rr: okv(rr, 'COPY') & okv(rr, 'PREV') & okv(rr, 'NEXT')
    for u in CKPT:
        per, vec = {}, {}
        for arm in ARMS:
            for s in SEEDS30:
                x = json.load(gzip.open(shard(f'{arm}-u{u}_s{s}'), 'rt')); stp = x['steps']
                v = dict(Mbar=traj_end(stp, m_of), J=traj_end(stp, J), R=traj_end(stp, lambda rr: okv(rr, 'COPY')), M1=m_of(stp[0]['recs']))
                vec[arm, s] = v; per[f'{arm}/s{s}'] = {k: int(a.sum()) for k, a in v.items()} | dict(COPY1=int(okv(stp[0]['recs'], 'COPY').sum()),
                                                                                                    LK1=int((okv(stp[0]['recs'], 'LKA') & okv(stp[0]['recs'], 'LKB')).sum()),
                                                                                                    M1_minus=int(m_of(x['minus1']).sum()))
        eff = {}
        for m in ('Mbar', 'J', 'M1'):
            con = {'state_h1': ('C3', 'C1'), 'state_h4': ('C3U4', 'C1U4'), 'unroll_ce': ('C1U4', 'C1'), 'unroll_l2': ('C3U4', 'C3')}
            eff[m] = {}
            for k, (a, b) in con.items():
                d_ = [vec[a, s][m].astype(float) - vec[b, s][m].astype(float) for s in SEEDS30]
                bb = boot_blocks(d_, seed=BOOT_P1A, alpha=0.025 if k.startswith('state') else 0.05); eff[m][k] = bb | dict(cls=classify(bb))
        res['by_checkpoint'][str(u)] = dict(per_seed=per, effects=eff)
    tp = json.load(gzip.open(shard('transplant'), 'rt'))['steps']; res['transplant'] = dict(Mbar14=int(traj_end(tp, m_of).sum()), n=len(tp[0]['recs']['COPY']))
    e = res['by_checkpoint'][str(CKPT[-1])]['effects']['Mbar']
    res['primary'] = {k: dict(mean=e[k]['mean'], ci975=e[k]['ci'], per_seed=e[k]['per_seed'], cls=e[k]['cls'],
                              verdict='not evaluable' if not gate_ok else 'as expected' if e[k]['cls'] == 'positive' else 'against expectation') for k in ('state_h1', 'state_h4')}
    tr = read(R30 / 'results/p1a_train.json'); res['compute'] = {k: v['checkpoints'][str(CKPT[-1])]['cost'] | dict(gpu_seconds=v['checkpoints'][str(CKPT[-1])]['gpu_seconds'],
                                                                                                         peak_memory_gb=v['checkpoints'][str(CKPT[-1])]['peak_memory_gb']) for k, v in tr['editors'].items()}
    dump(R30 / 'results/p1a_verdicts.json', res); print('P1A primary', json.dumps(res['primary']), flush=True)


def main():
    require_slurm(); ap = argparse.ArgumentParser(); ap.add_argument('--part', required=True); ap.add_argument('--smoke', action='store_true'); a = ap.parse_args()
    {'train': part_train, 'run': part_run, 'analyze': part_analyze}[a.part]()


if __name__ == '__main__':
    main()
