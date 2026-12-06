"""v12 MP locked population (CPU; PLAN v12 section 5 item 5; before the lock; decoded results only, no latent prediction read or computed).
From results/mp_inventory.json: the unique state-supervised seed-cells (later decodes of the same checkpoint dropped, the earliest locked
record kept) with
  (i) a decoded one-way minus chain (or one scheduled for the post-lock completion decode: the decoder-only Gemma C3-U4, which enters
      only if its plus condition holds; its minus R_2N is filled in after the decode),
  (ii) a decoded one-way plus R_2N >= 0.90 on the same record,
  (iii) a vote readout used in an earlier locked test for the (backbone, domain) (READOUT below; the readout files must exist),
excluding DR (exploratory) and 9B-9B month C3-U4 seed 50 (DEVIATIONS 4). Non-cyclic domains and wm have no vote readout: inventory only.
Also listed: the descriptive population (every cell with a readout and a decoded or scheduled minus chain, regardless of plus).
Output: results/mp_population.json (hashed by lock12.py)."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXP = ROOT.parent
CYC = {'weekday': 7, 'month': 12, 'hour': 12, 'compass': 4, 'egoside': 4, 'compass8': 8, 'season': 4, 'weekday-mt': 7, 'month-mt': 12,
       'hour-mt': 12, 'month-nat': 12}


def readout(bb, d):
    """(source of the locked vote model, files that must exist) or None."""
    if d not in CYC: return None
    if bb in ('bart', 't5') and d in ('weekday', 'month', 'hour', 'compass8', 'season'):
        pl = [EXP / f'composability_mechanisms_{v}/local/planes_{bb}_{d}.pt' for v in ('v2', 'v3', 'v4')]
        return dict(model='v4 locked vote model (protocol calib, lam "full"; planes from train c-bar)', calib=f"composability_mechanisms_v3/protocol.json: calib/{bb}/{d}",
                    planes=next((str(p.relative_to(EXP)) for p in pl if p.exists()), None), check=[EXP / 'composability_mechanisms_v3/protocol.json'])
    if bb in ('bart', 't5') and d in ('compass', 'egoside'):
        p = EXP / f'composability_mechanisms_v2/local/planes_{bb}_{d}.pt'
        return dict(model='v3 locked vote model (protocol calib, lam "full")', calib=f'composability_mechanisms_v2/protocol.json: calib/{bb}/{d}',
                    planes=str(p.relative_to(EXP)) if p.exists() else None, check=[EXP / 'composability_mechanisms_v2/protocol.json'])
    if d.endswith('-mt'):
        f = EXP / f'composability_mechanisms_v5/results/calib_mt_{bb}.json'
        return dict(model='v6 locked multi-template vote model (calib_mt, lam "full"; planes from the pooled train split)', calib=str(f.relative_to(EXP)) + f': domains/{d}',
                    planes='computed from the train split (lib11.planes)', check=[f])
    if d == 'month-nat':
        f = EXP / f'composability_mechanisms_v7/results/calib_nat_{bb}.json'
        return dict(model='v8 locked natural-text vote model (calib_nat, lam "full")', calib=str(f.relative_to(EXP)) + f': domains/{d}', planes='computed from the train split (lib11.planes)', check=[f])
    if bb == 't5_9b' and d in ('weekday', 'month'):
        f = EXP / 'composability_mechanisms_v7/results/calib_g_t5_9b.json'
        return dict(model='v8 locked vote model of the new backbones (calib_g, lam "full")', calib=str(f.relative_to(EXP)) + f': domains/{d}', planes='computed from the train split (lib11.planes)', check=[f])
    if bb == 'gemma' and d == 'weekday':
        f = EXP / 'composability_mechanisms_v8/local/do_gemma_weekday_srrr.pt'
        return dict(model='v9 locked DO readout (do_sim.readout_fn: equal-weight plane readout, lambda_k = 1 / median one-step distance on the train latents)',
                    calib='composability_mechanisms_v8/do_sim.py readout_fn', planes=str(f.relative_to(EXP)), check=[f, EXP / 'composability_mechanisms_v8/local/do_gemma_weekday_train.pt'])
    return None


def main():
    assert os.environ.get('SLURM_JOB_ID'), 'run via srun'
    inv = json.load(open(ROOT / 'results/mp_inventory.json'))['rows']
    cells, desc, unclear, noread = [], [], [], []
    for r in inv:
        if r.get('duplicate_of') or r['status'] == 'exploratory (DR)': continue
        bb, d = r['backbone'], r['domain']
        if bb == 't5_9b' and d == 'month' and r['editor'] == 'C3U4' and r['seed'] == 50: continue
        rd = readout(bb, d)
        if rd is None: noread.append(f"{r['round']} {r['editor']} {bb} {d} s{r['seed']}"); continue
        missing = [str(p) for p in rd.pop('check') if not p.exists()]
        if missing: unclear.append(dict(cell=f"{r['round']} {r['editor']} {bb} {d} s{r['seed']}", missing=missing)); continue
        N2 = 2 * CYC[d]; scheduled = not r['minus_decoded'] and bb == 'gemma'
        if not (r['minus_decoded'] or scheduled): continue
        c = dict(round=r['round'], editor=r['editor'], editor_id=r['editor_id'], backbone=bb, domain=d, seed=r['seed'], source=r['source'],
                 R2N_plus=r.get('R_plus_last'), t_plus=r.get('t_plus'), R2N_minus=r.get('R_minus_last'), t_minus=r.get('t_last'), worlds=r.get('worlds'),
                 minus_scheduled=scheduled, readout=rd)
        assert (c['t_plus'] in (None, N2)) and (c['t_minus'] in (None, N2)), (c, N2)
        desc.append(c)
        if c['R2N_plus'] is not None and c['R2N_plus'] >= .90: cells.append(c)
    nc = [c for c in cells if c['R2N_minus'] is not None and c['R2N_minus'] < .90]
    out = dict(rule='PLAN v12 section 5 item 5; decoded results only', locked_population=cells, n_locked=len(cells),
               n_locked_noncomposing=len(nc), n_locked_scheduled=sum(c['minus_scheduled'] for c in cells),
               descriptive_population=desc, n_descriptive=len(desc), n_descriptive_noncomposing=sum(1 for c in desc if c['R2N_minus'] is not None and c['R2N_minus'] < .90),
               excluded_no_readout=noread, unclear_readout=unclear,
               excluded_other=['DR (exploratory)', 'v8 9B-9B (t5_9b) month C3U4 seed 50 (DEVIATIONS 4)', 'later decodes of the same checkpoint'])
    (ROOT / 'results/mp_population.json').write_text(json.dumps(out, indent=1) + '\n')
    print({k: v for k, v in out.items() if k.startswith('n_')}, 'unclear', unclear, flush=True)
    for c in cells: print(f"  {c['round']:4} {c['editor']:14} {c['backbone']:6} {c['domain']:10} s{c['seed']}  plus {c['R2N_plus']:.3f}  minus " + ('scheduled' if c['minus_scheduled'] else f"{c['R2N_minus']:.3f}"), flush=True)
    assert not unclear, unclear


if __name__ == '__main__':
    main()
