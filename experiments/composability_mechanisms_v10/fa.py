"""v11 FA pre-lock (GPU job; fits on CPU tensors; before the lock; PLAN v11 FA). --backbone bart|t5.
1. FA-w fits (lib11.fit_fa_w) for the FA combinations of this backbone at the FA ranks (N-1, N, N+1 and RK-full's r*); the four other
   variants reuse the v10 RK fits without refitting (lib11.fa_ops).
2. T5Gemma only: ORD fits for the descriptive branch: RK-full (fit_rrr4 on the in-range pairs, as v10's RRR-11 / RRR-16) and the slot fit
   (lib11.fit_ord_slot) at r in {11, 12, 16}; the v10 RRR-11 / RRR-16 fits are checked to be reproduced exactly.
3. Dev only (no confirmation output): latent simulation of every variant at every FA rank on the one-way plus and minus paths (2N steps;
   the locked vote model of the backbone and domain; ORD: nearest clean slot code), giving the simulated one-way R_2N per path, the
   input of the discriminability pre-check; one decoded dev chain per combination (FA-as at N-1, plus) exercises the decode path.
Output: local/fa_w_<bb>_<d>.pt, local/fa_ord_<bb>.pt, results/fa_prelock_<bb>.json."""
import time
from lib11 import *


@torch.no_grad()
def sim_R(bb, d, ops, path, split='dev'):
    N = len(S.states(d)); oplist = [path] * (2 * N); sim = simulate_chain(bb, d, ops, oplist, vote_model(bb, d), split=split)
    ok = [all(a == g for a, g in zip(A, G)) for A, G in zip(sim['argmax']['full'], sim['states'])]; return float(np.mean(ok))


@torch.no_grad()
def sim_ord(bb, ops, path, steps=6, split='dev'):
    d = S.ORD; ws = worlds5(d, split); C = {s: cache5(bb, d, split, s) for s in S.states(d)}; st = [w['start_plus' if path == 'plus' else 'start_minus'] for w in ws]
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(st)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(st)]).to(DEV)
    pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV); ok = torch.ones(len(ws), dtype=torch.bool, device=DEV)
    for _ in range(steps):
        st = [S.advance(d, s, path) for s in st]; h = ops[path](h, m)
        ok &= (h[ar, pos].double()[:, None] - Cw).norm(dim=-1).argmin(-1) == torch.tensor(st, device=DEV)
    return float(ok.float().mean())


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb); res = dict(combos={})
    for b, d in FA_COMBOS:
        if b != bb: continue
        ranks = fa_ranks(bb, d); fw = ROOT / f'local/fa_w_{bb}_{d}.pt'
        if not fw.exists(): f, info = fit_fa_w(bb, d, ranks); save(fw, f); res.setdefault('fa_w_ridge', {})[d] = info
        W = load(fw); c = dict(ranks=ranks, N=len(S.states(d)), sim={})
        for v in FA_VARIANTS:
            for r in ranks:
                ops = fa_ops(bb, d, v, r, 'dev', W); c['sim'][f'{v}/{r}'] = {p: sim_R(bb, d, ops, p) for p in ('plus', 'minus')}
        N = c['N']; c['dev_decoded_FAas_N-1_plus'] = dev_chain(eng, bb, d, 'natural', fa_ops(bb, d, 'FAas', N - 1, 'dev', W), ['plus'] * (2 * N))[-1]
        res['combos'][d] = c; print('fa', bb, d, {k: v for k, v in c['sim'].items() if k.endswith(f'/{N - 1}')}, c['dev_decoded_FAas_N-1_plus'], flush=True)
    if bb == 't5':
        fo = ROOT / f'local/fa_ord_{bb}.pt'
        if not fo.exists():
            full, info = fit_rrr4(bb, S.ORD, 'natural', [11, 12, 16]); slot = fit_ord_slot(bb, [11, 12, 16]); save(fo, dict(full=full, slot=slot, info=info))
        O = load(fo); v10 = load(V10DIR / f'local/ord_rrr_{bb}.pt')['fits']
        same = {f'{op}/{r}': bool(all(torch.equal(O['full'][op, r][k], v10[op, r][k]) for k in ('left', 'right', 'bias'))) for op in ('plus', 'minus') for r in (11, 16)}
        pos = slots(bb, S.ORD, 'dev'); o = dict(reproduces_v10=same, sim={})
        for r in (11, 12, 16):
            for v, ops in (('RKslot', {op: SlotRRRop(O['slot'][op, r], pos) for op in ('plus', 'minus')}), ('FAas', {op: SlotRRRop(O['full'][op, r], pos) for op in ('plus', 'minus')}),
                           ('RKfull', {op: RRRop(O['full'][op, r]) for op in ('plus', 'minus')})):
                o['sim'][f'{v}/{r}'] = {p: sim_ord(bb, ops, p) for p in ('plus', 'minus')}
        res['ord'] = o; print('fa ord', bb, same, o['sim'], flush=True)
    res['resources'] = eng.resources(); res['seconds'] = time.time() - t0; dump(ROOT / f'results/fa_prelock_{bb}.json', res)


if __name__ == '__main__':
    main()
