"""Round 28 B103 (paper/LEAD_ROUND28.md section 5): the seventeenth round's ledger files, in the form of the earlier rounds.
protocol_lock.json: lock_commit = the first lock commit of the round (E1, Gemma 2 2B) and, per unit, the commit that added its protocol file
  (git log --diff-filter=A on protocol_<unit>.json); the paper prints dates, not hashes.
results/predictions.json: one entry per locked test whose unit is locked and whose verdict file exists, with the expectation the plan wrote
  at the lock (paper/LEAD_ROUND27.md section 5 for E1, E2, E3; LEAD_ROUND28.md section 5 for E1b) and its class:
  E2 (B96): C1-P/<bb>/<d> (no expectation), C1-R/<bb>/<d> (expected: not H-P-state), verdict = the cell's class;
  E1 (B97): U1, U2, U3, U5 per domain (expected: holds) and U4 per domain (no expectation, verdict = class);
  E1b (B101): U1', U2, U3, U5' per domain (expected: holds);
  E3 (B98): C1-LR/<bb>/lr<x> (expected: holds; not evaluable if no seed learned step 1). The C3-U4 sweep is descriptive and not entered.
CPU job; reads only results written by the locked analyses."""
import subprocess
from symutil import *

PLAN27, PLAN28 = 'paper/LEAD_ROUND27.md', 'paper/LEAD_ROUND28.md'
UNITS = ('E1', 'E2', 'E3', 'E1b')
SRC = {'E2/C1-P': 'v17 plan l. 170', 'E2/C1-R': 'v17 plan l. 171', 'E1/U1': 'v17 plan l. 211', 'E1/U2': 'v17 plan l. 212', 'E1/U3': 'v17 plan l. 213',
       'E1/U4': 'v17 plan l. 214', 'E1/U5': 'v17 plan l. 215', 'E3/C1-LR': 'v17 plan l. 223', 'E1b': 'v17 plan l. 117'}


def git(*a): return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True, check=True).stdout.strip()


def lock_commit(unit):
    f = ROOT / f'protocol_{unit}.json'
    if not f.exists(): return None
    c = git('log', '--diff-filter=A', '--format=%H', '--', str(f.relative_to(ROOT)))
    return c.splitlines()[-1] if c else None


def cls_bool(h): return 'as expected' if h is True else 'against' if h is False else 'not evaluable'


def main():
    require_slurm(); locks = {u: lock_commit(u) for u in UNITS}; tests = {}
    if locks['E2'] and (ROOT / 'results/e2_verdicts.json').exists():
        for k, c in read(ROOT / 'results/e2_verdicts.json')['cells'].items():
            kind = k.split('/')[0]; v = c['verdict']
            if kind == 'C1-P': tests[f'E2/{k}'] = dict(verdict=v, expected=None, cls='mixed' if v == 'mixed' else 'no expectation', source=SRC['E2/C1-P'], plan=PLAN27)
            else: tests[f'E2/{k}'] = dict(verdict=v, expected='not H-P-state', cls='mixed' if v == 'mixed' else ('against' if v == 'H-P-state' else 'as expected'), source=SRC['E2/C1-R'], plan=PLAN27)
    if locks['E1'] and (ROOT / 'results/e1_verdicts_gemma.json').exists():
        for d, V in read(ROOT / 'results/e1_verdicts_gemma.json')['verdicts'].items():
            for h in ('U1', 'U2', 'U3', 'U5'): tests[f'E1/gemma/{d}/{h}'] = dict(verdict=V[h]['holds'], expected='holds', cls=cls_bool(V[h]['holds']), source=SRC[f'E1/{h}'], plan=PLAN27)
            v = V['U4']['verdict']; tests[f'E1/gemma/{d}/U4'] = dict(verdict=v, expected=None, cls='mixed' if v == 'mixed' else 'no expectation', source=SRC['E1/U4'], plan=PLAN27)
    if locks['E1b']:
        for m in ('qwen3_32b', 'gemma3_12b'):
            f = ROOT / f'results/e1_verdicts_{m}.json'
            if not f.exists(): continue
            for d, V in read(f)['verdicts'].items():
                for h in ("U1'", 'U2', 'U3', "U5'"): tests[f'E1b/{m}/{d}/{h}'] = dict(verdict=V[h]['holds'], expected='holds', cls=cls_bool(V[h]['holds']), source=SRC['E1b'], plan=PLAN28)
    if locks['E3'] and (ROOT / 'results/e3_verdicts.json').exists():
        for k, c in read(ROOT / 'results/e3_verdicts.json')['c1lr'].items():
            tests[f'E3/C1-LR/{k}'] = dict(verdict=c['holds'], expected='holds', cls=cls_bool(c['holds']), source=SRC['E3/C1-LR'], plan=PLAN27, learned_seeds=c['learned'])
    first = locks['E1']
    dump(ROOT / 'protocol_lock.json', dict(lock_commit=first, units=locks, note='seventeenth round (experiments/round27): each unit is locked by its own protocol_<unit>.json; lock_commit is the first of them (E1)'))
    dump(ROOT / 'results/predictions.json', dict(round='v17', tests=tests, locks=locks))
    from collections import Counter
    print('ledger27 locks', {u: (c or '')[:9] for u, c in locks.items()}, 'tests', len(tests), dict(Counter(t['cls'] for t in tests.values())), flush=True)


if __name__ == '__main__':
    main()
