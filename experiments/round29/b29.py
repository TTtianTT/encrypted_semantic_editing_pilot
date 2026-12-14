"""Unit B (PLAN.md section 3): 2 x 2 factorial, state supervision (L2 on/off) x unrolling (horizon 1 / 1-4), Gemma 2 2B weekday, layer 10.
--part train (GPU, before protocol_B.json): 4 arms x seeds 90-92, 1200 updates, checkpoints at 600 and 1200; dev single step and dev plus
  R_4 per checkpoint; cost per arm (CE calls, tokens, GPU seconds, peak memory). results/b29_train.json, local/b29_<arm>_s<seed>_u<upd>.pt.
--part run (GPU, after protocol_B.json): confirm29 weekday, plus and minus paths of 2N steps, tasks COPY PREV NEXT LKA LKB (+ P2 M2 at
  step 1) for every arm x seed x checkpoint (unit A's machinery; controls and oracle come from unit A's Gemma run). Then analyze.
--part analyze: PLAN 3.3-3.5 -> results/b29_verdicts.json."""
import gzip
import a29
from lib29 import *

MODEL, D = 'gemma', 'weekday'
SEEDS29 = (90, 91, 92)
ARMS = {'C1': dict(horizon=1, l2=False), 'C3': dict(horizon=1, l2=True), 'C1U4': dict(horizon=4, l2=False), 'C3U4': dict(horizon=4, l2=True)}
UPD, CKPT = 1200, (600, 1200)
LOCK = R29 / 'protocol_B.json'


SMOKE = "--smoke" in sys.argv          # small pre-test: 1 seed, 4 updates, checkpoints 2 and 4, separate files
if SMOKE: SEEDS29, UPD, CKPT = (90,), 4, (2, 4)


def efile(arm, s, u): return R29 / f"local/b29{'_smoke' if SMOKE else ''}_{arm}_s{s}_u{u}.pt"


def train29(eng, d, ws, pos, X, layer, seed, horizon, l2, updates, ckpts, arm):
    """do_prep.train_editor with the horizon and the L2 term as separate switches (PLAN 3.1). Batches: Random(seed), shared by every arm;
    horizon-1-4 paths: Random(seed + 1000), shared by both horizon-1-4 arms; horizon 1: plus / minus alternating with the update index."""
    ed = slot_pair(eng.d, seed).cuda(); opt = torch.optim.AdamW(ed.parameters(), lr=1e-3, weight_decay=0); rb = random.Random(seed); rp = random.Random(seed + 1000)
    pool = [(i, x) for x in range(X.shape[1]) for i in range(len(ws))]; Xc = X.float().cuda(); hist = []; saved = {}
    scale = {op: float((X[:, next_idx(d, op)] - X).square().mean()) for op in ('plus', 'minus')}
    cost = dict(ce_calls=0, prompt_tokens=0, target_tokens=0, l2_terms=0); torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize(); t0 = time.time()
    tlen = {}
    for k in range(updates):
        if horizon == 1: seq = [('plus', 'minus')[k % 2]]
        else: pk = rp.choice(('plus', 'minus', 'alt')); S_ = rp.choice([1, 2, 3, 4]); seq = DP.path_seq(pk, S_)
        bt = [rb.choice(pool) for _ in range(8)]; opt.zero_grad(set_to_none=True); st = [x for _, x in bt]; v = torch.stack([Xc[i, x] for i, x in bt]); ce = 0.; l2t = 0.
        for op in seq:
            st = [S.advance(d, s, op) for s in st]; mod = ed[op]; v = v + mod.b + mod.u(mod.v(v))
            src = [lib27d.ren(ws[i], x) for i, x in bt]; tgt = [lib27d.ren(ws[i], s) for (i, _), s in zip(bt, st)]
            ce = ce + eng.ce(src, tgt, [pos[i] for i, _ in bt], layer, v); cost['ce_calls'] += 1
            for a, b in zip(src, tgt):
                if a not in tlen: tlen[a] = len(eng.ids(a))
                if b not in tlen: tlen[b] = len(eng.tok(b, add_special_tokens=False)['input_ids']) + 1
                cost['prompt_tokens'] += tlen[a]; cost['target_tokens'] += tlen[b]
            if l2: l2t = l2t + (v - torch.stack([Xc[i, s] for (i, _), s in zip(bt, st)])).square().mean() / scale[op]; cost['l2_terms'] += 1
        loss = (ce + l2t) / len(seq); assert torch.isfinite(loss); loss.backward(); gn = torch.nn.utils.clip_grad_norm_(ed.parameters(), 1.0); opt.step()
        if k % 25 == 0 or k == updates - 1: hist.append(dict(step=k + 1, loss=float(loss), ce=float(ce) / len(seq), l2=float(l2t) / len(seq) if l2 else None, grad=float(gn), S=len(seq)))
        if k + 1 in ckpts:
            f = efile(arm, seed, k + 1); save(f, dict(editor={kk: x.detach().cpu().clone() for kk, x in ed.state_dict().items()}, seed=seed, layer=layer, arm=arm, horizon=horizon, l2=l2, updates=k + 1))
            saved[k + 1] = dict(path=str(f.relative_to(R29)), sha256=sha(f), cost=dict(cost), gpu_seconds=gpu_seconds(t0), peak_memory_gb=torch.cuda.max_memory_allocated() / 1e9)
    return saved, hist


