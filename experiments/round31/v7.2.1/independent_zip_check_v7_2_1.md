# Independent check of the final upload ZIP (paper v7.2.1)

Shell tools and git only, plus one run of the README's commands, on 2026-12-14, on the final ZIP built from the committed tree. The
ZIP is kept outside the repository (`<SUBMISSION_DIR>/supplement_anon_v7_2_1.zip`) and is not pushed.

- ZIP: 2,765,932 bytes, 670 entries, SHA-256 `66e5af24aa0cf84ae7bfb11ed30549bf0cb200b6883421de28bf0d2e3105015f`.
- Against the v7.2 ZIP: the `SHA256SUMS` lists differ in one entry, `paper/scripts/v12_tables.py` (the fix); every other file is identical.
- Unpacked into a fresh directory outside the repository (`<SUBMISSION_DIR>/check_66e5af24/`), not inside any git work tree.
- Checksum coverage: 670 files, 669 entries in `SHA256SUMS`; every file except `SHA256SUMS` itself has an entry.
- ZIP metadata (`zipinfo`): every entry `-rw-r--r--`, one timestamp (2026-01-01 00:00).
- Identity terms (as in v7.2: user name, repository owner and name, mail domain, local path prefixes, code-hosting host, submission
  directory, worktree name) in every text file, file name and decompressed `.gz` member: 0 hits.
- Commit identifiers: 12,108 distinct 7–40-character hexadecimal tokens resolved with `git cat-file --batch-check`: 0 resolve to any
  object. Positive control: `1efd7098` and `22d619a6` resolve to commits.
- `PROTOCOLS.md` still names the v20 Experiment B exception and points to "Appendix D.15 of the paper".

## README commands, run line by line (from `supplement/`, compute node, system `python3` 3.12)

| line | exit | result |
| --- | --- | --- |
| `sha256sum -c SHA256SUMS` | 0 | 669 of 669 OK |
| `python3 -m venv ../fig3_env` | 1 | **not completed**: no `ensurepip` on this cluster's system Python (`python3-venv` not installed) |
| `../fig3_env/bin/pip install numpy matplotlib` | not run | stopped after the failed line; would also need network access |
| `mkdir -p ../fig3_out` | run before the alternative below | |
| `../fig3_env/bin/python -I fig3_offline/recompute.py --out ../fig3_out` | not run | |

Documented alternative, `python3 -I fig3_offline/recompute.py --out ../fig3_out`, run with the project environment's Python 3.12
(numpy, matplotlib) in place of `python3`: exit 0, `mismatches 0`, `fig3.pdf` and `results.json` written to `../fig3_out`. Afterwards
the package still has 670 files and `sha256sum -c SHA256SUMS` passes. The venv and pip lines remain unverified on this machine.
