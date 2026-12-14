# Paper v3 (round 31): changes from v2

v2 (`experiments/round30/v2/paper_v2.pdf`, SHA-256 d9aba310...) is kept unchanged. v3 is `paper_v3.pdf` (built by job 81952; build log
`build_v3.log`; checks `submission_check_v3.md`): 132 pages, conclusion on page 8 with 0 lines to spare, 0 undefined references,
check.py passed, REPRODUCE mismatches 0, independent audit (r31_audit) mismatches 0.

## New evidence (twentieth round, `experiments/round31/`)

- **Experiment A (locked; new items, templates, codebooks; 168 scenes per model).** Same day on two laps (steps k and k+7, identical
  prompt, codebooks and target). Qwen3 32B L28: |G| 130, C3-U4 L 75/16/8, W 0/0/0, D 0.20 [0.16, 0.23] -> confirmed. Gemma 2 2B L5:
  |G| 123, L 10/18/32, W 0/5/0, D 0.11 [0.08, 0.14], but repeat decoding changed subset L/W for two seeds -> by the locked noise rule,
  existence only; the cross-model directional claim is therefore not confirmed. S-RRR-6: L 0 on both. Lap-2 errors of L scenes: 82%
  (Qwen3) and 100% (Gemma 2) in-table wrong codes; truncation trigger not set. Descriptive (after unblinding): 94% / 40% of wrong in-table
  codes are the source day's. Main text: Section 6 "Short chains miss late failures"; appendix D.15, Tables v20-a, v20-a-extra, Figure 6.
- **Experiment B (controlled re-test; layer 5 seen).** Same 168 test30 scenes, paired seeds 90-92: J14 C3 0/2/0 vs C3-U4 168/111/25 at
  layer 5; C3 168/168/168 vs C3-U4 159/143/168 at layer 10; DiD 0.67 [0.63, 0.71] (as expected). Layer-5 rerun reproduces round-30 texts
  exactly. Main text: Section 5 "State supervision, and at one layer unrolling"; appendix D.15, Table v20-b.
- **Post hoc (round-30 records; not a confirmation).** Two-lap counts on both-new scenes (Qwen3 G 110, L 72/13/3; Gemma G 135,
  L 18/23/37), worked examples (Figure 6 top, labelled as selected from existing data), joint-COPY subset (127 scenes: S-RRR-6 118, C1 at
  most 1), S-RRR-6 ID vs both-new by block (166 blocks; 35 only ID, 0 reverse). Appendix D.15, Table v20-post.

## Corrections

- Clean target no longer called a bound on what any slot edit can achieve (Section 3; D.15 notes a C3-U4 seed above the clean slot).
- "two amendments of the last round" -> "of the eighteenth round" (Section 3).
- "ten cycles" now qualified as the original configuration and copy chains (abstract, introduction, conclusion).
- R, J and M̄ described separately (Section 5; D.14 P1-A paragraph: C3 seed 91 copies in all 168 worlds but keeps the questions in 2).
- D.14: seeds 90-92 are the same seed numbers as at layer 10 (same initialisation, batches, paths), not new seeds.
- D.14: the P0-B re-scored PREV texts are the eighteenth round's (confirm29), not the seventeenth round's.
- Erratum (D.15, Table v20-erratum): P0-B strict / unique scoring now applies the plan's end-of-sequence rule; only clean slot at 16
  tokens changes (trajectory 123 -> 122 of 160); locked verdicts unchanged.
- Lookups stated as compared only on the models and layers where they were run (introduction).
- AI Disclosure rewritten: Claude Code and ChatGPT contributions and how outputs were verified; no claim of a human line-by-line review.

## Text and length

- Abstract rewritten (190 words, from 309; macros counted as one word), less overlap with the introduction.
- To keep page 8: "What to check" shortened (Section 6), P0-B and new-template sentences of Section 7 tightened, conclusion tightened;
  the round-29 post hoc C3-U4 selection counts (CL84 E/F) replaced by the locked two-lap result. No style or font changes.

## Ledger

- New claims CL94 (A), CL95 (B), CL96 (post hoc and erratum); `paper/scripts/derived_r31.py`, `r31_audit.py`, `v20_tables.py`,
  `figs/make_fig_laps.py`; round v20 registered in predictions_table, appendix_tables, build_claims, reproduce_md.
- Prediction ledger: v20 adds 3 tests (2 as expected, 1 against: A on Gemma 2 under the noise rule).
