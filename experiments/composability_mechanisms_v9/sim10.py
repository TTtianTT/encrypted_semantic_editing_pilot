"""v10 latent simulations (GPU job because editors load on CUDA; no model, no decoding; before the lock). --backbone bart|t5.
For every cell of cells10.py and path, on dev and on the confirmation splits: the chain on encoder states only, with the slot readout per
world and step (cyclic domains: the backbone's locked vote model, simulate_chain7; ORD: the nearest clean slot code of the world, PLAN v10
ORD). Confirmation-split simulations are the locked per-world predictions (SHA256 in the lock); the step-1 readout also gives D after the
lock. Under the revised design rule 1 nothing is dropped or demoted on these simulations; the dev values are recorded only to label a
prediction 'indistinguishable' when its two opposing hypotheses make the same dev prediction (PLAN v10 section 2).
Write geometry and probe (CV, TF, ORD editors; one step of plus from every source state of every world, slot only):
shared = N ||mean_x w(x)||^2 / sum_x ||w(x)||^2 per world (w = edited slot - clean slot); cos = cosine of w(x) with the canonical write
c(x+1) - c(x); probe = the v9 A.5 state probe (multinomial logistic regression on clean train slot codes) read on the edited slot: share
read as the source state, share read as the target.
Output: results/sim10_<bb>_<split>.json.gz, results/sim10_<bb>_geometry.json, results/sim10_<bb>_summary.json."""
import gzip
import time
from types import SimpleNamespace
from cells10 import *


@torch.no_grad()
def simulate_ord(bb, ops, oplist, split, start):
    d = S.ORD; ws = worlds5(d, split); C = {s: cache5(bb, d, split, s) for s in S.states(d)}; state = [w[start] for w in ws]; s0 = list(state)
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV); states, am = [], []
    for op in oplist:
        state = [S.advance(d, s, op) for s in state]; h = apply_op(ops[op], h, m, None); states.append(state)
        am.append((h[ar, pos].double()[:, None] - Cw).norm(dim=-1).argmin(-1).tolist())
    T_ = lambda L: [list(x) for x in zip(*L)]
    return dict(world_ids=[w['world_id'] for w in ws], start=s0, states=T_(states), argmax=T_(am))


def rates(sim, ks):
    ok = [[a == g for a, g in zip(A, G)] for A, G in zip(sim['argmax'], sim['states'])]
    return {f'R{k}': float(np.mean([all(r[:k]) for r in ok])) for k in ks if k <= len(ok[0])}


@torch.no_grad()
def geometry(bb, d, ops, split, prb):
    """One plus step from every legal source state; slot only."""
    ws = worlds5(d, split); pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV)
    W = []; cos = []; src = []; tgt = []
    for s in S.states(d):
        try: y = S.advance(d, s, 'plus')
        except ValueError: continue
        c = cache5(bb, d, split, s); h, m = c['h'].to(DEV), c['m'].to(DEV); e = ops['plus'](h, m)[ar, pos].double()
        w = e - Cw[:, s]; W.append(w); can = Cw[:, y] - Cw[:, s]
        cos += Fn.cosine_similarity(w, can, dim=-1).tolist(); rd = prb(e); src += [r == s for r in rd]; tgt += [r == y for r in rd]
    W = torch.stack(W, 1); sh = (W.shape[1] * W.mean(1).square().sum(-1) / W.square().sum((1, 2))).tolist()
    return dict(shared_median=float(np.median(sh)), shared_min=float(np.min(sh)), cos_median=float(np.median(cos)), abs_cos_median=float(np.median(np.abs(cos))),
                probe_source=float(np.mean(src)), probe_target=float(np.mean(tgt)), n=len(cos))


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); summ = {}; geo = {}; probes = {}
    dim = cache5(bb, 'month', 'dev', 0)['h'].shape[-1]; eng = SimpleNamespace(d=dim)
    for kind in ('dev', 'confirm'):
        sims = {}; mans = {}; models = {}
        for unit, fam, d, name, ops, paths in cells10(eng, bb, kind):
            ops = ops() if callable(ops) else ops; sp = split_of(d, kind); N = len(S.states(d))
            if d != S.ORD and d not in mans: mans[d] = manifold(bb, d, sp); models[d] = vote_model(bb, d)
            for path, ol in paths(N).items():
                if d == S.ORD: sim = simulate_ord(bb, ops, ol, sp, ORD_START[path])
                else: sim = simulate_chain7(bb, d, ops, ol, models[d], split=sp, man=mans[d])
                key = f'{unit}/{d}/{name}/{path}'; sims[key] = sim
                summ.setdefault(kind, {})[key] = dict(unit=unit, family=fam, domain=d, method=name, path=path, N=N, **rates(sim, (1, 2, 6, 2 * N)))
            if unit in ('CV', 'CVbest', 'TF', 'ORD') and not name.startswith('RRR'):
                if d not in probes: probes[d] = probe(bb, d)
                geo.setdefault(kind, {})[f'{unit}/{d}/{name}'] = geometry(bb, d, ops, sp, probes[d][1])
            print('sim10', bb, kind, unit, d, name, flush=True)
        f = ROOT / f'results/sim10_{bb}_{kind}.json.gz'
        with gzip.open(f, 'wt') as g: json.dump(sims, g)
        summ.setdefault('sha256', {})[kind] = sha(f)
    summ['probes'] = {d: p[0] for d, p in probes.items()}; summ['seconds'] = time.time() - t0
    dump(ROOT / f'results/sim10_{bb}_geometry.json', geo); dump(ROOT / f'results/sim10_{bb}_summary.json', summ)


if __name__ == '__main__':
    main()
