"""v13 paper ledger files (CPU; LEAD_ROUND13 B45), as v12's (composability_mechanisms_v11 DEVIATIONS 26):
- run_ledger.json: every sacct job of this user whose name starts with c13 (pre-lock and post-lock, GPU and CPU), in the format of v11/v12
  (unit, lane, job_id, name, state, elapsed_s, gpus, gpu_hours = elapsed_s x gpus / 3600, alloc_tres, partition, node, start, end);
  budget 8 GPU h (PLAN v13); total_gpu_hours = sum.
- protocol_lock.json: lock_commit = the commit tag v13-lock points to, protocol_sha256 = sha256 of protocol.json (unchanged since the lock).
Run with sbatch + srun from the repository root (require_slurm)."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UNIT = {'c13-seeds': 'seed registry (pre-lock)', 'c13-ws-bart': 'ws_train (pre-lock)', 'c13-ws-t5a': 'ws_train (pre-lock)', 'c13-ws-t5b': 'ws_train (pre-lock)',
        'c13-ws-t5c': 'ws_train (pre-lock)', 'c13-ws-t5d': 'ws_train (pre-lock)', 'c13-lcinv': 'lc_inventory (pre-lock)', 'c13-lccheck': 'lc_check (pre-lock, CPU attempt)',
        'c13-lcpre': 'lc_precheck (pre-lock)', 'c13-smokeA': 'smoke tests, LC check, pre-check (pre-lock)', 'c13-smokeB': 'smoke tests, LC check, pre-check (pre-lock)',
        'c13-preT5': 'pre-check (pre-lock)', 'c13-altinv': 'ALT record coverage (pre-lock)', 'c13-lock': 'lock13', 'c13-g0-bart': 'G13-0', 'c13-g0-t5': 'G13-0',
        'c13-ws-t5': 'WS confirmation chains', 'c13-lc-bart': 'LC', 'c13-wss': 'WSS', 'c13-wscref': 'WSC-ref (descriptive)', 'c13-seq-t5': 'LC, RC, ALT',
        'c13-seq-bart': 'RC, ALT', 'c13-analyze': 'analyze13'}
POST = 77350          # the lock job; c13-ws-bart before it is training, after it the WS confirmation chains


def unit(jid, name):
    if name == 'c13-ws-bart': return 'ws_train (pre-lock)' if int(jid) < POST else 'WS confirmation chains'
    return UNIT.get(name, name)


def lane(name):
    return 'A' if 'bart' in name else 'B' if 't5' in name.lower() else '-'


def main():
    assert os.environ.get('SLURM_JOB_ID') and os.environ.get('SLURM_STEP_ID'), 'Use sbatch + srun'
    out = subprocess.run(['sacct', '-u', os.environ['USER'], '-S', '2026-12-06T00:00', '-X', '-n', '-P', '-o',
                          'JobID,JobName,State,ElapsedRaw,AllocTRES,Partition,NodeList,Start,End'], capture_output=True, text=True, check=True).stdout
    jobs = []
    for line in out.splitlines():
        jid, name, state, el, tres, part, node, start, end = line.split('|')
        if not name.startswith('c13') or state.startswith('RUNNING') or state == 'PENDING': continue
        g = [int(x.split('=')[1]) for x in tres.split(',') if x.startswith('gres/gpu=')]; gpus = g[0] if g else 0
        jobs.append(dict(unit=unit(jid, name), lane=lane(name), job_id=jid, name=name, state=state, elapsed_s=int(el), gpus=gpus, gpu_hours=int(el) * gpus / 3600,
                         alloc_tres=tres, partition=part, node=node, start=start, end=end))
    jobs.sort(key=lambda j: int(j['job_id']))
    led = dict(budget_gpu_hours=8, jobs=jobs, total_gpu_hours=sum(j['gpu_hours'] for j in jobs))
    (ROOT / 'run_ledger.json').write_text(json.dumps(led, indent=1) + '\n')
    lock = subprocess.run(['git', 'rev-list', '-n', '1', 'v13-lock'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    ps = hashlib.sha256((ROOT / 'protocol.json').read_bytes()).hexdigest()
    at_lock = subprocess.run(['git', 'show', f'{lock}:experiments/composability_mechanisms_v12/protocol.json'], cwd=ROOT, capture_output=True, check=True).stdout
    assert hashlib.sha256(at_lock).hexdigest() == ps, 'protocol.json changed since the lock'
    (ROOT / 'protocol_lock.json').write_text(json.dumps(dict(lock_commit=lock, protocol_sha256=ps), separators=(',', ':')))
    print('jobs', len(jobs), 'gpu jobs', sum(j['gpus'] > 0 for j in jobs), 'total GPU h', round(led['total_gpu_hours'], 4), 'lock', lock, flush=True)


if __name__ == '__main__':
    main()
