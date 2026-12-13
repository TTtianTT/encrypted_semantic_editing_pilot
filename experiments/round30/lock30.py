"""Round 30 lock (PLAN sections 6-7): writes protocol_lock.json once, before any confirmation decode. Records the SHA-256 of this plan,
every source file here and of the round-29 / round-27 modules imported read only, the scene files, the clean codes of the confirmation
scenes, the frozen editors (P0-A), the P1-A weights after training, the P0-B inputs, the dev gate decisions and the locked tests."""
from lib30 import *
import prep30 as P

OUT = R30 / 'protocol_lock.json'
TESTS = {
    'P0A/primary/<model>': dict(claim='Delta M1 = M1(S-RRR-6) - M1(C1, mean of 3 seeds) on both_new, strict parser, step 1, plus path',
                                rule='holds iff (i) both_new dev gate passes, (ii) step-1 COPY >= 0.90 for S-RRR-6 and each C1 seed, (iii) 95% two-level '
                                     'bootstrap (seeds, then blocks; 2000; seed 3003) lower bound > 0, (iv) Delta > 0 on the blocks where S-RRR-6 and the C1 '
                                     'seed are both COPY-correct, for every seed; gate failure -> not evaluable',
                                expectation='holds on both models; the claim needs both'),
    'P1B/<model>/<cond>': dict(claim='long-chain counterexample on P0-A scenes (ID, both_new)', rule='|E and F| >= 1 for at least one C3-U4 seed (E, F: PLAN section 3)',
                               expectation='holds'),
    'P1A/state_h1': dict(claim='C3 - C1 on Mbar_14 (1,200 updates)', rule='positive: seed mean >= 0.20, 97.5% two-level CI (seed 3005) lower bound > 0, > 0 in >= 2 '
                         'of 3 seeds; null: |mean| < 0.10 and CI inside (-0.20, 0.20); gate (dev ID transplant COPY >= 0.95, both lookups >= 0.80) fails -> not evaluable',
                         expectation='positive'),
    'P1A/state_h4': dict(claim='C3-U4 - C1-U4 on Mbar_14 (1,200 updates)', rule='as P1A/state_h1', expectation='positive'),
    'P0B': dict(claim='scoring and length audit of Qwen3 PREV after S-RRR-6', rule='descriptive; the round-27 U1\' verdict stays failed', expectation=None)}


def main():
    require_slurm(); assert not OUT.exists(), 'a lock is written once'
    src = sorted([p for p in R30.glob('*.py')] + [R30 / 'PLAN.md', R30 / 'job_gpu.slurm'] + list(R29.glob('*.py')) + list(R27.glob('*.py')))
    lk = dict(locked=True, round='v19', time=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), tests=TESTS,
              source={str(p.relative_to(R30.parent)): sha(p) for p in src})
    lk['data'] = {n: sha(scene_file(n)) for n in ('dev30', 'conf30', 'test30')}
    for m in ('qwen3_32b', 'gemma'): lk['data'][f'{m}_conf30_codes'] = sha(P.lat_file(m, 'conf30'))
    lk['data']['gemma_test30_codes'] = sha(P.lat_file('gemma', 'test30'))
    lk['data']['p0b_confirm29_latents'] = sha(R29 / 'local/a29_qwen3_32b_weekday_confirm29.pt'); lk['data']['p0b_confirm29_worlds'] = sha(lib29.wfile29(D))
    lk['data']['p0b_saved_run'] = sha(R29 / 'results/a29_run_qwen3_32b.json.gz')
    lk['editors'] = {m: {k: r['sha256'] for k, r in P.editor_records(m).items()} for m in ('qwen3_32b', 'gemma')}
    tr = read(R30 / 'results/p1a_train.json'); lk['p1a_editors'] = {k: {u: c['sha256'] for u, c in e['checkpoints'].items()} for k, e in tr['editors'].items()}
    for k, e in lk['p1a_editors'].items():
        for u, h in e.items(): assert sha(R30 / f"local/p1a_{k.replace('/', '_')}_u{u}.pt") == h, (k, u)
    lk['gates'] = {m: {c: read(R30 / f'results/prep30_gate_{m}.json')['conds'][c]['passes'] for c in CONDS} for m in ('qwen3_32b', 'gemma')}
    lk['prep'] = dict(scenes=sha(R30 / 'results/prep30_scenes.json'), **{f'gate_{m}': sha(R30 / f'results/prep30_gate_{m}.json') for m in ('qwen3_32b', 'gemma')},
                      p1a_train=sha(R30 / 'results/p1a_train.json'))
    dump(OUT, lk); print('locked', json.dumps(dict(gates=lk['gates'], data=lk['data']))[:800], flush=True)


if __name__ == '__main__':
    main()
