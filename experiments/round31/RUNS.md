# Round 31 runs (2026-12-14)

All Python ran through `sbatch` + `srun` (B300q, one GPU per job, at most two at once; CPU steps on B300q while defq is down, user
approval 2026-12-13). Logs: `experiments/round31/logs/<job>.out` (GPU) and `paper/logs/<job>.out` (CPU steps, not committed).

| job | what | state | elapsed |
| --- | --- | --- | --- |
| 81912 | posthoc31.py (section 1, post hoc) | completed | 0:07 |
| 81913 | prep31 --part scenes (tokenizers, audits) | completed | 0:46 |
| 81917 | prep31 gate + encode (Qwen3), a31 run --smoke (dev31) | completed | 6:15 |
| 81918 | prep31 gate + encode (Gemma), bcheck, a31 run --smoke | completed | 4:38 |
| 81919 | test31.py (unit tests) | completed | 0:07 |
| 81920 / 81921 | a31 repeat --smoke (Qwen3 / Gemma) | completed | 7:36 / 8:10 |
| 81922 | a31 analyze --smoke | failed (KeyError 'clean'; fixed before the lock, DEVIATIONS 3) | 0:07 |
| 81923 | a31 analyze --smoke (rerun) | completed | 0:07 |
| 81924 | lock31.py (protocol.json) | completed | 0:07 |
| 81925 | a31 run + repeat (Qwen3, conf31) | completed | 31:58 |
| 81926 | a31 run + repeat (Gemma, conf31), b31 run | completed | 45:12 |
| 81928 | a31 analyze | completed | 0:09 |
| 81929 / 81930 | b31 analyze, ledger31, r31_audit; diag31 | completed | 0:04 / 0:13 |
| 81931-81952 | paper v3 generation, builds and checks (final: 81952) | completed | about 25 min in total |

GPU experiment jobs: about 1.74 GPU hours; CPU-on-B300q steps: about 0.45 hours. No technical reruns of confirmation decodes.

## Reproduce (from the worktree root)

```bash
STEPS="experiments/round31/posthoc31.py" sbatch --export=ALL experiments/round31/paper_b300.slurm
PHASE=prep31 ARGS="--part scenes" sbatch --export=ALL experiments/round31/job_gpu.slurm
STEPS="prep31.py --part gate --model qwen3_32b;prep31.py --part encode --model qwen3_32b" sbatch --export=ALL experiments/round31/job_steps.slurm
STEPS="prep31.py --part gate --model gemma;prep31.py --part encode --model gemma;prep31.py --part bcheck" sbatch --export=ALL experiments/round31/job_steps.slurm
# protocol.json is write-once (lock31.py refuses to overwrite)
STEPS="a31.py --part run --model qwen3_32b;a31.py --part repeat --model qwen3_32b" sbatch --export=ALL experiments/round31/job_steps.slurm
STEPS="a31.py --part run --model gemma;a31.py --part repeat --model gemma;b31.py --part run" sbatch --export=ALL experiments/round31/job_steps.slurm
STEPS="experiments/round31/a31.py --part analyze;experiments/round31/b31.py --part analyze;experiments/round31/ledger31.py;experiments/round31/diag31.py;paper/scripts/r31_audit.py" sbatch --export=ALL experiments/round31/paper_b300.slurm
```

Paper: the order in `paper/REPRODUCE.md` (generated), then `experiments/round31/v3/`.
