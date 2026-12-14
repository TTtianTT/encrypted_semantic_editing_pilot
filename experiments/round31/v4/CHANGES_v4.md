# Paper v4: changes from v3

No new experiment was run. There was no model inference, re-decoding, training or tuning, and no locked verdict changed. Everything
new is a post hoc, read-only re-scoring of saved round-31 texts, plus figure, ledger and text edits.

- v3: `experiments/round31/v3/paper_v3.pdf` (SHA-256 1b968599…), kept unchanged.
- v2: `experiments/round30/v2/paper_v2.pdf` (d9aba310…), kept unchanged.
- v4: `paper_v4.pdf` (SHA-256 08cbcfc3b276a26a2357557fd73f6cf3484208fe06a8377cff5aa1e430237714). Built by job 82091; build log
  `build_v4.log`; checks `submission_check_v4.md`.
- Length: 135 pages. The main text ends on page 8 with 10.8 lines to spare; v3 had 0. There are 0 undefined references.
- Checks: check.py passed; REPRODUCE has 0 mismatches; r31_audit has 0 mismatches.

## New post hoc checks (`paper/scripts/r31_v4_checks.py` → `paper/generated/r31_v4_checks.json`; claim CL97)

The script reads `experiments/round31/data/conf31.jsonl`, `results/a31/*/*.json.gz` (including the repeat files),
`round30/data/test30.jsonl` and `results/b31/*.json.gz`. It uses r31_audit's scoring rules: COPY needs an EOS plus a whitespace-normalised
exact match; a lookup needs the stripped output to equal the target's code; PREV and NEXT use the first full day word.

| quantity | value | where in v4 |
| --- | --- | --- |
| S-RRR-6, Qwen3: 14-step COPY / COPY plus both lookups | 164/168, 120/168 | Sec. 4 (first paragraph), Sec. 1, D.15 |
| copy exceptions | blocks 93, 122, 125, 149: 12 records, all wrong day word only, all ended (b093 steps 1 and 8: target Thu, copy Wed) | D.15 (iii) |
| copy right throughout but some lookup wrong | 44 | Sec. 4 |
| S-RRR-6 scenes of G with lookup errors in both laps (Qwen3) | 29/130 | Sec. 4 (two-lap paragraph), D.15 |
| Δ_lap without seed 87 (G fixed; item bootstrap 5,000, seed 3105) | 7.1 points [4.2, 10.1] | Sec. 4, D.15 |
| conditional lap-2 failure, seeds 87 / 88 / 89 | 79% / 14% / 7% | Sec. 4, D.15 |
| source day, all Qwen3 editors, both laps, all scenes | 1,231 of 1,312 in-table wrong answers | D.15 (ii) |
| source day, lap-2 errors of L scenes in G (C3-U4, Qwen3) | 211 errors, 174 in-table wrong, 152 source day, 27 cut off | Sec. 4, D.15 |
| Experiment B per-layer gain of C3-U4 over C3 in J_2N | +59.9 points (L5), −6.7 points (L10); difference 66.7 [62.5, 70.8] | Sec. 4, D.15 |
| NEXT answers given only as an abbreviation (C3, layer 5) | 10 (9 "Sun", 1 "Wed" = right day); 0 for PREV | D.15 (Experiment B) |
| example b114, Qwen3, C3-U4 s87 | step 1 R/Z = Thu, step 8 C/U = Wed (source), COPY right at both, clean and S-RRR-6 R/Z at both; repeat alone and in batch identical at both steps | Figure 3 (main), D.15 (iv) |

All values match the brief's regression list.

## Text

- **Abstract.** Rewritten to 190 words, following the brief's draft:
  - 10/480 and 159/160 are the round-29 numbers;
  - rank ≥ N−1 is stated for affinely independent codes;
  - "16 original one-way settings, ten cycles, copying" replaces "kept every one-way copy chain we ran correct";
  - the Gemma result is stated as existence only.
- **Introduction.**
  - Built around the three questions: other readers; repetition; the same question one cycle later.
  - Adds one sentence setting the work apart from steering, cyclic-geometry and linear-dynamics work.
  - Q2 gives the exact copy scope (16 settings; 164/168 and 120/168).
  - Q3 states that the joint two-model prediction was not met.
