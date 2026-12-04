"""v10 PB inputs (GPU; before the lock; PLAN v10 section 3, PB). --pop main|nat|g9b [--backbone bart|t5] [--smoke].
For every cell of the population (pb_cells.py) and path (plus, minus, alternating; 2N steps from the world start):
1. dev chain baseline: the chain decoded on the dev worlds (every dev world, >= 32 per cell); per cell and path the dev trajectory success
   R_2N (the predictor 'chain succeeds iff the dev rate >= 0.5', and the dev rate as the expected accuracy);
2. latent re-simulation on the confirmation split (no decoding), with two new readouts per world and step:
   - probe: multinomial logistic regression on the clean slot codes of the train worlds (lib10.probe, the v9 A.5 probe), read on the slot;
   - equal: the harmonic plane readout with equal plane weights (argmin_y sum_k d_k(slot, c_w(y)); computed here for all populations);
   - nn_full: the state y whose clean encoding E_w(y) of the same world is nearest to the latent over all masked tokens (squared distance;
     centring by the world mean does not change the argmin).
The joins with the decoded outcomes of the earlier rounds and all metrics (agreement, precision and recall of success and of failure,
paired differences with world-cluster bootstrap CIs) are computed after the lock (analyze10.py); PB is a preregistered estimate.
Output: results/pb_<pop>_<bb>.json.gz (per cell / path: dev R_k, per world and step: gold, probe, nn_full), results/pb_<pop>_<bb>_summary.json."""
import gzip
import time
import lib10
from pb_cells import *


@torch.no_grad()
def latent_readouts(bb, d, ops, oplist, split, prb):
    ws = worlds5(d, split); n = len(ws); C = {s: cache5(bb, d, split, s) for s in S.states(d)}; state = [w['start_state'] for w in ws]
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    pos = slots(bb, d, split).to(DEV); ar = torch.arange(n, device=DEV); Cw = slot_matrix(bb, d, split).to(DEV); P = [(k, B.double().to(DEV)) for k, B in planes(bb, d)]
    Ey = torch.stack([C[y]['h'] for y in S.states(d)], 1).to(DEV).float()   # (W, N, L, dim)
    mf = m.float()[:, None, :, None]; gold, pr, nn_, eq = [], [], [], []
    for op in oplist:
        prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, op) for s in state]; h = apply_op(ops[op], h, m, prev); gold.append(state)
        Dm = plane_dists(h[ar, pos].double(), Cw, P); eq.append(Dm.sum(-1).argmin(-1).tolist())
        pr.append(prb(h[ar, pos].double())); dist = (((h.float()[:, None] - Ey) * mf) ** 2).sum((2, 3)); nn_.append(dist.argmin(1).tolist())
    T_ = lambda L: [list(x) for x in zip(*L)]
    return dict(world_ids=[w['world_id'] for w in ws], states=T_(gold), probe=T_(pr), nn_full=T_(nn_), equal=T_(eq))


def main():
    require_slurm(); pop = sys.argv[sys.argv.index('--pop') + 1]; smoke = '--smoke' in sys.argv; t0 = time.time()
    bb = 't5_9b' if pop == 'g9b' else sys.argv[sys.argv.index('--backbone') + 1]; eng = engine8(bb); tag = f'{pop}_{bb}'
    out = {}; summ = dict(population=pop, backbone=bb, cells={}); probes = {}
    spd, dev_cells = population(pop, eng, bb, 'dev'); spc, conf_cells = population(pop, eng, bb, 'confirm')
    conf = {c[0]: c for c in conf_cells}
    if smoke: dev_cells = dev_cells[:2]
    for key, fam, d, name, ops, in dev_cells:
        ops = ops() if callable(ops) else ops; N = len(S.states(d)); cops = conf[key][4]; cops = cops() if callable(cops) else cops
        if d not in probes: probes[d] = probe(bb, d)
        for path, ol in PATHS(N).items():
            ol = ol[:3] if smoke else ol
            R = [x['rate'] for x in dev_chain(eng, bb, d, 'natural', ops, ol, split=spd(d))]
            lat = latent_readouts(bb, d, cops, ol, spc(d), probes[d][1]) if not smoke else latent_readouts(bb, d, ops, ol, spd(d), probes[d][1])
            out[f'{key}/{path}'] = dict(family=fam, domain=d, method=name, dev_R=R, dev_worlds=len(worlds5(d, spd(d))), **lat)
            summ['cells'][f'{key}/{path}'] = dict(family=fam, domain=d, dev_R2N=R[-1], dev_worlds=len(worlds5(d, spd(d))))
        print('pb', tag, key, round(summ['cells'][f'{key}/plus']['dev_R2N'], 3), flush=True)
    dst = ROOT / ('local/smoke' if smoke else 'results'); dst.mkdir(parents=True, exist_ok=True); f = dst / f'pb_{tag}.json.gz'
    with gzip.open(f, 'wt') as g: json.dump(out, g)
    summ |= dict(sha256=sha(f), probes={d: p[0] for d, p in probes.items()}, resources=eng.resources(), seconds=time.time() - t0, pass_=True)
    dump(dst / f'pb_{tag}_summary.json', summ)


if __name__ == '__main__':
    main()
