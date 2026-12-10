"""v16 paper ledger files (CPU; LEAD_ROUND21 B65 item 2; same as ledger15.py of the fifteenth round). results/predictions.json
(analyze16) is read as is by paper/scripts/predictions_table.py (v16_rows) and is not changed here.
- run_ledger.json: every sacct job of this user named compmech16* (pre-lock, post-lock, failed; GPU and CPU), in the format of v14 and
  v15 (unit, lane, job_id, name, state, elapsed_s, gpus, gpu_hours = elapsed_s x gpus / 3600, alloc_tres, partition, node, start, end);
  budget 16 GPU h (PLAN v16 section 5); total_gpu_hours = sum. No compmech16 job was cancelled before it started.
- protocol_lock.json: lock_commit (the commit of tag v16-lock) added to the keys lock16 wrote (protocol_sha256, plan_sha256); asserts
  that protocol.json is unchanged since the lock and that its sha256 is the one lock16 recorded.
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

D = 'experiments/composability_mechanisms_v15'
# job units by job id (from the job logs and REPORT.md / DEVIATIONS.md)
UNIT = {78375: 'tokenizer check (failed in the descriptive CE check, DEVIATIONS 1)', 78376: 'tokenizer check (pre-lock)',
        78377: 'train16 T5Gemma: S and SS-P (pre-lock)', 78378: 'train16 BART: S and SS-P (pre-lock)',
        78379: 'DO gate and prep Mistral-Small 24B (pre-lock)', 78380: 'DO gate and prep Qwen3 32B (pre-lock)',
        78439: 'precheck16 before the Qwen3 prep finished (code check; superseded, DEVIATIONS 2)', 78474: 'precheck16 (pre-lock)', 78475: 'lock16',
        78480: 'G16-0 BART', 78481: 'G16-0 T5Gemma', 78482: 'DO confirm7 latent predictions Mistral-Small 24B', 78483: 'DO confirm7 latent predictions Qwen3 32B',
        78484: 'DO-M Mistral-Small 24B', 78485: 'SS-P BART', 78486: 'SS-P T5Gemma', 78487: 'DO-Q Qwen3 32B',
        78563: 'analyze16', 78564: 'report16 (superseded: section 2.4 domain names cut)', 78567: 'report16'}
LANE = {78484: 'A', 78487: 'A', 78485: 'B', 78486: 'B'}
FMT = 'JobID,JobName,State,ElapsedRaw,AllocTRES,Partition,NodeList,Start,End'


def sacct(*args):
    return subprocess.run(['sacct', '-u', os.environ['USER'], '-X', '-n', '-P', '-o', FMT, *args], capture_output=True, text=True, check=True).stdout


def run_ledger():
    lines = sacct('-S', '2026-12-09T00:00').splitlines()
    jobs, seen = [], set()
    for line in lines:
        jid, name, state, el, tres, part, node, start, end = line.split('|')
        if not name.startswith('compmech16') or jid in seen or state.startswith('RUNNING') or state == 'PENDING': continue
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
    led = dict(budget_gpu_hours=16, jobs=jobs, total_gpu_hours=sum(j['gpu_hours'] for j in jobs), pre_lock_gpu_hours=pre,
               post_lock_gpu_hours=sum(j['gpu_hours'] for j in jobs) - pre, locked_at=lock_at)
    (ROOT / 'run_ledger.json').write_text(json.dumps(led, indent=1) + '\n')
    return led


def protocol_lock():
    lock = subprocess.run(['git', 'rev-list', '-n', '1', 'v16-lock'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    ps = hashlib.sha256((ROOT / 'protocol.json').read_bytes()).hexdigest()
    at_lock = subprocess.run(['git', 'show', f'{lock}:{D}/protocol.json'], cwd=ROOT, capture_output=True, check=True).stdout
    assert hashlib.sha256(at_lock).hexdigest() == ps, 'protocol.json changed since the lock'
    pl = read(ROOT / 'protocol_lock.json'); assert pl['protocol_sha256'] == ps, 'protocol_lock.json records another protocol'
    (ROOT / 'protocol_lock.json').write_text(json.dumps(dict(lock_commit=lock, **{k: v for k, v in pl.items() if k != 'lock_commit'}), indent=2) + '\n')
    return lock


def main():
    require_slurm()
    led = run_ledger(); lock = protocol_lock()
    print('jobs', len(led['jobs']), 'gpu jobs', sum(j['gpus'] > 0 for j in led['jobs']), 'total GPU h', round(led['total_gpu_hours'], 4),
          'pre', round(led['pre_lock_gpu_hours'], 4), 'post', round(led['post_lock_gpu_hours'], 4), 'lock', lock, flush=True)


if __name__ == '__main__':
    main()