- **Section 4** (what composes):
  - "Writing the state composes" is limited to the copy metric and the original settings; "fails" becomes "falls below 90%"; the
    new-scene exceptions are added.
  - Proposition 1: the shift rank N−gcd(N,s) is now stated "again with affinely independent codes", and the bound is said to apply to
    exact affine steps on these codes, not to every decodable task.
  - Experiment B now gives directions: raised 59.9 points at L5, lowered 6.7 points at L10, where C3 = 168/168; difference 66.7
    [62.5, 70.8]. It is called a controlled re-test whose rule was written after the lock but before its outputs, with the 2.5×
    cross-entropy confound kept.
  - **New paragraph "The same question, one lap later"**, with new Figure 3. It covers:
    - the fairness of the comparison;
    - how G is built;
    - Δ_lap (result key `D`);
    - item-cluster bootstrap with fixed seeds;
    - seed differences and the sensitivity without seed 87;
    - the Gemma noise rule, and that the joint prediction was not met;
    - S-RRR-6 at 29/130;
    - source-day outputs (152/174/211), described as outputs, not a reverted state.
- **Section 5.**
  - The two-lap text moved to Section 4, leaving a pointer.
  - "36 fail by 4N" becomes "fall below 90% by 4N".
  - The Figure 4 caption (v3's Figure 3) now says "fall below the 90% criterion by 10N, best 0.88".
- **Section 2.** The interval sentence now notes the exception: the two-lap test resamples items with seeds fixed.
- **Section 7.** The PREV re-scoring used the eighteenth round's confirm29 texts; the seventeenth round's test kept only parsed days.
  The 64-token semantic reading is not the strict format, and the failed verdict stands.
- **Conclusion.** Narrowed in the same way, and "ask the same question again on later cycles" is added.
- **D.15.**
  - D is renamed Δ_lap, with the JSON key mapping and the clash with the step-1 disagreement D noted; Δ_lap is reported in points
    (table v20-a keeps fractions).
  - New paragraph "Experiment A: post hoc reading", items (i)–(iv).
  - Experiment B error description now covers the 10 abbreviations (parser unchanged).
  - The appendix figure (v3 Figure 6) now shows only the round-30 post hoc examples; its locked bars are the main-text Figure 3.
- **New D.16, "Details moved from the main text".** Every number cut from Sections 3–7 to make room is kept here verbatim:
  - strict scoring and direction reversal;
  - the layer sweep;
  - C1-P;
  - harmonic plane cosines;
  - shift ranks and Proposition 2;
  - learning-rate sweep;
  - D statistics;
  - post hoc BART re-reading;
  - new-template gains;
  - WikiText.
- **Claim ledger.**
  - New CL97 (post hoc, descriptive).
  - CL60 and CL93 wording narrowed (copy metric and original settings; "points to", semantic reading is not the strict format).
  - CL94 nature now says Δ_lap.
- AI Disclosure and Impact Statement: unchanged from v3 (still accurate).

## Figures

- Main **Figure 3** (`figs/fig_laps_main.pdf`, `paper/figs/make_fig_laps_main.py`): one column, vector, 8 pt.
  - (a) The verified b114 example, with the wrong codes in bold vermillion so they stand out in grayscale.
  - (b) The locked L (solid, up) and W (hatched, down) counts per seed and model.
- Appendix **Figure 6** (`figs/fig_laps.pdf`, `make_fig_laps.py`): the round-30 examples only, labelled post hoc.

## Limits that still apply

- Directional lap loss is confirmed only on Qwen3 32B L28. On Gemma 2 2B only its existence is claimed; the joint prediction was not met.
- The cross-lap result covers frozen weights, one layer per model, and new-scene positions 8–12; it is not an independent training
  replication.
- Seeds differ widely (seed 87 carries most of the Qwen3 effect).
- The source-day share describes outputs, not internal states.
- Experiment B covers two layers and two recipes, with a 2.5× compute confound, and was not blind.
- Lookups were compared only on the models and layers where they were run.

## Reproduce (repository root, branch cc/paper-v4)

```bash
STEPS="paper/scripts/r31_audit.py;paper/scripts/r31_v4_checks.py;paper/scripts/predictions_table.py;paper/scripts/v20_tables.py;paper/figs/make_fig_laps.py;paper/figs/make_fig_laps_main.py;paper/scripts/build_claims.py;paper/scripts/table1.py;paper/scripts/timeline_table.py;paper/scripts/appendix_tables.py;paper/scripts/do_summary.py;paper/scripts/v10_tables.py;paper/scripts/bound_audit.py;paper/scripts/facts.py;COMPILE;paper/scripts/claim_table.py --aux paper/main.aux;paper/scripts/reproduce_md.py;COMPILE;paper/check.py;paper/scripts/submission_check.py" sbatch --export=ALL experiments/round31/paper_b300.slurm
```

Jobs: 82080 (first check run), 82083–82091 (builds); all CPU steps on B300q (defq down; standing approval).
