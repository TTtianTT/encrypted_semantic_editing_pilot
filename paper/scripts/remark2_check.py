"""Round 26 B90 (LEAD_ROUND26 section 4; CPU, theory check, no data): the numerical check of Remark 2 (Appendix C) for the ledger.

Setting: the ideal slot code with every harmonic present and equal amplitudes, c(x) = sum_k a_k [cos(theta_k x) u_k + sin(theta_k x) v_k],
theta_k = 2 pi k / N, k = 1..floor(N/2) (for even N the plane k = N/2 is the line cos(pi x) u_{N/2}), a_k = 1, the u_k, v_k orthonormal;
coordinates in S (dimension N - 1). Readout: the nearest clean code (Euclidean, i.e. equal weights on every plane); a tie between the two
nearest codes (gap <= 1e-9) counts as wrong. N = 3..12.
- Frozen fundamental: the step is Omega on every plane but the fundamental, where it is the identity (the fit of rank N - 3 that drops the
  whole fundamental).
- Cut fundamental: on the fundamental the step is I + P_l (Omega_1 - I), P_l the projector on the line l at angle alpha in the plane's
  (u_1, v_1) coordinates, alpha = j pi / 180, j = 0..179 (180 lines); Omega_k on every other plane (the fit of rank N - 2 that keeps one
  line of the fundamental).
- Chains: from every start state x0, the plus direction, 20 N steps; a chain composes if the readout gives x0 + t (mod N) at every step
  t = 1..20N.
Per N: the share of starts that compose with the fundamental frozen; the share of (line, start) pairs that compose with it cut; and,
among the (line, start) pairs whose start lies within a_1 sin(pi / N) of the line (|y_0| <= a_1 sin(pi/N), y_0 = a_1 sin(theta_1 x0 - alpha)
the start's coordinate across the line, which the cut step never changes), the share that compose.
Writes generated/remark2_check.json (read by derived_r26b.py)."""
import numpy as np
from common import *

NS = range(3, 13)
LINES = 180
STEPS = 20          # times N
TIE = 1e-9


def code(N):
    """(N, N-1) clean codes and the list of planes [(k, columns)]."""
    ks = range(1, N // 2 + 1); cols = []; C = []; c = 0
    for k in ks:
        th = 2 * np.pi * k * np.arange(N) / N
        if 2 * k == N: C.append(np.cos(th)[:, None]); cols.append((k, [c])); c += 1
        else: C.append(np.stack([np.cos(th), np.sin(th)], 1)); cols.append((k, [c, c + 1])); c += 2
    C = np.concatenate(C, 1); assert C.shape == (N, N - 1); return C, cols


def step_matrix(N, cols, fund):
    """Block-diagonal step: Omega_k on every plane, 'fund' (2x2) on the fundamental."""
    A = np.zeros((N - 1, N - 1))
    for k, cc in cols:
        th = 2 * np.pi * k / N
        B = fund if k == 1 else (np.array([[np.cos(th)]]) if len(cc) == 1 else np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]))
        A[np.ix_(cc, cc)] = B
    return A


def composes(N, C, A):
    """Per start x0: True if the nearest-code readout gives x0 + t at every step t = 1..20N (ties wrong)."""
    V = C.copy(); ok = np.ones(N, bool); gold = np.arange(N)
    for t in range(1, STEPS * N + 1):
        V = V @ A.T; gold = (gold + 1) % N
        D = ((V[:, None, :] - C[None]) ** 2).sum(-1); s = np.sort(D, 1)
        ok &= (D.argmin(1) == gold) & (s[:, 1] - s[:, 0] > TIE)
    return ok


def main():
    require_slurm(); out = {}
    for N in NS:
        C, cols = code(N); th1 = 2 * np.pi / N
        R1 = np.array([[np.cos(th1), -np.sin(th1)], [np.sin(th1), np.cos(th1)]])
        # check: the plain Omega (no cut, nothing frozen) composes from every start
        assert composes(N, C, step_matrix(N, cols, R1)).all(), N
        frozen = composes(N, C, step_matrix(N, cols, np.eye(2)))
        cut = np.zeros((LINES, N), bool); inside = np.zeros((LINES, N), bool)
        for j in range(LINES):
            al = j * np.pi / LINES; l = np.array([np.cos(al), np.sin(al)]); P = np.outer(l, l)
            cut[j] = composes(N, C, step_matrix(N, cols, np.eye(2) + P @ (R1 - np.eye(2))))
            y0 = np.sin(th1 * np.arange(N) - al)                     # a_1 = 1
            inside[j] = np.abs(y0) <= np.sin(np.pi / N) + 1e-12
        out[str(N)] = dict(N=N, frozen_share=float(frozen.mean()), frozen_starts=int(frozen.sum()), cut_share=float(cut.mean()), cut_pairs=int(cut.sum()),
                           pairs=int(cut.size), inside_pairs=int(inside.sum()), inside_composing=int((cut & inside).sum()),
                           inside_share=float((cut & inside).sum() / inside.sum()) if inside.sum() else None,
                           outside_composing=int((cut & ~inside).sum()))
        print(N, {k: v for k, v in out[str(N)].items() if k != 'N'}, flush=True)
    res = dict(note=__doc__, settings=dict(N=list(NS), lines=LINES, steps_per_N=STEPS, tie=TIE, amplitudes='equal (1)', readout='nearest clean code'), cells=out)
    (PAPER / 'generated/remark2_check.json').write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
