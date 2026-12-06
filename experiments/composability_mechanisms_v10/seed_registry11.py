"""v11 seed registry (CPU, before the lock; PLAN v11 section 1). Historical editors: v10's registry (its historical list, v1-v9, plus its
own v10 entries; composability_mechanisms_v9/seed_registry.json). v11 editors found on disk (local/n11_*.pt): PC (PC1, PCU4, PConly, every
beta), TFB (TFcyc, TFinv, every beta), CONS (C1, C3U4 on wm-w / wm-m). The procedure string carries the objective, backbone, domain,
editor family and beta. Asserts: every v11 seed is in 53-55 and none is in the historical range 42-52; no historical editor used 53-55;
no v11 editor repeats a historical data-order hash; no two v11 editors of different procedures share one. Output: seed_registry.json."""
import hashlib
import re
from symutil import *

V10D = EXP / 'composability_mechanisms_v9'; V1D = EXP / 'symmetry_composability_v1'
OBJ = {'PC1': 'CE single + beta * probe CE (labels only)', 'PCU4': 'CE unrolled|S=(1, 2, 3, 4) + beta * probe CE (labels only)',
       'PConly': 'probe CE unrolled only|S=(1, 2, 3, 4)', 'TFcyc': 'CE single + closure T^N', 'TFinv': 'CE single + inverse pair',
       'C1': 'CE single|wm view', 'C3U4': 'CE+L2 unrolled|S=(1, 2, 3, 4)|wm view'}


def train_file(d):
    return ROOT / 'data/wm/worlds.jsonl' if d.startswith('wm') else V1D / f'data/{d}/worlds.jsonl'


def entry(fam, bb, d, seed, path):
    p = f'{fam}|{bb}|{d}'
    return dict(round='v11', procedure=p, backbone=bb, domain=d, seed=int(seed), path=str(Path(path).relative_to(REPO)),
                data_order_hash=hashlib.sha256(json.dumps([p, int(seed), sha(train_file(d))]).encode()).hexdigest())


def main():
    require_slurm(); v10 = read(V10D / 'seed_registry.json'); v9 = read(EXP / 'composability_mechanisms_v8/seed_registry.json')
    v8 = read(EXP / 'composability_mechanisms_v7/seed_registry.json'); v7 = read(EXP / 'composability_mechanisms_v6/seed_registry.json')
    hist = v7['historical'] + v7['v7'] + v8['v8'] + v9['v9'] + v10['v10']; new = []
    for f in sorted((ROOT / 'local').glob('n11_*_s*_u*.pt')):
        m = re.match(r'n11_(bart|t5)_(\w+?)_(weekday|month|wm-w|wm-m)_s(\d+)_u\d+(?:_b([\d.]+))?$', f.stem)
        new.append(entry(OBJ[m[2]] + (f'|beta={m[5]}' if m[5] else ''), m[1], m[3], m[4], f))
    oh = {}
    for e in hist: oh.setdefault(e['data_order_hash'], []).append(e['path'])
    clash = [dict(new=e['path'], old=oh[e['data_order_hash']]) for e in new if e['data_order_hash'] in oh]
    nd = {}
    for e in new: nd.setdefault(e['data_order_hash'], set()).add(re.sub(r'_u\d+', '', Path(e['path']).stem))
    within = [sorted(v) for v in nd.values() if len(v) > 1]
    seeds = {e['seed'] for e in new}; hist_seeds = {e['seed'] for e in hist}
    assert seeds <= {53, 54, 55}, seeds
    assert not seeds & set(range(42, 53)), 'v11 seed in the historical range 42-52'
    assert not hist_seeds & {53, 54, 55}, 'a historical editor used 53-55'
    assert not clash and not within, (clash, within)
    dump(ROOT / 'seed_registry.json', dict(rule='PLAN v11 section 1: new seeds 53-55, disjoint from the historical 42-52; procedure excludes the number of updates',
                                         historical_sha256=sha(V10D / 'seed_registry.json'), n_historical=len(hist), historical_seed_range=[min(hist_seeds), max(hist_seeds)],
                                         v11=new, n_v11=len(new), v11_seeds=sorted(seeds), clashes=clash, within_v11=within, pass_=True))
    print('historical', len(hist), sorted(hist_seeds), 'v11', len(new), sorted(seeds), flush=True)


if __name__ == '__main__':
    main()
