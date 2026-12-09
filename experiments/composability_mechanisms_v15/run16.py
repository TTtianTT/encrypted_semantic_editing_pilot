"""v16 runs after the lock (PLAN v16 section 4). --part gate|ssp|dosim|do [--backbone bart|t5] [--model m]. Every part asserts the lock
(protocol.json, locked sources unchanged); every part after the gate asserts G16-0 holds on both backbones. Idempotent.
- gate (GPU; G16-0): the base operator (lib11.base_ops, RRR-16) on confirm5 weekday and month, one-way plus and minus chains of 2N
  (ws13_chains.run_chain12, greedy decode every step); holds iff all four R_2N >= 0.95. results/g16_0_<bb>.json.
- ssp (GPU): every SS-P editor (seeds 65-67; admitted or not, the record says which): plus, minus and alternating chains of 4N on confirm5
  (160 worlds; R_2N read at 2N, R_4N), R_1, R_2, D (ws13_chains.cell_summary); step-1 write shares (ws13_chains.wl_shares); per harmonic
  plane the one-step gain and angle error (paper/scripts/minus_diag.py, B57: z_k(v) = B_k^T (v - mu_w), gain |z_k(T c(x))| / |z_k(c(x+-1))|,
  angle arg z_k(T c(x)) - arg z_k(c(x+-1)); median and IQR over (world, state); confirm5 clean encodings). results/ssp_<bb>.json.
- dosim (CPU; before any confirm7 decode of the model): the locked per-world latent predictions on confirm7 for every do_sim cell and path
  (do_sim.simulate, readout_fn on the confirm7 candidates; round 9's procedure). results/do_sim_<m>.json.gz, results/do_sim_<m>_confirm.json.
- do (GPU): round 9's do_run.run_cell with DEngine16 on confirm7 for every do_sim cell and path (latent composition, one decode per step);
  asserts the confirm7 predictions exist. results/do_run_<m>.json.gz, results/do_run_<m>_complete.json."""
import gzip
from lib16 import *
import ws13_chains as WC

PATHS = lambda N, k=2: {'plus': ['plus'] * (k * N), 'minus': ['minus'] * (k * N), 'alt': [('plus', 'minus')[i % 2] for i in range(k * N)]}


def locked():
    p = read(ROOT / 'protocol.json'); assert p.get('locked') is True, 'v16: confirmation runs only after the lock'
    for k, v in p['sources'].items(): assert sha(ROOT / k) == v, f'locked source changed: {k}'
    return p


def gate_ok():
    for bb in ('bart', 't5'):
        f = ROOT / f'results/g16_0_{bb}.json'; assert f.exists() and read(f)['holds'], f'G16-0 has not passed on {bb} (stop rule)'


def R_at(bb, d, method, path, n, k):
    return float(np.mean([r['trajectory_success'] for f in files('chain', bb, d, 'natural', method, path, n) for r in rows(f) if r['step'] == k]))


def part_gate(eng, bb):
    R = {}; t0 = time.time(); ranks = {}
    for d in ('weekday', 'month'):
        n = len(worlds5(d, SPLIT)); N = len(S.states(d)); f, r = base_fit(bb, d); ranks[d] = r; ops = {op: RRRop(f[op, r]) for op in ('plus', 'minus')}
        for path in ('plus', 'minus'):
            WC.run_chain12(eng, bb, d, 'BASE16', ops, path, PATHS(N)[path], SPLIT); R[f'{d}/{path}'] = WC.cell_summary(bb, d, 'BASE16', n, (path,))[path]['R2N']
    g = dict(backbone=bb, split=SPLIT, operator='base operator (lib11.base_ops)', rank=ranks, R2N=R, n=160, holds=all(v >= .95 for v in R.values()), seconds=time.time() - t0)
    dump(ROOT / f'results/g16_0_{bb}.json', g); print('G16-0', bb, json.dumps(g), flush=True)


