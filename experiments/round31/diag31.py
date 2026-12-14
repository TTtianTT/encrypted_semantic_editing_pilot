"""Round 31, descriptive diagnostic written after Experiment A was unblinded (DEVIATIONS 7; no decision rule): which day the in-table wrong
lookup codes name. For every wrong in-table lookup answer of the four editors (conf31, both models), the day whose code it is, relative to the
target day of the step (offset) and whether it is the source day of the sentence in the prompt. Same for the post hoc round-30
both-new records. results/diag31.json. CPU."""
import gzip
import json
import os
import random
from collections import Counter
from pathlib import Path

R31 = Path(__file__).resolve().parent
R30 = R31.parent / 'round30'
CODES = list('BCDEFGHJKLMNPQRSTUVWXYZ')
N = 7


def require_slurm():
    assert os.environ.get('SLURM_JOB_ID') and os.environ.get('SLURM_STEP_ID'), 'run via sbatch + srun'


def rows(p): return [json.loads(l) for l in open(p) if l.strip()]


def gz(p):
    with gzip.open(p, 'rt') as f: return json.load(f)


def books(wid):
    rng = random.Random(f"cb29/{wid}"); A = rng.sample(CODES, N)
    while True:
        B = rng.sample(CODES, N)
        if all(a != b for a, b in zip(A, B)): return dict(LKA=A, LKB=B)


def tally(x, scs):
    off = Counter(); src = 0; tot = 0
    for k, st in enumerate(x['steps']):
        for t in ('LKA', 'LKB'):
            for i, (r, s, tg) in enumerate(zip(st['recs'][t], scs, st['states'])):
                cb = books(s['world_id'])[t]; a = r['text'].strip()
                if a == cb[tg] or a not in cb: continue
                d = cb.index(a); o = (d - tg) % N; off[o] += 1; tot += 1; src += d == s['start_state']
    return dict(n=tot, offset=dict(sorted(off.items())), source_day=src)



def main():
    require_slurm(); res = {}
    sc31 = rows(R31 / 'data/conf31.jsonl'); A = json.loads((R31 / 'results/a31_verdicts.json').read_text())
    for m, seeds in (('qwen3_32b', (87, 88, 89)), ('gemma', (84, 85, 86))):
        res[m] = {}
        for e in ['SRRR6'] + [f'C3U4_s{s}' for s in seeds]:
            x = gz(R31 / f'results/a31/{m}/{e}.json.gz'); res[m][e] = tally(x, sc31)
    allsc = {s['scene_id']: s for s in rows(R30 / 'data/conf30.jsonl')}; res['round30_both_new'] = {}
    for m, seeds in (('qwen3_32b', (87, 88, 89)), ('gemma', (84, 85, 86))):
        res['round30_both_new'][m] = {}
        for e in ['SRRR6'] + [f'C3U4_s{s}' for s in seeds]:
            x = gz(R30 / f'results/p0a/{m}/both_new__{e}.json.gz'); scs = [allsc[i] for i in x['scene_ids']]; res['round30_both_new'][m][e] = tally(x, scs)
    (R31 / 'results/diag31.json').write_text(json.dumps(res, indent=1))
    for m in ('qwen3_32b', 'gemma'):
        print('diag31', m, json.dumps({e: (v['n'], v['source_day'], v['offset']) for e, v in res[m].items()}), flush=True)
        print('diag31 r30', m, json.dumps({e: (v['n'], v['source_day'], v['offset']) for e, v in res['round30_both_new'][m].items()}), flush=True)


if __name__ == '__main__':
    main()
