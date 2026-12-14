# Independent check of the final upload ZIP (paper v7.1)

Separate from `supplement_check.py` (whose report is `supplement_check_v7_1.md`): shell tools and git only, run on 2026-12-14 on the
final ZIP after the rebuild from the committed tree. The ZIP is kept outside the repository (`<SUBMISSION_DIR>/supplement_anon_v7_1.zip`)
and is not pushed.

- ZIP: 2,765,007 bytes, 670 entries, SHA-256 `f70e3ed5446bab735fc665171c874f8e5439e1af0bb4f1cdcfb41ed1c121b128`.
- Unpacked into a fresh directory outside the repository (not inside any git work tree).
- `sha256sum -c SHA256SUMS`: 669 of 669 entries OK (the 670th file is `SHA256SUMS` itself).
- ZIP metadata (`zipinfo`): every entry `-rw-r--r--`, one timestamp (2026-01-01 00:00), no ZIP comment.
- Identity terms (case-insensitive; user name, repository owner and name, mail domain, local absolute path prefixes, code-hosting
  host, submission directory, worktree name), searched in every text file, every file name and the decompressed content of all 20
  `.json.gz` members: 0 hits.
- No `.git*`, `REPRODUCE.md`, report, plan, instruction, chat or log files. Seven file names match "report"/"plan" patterns; all are
  Python scripts (`report_ci.py`, `report12.py`, `report15.py`, `report16.py`, `plane_angles.py`, `p_transplant.py`).
- Commit identifiers: every hexadecimal token of 7 to 40 characters in the text files and decompressed `.gz` members
  (12,108 distinct tokens; longer hex runs split into 40-character pieces) was resolved with `git cat-file --batch-check` against the
  repository's object database (all branches, every object type, abbreviations allowed): 0 resolve to a commit, tree or blob.
  Positive control: `b5a6b7e8`, `bae7b372`, `6681f70c`, `98fa1f3` (identifiers removed from the package) all resolve to commits.
- Figure 3: `fig3_offline/` of the unpacked ZIP run with `python -I recompute.py` in its own directory (job on the compute node; the
  environment's Python with numpy and matplotlib): exit code 0, `mismatches 0`, `fig3.pdf` written; Qwen3 32B G = 130, L/W per C3-U4
  seed 75/0, 16/0, 8/0, net lap loss 0.1964 [0.1627, 0.2302]; Gemma 2 2B G = 123. The README's `python3 -m venv` and `pip install`
  steps were not run (they need network access).
