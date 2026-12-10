#!/bin/bash
#SBATCH --job-name=r27-cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --partition=defq
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --output=experiments/round27/logs/%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
MAIN=/dataset1/zailong/workspace/encrypted_semantic_editing_pilot
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
srun "$MAIN/.venv/bin/python" "experiments/round27/${PHASE:?}.py" ${ARGS:-}
