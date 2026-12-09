"""v15 runs after the lock (GPU; PLAN v15 section 4). --part gate|sl|ss|ctrl|do [--backbone bart|t5] [--model m]. Every part asserts the
lock (protocol.json); every part after the gate asserts G15-0 holds on both backbones. Idempotent (finished editors / cells are skipped).
- gate (G15-0): the base operator (lib11.base_ops: the fourth-round closed-form fit, RRR-16; paper appendix D) on confirm5 weekday and
  month: one-way plus and minus chains of 2N (ws13_chains.run_chain12, greedy decode every step); holds iff all four R_2N >= 0.95.
  results/g15_0_<bb>.json.
- sl: every SL editor (C1-slot, C1-ctx, C1-all; seeds 65-67; admitted or not, the record says which): plus, minus and alternating chains
  of 2N on confirm5 (160 worlds): R_1, R_2, R_2N, D (ws13_chains.cell_summary); step-1 write shares (ws13_chains.wl_shares, the v14 WL
  definition); the slot's distance to c(x+1) after one plus step from every (world, state) clean encoding, in chords (median and
  quartiles). results/sl_<bb>.json.
- ss: every C3-U4-slot editor: plus, minus and alternating chains of 4N (R_2N read at 2N, R_4N), R_1, R_2, D, write shares.
  results/ss_<bb>.json.
- ctrl: C1-all-norm (chosen lambda; seeds 65-67) and C1-all-noise (seeds 65-67), month: plus and minus chains of 2N; R_1, R_2, R_2N, D,
  write shares. results/ctrl_<bb>.json.
- do --model m: round 9's do_run.main with DEngine15: every cell of do_sim.do_cells and its paths on confirm7, latent composition, one
  decode per step. results/do_run_<m>.json.gz, results/do_run_<m>_complete.json."""
import gzip
from lib15 import *
import ws13_chains as WC

PATHS = lambda N, k=2: {'plus': ['plus'] * (k * N), 'minus': ['minus'] * (k * N), 'alt': [('plus', 'minus')[i % 2] for i in range(k * N)]}


def gate_ok():
    for bb in ('bart', 't5'):
        f = ROOT / f'results/g15_0_{bb}.json'; assert f.exists() and read(f)['holds'], f'G15-0 has not passed on {bb} (stop rule)'


def R_at(bb, d, method, path, n, k):
    return float(np.mean([r['trajectory_success'] for f in files('chain', bb, d, 'natural', method, path, n) for r in rows(f) if r['step'] == k]))


def part_gate(eng, bb):
    R = {}; t0 = time.time(); ranks = {}
    for d in ('weekday', 'month'):
        n = len(worlds5(d, SPLIT)); N = len(S.states(d)); f, r = base_fit(bb, d); ranks[d] = r; ops = {op: RRRop(f[op, r]) for op in ('plus', 'minus')}
        for path in ('plus', 'minus'):
            WC.run_chain12(eng, bb, d, 'BASE15', ops, path, PATHS(N)[path], SPLIT); R[f'{d}/{path}'] = WC.cell_summary(bb, d, 'BASE15', n, (path,))[path]['R2N']
    g = dict(backbone=bb, split=SPLIT, operator='base operator (lib11.base_ops)', rank=ranks, R2N=R, n=160, holds=all(v >= .95 for v in R.values()), seconds=time.time() - t0)
    dump(ROOT / f'results/g15_0_{bb}.json', g); print('G15-0', bb, json.dumps(g), flush=True)


@torch.no_grad()
def dist_c_next(bb, d, ops, split=SPLIT):
    """slot of T(c(x)) against c(x+1), plus, every (world, state), in chords (the world's mean neighbour distance of clean slot codes)."""
    ws = worlds5(d, split); pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV); st = S.states(d)
    chord = torch.stack([(Cw[:, (i + 1) % len(st)] - Cw[:, i]).norm(dim=-1) for i in range(len(st))], 1).mean(1); v = []
    for i, s in enumerate(st):
        c = cache5(bb, d, split, s); h = ops['plus'](c['h'].to(DEV), c['m'].to(DEV)); y = S.advance(d, s, 'plus', 'natural')
        v.append(((h[ar, pos].double() - Cw[:, y]).norm(dim=-1) / chord).cpu())
    v = torch.cat(v).numpy(); return dict(median=float(np.median(v)), q25=float(np.quantile(v, .25)), q75=float(np.quantile(v, .75)), n=len(v))


