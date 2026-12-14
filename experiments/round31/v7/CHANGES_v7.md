# Paper v7: changes from v6

This round ran no new experiments. There was no model call, inference, re-decoding, training or tuning, no new statistical analysis,
and no Round 32. No protocol, threshold, raw output or locked verdict changed, and no number in the paper changed. Every change is one
of the following:

- text, captions and table generators (`timeline_table.py`, `appendix_tables.py`, `predictions_table.py`);
- the claim ledger's status wording for CL95;
- the float placement of Table 2.

Dates in Table 5 come only from the git history. None were inferred.

## Versions and build

- v1–v6 archives are unchanged. `sha256sum -c` passed on all 20 archived files of `experiments/round30/v1–v2` and
  `experiments/round31/v3–v6`. `git status -- experiments/` shows no tracked change; the only new path is this `v7/` folder.
- v7 is `paper_v7.pdf`, SHA-256 `b7a72a96fd5405172c7dc0a2740c3d36ec58ee742aeddc6c02068a53c251e1c9`. It is 136 pages and was built
  by job 82212 (`build_v7.log`). The checks are in `submission_check_v7.md`.
- The offline package is `fig3_offline.zip`, SHA-256 `d2a5e2b2aea6ea1602f38d02d117a786aae820e1b958fda31bc2c90bc32b4605`. It is
  byte-identical to the v6 package.
- Base: branch `cc/paper-v7`, started from remote `cc/paper-v6` at `c9b5128738283a565d9bc4f6d2e88663348531b5`.

## Outcome of the checks (job 82212)

| check | result |
| --- | --- |
| page limit | main text ends on page 8 with 6.8 lines to spare (v6: 8.8); "(limits: Section 7)." is on page 8 |
| statements | Impact Statement and AI Disclosure both on page 9, before the References |
| `r31_audit.py` | 0 mismatches (Qwen3: G 130, L 75/16/8, W 0/0/0, 0.1964) |
| `r31_v6_checks.py` | 0 mismatches with the locked `a31_verdicts.json` |
| `check.py` | passed (no bare decimals) |
| `bound_audit.py` | 88 hits, 0 violations |
| REPRODUCE | 0 mismatches |
| fresh tectonic build in a temporary directory | exit 0, 136 pages, 0 undefined references or citations |
| overfull boxes, missing characters | 0, 0 |
| xdvipdfmx warnings | 38 "Object @table.N already defined". This is the same set as in v6 (38); none is an error. |
| fonts | 82 fonts, all embedded |
| anonymity | 1 hit: "Tian" on page 10. This is the reference author "Tian, Y." (Hao et al.), the same false positive as in v2–v6. |
| supplement | 670 files, no hits, no absolute paths |
| offline Figure 3 | PASS: unpacked into a fresh temporary directory outside git and run with `python -I recompute.py`; exit 0; both tamper tests exit 1 |
| visual check | Viewed pages 1–3, 6–9 (Abstract, Figure 1, Figure 3, Conclusion, statements), 12–14 (Appendix A, Table 2), 31–34 (end of Table 4 with ‡, Tables 5–7), 60–61 (Appendix B v17–v20) and 116 (D.15) |

## 1. Definition of composability (§2 of the brief, P0)

- **Problem.** The setup said "The default, locked in every round, is copy composability" with R_2N ≥ 90% / ≤ 20%. That is false
  for earlier rounds: for example, round 1, P2 used R_2N ≥ 0.70 (Table 7).
- **Location.** `sections/03_setup.tex`, readers-and-metrics paragraph.
- **Before.** "We evaluate composability for a stated set of readers, path and horizon. The default, locked in every round, is
  \emph{copy composability}: an editor composes if its one-way R_2N (two cycles; plus path unless stated) is at least 90% and fails if
  it is at most 20%."
- **After.** "Unless otherwise stated, we evaluate copy composability over two cycles on the one-way plus path: an editor composes if
  R_2N is at least 90% and fails if it is at most 20%. Historical verdicts keep the thresholds of their own locked tests (Appendix A)."
  R_k, M̄_k and J_k remain separate quantities. The readers/path/horizon relativity is still stated in the introduction's definition.
- **Numbers and verdicts changed.** No.

## 2. Appendix A (§3 of the brief, P0)

