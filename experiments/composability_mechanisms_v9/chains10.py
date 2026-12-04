"""v10 confirmation chains (GPU, after the lock; PLAN v10 sections 3-4). --backbone bart|t5 [--units base,RK,CV,CVbest,TF,ORD] [--smoke].
Every cell of cells10.py and path, decoded every step only to score it (shards results/shards/chain_<bb>_<d>_natural_<method>_<path>_*).
Template 0 on confirm7 (weekday, month) and confirm5 (hour, compass8; RK only); ORD on its confirm split. Units run in the PLAN's lane order
(RK, CV / CV-best, TF, ORD after the base gate). --smoke (before the lock): dev split, one cell per unit, 3-step paths, shards under local/smoke.
Output: results/chains10_<bb>_complete.json (or local/smoke/...)."""
import time
import lib10
from cells10 import *

ORDER = ['base', 'RK', 'CV', 'CVbest', 'TF', 'ORD']


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv; t0 = time.time()
    units = sys.argv[sys.argv.index('--units') + 1].split(',') if '--units' in sys.argv else ORDER
    if smoke: lib10.SHARDS = ROOT / 'local/smoke/shards'
    else:
        assert lock_ok(), 'confirmation chains only after the lock'
        if units != ['base']:
            g = ROOT / 'results/g10_0.json'; assert g.exists() and read(g)['holds'], 'G10-0 gate has not passed (analyze10.py --gate)'
    eng = engine8(bb); kind = 'dev' if smoke else 'confirm'; cells = cells10(eng, bb, kind); done = []
    cells = sorted([c for c in cells if c[0] in units], key=lambda c: ORDER.index(c[0]))
    if smoke:
        seen = set(); keep = []
        for c in cells:
            if c[0] not in seen: seen.add(c[0]); keep.append(c)
        cells = keep
    for unit, fam, d, name, ops, paths in cells:
        ops = ops() if callable(ops) else ops; sp = split_of(d, kind); N = len(S.states(d))
        for path, ol in paths(N).items():
            start = ORD_START[path] if d == S.ORD else 'world_start'
            run_chain(eng, bb, d, 'natural', name, ops, f'{path}_from_start', start, ol[:3] if smoke else ol, split=sp); done.append(f'{unit}/{d}/{name}/{path}')
        print('chain10', bb, unit, d, name, flush=True)
    out = ROOT / ('local/smoke' if smoke else 'results') / f'chains10_{bb}_{"-".join(units)}_complete.json'
    dump(out, dict(backbone=bb, smoke=smoke, units=units, cells=done, resources=eng.resources(), seconds=time.time() - t0, pass_=True))


if __name__ == '__main__':
    main()
