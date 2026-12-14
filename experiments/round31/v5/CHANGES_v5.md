# Paper v5: changes from v4

This round ran no new experiments: no inference, re-decoding, training or tuning, and no protocol, threshold, raw output or locked verdict
changed. Everything new is one of the following:

- a read-only recomputation from saved records;
- text, ledger and figure edits;
- an anonymous offline package.

## Versions and build

- v1–v4 archives: unchanged. Their SHA-256 values were checked before and after: v4 `08cbcfc3…`, v3 `1b968599…`, v2 `d9aba310…`, and
  v1 is unchanged in git.
- v5: `paper_v5.pdf`, SHA-256 `27c74c3308ad136ff709485f03db906be4fd740324835e5c73b174a91661c837`. Build job 82124 (`build_v5.log`);
  checks in `submission_check_v5.md`.
- Base: branch `cc/paper-v5`, started from `cc/paper-v4` at `d36af2e5`. No later commits existed on v4 and the worktree was clean.

## Outcome of the checks

| check | result |
| --- | --- |
| page limit | main text ends on page 8, 5.8 lines to spare (v4: 10.8 before the new material) |
| page counts | 135 pages in total; Figure 1 on page 2; Figure 3 on page 6 |
| statements | Impact Statement and AI Disclosure both on page 9 (a `\clearpage` before the statements) |
| `r31_audit.py` | 0 mismatches |
| `r31_v4_checks.py` | values as in v4 |
| `check.py` | passed |
| REPRODUCE | 0 mismatches |
| fresh tectonic build | exit 0, 0 undefined references or citations |
| fonts | 82 fonts, all embedded |
| missing characters | none in the final build |
| anonymity | 1 hit: "Tian" on p. 10, the reference author "Tian, Y." (Hao et al.), the same false positive as v2–v4 |
| supplement | 666 files, no author hits, no absolute paths |
| offline Figure 3 package | PASS in a fresh directory (section 6 of the check) |

Remaining overfull boxes, all present since v2:

- `removed.tex` (1.5 pt);
- `v14.tex` (5.6 pt);
- one vbox of 1.1 pt in `G_analyses`.

## Scientific changes

1. **C1-P is now in the main text** (new paragraph in Section 3, "A first step that agrees with a state readout still need not compose";
   claim CL81).
   - The instruction reading is limited to *unconstrained one-step* C1, in the abstract, introduction, Sections 3, 5 and 7, the
     conclusion, related work and the ledger (CL1-related, CL9, CL81).
   - The text now separates three editors:
     - C1: plain;
     - C1-P: the update projected onto the clean-state subspace;
     - C1-U4: trained on unrolled chains, a step counter.
   - C1-P on BART-base:
     - R1 = 1.00 on both paths for all six seeds;
     - D ≤ 0.05;
     - R2 between 0.14 and 0.76;
     - R2N = 0 on every path.
   - The locked verdict stays **mixed** in both cells. The text says that a low D is not evidence that the full state was written: on
     Gemma 2, U1 for C1-P is only 0.11–0.54.
   - Section 5: "as had every later editor…" is replaced by a claim limited to Table 12. "C1-P passes D and fails" is added as a
     non-certificate example.
