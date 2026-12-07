"""v14 paper ledger files (CPU; LEAD_ROUND18 section 4 items 1-2, carried over as B54 in LEAD_ROUND19).
- results/predictions.json, in the format of v13 (tests, gate, descriptive, counts, n_tests): one entry per locked test with verdict,
  detail, expected, cls (as expected / against expectation / no expectation; a mixed verdict where the plan named an expectation counts
  against), expected_source (line numbers in paper/PLAN_v14.md), and the per-seed or per-unit values. All values are read from the result
  files (analysis14.json, au/wl2/aut/lc2a/lc2b_<bb>.json, g14_0*_*.json); nothing is typed in.
- protocol_lock.json: the commit of tag v14-lock and the sha256 of protocol.json (unchanged since the lock), as v13.
- run_ledger.json: every sacct job of this user named compmech14* (pre-lock, post-lock, cancelled and failed; GPU and CPU), in the format
  of v13 (unit, lane, job_id, name, state, elapsed_s, gpus, gpu_hours = elapsed_s x gpus / 3600, alloc_tres, partition, node, start, end);
  budget 9 GPU h (PLAN v14); total_gpu_hours = sum.
Run with sbatch + srun from the repository root."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from symutil import require_slurm, read          # noqa: E402

R = ROOT / 'results'
BB = ('bart', 't5')
PLAN = 'paper/PLAN_v14.md'
SRC = {'AU/bart/hour': f'{PLAN}:80-81 (locked as written, {PLAN}:181-182)', 'AU/t5/month': f'{PLAN}:80,82 (locked as written, {PLAN}:181-182)',
       'WL2-ws/bart/month': f'{PLAN}:92 (locked as written, {PLAN}:181-182)', 'WL2-ws/t5/month': f'{PLAN}:92 (locked as written, {PLAN}:181-182)',
       'LC2a': f'{PLAN}:106', 'LC2b/S-RRR': f'{PLAN}:117'}
A_KEY = {'LC2b/S-RRR': 'LC2b S-RRR'}                # analysis14.json key where it differs
CLS = {'as expected': 'as expected', 'against': 'against expectation', 'none': 'no expectation'}

# job units by job id (from the job logs in logs/<id>.out)
UNIT = {77434: 'seed registry (pre-lock)', 77435: 'timing (pre-lock)', 77436: 'timing (pre-lock)', 77438: 'train14 AU BART hour 1200 updates (pre-lock, not admitted)',
        77439: 'LC2 inventory (pre-lock)', 77441: 'train14 AU and WL2 T5Gemma (pre-lock)', 77449: 'train14 AU BART hour 2400 updates and WL2 BART (pre-lock)',
        77469: 'train14 T5Gemma (pre-lock)', 77470: 'DRE / SM smoke tests and pre-check BART (pre-lock)', 77471: 'DRE / SM smoke tests and pre-check T5Gemma (pre-lock)',
        77483: 'summary14 (pre-lock)', 77494: 'run14 --resolve (pre-lock, failed)', 77495: 'run14 --resolve (pre-lock)', 77498: 'lock14',
        77499: 'G14-0', 77500: 'G14-0', 77504: 'runs (cancelled after G14-0 failed)', 77505: 'runs (cancelled after G14-0 failed)',
        77506: 'diag14_gate (failed)', 77507: 'diag14_gate', 77518: 'G14-0 retest (base operator, DEVIATIONS 9)',
        77520: 'WL2, AU, AU-train, LC2 (b) S-RRR, LC2 (a), DRE, SM, LC2 (b) rest', 77521: 'WL2, AU, AU-train, LC2 (b) S-RRR, LC2 (a), DRE, SM, LC2 (b) rest',
        77547: 'analyze14 (failed: submitted from the wrong directory)', 77548: 'analyze14 (failed, DEVIATIONS 11)', 77549: 'analyze14',
        77554: 'LC2 (b) rerun of 6 BART Table-1 C3-U4 units (DEVIATIONS 10)', 77556: 'analyze14'}
LANE = {77520: 'A', 77521: 'B'}


def run_ledger():
    out = subprocess.run(['sacct', '-u', os.environ['USER'], '-S', '2026-12-07T00:00', '-X', '-n', '-P', '-o',
                          'JobID,JobName,State,ElapsedRaw,AllocTRES,Partition,NodeList,Start,End'], capture_output=True, text=True, check=True).stdout
    jobs = []
    for line in out.splitlines():
        jid, name, state, el, tres, part, node, start, end = line.split('|')
        if not name.startswith('compmech14') or state.startswith('RUNNING') or state == 'PENDING': continue
        g = [int(x.split('=')[1]) for x in tres.split(',') if x.startswith('gres/gpu=')]; gpus = g[0] if g else 0
        jobs.append(dict(unit=UNIT.get(int(jid), name), lane=LANE.get(int(jid), '-'), job_id=jid, name=name, state=state, elapsed_s=int(el), gpus=gpus,
                         gpu_hours=int(el) * gpus / 3600, alloc_tres=tres, partition=part, node=node, start=start, end=end))
    jobs.sort(key=lambda j: int(j['job_id']))
    unl = [j['job_id'] for j in jobs if int(j['job_id']) not in UNIT]
    assert not unl, f'jobs without a unit: {unl}'
    led = dict(budget_gpu_hours=9, jobs=jobs, total_gpu_hours=sum(j['gpu_hours'] for j in jobs))
    (ROOT / 'run_ledger.json').write_text(json.dumps(led, indent=1) + '\n')
    return led




def protocol_lock():
    """protocol_lock.json as v13's: lock_commit = the commit tag v14-lock points to; protocol_sha256 of protocol.json, asserted unchanged since the lock."""
    import hashlib
    lock = subprocess.run(['git', 'rev-list', '-n', '1', 'v14-lock'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    ps = hashlib.sha256((ROOT / 'protocol.json').read_bytes()).hexdigest()
    at_lock = subprocess.run(['git', 'show', f'{lock}:experiments/composability_mechanisms_v13/protocol.json'], cwd=ROOT, capture_output=True, check=True).stdout
    assert hashlib.sha256(at_lock).hexdigest() == ps, 'protocol.json changed since the lock'
    (ROOT / 'protocol_lock.json').write_text(json.dumps(dict(lock_commit=lock, protocol_sha256=ps), separators=(',', ':')))
    return lock
def seed_entry(bb, kind, k, e):
    """per-seed values of an AU or WL2 editor: per path R_1, R_2N with n and the world interval of analysis14, D, admitted, updates."""
    I = read(R / 'analysis14.json')['intervals'][f'{kind}/{bb}/{k}']
    o = dict(admitted=e['admitted'], updates=e.get('updates') or read(R / f'train14/{k}.json')['updates'],
             D=e['chains']['D'])
    for p in ('plus', 'minus', 'alt'):
        c = e['chains'][p]; iv = I[p if kind == 'wl2' else f'{p}_2N']
        o[p] = dict(value=c['R2N'], n=iv['n'], ci95=iv['ci95'], interval=iv['interval'], R1=c['R1'])
        if kind == 'au': o[p]['R4N'] = c['R4N']
    if kind == 'wl2': o['in_plane'] = e['wl']['slot_in_plane']
    return o


def main():
    require_slurm()
    A = read(R / 'analysis14.json'); V = A['verdicts']
    tests = {}
    for bb, cell in (('bart', 'AU/bart/hour'), ('t5', 'AU/t5/month')):
        v = V[cell]; au = read(R / f'au_{bb}.json'); aut = read(R / f'aut_{bb}.json')
        seeds = {k: seed_entry(bb, 'au', k, e) for k, e in au['editors'].items()}
        for k in seeds: seeds[k]['train_alt_R2N'] = aut['editors'][k]['R2N_alt']; seeds[k]['train_alt_ci'] = A['aut'][bb]['editors'][k]['train_alt_ci']
        tests[cell] = dict(verdict=v['verdict'], detail={q: v[q] for q in ('verdict', 'admitted', 'alt_ge_090', 'alt_le_050')}, expected=v['expected'],
                           cls=CLS[v['judged']], expected_source=SRC[cell], seeds=seeds,
                           reference_alt_v13=au['reference_alt_v13'], train_worlds=dict(chains=len(aut['chains']), distinct_worlds=aut['distinct_worlds']))
    for bb in BB:
        cell = f'WL2-ws/{bb}/month'; v = V[cell]; w = read(R / f'wl2_{bb}.json')
        seeds = {k: seed_entry(bb, 'wl2', k, e) for k, e in w['editors'].items() if k.startswith('WL2-ws')}
        tests[cell] = dict(verdict=v['verdict'], detail={q: v[q] for q in ('verdict', 'admitted', 'stay_seeds', 'leave_seeds')}, expected=v['expected'],
                           cls=CLS[v['judged']], expected_source=SRC[cell], seeds=seeds,
                           start_base_operator={p: w['rrr16']['chains'][p]['R2N'] for p in ('plus', 'minus', 'alt')})
    v = V['LC2a']; U = {}
    for bb in BB: U.update(read(R / f'lc2a_{bb}.json')['units'])
    tests['LC2a'] = dict(verdict=v['verdict'], detail={q: v[q] for q in ('verdict', 'units', 'R4N_ge_090', 'by_family', 'check_mismatches')}, expected=v['expected'],
                         cls=CLS[v['judged']], expected_source=SRC['LC2a'],
                         units={k: dict(family=x['family'], R_2N=x['R_2N'], R_4N=x['R_4N'], R_4N_latent=x['R_4N_latent'], stored_R2N=x['stored_R2N'], n=x['n'])
                                for k, x in sorted(U.items())})
    v = V['LC2b S-RRR']; B = {}
    for bb in BB: B.update(read(R / f'lc2b_{bb}.json')['units'])
    tests['LC2b/S-RRR'] = dict(verdict=v['verdict'], detail={q: v[q] for q in ('verdict', 'units', 'below_090')}, expected=v['expected'], cls=CLS[v['judged']],
                               expected_source=SRC['LC2b/S-RRR'],
                               units={k: dict(R_2N=x['R_2N'], R_4N=x['R_4N'], R_10N=x['R_10N'], n=x['n']) for k, x in sorted(B.items()) if x['locked']})
    assert set(tests) == set(SRC)
    g = {bb: read(R / f'g14_0_{bb}.json') for bb in BB}; gb = read(R / 'g14_0b_t5.json')
    gate = dict(G14_0=g, G14_0_retest_t5_hour=dict(gb, note='DEVIATIONS 9: the plan named the gate operator RRR-16; the base operator on T5Gemma hour is RRR-32. '
                                                         'Retest with the base operator, same worlds, paths, steps and threshold; the rank-16 result is kept as descriptive.'),
                holds=all(g[bb]['R2N'][k] >= .95 for bb in BB for k in g[bb]['R2N'] if not (bb == 't5' and k.startswith('hour/'))) and gb['holds'])
    W = {bb: read(R / f'wl2_{bb}.json') for bb in BB}
    desc = {'WL2-id': {bb: {k: {p: e['chains'][p]['R2N'] for p in ('plus', 'minus', 'alt')} | dict(D=e['chains']['D']) for k, e in W[bb]['editors'].items() if k.startswith('WL2-id')} for bb in BB},
            'AU-train': A['aut'], 'SIM-vs-DEC': A['sim_vs_dec'], 'LC2b': A['lc2b_descriptive'],
            'DRE': {bb: f'results/dre_{bb}.json' for bb in BB}, 'SM': {bb: f'results/sm_{bb}.json' for bb in BB}}
    counts = {c: sum(1 for t in tests.values() if t['cls'] == c) for c in CLS.values()}
    counts['mixed (listed separately; counted in its class above)'] = sum(1 for t in tests.values() if t['verdict'] == 'mixed')
    P = dict(tests=tests, gate=gate, descriptive=desc, counts=counts, n_tests=len(tests))
    (R / 'predictions.json').write_text(json.dumps(P, indent=1) + '\n')
    led = run_ledger(); lock = protocol_lock()
    print('tests', len(tests), 'counts', counts, 'gate holds', gate['holds'], flush=True)
    print('jobs', len(led['jobs']), 'gpu jobs', sum(j['gpus'] > 0 for j in led['jobs']), 'total GPU h', round(led['total_gpu_hours'], 4), 'lock', lock, flush=True)


if __name__ == '__main__':
    main()
