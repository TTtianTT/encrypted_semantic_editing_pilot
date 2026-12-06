"""v12 MP completion decode for the v11 CONS single-attribute C3-U4 editors (GPU; after the lock; PLAN v12 MP inventory; descriptive).
--backbone bart|t5. For each attribute view (wm-w: N = 7, 2N = 14; wm-m: N = 12, 2N = 24) and seed 53-55, the view's C3-U4 editor on its
own attribute: one-way minus and one-way plus chains of 2N steps from each confirm11 world's start, decoded at every step (greedy; the
v11 CONS chain code, cons2.chain); R_2N per path. wm has no locked vote readout, so these cells enter the inventory only (section 5 item 5).
Output: results/mp_wm_<bb>.json, records in results/cons2_shards/<bb>_mpwm_*.jsonl.gz."""
import gzip
import time
from cons2 import *


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; assert lock_ok(), 'MP wm decode only after the lock'
    t0 = time.time(); eng = engine8(bb); split = 'confirm11'; sh = ROOT / 'results/cons2_shards'; sh.mkdir(parents=True, exist_ok=True)
    rp = load(V11DIR / f'local/{bb}_wm_reader.pt'); reader = Reader(eng.d).to(DEV); reader.load_state_dict(rp['state']); reader.eval(); out = dict(split=split, cells={})
    for key, r in read(V11DIR / f'results/train11_{bb}_CONS.json').items():
        if key.startswith('_'): continue
        fam, v, s = key.split('/')
        if fam != 'C3U4': continue
        ed = load_editor9(eng, V11DIR / r['path']); ops = {v: {op: ed[op] for op in ('plus', 'minus')}}; c = {}
        for path in ('minus', 'plus'):
            res, recs = chain(eng, bb, ops, [(v, path)] * (2 * WM_N[v]), split, reader)
            gzip.open(sh / f'{bb}_mpwm_{v}_{s}_{path}.jsonl.gz', 'wt').write('\n'.join(json.dumps(x) for x in recs) + '\n')
            c[path] = dict(R=res['R'], R2N=res['R'][-1], n=res['n'])
        out['cells'][f'{v}/{s}'] = c; print('mp wm', bb, v, s, {p: round(x['R2N'], 3) for p, x in c.items()}, flush=True)
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0; dump(ROOT / f'results/mp_wm_{bb}.json', out)


if __name__ == '__main__':
    main()
