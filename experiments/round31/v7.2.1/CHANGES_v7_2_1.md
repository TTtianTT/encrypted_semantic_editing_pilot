# Paper v7.2.1: changes against v7.2

Baseline: `cc/paper-v7.2` (paper v7.2, PDF SHA-256 `a4911170…`, 137 pages). Layout fix only. No new experiment, model call, decode,
training, tuning or statistical analysis; no change to experiment data, protocols, thresholds, verdicts, deviation logs or any earlier
archive; abstract, introduction, body text, theory and conclusion unchanged.

Final artefacts:

| artefact | where | SHA-256 |
| --- | --- | --- |
| paper PDF (137 pages) | `paper_v7_2_1.pdf` (this folder) | `b8ad095bc7ca9a46f22d7151a2680eecbcd2b86bf663911ecd4e0d7768d396f9` |
| upload ZIP (670 files, 2,765,932 bytes) | outside the repository, `<SUBMISSION_DIR>/supplement_anon_v7_2_1.zip`; not pushed | `66e5af24aa0cf84ae7bfb11ed30549bf0cb200b6883421de28bf0d2e3105015f` |
| Figure 3 offline package | `fig3_offline.zip` (this folder; byte-identical to v7–v7.2 and to `fig3_offline/` in the ZIP) | `d2a5e2b2aea6ea1602f38d02d117a786aae820e1b958fda31bc2c90bc32b4605` |

Reports: `build_v7_2_1.log` (full build, outside-repository directory written `<SUBMISSION_DIR>`), `submission_check_v7_2_1.md` (now
with section (7), table numbering and links), `supplement_check_v7_2_1.md`, `independent_zip_check_v7_2_1.md`.

## The fix: Table 16 was skipped

- Symptom (v7.2 PDF): Table 15 (twelfth round, pp. 76–81) was followed directly by Table 17; no Table 16; 59 tables numbered 1–60.
- Cause: `longtable` steps the `table` counter at every `\begin{longtable}`; the multi-panel tables therefore put
  `\addtocounter{table}{-1}` before every continuation panel. In `paper/scripts/v12_tables.py`, `mp()` built two longtables (the MP
  screen and its non-composing seed-cells) and returned them as one part, so `main()` stepped the counter back only once for both:
  `v12.tex` had 8 longtables and 6 step-backs. The other multi-panel generators (`v11_tables.py` 9/8, `v13_tables.py` 5/4,
  `ws_all.py` 2/1) were already consistent.
- Fix (generator, not the generated file): `mp()` returns its two longtables as two parts (`return L, L2 + end()`), `main()` unpacks
  them (`*mp()`), and `main()` asserts that the generated file has exactly one step-back per continuation longtable. The regenerated
  `v12.tex` differs from v7.2's by one added line (`\addtocounter{table}{-1}` before the second MP panel); every row and value is the same.
- Result: 59 tables numbered 1–59 without gaps; the former Tables 17–60 are now 16–59 (the thirteenth round is Table 16). All table
  references are `\ref`s and follow automatically. No hard-coded table number in the paper sources needed a change (the only literal
  table numbers that reach the PDF name Table 1, which is unchanged).

## New guard: `submission_check.py` section (7)

On the fresh build (main.aux kept): caption lines `Table n.` must read 1..n_max with no gap or repeat, on non-decreasing pages;
every `Table n, continued` lies between the captions of tables n and n + 1; every `tab:` label is on its caption's page; every label's
PDF destination is on the page LaTeX recorded; no internal link names an undefined destination. A FAIL ends the run with a non-zero exit.
Positive control: on the v7.2 PDF the check reports number 16 missing (FAIL); on v7.2.1 it passes.

## Content unchanged

The page text of the whole v7.2 PDF, with every table number ≥ 17 lowered by one in its table mentions (267), equals the v7.2.1 page
text on all 137 pages (whitespace collapsed); without the shift only 93 pages are equal. So every number, verdict, line and page break
is as in v7.2. Main text with the conclusion ends on page 8 with 6.8 lines spare.

## Build and checks (final build)

r31 audit 0 mismatches; r31_v6_checks no mismatch with the locked values; bound_audit 0 violations; REPRODUCE 0 mismatches;
`check.py` passed; 137 pages, 0 undefined references, 0 overfull boxes, 0 missing characters, 82 fonts all embedded; PDF anonymity:
1 hit, "Tian" in the reference of a cited paper (Hao et al.), not an author of this submission; table numbering and links (7) PASS:
59 captions 1–59, 34 continued headers in place, 59 table labels on their caption pages, 112 labels on the recorded pages, 531 links,
0 undefined; final ZIP: all checker sections PASS (checksums, 47 protocol/lock files, commits, anonymity) and 9 of 9 regression tests
as expected; Figure 3 offline package PASS. The new ZIP differs from v7.2's in `paper/scripts/v12_tables.py` only.
Not run (as in v7.2): the README's `python3 -m venv` and `pip install` lines (no `ensurepip` on the cluster's system Python; pip needs
network); the documented alternative line was run instead (mismatches 0, `fig3.pdf` written outside the package).
