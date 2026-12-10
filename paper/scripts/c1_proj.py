"""Round 24 B80 item 2 (LEAD_ROUND24 section 4; descriptive, CPU only, latent only): the fifteenth round's decoder-target slot editors
C1-slot (unit SL; composability_mechanisms_v14, results/train15/C1-slot_<bb>_<d>_s<seed>.json, seeds 65-67, BART-base and T5Gemma x
weekday and month) with their step-1 write projected onto S, the subspace of the sixteenth round's SS-P editor.

Write: C1-slot is lib11.SlotEditor, h_slot <- h_slot + w with w = b + U V h_slot. Projected: h_slot + P_S w, P_S = Q Q^T, Q the stored
S of the sixteenth round (composability_mechanisms_v15/local/ssp_S_<bb>_<d>.pt: top N-1 principal directions of the world-centred clean
slot codes of the training worlds), checked here against the same computation (lib16.subspace_S, reproduced inline on the identical
lib11.slot_matrix) by the largest entry of the projector difference.
Worlds: the confirm5 worlds of the round (lib15.SPLIT), each from its start state; one step, plus and minus. Readout in latent space
only (no decoding): the nearest clean code, i.e. the state whose clean slot code of the same world is nearest (Euclidean). A world
reads as the target (the gold next state), the source (the start state) or another state. Reported per (backbone, domain, seed, path)
and pooled, for the projected write and, as a reference, the unprojected write; with ||P_S w|| / ||w|| per world (median, and the
pooled ratio of norms), and ||P_S w|| and ||w|| over the distance between the clean codes of target and source (median). Writes generated/c1_proj.json and generated/tables/c1_proj.tex (\\label{tab:c1-proj})."""
import subprocess
import sys
from common import *

MAIN = Path(subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True,
                           check=True).stdout.strip()).parent
V15 = 'experiments/composability_mechanisms_v14'      # the fifteenth round
V16 = 'experiments/composability_mechanisms_v15'      # the sixteenth round (SS-P)


