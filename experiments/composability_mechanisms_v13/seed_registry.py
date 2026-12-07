"""v14 seed registry (CPU; PLAN v12 rule 'seed'): the training seeds of every editor checkpoint of the earlier rounds (experiments/*/local,
file names with _s<seed>), excluding the per-state encoding caches (<bb>_<domain>_<split>_<template>_s<state>.pt, where s is a state
index) and this round's own editors; asserts that the v13 seeds 59-61 do not occur among them and records the historical set.
Output: seed_registry.json (read by lock14.py)."""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXP = ROOT.parent
WS = (62, 63, 64)
CACHE = re.compile(r'(^|_)(train|dev\w*|test|eval|confirm\w*|calib\w*)_[A-Za-z0-9]+_s\d+\.pt$|_(train|dev|confirm\w*)_s\d+\.pt$')   # state-indexed caches


def main():
    assert os.environ.get('SLURM_JOB_ID'), 'run via srun'
    seeds, files = {}, 0
    for d in sorted(EXP.iterdir()):
        if not (d / 'local').is_dir() or d == ROOT: continue
        for f in (d / 'local').iterdir():
            if CACHE.search(f.name): continue
            q = re.search(r'_s(\d+)(?:_|\.pt$)', f.name)
            if q: seeds.setdefault(int(q[1]), set()).add(d.name); files += 1
    hist = sorted(seeds); clash = sorted(set(WS) & set(hist))
    out = dict(ws_seeds=list(WS), historical_training_seeds=hist, by_seed={str(s): sorted(v) for s, v in sorted(seeds.items())}, editor_files=files,
               outside_42_55=[s for s in hist if not 42 <= s <= 55], clash=clash)
    (ROOT / 'seed_registry.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'by_seed'}), flush=True)
    assert not clash, clash
    assert not set(WS) & set(range(42, 62)), WS


if __name__ == '__main__':
    main()
