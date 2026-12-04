"""v10 TF closure / inverse residuals (GPU job because editors load on CUDA; no model, no decoding). --backbone bart|t5 --split dev|confirm.
Lead decision 2026-12-04 (DEVIATIONS 12): before the lock on dev (written into the lock record), after the lock once more on confirm.
For every TF editor of results/train10_<bb>_TF.json (admitted or not; the editor actually kept, i.e. after the retrain if there was one),
every state s and every world w of the split, h = the clean encoding E_w(s), m its mask:
- TFcyc, TFcycU (closure): for op in plus, minus, r = T_op^N(h) - h, w1 = T_op(h) - h;
- TFinv (inverse): op = plus: r = T-(T+(h)) - h, w1 = T+(h) - h; op = minus: r = T+(T-(h)) - h, w1 = T-(h) - h.
Two measures:
- loss units: the masked token MSE of r (token_mse(., h, m)) divided by l2_scales[op], i.e. the normalised closure term of lib10.train_tf;
  mean over worlds and states, per op and the mean of the two ops;
- relative: ||r|| / ||w1|| per (world, state, op) with ||.|| the Frobenius norm over the masked tokens; the median per op and pooled.
Flag: 'closure not reached' when the pooled relative median > 0.5 (editor level). Cell level (objective, backbone, domain): the median of
the editors' pooled relative medians over the admitted editors (over all editors for a cell with no admitted editor) > 0.5; judgement is
unchanged, the flag is reported next to it. Output: results/tf_resid_<bb>_<split>.json."""
import time
from cells10 import *


@torch.no_grad()
def resid(ed, bb, d, split, obj):
    ws = worlds5(d, split); N = len(S.states(d)); scale = l2_scales(bb, d, 'natural'); out = {}
    for op in ('plus', 'minus'):
        inv = 'minus' if op == 'plus' else 'plus'; lu = []; rel = []
        for s in S.states(d):
            c = cache5(bb, d, split, s); h, m = c['h'].to(DEV), c['m'].to(DEV); mf = m.float()[..., None]
            h1 = ed[op](h, m)
            hr = apply_n(ed, op, h, m, N) if obj in ('TFcyc', 'TFcycU') else ed[inv](h1, m)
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
    dim = cache5(bb, 'month', 'dev', 0)['h'].shape[-1]; eng = SimpleNamespace(d=dim)
    tr = read(ROOT / f'results/train10_{bb}_TF.json'); eds = {}; cells = {}
    for key, rec in tr.items():
        if key.startswith(('_', 'select/')): continue
        v, d, s = key.split('/'); r = resid(load_editor9(eng, ROOT / rec['path']), bb, d, split_of(d, kind), v)
        eds[key] = dict(admitted=rec['admitted'], beta=rec['beta'], updates=rec['updates'], **r)
        print('tf_resid', bb, kind, key, rec['admitted'], round(r['loss_units'], 4), round(r['rel_median'], 4), r['closure_not_reached'], flush=True)
    for key, r in eds.items():
        v, d, _ = key.split('/'); cells.setdefault(f'{v}/{d}', []).append(r)
    cells = {k: dict(admitted=sum(x['admitted'] for x in L), single_seed=sum(x['admitted'] for x in L) == 1,
                     rel_median=float(np.median([x['rel_median'] for x in L if x['admitted']] or [x['rel_median'] for x in L])),
                     loss_units=float(np.median([x['loss_units'] for x in L if x['admitted']] or [x['loss_units'] for x in L]))) for k, L in cells.items()}
    for c in cells.values(): c['closure_not_reached'] = bool(c['rel_median'] > .5)
    dump(ROOT / f'results/tf_resid_{bb}_{kind}.json', dict(backbone=bb, split=kind, threshold_rel=0.5, editors=eds, cells=cells, seconds=time.time() - t0))


if __name__ == '__main__':
    main()
