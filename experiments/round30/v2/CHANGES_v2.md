# Paper v2 (round 30): changes from v1

Build: Slurm job 81903 (B300q, CPU steps holding one GPU while defq is down). `check.py` passed; `reproduce_md` 0 mismatches;
`bound_audit` 0 violations; 0 undefined references; 129 pages; the conclusion ends on page 8 (0 spare lines, as in v1). The single
anonymity hit is the cited author "Tian, Y." (Coconut), unchanged from v1. PDF: `paper_v2.pdf` (v1 kept as `../v1/paper_v1.pdf`).

## New evidence (nineteenth round, `experiments/round30`, lock a06b324c)

| unit | status | result |
| --- | --- | --- |
| P0-A Gemma 2 2B L5 | locked, as expected | Delta M1 (S-RRR-6 - C1, both new) 0.93 [0.89, 0.97] |
| P0-A Qwen3 32B L28 | locked, against expectation | Delta M1 0.93 [0.89, 0.96], but step-1 COPY of C1 seeds 87/88 = 0.881/0.893 < 0.90 (locked condition) |
| P1-B (4 tests) | locked, as expected | |E and F| >= 1 in 11 of 12 C3-U4 seed-conditions |
| P1-A state h1 (C3 - C1) | locked, against expectation | 0.01 [0.00, 0.05] at 97.5% (null) |
| P1-A state h1-4 (C3-U4 - C1-U4) | locked, as expected | 0.75 [0.58, 0.95] at 97.5% (positive) |
| P0-B | descriptive (no expectation) | at 64 tokens all three arms 160/160 under unique / last / constrained scoring; true sentence fails the locked parser too |

Independent re-computation (`paper/scripts/r30_audit.py`): re-scores COPY and both lookups from raw texts, recomputes all locked
quantities, verdicts and bootstraps; 0 mismatches, flag agreement 1.0 in every record.

## Text

- Abstract, introduction, conclusion: "a state loss, not unrolled training" (layer 10 only) replaced by "only with the state target, and
  at one of two layers only with unrolled training as well" (P1-A overturns the unqualified layer-10 reading).
- Section 5, paragraph renamed "State supervision, and at one layer unrolling": layer-10 result kept, layer-5 locked result added;
  compute ratio now from the round-30 separate-cache counters; some layer-10 detail moved to the appendix references.
- Section 6: the long-chain counterexample is now confirmed in a locked test (P1-B); intro says so.
- Section 7: the sentence "We have not tested unseen entities or phrasings before the slot" replaced by the P0-A result (held on Gemma 2,
  failed on Qwen3 on its COPY condition) and the descriptive drop of S-RRR-6's 2N-step share on Qwen3 both-new scenes (131 vs 167 of 168);
  the Qwen3 PREV paragraph now reports P0-B (failure shared by the unedited model; 160/160 at 64 tokens under semantic scoring; locked
  verdict kept). The sentence on the layers we edited was dropped for space (the conclusion keeps the limit).
- Appendix D.14 (`sections/G_v19.tex`) and Tables 44-49 (`generated/tables/v19.tex`): the full round.
- Ledger: round v19 in the predictions table (8 tests: 6 as expected, 2 against), rounds table, claims CL90-CL93, new macros.

## Scripts

`scripts/derived_r30.py`, `scripts/r30_audit.py`, `scripts/v19_tables.py` (new); `predictions_table.py`, `appendix_tables.py`,
`build_claims.py`, `reproduce_md.py` (round v19 registered); `claim_map.yaml` (CL90-CL93).