def main():
    require_slurm()
    sys.path.insert(0, str(MAIN / V15))
    import numpy as np
    import torch
    import lib15 as L
    for f in ('lib15.py', 'lib11.py'):
        assert (MAIN / V15 / f).read_bytes() == (REPO / V15 / f).read_bytes(), f
    assert (MAIN / V15 / 'lib11.py').read_bytes() == (MAIN / V16 / 'lib11.py').read_bytes(), 'lib11 differs between the rounds'
    torch.set_grad_enabled(False); rows = []; checks = {}
    for bb, d in L.CELLS:
        st = L.S.states(d); N = len(st)
        Q = torch.load(MAIN / V16 / f'local/ssp_S_{bb}_{d}.pt', map_location='cpu', weights_only=False)['Q'].double()
        X = L.slot_matrix(bb, d, 'train').double().cpu(); dim = X.shape[-1]
        Z = (X - X.mean(1, keepdim=True)).reshape(-1, dim); ev, V = torch.linalg.eigh(Z.T @ Z / Z.shape[0]); Q2 = V.flip(1)[:, :N - 1]
        checks[f'{bb}/{d}'] = float((Q @ Q.T - Q2 @ Q2.T).abs().max()); assert Q.shape == (dim, N - 1) and checks[f'{bb}/{d}'] < 1e-6, checks
        P = Q @ Q.T
        ws = L.worlds5(d, L.SPLIT); n = len(ws); start = [w['start_state'] for w in ws]
        Cw = L.slot_matrix(bb, d, L.SPLIT).double().cpu()                   # (W, N, dim), natural order
        ar = torch.arange(n); h0 = Cw[ar, torch.tensor(start)]                # clean slot code of each world's start state
        for s in L.SEEDS15:
            rec = read(f'{V15}/results/train15/C1-slot_{bb}_{d}_s{s}.json')
            c = torch.load(MAIN / V15 / rec['path'], map_location='cpu', weights_only=False)
            assert L.sha(MAIN / V15 / rec['path']) == rec['sha256']
            ed = L.slot_pair(dim, c['seed']).cpu(); ed.load_state_dict(c['editor']); ed.eval()
            for path in ('plus', 'minus'):
                e = ed[path]; w = (e.b + e.u(e.v(h0.float()))).double(); wp = w @ P
                tgt = torch.tensor([L.S.advance(d, x, path) for x in start]); src = torch.tensor(start)
                def read_as(v):
                    near = (v[:, None, :] - Cw).norm(dim=-1).argmin(-1)
                    t = (near == tgt).float().mean().item(); so = (near == src).float().mean().item()
                    return dict(target=t, source=so, other=1 - t - so)
                ratio = (wp.norm(dim=-1) / w.norm(dim=-1))
                step = (Cw[ar, tgt] - h0).norm(dim=-1); sr = wp.norm(dim=-1) / step; sr0 = w.norm(dim=-1) / step
                rows.append(dict(backbone=bb, domain=d, seed=s, path=path, admitted=rec['admitted'], worlds=n,
                                 projected=read_as(h0 + wp), unprojected=read_as(h0 + w),
                                 norm_ratio_median=float(ratio.median()), norm_ratio_pooled=float(wp.norm() / w.norm()),
                                 proj_over_step_median=float(sr.median()), write_over_step_median=float(sr0.median())))
                r = rows[-1]; print(bb, d, s, path, 'proj', {k: round(v, 3) for k, v in r['projected'].items()}, 'unproj',
                                    {k: round(v, 3) for k, v in r['unprojected'].items()}, 'ratio', round(r['norm_ratio_median'], 3), 'proj/step', round(r['proj_over_step_median'], 3), flush=True)
    def pool(sel, which):
        W = sum(r['worlds'] for r in sel)
        return {k: sum(r[which][k] * r['worlds'] for r in sel) / W for k in ('target', 'source', 'other')}
    by_cell = {}
    for bb, d in L.CELLS:
        sel = [r for r in rows if r['backbone'] == bb and r['domain'] == d]
        by_cell[f'{bb}/{d}'] = dict(projected=pool(sel, 'projected'), unprojected=pool(sel, 'unprojected'),
                                    norm_ratio_median=float(np.median([r['norm_ratio_median'] for r in sel])),
                                    norm_ratio_min=min(r['norm_ratio_median'] for r in sel), norm_ratio_max=max(r['norm_ratio_median'] for r in sel),
                                    proj_over_step_median=float(np.median([r['proj_over_step_median'] for r in sel])),
                                    write_over_step_median=float(np.median([r['write_over_step_median'] for r in sel])))
    summ = dict(projected=pool(rows, 'projected'), unprojected=pool(rows, 'unprojected'), by_cell=by_cell, S_projector_check=checks,
                editors=len(rows) // 2, units=len(rows))
    print('summary', json.dumps(summ), flush=True)
    (PAPER / 'generated/c1_proj.json').write_text(json.dumps(dict(note=__doc__, summary=summ, rows=rows), indent=1) + '\n')
    NB = {'bart': 'BART', 't5': 'T5Gemma'}; DN = {'weekday': 'wd', 'month': 'mo'}
    p = lambda x: f'{x:.2f}'
    L_ = ['% generated by paper/scripts/c1_proj.py; do not edit', '\\begin{table}[t]', '\\centering',
          '\\caption{The fifteenth round\'s decoder-target slot editors C1-slot (three seeds per cell) with the step-1 write $w$ projected onto '
          'the span $S$ of the SS-P editor, read in latent space by the nearest clean code (descriptive; one step from each confirmation '
          'world\'s start state, plus and minus pooled). Share of worlds read as the target (tgt), the source (src) or another state (oth); BART: BART-base, wd/mo: weekday/month, for the projected '
          'write and the write as trained; norm: the median of $\\lVert P_S w\\rVert / \\lVert w\\rVert$ over seeds and paths; step: the median of $\\lVert P_S w\\rVert$ over the distance between the clean codes of target and source.}\\label{tab:c1-proj}',
          '{\\footnotesize\\setlength{\\tabcolsep}{2pt}', '\\begin{tabular}{@{}llcccccccc@{}}', '\\toprule',
          '& & \\multicolumn{3}{c}{projected $P_S w$} & \\multicolumn{3}{c}{as trained $w$} & & \\\\',
          '\\cmidrule(lr){3-5}\\cmidrule(lr){6-8}',
          'model & dom & tgt & src & oth & tgt & src & oth & norm & step \\\\', '\\midrule']
    for bb, d in L.CELLS:
        c = by_cell[f'{bb}/{d}']; a, b = c['projected'], c['unprojected']
        L_.append(' & '.join([NB[bb], DN[d], p(a['target']), p(a['source']), p(a['other']), p(b['target']), p(b['source']), p(b['other']),
                              p(c['norm_ratio_median']), p(c['proj_over_step_median'])]) + ' \\\\')
    L_ += ['\\bottomrule', '\\end{tabular}}', '\\end{table}']
    (PAPER / 'generated/tables/c1_proj.tex').write_text('\n'.join(L_) + '\n')


if __name__ == '__main__':
    main()
