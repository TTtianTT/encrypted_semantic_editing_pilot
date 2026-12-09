"""v15 paper ledger files (CPU; LEAD_ROUND20 B60 items 1-3). results/predictions.json (analyze15) is read as is by
paper/scripts/predictions_table.py (v15_rows) and is not changed here.
- run_ledger.json: every sacct job of this user named compmech15* (pre-lock, post-lock, cancelled and failed; GPU and CPU), in the
  format of v14 (unit, lane, job_id, name, state, elapsed_s, gpus, gpu_hours = elapsed_s x gpus / 3600, alloc_tres, partition, node,
  start, end); budget 30 GPU h (PLAN v15); total_gpu_hours = sum. Jobs cancelled before they started have no start time and are not
  returned by sacct -S; they are queried by id (CANCELLED_UNSTARTED) and enter with 0 hours.
- protocol_lock.json: lock_commit (the commit of tag v15-lock) added to the keys lock15 wrote (protocol_sha256, plan_sha256); asserts
  that protocol.json is unchanged since the lock and that its sha256 is the one lock15 recorded.
Run with sbatch + srun."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from symutil import require_slurm, read          # noqa: E402

D = 'experiments/composability_mechanisms_v14'
CANCELLED_UNSTARTED = (77626, 77627, 77634)
# job units by job id (from sacct SubmitLine and the job logs)
UNIT = {77615: 'train15 BART (pre-lock; --parts truncated to sl, DEVIATIONS 1)', 77616: 'train15 T5Gemma (pre-lock; --parts truncated to sl, DEVIATIONS 1)',
        77620: 'DO gate Mistral-Small 24B (pre-lock)', 77621: 'DO gate Qwen3 32B (pre-lock)', 77622: 'DO gate Gemma 3 12B (pre-lock)', 77623: 'DO gate Gemma 2 2B (pre-lock)',
        77624: 'DO prep Mistral-Small 24B (pre-lock)', 77625: 'DO prep Gemma 2 2B (pre-lock)',
        77626: 'DO prep Gemma 3 12B (cancelled before start; resubmitted as 77633)', 77627: 'DO prep Qwen3 32B (cancelled before start)',
        77631: 'train15 BART SS, lambda grid, noise (pre-lock)', 77632: 'train15 T5Gemma SS, lambda grid, noise (pre-lock)', 77633: 'DO prep Gemma 3 12B (pre-lock)',
        77634: 'DO prep Qwen3 32B (cancelled before start; not entered, DEVIATIONS 5)',
        77684: 'DO latent pre-check Mistral-Small 24B (pre-lock)', 77685: 'DO latent pre-check Gemma 2 2B (pre-lock)', 77734: 'DO latent pre-check Gemma 3 12B (pre-lock)',
        77735: 'precheck15 (failed: syntax error, DEVIATIONS 2)', 78149: 'precheck15 (pre-lock)', 78150: 'lock15',
        78206: 'G15-0 BART', 78207: 'G15-0 T5Gemma', 78208: 'SL BART', 78209: 'SS BART', 78210: 'DO Mistral-Small 24B', 78211: 'DO Gemma 3 12B',
        78212: 'DO Gemma 2 2B (descriptive)', 78213: 'controls BART', 78214: 'SL T5Gemma', 78215: 'SS T5Gemma', 78216: 'controls T5Gemma',
        78218: 'tokenizer check (DEVIATIONS 4)', 78244: 'analyze15 (before the control jobs finished; superseded)', 78245: 'analyze15', 78246: 'report15'}
LANE = {78208: 'A', 78209: 'A', 78210: 'A', 78211: 'A', 78212: 'A', 78213: 'A', 78214: 'B', 78215: 'B', 78216: 'B'}
FMT = 'JobID,JobName,State,ElapsedRaw,AllocTRES,Partition,NodeList,Start,End'


def sacct(*args):
    return subprocess.run(['sacct', '-u', os.environ['USER'], '-X', '-n', '-P', '-o', FMT, *args], capture_output=True, text=True, check=True).stdout


def run_ledger():
    lines = sacct('-S', '2026-12-07T00:00').splitlines() + sacct('-j', ','.join(map(str, CANCELLED_UNSTARTED))).splitlines()
    jobs, seen = [], set()
    for line in lines:
        jid, name, state, el, tres, part, node, start, end = line.split('|')
        if not name.startswith('compmech15') or jid in seen or state.startswith('RUNNING') or state == 'PENDING': continue
        seen.add(jid)
        g = [int(x.split('=')[1]) for x in tres.split(',') if x.startswith('gres/gpu=')]; gpus = g[0] if g else 0
        jobs.append(dict(unit=UNIT.get(int(jid), name), lane=LANE.get(int(jid), '-'), job_id=jid, name=name, state=state, elapsed_s=int(el), gpus=gpus,
                         gpu_hours=int(el) * gpus / 3600, alloc_tres=tres, partition=part, node=node, start=start, end=end))
    jobs.sort(key=lambda j: int(j['job_id']))
    unl = [j['job_id'] for j in jobs if int(j['job_id']) not in UNIT]
    assert not unl, f'jobs without a unit: {unl}'
    miss = [j for j in UNIT if str(j) not in seen]
    assert not miss, f'units without a sacct job: {miss}'
    lock_at = read(ROOT / 'protocol.json')['locked_at'][:19]
    pre = sum(j['gpu_hours'] for j in jobs if j['start'] not in ('', 'None', 'Unknown') and j['start'] < lock_at)
    led = dict(budget_gpu_hours=30, jobs=jobs, total_gpu_hours=sum(j['gpu_hours'] for j in jobs), pre_lock_gpu_hours=pre,
               post_lock_gpu_hours=sum(j['gpu_hours'] for j in jobs) - pre, locked_at=lock_at)
    (ROOT / 'run_ledger.json').write_text(json.dumps(led, indent=1) + '\n')
    return led


def protocol_lock():
    lock = subprocess.run(['git', 'rev-list', '-n', '1', 'v15-lock'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    ps = hashlib.sha256((ROOT / 'protocol.json').read_bytes()).hexdigest()
    at_lock = subprocess.run(['git', 'show', f'{lock}:{D}/protocol.json'], cwd=ROOT, capture_output=True, check=True).stdout
    assert hashlib.sha256(at_lock).hexdigest() == ps, 'protocol.json changed since the lock'
    pl = read(ROOT / 'protocol_lock.json'); assert pl['protocol_sha256'] == ps, 'protocol_lock.json records another protocol'
    (ROOT / 'protocol_lock.json').write_text(json.dumps(dict(lock_commit=lock, **pl), indent=2) + '\n')
    return lock


def main():
    require_slurm()
    led = run_ledger(); lock = protocol_lock()
    print('jobs', len(led['jobs']), 'gpu jobs', sum(j['gpus'] > 0 for j in led['jobs']), 'total GPU h', round(led['total_gpu_hours'], 4),
          'pre', round(led['pre_lock_gpu_hours'], 4), 'post', round(led['post_lock_gpu_hours'], 4), 'lock', lock, flush=True)


if __name__ == '__main__':
    main()
