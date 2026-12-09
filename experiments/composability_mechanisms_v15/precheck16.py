"""v16 pre-check (CPU, before the lock; PLAN v16 section 3 item 5 and rule 10: latent simulation on <= 32 dev worlds; nothing decoded).
SS-P (record only; never changes an expectation): for every admitted SS-P editor, latent chains of 2N steps from the first 32 dev worlds'
start states - plus, minus, alternating - read by the locked vote readout (lib11.readout 'full', vote_model of the cell) at every step
(precheck15's lat_chain); per seed one-way 'holds' if latent R_2N >= 0.90 on both one-way paths, 'fails' if <= 0.50 on at least one, else
mixed; alternating 'alt' if >= 0.90, 'noalt' if <= 0.50, else mixed; per cell by >= 2 admitted seeds (H-ssp-oneway / -fails, H-ssp-alt /
-noalt, mixed; 'not evaluable' below 2 admitted seeds). The v15 SS editors (same seeds) are simulated the same way, for the record.
DO-M / DO-Q (round 9's pre-check rule, do_sim.main's conditions; here on the first 32 kept dev worlds): every do_sim.do_cells cell and path
simulated in latent space with do_sim.readout_fn; DO1a S-RRR-(r*_pred) plus R_2N >= 0.95, DO1b S-RRR-(r*_pred - 2) <= 0.50, DO2 F{1} plus
<= 0.20, F{1} alt >= F_empty alt - 0.10, F_not1 plus <= 0.10, DO4 C1 R_2 <= 0.20 (seed median), DO5 C3-U4 R_2N >= 0.95 (seed median); a
condition the simulation puts on the other side is removed before the lock (keep = False). Per-seed values are recorded for DO4 and DO5.
Outputs: results/precheck16.json, results/do_sim16_<model>_summary.json (dev only; the confirm7 predictions are computed after the lock)."""
import torch
if not torch.cuda.is_available():
    torch.nn.Module.cuda = lambda self, *a, **k: self
    torch.Tensor.cuda = lambda self, *a, **k: self
from lib16 import *
import do_sim as DS
import ws13_chains as WC
import run16 as R16

NW = 32


@torch.no_grad()
def lat_chain(bb, d, ops, oplist, split='dev'):
    ws = worlds5(d, split)[:NW]; n = len(ws); C = {s: cache5(bb, d, split, s) for s in S.states(d)}
    state = [w['start_state'] for w in ws]; h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    pos = slots(bb, d, split)[:n].to(DEV); Cw = slot_matrix(bb, d, split)[:n].to(DEV); model = vote_model(bb, d); ok = [True] * n; R = []
    for op in oplist:
        prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, op, 'natural') for s in state]; h = apply_op(ops[op], h, m, prev)
        am = readout(h, m, pos, Cw, model)['full']; ok = [a and x == s for a, x, s in zip(ok, am, state)]; R.append(float(np.mean(ok)))
    return dict(R1=R[0], R2=R[1], R2N=R[-1], worlds=n)


def cell_verdict(labels, a, b):
    return a if sum(x == a for x in labels) >= 2 else b if sum(x == b for x in labels) >= 2 else 'mixed'


def ssp_part():
    out = {}
    for bb, d in CELLS:
        N = len(S.states(d)); P = {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}
        dim = int(cache5(bb, d, 'dev', 0)['h'].shape[-1]); Q = load(s_file(bb, d))['Q']; seeds = {}; v15 = {}
        for s in SEEDS15:
            rf = TRAIN16 / f'{ssp_name(bb, d, s)}.json'
            if not rf.exists(): continue
            r = read(rf)
            if not r['admitted']: seeds[s] = dict(admitted=False); continue
            ed = load_ssp(dim, ROOT / r['path'], Q); ops = ssp_ops(ed, bb, d, 'dev'); L = {p: lat_chain(bb, d, ops, P[p]) for p in P}
            ow = 'holds' if min(L[p]['R2N'] for p in ('plus', 'minus')) >= .90 else 'fails' if min(L[p]['R2N'] for p in ('plus', 'minus')) <= .50 else 'mixed'
            al = 'alt' if L['alt']['R2N'] >= .90 else 'noalt' if L['alt']['R2N'] <= .50 else 'mixed'
            seeds[s] = dict(admitted=True, latent=L, pre_oneway=ow, pre_alt=al, dev_write_shares=WC.wl_shares(bb, d, ops, 'dev'), dev_planes=R16.plane_diag(bb, d, ops, 'dev'))   # descriptive, no decode (exercises run16's code before the lock)
            f15 = EXP / 'composability_mechanisms_v14/results/train15' / f'SS_{bb}_{d}_s{s}.json'
            if f15.exists():
                r15 = read(f15); ed15 = lib15.load_ed('SS', dim, EXP / 'composability_mechanisms_v14' / r15['path']); o15 = lib15.ops_of('SS', ed15, bb, d, 'dev')
                v15[s] = {p: lat_chain(bb, d, o15, P[p])['R2N'] for p in P}
            print('precheck16 SS-P', bb, d, s, json.dumps({p: round(v['R2N'], 3) for p, v in L.items()}), ow, al, 'v15 SS', v15.get(s), flush=True)
        adm = [v for v in seeds.values() if v['admitted']]
        c1 = 'not evaluable' if len(adm) < 2 else {'holds': 'H-ssp-oneway', 'fails': 'H-ssp-oneway-fails', 'mixed': 'mixed'}[cell_verdict([v['pre_oneway'] for v in adm], 'holds', 'fails')]
        c2 = 'not evaluable' if len(adm) < 2 else {'alt': 'H-ssp-alt', 'noalt': 'H-ssp-noalt', 'mixed': 'mixed'}[cell_verdict([v['pre_alt'] for v in adm], 'alt', 'noalt')]
        out[f'{bb}/{d}'] = dict(seeds=seeds, pre_verdict_oneway=c1, pre_verdict_alt=c2, expected_oneway='H-ssp-oneway', expected_alt='H-ssp-alt', v15_SS_latent_R2N=v15)
    return out