def load_step29(f):
    c = load(f); ed = slot_pair(c['editor']['plus.b'].shape[0], c['seed']).cpu(); ed.load_state_dict(c['editor']); return lib27d.step_of(ed.eval().requires_grad_(False))


def part_train():
    eng = A29Engine(MODEL); prep = a29.e1prep(MODEL)['domains'][D]; layer = prep['layer']; of = R29 / ("results/b29_smoke.json" if SMOKE else "results/b29_train.json")
    res = read(of) if of.exists() else dict(model=MODEL, domain=D, layer=layer, arms=ARMS, seeds=SEEDS29, updates=UPD, checkpoints=CKPT, editors={})
    W, P, X = {}, {}, {}
    for sp in ('train', 'dev'):
        L = a29.l27(MODEL, D, sp); wmap = {w['world_id']: w for w in worlds5(D, sp)}; W[sp] = [wmap[i] for i in L['world_ids']]; P[sp] = L['pos']; X[sp] = L['latents']
        res[f'{sp}_latents_sha256'] = sha(R27 / f'local/e1_{MODEL}_{D}_{sp}.pt')
    eng.set('COPY', D)
    for s in SEEDS29:
        for arm, cfg in ARMS.items():
            key = f'{arm}/s{s}'
            if key in res['editors']: continue
            t1 = time.time(); saved, hist = train29(eng, D, W['train'], P['train'], X['train'], layer, s, cfg['horizon'], cfg['l2'], UPD, CKPT, arm)
            write(R29 / f"results/train29/b29{'_smoke' if SMOKE else ''}_{arm}_s{s}.jsonl", hist)
            for u, e in saved.items():
                step = load_step29(R29 / e['path'])
                e['dev_single'] = DP.single(eng, D, W['dev'], P['dev'], X['dev'], layer, step)['rate']
                e['dev_single_plus'] = DP.single(eng, D, W['dev'], P['dev'], X['dev'], layer, step, ops=('plus',))['rate']
                e['dev_R4_plus'] = DP.chain_rate(eng, D, W['dev'], P['dev'], X['dev'], layer, step, ['plus'] * 4)['rate']
            res['editors'][key] = dict(arm=arm, seed=s, checkpoints={str(u): e for u, e in saved.items()}, wall_seconds=time.time() - t1, final_loss=hist[-1])
            print('B29 train', key, json.dumps({u: dict(dev=round(e['dev_single'], 3), R4=round(e['dev_R4_plus'], 3), gpu_s=round(e['gpu_seconds']), ce=e['cost']['ce_calls'])
                                                for u, e in saved.items()}), flush=True)
            dump(of, res)
    res['resources'] = eng.resources(); dump(of, res)


def editors_fn(d):
    out = {}
    for arm in ARMS:
        for s in SEEDS29:
            for u in CKPT:
                st = load_step29(efile(arm, s, u)); out[f'{arm}-u{u}_s{s}'] = (st, st)
    return out


def part_run():
    lk = read(LOCK)
    for key, e in read(R29 / 'results/b29_train.json')['editors'].items():
        for u, c in e['checkpoints'].items(): assert sha(R29 / c['path']) == lk['editors'][key][u]['sha256']
    a29.part_run(MODEL, [D], editors_fn=editors_fn, tag='b29', lock=LOCK, minus_full=True)


