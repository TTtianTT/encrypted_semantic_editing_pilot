"""Round 30 ledger (statistical round v19): protocol_lock.json (lock_commit = the commit that added protocol.json) and
results/predictions.json, one entry per locked test with the expectation written in protocol.json. CPU; reads the verdict files only."""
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
    lock = c[-1] if c else None; assert lock, 'protocol.json is not committed'; tests = {}; src = 'v19 plan l. 95'
    for m in ('qwen3_32b', 'gemma'):
        V = read(f'results/p0a_verdicts_{m}.json'); p = V['primary']
        cls = {'as expected': 'as expected', 'against expectation': 'against', 'not evaluable': 'not evaluable'}[p['verdict']]
        tests[f'P0A/primary/{m}'] = dict(verdict=None if cls == 'not evaluable' else cls == 'as expected', expected='holds', cls=cls, source=src,
                                         conditions=p['conditions'], delta=p['delta']['mean'], ci95=p['delta']['ci'])
        for cond, ok in V['p1b_expectation'].items():
            tests[f'P1B/{m}/{cond}'] = dict(verdict=bool(ok), expected='holds', cls='as expected' if ok else 'against', source='v19 plan l. 107')
    P = read('results/p1a_verdicts.json')
    for k, x in P['primary'].items():
        cls = {'as expected': 'as expected', 'against expectation': 'against', 'not evaluable': 'not evaluable'}[x['verdict']]
        tests[f'P1A/{k}'] = dict(verdict=None if cls == 'not evaluable' else x['cls'], expected='positive', cls=cls, source='v19 plan l. 146',
                                 mean=x['mean'], ci975=x['ci975'], per_seed=x['per_seed'])
    (ROOT / 'protocol_lock.json').write_text(json.dumps(dict(lock_commit=lock, note='nineteenth round (experiments/round30): protocol.json written by lock30.py before any confirmation decode'), indent=1))
    (ROOT / 'results/predictions.json').write_text(json.dumps(dict(round='v19', tests=tests, lock=lock), indent=1))
    from collections import Counter
    print('ledger30 lock', lock[:9], 'tests', len(tests), dict(Counter(t['cls'] for t in tests.values())), flush=True)


if __name__ == '__main__':
    main()