### 3.1 Round labels
- **Before.** "labelled v1--v16 in the tables".
- **After.** "labelled v1--v20 in the tables and in the supplementary material (which files each round's protocol under rounds/v1/
  to rounds/v20/); the experiment directories of the code are numbered differently (the twentieth round is round31), and the
  reproduction ledger REPRODUCE.md names the directory behind every table."

### 3.2 Table 5 (timeline)
- **What changed.** `timeline_table.py` now generates v17–v20 from git:
  - first commit of the round's directory;
  - each unit's lock date, taken from `protocol_lock.json` `units`;
  - report date: the first commit of `REPORT.md`, or, where there is none (v17, v19, v20), the first commit of the last
    `results/*verdicts*.json`, excluding smoke files;
  - amendment dates from commit subjects.
- **Rows.**
  - v17: first commit 2026-12-11; locks 2026-12-11 (E1, E2, E3) and 2026-12-13 (E1b).
  - v18: 2026-12-13, five units (A, A′, B, C, C2).
  - v19 and v20: 2026-12-14.
- **Caption.** It now explains per-unit dates and the report fallback, and points to Appendices D.8, D.13, D.14 and D.15.

### 3.3 Table 7 caption
- Now states "The table covers rounds v1--v16; for v17--v20 the locked rules are given with their results in Appendices D.8, D.13,
  D.14 and D.15 …". Rows are unchanged.

### 3.4 Generalizations
- **Plan committed "before any data of the round existed".** Changed to "before its confirmation chains were decoded (for the two
  re-analyses of the twelfth round, before their predictions were computed)", with the v20-B pass rule named as the one exception.
- **Pre-lock pipeline, "each round (i) generated fresh confirmation worlds …".** Changed to "The default pipeline before a lock, set in
  the first rounds, was …", followed by the departures:
  - reused worlds or chains;
  - decoder-only gates in place of the reconstruction gate;
  - frozen editors in v19/v20 (Experiment A on new scenes, Experiment B on the nineteenth round's test scenes).
- **Gates, "Every round … G2-0 to G14-0".** Changed to "From v2 to v16 … G2-0 to G16-0"; later rounds used unit gates (the v18 lookup
  gate, the v19/v20 dev gates).
- **Bootstrap, "2000 resamples".** Kept as the default of 2,000, with these additions:
  - v18/v19 resampled seeds, then worlds or blocks, 2,000 times;
  - v20 used 5,000: Experiment A resamples 21 items of 8 scenes with seeds fixed; Experiment B resamples scenes paired across arms.
- **"fresh confirmation worlds" in `E_data.tex`.** Now "by default, 160 freshly generated confirmation worlds … (units that reused
  earlier confirmation worlds or scenes say so)".
- **`F_reproduction.tex`.** Changed from "the deviations log, the run ledger, the report" (implied for every round) to "most rounds
  also keep a deviations log, a run ledger and a report".
- **Design-flaws list.** New item for v17–v20:
  - reuse of fifth- and seventh-round worlds;
  - E1b locked after the Gemma results;
  - the v18 amendments;
  - frozen editors;
  - Experiment B as a re-test with a post-lock pass rule.
- **"When what was decided".** Rewritten:
  - dates are per unit;
  - the report fallback;
  - every change after a lock goes to an amendment, erratum or deviation log;
  - the Experiment B timing (see 4).
- **Removed-conditions table.** Now states that it covers v1–v9 and points to Table 4 for later demotions.

### 3.5 Appendix B (v17–v20)
- New paragraphs, taken from the round records, for:
  - **v17:** per-unit locks; E1b locked two days later; reused worlds; a code change after the E1 lock, recorded as deviation 5 in the
    eighteenth round's report; no deviations log of its own.
  - **v18:** Amendments 1 and 2; shell lock script; analysis inside decoding jobs; no multiplicity correction; one descriptive measure
    added after the lock; D post hoc.
  - **v19:** Amendment 0; descriptive post-unblinding analyses; P0-B erratum.
  - **v20:** deviations 1–5 before the lock and 6–8 after; the post hoc parts are labelled as such.
- No post hoc analysis is presented as preregistered.

## 3. Experiment B timing (§4 of the brief, P0)