def editors_of(kinds, bb, doms=('weekday', 'month')):
    out = []
    for f in sorted(TRAIN.glob('*.json')):
        r = read(f)
        if r['kind'] in kinds and r['backbone'] == bb and r['domain'] in doms: out.append(r)
    return out


def run_unit(eng, bb, kinds, of, k, paths, extra=True, select=lambda r: True):
    gate_ok(); out = read(of) if of.exists() else dict(split=SPLIT, editors={})
    for r in editors_of(kinds, bb):
        if not select(r) or r['name'] in out['editors']: continue
        d = r['domain']; n = len(worlds5(d, SPLIT)); N = len(S.states(d)); t1 = time.time()
        ed = load_ed(r['kind'], eng.d, ROOT / r['path']); ops = ops_of(r['kind'], ed, bb, d, SPLIT)
        for p in paths: WC.run_chain12(eng, bb, d, r['name'], ops, p, PATHS(N, k)[p], SPLIT)
        ch = WC.cell_summary(bb, d, r['name'], n, paths)
        if k > 2:
            for p in paths: ch[p]['R4N'] = R_at(bb, d, r['name'], p, n, 4 * N)
        c = dict(kind=r['kind'], domain=d, seed=r['seed'], lam=r.get('lam'), sigma=r.get('sigma'), updates=r['updates'], admitted=r['admitted'], chains=ch,
                 wl=WC.wl_shares(bb, d, ops, SPLIT), seconds=time.time() - t1)
        if extra: c['dist_c_next_chords'] = dist_c_next(bb, d, ops)
        out['editors'][r['name']] = c; dump(of, out)
        print('run15', of.name, r['name'], {p: round(ch[p]['R2N'], 3) for p in paths}, 'D', ch['D'], round(c['seconds']), flush=True)
    out['resources'] = eng.resources() if hasattr(eng, 'resources') else None; dump(of, out)


def part_do(model):
    gate_ok(); import do_sim as DS; import do_run as DR
    prep = read(ROOT / f'results/do_prep_{model}.json'); layer = prep['layer']; eng = DEngine15(model); out = {}; t0 = time.time()
    for d, r in prep['domains'].items():
        if r.get('skipped'): continue
        L = load(ROOT / f'local/do_{model}_{d}_confirm7.pt'); X = L['latents']; pos = L['pos']
        wmap = {w['world_id']: w for w in worlds5(d, 'confirm7')}; ws = [wmap[i] for i in L['world_ids']]; N = len(S.states(d))
        for name, (step, paths) in DS.do_cells(model, d, layer).items():
            for path in paths:
                out[f'confirm7/{d}/{name}/{path}'] = DR.run_cell(eng, d, ws, pos, X, layer, step, DS.PATHS(N)[path])
                print('DO run', model, d, name, path, round(float(np.mean([x[-1] for x in out[f'confirm7/{d}/{name}/{path}']['ok']])), 3), flush=True)
    f = ROOT / f'results/do_run_{model}.json.gz'
    with gzip.open(f, 'wt') as g: json.dump(out, g)
    dump(ROOT / f'results/do_run_{model}_complete.json', dict(model=model, layer=layer, cells=list(out), sha256=sha(f), resources=eng.resources(), seconds=time.time() - t0))


def main():
    require_slurm(); assert lock_ok(), 'v15: confirmation runs only after the lock'
    part = sys.argv[sys.argv.index('--part') + 1]
    if part == 'do': return part_do(sys.argv[sys.argv.index('--model') + 1])
    bb = sys.argv[sys.argv.index('--backbone') + 1]; eng = engine5(bb)
    if part == 'gate': part_gate(eng, bb)
    elif part == 'sl': run_unit(eng, bb, ('C1-slot', 'C1-ctx', 'C1-all'), ROOT / f'results/sl_{bb}.json', 2, ('plus', 'minus', 'alt'))
    elif part == 'ss': run_unit(eng, bb, ('SS',), ROOT / f'results/ss_{bb}.json', 4, ('plus', 'minus', 'alt'), extra=False)
    elif part == 'ctrl':
        lam = read(ROOT / f'results/lam15_{bb}.json')['chosen']
        run_unit(eng, bb, ('C1-all-norm', 'C1-all-noise'), ROOT / f'results/ctrl_{bb}.json', 2, ('plus', 'minus'),
                 select=lambda r: r['kind'] == 'C1-all-noise' or (lam is not None and r.get('lam') == lam))
    else: raise KeyError(part)


if __name__ == '__main__':
    main()
