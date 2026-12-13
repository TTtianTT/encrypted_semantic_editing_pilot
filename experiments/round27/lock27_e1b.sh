#!/bin/bash
# Shell twin of `lock27.py --unit E1b --models qwen3_32b` (round 28 B101), written because defq (the CPU partition that runs lock27.py) was
# down from 2026-12-11 14:08 (Jupyter node not responding) and no Python may run on the login node. Same fields as lock27.lock_e1b; the
# editor SHA-256 are re-checked against the files (as lock27.lock_e1 asserts); sources = SHA-256 of every *.py, *.slurm, *.sh here.
# Usage (worktree root): bash experiments/round27/lock27_e1b.sh qwen3_32b
set -euo pipefail
cd "$(dirname "$0")"
M=${1:?model}; OUT=protocol_E1b.json; PREP=results/e1_prep_${M}.json
[ -e "$OUT" ] && { echo "$OUT exists: a lock is written once"; exit 1; }
for p in $(jq -r '.domains[] | select(.stopped == null) | .editors[] | .path' "$PREP"); do
  want=$(jq -r --arg p "$p" '.domains[] | .editors[]? | select(.path == $p) | .sha256' "$PREP"); got=$(sha256sum "$p" | cut -d' ' -f1)
  [ "$want" = "$got" ] || { echo "sha mismatch $p"; exit 1; }
done
SRC=$( (ls *.py *.slurm *.sh | sort) | while read -r f; do jq -n --arg k "$f" --arg v "$(sha256sum "$f" | cut -d' ' -f1)" '{($k): $v}'; done | jq -s 'add')
jq --arg m "$M" --arg created "$(date -u +%Y-%m-%dT%H:%M:%S+00:00)" --argjson src "$SRC" '
{locked: true, created: $created, unit: "E1b",
 plan: "paper/LEAD_ROUND28.md section 5, B101 (second E1 model; prompts, gate and layer rule as E1)",
 split: "confirm7",
 models: {($m): (.domains | map_values(if .stopped then {stopped} else
   {layer, latents_sha256, fits_sha256, editors: (.editors | map_values({sha256, updates, admitted, dev: .dev.rate}))} end))},
 measures: {"R_k": "COPY trajectory success at step k (dlib.success at every step 1..k)",
            "U_k": "share of worlds whose PREV answer at step k (first state word) is pred(x0 + k) (per step, not a trajectory)",
            "source share": "PREV answer = pred(x0)", "echo share": "PREV answer = x0 + k", "other": "anything else, including no state word",
            "D": "step-1 share, among parsable COPY decodes, whose plane readout (do_sim.readout_fn on the layer-l latents) differs from the decoded state",
            "agreement": "per world, U_k correct vs R_k (trajectory), share equal"},
 paths: "one-way plus and one-way minus, 2N steps, every cell; the rules use the plus path",
 hypotheses: {"U1'"'"'": {editor: "S-RRR-(N-1)", rule: "plus path: U_1 >= 0.90 and trajectory share Ubar_2N >= 0.90 (worlds whose PREV answer is pred(x0 + k) at every step k = 1..2N)", expectation: "holds"},
              "U2": {editor: "C1 (seeds 87-89)", rule: "among the seeds with plus R_1 >= 0.90: U_1 <= 0.20 (plus) in a majority of them (more than half); no such seed: not evaluable", expectation: "holds",
                     descriptive: "source vs echo share of the wrong step-1 answers"},
              "U3": {editor: "C3-U4 (seeds 87-89)", rule: "plus path: U_1 >= 0.90 in >= 2 of 3 seeds", expectation: "holds"},
              "U5'"'"'": {editor: "S-RRR-(N-2)", rule: "plus path: trajectory share Ubar_2N <= 0.20", expectation: "holds"}},
 descriptive: ["U_{2N-1} (per step) for every cell", "NEXT accuracy (answer = x0 + k + 1) per step"],
 notes: ["Ubar_k replaces U_2N in U1 / U5 because at k = 2N the state answer equals the source answer (round-27 U5).",
         "Every trained seed counts in U3; U2 counts the seeds with plus R_1 >= 0.90 on the confirmation worlds.",
         "Written by lock27_e1b.sh (shell twin of lock27.py --unit E1b) while defq was down; same fields."],
 sources: $src}' "$PREP" > "$OUT"
jq -c '{unit, created, models}' "$OUT"