2. **Unrolling is no longer presented as necessary.** The intro, the Section 4 paragraph (renamed "State supervision helps; the gain from
   unrolling depends on the layer"), the conclusion and CL95 were changed.
   - New per-seed values are in D.15.
   - Copy-only example: Gemma L5 C3 seed 91 has R14 = 168/168 and J14 = 2/168.
   - The caveats are kept:
     - C3 is already at ceiling at layer 10;
     - layer 5 had been seen before;
     - this is a controlled re-test;
     - seeds differ;
     - unrolling costs about 2.5× the cross-entropy calls;
     - no pure causal effect of unrolling is identified.
3. **Framing.** Decodability, usability and composability are defined in the intro. The abstract is rewritten (209 words):
   - the C1 grammar is fixed ("the model copied the target sentence in all 480 trials … both randomized lookups correctly in only 10";
     the denominators are 480 records and 160 worlds);
   - a C1-P sentence is added.
4. **Mathematics.**
   - Trained editors are defined as T(h) = h + UVh + b with rank(UV) ≤ 16.
   - Proposition 1 notes that Δ = UV.
   - The proof sketch is tightened; the premises are unchanged: affinely independent codes, exact cycle, affine edit, rank ≥ dim S.
5. **Reversed edits.** "not fixed but wrong" is replaced by the measured result: C1's table-A answer changes in 49–127 of 160 worlds per
   seed, and no seed passes both lookups in both directions (S-RRR-(N−1): at least 156).
6. **Unchanged from v4:**
   - the 16 original one-way settings over ten copy cycles;
   - S-RRR-6: 164/168, 120/168, 44, 29/130;
   - Qwen3: |G| = 130, L = 75/16/8, W = 0/0/0, Δ_lap = 19.6 [16.3, 23.0], 7.1 without seed 87 (post hoc);
   - Gemma: 14/5,880, existence only, the joint prediction not met;
   - Figure 3's example is labelled post hoc;
   - the source-day result is described behaviourally;
   - the 123→122 erratum is kept.

## Clean-up of engineering traces

- `claim_table.py` escapes U+2032 as `$'$`; CL83 now renders "A and A′".
- D.16 is retitled "Additional controls and robustness checks"; the "In version 4…" sentence is removed.
- The Figure 8 caption no longer says "the first figure of earlier versions". The panel title reads "rank-16 residual update"
  (`make_fig1.py`).
- The `main.tex` header comment drops the version note.
- `reproduce_md.py`: the stale `paper/composability` branch reference becomes "Run every command from the repository root". The local
  tectonic path is removed, and a section on the offline package is added.
- Appendix F (Reproduction) no longer claims that the supplement holds all records. It now describes what the supplement actually
  contains: code, protocols and the Figure 3 package.

## Moved for space (nothing deleted)

| item | moved to |
| --- | --- |
| "Where the slot is read matters" | one clause in Section 3, plus D.16 |
| closure, inversion, probe and warm-start details; C1-R | D.16 |
| per-seed Experiment B counts | D.15 |
| equivariant representation learning | Appendix E |
| "What to check" | conclusion |

Related work, the Figure 1 caption and the Figure 2 caption were tightened.

## Anonymous offline package for Figure 3

- Location: `experiments/round31/v5/fig3_offline.zip`, SHA-256 `589a1eac…`. A copy is at `paper/generated/fig3_offline/` and `.zip`.
  The supplement carries it as `fig3_offline/`.
- Built by `paper/scripts/fig3_offline.py`. The standalone `recompute.py` and `README.md` come from `paper/scripts/fig3_pkg/`.
- Contents, 26 files, 263 kB:
  - 168 synthetic scenes;
  - per model and condition (clean, SRRR6, three C3-U4 seeds), the texts at all 14 steps for COPY with its EOS flag, LKA and LKB;
  - the repeat decodes;
  - `expected.json`, holding the locked counts and the example;
  - `requirements.txt` and `SHA256SUMS`.
- Removed from the copies: token ids, lengths, stop reasons, editor names and hashes, prompt hashes. The originals are untouched.
- Each file is checked for author strings, absolute paths, user and host names, `slurm` and `@`. The gzip files carry no name or time
  stamp, so the build is byte-reproducible.
- Verification: `submission_check.py` copies the package to a fresh directory and runs `python -I recompute.py`. Exit 0 and 0
  mismatches. It reproduces:
  - G, L and W for both models;
  - Δ_lap 0.1964 [0.1627, 0.2302] and 0.1091 [0.0794, 0.1409], exact;
  - the repeat differences: Qwen3 21/5,880, Gemma 14/5,880;
  - the b114 example;
  - fig3.pdf.
- Not included: model weights, editors and edit vectors (several GB), and the prompt and decoding code. The package recomputes the
  figure from the saved outputs; it does not regenerate them.

## Sources of the key numbers

| number | source |
| --- | --- |
| C1-P (R1, D, R2, R2N, verdicts) | `experiments/round27/results/e2_verdicts.json` (`derived_r28.py`: `e2_*`) |
| C1-P PREV on Gemma | round-28 verdicts (`derived_r28`, CL82) |
| Experiment B per seed, s91 | `experiments/round31/results/b31_verdicts.json` (`J14`, `per_seed`) |
| Experiment B gains, DiD | `paper/generated/r31_v4_checks.json`; b31 |
| reversed-edit changes 49–127, CF | round-29 records (`derived_r29.py`: `r29_c1_change_*`, `r29_srrr_cf_min`) |
| two-lap counts | `a31_verdicts.json`, re-derived by `r31_audit.py`, `r31_v4_checks.py` and the offline package |

## Limits still in force

- The two-lap effect is confirmed only on Qwen3 32B at L28. On Gemma it is shown to exist only, and the joint prediction was not met.
- The results cover frozen editors, single layers and single-token cyclic attributes.
- C1-P was tested only on BART-base (where it learned the step) and on Gemma 2 L10 (PREV).
- Experiment B covers two layers and two recipes, with a compute confound, and was not blind.
- The proposition concerns exact affine steps on affinely independent codes, not every decodable task.

## Reproduce (repository root)

```bash
STEPS="paper/scripts/r31_audit.py;paper/scripts/r31_v4_checks.py;paper/scripts/fig3_offline.py;paper/scripts/predictions_table.py;paper/scripts/v20_tables.py;paper/figs/make_fig1.py;paper/figs/make_fig_laps.py;paper/figs/make_fig_laps_main.py;paper/scripts/build_claims.py;paper/scripts/table1.py;paper/scripts/timeline_table.py;paper/scripts/appendix_tables.py;paper/scripts/do_summary.py;paper/scripts/v10_tables.py;paper/scripts/bound_audit.py;paper/scripts/facts.py;COMPILE;paper/scripts/claim_table.py --aux paper/main.aux;paper/scripts/reproduce_md.py;COMPILE;paper/check.py;paper/scripts/submission_check.py" sbatch --export=ALL experiments/round31/paper_b300.slurm
# offline Figure 3, anywhere, without the repository:
unzip fig3_offline.zip && cd fig3_offline && python -I recompute.py
```

All CPU jobs (82100–82124) ran on B300q with gpu:1 under the standing approval, since defq is down.
