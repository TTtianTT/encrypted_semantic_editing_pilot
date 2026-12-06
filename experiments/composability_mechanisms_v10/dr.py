"""v11 DR (optional; PLAN v11 DR; run after the lock because the other units finished at 26.5 GPU h < 28 h, DEVIATIONS 11). GPU.
--backbone bart|t5 [--seeds 53,54] [--smoke]. Jobs for different seeds of one backbone merge into one output file.
Editor: C3-U4 (rank 16, every non-pad token; unrolled CE + L2, lambda 1, S uniform in 1..4, path kind uniform over plus^S / minus^S /
alternating, batch 8 in micro-batches of 2, 1200 updates, seeds 53-55, month, train worlds) with one change: the L2 target of step k is
sg(E(y_k)) instead of E(x+k), where y_k is the greedy decode of the step-k latent during training.
- y_k is decoded from a no-grad pass of the whole batch of 8 through the current editor (the same parameters as the gradient pass);
- y_k equal to the gold sentence of x+k: E(y_k) = E(x+k), taken from the train cache;
- otherwise y_k is re-encoded; if its token count differs from the source sentence's, positions cannot be aligned and the L2 term of that
  item at that step is dropped (CE kept); token_mse is averaged over the batch with dropped items counting 0.
Recorded during training: the share of (item, step) pairs with y_k != gold (exact string), and the share whose L2 term was dropped.
Admission as C3-U4 (DEVIATIONS 4): dev R_4 on the plus path >= 0.90, otherwise one retrain with 2400 updates.
Confirmation: month confirm7 (as the v11 PC / TFbeta editors), plus and minus one-way paths, 2N = 24 steps, every seed (admitted or not;
only admitted seeds enter the verdict), shards results/shards/chain_<bb>_month_natural_DR_s<s>_<path>_from_start_*.jsonl.
H-dr-state: at least 2 admitted seeds reach one-way R_2N >= 0.90 on both paths. PLAN note: if the y_k != gold share is below 1%, DR is in
practice C3-U4. Output: results/dr_<bb>.json (--smoke: 20 updates, no admission, dev 3-step chains, local/smoke/dr_<bb>.json)."""
import time
import lib11
from lib11 import *
from chains11 import run_chain11

D_DR = 'month'


def train_dr(eng, bb, d, seed, updates, Sset=(1, 2, 3, 4), batch=8, micro=2, lr=1e-3, clip=1.0, l2_weight=1.0):
    ws = worlds5(d, 'train'); C = {s: cache5(bb, d, 'train', s) for s in S.states(d)}; t = tmpl(d); dt = mdtype(eng)
    pool = [(i, s) for s in S.states(d) for i in range(len(ws))]
    stack = lambda its: (torch.stack([C[s]['h'][i] for i, s in its]).cuda(), torch.stack([C[s]['m'][i] for i, s in its]).cuda())
    with torch.no_grad(): scale = l2_scales(bb, d, 'natural')
    ce_fn = lambda h, m, texts: eng.ce(h.to(dt), m, texts)[0].mean()
    l2_fn = lambda h, yw, m, op: (token_mse(h, yw[0], m) * yw[1]).sum() / len(yw[1]) / scale[op]
    ed = make_editors('rank16', eng.d, seed); opt = torch.optim.AdamW(ed.parameters(), lr=lr, weight_decay=0); rng = random.Random(seed); hist = []
    n_pairs = n_wrong = n_drop = 0
    for k in range(updates):
        pk = rng.choice(('plus', 'minus', 'alt')); S_ = rng.choice(list(Sset)); ops_seq = path_seq(pk, S_)
        bt = [rng.choice(pool) for _ in range(batch)]; opt.zero_grad(set_to_none=True); tot = dict(ce=0., l2=0., loss=0.)
        # no-grad pass: y_k and its re-encoding for every item and step
        H, M = stack(bt); states = [s for _, s in bt]; Y = []; Wt = []; T = []
        with torch.no_grad():
            for op in ops_seq:
                states = [S.advance(d, s, op) for s in states]; H = ed[op](H, M); out = dec(eng, H, M)
                gold = [S.render(ws[i], s, t) for (i, _), s in zip(bt, states)]; T.append(gold)
                y, _ = stack([(i, s) for (i, _), s in zip(bt, states)]); w = torch.ones(len(bt), device='cuda')
                wrong = [j for j in range(len(bt)) if out[j]['text'].strip() != gold[j].strip()]
                if wrong:
                    he, me = eng.encode([out[j]['text'] for j in wrong])
                    for a, j in enumerate(wrong):
                        L = int(me[a].sum()); Ls = int(M[j].sum())
                        if L == Ls: y[j] = 0; y[j, :L] = he[a, :L].float()
                        else: w[j] = 0; n_drop += 1
                n_pairs += len(bt); n_wrong += len(wrong); Y.append(y); Wt.append(w)
        for lo in range(0, batch, micro):
            sl = slice(lo, lo + micro); part = bt[sl]; h, m = stack(part)
            loss, ce, l2 = unrolled_loss(ed, ce_fn, l2_fn, h, m, ops_seq, [g[sl] for g in T], [(y[sl], w[sl]) for y, w in zip(Y, Wt)], l2_weight)
            assert torch.isfinite(loss); (loss * len(part) / batch).backward()
            for kk, v in (('ce', ce), ('l2', l2), ('loss', loss)): tot[kk] += float(v.detach()) * len(part) / batch
        gn = torch.nn.utils.clip_grad_norm_(ed.parameters(), clip); assert torch.isfinite(gn)
        assert all(x.grad is None for x in eng.model.parameters()); opt.step()
        hist.append(dict(step=k + 1, kind=pk, S=S_, grad=float(gn), **tot))
    ed.eval().requires_grad_(False)
    return ed, hist, scale, dict(pairs=n_pairs, y_ne_gold=n_wrong / max(n_pairs, 1), l2_dropped=n_drop / max(n_pairs, 1))


