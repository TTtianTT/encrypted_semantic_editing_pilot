# Paper v7.1: changes against v7

Baseline: `cc/paper-v7` (paper v7, PDF SHA-256 `b7a72a96…`, 136 pages). No new experiment, model call, decode, training, tuning or
statistical analysis; no change to experiment data, protocols, thresholds, weights, locked verdicts or the v1–v7 archives (checked
with `git diff origin/cc/paper-v7 -- experiments/`: only this folder is new; every `protocol*.json` unchanged; the v1–v6 archive hashes
verify). Round 32 was not started.

Final artefacts:

| artefact | where | SHA-256 |
| --- | --- | --- |
| paper PDF (137 pages) | `paper_v7_1.pdf` (this folder) | see `sha256sum`; recorded in the final report |
| upload ZIP (670 files, 2,765,007 bytes) | outside the repository, `<SUBMISSION_DIR>/supplement_anon_v7_1.zip`; not pushed | `f70e3ed5446bab735fc665171c874f8e5439e1af0bb4f1cdcfb41ed1c121b128` |
| Figure 3 offline package | `fig3_offline.zip` (this folder; byte-identical to v7's and to `fig3_offline/` in the ZIP) | `d2a5e2b2aea6ea1602f38d02d117a786aae820e1b958fda31bc2c90bc32b4605` |

Reports in this folder: `build_v7_1.log` (full build; the outside-repository directory of the ZIP is written `<SUBMISSION_DIR>`),
`submission_check_v7_1.md`, `supplement_check_v7_1.md` (checker of the final ZIP, with regression tests),
`independent_zip_check_v7_1.md` (shell and git check of the same ZIP), `supplement_check_v7_baseline.md` (the v7 anonymiser's package
under the v7.1 checker, for comparison).

## P0: anonymous supplement

**2.1 Commit identifiers.** Before: the package written by the v7 anonymiser held 26 identifiers of the repository's commits: the 4
unit commits of the seventeenth round's lock file and the 5 of the eighteenth's (nested `units` fields), abbreviated commits in
`protocol.json` of v10, v11, v13 and v14 (directories `_v9`, `_v10`, `_v12`, `_v13`), and 13 in scripts (`predictions_table.py`,
`derived_r22/r25/r26/r28/v14/v15/v16.py`, `composability_mechanisms_v9/dr.py`); it also shipped `anon_words.py` (SHA-256 of short
author words, invertible by dictionary). After: `supplement_anon.py` reads every commit of the local history at run time
(`git rev-list --all --reflog`, 527) and replaces any 7–40-hex token that is a prefix of one of them, at any depth, by `<git-commit>`;
in lock files every commit becomes its commit date (`lock_date`, `units` → dates) with a note `anonymised`. Unit names, model
revisions (40 hex, not commits of this repository) and data/weight SHA-256 are kept. The original lock files are untouched. Scripts that
hold or import the author-word hashes are left out (`anon_words.py`, `fig3_offline.py`, `submission_check.py`, `supplement_anon.py`,
`supplement_check.py`). Final ZIP: 0 identifiers (checker and, independently, `git cat-file` on all 12,108 hex tokens: 0 resolve).

**2.2 Layout.** Before: Appendix A and F referred to `rounds/` and to `REPRODUCE.md` in the supplement; the hash list used other paths.
After: the package keeps the repository's `experiments/<directory>/` paths; `PROTOCOLS.md` (generated) maps v1–v20 to directories and
lists all 47 protocol and lock files with lock date, original SHA-256 and package SHA-256; Appendix A, Appendix F, the README and
`generated/supplement/protocol_sha256.md` use the same layout; `REPRODUCE.md` stays in the repository only.

**2.3 Lock dates.** Before: Table 2 gave v17 as 2026-12-11 only. After: Table 2 gives each round's first lock, with later unit locks in
parentheses (v17: 2026-12-11; E1b 2026-12-13), and Table 5 each unit's date (v17 E1, E2, E3 2026-12-11 and E1b 2026-12-13; v18 all
units 2026-12-13). Dates are read from git (`lock_cell` in `appendix_tables.py`).

**2.4 Upload ZIP.** New: deterministic ZIP (sorted entries, one timestamp, mode 0644, no comment or extra fields) with code, anonymised
protocols, the Figure 3 package, an English README (shortest Figure 3 steps), `PROTOCOLS.md`, `ANONYMISATION.md` and `SHA256SUMS`
recomputed on the anonymised files. Kept outside the repository and not pushed.

**2.5 Checker and regression tests.** New `paper/scripts/supplement_check.py`, independent of the packager (re-implements the
documented transform; reads commits, identity terms and protocol files from git at run time; scans names, nested `.gz`/`.zip` content and
ZIP metadata; runs Figure 3 from the unpacked ZIP with `python -I` outside any git tree, plus the two tamper tests). Regression tests on
modified copies, all as expected: A1 nested full commit in a lock file → fail; A2 8-character commit in a code comment → fail; B1
protocol deleted → fail; B2 protocol moved → fail; C1 `SHA256SUMS` entry altered → fail; C2 protocol altered with sums kept → fail; C3
original SHA-256 in `PROTOCOLS.md` altered → fail; C4 package SHA-256 of an anonymised lock in `PROTOCOLS.md` altered → fail; D 11 real
Hugging Face revisions and 64-hex data/weight hashes added → pass. Figure 3 tamper tests (expected G + 1; one repeated COPY EOS flag
flipped): both exit 1. `submission_check.py` now checks the final ZIP (`SUPP_ZIP`) and compares its `fig3_offline/` with the package.

