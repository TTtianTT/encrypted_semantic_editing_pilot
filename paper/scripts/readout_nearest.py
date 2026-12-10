"""Round 24 B80 item 1 (LEAD_ROUND24 section 4; descriptive, CPU only): the step-1 disagreement D of the fifth round's locked test
(L3: 66 decoder-trained (CE) and 82 state-supervised editor cells, one-way plus and minus) recomputed with a readout that does not use
the plane vote model: the nearest clean code, i.e. the state whose clean slot code of the same world is nearest (Euclidean) to the
edited slot code after step 1.

No step-1 edited slot vector was cached by the round. It is recomputed here without any model forward pass: the round's cached
clean confirm5 encodings (local/<bb>_<d>_confirm5_*_s<state>.pt, every token) of each world's start state, one application of the
cell's stored editor (the same files the round's chains loaded: lib5.existing_editors and the NEW_EDITORS of results/train_new_<bb>_L.json,
rebuilt on the CPU as the ModuleDict of backend.Editor that backend.editors builds on CUDA; only the hidden size is taken from the cache), the slot position of lib5.slots. This is the
first step of lib5.simulate_chain. Check that it is the vector the chain used: the locked vote model ('full' weights, lib5.vote_model)
applied to it must give the argmax_full that the post-lock chain recorded at step 1, world by world (agreement reported per cell).
D (as lcore.world_table / cell_summary): among worlds whose step-1 decode is parsable, the share whose readout differs from the decoded
state. D_vote is recomputed from the records (argmax_full) and must equal the locked L3 value; D_nearest uses the nearest clean code.
Writes generated/readout_nearest.json and generated/tables/readout_nearest.tex (\\label{tab:readout-nearest})."""
import subprocess
import sys
from common import *

MAIN = Path(subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True,
                           check=True).stdout.strip()).parent
V4 = 'experiments/composability_mechanisms_v4'
DHI, DLO = 0.5, 0.20          # the locked thresholds of L3 (flag: D >= 0.5; pass: D <= 0.20)


def side(D):
    return 'flag' if D >= DHI else 'pass' if D <= DLO else 'between'


