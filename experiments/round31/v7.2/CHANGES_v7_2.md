# Paper v7.2: changes against v7.1

Baseline: `cc/paper-v7.1` (paper v7.1, 137 pages). No new experiment, model call, decode, training, tuning or statistical analysis;
no change to experiment data, protocols, thresholds, weights, locked verdicts, deviation logs or the v1–v7.1 archives (checked with
`git diff origin/cc/paper-v7.1 -- experiments/`: only this folder is new; every `protocol*.json` and `DEVIATIONS*` file unchanged;
`p9.py` and `p9b.json` unchanged; the v1–v6 archive hashes verify; v7 and v7.1 folders unchanged). Round 32 was not started.
Abstract, introduction and conclusion were not rewritten.

Final artefacts:

| artefact | where | SHA-256 |
| --- | --- | --- |
| paper PDF (137 pages) | `paper_v7_2.pdf` (this folder) | `a4911170ac48d50c0b97acbb953e813fcae29b3b2caf244803f685836608fc35` |
| upload ZIP (670 files, 2,765,785 bytes) | outside the repository, `<SUBMISSION_DIR>/supplement_anon_v7_2.zip`; not pushed | `a5077531644695a4d5d2546320518a6ac37eebac0c067dab7b9dfeda83f7bf43` |
| Figure 3 offline package | `fig3_offline.zip` (this folder; byte-identical to v7/v7.1 and to `fig3_offline/` in the ZIP) | `d2a5e2b2aea6ea1602f38d02d117a786aae820e1b958fda31bc2c90bc32b4605` |

Reports: `build_v7_2.log` (full build; the outside-repository directory written `<SUBMISSION_DIR>`), `submission_check_v7_2.md`,
`supplement_check_v7_2.md` (checker of the final ZIP with regression tests), `independent_zip_check_v7_2.md` (shell/git check and
line-by-line run of the README commands on the same ZIP).

## P0: the harmonic-geometry statistic

What `p9.py` computes (unchanged): per training world, the centred codes are projected on each plane; for the fundamental, the
circular deviation of each of the N angular steps (wrap included) from 2π/N, averaged over the steps, taking the better orientation
(±2π/N); then the median over worlds per setting. 0.15 rad is the largest of the 7 natural-order medians (largest 0.143, rounded up).

- Before (Section 4): "the measured projected angles deviate from it (up to 0.15 rad per step in the fundamental)". This read as a
  per-step bound. Before (D.12): "the angle between successive states departs from 2πk/N by at most 0.15 rad in the fundamental".
- After (Section 4): "the median over training worlds of the mean absolute deviation of the fundamental's angular steps from 2π/N is
  at most 0.15 rad in each of seven settings (exploratory; Appendix D.12)".
- After (D.12): the seven settings and the training worlds; the three quantities as computed; every statistic is a median over
  worlds; natural order: ellipticity medians of every 2-D plane ≥ 0.84, fundamental deviation medians ≤ 0.15 rad (the largest of the
  seven, rounded up; "it does not bound single steps, single worlds or the absolute phases"), fundamental energy-share medians
  0.30–0.57; scrambled order σ_max: deviation medians ≥ 0.25 rad (the smallest of the seven, rounded down); exploratory; "These
  measurements cover the two encoder–decoder families only." The existing macros are used; no value changed.
- App C's closing paragraph now says the angular steps of the fundamental deviate from 2π/N (not "from the ideal phases").

## P1: the v20 Experiment B rule (D.15, Appendix A, Table 4, PROTOCOLS.md)

- D.15 now defines the DiD (layer-5 gain of C3-U4 over C3 minus the layer-10 gain, per seed and averaged over the three seeds; 95%
  interval from 5,000 scene-bootstrap resamples shared by every arm and layer) and states the full pass rule: the paired
  scene-bootstrap 95% interval entirely above zero and at least two of the three seed-wise DiDs positive. It keeps: the expected
  direction and bootstrap specified at the lock, the rule recorded after the lock and before any Experiment B output (deviation log,
  entry 6), "confirmed under that rule", 66.7 points [62.5, 70.8], layer 5 seen before, controlled re-test, "not an independent
  preregistered confirmation". Both conditions are stated as having held (seed-wise DiDs all positive; derivable from the per-seed
  counts already printed).