## P1: intervals (Section 2, Section 4, Appendix A)

Before: Section 2 said "Intervals are 95% bootstraps …" without naming the 97.5% exception; the layer-5 state-supervision contrasts printed
no level. After: Section 2 says "unless otherwise specified" 95% and names the exception (the two layer-5 state-supervision contrasts
use `\CLninetytwoLevel`% = 97.5% two-level intervals; other resampling units stated where used); Section 4 marks C3−C1 0.01 [0.00, 0.05]
and C3-U4−C1-U4 0.75 [0.58, 0.95] as 97.5% two-level intervals and the DiD 66.7 [62.5, 70.8] as 95% with scenes resampled in pairs;
the Figure 3 interval stays 95% over items with seeds fixed; Appendix A states the same. Methods unchanged.

## P1: ideal phases, Fourier-pair rotation and measured geometry

Before: Section 4 said states "sit at angle 2πkx/N" in each plane and that Ω is the rotation "in each harmonic plane's" Fourier pair.
After: Section 4 separates (a) the ideal harmonic model (phase 2πkx/N), (b) the algebraic identity that Ω is the rotation by 2πk/N in
the coordinates of each Fourier pair, whatever the measured angles, and (c) the measured codes (orthonormalized in increasing k;
projected angles deviate by up to 0.15 rad per step in the fundamental; Appendix D.12). Appendix C consequence (i) now says Ω maps the
span of each Fourier pair to itself, that this is not a statement about geometry (a rotation in orthonormal coordinates only if
A_k ⊥ B_k and ‖A_k‖ = ‖B_k‖; the Gram–Schmidt planes need not be preserved where pair spans are not orthogonal), and that Proposition 1
and consequence (i) use neither circularity nor ideal phases while Lemma 1 and Propositions 2–3 assume the ideal code. Proposition 1 is
unchanged (affine independence, exact affine cyclic shift, rank ≥ N−1, N−gcd(N, s)).

## P1: Appendix A

- 5.1 Editors: v19 tested frozen editors (P0-A, P1-B) beside 12 new layer-5 editors trained before its lock (P1-A); v20 used only
  previously trained editors (Pre-lock paragraph and the v17–v20 design item).
- 5.2 Post-lock changes are amendments, errata or documented deviations (Lock paragraph, "When what was decided", intro); the v20-B
  disclosure is kept in full; "its verdict (confirmed under that rule) is unchanged" replaces wording that implied the pass rule
  existed at the lock (Appendix A, Appendix D.15, Table 4 footnote).
- 5.3 Table 7 covers v1–v16; v17–v20 rules are in Appendices D.8, D.13, D.14, D.15 (Table 4 caption, Table 7 caption, "All
  predictions" and "Locked rules" paragraphs; generators `predictions_table.py`, `appendix_tables.py`).
- 5.4 Table 10 has 24 rows (v1–v9: 17; v15: 5; v16: 2); the two historical confirmation rates (0.693, 0.733) use the v1–v9 subset;
  rates and verdicts unchanged; "24 in all" for demoted entries of all rounds.

## P2: polish

- Abstract: "a decoder-trained editor with its update projected onto the clean-state subspace achieved perfect one-step copying …".
- Kept: G = 130, denominator 168, 19.64 points, the seed-87 post hoc caveat, Gemma existence only, the failed joint prediction, the
  unrolling cost caveat, every limitation. No seed-overlap analysis. AI disclosure unchanged (no review claimed that was not done).
- Space for these changes (page 8 kept at 6.8 lines spare): the constant-vector argument moved from Section 3 to Appendix C
  consequence (iii); a duplicated sentence in Section 3 and the exception detail of S-RRR-6 in Section 4 (in Appendix D.15) removed;
  intro protocol sentence shortened (still says the lock is ours and points to the exceptions in Section 2).
- PDF links: all 112 labels resolve to the page LaTeX recorded; the duplicate-destination warnings for the longtables (Tables 14–18;
  38 warnings, as in v6/v7) keep the first anchor, which is on each table's caption page, so no link jumps wrongly. Table 10's anchor was
  one page early (p55, caption on p56); a `\clearpage` before it (the table already started on a new page) fixes that.
- Table 2: the v17 later-unit date is on its own line.

## Build and checks (final build)

r30/r31 audit 0 mismatches; r31_v6_checks no mismatch with the locked values; bound_audit 0 violations; REPRODUCE 0 mismatches;
`check.py` passed; 137 pages, 0 undefined references, 0 overfull boxes, 0 missing characters, 82 fonts all embedded; main text ends on
page 8 with 6.8 lines spare (statements after the conclusion, before the references); PDF anonymity: 1 hit, "Tian" in the reference
of a cited paper (Hao et al.), not an author of this submission; Figure 3 offline package and both tamper tests pass; final ZIP: all
checker sections and 9 of 9 regression tests as expected; independent shell/git check of the same ZIP passes.