def main():
    require_slurm()
    sys.path.insert(0, str(MAIN / V4))
    import numpy as np
    import torch
    import lib5
    for f in ('lib5.py', 'cells.py', 'results/predictions.json'):
        assert (MAIN / V4 / f).read_bytes() == (REPO / V4 / f).read_bytes(), f
    lib5.verify_protocol5(); lib5.source_path()
    from backend import Editor          # backend.editors() moves the pair to CUDA; the same ModuleDict is built here on the CPU
    L3 = read(f'{V4}/results/predictions.json')['L']['L3']['cells']
    paths = {}
    for bb in ('bart', 't5'):
        for e in lib5.existing_editors(bb): paths[bb, e['domain'], e['name']] = Path(e['path'])
        tr = read(f'{V4}/results/train_new_{bb}_L.json')
        for b_, unit, v, d, seeds, fam, kind, upd in lib5.NEW_EDITORS:
            if b_ != bb or unit != 'L': continue
            for s in seeds:
                st = tr[f'{v}/{d}/s{s}']
                if st['status'] == 'ok': paths[bb, d, f'{v}_s{s}'] = lib5.ROOT / st['path']
    rows = {}; torch.set_grad_enabled(False)
    for key in sorted(L3):
        _, bb, d, m, path = key.split('/'); loc = L3[key]
        ws = lib5.worlds5(d, lib5.CONFIRM); n = len(ws); st = lib5.S.states(d)
        C = {s: lib5.cache5(bb, d, lib5.CONFIRM, s) for s in st}
        start = [w['start_state'] for w in ws]
        h = torch.stack([C[s]['h'][i] for i, s in enumerate(start)]); msk = torch.stack([C[s]['m'][i] for i, s in enumerate(start)])
        c = lib5.load(paths[bb, d, m]); ed = torch.nn.ModuleDict({op: Editor(h.shape[-1]) for op in ('plus', 'minus')}).float(); ed.load_state_dict(c['editor']); ed = ed.eval()
        h1 = ed[path](h.to(next(ed.parameters()).dtype), msk)
        pos = lib5.slots(bb, d, lib5.CONFIRM); ar = torch.arange(n); v = h1[ar, pos].double()
        Cw = lib5.slot_matrix(bb, d, lib5.CONFIRM)                            # (W, N, dim), states in natural order
        model = lib5.vote_model(bb, d)
        vote = lib5.vote_scores(lib5.plane_dists(v, Cw, model['P']), model['lams']['full']).argmax(-1).tolist()
        near = (v[:, None, :] - Cw).norm(dim=-1).argmin(-1).tolist()
        recs = {r['world_id']: r for r in lib5.chain_records(bb, d, 'natural', m, f'{path}_from_start') if r['step'] == 1}
        assert len(recs) == n, (key, len(recs), n)
        same_vote, dv, dn = 0, [], []
        for i, w in enumerate(ws):
            r = recs[w['world_id']]; assert r['start'] == start[i]
            same_vote += vote[i] == r['argmax_full']
            if r['decoded_state'] is None: continue
            dv.append(r['argmax_full'] != r['decoded_state']); dn.append(near[i] != r['decoded_state'])
        Dv, Dn = float(np.mean(dv)), float(np.mean(dn))
        assert abs(Dv - loc['D']) < 1e-12 and len(dv) == loc['D_n'], (key, Dv, loc)
        rows[key] = dict(backbone=bb, domain=d, editor=m, path=path, family=loc['family'], R2N=loc['R2N'], D_n=len(dv), D_vote=Dv, D_nearest=Dn,
                         step1_vote_recomputed_agrees=same_vote / n, side_vote=side(Dv), side_nearest=side(Dn),
                         worlds_readouts_differ=int(sum(a != b for a, b in zip(vote, near))))
        print(key, rows[key]['family'], 'Dvote', round(Dv, 4), 'Dnear', round(Dn, 4), 'vote-recompute agreement', round(same_vote / n, 4), flush=True)
    fam = lambda f: [r for r in rows.values() if r['family'] == f]
    ce, ss = fam('CE'), fam('state')
    summ = dict(cells=len(rows), ce_cells=len(ce), state_cells=len(ss),
                ce_D_nearest_min=min(r['D_nearest'] for r in ce), ce_D_vote_min=min(r['D_vote'] for r in ce),
                state_D_nearest_max=max(r['D_nearest'] for r in ss), state_D_vote_max=max(r['D_vote'] for r in ss),
                separated_nearest=min(r['D_nearest'] for r in ce) > max(r['D_nearest'] for r in ss),
                cells_side_differs=sum(r['side_vote'] != r['side_nearest'] for r in rows.values()),
                cells_D_differs=sum(abs(r['D_vote'] - r['D_nearest']) > 1e-12 for r in rows.values()),
                min_step1_vote_recompute_agreement=min(r['step1_vote_recomputed_agrees'] for r in rows.values()),
                thresholds=dict(flag=DHI, passes=DLO))
    print('summary', json.dumps(summ), flush=True)
    (PAPER / 'generated/readout_nearest.json').write_text(json.dumps(dict(note=__doc__, summary=summ, cells=rows), indent=1) + '\n')
    f2 = lambda x: f'{x:.2f}'
    L = ['% generated by paper/scripts/readout_nearest.py; do not edit', '\\begin{table}[t]', '\\centering',
         '\\caption{Step-1 disagreement $D$ in the locked test of the fifth round with two readouts of the edited slot: the locked plane vote '
         'model and the nearest clean code of the same world (descriptive; no vote model). Decoder-trained (CE) and state-supervised cells, '
         'one-way plus and minus; smallest $D$ over the decoder-trained cells, largest over the state-supervised ones, and the cells whose $D$ '
         f'falls on another side of the locked thresholds ($D \\ge {DHI:.1f}$ flags, $D \\le {DLO:.2f}$ passes).}}\\label{{tab:readout-nearest}}',
         '{\\footnotesize\\setlength{\\tabcolsep}{3pt}', '\\begin{tabular}{@{}lccc@{}}', '\\toprule',
         'readout & CE min $D$ & state max $D$ & side changed \\\\', '\\midrule',
         f"vote model (locked) & {f2(summ['ce_D_vote_min'])} & {f2(summ['state_D_vote_max'])} & -- \\\\",
         f"nearest clean code & {f2(summ['ce_D_nearest_min'])} & {f2(summ['state_D_nearest_max'])} & {summ['cells_side_differs']}/{len(rows)} \\\\",
         '\\bottomrule', '\\end{tabular}}',
         f"\\par\\smallskip{{\\footnotesize {len(ce)} decoder-trained and {len(ss)} state-supervised cells.}}", '\\end{table}']
    (PAPER / 'generated/tables/readout_nearest.tex').write_text('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
