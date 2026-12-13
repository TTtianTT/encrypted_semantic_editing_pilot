"""Round 31 ledger (statistical round v20): protocol_lock.json (lock_commit = the commit that added protocol.json) and results/predictions.json,
one entry per locked test (Experiment A per model; Experiment B, a controlled re-test, with the rule of DEVIATIONS 6). CPU; verdict files only."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GIT = ROOT.parents[1]


def require_slurm():
    assert os.environ.get('SLURM_JOB_ID') and os.environ.get('SLURM_STEP_ID'), 'run via sbatch + srun'


def read(p): return json.loads((ROOT / p).read_text())


def git(*a): return subprocess.run(['git', '-C', str(GIT), *a], capture_output=True, text=True, check=True).stdout.strip()


def main():
    require_slurm(); f = ROOT / 'protocol.json'; c = git('log', '--diff-filter=A', '--format=%H', '--', str(f.relative_to(GIT))).splitlines()
    lock = c[-1] if c else None; assert lock, 'protocol.json is not committed'; tests = {}
    A = read('results/a31_verdicts.json')
    for m in ('qwen3_32b', 'gemma'):
        r = A['models'][m]; v = r['verdict']
        cls = 'not evaluable' if v.startswith('not evaluable') else 'as expected' if v == 'confirmed' else 'against'
        tests[f'A/two_laps/{m}'] = dict(verdict=None if cls == 'not evaluable' else cls == 'as expected', expected='holds', cls=cls, source='v20 plan l. 66',
                                        detail=v, D=r['D']['value'] if r.get('D') else None, ci95=r['D']['ci95_item'] if r.get('D') else None)
    B = read('results/b31_verdicts.json'); d = B['DiD']; ok = d['ci95_scene'][0] > 0 and sum(x > 0 for x in d['per_seed']) >= 2
    tests['B/DiD_layer5_minus_layer10'] = dict(verdict=bool(ok), expected='holds', cls='as expected' if ok else 'against', source='v20 plan l. 98',
                                              note='controlled re-test (layer 5 seen); rule of DEVIATIONS 6', DiD=d['value'], ci95=d['ci95_scene'])
    (ROOT / 'protocol_lock.json').write_text(json.dumps(dict(lock_commit=lock, note='twentieth round (experiments/round31): protocol.json written by lock31.py before any confirmation decode'), indent=1))
    (ROOT / 'results/predictions.json').write_text(json.dumps(dict(round='v20', tests=tests, lock=lock), indent=1))
    from collections import Counter
    print('ledger31 lock', lock[:9], 'tests', len(tests), dict(Counter(t['cls'] for t in tests.values())), flush=True)


if __name__ == '__main__':
    main()
