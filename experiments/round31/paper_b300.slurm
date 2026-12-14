#!/bin/bash
# Round 31 (copy of round 30, COMPILE keeps main.aux for claim_table --aux): CPU-only paper steps on B300q while defq is down (user approval 2026-12-13). STEPS = ';'-separated "script [args]" (repo-relative),
# run in order with srun; a step named "COMPILE" runs tectonic in paper/ (keeps logs). Stops at the first failure.
#SBATCH --job-name=r31-paper
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --partition=B300q
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --output=paper/logs/%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
MAIN=/dataset1/zailong/workspace/encrypted_semantic_editing_pilot
export OMP_NUM_THREADS=4 PYTHONUNBUFFERED=1 MPLBACKEND=Agg
IFS=';' read -ra ST <<< "${STEPS:?}"
for s in "${ST[@]}"; do
  s="$(echo "$s" | xargs)"; [ -z "$s" ] && continue
  echo "=== STEP $s ($(date +%T))"
  if [ "$s" = COMPILE ]; then (cd paper && srun "$MAIN/../../envs/tectonic/bin/tectonic" --keep-logs --keep-intermediates main.tex); else srun "$MAIN/.venv/bin/python" $s; fi
done
echo "=== DONE ($(date +%T))"
