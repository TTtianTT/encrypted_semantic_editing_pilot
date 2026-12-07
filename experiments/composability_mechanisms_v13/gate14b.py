"""v14 G14-0 retest on T5Gemma hour with the base operator (GPU; after the lock; PLAN v14 section 6 item 1, DEVIATIONS 9).
The plan wrote the gate's operator as "RRR-16"; the base operator selected by the fourth round's gate on T5Gemma hour has rank 32
(lib11.base_fit; v13 LC and LC2 use it). Here: lib11.base_ops('t5', 'hour') (RRR-32), the same 160 confirm5 worlds, one-way plus and
minus chains of 2N (24) steps from each world's start, decoded at every step (ws13_chains.run_chain12, method 'BASEref'); threshold
unchanged (both R_2N >= 0.95). The rank-16 result (results/g14_0_t5.json) is kept as a description. Output: results/g14_0b_t5.json."""
import time
from lib14 import *
import ws13_chains as WC


def main():
    require_slurm(); assert lock_ok(); t0 = time.time(); bb, d = 't5', 'hour'; eng = engine8(bb)
    f, r = base_fit(bb, d); assert r == 32, r; ops = base_ops(bb, d); n = len(worlds5(d, 'confirm5')); N = len(S.states(d)); R = {}
    for path in ('plus', 'minus'):
        WC.run_chain12(eng, bb, d, 'BASEref', ops, path, [path] * (2 * N), 'confirm5'); R[f'{d}/{path}'] = WC.cell_summary(bb, d, 'BASEref', n, (path,))[path]['R2N']
    old = read(ROOT / 'results/g14_0_t5.json')
    g = dict(backbone=bb, domain=d, split='confirm5', operator=f'base operator (RRR-{r}, lib11.base_ops)', rank=r, R2N=R, n=n, holds=all(v >= .95 for v in R.values()),
             rank16_refit_result={k: v for k, v in old['R2N'].items() if k.startswith('hour/')}, seconds=time.time() - t0, resources=eng.resources())
    dump(ROOT / 'results/g14_0b_t5.json', g); print('G14-0 retest', json.dumps(g), flush=True)


if __name__ == '__main__':
    main()
