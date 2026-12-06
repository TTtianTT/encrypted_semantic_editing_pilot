#!/bin/bash
#SBATCH --job-name=compmech13seq
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --partition=B300q
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --output=experiments/composability_mechanisms_v12/logs/%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
IFS=";" read -ra ST <<< "${STEPS:?}"
for st in "${ST[@]}"; do echo "=== $st"; srun .venv/bin/python experiments/composability_mechanisms_v12/$st || echo "=== FAILED $st"; done
