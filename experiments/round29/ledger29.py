"""Round 30 v1: the eighteenth round's ledger files (experiments/round29), in the form of ledger27.py.
protocol_lock.json: per unit, the commit that added its protocol file (git log --diff-filter=A); lock_commit = the first (A).
results/predictions.json: one entry per locked test, with the expectation written in the protocol at the lock:
  A  (Qwen3 32B, layer 28; Gemma 2 2B, layer 10): A1-A6 per domain, expected 'holds'. On Gemma at layer 10 the dev gate failed for the
     clean target (oracle) itself (PLAN section 7, Amendment 1), so its six tests per domain are entered as not evaluable (verdict None),
     whatever the mechanical verdict of the analysis script.
  A2 (Gemma 2 2B, layer 5 chosen on dev by the rule of Amendment 1): A1-A6 per domain, expected 'holds'.
  B  (2 x 2, Gemma 2 2B weekday, layer 10, primary J_2N at 1200 updates): the decomposition (H-state / H-unroll / H-joint / H-other;
     no expectation written) and the replication C3-U4 - C1 positive (expected).
  C  (confirm29): not evaluable (BART-base does not reconstruct confirm29 sentences with quantities 10-12; Amendment 2).
  C2 (confirm7): C2 expected 'holds'; C3 no expectation (entered as a class: 'equal at every s' or 'not equal'). C1 is synthetic and was
     computed before the lock (protocol status), so it is not entered.
Shell-free: CPU job, reads only the committed verdict files."""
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


def lock_commit(unit):
    f = ROOT / f'protocol_{unit}.json'
    c = git('log', '--diff-filter=A', '--format=%H', '--', str(f.relative_to(GIT))) if f.exists() else ''
    return c.splitlines()[-1] if c else None


def cls_of(v): return 'as expected' if v == 'holds' else 'against' if v == 'fails' else 'mixed' if v == 'intermediate' else 'not evaluable'


def main():
    require_slurm(); units = ('A', 'A2', 'B', 'C', 'C2'); locks = {u: lock_commit(u) for u in units}; tests = {}
    src = 'v18 plan l. 139'; srcB = 'v18 plan l. 224'; srcC = 'v18 plan l. 277'   # the plan lines that state the expectation (PLAN.md)
    for tag, unit, model in (('qwen3_32b', 'A', 'qwen3_32b'), ('gemma', 'A', 'gemma'), ('gemma_A2', 'A2', 'gemma')):
        V = read(f'results/a29_verdicts_{tag}.json')
        for d, r in V['domains'].items():
            for h, x in r['hypotheses'].items():
                v = x['verdict'] if r.get('evaluable', True) else None
                tests[f'{unit}/{model}/{d}/{h}'] = dict(verdict=None if v is None else v == 'holds' if v in ('holds', 'fails') else 'mixed', expected='holds',
                                                        cls=cls_of(v), source=src, mechanical_verdict=x['verdict'],
                                                        note=None if r.get('evaluable', True) else 'dev gate failed for the clean target at layer 10 (Amendment 1)')
    b = read('results/b29_verdicts.json')['by_checkpoint']['1200']['pattern']
    tests['B/decomposition/J2N'] = dict(verdict=b['J_end'], expected=None, cls='no expectation', source=srcB)
    tests['B/replication/J2N'] = dict(verdict=b['J_end_replication_C3U4_vs_C1'] == 'positive', expected='holds', cls='as expected' if b['J_end_replication_C3U4_vs_C1'] == 'positive' else 'against', source=srcB)
    tests['C/confirm29'] = dict(verdict=None, expected='holds', cls='not evaluable', source=srcC, note='BART-base does not reconstruct confirm29 (q >= 10); Amendment 2')
    c = read('results/c29_verdicts_confirm7.json')
    tests['C2/C2'] = dict(verdict=c['C2']['verdict'] == 'holds', expected='holds', cls=cls_of(c['C2']['verdict']), source=srcC)
    eq = all(v['equal'] for v in c['C3'].values())
    tests['C2/C3'] = dict(verdict='equal at every s' if eq else 'not equal', expected=None, cls='no expectation', source=srcC,
                          equal_at=[s for s, v in c['C3'].items() if v['equal']])
    (ROOT / 'protocol_lock.json').write_text(json.dumps(dict(lock_commit=locks['A'], units=locks, note='eighteenth round (experiments/round29): each unit is locked by its own protocol_<unit>.json; lock_commit is the first of them (A)'), indent=1))
    (ROOT / 'results/predictions.json').write_text(json.dumps(dict(round='v18', tests=tests, locks=locks), indent=1))
    from collections import Counter
    print('ledger29 locks', {u: (x or '')[:9] for u, x in locks.items()}, 'tests', len(tests), dict(Counter(t['cls'] for t in tests.values())), flush=True)


if __name__ == '__main__':
    main()
