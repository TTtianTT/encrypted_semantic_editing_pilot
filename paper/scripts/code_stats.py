"""Round 20 B63 (LEAD_ROUND20 section 4; descriptive, CPU, reads existing caches only): the slot codes measured on the factors of
theory_sim.py, per (backbone, domain), on the cached clean slot codes of the training worlds.

Cells: BART-base and T5Gemma 2B-2B x weekday, month, hour, compass8 (lib5.slot_matrix(bb, d, 'train'), the fifth round's train caches;
states in natural order); decoder-only cells with cached training latents at the chosen layer: Gemma 2 2B weekday (ninth round,
composability_mechanisms_v8/local/do_gemma_weekday_train.pt), Gemma 2 2B month, Gemma 3 12B weekday and month, Mistral-Small 24B
weekday and month (fifteenth round, composability_mechanisms_v14/local/do_<model>_<d>_train.pt; Mistral's prompts lacked its control
tokens, v15 deviation 4).

Notation: c_w(x) the code of world w in state x (W worlds, N states, dimension p); m_w = mean_x c_w(x); cbar(x) = mean_w c_w(x) (the
global code); chord = mean_x ||cbar(x+1) - cbar(x)||. Global planes: F_k = sum_x (cbar(x) - mean_x cbar) e^{-2 pi i k x / N},
k = 1..floor(N/2); plane k = span(Re F_k, Im F_k) orthonormalised within itself (Q_k); S = span of all planes (dimension N - 1,
orthonormalised jointly). World DFT: F_{w,k} = sum_x (c_w(x) - m_w) e^{-2 pi i k x / N}. Each measurement and the factor of
theory_sim.py it calibrates (theory_sim generates exactly this quantity at its level s):
 (a) plane cosine: the root mean square of the cross entries Q_j^T Q_k over all pairs j < k (theory_sim sets every such entry to c);
     also the largest principal-angle cosine over pairs (the quantity of plane_angles.py; theory_sim's code at level c has 2c).
 (b) phase: phi_{w,k} = arg(conj(F_k) . F_{w,k}); per plane with a sine (k < N/2) the circular standard deviation over worlds,
     sqrt(-2 ln |mean_w e^{i phi}|); level = median over planes (theory_sim: phases ~ N(0, s^2)).
 (c) amplitude: A_{w,k} = |conj(F_k) . F_{w,k}| / ||F_k||; per plane the coefficient of variation over worlds (std / mean);
     level = median over planes (theory_sim: a_k (1 + eps), eps ~ N(0, s^2)).
 (d) offset inside S: ||P_S (m_w - mean_w m_w)|| / chord; median (level) and 90th percentile over worlds (theory_sim: expected norm s).
 (e) offset outside S: the same with I - P_S.
 (f) orientation: principal angles (radians) between the world plane span(Re F_{w,k}, Im F_{w,k}) and the global plane k; per plane the
     root mean square over worlds and angles; level = median over planes (theory_sim: each basis vector turned by an angle ~ N(0, s^2)).
 (g) residual of the harmonic fit: ||(I - P_S)(c_w(x) - m_w)|| / chord, the part of the world's centred code no combination of the
     global planes fits; level = median over (world, state) (theory_sim: noise of expected norm s per (world, state)).
The measurements are not independent (noise in c_w also moves (b), (c), (e), (f)); each is the quantity the simulation's factor sets.
Writes generated/code_stats.json and generated/tables/code_stats.tex (\\label{tab:code-stats}); records the inputs in
generated/tables/manifest.json."""
import subprocess
import sys
import numpy as np
from common import *

MAIN = Path(subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True,
                           check=True).stdout.strip()).parent
LIB5 = 'experiments/composability_mechanisms_v4/lib5.py'
ENC = [(bb, d) for bb in ('bart', 't5') for d in ('weekday', 'month', 'hour', 'compass8')]
DO = [('gemma', 'weekday', 'experiments/composability_mechanisms_v8/local/do_gemma_weekday_train.pt'),
      ('gemma', 'month', 'experiments/composability_mechanisms_v14/local/do_gemma_month_train.pt'),
      ('gemma3_12b', 'weekday', 'experiments/composability_mechanisms_v14/local/do_gemma3_12b_weekday_train.pt'),
      ('gemma3_12b', 'month', 'experiments/composability_mechanisms_v14/local/do_gemma3_12b_month_train.pt'),
      ('mistral_small', 'weekday', 'experiments/composability_mechanisms_v14/local/do_mistral_small_weekday_train.pt'),
      ('mistral_small', 'month', 'experiments/composability_mechanisms_v14/local/do_mistral_small_month_train.pt')]