@torch.no_grad()
def plane_diag(bb, d, ops, split=SPLIT):
    """B57's per-plane gain and angle error (minus_diag.measure, plane part), one step from every (world, state) clean encoding."""
    ws = worlds5(d, split); W = len(ws); ar = torch.arange(W, device=DEV); st = S.states(d); si = {s: i for i, s in enumerate(st)}
    pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); mu = Cw.mean(1); P = [(k, B.double().to(DEV)) for k, B in planes(bb, d)]; out = {}
    for op in ('plus', 'minus'):
        G = {k: [] for k, _ in P}; A = {k: [] for k, _ in P}
        for x in st:
            c = cache5(bb, d, split, x); h, m = c['h'].to(DEV), c['m'].to(DEV); o = apply_op(ops[op], h, m, torch.full((W,), si[x], device=DEV))
            y = o[ar, pos].double(); tg = Cw[:, si[S.advance(d, x, op, 'natural')]].double()
            for k, B in P:
                zy, zt = ((y - mu.double()) @ B).cpu().numpy(), ((tg - mu.double()) @ B).cpu().numpy()
                G[k] += (np.linalg.norm(zy, axis=1) / np.linalg.norm(zt, axis=1)).tolist()
                if B.shape[1] == 2: A[k] += np.angle((zy[:, 0] + 1j * zy[:, 1]) * np.conj(zt[:, 0] + 1j * zt[:, 1])).tolist()
                else: A[k] += np.where(np.sign(zy[:, 0]) == np.sign(zt[:, 0]), 0.0, np.pi).tolist()
        q = lambda v: dict(median=float(np.median(v)), iqr=[float(np.quantile(v, .25)), float(np.quantile(v, .75))])
        out[op] = {str(k): dict(dim=int(B.shape[1]), gain=q(G[k]), angle=q(A[k])) for k, B in P}
    return out


def part_ssp(eng, bb):
    gate_ok(); of = ROOT / f'results/ssp_{bb}.json'; out = read(of) if of.exists() else dict(split=SPLIT, editors={})
    for f in sorted(TRAIN16.glob(f'SS-P_{bb}_*.json')):
        r = read(f)
        if r['name'] in out['editors']: continue
        d = r['domain']; n = len(worlds5(d, SPLIT)); N = len(S.states(d)); t1 = time.time(); Q = load(s_file(bb, d))['Q']
        assert sha(s_file(bb, d)) == r['S_sha256']
        ed = load_ssp(eng.d, ROOT / r['path'], Q); ops = ssp_ops(ed, bb, d, SPLIT)
        for p in ('plus', 'minus', 'alt'): WC.run_chain12(eng, bb, d, r['name'], ops, p, PATHS(N, 4)[p], SPLIT)
        ch = WC.cell_summary(bb, d, r['name'], n, ('plus', 'minus', 'alt'))
        for p in ('plus', 'minus', 'alt'): ch[p]['R4N'] = R_at(bb, d, r['name'], p, n, 4 * N)
        c = dict(kind='SS-P', domain=d, seed=r['seed'], updates=r['updates'], admitted=r['admitted'], chains=ch, wl=WC.wl_shares(bb, d, ops, SPLIT), planes=plane_diag(bb, d, ops), seconds=time.time() - t1)
        out['editors'][r['name']] = c; dump(of, out)
        print('run16 ssp', r['name'], {p: round(ch[p]['R2N'], 3) for p in ('plus', 'minus', 'alt')}, 'D', ch['D'], round(c['seconds']), flush=True)
    out['resources'] = eng.resources() if hasattr(eng, 'resources') else None; dump(of, out)


