"""v10 seed registry (CPU, before the lock; PLAN v7 design rule 3, PLAN v10 section 2). Historical editors: v9's registry (v1-v8 entries plus
v9's own, composability_mechanisms_v8/seed_registry.json). v10 editors found on disk (local/n10_*.pt): CV (CVc1, CVslot, CVst), TF (TFcyc,
TFinv, TFcycU, every beta tried), ORD (ORDC1, ORDC3U4), CVbest (every grid configuration; the learning rate is part of the procedure). The procedure string carries the objective, backbone, domain, editor family, unroll
set and beta, so families never share a data-order hash. Asserts: no v10 editor repeats a historical data order; no two v10 editors of
different paths share one; v10 seeds are 50-52. Reports which historical families used seeds 50-52 (v8 natural text and 9B editors).
Output: seed_registry.json."""
import hashlib
import re
from symutil import *

V9D = EXP / 'composability_mechanisms_v8'; V1D = EXP / 'symmetry_composability_v1'
TRAIN = lambda d: (ROOT / 'data/ord/worlds.jsonl') if d == 'ord' else (V1D / f'data/{d}/worlds.jsonl')
OBJ = {'CVc1': 'CE single|bias all tokens', 'CVslot': 'CE single|bias slot', 'CVst': 'CE+L2 single|bias all tokens',
       'TFcyc': 'CE single + closure T^N', 'TFinv': 'CE single + inverse pair', 'TFcycU': 'CE unrolled|S=(1, 2, 3, 4) + closure T^N',
       'CVbest': 'CE single|bias all tokens',
       'ORDC1': 'CE single|ord', 'ORDC3U4': 'CE+L2 unrolled within range|S=(1, 2, 3, 4)|ord'}


def entry(fam, bb, d, seed, path):
    p = f'{fam}|{bb}|{d}'; return dict(round='v10', procedure=p, backbone=bb, domain=d, seed=int(seed), path=str(Path(path).relative_to(REPO)),
                                       data_order_hash=hashlib.sha256(json.dumps([p, int(seed), sha(TRAIN(d))]).encode()).hexdigest())


def main():
    require_slurm(); v9 = read(V9D / 'seed_registry.json'); v8 = read(EXP / 'composability_mechanisms_v7/seed_registry.json'); v7 = read(EXP / 'composability_mechanisms_v6/seed_registry.json')
    hist = v7['historical'] + v7['v7'] + v8['v8'] + v9['v9']; new = []
    for f in sorted((ROOT / 'local').glob('n10_*_s*_u*.pt')):
        m = re.match(r'n10_(bart|t5)_(\w+?)_(weekday|month|ord)_s(\d+)_u\d+(?:_b([\d.]+))?(?:_lr([\d.e-]+))?$', f.stem)
        new.append(entry(OBJ[m[2]] + (f'|beta={m[5]}' if m[5] else '') + (f'|lr={m[6]}' if m[6] else ''), m[1], m[3], m[4], f))
    oh = {}
    for e in hist: oh.setdefault(e['data_order_hash'], []).append(e['path'])
    clash = [dict(new=e['path'], old=oh[e['data_order_hash']]) for e in new if e['data_order_hash'] in oh]
    nd = {}
    for e in new: nd.setdefault(e['data_order_hash'], set()).add(re.sub(r'_u\d+', '', Path(e['path']).stem))
    within = [sorted(v) for v in nd.values() if len(v) > 1]; seeds_ok = all(e['seed'] in (50, 51, 52) for e in new)
    hist50 = sorted({f"{e.get('round')}: {e['procedure']}" for e in hist if e['seed'] in (50, 51, 52)})
    dump(ROOT / 'seed_registry.json', dict(rule='PLAN v7 design rule 3; procedure excludes the number of updates (prefix runs)', historical_sha256=sha(V9D / 'seed_registry.json'),
                                         n_historical=len(hist), v10=new, n_v10=len(new), clashes=clash, within_v10=within, seeds_50_52=seeds_ok,
                                         historical_families_with_seeds_50_52=hist50, pass_=not clash and not within and seeds_ok))
    print('historical', len(hist), 'v10', len(new), 'clashes', len(clash), 'within', len(within), 'hist50', len(hist50), flush=True)


if __name__ == '__main__':
    main()
