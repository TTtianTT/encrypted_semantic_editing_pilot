#!/bin/bash
# Round 29 locks (PLAN.md): bash experiments/round29/lock29.sh A|A2|B|C "<models joined by +>"
# Shell (sha256sum + jq) because defq (CPU partition) is down and no Python runs on the login node. Writes protocol_<unit>.json once:
# rules / hypotheses (PLAN sections 2.6, 3.5, 4.4, 7), gate decisions, SHA-256 of the data, latents, fits and editors that the confirmation
# jobs assert, and the SHA-256 of every source file here and in ../round27 (imported read-only).
set -euo pipefail
cd "$(dirname "$0")"
U=${1:?unit}; MODELS=${2:-}; OUT=protocol_${U}.json
[ -e "$OUT" ] && { echo "$OUT exists: a lock is written once"; exit 1; }
hashes() { for f in "$@"; do jq -n --arg k "$f" --arg v "$(sha256sum "$f" | cut -d' ' -f1)" '{($k): $v}'; done | jq -s 'add // {}'; }
SRC=$(hashes $(ls *.py *.sh *.slurm PLAN.md | sort) $(ls ../round27/*.py ../round27/*.slurm ../round27/*.sh | sort))
NOW=$(date -u +%Y-%m-%dT%H:%M:%S+00:00)
chk() { [ "$(sha256sum "$1" | cut -d' ' -f1)" = "$2" ] || { echo "sha mismatch $1"; exit 1; }; }
HYP_A='{
 "A1": {"claim": "reuse gap (primary)", "rule": "Delta_s = M1(S-RRR-(N-1)) - M1(C1 seed s), plus path step 1; holds if Delta_s >= 0.50 in >= 2 of 3 seeds and the two-level bootstrap 95% CI lower bound of the seed mean > 0; fails if Delta_s <= 0.20 in >= 2 of 3 seeds; else intermediate", "expectation": "holds"},
 "A2": {"claim": "decodable but not usable (C1)", "rule": "among C1 seeds with step-1 COPY >= 0.90: joint LK <= 0.20 in more than half; none: not evaluable", "expectation": "holds"},
 "A3": {"claim": "S-RRR-(N-1) usable", "rule": "M1_1 >= 0.90 and Mbar_2N >= 0.90", "expectation": "holds"},
 "A4": {"claim": "C3-U4 usable", "rule": "M1_1 >= 0.90 in >= 2 of 3 seeds", "expectation": "holds"},
 "A5": {"claim": "S-RRR-(N-2) usable once, not composable", "rule": "M1_1 >= 0.90 and Mbar_2N <= 0.20", "expectation": "holds"},
 "A6": {"claim": "counterfactual direction (S-RRR-(N-1))", "rule": "CF = joint LK correct at plus step 1 and at minus step 1 >= 0.90", "expectation": "holds"}}'
MEAS_A='{"M1_k": "COPY, LKA and LKB all correct from the same vector h_k", "Mbar_k": "M1 correct at every step 1..k", "J_k": "COPY, PREV, NEXT all correct at every step 1..k",
 "CF": "joint LK at plus step 1 and minus step 1", "statistics": "two-level bootstrap (seeds, then worlds shared across editors), 2000 resamples, seed 2903; raw k/n; per seed",
 "subsets": "paired COPY-correct subset (S-RRR-(N-1) and C1 seed s); oracle-solvable subset (oracle k=1 joint LK); auxiliary"}'
case $U in
A|A2)
  DATA='{}'; EDS='{}'
  for m in ${MODELS//+/ }; do
    G=results/a29_gate_$m.json
    for d in $(jq -r '.domains | keys[]' $G); do
      if [ $U = A ]; then lat=$(jq -r ".domains.$d.confirm29_latents_sha256" $G); chk local/a29_${m}_${d}_confirm29.pt $lat
        ed=$(jq --arg d $d '.domains[$d] | {layer, fits_sha256, editors: (.editors | with_entries(select(.key | startswith("C1P") | not)) | map_values({sha256, updates, admitted, dev: .dev.rate}))}' ../round27/results/e1_prep_$m.json)
      else lp=$(jq -r ".domains.$d.l_prime" $G); [ "$lp" = null ] && continue
        P=results/a2_prep_$m.json; lat=$(jq -r ".domains.$d.latents_sha256.confirm29" $P); chk local/a2_${m}_${d}_confirm29.pt $lat
        for p in $(jq -r ".domains.$d.editors[].path" $P); do chk "$p" "$(jq -r --arg p "$p" ".domains.$d.editors[] | select(.path == \$p) | .sha256" $P)"; done
        ed=$(jq --arg d $d '.domains[$d] | {layer, fits_sha256, latents_sha256, srrr_dev_single, editors: (.editors | map_values({sha256, updates, admitted, dev: .dev.rate}))}' $P); fi
      gs=$(jq --arg d $d '.domains[$d] | {layer, l_prime, task, passes, gate: (.gate | map_values(map_values(.rate? // .))), token_check: (.token_check | map_values(.passes)), sweep_l_prime_rule: .sweep.rule}' $G)
      DATA=$(jq -n --argjson D "$DATA" --arg m $m --arg d $d --arg lat $lat --arg w "$(sha256sum data/$d/worlds.jsonl | cut -d' ' -f1)" --argjson g "$gs" \
             '$D | .[$m][$d] = {confirm29_latents_sha256: $lat, worlds_sha256: $w, gate: $g}')
      EDS=$(jq -n --argjson E "$EDS" --arg m $m --arg d $d --argjson e "$ed" '$E | .[$m][$d] = $e')
    done
  done
  PLANREF=$([ $U = A ] && echo "experiments/round29/PLAN.md sections 2 and 7 (Amendment 1: cells failing the gate are descriptive)" || echo "experiments/round29/PLAN.md section 7.3 (A' at l')")
  jq -n --arg now "$NOW" --arg u $U --arg plan "$PLANREF" --argjson data "$DATA" --argjson eds "$EDS" --argjson hyp "$HYP_A" --argjson meas "$MEAS_A" --argjson src "$SRC" \
    '{locked: true, created: $now, unit: $u, plan: $plan, split: "confirm29", data: $data, editors: $eds, hypotheses: $hyp, measures: $meas,
      paths: "plus k = 1..2N (COPY PREV NEXT LKA LKB; + P2 M2 at k = 1), minus k = 1 (all seven tasks); controls: unedited, in-place refill, true target input (+1, -1), oracle patch (plus every k, minus k = 1)",
      evaluability: "a (model, domain) cell whose gate task is null is decoded descriptively; its A1-A6 verdicts are reported as descriptive (PLAN 2.4 and 7.1)",
      sources: $src}' > "$OUT" ;;
B)
  T=results/b29_train.json; for p in $(jq -r '.editors[].checkpoints[].path' $T); do chk "$p" "$(jq -r --arg p "$p" '.editors[].checkpoints[] | select(.path == $p) | .sha256' $T)"; done
  G=results/a29_gate_gemma.json
  jq -n --arg now "$NOW" --argjson T "$(cat $T)" --arg lat "$(jq -r .domains.weekday.confirm29_latents_sha256 $G)" --arg w "$(sha256sum data/weekday/worlds.jsonl | cut -d' ' -f1)" --argjson src "$SRC" \
    '{locked: true, created: $now, unit: "B", plan: "experiments/round29/PLAN.md section 3 and 7.4", split: "confirm29", model: "gemma", domain: "weekday", layer: $T.layer,
      data: {gemma: {weekday: {confirm29_latents_sha256: $lat, worlds_sha256: $w}}},
      arms: $T.arms, seeds: $T.seeds, updates: $T.updates, checkpoints: $T.checkpoints, primary_checkpoint: 1200,
      editors: ($T.editors | map_values(.checkpoints | map_values({sha256, path, dev_single, dev_single_plus, dev_R4_plus, cost, gpu_seconds, peak_memory_gb}))),
      estimands: {state_h1: "C3 - C1", state_h4: "C3-U4 - C1-U4", interaction: "(C3-U4 - C1-U4) - (C3 - C1)", unroll_ce: "C1-U4 - C1", unroll_l2: "C3-U4 - C3", replication: "C3-U4 - C1"},
      primary_outcome: "J_2N (plus path: COPY, PREV, NEXT correct at every step 1..2N); M1 and LK descriptive at layer 10 (PLAN 7.4: oracle joint LK 0.00 there)",
      secondary: ["R_1, R_2, R_2N plus and minus", "COPY / PREV / NEXT per step", "Mbar_2N", "J_2N minus", "600-update checkpoint"],
      rule: {positive: "seed-mean >= 0.20, two-level bootstrap 95% CI lower bound > 0, > 0 in >= 2 of 3 seeds", null: "|mean| < 0.10 and CI inside (-0.20, 0.20)", negative: "mirror of positive", inconclusive: "otherwise"},
      hypotheses: {"H-state": "state effect positive at both horizons", "H-unroll": "state effect null at both horizons and unroll_ce positive", "H-joint": "state effect positive only at horizon 1-4 with a positive interaction", "H-other": "anything else"},
      expectations: {replication: "C3-U4 - C1 positive on J_2N (round 27)", decomposition: null},
      statistics: "two-level bootstrap (seeds 90-92 paired across arms, then worlds shared), 2000 resamples, seed 2903; no multiplicity adjustment",
      sources: $src}' > "$OUT" ;;
C|C2)
  F=results/c29_fit.json; chk local/c29_fits.pt "$(jq -r .fits_sha256 $F)"
  if [ $U = C ]; then SP=confirm29; DSHA=$(jq .confirm29_sha256 $F); PL="experiments/round29/PLAN.md section 4"; else SP=confirm7; PL="experiments/round29/PLAN.md sections 4 and 8 (Amendment 2: confirm7, reconstruction gate >= 0.95)"
    V7=$(cd ../../.. && pwd)/experiments/composability_mechanisms_v6/local; DSHA=$(hashes $(for s in $(seq 0 11); do echo $V7/bart_month_confirm7_t0_s$s.pt; done)); fi
  jq -n --arg now "$NOW" --argjson F "$(cat $F)" --argjson src "$SRC" --arg u $U --arg sp $SP --arg pl "$PL" --argjson dsha "$DSHA" \
    '{locked: true, created: $now, unit: $u, plan: $pl, backbone: "bart", domain: "month", split: $sp, fits_sha256: $F.fits_sha256,
      data_sha256: $dsha, reconstruction_gate: "unedited reconstruction of every (world, state) >= 0.95 (C2 only; Amendment 2)", maps: ($F.maps | map_values({kind, nxt, r_min})), synthetic_C1: $F.synthetic.C1_holds,
      ranks_decoded: {shift: "4..12", perm: "max(4, r_min - 2)..12"}, steps: 24, starts: "every state of every confirm29 world",
      hypotheses: {C1: {rule: "synthetic exact: residual < 1e-8 iff r >= N - gcd(N, s) (every s and permutation)", expectation: "holds", status: "computed before the lock (synthetic only)"},
                   C2: {rule: "r_dec(5) > r_dec(6) and r_dec(1) > r_dec(6); r_dec(s) = smallest decoded rank with trajectory accuracy >= 0.90 at k = 24 and at k = 2 N / gcd(N, s); none counts as > 12", expectation: "holds"},
                   C3: {rule: "r_dec(s) = r_min(s) per s", expectation: null}},
      measures: {fit: "relative residual ||T(X) - X_target||^2 / ||X_target - X||^2 (train, confirm29)", latent: "nearest clean slot code of the same world", decoded: "Ev.score success, trajectory"},
      sources: $src}' > "$OUT" ;;
*) echo "unknown unit $U"; exit 1 ;;
esac
jq -c '{unit, created, plan}' "$OUT"
