"""v15 pre-check (CPU, before the lock; PLAN v15 section 3 item 4; rule 10: latent simulation on <= 32 dev worlds, nothing decoded here).
For every admitted C1-slot (SL) and C3-U4-slot (SS) editor: latent chains of 2N steps from the first 32 dev worlds' start states, plus,
minus (and alternating for SS), read by the locked vote readout (lib11.readout 'full', vote_model of the cell) at every step;
latent R_k = share of the 32 worlds read correctly at every step 1..k.
Pre-judgements (recorded, never used to change an expectation; PLAN v15 section 3):
- SL, per seed: 'instr' if latent R_2 <= 0.10 on both one-way paths and the step-1 readout misses the gold state in >= 50% of the worlds
  (with the admitted dev step-1 decode >= 0.90 this is the latent counterpart of D >= 0.5); 'state' if latent R_2N >= 0.90 on both paths
  and the step-1 miss share <= 0.20; else 'mixed'. Per cell: H-slot-instr if >= 2 admitted seeds are 'instr', H-slot-state if >= 2 'state',
  else mixed.
- SS, per seed: one-way 'holds' if latent R_2N >= 0.90 on both one-way paths, 'fails' if <= 0.50 on at least one, else mixed;
  alternating 'alt' if >= 0.90, 'noalt' if <= 0.50; per cell by >= 2 admitted seeds as the locked rules.
CPU only: the backend editors call .cuda(); without a GPU it is the identity here (as paper/scripts/minus_diag.py).
Output: results/precheck15.json."""
import torch
if not torch.cuda.is_available():
    torch.nn.Module.cuda = lambda self, *a, **k: self
    torch.Tensor.cuda = lambda self, *a, **k: self
from lib15 import *

NW = 32


@torch.no_grad()
def lat_chain(bb, d, ops, oplist, split='dev'):
    ws = worlds5(d, split)[:NW]; n = len(ws); C = {s: cache5(bb, d, split, s) for s in S.states(d)}
    state = [w['start_state'] for w in ws]; h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    pos = slots(bb, d, split)[:n].to(DEV); Cw = slot_matrix(bb, d, split)[:n].to(DEV); model = vote_model(bb, d); ok = [True] * n; R = []; miss1 = None
    for k, op in enumerate(oplist):
        prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, op, 'natural') for s in state]; h = apply_op(ops[op], h, m, prev)
        am = readout(h, m, pos, Cw, model)['full']; ok = [a and x == s for a, x, s in zip(ok, am, state)]; R.append(float(np.mean(ok)))
        if k == 0: miss1 = float(np.mean([x != s for x, s in zip(am, state)]))
    return dict(R1=R[0], R2=R[1], R2N=R[-1], step1_miss=miss1, worlds=n)


def cell_verdict(labels, a, b):
    return a if sum(x == a for x in labels) >= 2 else b if sum(x == b for x in labels) >= 2 else 'mixed'


def main():
    require_slurm(); out = dict(worlds=NW, split='dev', SL={}, SS={}); dims = {}
    for bb, d in CELLS:
        N = len(S.states(d)); P = {p: ['plus'] * (2 * N) if p == 'plus' else ['minus'] * (2 * N) if p == 'minus' else [('plus', 'minus')[i % 2] for i in range(2 * N)] for p in ('plus', 'minus', 'alt')}
        dim = int(cache5(bb, d, 'dev', 0)['h'].shape[-1])
        for unit, kind in (('SL', 'C1-slot'), ('SS', 'SS')):
            seeds = {}
            for s in SEEDS15:
                rf = rec_file(name_of(kind, bb, d, s))
                if not rf.exists(): continue
                r = read(rf)
                if not r['admitted']: seeds[s] = dict(admitted=False); continue
                ed = load_ed(kind, dim, ROOT / r['path']); ops = ops_of(kind, ed, bb, d, 'dev')
                L = {p: lat_chain(bb, d, ops, P[p]) for p in (('plus', 'minus') if unit == 'SL' else ('plus', 'minus', 'alt'))}
                if unit == 'SL':
                    miss = float(np.mean([L[p]['step1_miss'] for p in ('plus', 'minus')]))
                    lab = 'instr' if max(L[p]['R2'] for p in ('plus', 'minus')) <= .10 and miss >= .5 else 'state' if min(L[p]['R2N'] for p in ('plus', 'minus')) >= .90 and miss <= .2 else 'mixed'
                    seeds[s] = dict(admitted=True, latent=L, step1_miss=miss, pre=lab)
                else:
                    ow = 'holds' if min(L[p]['R2N'] for p in ('plus', 'minus')) >= .90 else 'fails' if min(L[p]['R2N'] for p in ('plus', 'minus')) <= .50 else 'mixed'
                    al = 'alt' if L['alt']['R2N'] >= .90 else 'noalt' if L['alt']['R2N'] <= .50 else 'mixed'
                    seeds[s] = dict(admitted=True, latent=L, pre_oneway=ow, pre_alt=al)
                print('precheck15', unit, bb, d, s, json.dumps({p: round(v['R2N'], 3) for p, v in L.items()}), seeds[s].get('pre', (seeds[s].get('pre_oneway'), seeds[s].get('pre_alt'))), flush=True)
            adm = [v for v in seeds.values() if v['admitted']]
            if unit == 'SL':
                cv = 'not evaluable' if len(adm) < 2 else {'instr': 'H-slot-instr', 'state': 'H-slot-state', 'mixed': 'mixed'}[cell_verdict([v['pre'] for v in adm], 'instr', 'state')]
                out['SL'][f'{bb}/{d}'] = dict(seeds=seeds, pre_verdict=cv, expected='H-slot-instr')
            else:
                c1 = 'not evaluable' if len(adm) < 2 else {'holds': 'H-ssl-oneway', 'fails': 'H-ssl-oneway-fails', 'mixed': 'mixed'}[cell_verdict([v['pre_oneway'] for v in adm], 'holds', 'fails')]
                c2 = 'not evaluable' if len(adm) < 2 else {'alt': 'H-ssl-alt', 'noalt': 'H-ssl-noalt', 'mixed': 'mixed'}[cell_verdict([v['pre_alt'] for v in adm], 'alt', 'noalt')]
                out['SS'][f'{bb}/{d}'] = dict(seeds=seeds, pre_verdict_oneway=c1, pre_verdict_alt=c2, expected_oneway='H-ssl-oneway', expected_alt='none')
    dump(ROOT / 'results/precheck15.json', out); print('precheck15', json.dumps({u: {k: (v.get('pre_verdict') or (v['pre_verdict_oneway'], v['pre_verdict_alt'])) for k, v in out[u].items()} for u in ('SL', 'SS')}), flush=True)


if __name__ == '__main__':
    main()
