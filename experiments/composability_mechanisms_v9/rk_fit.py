"""v10 RK fits and slot statistics (CPU; before the lock; no decoding; PLAN v10 section 3, RK). --backbone bart|t5.
Domains weekday, month, hour, compass8 (template 0). Ranks N-3, N-2, N-1, N, N+1, N+2, N+4, 16 (T5Gemma hour also 32).
- RK-full: lib10.fit_rrr4 (the v4 procedure: all tokens of the train worlds, relative ridge per rank on an inner split, refit on all train).
- RK-slot: lib10.fit_srrr_X on the slot vectors of the train worlds (same ridge procedure), applied to the slot only.
- RK-world: per confirmation world, slot only, from that world's own N clean slot codes (encoded, never decoded): the fit.solve RRR with a
  fixed relative ridge 1e-6, computed in the span of the world's centred codes (algebraically the fit.solve solution; DEVIATIONS 3). At rank
  >= N-1 the affine map through N points is exact, so RK-world is fitted at N-3, N-2, N-1 only.
Statistics (train worlds; confirmation worlds for the per-world quantities as well):
- per-world centred span dimension (relative tolerance 1e-6 of the largest singular value), expected <= N-1;
- participation ratio of the per-world-centred slot codes pooled over worlds;
- number of directions holding 95% and 99% of the one-step change energy Y = c_w(x+1) - c_w(x): pooled, and per world (median);
- rho_k(r) = ||P_U Y_k||^2 / ||Y_k||^2 for every fit and rank, U = row space of the fit's linear part (h -> h @ left @ right) and Y_k the
  one-step change of harmonic plane k, planes from each world's DFT of its clean codes (k = 1..floor(N/2); Nyquist 1-D).
Confirmation split: confirm7 for weekday and month (as v9), confirm5 for hour and compass8 (no later confirmation set exists; DEVIATIONS 3).
Output: local/rk_<bb>_<d>.pt, results/rk_stats_<bb>.json."""
import time
import numpy as np
from lib10 import *

RK_DOMAINS = ['weekday', 'month', 'hour', 'compass8']


def rk_split(d):
    return 'confirm7' if d in ('weekday', 'month') else 'confirm5'


def rk_ranks(bb, d):
    N = len(S.states(d)); r = {N - 3, N - 2, N - 1, N, N + 1, N + 2, N + 4, 16} | ({32} if (bb, d) == ('t5', 'hour') else set())
    return sorted(r)


def solve_span(X, Y, ranks, rel=1e-6):
    """fit.solve (whitened RRR with relative ridge) for few samples: X, Y (n, dim) float64. Returns {r: dict(left, right, bias)}."""
    n, dim = X.shape; mx, my = X.mean(0), Y.mean(0); Xc, Yc = X - mx, Y - my
    lam = rel * float((Xc * Xc).sum() / n / dim)
    U, s, Vt = torch.linalg.svd(Xc, full_matrices=False); q = int((s > s[0] * 1e-10).sum()); U, s, Vt = U[:, :q], s[:q], Vt[:q]
    w = (s ** 2 / n + lam).rsqrt()                                       # (C + lam I)^(-1/2) on the span
    M = (w * s)[:, None] * (U.T @ Yc) / n                               # A = V M, A = (C + lam I)^(-1/2) cross
    u2, s2, vh2 = torch.linalg.svd(M, full_matrices=False); out = {}
    for r in ranks:
        rr = min(r, len(s2)); left = Vt.T @ ((w[:, None] * u2[:, :rr]) * s2[:rr]); right = vh2[:rr]
        out[r] = dict(left=left.float(), right=right.float(), bias=(my - mx @ left @ right).float())
    return out


