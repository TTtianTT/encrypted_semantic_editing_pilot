# Paper v6: changes from v5

This round ran no new experiments. There was no inference, re-decoding, training or tuning, and no Round 32. No protocol,
threshold, raw output or locked verdict changed. Everything new is one of the following:

- a read-only recomputation from saved records (`paper/scripts/r31_v6_checks.py`, and the offline package);
- text, ledger, table-caption and figure-title edits;
- packaging.

## Versions and build

- v1–v5 archives are unchanged. `sha256sum -c` passed on all six archived files:
  - v1 `f0391644…`, v2 `d9aba310…`, v3 `1b968599…`, v4 `08cbcfc3…`, v5 `27c74c33…`;
  - the v5 `fig3_offline.zip`, `589a1eac…`.
  - `git diff 1229b878 -- experiments/` is empty apart from this new `v6/` folder.
- v6 is `paper_v6.pdf`, SHA-256 `98f91b203a428c5ff894006784c6e01fb87066a7f861faf2fd987c9646704f41`. It was built by job 82169 (`build_v6.log`); the checks are in `submission_check_v6.md`.
- The offline package is `fig3_offline.zip`, SHA-256 `d2a5e2b2aea6ea1602f38d02d117a786aae820e1b958fda31bc2c90bc32b4605`.
- Base: branch `cc/paper-v6`, started from remote `cc/paper-v5` at `1229b8781348c28241fcb024075f5428e5947ad4`.

## Outcome of the checks

| check | result |
| --- | --- |
| page limit | main text ends on page 8 with 8.8 lines to spare (v5: 5.8) |
| page counts | 135 pages in total; Figure 1 on page 2; Figure 3 on page 6 |
| statements | Impact Statement and AI Disclosure both on page 9, before the References |
| `r31_audit.py` | 0 mismatches |
| `r31_v6_checks.py` (new) | 0 mismatches with the locked `a31_verdicts.json` |
| `check.py` | passed |
| `bound_audit.py` | 0 violations |
| REPRODUCE | 0 mismatches |
| fresh tectonic build | exit 0, 0 undefined references or citations |
| overfull boxes | none (v5 had three; see below) |
| fonts | 82 fonts, all embedded; no missing characters |
| anonymity (PDF text, metadata, sources) | 1 hit: "Tian" on page 10. This is the reference author "Tian, Y." (Hao et al.), the same false positive as in v2–v5. |
| supplement | 670 files, no author hits, no absolute paths |
| offline Figure 3 package | PASS: unpacked in a fresh temporary directory outside git and run with `python -I recompute.py`; exit 0; both tamper tests exit 1 |

All three overfull boxes that v5 still had are fixed:

- `removed.tex` (1.5 pt): column widths in `v10_tables.py`.
- `v14.tex` (5.6 pt): column width in `v14_tables.py`.
- The 1.1 pt vbox at `G_analyses`: Figure 6 now precedes Table 26, and that table's `\arraystretch` is 0.98. No text was cut.

## 1. One definition of composability (§2 of the brief)

- **Introduction.** An edit is *composable* "for a given set of readers, path and horizon, if applied k times to its own output it
  keeps those readers right at every step". Unless stated, the reader is COPY over two cycles.
- **Section 2 (Readers and metrics).**
  - *Copy composability* is the default and was locked in every round: one-way R_2N of at least 90% composes and at most 20% fails;
    the plus path is the default.
  - Joint success with the lookups (M̄_k) or with PREV/NEXT (J_k) is reported separately, without that threshold.
  - The Gemma 2 L5 C3 seed-91 example shows the two can differ: R14 = 168/168 against J14 = 2/168 (Appendix D.15).
  - "Exactness concerns maps on clean codes; every success measure is behavioural."
- **The R_k, M̄_k and J_k notation** is unchanged.
- **The rank proposition** is unchanged, with its affine-independence premise.
- **Absolute wording audited:**
  - "Only for writes of the state" became "In our tests, only for writes of the state".
  - "Writing the state composes" became "Writes of the state compose in our settings".
  - The conclusion's "What composed was a write of the state" became "In our tests, what composed was …".
  - "only those with a state target" became "Of the editors we trained from the identity, only those …".
  - The Section 5 "only the slot-only operator …" is now scoped to "Among the families of Figure 4", and "on copying".
  - "Closure, inversion and probe constraints do not make it compose" was kept; it is a locked negative over those constraints.
  - There is no "necessary/sufficient" claim outside the proposition.

## 2. Abstract (§3)