NAME = {'bart': 'BART-base', 't5': 'T5Gemma', 'gemma': 'Gemma 2 2B', 'gemma3_12b': 'Gemma 3 12B', 'mistral_small': 'Mistral-Small 24B$^\\dagger$'}


def orth(V):
    q, r = np.linalg.qr(V); keep = np.abs(np.diag(r)) > 1e-9 * max(1.0, np.abs(r).max()); return q[:, keep]


def measure(C):
    """C: (W, N, p) float64 codes, states in natural order -> dict of the seven measurements (and their parts)."""
    W, N, p = C.shape; x = np.arange(N)
    cbar = C.mean(0); chord = float(np.mean(np.linalg.norm(np.roll(cbar, -1, 0) - cbar, axis=1)))
    ks = list(range(1, N // 2 + 1)); E = {k: np.exp(-2j * np.pi * k * x / N) for k in ks}
    cc = cbar - cbar.mean(0); F = {k: E[k] @ cc for k in ks}
    Q = {k: orth(np.stack([F[k].real, F[k].imag], 1)) for k in ks}
    S = orth(np.concatenate([Q[k] for k in ks], 1)); assert S.shape[1] == N - 1, (S.shape, N)
    # (a)
    cross = np.concatenate([(Q[j].T @ Q[k]).ravel() for i, j in enumerate(ks) for k in ks[i + 1:]])
    pmax = max(float(np.linalg.svd(Q[j].T @ Q[k], compute_uv=False).max()) for i, j in enumerate(ks) for k in ks[i + 1:])
    a = float(np.sqrt(np.mean(cross ** 2)))
    # world DFT
    m = C.mean(1); Cc = C - m[:, None]; Fw = {k: np.einsum('x,wxp->wp', E[k], Cc) for k in ks}
    phase, amp, orient = {}, {}, {}
    for k in ks:
        ip = Fw[k] @ np.conj(F[k]); A = np.abs(ip) / np.linalg.norm(F[k]); amp[k] = float(A.std() / A.mean())
        if Q[k].shape[1] == 2:
            R = np.abs(np.mean(np.exp(1j * np.angle(ip)))); phase[k] = float(np.sqrt(-2 * np.log(max(R, 1e-300))))
        ang = []
        for w in range(W):
            Qw = orth(np.stack([Fw[k][w].real, Fw[k][w].imag], 1)[:, :Q[k].shape[1]] if Q[k].shape[1] == 1 else np.stack([Fw[k][w].real, Fw[k][w].imag], 1))
            sv = np.clip(np.linalg.svd(Qw.T @ Q[k], compute_uv=False), -1, 1); ang += list(np.arccos(sv))
            ang += [np.pi / 2] * (min(Qw.shape[1], Q[k].shape[1]) - len(sv))
        orient[k] = float(np.sqrt(np.mean(np.square(ang))))
    off = m - m.mean(0); inS = np.linalg.norm(off @ S, axis=1) / chord; outS = np.linalg.norm(off - (off @ S) @ S.T, axis=1) / chord
    res = np.linalg.norm(Cc - (Cc @ S) @ S.T, axis=2).ravel() / chord
    med = lambda v: float(np.median(list(v)))
    return dict(worlds=W, N=N, dim=p, chord=chord,
                a=dict(level=a, max_principal_cos=pmax), b=dict(level=med(phase.values()), per_plane={str(k): v for k, v in phase.items()}),
                c=dict(level=med(amp.values()), per_plane={str(k): v for k, v in amp.items()}),
                d=dict(level=float(np.median(inS)), p90=float(np.percentile(inS, 90))), e=dict(level=float(np.median(outS)), p90=float(np.percentile(outS, 90))),
                f=dict(level=med(orient.values()), per_plane={str(k): v for k, v in orient.items()}), g=dict(level=float(np.median(res)), p90=float(np.percentile(res, 90))))


def main():
    require_slurm()
    sys.path.insert(0, str(MAIN / 'experiments/composability_mechanisms_v4'))
    import torch
    import lib5
    assert (MAIN / LIB5).read_bytes() == (REPO / LIB5).read_bytes(), 'lib5 in this checkout differs from the main checkout'
    cells, inputs = {}, {LIB5: sha(LIB5)}
    for bb, d in ENC:
        C = lib5.slot_matrix(bb, d, 'train').numpy(); cells[f'{bb}/{d}'] = dict(kind='encoder-decoder', source=f"lib5.slot_matrix('{bb}', '{d}', 'train')", **measure(C))
        print(bb, d, {k: round(v['level'], 3) for k, v in cells[f'{bb}/{d}'].items() if isinstance(v, dict) and 'level' in v}, flush=True)
    for mdl, d, f in DO:
        z = torch.load(MAIN / f, map_location='cpu', weights_only=False); C = z['latents'].double().numpy()
        cells[f'{mdl}/{d}'] = dict(kind='decoder-only', source=f, layer=z.get('layer'), file_sha256=sha(MAIN / f), **measure(C))
        print(mdl, d, {k: round(v['level'], 3) for k, v in cells[f'{mdl}/{d}'].items() if isinstance(v, dict) and 'level' in v}, flush=True)
    out = dict(note=__doc__, cells=cells)
    (PAPER / 'generated/code_stats.json').write_text(json.dumps(out, indent=1) + '\n')
    L = ['% generated by paper/scripts/code_stats.py; do not edit', '\\begin{table}[H]', '\\centering',
         '\\caption{The clean slot codes of the training worlds measured on the factors of the simulation (Table~\\ref{tab:theory-sim}), per model and '
         'domain. (a) root mean square cosine between basis vectors of different harmonic planes (in brackets the largest principal-angle cosine); '
         '(b) circular standard deviation of the planes\' phases across worlds (radians) and (c) coefficient of variation of their amplitudes, medians '
         'over planes; (d) and (e) offset of the world mean inside and outside the span $S$ of the planes, in chords, median and 90th percentile over '
         'worlds; (f) principal angle between a world\'s plane and the global plane (radians, root mean square over worlds, median over planes); '
         '(g) the part of a world\'s centred code outside $S$, in chords, median and 90th percentile. $^\\dagger$prompts without the model\'s control tokens.}'
         '\\label{tab:code-stats}', '{\\scriptsize\\setlength{\\tabcolsep}{3pt}', '\\begin{tabular}{llrrlrrllrl}', '\\toprule',
         'model & domain & $N$ & worlds & (a) cosine & (b) phase & (c) amplitude & (d) offset in $S$ & (e) offset outside & (f) orientation & (g) residual \\\\', '\\midrule']
    f2 = lambda v: f'{v:.2f}'
    for k, c in cells.items():
        mdl, d = k.split('/')
        L.append(' & '.join([NAME[mdl], d, str(c['N']), str(c['worlds']), f"{f2(c['a']['level'])} ({f2(c['a']['max_principal_cos'])})", f2(c['b']['level']), f2(c['c']['level']),
                             f"{f2(c['d']['level'])} / {f2(c['d']['p90'])}", f"{f2(c['e']['level'])} / {f2(c['e']['p90'])}", f2(c['f']['level']),
                             f"{f2(c['g']['level'])} / {f2(c['g']['p90'])}"]) + ' \\\\')
        if k == 't5/compass8': L.append('\\midrule')
    L += ['\\bottomrule', '\\end{tabular}}', '\\end{table}']
    (PAPER / 'generated/tables/code_stats.tex').write_text('\n'.join(L) + '\n')
    for mdl, d, f in DO: inputs[f] = cells[f'{mdl}/{d}']['file_sha256']
    mf = PAPER / 'generated/tables/manifest.json'; man = json.loads(mf.read_text()) if mf.exists() else {}
    man['code_stats'] = dict(script='paper/scripts/code_stats.py', outputs=['paper/generated/code_stats.json', 'paper/generated/tables/code_stats.tex'],
                             inputs={LIB5: inputs[LIB5]}, caches_main_checkout={f: inputs[f] for _, _, f in DO})
    mf.write_text(json.dumps(man, indent=1))


if __name__ == '__main__':
    main()
