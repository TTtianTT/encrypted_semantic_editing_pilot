# Independent check of the final upload ZIP (paper v7.2)

Separate from `supplement_check.py` (whose report is `supplement_check_v7_2.md`): shell tools and git only, plus one run of the
README's commands, on 2026-12-14, on the final ZIP built from the committed tree. The ZIP is kept outside the repository
(`<SUBMISSION_DIR>/supplement_anon_v7_2.zip`) and is not pushed.

- ZIP: 2,765,785 bytes, 670 entries, SHA-256 `a5077531644695a4d5d2546320518a6ac37eebac0c067dab7b9dfeda83f7bf43`.
- Unpacked into a fresh directory outside the repository (`<SUBMISSION_DIR>/check_a5077531/`), not inside any git work tree.
- Whole-package checksum coverage: 670 files, 669 entries in `SHA256SUMS`; every file except `SHA256SUMS` itself has an entry (0 not
  covered, 0 entries without a file). `fig3_offline/SHA256SUMS` is covered by the top-level list.
- ZIP metadata (`zipinfo`): every entry `-rw-r--r--`, one timestamp (2026-01-01 00:00).
- Identity terms (case-insensitive; user name, repository owner and name, mail domain, local absolute path prefixes, code-hosting
  host, submission directory, worktree name), searched in every text file, every file name and the decompressed content of every
  `.gz` member: 0 hits.
- Commit identifiers: every hexadecimal token of 7 to 40 characters in the text files and decompressed `.gz` members (12,108 distinct
  tokens) was resolved with `git cat-file --batch-check` against the repository's object database: 0 resolve to any object.
  Positive control: `b5a6b7e8` and `03ecd25e` (paper v7 and v7.1 commits) resolve to commits.
- `PROTOCOLS.md` states the one decision rule that is not in a protocol file (v20, Experiment B: pass rule recorded after the lock,
  before any Experiment B output, in the deviation log, entry 6; controlled re-test) and points to "Appendix D.15 of the paper"
  (the number is read from the compiled paper's `main.aux`, so it follows the PDF).

## README commands, run line by line

The five lines of the README's code block were run one after another with `bash -c`, working directory the unpacked `supplement/`,
on a compute node (job via the cluster scheduler), with the system `python3` (3.12) on `PATH`:

| line | exit | result |
| --- | --- | --- |
| `sha256sum -c SHA256SUMS` | 0 | 669 of 669 OK |
| `python3 -m venv ../fig3_env` | 1 | **not completed**: the system Python of this cluster lacks `ensurepip` (Debian package `python3-venv` not installed) |
| `../fig3_env/bin/pip install numpy matplotlib` | not run | stopped after the failed line; would also need network access |
| `mkdir -p ../fig3_out` | not run (run before the alternative below) | |
| `../fig3_env/bin/python -I fig3_offline/recompute.py --out ../fig3_out` | not run | |

The README's documented alternative for an interpreter that already has numpy and matplotlib,
`python3 -I fig3_offline/recompute.py --out ../fig3_out`, was then run from the same directory with the project environment's Python
3.12 (numpy, matplotlib) in place of `python3`: exit code 0, `mismatches 0`, `wrote ../fig3_out/fig3.pdf`; `../fig3_out/` holds
`fig3.pdf` and `results.json`. After the run the package still has 670 files and `sha256sum -c SHA256SUMS` still passes, so nothing
was written inside `supplement/`.

The venv and pip steps are therefore unverified on this machine (environment limit, not a package fault). The README now names the
prerequisite (`ensurepip`, on Debian and Ubuntu the `python3-venv` package) and the network requirement.
