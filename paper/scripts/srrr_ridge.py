"""Round 25 B85 (LEAD_ROUND25 section 4; descriptive, CPU, cached clean codes only, nothing decoded): the ridge of the real slot fits
(S-RRR) at ranks N-1 and N-2, for the sixteen combinations run in the model's own prompt format (the combinations of Figure 3 and of
latent_replay.py, without the fifteenth round's Mistral-Small units, whose prompts lack the control tokens).

Fits: the very operators that were decoded - encoder-decoder: the tenth round's RK-slot fits (composability_mechanisms_v9/local/
rk_<bb>_<d>.pt, lib10.fit_srrr_X on the slot codes of the train worlds); decoder-only: do_prep's fits (local/do_<m>_<d>_srrr.pt,
fit_srrr_X on the train latents local/do_<m>_<d>_train.pt). fit_srrr_X is the same function in every library used (checked here by
source text): per rank and direction it picks a relative ridge rel from {1e-4, 1e-3, 1e-2, 1e-1} on an inner split of the train worlds and
refits on all of them with fit.solve, whose absolute ridge is lambda = rel * tr(C) / dim, C the covariance of the centred train slot
codes (all worlds and states pooled; the same C for plus and minus).
Chosen lambda: rel is read from the stored fit when it is stored; otherwise it is re-selected by fit_srrr_X on the same train codes
(original rule, inner seed and split). Either way the fit is recomputed with fit.solve at that rel on the same train codes and its linear
part compared with the stored one (relative Frobenius difference, reported).
Planes: each train world's DFT of its world-centred codes (as rk_fit.plane_changes), k = 1..floor(N/2), d_k = 2 (1 for the Nyquist
plane of an even N). v_k = input variance of plane k per dimension = mean over worlds and states of ||component_k||^2 / d_k (on an ideal
code a_k^2 / d_k); e_k = one-step change energy per dimension = mean ||(component_k at x+1) - (component_k at x)||^2 / d_k
(= 4 sin^2(pi k / N) v_k on an ideal code, the e_k of Proposition 2).
Reported per combination, rank r in {N-1, N-2} and direction:
- rel, lambda, lambda / v_1, and lambda / v_1^C, where v_1^C is the variance of C itself in the plane of the fundamental (mean over worlds
  of the plane's two directions; it adds the spread between worlds);
- the ridge ordering of Appendix D (implementation): plane k is ranked by g_k = e_k v_k / (v_k + lambda); 'fundamental first' if g_1 is the
  smallest (the plane given up first); the same with e_k alone (lambda -> 0); lambda_crit / v_1, the smallest lambda at which some other
  plane would drop below the fundamental;
- the shrinkage s_k = v_k / (v_k + lambda) of the planes the ordering retains at rank r (at least one dimension kept: the lowest
  N - 1 - r entries of the list with plane k entered d_k times are dropped), and its minimum;
- for comparison, the plane the real fit gives up: rho_k = ||P_U Y_k||^2 / ||Y_k||^2 (rk_fit.rho), U the row space of the fit's linear part,
  Y_k the one-step change of plane k on the train codes; 'fit drops' is the plane with the smallest rho_k.
Parts (separate processes: the libraries share module names): --part encdec | do | table. Outputs generated/srrr_ridge_encdec.json,
generated/srrr_ridge_do.json (intermediate), generated/srrr_ridge.json and generated/tables/srrr_ridge.tex (tab:srrr-ridge): one row per
combination (the chosen rel is the same at ranks N-1 and N-2 in every combination, asserted), footnotesize, 230.1 pt of the 234.88 pt column
(measured with the paper preamble); not \\input in the sections (the lead places it)."""
import argparse
import math
import re
import subprocess
import sys
import numpy as np
from common import *

MAIN = Path(subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True,
                           check=True).stdout.strip()).parent
V10 = 'experiments/composability_mechanisms_v9'
ENC = [(bb, d) for bb in ('bart', 't5') for d in ('weekday', 'month', 'hour', 'compass8')]
DO = [('v9', 'composability_mechanisms_v8', 'gemma', 'weekday'), ('v15', 'composability_mechanisms_v14', 'gemma', 'month'),
      ('v15', 'composability_mechanisms_v14', 'gemma3_12b', 'weekday'), ('v15', 'composability_mechanisms_v14', 'gemma3_12b', 'month'),
      ('v16', 'composability_mechanisms_v15', 'mistral_small', 'weekday'), ('v16', 'composability_mechanisms_v15', 'mistral_small', 'month'),
      ('v16', 'composability_mechanisms_v15', 'qwen3_32b', 'weekday'), ('v16', 'composability_mechanisms_v15', 'qwen3_32b', 'month')]