- Appendix A ("When what was decided") and the Table 4 ‡ footnote now state the two conditions; Appendix B points to D.15 for the
  rule. Table 7 covers v1–v16 only, so it needed no change.
- `supplement_anon.py`: `PROTOCOLS.md` no longer says that every decision rule is in `protocol.json`. It says post-lock changes are
  in each round's own records and names the one exception (v20-B), with the pass rule, where it was recorded and the re-test
  caveat, pointing to "Appendix D.15" (read from `main.aux`). No historical protocol, deviation log or verdict was edited.

## P1: Appendix C, "Three consequences"

- Before: (i) summed over all k with "B_k = 0 for a Nyquist line" and called the 2-D pair rotation valid for every k; (iii) said "no
  constant vector writes states exactly" without excluding a constant code.
- After: (i) the basis is cos(kθ₁x), sin(kθ₁x) for 1 ≤ k < N/2 plus cos(πx) for even N (sin(πx) vanishes and is not in the basis);
  this is a basis of the (N−1)-dimensional space of real zero-mean functions; the vector coefficients are unique, lie in S and span
  it, and form a basis of S exactly when the codes are affinely independent. Where Ω exists: the rotation formulas for 1 ≤ k < N/2
  and Ω A_{N/2} = −A_{N/2}. The orthonormal-rotation condition (A_k ⊥ B_k, ‖A_k‖ = ‖B_k‖) is stated for true 2-D pairs only.
  (iii) is restricted to non-constant codes (Nb = 0 forces b = 0 and then all c(x) equal). Proposition 1, its proof, the rank bound
  and N − gcd(N, s) are unchanged; no new result.

## P2: supplement README

- Before: `cd fig3_offline` then a venv inside the package; the package check was a separate later section.
- After: one block, every line run from the unpacked `supplement/` root: `sha256sum -c SHA256SUMS` first (all files except
  `SHA256SUMS`); venv at `../fig3_env`; `mkdir -p ../fig3_out`; `../fig3_env/bin/python -I fig3_offline/recompute.py --out ../fig3_out`.
  The text names the prerequisites (`ensurepip`/`python3-venv`, network for pip) and the alternative for an existing numpy and
  matplotlib. `fig3_offline/` and `fig3_offline.zip` are unchanged.

## Layout

- Section 4's harmonic paragraph was reworded to hold the longer statistic (the Appendix G pointer moved to D.12, "as found for" →
  "as for", "the two main backbones" → "both main backbones"); page 8 keeps 6.8 lines spare.
- Two appendix longtables (Table 14, Table 18) had their link anchor one page before their caption after the Appendix C text grew;
  a `\clearpage` before D.2 and before Table 18 (which already started on a new page) fixes both. All 112 labels now resolve to the
  page LaTeX recorded.

## Build and checks (final build)

r31 audit 0 mismatches; r31_v6_checks no mismatch with the locked values; bound_audit 0 violations; REPRODUCE 0 mismatches;
`check.py` passed; 137 pages, 0 undefined references, 0 overfull boxes, 0 missing characters, 82 fonts all embedded; main text with
the conclusion ends on page 8 with 6.8 lines spare; PDF anonymity: 1 hit, "Tian" in the reference of a cited paper (Hao et al.), not
an author of this submission; PDF destinations: 112 labels, 0 on a wrong page, 0 links to undefined destinations; Figure 3 offline
package and tamper tests pass, byte-identical to the ZIP's `fig3_offline/`; final ZIP: all checker sections PASS (checksums,
47 protocol/lock paths and hashes, commits, anonymity) and 9 of 9 regression tests as expected; independent check of the same ZIP
passes. Not run: the README's `python3 -m venv` and `pip install` lines (no `ensurepip` on the cluster's system Python; pip needs
network); the documented alternative line was run instead (mismatches 0, `fig3.pdf` written outside the package).