- One paragraph, about 180 words, seven sentences. The title is unchanged.
- It now has the research question, the three concepts, the copy-versus-lookup contrast (480/480 copied, both lookups 10; S-RRR 159
  of 160), C1-P (step-1 agreement, no trajectory past two cycles), the rank bound, and the lap loss.
- The lap loss is stated for the G-filtered set: "In 130 of 168 new Qwen3 scenes that passed control and copying checks, all three
  seeds … lost perfect lookup performance between identical cycles more often than they regained it."
- The primary metric is unchanged: (L − W)/168 = 19.64 [16.27, 23.02] points, in Section 4. It is not divided by 130. Without seed
  87 the value is 7.14 [4.17, 10.12], still labelled post hoc.

## 3. CL94 wording (§4)

- "lose both lookups" became "lose perfect lookup performance" in:
  - claim_map/claims (CL84, CL94, CL95, CL97);
  - the abstract, introduction, Section 4, Figure 3 caption, conclusion;
  - D.15 and the Table 50 caption;
  - the package README.
- Definition, stated in each place: a *loss* (L) means both lookups are right at every step of lap 1 and at least one is wrong at
  some step of lap 2; a *recovery* (W) is the reverse.
- The L/W definitions, counts and verdicts are unchanged.
- **Post hoc verification** (`r31_v6_checks.py`; also recomputed independently by the offline package):

  | model | (seed, scene) loss pairs | only table A wrong | only table B wrong | both tables wrong | both at the same step | distinct scenes |
  | --- | --- | --- | --- | --- | --- | --- |
  | Qwen3 32B | 99 | 29 | 24 | 46 | 42 | 89 |
  | Gemma 2 2B | 60 | 25 | 28 | 7 | 5 | 52 |

  - 99 = 29 + 24 + 46, and 42 ⊂ 46, as required by the brief.
  - Most losses are not "both lookups lost", so the old wording overstated them. D.15 now says so.

## 4. Offline package (§5)

- **New content.** The saved repeat COPY outputs (text and end-of-sequence flag) were taken from the existing `repeat_*.json.gz`,
  alone and in a batch: 5,880 records.
  - No decoding was run.
  - The main records (70,560) and repeat lookup records (11,760) are unchanged.
  - The exporter asserts each exported record against its source.
- **`recompute.py` now:**
  - compares every repeat record (lookup texts, COPY texts, EOS flags, step states) with the main run;
  - rebuilds G, L and W of the 21-scene subset independently for main, alone and batch, each from its own outputs;
  - reports change rates per mode and pooled;
  - checks the noise flag against the locked verdict string and the post hoc loss anatomy;
  - exits 1 on any mismatch. `expected.json` is used only for comparison.
- **Results:**

  | model | lookup texts differing (alone / batch / pooled) | COPY texts / EOS differing | subset G (main / alone / batch) | L/W per seed (main → alone / batch) | L or W changed |
  | --- | --- | --- | --- | --- | --- |
  | Qwen3 32B | 17/2,940 · 4/2,940 · 21/5,880 | 0 / 0 | 14 / 14 / 14 | s87 5/0, s88 1/0, s89 1/0 in all three | no |
  | Gemma 2 2B | 5/2,940 · 9/2,940 · 14/5,880 | 0 / 0 | 14 / 14 / 14 | s84 1/0 everywhere; s85 4/1 → 3/0 / 4/0; s86 3/0 → 3/0 / 2/0 | yes |

  - Pooled change rates: 0.36% (Qwen3) and 0.24% (Gemma 2). No step state differs.
- **Protocol versus implementation.**
  - PLAN.md words the 2% rule per condition ("in (ii) or (iii)"); `a31.py` pools alone and batch.
  - Both readings agree for both models: neither model comes near 2%, and the Gemma verdict comes from its L/W change.
  - D.15 and the README state this. No verdict was rewritten.
- **Regenerated files:** the ZIP, `expected.json`, `SHA256SUMS`, `README.md` and `requirements.txt` (26 files).
- **`submission_check.py` section (6)** now:
  - unpacks the ZIP into a fresh temporary directory, verified to be outside any git work tree;
  - checks that the supplement copy is byte-identical;
  - runs `python -I recompute.py`;
  - runs two tamper tests with checksums updated, so only the recomputation can catch them (G of Qwen3 + 1; one Gemma repeat COPY EOS
    flag flipped). Both must exit non-zero, and both did.

## 5. Other edits (§6–§7)

- **Kept unchanged (no regression):**
  - C1-P: R1 = 1.00, D ≤ 0.05, R2 0.14–0.76, R2N = 0, mixed.
  - Layer dependence: +59.9 / −6.7 / 66.7 [62.5, 70.8], with its caveats.
  - rank(UV) ≤ 16.
  - The N−1 theory; 16 settings to ten cycles.
  - S-RRR-6: 164/120/44.
  - Every negative result, erratum and post hoc label.