def train_one(eng, bb, s, upd, smoke):
    f = ROOT / ('local/smoke' if smoke else 'local') / f'n11_{bb}_DR_{D_DR}_s{s}_u{upd}.pt'
    if f.exists(): c = load(f); return c['rec'], f
    t1 = time.time(); ed, hist, scale, yk = train_dr(eng, bb, D_DR, s, upd); tt = time.time() - t1
    rec = dict(R_plus=dev_chain(eng, bb, D_DR, 'natural', {op: ed[op] for op in ('plus', 'minus')}, ['plus'] * 4), train_seconds=tt, yk=yk)
    rec['admit_measure'] = rec['R_plus'][3]; rec['seconds'] = time.time() - t1
    f.parent.mkdir(parents=True, exist_ok=True); save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, seed=s, kind='rank16', variant='DR', updates=upd, l2_scale=scale, rec=rec))
    write(ROOT / f'results/train_new/{f.stem}.jsonl', hist) if not smoke else None
    return rec, f


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv; t0 = time.time()
    if not smoke: assert lock_ok(), 'DR runs after the lock (DEVIATIONS 11)'
    else: lib11.SHARDS = ROOT / 'local/smoke/shards'
    seeds = [int(x) for x in sys.argv[sys.argv.index('--seeds') + 1].split(',')] if '--seeds' in sys.argv else list(SEEDS11)
    out = ROOT / ('local/smoke' if smoke else 'results') / f'dr_{bb}.json'
    eng = engine8(bb); res = dict(backbone=bb, domain=D_DR, seeds={}); N = len(S.states(D_DR))
    for s in seeds:
        if smoke and s != 53: continue
        r, f = train_one(eng, bb, s, 20 if smoke else 1200, smoke); rec = dict(updates=20 if smoke else 1200, dev=r, path=str(f.relative_to(ROOT)))
        ok = r['admit_measure']['rate'] >= .90
        if not smoke and not ok:
            r2, f2 = train_one(eng, bb, s, 2400, smoke); ok = r2['admit_measure']['rate'] >= .90; rec = dict(updates=2400, dev=r2, first=r, path=str(f2.relative_to(ROOT)))
        rec['admitted'] = ok if not smoke else None
        print('dr train', bb, s, rec['updates'], round(rec['dev']['admit_measure']['rate'], 3), rec['admitted'], rec['dev']['yk'], round(rec['dev']['seconds']), flush=True)
        ed = load_editor9(eng, ROOT / rec['path']); ops = {op: ed[op] for op in ('plus', 'minus')}; sp = 'dev' if smoke else 'confirm7'; R = {}
        for path in ('plus', 'minus'):
            ol = [path] * (3 if smoke else 2 * N); run_chain11(eng, bb, D_DR, f'DR_s{s}', ops, f'{path}_from_start', None, ol, sp)
            fs = files('chain', bb, D_DR, 'natural', f'DR_s{s}', f'{path}_from_start', len(worlds5(D_DR, sp))); recs = [x for f_ in fs for x in rows(f_)]
            last = max(x['step'] for x in recs); R[path] = float(np.mean([x['trajectory_success'] for x in recs if x['step'] == last]))
            R[path + '_R2'] = float(np.mean([x['trajectory_success'] for x in recs if x['step'] == min(2, last)]))
        rec['R2N_plus'], rec['R2N_minus'], rec['R2_plus'], rec['R2_minus'] = R['plus'], R['minus'], R['plus_R2'], R['minus_R2']; rec['split'] = sp
        rec['state'] = bool(R['plus'] >= .90 and R['minus'] >= .90); res['seeds'][f's{s}'] = rec
        print('dr chains', bb, s, sp, {k: round(v, 3) for k, v in R.items()}, flush=True)
    if out.exists(): old = read(out); res['seeds'] = {**old['seeds'], **res['seeds']}; res['jobs'] = old.get('jobs', [])
    res['seeds'] = dict(sorted(res['seeds'].items())); adm = [v for v in res['seeds'].values() if v['admitted']]
    res['verdict'] = None if smoke else ('not learned' if len(adm) < 2 else 'H-dr-state' if sum(v['state'] for v in adm) >= 2 else 'not H-dr-state')
    res['y_ne_gold_mean'] = float(np.mean([v['dev']['yk']['y_ne_gold'] for v in res['seeds'].values()]))
    res['practically_C3U4'] = bool(res['y_ne_gold_mean'] < .01)
    res['complete'] = len(res['seeds']) == (1 if smoke else len(SEEDS11))
    if not res['complete']: res['verdict'] = 'incomplete'
    res.setdefault('jobs', []).append(dict(job=os.environ.get('SLURM_JOB_ID'), seeds=seeds, resources=eng.resources(), seconds=time.time() - t0))
    dump(out, res); print('dr', bb, res['verdict'], res['y_ne_gold_mean'], flush=True)


if __name__ == '__main__':
    main()