def part_dosim(model):
    import do_sim as DS
    prep = read(ROOT / f'results/do_prep_{model}.json'); layer = prep['layer']; sims = {}; summ = dict(model=model, layer=layer, split='confirm7', cells={})
    for d, r in prep['domains'].items():
        if 'ranks' not in r: continue
        Xtr = load(ROOT / f'local/do_{model}_{d}_train.pt')['latents']; Pl = load(ROOT / f'local/do_{model}_{d}_srrr.pt')['planes']; N = len(S.states(d)); cells = DS.do_cells(model, d, layer)
        L = load(ROOT / f'local/do_{model}_{d}_confirm7.pt'); X = L['latents']; wmap = {w['world_id']: w for w in worlds5(d, 'confirm7')}; ws = [wmap[i] for i in L['world_ids']]
        assert sha(ROOT / f'local/do_{model}_{d}_confirm7.pt') == r['latents_sha256']['confirm7']
        rd, lam = DS.readout_fn(Xtr, X, Pl, d); summ.setdefault('lambda', {})[d] = lam.tolist()
        for name, (step, paths) in cells.items():
            for path in paths:
                sim = DS.simulate(step, X, ws, d, DS.PATHS(N)[path], rd); key = f'confirm7/{d}/{name}/{path}'; sims[key] = sim
                summ['cells'][key] = dict(R1=DS.pred(sim, 1), R2=DS.pred(sim, 2), R2N=DS.pred(sim), worlds=len(ws))
    f = ROOT / f'results/do_sim_{model}.json.gz'
    with gzip.open(f, 'wt') as g: json.dump(sims, g)
    summ['sha256'] = sha(f); dump(ROOT / f'results/do_sim_{model}_confirm.json', summ); print('run16 dosim', model, len(sims), 'cells', flush=True)


def part_do(model):
    gate_ok(); import do_sim as DS; import do_run as DR
    assert (ROOT / f'results/do_sim_{model}_confirm.json').exists(), 'the confirm7 latent predictions come first'
    prep = read(ROOT / f'results/do_prep_{model}.json'); layer = prep['layer']; eng = DEngine16(model); out = {}; t0 = time.time()
    of = ROOT / f'results/do_run_{model}.partial.json.gz'
    if of.exists(): out = json.load(gzip.open(of, 'rt'))
    for d, r in prep['domains'].items():
        if 'ranks' not in r: continue
        L = load(ROOT / f'local/do_{model}_{d}_confirm7.pt'); X = L['latents']; pos = L['pos']
        wmap = {w['world_id']: w for w in worlds5(d, 'confirm7')}; ws = [wmap[i] for i in L['world_ids']]; N = len(S.states(d))
        for name, (step, paths) in DS.do_cells(model, d, layer).items():
            for path in paths:
                key = f'confirm7/{d}/{name}/{path}'
                if key in out: continue
                out[key] = DR.run_cell(eng, d, ws, pos, X, layer, step, DS.PATHS(N)[path])
                with gzip.open(of, 'wt') as g: json.dump(out, g)
                print('DO16 run', model, d, name, path, round(float(np.mean([x[-1] for x in out[key]['ok']])), 3), round(time.time() - t0), flush=True)
    f = ROOT / f'results/do_run_{model}.json.gz'
    with gzip.open(f, 'wt') as g: json.dump(out, g)
    of.unlink()
    dump(ROOT / f'results/do_run_{model}_complete.json', dict(model=model, layer=layer, cells=list(out), sha256=sha(f), resources=eng.resources(), seconds=time.time() - t0))


def main():
    require_slurm(); locked(); part = sys.argv[sys.argv.index('--part') + 1]
    if part == 'dosim': return part_dosim(sys.argv[sys.argv.index('--model') + 1])
    if part == 'do': return part_do(sys.argv[sys.argv.index('--model') + 1])
    bb = sys.argv[sys.argv.index('--backbone') + 1]; eng = engine5(bb)
    if part == 'gate': part_gate(eng, bb)
    elif part == 'ssp': part_ssp(eng, bb)
    else: raise KeyError(part)


if __name__ == '__main__':
    main()
