# Round 29: reproduction

Plan and amendment: `PLAN.md`. Locks: `protocol_A.json`, `protocol_A2.json`, `protocol_B.json` and `protocol_C.json`. Each is written once by `lock29.sh` and committed before its unit decodes any confirmation world.

## Rules
Run every command from the worktree root.
- GPU jobs use B300q with `--gres=gpu:1`, at most two GPUs at once (`gpu_guard.sh`).
- CPU jobs use `job_cpu.slurm` on defq.
- No Python runs on the login node.

## Order

```bash
G=experiments/round29/job_gpu.slurm; C=experiments/round29/job_cpu.slurm
# A: gate (dev) and Amendment-1 sweep, then the A' preparation at l'
PHASE=a29 ARGS="--part gate --model gemma --domains weekday+month" sbatch --export=ALL $G
PHASE=a29 ARGS="--part gate --model qwen3_32b --domains weekday" sbatch --export=ALL $G
PHASE=a29 ARGS="--part prep2 --model gemma --domains weekday+month" sbatch --export=ALL $G
# B: smoke test, then training (before protocol_B)
PHASE=b29 ARGS="--part train --smoke" sbatch --export=ALL $G
PHASE=b29 ARGS="--part train" sbatch --export=ALL $G
# C: synthetic check, BART confirm29 encodings, fits and a train-world smoke decode (before protocol_C)
PHASE=c29 ARGS="--part fit" sbatch --export=ALL $G
# locks (shell; commit each one before the matching run)
bash experiments/round29/lock29.sh A gemma+qwen3_32b
bash experiments/round29/lock29.sh A2 gemma
bash experiments/round29/lock29.sh B
bash experiments/round29/lock29.sh C
# confirmation runs (each ends with its analysis)
PHASE=a29 ARGS="--part run --model gemma --domains weekday+month" sbatch --export=ALL $G
PHASE=a29 ARGS="--part run --model gemma --domains weekday+month --variant A2" sbatch --export=ALL $G
PHASE=a29 ARGS="--part run --model qwen3_32b --domains weekday" sbatch --export=ALL $G
PHASE=b29 ARGS="--part run" sbatch --export=ALL $G
PHASE=c29 ARGS="--part run" sbatch --export=ALL $G
# D (post hoc, CPU), figures and tables
PHASE=d29 sbatch --export=ALL $C
PREVIEW_DIR=<scratch> PHASE=make29 sbatch --export=ALL $C
```

## Files

| unit | results | per-world raw records |
|---|---|---|
| A | `results/a29_gate_<model>.json`, `results/a29_verdicts_<tag>.json` | `results/a29_run_<tag>.json.gz` (every decoded text, parsed answer and class) |
| B | `results/b29_train.json` (cost per arm), `results/b29_verdicts.json` | `results/a29_run_b29.json.gz` |
| C | `results/c29_fit.json`, `results/c29_verdicts.json` | `results/c29_run.json.gz` (per-chain trajectory end) |
| D | `results/d29.json` | — |

- Data: `data/<d>/worlds.jsonl` and `provenance.json` (overlap with history).
- Editors, latents and fits are in `local/` (gitignored); their SHA-256 values are in the result and protocol files.
- The statistics are in `lib29.boot2` and `lib29.boot1` (two-level and world bootstrap) and in each unit's `analyze` part.
