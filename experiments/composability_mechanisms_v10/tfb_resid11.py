"""v11 TFbeta residuals (GPU job because editors load on CUDA; no decoding; descriptive, PLAN v11 TFbeta 'measurement': the relative
residual, v10 definition). --backbone bart|t5 --split dev|confirm. Every TFbeta editor of results/train11_<bb>_TFB.json (admitted or not;
the editor kept after a retrain), every state and world of the split; the definitions of v10's tf_resid.py unchanged:
- TFcyc (closure): r = T_op^N(h) - h; TFinv (inverse): r = T_inv(T_op(h)) - h; w1 = T_op(h) - h; h = the clean encoding;
- loss units: masked token MSE of r / l2_scales[op] (the normalised constraint term), mean over worlds and states, mean of the two ops;
- relative: ||r|| / ||w1|| per (world, state, op), median per op and pooled; 'closure not reached' when the pooled median > 0.5.
Per (objective, combination, beta): the median over the admitted editors (over all editors when none is admitted) - the trade-off curve.
Output: results/tfb_resid_<bb>_<split>.json."""
import time
from lib11 import *


@torch.no_grad()
def resid(ed, bb, d, split, obj):
    N = len(S.states(d)); scale = l2_scales(bb, d, 'natural'); out = {}
    for op in ('plus', 'minus'):
        inv = 'minus' if op == 'plus' else 'plus'; lu = []; rel = []
        for s in S.states(d):
            c = cache5(bb, d, split, s); h, m = c['h'].to(DEV), c['m'].to(DEV); mf = m.float()[..., None]
            h1 = ed[op](h, m)
            hr = apply_n(ed, op, h, m, N) if obj == 'TFcyc' else ed[inv](h1, m)
            lu += (token_mse(hr.float(), h.float(), m.float()) / float(scale[op])).tolist()
            nr = ((hr.float() - h.float()) * mf).square().sum((1, 2)).sqrt(); n1 = ((h1.float() - h.float()) * mf).square().sum((1, 2)).sqrt()
            rel += (nr / n1.clamp_min(1e-12)).tolist()
        out[op] = dict(loss_units=float(np.mean(lu)), rel_median=float(np.median(rel)), rel_q90=float(np.quantile(rel, .9)), n=len(rel), _rel=rel)
    pooled = out['plus'].pop('_rel') + out['minus'].pop('_rel')
    return dict(per_op=out, loss_units=(out['plus']['loss_units'] + out['minus']['loss_units']) / 2, rel_median=float(np.median(pooled)),
                closure_not_reached=bool(np.median(pooled) > .5))


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; kind = sys.argv[sys.argv.index('--split') + 1]; t0 = time.time()
    assert kind in ('dev', 'confirm')
    if kind == 'confirm': assert lock_ok(), 'confirmation residuals only after the lock'
    from types import SimpleNamespace
    eng = SimpleNamespace(d=cache5(bb, 'month', 'dev', 0)['h'].shape[-1]); eds = {}; cells = {}
    for key, rec in read(ROOT / f'results/train11_{bb}_TFB.json').items():
        if key.startswith('_'): continue
        v, d, b, s = key.split('/'); r = resid(load_editor9(eng, ROOT / rec['path']), bb, d, 'dev' if kind == 'dev' else 'confirm7', v)
        eds[key] = dict(admitted=rec['admitted'], beta=float(b[1:]), updates=rec['updates'], **r)
        print('tfb_resid', bb, kind, key, rec['admitted'], round(r['loss_units'], 4), round(r['rel_median'], 4), flush=True)
    for key, r in eds.items():
        v, d, b, _ = key.split('/'); cells.setdefault(f'{v}/{d}/{b}', []).append(r)
    cells = {k: dict(admitted=sum(x['admitted'] for x in L), rel_median=float(np.median([x['rel_median'] for x in L if x['admitted']] or [x['rel_median'] for x in L])),
                     loss_units=float(np.median([x['loss_units'] for x in L if x['admitted']] or [x['loss_units'] for x in L]))) for k, L in cells.items()}
    dump(ROOT / f'results/tfb_resid_{bb}_{kind}.json', dict(backbone=bb, split=kind, threshold_rel=0.5, editors=eds, cells=cells, seconds=time.time() - t0))


if __name__ == '__main__':
    main()