- **Evidence (git, `experiments/round31/DEVIATIONS.md`).**
  - The lock commit (2a5612ef) is dated 2026-12-14 05:28:59 +0800.
  - Deviation 6, "Experiment B decision rule written before its outputs", was committed 05:40:02, 11 minutes later.
  - The Experiment B decodes (job 81926) started 05:59:53, 20 minutes after that.
  - The lock fixed the expected direction and the bootstrap. The explicit pass rule is deviation 6.
- **Changes.**
  - **Table 4.** The v20 B/DiD row now carries ‡, and the caption note states: expected direction and bootstrap at the lock; pass rule
    recorded after the lock and before any Experiment B output; a controlled re-test on previously used scenes whose layer-5 results had
    been seen; the verdict is the one obtained under that rule. Implemented in `predictions_table.py`; `predictions_all.json` ids
    unchanged.
  - **Same wording elsewhere:** Appendix A ("When what was decided", "Rounds"), D.15 opening, Section 4 (the "rule written" became "pass
    rule recorded"; the compute-cost caveat is kept), setup and intro protocol sentences, the AI Disclosure, and the claim ledger
    status of CL95.
  - **Verdict.** It stays confirmed, as locked. The text says it is not a blind test.
- **Numbers and verdicts changed.** No.

## 4. Abstract and language (§5 of the brief, P1)

- **BART C1-P.**
  - **Before:** "the same objective confined to the clean-state subspace copied perfectly and agreed with a state readout at step 1".
  - **After:** "the same objective, with its update projected onto the clean-state subspace, copied perfectly at step 1 with readout
    disagreement at most \CLeightyoneBartPDMax (0.05), yet no trajectory survived two cycles". R1 = 1.00, D ≤ 0.05 and R_2N = 0 are
    the existing macros and ledger values.
- **Qwen two-lap result.**
  - **Before:** "In 130 of 168 new Qwen3 scenes that passed control and copying checks, all three seeds … more often than they
    regained it." This read as if 130 of the 168 were the result.
  - **After:** "Of 168 new Qwen3 scenes, 130 passed control and copying checks; on these, each of three seeds … lost perfect lookup
    performance between consecutive cycles in more scenes than it regained it."
  - The same per-seed wording ("each of three seeds", "in more scenes than it regained it", "at least one wrong in the second") is now
    in intro Q3 and in the conclusion.
- **Figure 3 definitions are unchanged:** G 130; L 75/16/8; W 0/0/0; Δ_lap = mean of (L−W)/168 = 19.64 [16.27, 23.02]. The
  denominator stays 168.
- **Kept:** the seed 87 caveat (post hoc), the Gemma existence-only claim and the failed joint prediction.
- **Not added:** a seed-overlap analysis.
- **Abstract "got the copy and both lookups right".** Now "got all three right".
- **Section 3 prefix caveat** shortened to a pointer to Section 7. The full limitation ("8 of the 8 token prefixes …") is unchanged in
  Section 7.
- **Numbers and verdicts changed.** No.

## 5. Layout

- **Table 2** (`tab:rounds`) changed from `[H]` to `[tp]`. It grew with v17–v20 and no longer fit on page 12, which left large vertical
  gaps; it now sits at the top of page 13. No template, margin or font-size change; no negative spacing.
- **Table 7 caption** punctuation fixed ("; The table covers" → ". The table covers").

## 6. Regenerated files without content change

- `figs/fig1.pdf`, `fig_laps.pdf` and `fig_laps_main.pdf` differ from v6 only in the embedded CreationDate (5 bytes each).
- The input hashes in `REPRODUCE.md` and the manifest now include the `protocol_lock.json` files of round27–round31 that the timeline
  reads, plus the new hashes of `claims.yaml` and `claim_map.yaml`.
- `bound_audit.json` gains the hit for the new abstract macro.

## Limits and open issues

- **Page 8 margin.** 6.8 lines, down from 8.8 in v6. That is still above the 5 the brief asks for.
- **Report dates in Table 5.** For v17, v19 and v20 the report date is a verdict-file date, because these rounds have no report file;
  the caption says so.
- **Lap loss.** Confirmed only on Qwen3 32B at layer 28. Gemma shows existence only, and the joint prediction was not met.
- **Experiment B.** It is a controlled re-test, not a blind test; its pass rule postdates the lock by 11 minutes.
- **For the authors to confirm:** the AI Disclosure wording.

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