def do_part(model):
    prep = read(ROOT / f'results/do_prep_{model}.json'); layer = prep['layer']; summ = dict(model=model, unit=UNIT_OF[model], layer=layer, worlds=NW, split='dev', cells={}, precheck={})
    for d, r in prep['domains'].items():
        if 'ranks' not in r: continue
        Xtr = load(ROOT / f'local/do_{model}_{d}_train.pt')['latents']; Pl = load(ROOT / f'local/do_{model}_{d}_srrr.pt')['planes']; N = len(S.states(d)); cells = DS.do_cells(model, d, layer)
        L = load(ROOT / f'local/do_{model}_{d}_dev.pt'); X = L['latents'][:NW]; ids = L['world_ids'][:NW]; wmap = {w['world_id']: w for w in worlds5(d, 'dev')}; ws = [wmap[i] for i in ids]
        rd, lam = DS.readout_fn(Xtr, X, Pl, d); summ.setdefault('lambda', {})[d] = lam.tolist()
        for name, (step, paths) in cells.items():
            for path in paths:
                sim = DS.simulate(step, X, ws, d, DS.PATHS(N)[path], rd); summ['cells'][f'dev/{d}/{name}/{path}'] = dict(R1=DS.pred(sim, 1), R2=DS.pred(sim, 2), R2N=DS.pred(sim), worlds=len(ws))
        dv = lambda name, path, k='R2N': summ['cells'].get(f'dev/{d}/{name}/{path}', {}).get(k); rp = r['rstar_pred']
        per = lambda v, k: {kk.split('/')[2].split('_')[-1]: c[k] for kk, c in summ['cells'].items() if kk.startswith(f'dev/{d}/{v}_') and kk.endswith('/plus')}
        med = lambda v, k: (lambda xs: float(np.median(list(xs.values()))) if xs else None)(per(v, k))
        a1, b1 = dv(f'SRRR{rp}', 'plus'), dv(f'SRRR{rp - 2}', 'plus')
        pc = dict(DO1a=dict(pred=a1, keep=a1 is not None and a1 >= .95), DO1b=dict(pred=b1, keep=b1 is not None and b1 <= .50),
                  DO2_F1_plus=dict(pred=dv('F_{1}', 'plus'), keep=dv('F_{1}', 'plus') <= .20), DO2_F1_alt=dict(pred=dv('F_{1}', 'alt'), ref=dv('F_empty', 'alt'), keep=dv('F_{1}', 'alt') >= dv('F_empty', 'alt') - .10),
                  DO2_Fnot1_plus=dict(pred=dv('F_not1', 'plus'), keep=dv('F_not1', 'plus') <= .10))
        m4, m5 = med('C1', 'R2'), med('C3U4', 'R2N')
        pc['DO4_R2'] = dict(pred=m4, per_seed=per('C1', 'R2'), keep=m4 is not None and m4 <= .20); pc['DO5'] = dict(pred=m5, per_seed=per('C3U4', 'R2N'), keep=m5 is not None and m5 >= .95)
        summ['precheck'][d] = pc; print('precheck16 DO', model, d, json.dumps(pc), flush=True)
    dump(ROOT / f'results/do_sim16_{model}_summary.json', summ); return summ['precheck']


def main():
    require_slurm(); out = dict(worlds=NW, split='dev', SSP=ssp_part(), DO={})
    E = read(ROOT / 'results/do16_entry.json')['entered'] if (ROOT / 'results/do16_entry.json').exists() else {}
    for m in E:
        if (ROOT / f'results/do_prep_{m}.json').exists() and read(ROOT / f'results/do_prep_{m}.json').get('resources'): out['DO'][m] = do_part(m)
    dump(ROOT / 'results/precheck16.json', out)
    print('precheck16', json.dumps({k: (v['pre_verdict_oneway'], v['pre_verdict_alt']) for k, v in out['SSP'].items()}), flush=True)


if __name__ == '__main__':
    main()