NAME = {'bart': 'BART-base', 't5': 'T5Gemma', 'gemma': 'Gemma 2 2B', 'gemma3_12b': 'Gemma 3 12B', 'mistral_small': 'Mistral-Small 24B', 'qwen3_32b': 'Qwen3 32B'}
SHORT = {'bart': 'BART', 't5': 'T5Gemma', 'gemma': 'Gemma 2', 'gemma3_12b': 'Gemma 3', 'mistral_small': 'Mistral', 'qwen3_32b': 'Qwen3'}
DSHORT = {'weekday': 'wd', 'month': 'mo', 'hour': 'hour', 'compass8': 'comp.'}
OUT_E, OUT_D = 'paper/generated/srrr_ridge_encdec.json', 'paper/generated/srrr_ridge_do.json'
LIBS = ['experiments/composability_mechanisms_v9/lib10.py', 'experiments/composability_mechanisms_v8/lib9.py',
        'experiments/composability_mechanisms_v14/lib11.py', 'experiments/composability_mechanisms_v15/lib11.py']


def same_fit_function():
    src = []
    for f in LIBS:
        t = (MAIN / f).read_text(); m = re.search(r'^def fit_srrr_X\(.*?^    return final, info$', t, re.S | re.M); assert m, f; src.append(m.group(0))
        assert (MAIN / f).read_bytes() == (REPO / f).read_bytes(), f'{f} differs from the main checkout'
    assert all(s == src[0] for s in src), 'fit_srrr_X differs between the libraries'
    return {f: sha(f) for f in LIBS}


