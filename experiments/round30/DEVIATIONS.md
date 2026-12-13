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
