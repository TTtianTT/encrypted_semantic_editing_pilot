"""v12 DXP descriptive (CPU; PLAN v12 DXP 'descriptive'): AUROC of D_x after adding the 18 locked PC cells to the v11 DX population.
v11 DX (composability_mechanisms_v10 results/dx_a.json for probe / equal on 198 cells, dx_b_<bb>.json for re on the evaluable cells):
positives = decoder-trained (CE) cells, negatives = the rest. Here the 18 PC cells (which do not compose, PLAN v12 DXP) join the
positives, with (i) the locked DXP value (mean of one-way plus and minus) and (ii) the plus-path value only (v11 DX used step 1 of the
plus path). AUROC as lib11.dx_verdict (ties count 1/2). Output: results/dxp_auroc.json."""
import json
from lib12 import *


def auroc(pos, neg):
    return float(np.mean([(a > b) + .5 * (a == b) for a in pos for b in neg])) if pos and neg else None


def main():
    require_slurm(); ce = {k: c['ce'] for k, c in da_cells().items()}; a = read(V11DIR / 'results/dx_a.json')['D']; out = {}
    b = {k: c for bb in ('bart', 't5') for k, c in read(V11DIR / f'results/dx_b_{bb}.json')['cells'].items() if c['evaluable'] and c['D_re'] is not None}
    pc = {f'{bb}:{k}': c for bb in ('bart', 't5') for k, c in read(ROOT / f'results/dxp_{bb}.json')['cells'].items() if c['locked']}
    for x in ('probe', 'equal', 're'):
        base = {k: v for k, v in a[x].items() if v is not None} if x != 're' else {k: c['D_re'] for k, c in b.items()}
        lab = ce if x != 're' else {k: c['ce'] for k, c in b.items()}
        pos = [v for k, v in base.items() if lab[k]]; neg = [v for k, v in base.items() if not lab[k]]
        locked = [c[f'D_{x}'] for c in pc.values() if c[f'D_{x}'] is not None]; plus = [c['paths']['plus'][f'D_{x}'] for c in pc.values() if c['paths']['plus'][f'D_{x}'] is not None]
        out[x] = dict(n_ce=len(pos), n_other=len(neg), n_pc=len(locked), auroc_v11=auroc(pos, neg), auroc_with_pc_locked_value=auroc(pos + locked, neg),
                      auroc_with_pc_plus_path=auroc(pos + plus, neg), auroc_pc_alone_vs_other=auroc(locked, neg),
                      other_flagged=float(np.mean([v >= .5 for v in neg])))
    dump(ROOT / 'results/dxp_auroc.json', out); print(json.dumps(out, indent=1), flush=True)


if __name__ == '__main__':
    main()