def plane_changes(Xw):
    """Xw (W, N, dim) float64 -> {k: Y_k (W*N, dim)} one-step change of each harmonic plane, planes from each world's DFT."""
    W, N, dim = Xw.shape; Xc = Xw - Xw.mean(1, keepdim=True); x = torch.arange(N, dtype=torch.float64); out = {}
    for k in range(1, N // 2 + 1):
        c, s = torch.cos(2 * np.pi * k * x / N), torch.sin(2 * np.pi * k * x / N); f = 1. / N if 2 * k == N else 2. / N
        A = torch.einsum('x,wxd->wd', c, Xc) * f; B = torch.einsum('x,wxd->wd', s, Xc) * f
        comp = c[None, :, None] * A[:, None] + s[None, :, None] * B[:, None]          # (W, N, dim) plane-k component at each state
        out[k] = (torch.roll(comp, -1, 1) - comp).reshape(-1, dim)
    return out


def rho(Yk, right):
    Q, _ = torch.linalg.qr(right.double().T); return {k: float((Y @ Q).square().sum() / Y.square().sum()) for k, Y in Yk.items()}


def ndir(Y, fr):
    e = torch.linalg.svdvals(Y) ** 2; c = torch.cumsum(e, 0) / e.sum(); return int((c < fr).sum()) + 1


def stats(Xw):
    W, N, dim = Xw.shape; Xc = Xw - Xw.mean(1, keepdim=True); Y = (torch.roll(Xw, -1, 1) - Xw)
    span = [int((sv > sv[0] * 1e-6).sum()) for sv in (torch.linalg.svdvals(Xc[w]) for w in range(W))]
    ev = torch.linalg.svdvals(Xc.reshape(-1, dim)) ** 2; pr = float(ev.sum() ** 2 / (ev ** 2).sum())
    return dict(worlds=W, span_dim=dict(min=min(span), median=float(np.median(span)), max=max(span)), participation_ratio=pr,
                dirs95_pooled=ndir(Y.reshape(-1, dim), .95), dirs99_pooled=ndir(Y.reshape(-1, dim), .99),
                dirs95_world_median=float(np.median([ndir(Y[w], .95) for w in range(W)])), dirs99_world_median=float(np.median([ndir(Y[w], .99) for w in range(W)])))


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); res = {}
    for d in RK_DOMAINS:
        N = len(S.states(d)); ranks = rk_ranks(bb, d); sp = rk_split(d); nxt = {op: next_idx(d, op) for op in ('plus', 'minus')}
        Xtr = slot_matrix(bb, d, 'train'); Xc = slot_matrix(bb, d, sp)
        full, full_info = fit_rrr4(bb, d, 'natural', ranks)
        slot, slot_info = fit_srrr_X(Xtr, nxt, ranks)
        wr = [r for r in ranks if r <= N - 1][-3:]; world = {}
        for op in ('plus', 'minus'):
            per = [solve_span(Xc[w], Xc[w][nxt[op]] - Xc[w], wr) for w in range(Xc.shape[0])]
            for r in wr: world[op, r] = {k: torch.stack([p[r][k] for p in per]) for k in ('left', 'right', 'bias')}
        save(ROOT / f'local/rk_{bb}_{d}.pt', dict(full=full, slot=slot, world=world, ranks=ranks, world_ranks=wr, split=sp, full_info=full_info, slot_info=slot_info))
        Yk_tr = plane_changes(Xtr); Yk_c = plane_changes(Xc)
        res[d] = dict(N=N, ranks=ranks, world_ranks=wr, split=sp, train=stats(Xtr), confirm=stats(Xc), full_ridge=full_info, slot_ridge=slot_info,
                      rho_full={f'{op}/{r}': rho(Yk_tr, full[op, r]['right']) for op in ('plus', 'minus') for r in ranks},
                      rho_slot={f'{op}/{r}': rho(Yk_tr, slot[op, r]['right']) for op in ('plus', 'minus') for r in ranks},
                      rho_world={f'{op}/{r}': {k: float(np.mean([rho({k: plane_changes(Xc[w:w + 1])[k]}, world[op, r]['right'][w])[k] for w in range(Xc.shape[0])]))
                                               for k in Yk_c} for op in ('plus', 'minus') for r in wr})
        print('rk_fit', bb, d, ranks, json.dumps(res[d]['train']), flush=True)
    res['seconds'] = time.time() - t0; dump(ROOT / f'results/rk_stats_{bb}.json', res)


if __name__ == '__main__':
    main()
