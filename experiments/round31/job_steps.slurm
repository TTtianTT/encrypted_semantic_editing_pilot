#!/bin/bash
# Round 31 GPU job running several "script args" steps in order (';'-separated STEPS, paths relative to experiments/round31), one GPU.
#SBATCH --job-name=r31s
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --partition=B300q
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=96G
#SBATCH --output=experiments/round31/logs/%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
MAIN=/dataset1/zailong/workspace/encrypted_semantic_editing_pilot
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
IFS=';' read -ra ST <<< "${STEPS:?}"
for s in "${ST[@]}"; do
  s="$(echo "$s" | xargs)"; [ -z "$s" ] && continue
  echo "=== STEP $s ($(date +%T))"
  srun "$MAIN/.venv/bin/python" experiments/round31/$s
done
echo "=== DONE ($(date +%T))"
