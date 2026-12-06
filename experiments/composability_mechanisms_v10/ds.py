"""v11 DS (GPU; PLAN v11 DS). --backbone bart|t5 [--run].
Pre-lock (default): code paths on dev only: for each DS combination, the first editor of each family on the one-way plus path (C1: 2
steps; RRR-16 and C3-U4: 2N steps) with greedy, beam 4 and sampling (T = 0.7, top-p 1, one sample per step, fixed seeds), the clean
reference under each strategy, and the seconds per decoded step (budget). No confirmation split is touched.
--run (after the lock only): every DS editor on its confirmation split, plus and minus one-way paths (C1 R_1, R_2; others 2N steps),
greedy (the reference for H-ds-same, decoded here on the same worlds and code path), beam 4 (confirmatory) and sampling
(exploratory), plus the clean reference per strategy and split. Output: results/ds_<bb>.json and
results/ds_shards/*.jsonl.gz (post-lock) or results/ds_smoke_<bb>.json (pre-lock)."""
import gzip
import time
from lib11 import *


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; run = '--run' in sys.argv; t0 = time.time(); eng = engine8(bb); out = {}
    if run: assert lock_ok(), 'DS --run only after the lock'
    for b, d in DS_COMBOS:
        if b != bb: continue
        N = len(S.states(d)); seen = set(); out[d] = {}
        for name, fam, split, load_fn in ds_editors(bb, d):
            if not run and fam in seen: continue
            seen.add(fam); ed = load_fn(eng); ops = ed if isinstance(ed, dict) else {op: ed[op] for op in ('plus', 'minus')}
            sp = split if run else 'dev'; steps = 2 if fam == 'C1' else 2 * N
            for strat in ('greedy', 'beam4', 'sample07'):
                for path in (('plus', 'minus') if run else ('plus',)):
                    t1 = time.time(); R, recs = ds_chain(eng, bb, d, ops, [path] * steps, strat, sp)
                    out[d][f'{name}/{strat}/{path}'] = dict(split=sp, R=R, seconds_per_step=(time.time() - t1) / steps)
                    if run:
                        f = ROOT / f'results/ds_shards/{bb}_{d}_{name}_{strat}_{path}.jsonl.gz'; f.parent.mkdir(parents=True, exist_ok=True)
                        with gzip.open(f, 'wt') as g: g.write('\n'.join(json.dumps(r) for r in recs) + '\n')
                    print('ds', bb, d, name, strat, path, sp, [round(x, 3) for x in R[:2]] + [round(R[-1], 3)], round(out[d][f'{name}/{strat}/{path}']['seconds_per_step'], 2), flush=True)
        for sp in (sorted({e[2] for e in ds_editors(bb, d)}) if run else ['dev']):
            for strat in ('greedy', 'beam4', 'sample07'): out[d][f'clean/{strat}/{sp}'] = ds_clean(eng, bb, d, strat, sp)
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0
    dump(ROOT / (f'results/ds_{bb}.json' if run else f'results/ds_smoke_{bb}.json'), out)


if __name__ == '__main__':
    main()
