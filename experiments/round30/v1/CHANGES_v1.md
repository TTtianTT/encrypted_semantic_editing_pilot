# Paper v1 (round 30): integration of round 29, existing data only

Build: `paper_v1.pdf` (123 pages; main text and conclusion end on page 8, 0 lines to spare), log `build_v1.log` (Slurm job 81843 on
B300q, CPU steps only), `submission_check_v1.md`. No new training or inference was run for v1.

## Storyline
* Title kept. Abstract and introduction open with the Monday→Tuesday example and three questions (repeat it? usable by other
  readers in two random codebooks? composable under repeated edits?). One number contrast (C1: 10 of 480 world–seed records with both
  lookups right on Qwen3 32B, against 159 of 160 worlds for S-RRR-(N−1)) and one long-chain result (rank N−1 over ten cycles; N−2
  usable once, never over 2N).
* New Figure 1 (`figs/make_fig_reuse.py`): (a) real outputs of world weekday_c29_0000 (C1 seed 87 vs S-RRR-6), (b) measured M1 with
  seed dots for C1, S-RRR-(N−2), S-RRR-(N−1), C3-U4 and the clean target in three cells, (c, d) M̄_k chain curves (Qwen3 32B and
  Gemma 2 2B weekday) with C1's copy-only R_k dashed and the three C3-U4 seeds as thin lines. The old Figure 1, the write figure,
  the D figure and the decoder-only summary table moved to Appendix F.
* Section 2 defines m_k, M1, M̄_k, R_k, J_k, U_k and separates single-table, step-k-only and trajectory measures; states that
  M̄_k ≤ R_k by definition and is not evidence for a mechanism; lists what needs clean encodings and what is behaviour only.
* Section 3 (decodable ≠ usable): round-29 A/A′ results, strict-parser sensitivity (10, 4, 4), CF = 0 with LKA answers changing
  with direction in 49–127 worlds per seed, error classes, the instruction account stated as one interpretation, layer-10 lookup
  failure and the layer-5 rule, prefixes seen in training.
* Section 4: "usable once is not composable" (N−2: 147/152/160 at step 1, 0 at 2N); N − gcd(N, s) with its scope (exact affine steps
  on affinely independent codes; s = 5 non-monotone; s = 6 "≤ 4"); the 2×2 (state supervision, not unrolling; compute ≠ updates;
  lookups not evaluable at layer 10); E3 learning-rate sensitivity.
* Section 5: D2 post hoc re-reading; post hoc counterexample with denominators and unfiltered rates (61/158, 3/158, 0/158;
  9/153, 10/154, 21/154).
* Section 7: prefixes seen (8 of 8), layer dependence, Qwen3 E1b scoring audit (167 errors at Tuesday; 119 of 200 end in Monday,
  81 truncated; iid-compounding explanation withdrawn; verdict kept), claims limited to tested models/layers/attributes/tasks.
* New Appendix D.13 (`sections/G_v18.tex`, tables from `scripts/v18_tables.py`): design, Amendments 1–2, per-seed A/A′ tables,
  per-step vs trajectory table, counterexample table, 2×2 table with effects, shift-rank table with Proposition 4 and proof,
  layer sweep, E1b scoring audit, prefix novelty.

## Ledger and checks
* Round 29 entered as statistical round v18 (`experiments/round29/ledger29.py` → `results/predictions.json`, 35 tests:
  20 as expected, 13 not evaluable, 2 no expectation); claims CL83–CL89 with macros from `scripts/derived_r29.py`;
  `r29_audit.py` / `r29_prefix.py` recompute every checkpoint from the raw records.
* Bare thresholds at `G_analyses.tex` 419–423 replaced by macros read from the locked E2 rule (CLeightyoneThr*).
* `appendix_tables.py`: rounds v17/v18 registered; hypothesis codes H-P-none and H-state; unit protocol files (protocol_<unit>.json)
  hashed; thresholds table points to the v17/v18 appendices. `claim_table.py`: a file that starts with a labelled \subsection takes
  its appendix number. `supplement_anon.py`: unit protocol files included.
* check.py passed; bound_audit 0 violations; REPRODUCE mismatches 0; submission_check: 0 undefined references, page limit PASS,
  anonymity: one hit, the cited author "Tian, Y." (Hao et al., 2025), present before this round.
* Not changed: template, margins, font size. Old analysis outputs regenerated with floating-point noise on the B300q node
  (minus_diag, theory_sim) were restored to their committed versions.
* No PDF rasterizer is installed (installing poppler was declined), so pages were checked from the extracted page text
  (`pdf_text.py`) and the figure from its PNG preview.
