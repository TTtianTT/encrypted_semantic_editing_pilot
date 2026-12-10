"""Round 19 B58 (LEAD_ROUND19 section 2; descriptive, CPU only): does the theory of Section 5 survive non-ideal codes? A simulation.
Ideal code: c_w(x) = mu + sum_k a_k [cos(2 pi k x / N) u_k + sin(2 pi k x / N) v_k], d = 64, N in {7, 12}, k = 1..floor(N/2) (for even N the
plane k = N/2 has only its cosine line, so dim S = N - 1), a_k = 1/k, orthonormal u_k, v_k; 96 training and 160 test worlds; 5 simulation
seeds. Perturbations, one factor at a time (the others ideal), then one combination 'all factors at moderate levels' (round 20 B63: renamed from 'close to measured'):
 (a) planes not orthogonal: every pair of basis vectors of different planes has cosine c in {0, 0.2, 0.45} (within a plane they stay orthogonal);
 (b) per-world phases phi_{w,k} ~ N(0, s^2), s in {0, 0.3, 1.0};
 (c) per-world amplitudes a_k (1 + eps_{w,k}), eps ~ N(0, s^2), s in {0, 0.1, 0.3};
 (d) per-world offset mu_w inside S, s in {0, 0.1, 0.3} chords; (e) the same outside S;
 (f) per-world plane orientation: each basis vector turned out of S, towards a random unit direction orthogonal to S, by an angle ~ N(0, s^2),
     s in {0, 0.1, 0.3};
 (g) encoding noise, s in {0, 0.05, 0.1} chords, drawn once per (world, state) (the world's codes, also those the readout compares with).
 Offsets and noise are isotropic Gaussians scaled so that their expected norm is s chords; a chord is the mean distance between the ideal
 codes of neighbouring states.
 Combination 'all factors at moderate levels' (not calibrated; chosen in round 19; the plan fixes only the measured largest cosine 0.45): c = 0.45 and the middle level of every
 other factor (phase 0.3, amplitude 0.1, offset in S 0.1, offset outside S 0.1, orientation 0.1, noise 0.05).
Operator: closed-form affine reduced-rank regression of the update, y = x + U V x + b with rank(UV) = r (the form of lib11's fits): ridge
regression of Delta = c(x +- 1) - c(x) on the centred c(x) with a relative ridge of 1e-3, projected on the top r directions of the fitted
values; r in {N-3, ..., N+3, 16}; plus and minus fitted separately on the training worlds' pairs and applied to the test worlds.
Chains: 2N steps from a start state drawn uniformly per test world, paths plus, minus and alternating (plus, minus, plus, ...); the readout
is the nearest of the test world's own N codes; R_2N = share of test worlds read correctly at every step.
Reported per (N, factor, level): R_2N per path and rank (mean over the 5 simulation seeds), r* = the smallest rank whose two one-way R_2N
(seed means) are both >= 0.90 (None if no rank), and R_2N at r = N - 1. Writes generated/theory_sim.json, generated/tables/theory_sim.tex,
generated/figs/theory_sim.pdf; records the script in generated/tables/manifest.json.
Round 22 B70: the calibrated panel is run with three amplitude spectra a_k: 1/k (the original setting, unchanged: same code path and random
numbers), flat (all a_k equal) and measured (generated/amp_profile.json, written by amp_profile.py); json keys calibrated, calibrated_flat,
calibrated_measured, and r_star_match (cells whose simulated r* equals the real r*); table panel (c) and the third figure panel."""
import numpy as np
from common import *

D, NTR, NTE, SEEDS, RIDGE = 64, 96, 160, (0, 1, 2, 3, 4), 1e-3
LEVELS = {'a': (0, .2, .45), 'b': (0, .3, 1.0), 'c': (0, .1, .3), 'd': (0, .1, .3), 'e': (0, .1, .3), 'f': (0, .1, .3), 'g': (0, .05, .1)}
FNAME = {'a': '(a) plane cosine', 'b': '(b) phase', 'c': '(c) amplitude', 'd': '(d) offset in S', 'e': '(e) offset outside S', 'f': '(f) orientation',
         'g': '(g) noise', 'combo': 'all factors at moderate levels'}
COMBO = dict(a=.45, b=.3, c=.1, d=.1, e=.1, f=.1, g=.05)
COMPOSE = 0.90


