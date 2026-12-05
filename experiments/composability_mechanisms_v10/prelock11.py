"""v11 discriminability pre-check and pre-lock summary (GPU job; dev only; PLAN v11 sections 1 and 3). --backbone bart|t5.
Revised design rule 1 (v10): the pre-check only records whether the two opposing hypotheses of a locked test predict differently on dev;
nothing is removed or demoted on its basis, and a test whose hypotheses predict the same is labelled 'indistinguishable' and still run.
- PC, TFbeta: every trained editor (admitted or not) is simulated on dev in latent space (no decoding): one-way plus and minus chains of
  2N steps read with the locked vote model; simulated one-way R_2N per path and the step-1 readout (source / target share), from which
  the dev-level prediction of each hypothesis is formed per (branch or objective, combination, beta).
- CONS: decoded dev chains (dev decoding is allowed) of the trained editors: the alternating chain (M+, W+)^12 with R_het(t) and the
  single-attribute reference chains, per (backbone, family, seed); closed-form editors from cons_prep.
- FA, DS, DX: the pre-lock results of fa.py, ds.py and dx.py are copied into the summary.
Output: results/prelock11_<bb>.json."""
import time
from lib11 import *
from cons_prep import wm_chain, alt_seq


@torch.no_grad()
def sim(bb, d, ops):
    N = len(S.states(d)); model = vote_model(bb, d); out = {}
    for path in ('plus', 'minus'):
        s = simulate_chain(bb, d, ops, [path] * (2 * N), model, split='dev'); A = s['argmax']['full']; G = s['states']
        start = s['start']; R = float(np.mean([all(a == g for a, g in zip(x, y)) for x, y in zip(A, G)]))
        src = float(np.mean([x[0] == st for x, st in zip(A, start)])); tgt = float(np.mean([x[0] == y[0] for x, y in zip(A, G)]))
        out[path] = dict(R2N_sim=R, step1_reads_source=src, step1_reads_target=tgt)
    return out


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb); res = dict(PC={}, TFB={}, CONS={})
    for part in ('PC', 'TFB'):
        f = ROOT / f'results/train11_{bb}_{part}.json'
        if not f.exists(): continue
        tr = read(f)
        for key, r in tr.items():
            if key.startswith('_'): continue
            d = key.split('/')[1]; ed = load_editor9(eng, ROOT / r['path']); res[part][key] = dict(admitted=r['admitted'], dev=r['dev']['admit_measure']['rate'], sim=sim(bb, d, {op: ed[op] for op in ('plus', 'minus')}))
    f = ROOT / f'results/train11_{bb}_CONS.json'
    if f.exists():
        tr = read(f); eds = {}
        for key, r in tr.items():
            if key.startswith('_'): continue
            v, view, s = key.split('/'); ed = load_editor9(eng, ROOT / r['path']); eds.setdefault((v, s), {})[view] = {op: ed[op] for op in ('plus', 'minus')}
        for (v, s), ops in eds.items():
            if len(ops) < 2: continue
            res['CONS'][f'{v}/{s}'] = dict(alt24=wm_chain(eng, bb, ops, alt_seq())['R'], M24=wm_chain(eng, bb, {'wm-m': ops['wm-m']}, [('wm-m', 'plus')] * 24)['R'],
                                          W14=wm_chain(eng, bb, {'wm-w': ops['wm-w']}, [('wm-w', 'plus')] * 14)['R'])
            print('prelock cons', bb, v, s, res['CONS'][f'{v}/{s}']['alt24'][:3], res['CONS'][f'{v}/{s}']['alt24'][-1], flush=True)
    for name in (f'cons_prep_{bb}', f'fa_prelock_{bb}', f'ds_smoke_{bb}', f'dx_smoke_{bb}', f'wl_{bb}_dev'):
        f = ROOT / f'results/{name}.json'; res[name] = read(f) if f.exists() else None
    res['resources'] = eng.resources(); res['seconds'] = time.time() - t0; dump(ROOT / f'results/prelock11_{bb}.json', res)


if __name__ == '__main__':
    main()