- **Introduction:**
  - The related-work contrast is one sentence.
  - The protocol paragraph is compressed; the content is the same.
  - Q3 now states the G filter ("the clean target passed and every tested editor copied right throughout").
- **Section 4:**
  - The seed-91 sentence that repeated Section 2 was removed.
  - The lap paragraph defines L and W with "one wrong lookup suffices".
- **Section 3:** C1-P ends with "on T5Gemma C1-P did not learn the step".
- **Section 7:** a parenthetical about the seventeenth round was removed. It is still in the appendix.
- **Conclusion:** the claims are scoped ("in our tests", "in the original one-way settings, though not in every new scene") and the
  lap result is restated with the G filter.
- **D.15:**
  - the per-condition rebuild;
  - the 5,880 COPY records with no differences;
  - the aggregation note;
  - the per-seed Qwen3 R14 (135/165/165) and M̄14 (20/106/123);
  - the loss anatomy (post hoc).
- **Appendix F:** the repeat decodes are "COPY and both lookups, alone and in a batch". The package checks are described.
- **Figure 7:** shorter panel titles (they overlapped).
- **Table 50:** the caption carries the L/W definition.

## Sources of the key numbers

| number | source |
| --- | --- |
| two-lap G, L, W, Δ_lap, CI, verdicts | `experiments/round31/results/a31_verdicts.json`; re-derived by `r31_audit.py`, `r31_v6_checks.py` and the offline package |
| repeat differences, subset L/W per condition | `a31_verdicts.json` (`repeat`), rebuilt from `repeat_*.json.gz` by `r31_v6_checks.py` and `recompute.py` |
| loss anatomy (99/29/24/46/42/89; 60/25/28/7/5/52) | `paper/generated/r31_v6_checks.json` (post hoc), recomputed by the package |
| per-seed R14 / M̄14 on the two-lap scenes | `r31_v6_checks.json` from the main records |
| S-RRR-6 164/120/44, drop-87 7.14 | `paper/generated/r31_v4_checks.json` |
| Experiment B (J14, DiD, seed 91 168 vs 2) | `experiments/round31/results/b31_verdicts.json` |
| C1-P | `experiments/round27/results/e2_verdicts.json` (`derived_r28.py`) |
| macro values | `paper/claim_map.yaml` + `paper/scripts/derived_r31.py`; `check.py` forbids bare decimals |

## Limits and open issues

- **Lap loss.** It is confirmed only on Qwen3 32B at L28. On Gemma it is shown to exist only, and the joint prediction was not met.
- **Package scope.** The offline package recomputes Figure 3 from saved outputs. It cannot regenerate those outputs, which needs the
  models.
- **The 2% noise rule** is worded per condition in PLAN.md and pooled in `a31.py`. The outcome is the same here, but the wording
  difference stays on record.
- **The abstract** omits the Gemma result and the ten-cycle result; both are in the body.
- **Generality.** The results cover frozen editors, single layers and single-token cyclic attributes. The proposition covers exact
  affine steps on affinely independent codes only.
- **For the authors to confirm:**
  - the AI Disclosure (roles of Claude Code and ChatGPT);
  - no human line-by-line review is claimed.

## Reproduce (repository root)

```bash
STEPS="$(cat steps)" sbatch --export=ALL experiments/round31/paper_b300.slurm   # steps as below, ';'-separated
# paper/scripts/r31_audit.py; paper/scripts/r31_v4_checks.py; paper/scripts/r31_v6_checks.py; paper/scripts/fig3_offline.py;
# paper/scripts/predictions_table.py; paper/scripts/v20_tables.py; paper/figs/make_fig1.py; paper/figs/make_fig_laps.py;
# paper/figs/make_fig_laps_main.py; paper/scripts/build_claims.py; paper/scripts/table1.py; paper/scripts/timeline_table.py;
# paper/scripts/appendix_tables.py; paper/scripts/do_summary.py; paper/scripts/v10_tables.py; paper/scripts/v14_tables.py;
# paper/scripts/bound_audit.py; paper/scripts/facts.py; COMPILE; paper/scripts/claim_table.py --aux paper/main.aux;
# paper/scripts/reproduce_md.py; COMPILE; paper/check.py; paper/scripts/submission_check.py
# offline Figure 3, anywhere, without the repository:
d=$(mktemp -d) && unzip fig3_offline.zip -d "$d" && cd "$d/fig3_offline" && python -I recompute.py
```

All CPU jobs ran on B300q with gpu:1 under the standing approval, since defq is down.
