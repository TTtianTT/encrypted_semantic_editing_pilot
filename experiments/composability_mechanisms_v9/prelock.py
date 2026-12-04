"""v10 pre-lock review for the lead (CPU; before the lock; PLAN v10 section 4 and the lead's instruction of 2026-12-03): the prediction list
and thresholds (lock10.PREDICTIONS / OPERATIONAL, verbatim), the TF betas, the ORD gate, the number of cells and chains per unit, training
admissions, and the dev simulation values per prediction (recorded only; revised design rule 1: nothing is dropped or demoted on them).
Output: results/prelock_review.json. The lock (lock10.py) requires data/lead_confirmation.json, written only after the lead confirms."""
from types import SimpleNamespace
from cells10 import *
import lock10

BBS = ('bart', 't5')


def main():
    require_slurm(); out = dict(predictions=lock10.PREDICTIONS, operational=lock10.OPERATIONAL, beta={}, cvbest={}, tf_resid={}, ord={}, cells={}, admissions={}, dev_sim={})
    for bb in BBS:
        tf = read(ROOT / f'results/train10_{bb}_TF.json')
        out['beta'][bb] = {k[len('select/'):]: dict(beta=v['beta'], any_qualifies=v['any_qualifies'], dev_single_seed50={b: round(x['rate'], 4) for b, x in v['dev_single_seed50'].items()})
                           for k, v in tf.items() if k.startswith('select/')}
        out['ord'][bb] = dict(audit=read(ROOT / 'results/ord_audit.json')['worlds'], gate_dev=read(ROOT / f'results/ord_gate_{bb}.json')['dev']['rate'],
                              gate_train=read(ROOT / f'results/ord_gate_{bb}.json')['train']['rate'])
        cb = read(ROOT / f'results/train10_{bb}_CVbest.json')
        out['cvbest'][bb] = {k[len('select/'):]: v for k, v in cb.items() if k.startswith('select/')}
        out['tf_resid'][bb] = read(ROOT / f'results/tf_resid_{bb}_dev.json')['cells']
        for part in ('CV', 'CVbest', 'TF', 'ORD'):
            r = read(ROOT / f'results/train10_{bb}_{part}.json')
            out['admissions'][f'{bb}/{part}'] = {k: dict(admitted=v['admitted'], updates=v['updates'], dev=round(v['dev']['admit_measure']['rate'], 4), note=v.get('note'))
                                                 for k, v in r.items() if not k.startswith(('_', 'select/'))}
        eng = SimpleNamespace(d=cache5(bb, 'month', 'dev', 0)['h'].shape[-1]); cnt = {}
        for unit, fam, d, name, ops, paths in cells10(eng, bb, 'confirm'):
            c = cnt.setdefault(unit, dict(cells=0, chains=0, worlds_per_chain=set(), by_domain={}))
            c['cells'] += 1; c['chains'] += len(paths(len(S.states(d)))); c['by_domain'][d] = c['by_domain'].get(d, 0) + 1
            c['worlds_per_chain'].add(len(worlds5(d, split_of(d, 'confirm'))))
        out['cells'][bb] = {u: dict(v, worlds_per_chain=sorted(v['worlds_per_chain'])) for u, v in cnt.items()}
        sm = read(ROOT / f'results/sim10_{bb}_summary.json')['dev']
        out['dev_sim'][bb] = {k: {kk: round(vv, 3) for kk, vv in v.items() if kk.startswith('R')} for k, v in sm.items()}
    out['notes'] = ['RK-world (dev): not simulated, the per-world fits exist for the confirmation worlds only; at r = N-1 its latent readout is exact by '
                    'construction (indistinguishable in the latent model), the decoded outcome is not.',
                    'RK_fund: rho is computed from the train fits before the lock (DEVIATIONS 5); only the set of judged cells depends on the confirmation runs.']
    lc = ROOT / 'data/lead_confirmation.json'; out['lead_confirmed'] = bool(lc.exists() and read(lc).get('confirmed') is True)
    dump(ROOT / 'results/prelock_review.json', out); print(json.dumps(dict(beta=out['beta'], cells={bb: {u: (v['cells'], v['chains']) for u, v in c.items()} for bb, c in out['cells'].items()})), flush=True)


if __name__ == '__main__':
    main()