def planes(torch, Xw):
    """Xw (W, N, dim) float64 -> per plane k: component (W, N, dim), one-step change Y_k (W*N, dim), d_k, per-world basis (W, dim, d_k)."""
    W, N, dim = Xw.shape; Xc = Xw - Xw.mean(1, keepdim=True); x = torch.arange(N, dtype=torch.float64); out = {}
    for k in range(1, N // 2 + 1):
        c, s = torch.cos(2 * np.pi * k * x / N), torch.sin(2 * np.pi * k * x / N); f = 1. / N if 2 * k == N else 2. / N
        A = torch.einsum('x,wxd->wd', c, Xc) * f; B = torch.einsum('x,wxd->wd', s, Xc) * f
        comp = c[None, :, None] * A[:, None] + s[None, :, None] * B[:, None]
        dk = 1 if 2 * k == N else 2
        basis = torch.linalg.qr(torch.stack([A, B], -1)[..., :dk])[0]                          # (W, dim, d_k) orthonormal per world
        out[k] = dict(comp=comp, Y=(torch.roll(comp, -1, 1) - comp).reshape(-1, dim), d=dk, basis=basis)
    return out


def analyse(torch, F, Xw, fits, nxt, N, refit):
    """fits: {(op, r): dict(left, right, bias[, relative_ridge])} as stored; refit(ranks) -> (final, info) by fit_srrr_X (re-selection)."""
    W, _, dim = Xw.shape; X = Xw.reshape(-1, dim); Xc = X - X.mean(0); n = X.shape[0]
    trd = float(Xc.square().sum() / n / dim)                                              # tr(C) / dim
    P = planes(torch, Xw); ks = sorted(P)
    v = {k: float(P[k]['comp'].square().sum(-1).mean() / P[k]['d']) for k in ks}
    e = {k: float(P[k]['Y'].square().sum(-1).mean() / P[k]['d']) for k in ks}
    v1C = float(np.mean([float((Xc @ P[1]['basis'][w]).square().sum() / n / P[1]['d']) for w in range(W)]))
    ranks = [N - 1, N - 2]; stored_rel = {key: fits[key].get('relative_ridge') for key in [(op, r) for op in nxt for r in ranks]}
    reselect = None
    if any(x is None for x in stored_rel.values()):
        final, info = refit(ranks); reselect = {f'{op}_{r}': final[op, r]['relative_ridge'] for op in nxt for r in ranks}
    out = dict(N=N, worlds=W, dim=dim, tr_C_per_dim=trd, v={str(k): v[k] for k in ks}, e={str(k): e[k] for k in ks}, d={str(k): P[k]['d'] for k in ks},
               v1_C=v1C, ranks={})
    # lambda_crit: smallest lambda at which some plane k != 1 has g_k <= g_1 (inf if none); at lambda = 0 the order is that of e_k
    crit = [0.0 if e[k] <= e[1] else (v[1] * v[k] * (e[k] - e[1]) / (e[1] * v[1] - e[k] * v[k]) if e[1] * v[1] > e[k] * v[k] else float('inf')) for k in ks if k != 1]
    lam_crit = min(crit) if crit else float('inf')
    for r in ranks:
        for op in nxt:
            rel = stored_rel[op, r] if stored_rel[op, r] is not None else reselect[f'{op}_{r}']
            st = F.sufficient(X, (Xw[:, nxt[op]] - Xw).reshape(-1, dim)); f = F.solve(st, rel, [r])[r]
            Ls, Lf = fits[op, r]['left'].double() @ fits[op, r]['right'].double(), f['left'].double() @ f['right'].double()
            diff = float((Ls - Lf).norm() / Ls.norm()); lam = rel * trd; assert abs(f['ridge'] - lam) <= 1e-9 * max(1.0, lam), (f['ridge'], lam)
            g = {k: e[k] * v[k] / (v[k] + lam) for k in ks}; s = {k: v[k] / (v[k] + lam) for k in ks}
            lst = sorted([(g[k], k) for k in ks for _ in range(P[k]['d'])]); drop = N - 1 - r
            kept = sorted({k for _, k in lst[drop:]}) if len(lst) == N - 1 else None
            Q, _ = torch.linalg.qr(fits[op, r]['right'].double().T)
            rho = {k: float((P[k]['Y'] @ Q).square().sum() / P[k]['Y'].square().sum()) for k in ks}
            out['ranks'][f'{op}/{r}'] = dict(
                rank=r, offset=r - (N - 1), op=op, relative_ridge=rel, rel_source='stored' if stored_rel[op, r] is not None else 'reselected',
                lam=lam, lam_over_v1=lam / v[1], lam_over_v1_C=lam / v1C, lam_crit_over_v1=lam_crit / v[1],
                g={str(k): g[k] for k in ks}, shrink={str(k): s[k] for k in ks},
                fundamental_first_ridge=min(ks, key=lambda k: g[k]) == 1 and all(g[k] > g[1] for k in ks if k != 1),
                fundamental_first_e=all(e[k] > e[1] for k in ks if k != 1), first_ridge=min(ks, key=lambda k: g[k]), first_e=min(ks, key=lambda k: e[k]),
                kept=kept, shrink_min_kept=min(s[k] for k in kept) if kept else None, rho={str(k): rho[k] for k in ks},
                fit_drops=min(ks, key=lambda k: rho[k]), refit_rel_frob_diff=diff)
            assert diff < 1e-4, (op, r, rel, diff)
    if reselect is not None: out['reselected'] = reselect
    return out


def part_encdec():
    sys.path.insert(0, str(MAIN / V10)); import torch; import lib10 as L; S = L.S; F = L._F(); res, inputs = {}, same_fit_function()
    for bb, d in ENC:
        N = len(S.states(d)); fit = MAIN / V10 / f'local/rk_{bb}_{d}.pt'; R = L.load(fit)
        Xw = L.slot_matrix(bb, d, 'train').double(); nxt = {op: L.next_idx(d, op) for op in ('plus', 'minus')}
        c = analyse(torch, F, Xw, R['slot'], nxt, N, lambda ranks: L.fit_srrr_X(Xw, nxt, ranks))
        info = R.get('slot_info') or {}
        for key, x in c['ranks'].items():                                                  # the stored selection record of rk_fit, where present
            k2 = f"{x['op']}_{x['rank']}"
            if k2 in info: assert abs(info[k2] - x['relative_ridge']) < 1e-15, (bb, d, key, info[k2], x['relative_ridge'])
        res[f'{bb}/{d}'] = dict(kind='encoder-decoder', model=bb, domain=d, fit_file=str(fit.relative_to(MAIN)), codes=f"lib10.slot_matrix('{bb}', '{d}', 'train')", **c)
        inputs[str(fit.relative_to(MAIN))] = sha(MAIN / fit.relative_to(MAIN)); summary(f'{bb}/{d}', c)
    (REPO / OUT_E).write_text(json.dumps(dict(cells=res, inputs=inputs), indent=1))


def part_do():
    E = MAIN / 'experiments/composability_mechanisms_v15'; sys.path.insert(0, str(E)); import torch; import lib9 as L; import lib11; S = L.S; F = lib11._F()
    res, inputs = {}, same_fit_function()
    for rnd, dr, m, d in DO:
        D = MAIN / 'experiments' / dr; N = len(S.states(d)); ft, fs = D / f'local/do_{m}_{d}_train.pt', D / f'local/do_{m}_{d}_srrr.pt'
        Xw = L.load(ft)['latents'].double(); Fz = L.load(fs); nxt = {op: L.next_idx(d, op) for op in ('plus', 'minus')}
        c = analyse(torch, F, Xw, Fz['fits'], nxt, N, lambda ranks: L.fit_srrr_X(Xw, nxt, ranks))
        res[f'{rnd}/{m}/{d}'] = dict(kind='decoder-only', round=rnd, model=m, domain=d, fit_file=str(fs.relative_to(MAIN)), codes=str(ft.relative_to(MAIN)), **c)
        for f in (ft, fs): inputs[str(f.relative_to(MAIN))] = sha(MAIN / f.relative_to(MAIN))
        summary(f'{rnd}/{m}/{d}', c)
    (REPO / OUT_D).write_text(json.dumps(dict(cells=res, inputs=inputs), indent=1))


def summary(key, c):
    for k, x in c['ranks'].items():
        print(key, k, 'rel', x['relative_ridge'], x['rel_source'], 'lam/v1 %.3g' % x['lam_over_v1'], 'lam/v1C %.3g' % x['lam_over_v1_C'],
              'crit %.3g' % x['lam_crit_over_v1'], 'first ridge/e', x['first_ridge'], x['first_e'], 'min s %s' % (None if x['shrink_min_kept'] is None else round(x['shrink_min_kept'], 4)),
              'fit drops', x['fit_drops'], 'rho', {kk: round(vv, 3) for kk, vv in x['rho'].items()}, 'diff %.1e' % x['refit_rel_frob_diff'], flush=True)


def sci(x):
    if x == float('inf'): return '$\\infty$'
    m, ex = f'{x:.1e}'.split('e'); return f'${m}\\cdot 10^{{{int(ex)}}}$'


def part_table():
    A, B = read(OUT_E), read(OUT_D); cells = {**A['cells'], **B['cells']}; assert len(cells) == 16, len(cells)
    rows, agg = [], dict(cells=16, fits=0, fundamental_first_ridge=0, fundamental_first_e=0, first_changes=0, stored=0, reselected=0)
    for key, c in cells.items():
        for r in (c['N'] - 1, c['N'] - 2):
            xs = [c['ranks'][f'{op}/{r}'] for op in ('plus', 'minus')]
            for x in xs:
                agg['fits'] += 1; agg['fundamental_first_ridge'] += x['fundamental_first_ridge']; agg['fundamental_first_e'] += x['fundamental_first_e']
                agg['first_changes'] += x['first_ridge'] != x['first_e']; agg[x['rel_source']] += 1
            rows.append((key, c, r, xs))
    allx = [x for _, _, _, xs in rows for x in xs]
    agg |= dict(lam_over_v1_max=max(x['lam_over_v1'] for x in allx), lam_over_v1_min=min(x['lam_over_v1'] for x in allx),
                lam_over_v1_C_max=max(x['lam_over_v1_C'] for x in allx), lam_crit_over_v1_min=min(x['lam_crit_over_v1'] for x in allx),
                shrink_min=min(x['shrink_min_kept'] for x in allx if x['shrink_min_kept'] is not None),
                refit_rel_frob_diff_max=max(x['refit_rel_frob_diff'] for x in allx),
                fit_drops_fundamental_at_N_minus_2=sum(x['fit_drops'] == 1 for x in allx if x['offset'] == -1),
                fits_at_N_minus_2=sum(x['offset'] == -1 for x in allx), relative_ridges=sorted({x['relative_ridge'] for x in allx}))
    (REPO / 'paper/generated/srrr_ridge.json').write_text(json.dumps(dict(note=__doc__, summary=agg, cells=cells, inputs={**A['inputs'], **B['inputs']}), indent=1) + '\n')
    pm = lambda xs, f: f(xs[0]) if f(xs[0]) == f(xs[1]) else f'{f(xs[0])}/{f(xs[1])}'
    rexp = lambda x: f"${int(round(np.log10(x['relative_ridge'])))}$"
    L = ['% generated by paper/scripts/srrr_ridge.py; do not edit', '\\begin{table}[t]', '\\centering',
         '\\caption{Ridge of the real slot fits (S-RRR) at ranks $N-1$ and $N-2$ in the sixteen combinations run in their own prompt format '
         '(descriptive; training codes only, nothing decoded; $N=7$ for weekday, 8 for compass8, 12 otherwise). rel: $\\log_{10}$ of the relative ridge chosen on the inner split, '
         'the same at both ranks (plus/minus where they differ), $\\lambda=\\mathrm{rel}\\cdot\\operatorname{tr}C/\\dim$; $\\lambda/v_1$: largest over the four fits, '
         '$v_1$ the fundamental\'s input variance per dimension; $\\lambda^\\ast/v_1$: the ridge at which another plane would rank below the '
         'fundamental; 1st: the plane ranked last by $e_kv_k/(v_k+\\lambda)$ at both ranks (the same by $e_k$ alone); $\\gamma_{\\min}$: smallest (rounded down) '
         '$v_k/(v_k+\\lambda)$ of a retained plane; fit: the plane the fit of rank $N-2$ captures least.}\\label{tab:srrr-ridge}',
         '{\\footnotesize\\setlength{\\tabcolsep}{2.5pt}', '\\begin{tabular}{@{}llcccccc@{}}', '\\toprule',
         'model & dom & rel & $\\lambda/v_1$ & $\\lambda^\\ast/v_1$ & 1st & $\\gamma_{\\min}$ & fit \\\\', '\\midrule']
    for key, c in cells.items():
        N = c['N']; a = [c['ranks'][f'{op}/{N - 1}'] for op in ('plus', 'minus')]; b = [c['ranks'][f'{op}/{N - 2}'] for op in ('plus', 'minus')]; xs = a + b
        first = sorted({x['first_ridge'] for x in xs}); fe = sorted({x['first_e'] for x in xs})
        ftxt = '/'.join(map(str, first)) + ('' if first == fe else ' ($e_k$: ' + '/'.join(map(str, fe)) + ')')
        crit = min(x['lam_crit_over_v1'] for x in xs); assert pm(a, rexp) == pm(b, rexp), (key, pm(a, rexp), pm(b, rexp))
        L.append(' & '.join([SHORT[c['model']], DSHORT[c['domain']], pm(a, rexp), sci(max(x['lam_over_v1'] for x in xs)),
                             '$\\infty$' if crit == float('inf') else f'{crit:.2f}', ftxt, f"{math.floor(min(x['shrink_min_kept'] for x in xs) * 1e4) / 1e4:.4f}",
                             pm(b, lambda x: str(x['fit_drops']))]) + ' \\\\')
        if key == 't5/compass8': L.append('\\midrule')
    L += ['\\bottomrule', '\\end{tabular}}', '\\end{table}']
    (PAPER / 'generated/tables/srrr_ridge.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['srrr_ridge'] = dict(script='paper/scripts/srrr_ridge.py', outputs=['paper/generated/tables/srrr_ridge.tex', 'paper/generated/srrr_ridge.json'],
                             inputs={OUT_E: sha(OUT_E), OUT_D: sha(OUT_D)}); m.write_text(json.dumps(man, indent=1))
    print('srrr_ridge', json.dumps(agg), flush=True)


if __name__ == '__main__':
    require_slurm(); a = argparse.ArgumentParser(); a.add_argument('--part', required=True, choices=('encdec', 'do', 'table')); args = a.parse_args()
    {'encdec': part_encdec, 'do': part_do, 'table': part_table}[args.part]()