def part_analyze():
    run = json.load(gzip.open(R29 / 'results/a29_run_b29.json.gz', 'rt')); N = len(S.states(D)); res = dict(model=MODEL, domain=D, by_checkpoint={})
    for u in CKPT:
        V, M = {}, {}
        for arm in ARMS:
            for s in SEEDS29:
                for op in ('plus', 'minus'):
                    rec = run[f'{D}/{arm}-u{u}_s{s}/{op}']; M[arm, s, op], V[arm, s, op] = a29.path_measures(rec)
        per = {arm: {s: dict(R1=M[arm, s, 'plus'][0]['R'], R2=M[arm, s, 'plus'][1]['R'], R2N=M[arm, s, 'plus'][-1]['R'], R1_minus=M[arm, s, 'minus'][0]['R'],
                             R2N_minus=M[arm, s, 'minus'][-1]['R'], COPY1=M[arm, s, 'plus'][0]['COPY'], PREV1=M[arm, s, 'plus'][0]['PREV'], NEXT1=M[arm, s, 'plus'][0]['NEXT'],
                             LK1=M[arm, s, 'plus'][0]['joint_LK'], M1=M[arm, s, 'plus'][0]['M1'], J2N=M[arm, s, 'plus'][-1]['J'], Mbar2N=M[arm, s, 'plus'][-1]['Mbar'],
                             J2N_minus=M[arm, s, 'minus'][-1]['J']) for s in SEEDS29} for arm in ARMS}
        vec = lambda arm, m: [V[arm, s, 'plus'][m].astype(float) for s in SEEDS29]
        eff = {}
        for m in ('M1', 'J_end', 'Mbar_end', 'R_end'):
            con = {'state_h1': ('C3', 'C1'), 'state_h4': ('C3U4', 'C1U4'), 'unroll_ce': ('C1U4', 'C1'), 'unroll_l2': ('C3U4', 'C3'), 'C3U4_vs_C1': ('C3U4', 'C1')}
            E = {k: [a - b for a, b in zip(vec(x, m), vec(y, m))] for k, (x, y) in con.items()}
            E['interaction'] = [(a - b) - (c - e) for a, b, c, e in zip(vec('C3U4', m), vec('C1U4', m), vec('C3', m), vec('C1', m))]
            eff[m] = {k: boot2(v) | dict(cls=classify(boot2(v))) for k, v in E.items()}
        pat = pattern(eff)
        res['by_checkpoint'][str(u)] = dict(per_seed=per, effects=eff, pattern=pat, curves={f'{arm}/s{s}': M[arm, s, 'plus'] for arm in ARMS for s in SEEDS29})
        print('B29', u, json.dumps({m: {k: (round(v['mean'], 3), v['cls']) for k, v in e.items()} for m, e in eff.items()}), json.dumps(pat), flush=True)
    dump(R29 / 'results/b29_verdicts.json', res)


def classify(b):
    pos = b['mean'] >= .20 and b['ci95'][0] > 0 and sum(x > 0 for x in b['per_seed']) >= 2
    null = abs(b['mean']) < .10 and b['ci95'][0] > -.20 and b['ci95'][1] < .20
    neg = b['mean'] <= -.20 and b['ci95'][1] < 0 and sum(x < 0 for x in b['per_seed']) >= 2
    return 'positive' if pos else 'null' if null else 'negative' if neg else 'inconclusive'


def pattern(eff):
    out = {}
    for m in ('M1', 'J_end'):
        e = eff[m]; s1, s4, u1, it = e['state_h1']['cls'], e['state_h4']['cls'], e['unroll_ce']['cls'], e['interaction']['cls']
        out[m] = ('H-state' if s1 == 'positive' and s4 == 'positive' else 'H-unroll' if s1 == 'null' and s4 == 'null' and u1 == 'positive'
                  else 'H-joint' if s4 == 'positive' and s1 != 'positive' and it == 'positive' else 'H-other')
        out[f'{m}_replication_C3U4_vs_C1'] = e['C3U4_vs_C1']['cls']
    return out


def main():
    require_slurm(); part = sys.argv[sys.argv.index('--part') + 1]
    if part == 'train': part_train()
    elif part == 'run': part_run(); part_analyze()
    elif part == 'analyze': part_analyze()


if __name__ == '__main__':
    main()
