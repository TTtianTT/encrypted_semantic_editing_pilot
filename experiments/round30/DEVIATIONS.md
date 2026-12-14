# Round 30 deviations and amendments (time order)

1. **Amendment 0 (2026-12-14, before the lock, no model output seen).** Context novelty of ID scenes and test worlds narrowed from
   "no earlier world file" to "not in the frozen editors' train / dev worlds nor in the round-29 confirmation worlds" (PLAN, Amendment
   0); a context count without any model found 1–5 unused contexts per old item with quantities 2–9 against about 53 needed. Overlap
   with other earlier world files is reported: dev30 83 of 84, conf30 163 of 168, test30 165 of 168 ID contexts.
2. **Renderer, quantity 1 (before the lock).** The first scene job stopped at the renderer equivalence check because training worlds
   include quantity 1 ("There is 1 copy."); `lib30.render` now reproduces that wording (scenes still use quantities 2–9). Infrastructure
   and code fix, no model run.
3. **Lock file name (before the lock).** The lock is written to `protocol.json` (not `protocol_lock.json` as first planned), so that
   `protocol_lock.json` can record the lock commit in the form the paper's ledger scripts read for every earlier round.

After the lock (a06b324c) no rule, threshold, file or analysis was changed. Notes:

4. **P0-B constrained readout.** Teacher forced, so it does not depend on the generation limit; it was computed once, with the 64-token
   replay (as the code locked it). The saved round-29 texts carry no EOS flag, so the last-day re-scoring of saved texts treats every
   output as ended; this explains one world of difference (clean slot, last, 123 vs 122) against the identical 16-token replay.
5. **Descriptive, after unblinding (not pre-registered).** S-RRR-6 counts in P1-B (computed by the locked code, no expectation); the
   identification of the seven Gemma both-new COPY-error blocks (one object-template pairing); the drop of C3-U4 J14 between 600 and
   1,200 updates for seeds 91 and 92.
6. **Failed jobs.** 81844 (renderer assertion on quantity 1, deviation 2) and 81845 (no unused context, Amendment 0); both before the
   lock, no model output.
7. **Ledger.** `ledger30.py` writes `protocol_lock.json` (lock commit) and `results/predictions.json` from the verdict files after the
   confirmation runs; it reads only.