def harmonics(N):
    """list of (k, has_sin) with dim S = N - 1"""
    return [(k, not (N % 2 == 0 and k == N // 2)) for k in range(1, N // 2 + 1)]


def geometry(N, cos, rng):
    """mu, basis (D x m, columns u_1, v_1, u_2, ...), plane index per column, Q_perp (D x (D-m)) orthonormal complement of S."""
    H = harmonics(N); plane = [k for k, s in H for _ in range(2 if s else 1)]; m = len(plane); assert m == N - 1
    G = np.where(np.equal.outer(plane, plane), 0.0, cos); np.fill_diagonal(G, 1.0)
    L = np.linalg.cholesky(G); Q, _ = np.linalg.qr(rng.standard_normal((D, D)))
    B = Q[:, :m] @ L.T; mu = rng.standard_normal(D)
    Sq, _ = np.linalg.qr(B); P = np.eye(D) - Sq @ Sq.T; Qp, _ = np.linalg.qr(P @ rng.standard_normal((D, D - m)))
    return mu, B, np.array(plane), Sq, Qp[:, :D - m]


def codes(N, mu, B, plane, Sq, Qp, f, chord, rng, n, amp=None):
    """n worlds x N states x D codes under factor levels f (dict factor -> level); amp: amplitude a_k per plane (index k - 1), default 1/k."""
    H = harmonics(N); x = np.arange(N); out = np.empty((n, N, D))
    for w in range(n):
        Bw = B.copy()
        if f.get('f', 0):
            for j in range(B.shape[1]):
                nv = Qp @ rng.standard_normal(Qp.shape[1]); nv /= np.linalg.norm(nv); th = rng.normal(0, f['f'])
                Bw[:, j] = np.cos(th) * B[:, j] + np.sin(th) * np.linalg.norm(B[:, j]) * nv
        c = np.tile(mu, (N, 1)); col = 0
        for k, has_sin in H:
            a = (1 / k if amp is None else amp[k - 1]) * (1 + rng.normal(0, f['c']) if f.get('c', 0) else 1.0); ph = rng.normal(0, f['b']) if f.get('b', 0) else 0.0
            c += a * np.cos(2 * np.pi * k * x / N + ph)[:, None] * Bw[:, col][None]; col += 1
            if has_sin: c += a * np.sin(2 * np.pi * k * x / N + ph)[:, None] * Bw[:, col][None]; col += 1
        if f.get('d', 0): z = rng.standard_normal(Sq.shape[1]); c += (f['d'] * chord * z / np.sqrt(len(z))) @ Sq.T
        if f.get('e', 0): z = rng.standard_normal(Qp.shape[1]); c += (f['e'] * chord * z / np.sqrt(len(z))) @ Qp.T
        if f.get('g', 0): c += f['g'] * chord * rng.standard_normal((N, D)) / np.sqrt(D)
        out[w] = c
    return out


def fit(C, step, ranks):
    """affine RRR of the update on the training worlds' pairs (x -> x + step mod N); returns {r: (W (D x D), b)} with y = x + x W + b."""
    N = C.shape[1]; X = C.reshape(-1, D); Y = C[:, (np.arange(N) + step) % N].reshape(-1, D); Dl = Y - X
    xm, dm = X.mean(0), Dl.mean(0); Xc, Dc = X - xm, Dl - dm
    XtX = Xc.T @ Xc; lam = RIDGE * np.trace(XtX) / D; W = np.linalg.solve(XtX + lam * np.eye(D), Xc.T @ Dc)
    _, _, Vt = np.linalg.svd(Xc @ W, full_matrices=False); out = {}
    for r in ranks:
        Wr = W @ Vt[:r].T @ Vt[:r]; out[r] = (Wr, dm - xm @ Wr)
    return out


def chains(C, ops, rng):
    """R_2N per path for operators ops = {'plus': (W, b), 'minus': (W, b)} on test codes C."""
    n, N, _ = C.shape; x0 = rng.integers(N, size=n); res = {}
    seq = {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}
    for p, ol in seq.items():
        h = C[np.arange(n), x0].copy(); st = x0.copy(); ok = np.ones(n, bool)
        for op in ol:
            W, b = ops[op]; h = h + h @ W + b; st = (st + (1 if op == 'plus' else -1)) % N
            rd = np.argmin(((C - h[:, None]) ** 2).sum(-1), 1); ok &= rd == st
        res[p] = float(ok.mean())
    return res


def run_level(N, f, ranks, amp=None):
    per = {r: {p: [] for p in ('plus', 'minus', 'alt')} for r in ranks}
    for s in SEEDS:
        rng = np.random.default_rng(1000 * N + s)
        mu, B, plane, Sq, Qp = geometry(N, f.get('a', 0.0), rng)
        ideal = codes(N, mu, B, plane, Sq, Qp, {}, 1.0, rng, 1, amp)[0]; chord = float(np.mean(np.linalg.norm(np.roll(ideal, -1, 0) - ideal, axis=1)))
        Ctr = codes(N, mu, B, plane, Sq, Qp, f, chord, rng, NTR, amp); Cte = codes(N, mu, B, plane, Sq, Qp, f, chord, rng, NTE, amp)
        Fp, Fm = fit(Ctr, 1, ranks), fit(Ctr, -1, ranks)
        for r in ranks:
            for p, v in chains(Cte, {'plus': Fp[r], 'minus': Fm[r]}, np.random.default_rng(7 * s + N)).items(): per[r][p].append(v)
    R = {r: {p: float(np.mean(v)) for p, v in per[r].items()} for r in ranks}
    seeds_r = {r: {p: v for p, v in per[r].items()} for r in ranks}
    rstar = next((r for r in sorted(ranks) if min(R[r]['plus'], R[r]['minus']) >= COMPOSE), None)
    return dict(R2N=R, R2N_per_seed=seeds_r, r_star=rstar, r_star_is_lowest_tested=rstar == min(ranks), at_N_minus_1=R[N - 1])


# Round 20 B63: the simulation calibrated to each measured cell (generated/code_stats.json, written by code_stats.py: every factor at the
# cell's measured level, N the cell's N), compared with the real slot fit S-RRR of rank r on that cell's confirmation worlds: encoder-decoder
# cells from the tenth round's rank split (RK, cells RKslot<r>: one-way plus R_2N and alternating R_2N; no minus path was run), decoder-only
# cells from the DO units (cells SRRR<r>/plus, one-way plus only): Gemma 2 2B weekday of the ninth round, the others of the fifteenth.
# Real r* = the smallest tested rank whose plus R_2N >= 0.90 (marked 'lowest tested' if it is the lowest one the round fitted).
CS = 'paper/generated/code_stats.json'
RK10 = 'experiments/composability_mechanisms_v9/results/predictions.json'
P15 = 'experiments/composability_mechanisms_v14/results/predictions.json'
P9 = 'experiments/composability_mechanisms_v8/results/predictions.json'


def real_cell(key):
    """{rank: {'plus': R_2N, 'alt': R_2N or None}} of the real slot fit on the cell's confirmation worlds, and the source."""
    m, d = key.split('/')
    if m in ('bart', 't5'):
        c = read(RK10)['RK'][key]['cells']; return {int(k[6:]): dict(plus=v['R2N'], alt=v['R2N_alt']) for k, v in c.items() if k.startswith('RKslot')}, RK10
    if (m, d) == ('gemma', 'weekday'): c, src = read(P9)['DO']['gemma']['weekday']['cells'], P9
    else:
        p = read(P15); c = (p['tests'].get(f'DO/{m}/{d}') or p['descriptive'][f'DO/{m}/{d}'])['cells']; src = P15
    return {int(k[4:].split('/')[0]): dict(plus=v['R2N'], alt=None) for k, v in c.items() if k.startswith('SRRR')}, src


AP = 'paper/generated/amp_profile.json'
SPECTRA = ('1/k', 'flat', 'measured')       # round 22 B70: the amplitude spectrum a_k of the calibrated simulation (1/k: the original setting)
CALKEY = {'1/k': 'calibrated', 'flat': 'calibrated_flat', 'measured': 'calibrated_measured'}


def spectrum(spec, key, N):
    """a_k per plane k = 1..floor(N/2): None (1/k, the original code path), flat (all equal), or measured (amp_profile.py, sum a_k^2 = 1)."""
    if spec == '1/k': return None
    K = N // 2
    if spec == 'flat': return np.full(K, 1 / np.sqrt(K))
    a = np.array(read(AP)['cells'][key]['a']); assert len(a) == K, (key, len(a), K); return a


def calibrated(spec='1/k'):
    cs = read(CS)['cells']; out = {}
    for key, c in cs.items():
        N = c['N']; f = {fac: c[fac]['level'] for fac in 'abcdefg'}
        ranks = sorted(set(list(range(max(1, N - 3), N + 4)) + [16]))
        amp = spectrum(spec, key, N)
        sim = run_level(N, f, ranks, amp); real, src = real_cell(key)
        ok = sorted(r for r, v in real.items() if v['plus'] >= COMPOSE)
        out[key] = dict(N=N, levels=f, spectrum=spec, amp=None if amp is None else amp.tolist(),
                        sim=dict(r_star=sim['r_star'], r_star_is_lowest_tested=sim['r_star_is_lowest_tested'], at_N_minus_1=sim['R2N'][N - 1],
                                 at_N_minus_2=sim['R2N'][N - 2], R2N=sim['R2N'],
                                 per_seed={f'N-{j}': sim['R2N_per_seed'][N - j] for j in (1, 2)},
                                 seeds_plus_ge_090={f'N-{j}': int(sum(v >= COMPOSE for v in sim['R2N_per_seed'][N - j]['plus'])) for j in (1, 2)}),
                        real=dict(source=src, ranks=sorted(real), r_star=ok[0] if ok else None, r_star_is_lowest_tested=bool(ok) and ok[0] == min(real),
                                  at_N_minus_1=real.get(N - 1), at_N_minus_2=real.get(N - 2)))
        out[key]['r_star_equal'] = out[key]['sim']['r_star'] == out[key]['real']['r_star']
        print('calibrated', spec, key, 'N', N, 'sim r*', sim['r_star'], 'real r*', out[key]['real']['r_star'], 'sim N-1', sim['R2N'][N - 1], 'real N-1', real.get(N - 1),
              'sim N-2', sim['R2N'][N - 2], 'real N-2', real.get(N - 2), flush=True)
    return out


def main():
    require_slurm(); out = dict(note=__doc__, d=D, train_worlds=NTR, test_worlds=NTE, seeds=list(SEEDS), ridge=RIDGE, combo=COMBO, results={})
    for N in (7, 12):
        ranks = sorted(set(list(range(N - 3, N + 4)) + [16])); res = {}
        for fac, lv in LEVELS.items():
            for l in lv: res[f'{fac}={l:g}'] = run_level(N, {fac: l}, ranks)
        res['combo'] = run_level(N, dict(COMBO), ranks)
        out['results'][f'N={N}'] = dict(ranks=ranks, levels=res)
        print('N', N, {k: (v['r_star'], round(min(v['at_N_minus_1']['plus'], v['at_N_minus_1']['minus']), 3), round(v['at_N_minus_1']['alt'], 3)) for k, v in res.items()}, flush=True)
    out['calibrated'] = calibrated(); out['calibrated_flat'] = calibrated('flat'); out['calibrated_measured'] = calibrated('measured')
    out['r_star_match'] = {sp: sum(c['r_star_equal'] for c in out[CALKEY[sp]].values()) for sp in SPECTRA}; print('r* equal to the real r*', out['r_star_match'], flush=True)
    (PAPER / 'generated/theory_sim.json').write_text(json.dumps(out, indent=1) + '\n')
    # table
    L = ['% generated by paper/scripts/theory_sim.py; do not edit', '\\begin{table}[H]', '\\centering',
         '\\caption{Simulation of the slot-code theory on non-ideal codes ($d = 64$; 96 training and 160 test worlds; 5 simulation seeds; one factor '
         'at a time, then all at moderate levels). $r^*$: the smallest rank of the affine reduced-rank fit whose one-way $\\Rk{2N}$ are both at least 0.90 '
         '(ranks $N-3$ to $N+3$ and 16; $\\leq$: already the lowest rank tested; -- if none); then $\\Rk{2N}$ at rank $N-1$, plus / minus / alternating, means over the simulation seeds. (b) Every factor at the level measured on the cell\'s clean training codes, $N$ the cell\'s, against the real slot fit S-RRR on its confirmation worlds (encoder-decoder models: the tenth round\'s rank split, plus and alternating chains; decoder-only models: the ninth and fifteenth rounds\' units, plus chains only); the real $r^*$ uses the plus chain. (c) The calibration of (b) with three amplitude spectra $a_k$: $1/k$, flat, and measured (the measured spectra: Table~\\ref{tab:amp-profile}). $^\\dagger$Prompts without the model\'s control tokens.}\\label{tab:theory-sim}',
         '{\\scriptsize\\setlength{\\tabcolsep}{3pt}', '\\textbf{(a) One factor at a time, then all at moderate levels}\\\\[2pt]', '\\begin{tabular}{llrlrl}', '\\toprule',
         '& & \\multicolumn{2}{c}{$N = 7$} & \\multicolumn{2}{c}{$N = 12$} \\\\', 'factor & level & $r^*$ & $\\Rk{2N}$ at $N-1$ & $r^*$ & $\\Rk{2N}$ at $N-1$ \\\\', '\\midrule']
    keys = [f'{fac}={l:g}' for fac, lv in LEVELS.items() for l in lv] + ['combo']
    for k in keys:
        fac, lvl = (k.split('=') + [''])[:2] if k != 'combo' else ('combo', '')
        cells = []
        for N in (7, 12):
            v = out['results'][f'N={N}']['levels'][k]; a = v['at_N_minus_1']
            cells += ['--' if v['r_star'] is None else ('$\\leq$ ' if v['r_star_is_lowest_tested'] else '') + str(v['r_star']), ' / '.join(pnum(a[p]) for p in ('plus', 'minus', 'alt'))]
        L.append(' & '.join([FNAME[fac], lvl] + cells) + ' \\\\')
    # (b) round 20 B63: every factor at the cell's measured level (Table code-stats) against the real slot fit S-RRR
    MN = {'bart': 'BART-base', 't5': 'T5Gemma', 'gemma': 'Gemma 2 2B', 'gemma3_12b': 'Gemma 3 12B', 'mistral_small': 'Mistral-Small 24B$^\\dagger$'}
    rs = lambda r, low: '--' if r is None else ('$\\leq$ ' if low else '') + str(r)
    tri = lambda a: ' / '.join(pnum(a[p]) for p in ('plus', 'minus', 'alt'))
    duo = lambda a: '--' if a is None else pnum(a['plus']) + ' / ' + ('--' if a['alt'] is None else pnum(a['alt']))
    L += ['\\bottomrule', '\\end{tabular}', '\\\\[6pt]', '\\textbf{(b) Calibrated to each measured code, against the real slot fit (S-RRR)}\\\\[2pt]',
          '\\begin{tabular}{llr@{\\hspace{8pt}}rll@{\\hspace{8pt}}rll}', '\\toprule',
          '& & & \\multicolumn{3}{c}{simulated (plus / minus / alt.)} & \\multicolumn{3}{c}{real (plus / alt.)} \\\\',
          'model & domain & $N$ & $r^*$ & $\\Rk{2N}$ at $N-1$ & at $N-2$ & $r^*$ & $\\Rk{2N}$ at $N-1$ & at $N-2$ \\\\', '\\midrule']
    for key, c in out['calibrated'].items():
        m, d = key.split('/'); s, r = c['sim'], c['real']
        L.append(' & '.join([MN[m], d, str(c['N']), rs(s['r_star'], s['r_star_is_lowest_tested']), tri(s['at_N_minus_1']), tri(s['at_N_minus_2']),
                             rs(r['r_star'], r['r_star_is_lowest_tested']), duo(r['at_N_minus_1']), duo(r['at_N_minus_2'])]) + ' \\\\')
        if key == 't5/compass8': L.append('\\midrule')
    # (c) round 22 B70: the calibrated simulation with three amplitude spectra (1/k: panel (b); flat; measured, Table amp-profile)
    L += ['\\bottomrule', '\\end{tabular}', '\\\\[6pt]', '\\textbf{(c) Calibrated, with three amplitude spectra $a_k$: $1/k$ (as in (b)), flat, and measured on the clean training codes; one-way plus $\\Rk{2N}$}\\\\[2pt]',
          '\\begin{tabular}{llr@{\\hspace{8pt}}rl@{\\hspace{8pt}}rl@{\\hspace{8pt}}rl@{\\hspace{8pt}}rl}', '\\toprule',
          '& & & \\multicolumn{2}{c}{real} & \\multicolumn{2}{c}{simulated, $1/k$} & \\multicolumn{2}{c}{simulated, flat} & \\multicolumn{2}{c}{simulated, measured} \\\\',
          'model & domain & $N$' + ' & $r^*$ & at $N-1$ / $N-2$' * 4 + ' \\\\', '\\midrule']
    pl = lambda a: '--' if a is None else pnum(a['plus'])
    for key in out['calibrated']:
        m, d = key.split('/'); r = out['calibrated'][key]['real']; row = [MN[m], d, str(out['calibrated'][key]['N']), rs(r['r_star'], r['r_star_is_lowest_tested']), pl(r['at_N_minus_1']) + ' / ' + pl(r['at_N_minus_2'])]
        for sp in SPECTRA:
            s = out[CALKEY[sp]][key]['sim']; row += [rs(s['r_star'], s['r_star_is_lowest_tested']), pl(s['at_N_minus_1']) + ' / ' + pl(s['at_N_minus_2'])]
        L.append(' & '.join(row) + ' \\\\')
        if key == 't5/compass8': L.append('\\midrule')
    n = len(out['calibrated'])
    L += ['\\midrule', '\\multicolumn{5}{l}{cells whose simulated $r^*$ equals the real $r^*$} & ' + ' & '.join(f"\\multicolumn{{2}}{{l}}{{{out['r_star_match'][sp]} of {n}}}" for sp in SPECTRA) + ' \\\\']
    L += ['\\bottomrule', '\\end{tabular}}', '\\end{table}']
    (PAPER / 'generated/tables/theory_sim.tex').write_text('\n'.join(L) + '\n')
    # figure: per N, R_2N at rank N-1 (smaller one-way path) and r* - (N-1) against the level index, one line per factor
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 9, 'pdf.fonttype': 42})
    COL = dict(zip('abcdefg', ('#000000', '#E69F00', '#56B4E9', '#009E73', '#F0E442', '#0072B2', '#D55E00')))
    MK = dict(zip('abcdefg', 'osD^v<>'))
    fig = plt.figure(figsize=(6.75, 9.0), layout='constrained')         # drawn at the text width (6.75 in): fonts stay at >= 8 pt
    top, bot, b3 = fig.subfigures(3, 1, height_ratios=[4.5, 2.5, 2.0])
    axs = top.subplots(2, 2, sharex=True)
    for i, N in enumerate((7, 12)):
        lv = out['results'][f'N={N}']['levels']
        for fac, levels in LEVELS.items():
            ys = [min(lv[f'{fac}={l:g}']['at_N_minus_1']['plus'], lv[f'{fac}={l:g}']['at_N_minus_1']['minus']) for l in levels]
            rs = [lv[f'{fac}={l:g}']['r_star'] for l in levels]
            axs[i, 0].plot(range(3), ys, color=COL[fac], marker=MK[fac], ms=4, lw=1.2, label=FNAME[fac])
            axs[i, 1].plot(range(3), [np.nan if r is None else r - (N - 1) for r in rs], color=COL[fac], marker=MK[fac], ms=4, lw=1.2)
        c = lv['combo']; axs[i, 0].axhline(min(c['at_N_minus_1']['plus'], c['at_N_minus_1']['minus']), color='grey', ls=':', lw=1)
        if c['r_star'] is not None: axs[i, 1].axhline(c['r_star'] - (N - 1), color='grey', ls=':', lw=1)
        axs[i, 0].set_ylabel(f'$N = {N}$: one-way $R_{{2N}}$\nat rank $N-1$ (min)'); axs[i, 1].set_ylabel('$r^* - (N-1)$')
        axs[i, 0].set_ylim(-.03, 1.03)
    for ax in axs[1]: ax.set_xticks(range(3)); ax.set_xticklabels(['none', 'middle', 'high']); ax.set_xlabel('factor level')
    axs[0, 0].set_title('accuracy of the rank-$(N-1)$ fit'); axs[0, 1].set_title('smallest composing rank')
    h, l = axs[0, 0].get_legend_handles_labels(); h.append(plt.Line2D([], [], color='grey', ls=':')); l.append('all factors at moderate levels')
    top.legend(h, l, loc='outside lower center', ncol=3, fontsize=8, frameon=False)
    # round 20 B63: calibrated simulation against the real S-RRR, plus chains, at ranks N-1 and N-2
    ax = bot.subplots(); cal = out['calibrated']; keys = list(cal); xs = np.arange(len(keys))
    SH = {'bart': 'BART', 't5': 'T5G', 'gemma': 'G2', 'gemma3_12b': 'G3', 'mistral_small': 'Mis.*'}; DA = {'weekday': 'wd', 'month': 'mo', 'hour': 'hr', 'compass8': 'c8'}
    for off, (lab, col) in enumerate(((1, '#0072B2'), (2, '#D55E00'))):
        sim = [cal[k]['sim'][f'at_N_minus_{lab}']['plus'] for k in keys]; real = [(cal[k]['real'][f'at_N_minus_{lab}'] or {}).get('plus', np.nan) for k in keys]
        ax.plot(xs + (off - .5) * .3, sim, ls='none', marker='o', mfc='white', mec=col, ms=6, label=f'simulated, rank $N-{lab}$')
        ax.plot(xs + (off - .5) * .3, real, ls='none', marker='x', color=col, ms=6, mew=1.5, label=f'real S-RRR, rank $N-{lab}$')
    ax.axvline(7.5, color='grey', lw=.6); ax.set_xticks(xs); ax.set_xticklabels([f"{SH[k.split('/')[0]]} {DA[k.split('/')[1]]}" for k in keys], fontsize=8, rotation=40, ha='right', rotation_mode='anchor')
    ax.set_ylim(-.05, 1.05); ax.set_ylabel('one-way plus $R_{2N}$'); ax.set_title('calibrated to each measured code (G2/G3: Gemma 2/3; Mis.*: Mistral, prompts without control tokens;\nwd weekday, mo month, hr hour, c8 compass8)', fontsize=8)
    ax.legend(fontsize=8, ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.38), frameon=False)
    # round 22 B70: r* of the calibrated simulation under the three amplitude spectra against the real r*, as r* - (N-1)
    ax3 = b3.subplots(); SPC = {'1/k': ('#0072B2', 'o'), 'flat': ('#E69F00', 's'), 'measured': ('#009E73', 'D')}
    rr = [cal[k]['real']['r_star'] for k in keys]
    ax3.plot(xs, [np.nan if r is None else r - (cal[k]['N'] - 1) for r, k in zip(rr, keys)], ls='none', marker='x', color='black', ms=7, mew=1.5, label='real S-RRR')
    for j, sp in enumerate(SPECTRA):
        v = [out[CALKEY[sp]][k]['sim']['r_star'] for k in keys]
        ax3.plot(xs + (j - 1) * .22, [np.nan if r is None else r - (cal[k]['N'] - 1) for r, k in zip(v, keys)], ls='none', marker=SPC[sp][1], mfc='white', mec=SPC[sp][0], ms=5, mew=1.2,
                 label=f"simulated, {sp} spectrum ({out['r_star_match'][sp]} of {len(keys)} equal)")
    ax3.axvline(7.5, color='grey', lw=.6); ax3.axhline(0, color='grey', lw=.6, ls=':'); ax3.set_xticks(xs); ax3.set_xticklabels([])
    ax3.set_ylabel('$r^* - (N-1)$'); ax3.set_title('smallest composing rank, calibrated, three amplitude spectra (cells as above)', fontsize=8)
    ax3.legend(fontsize=8, ncol=2, loc='upper center', bbox_to_anchor=(0.5, -0.08), frameon=False)
    (PAPER / 'generated/figs').mkdir(parents=True, exist_ok=True)
    fig.savefig(PAPER / 'generated/figs/theory_sim.pdf', bbox_inches='tight')
    if os.environ.get('PREVIEW_DIR'): fig.savefig(Path(os.environ['PREVIEW_DIR']) / 'theory_sim.png', bbox_inches='tight', dpi=100)   # review copy outside paper/
    plt.close(fig)
    for mf, key in ((PAPER / 'generated/tables/manifest.json', 'theory_sim'),):   # tables manifest only (figs/manifest.json lists figs/make_*.py)
        man = json.loads(mf.read_text()) if mf.exists() else {}
        man[key] = dict(script='paper/scripts/theory_sim.py', outputs=['paper/generated/tables/theory_sim.tex', 'paper/generated/figs/theory_sim.pdf', 'paper/generated/theory_sim.json'], inputs={f: sha(f) for f in (CS, AP, RK10, P15, P9)})
        mf.write_text(json.dumps(man, indent=1))


if __name__ == '__main__':
    main()
