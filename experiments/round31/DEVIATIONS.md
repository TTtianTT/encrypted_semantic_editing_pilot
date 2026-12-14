# Round 31 deviations and notes

Appended in order; nothing earlier is rewritten.

## Before the lock

1. **dev31 family replaced (novelty audit).** 'The {item} test runs on' contains a text part found in earlier files; it was replaced by the
   reserve 'The {item} sermon is given on' (PLAN section 2 rule) before any model output (`results/prep31_scenes.json`, `replacements`).
   conf31 needed no replacement.
2. **Slot positions.** conf31 slot positions are Qwen3 8-11 and Gemma 9-12 (round 30: ID 9 / 10, both new 12-17 / 13-17). The new
   templates are shorter than round 30's both-new templates, so they overlap the ID positions and barely the old both-new positions
   (Gemma 12: 3 scenes). Differences between the round-30 both-new results and conf31 can therefore not be attributed to template or
   position alone; the paper says so.
3. **Smoke analysis fix.** `a31 --part analyze --smoke` failed (the clean slot's lap table looked up a missing key); fixed before the
   lock; no confirmation data existed.
4. **Dev smoke results** (dev31, 56 scenes, 1,000 bootstrap replicates; not a confirmation): Qwen3 G 40, L 23/8/5, W 0/1/0; Gemma G 47,
   L 5/5/11, W 0/0/0; repeat decoding 2 of 1,680 (Qwen3) and 0 of 1,680 (Gemma) lookup records differ, no L or W change; clean slot k and
   k+7 identical on every record; truncation trigger not set. No hypothesis, metric or rule was changed after seeing them.
5. **Unit tests** `test31.py` pass (design balance, scorers, four-cell counts, bootstraps, laps).

## After the lock

6. **Experiment B decision rule made explicit (written before any Experiment B output existed).** The lock states the expectation
   'DiD > 0' and the bootstrap but no pass rule. We count it as went as expected if the scene-bootstrap 95% interval of DiD lies above 0
   and at least two of the three per-seed DiD values are positive (the shape of the round-30 rules), against expectation otherwise. It is
   a controlled re-test on layer-5 data already seen, and is reported as such.
7. **Descriptive diagnostic after unblinding (no decision rule).** After Experiment A was unblinded we added `diag31.py`: for every
   in-table wrong lookup answer, the day whose code it is (offset from the target day; whether it is the source day of the prompt's
   sentence), on conf31 and on the round-30 both-new records. Prompted by the two worked examples, whose lap-2 answers are the source
   day's codes. Reported as descriptive only.
8. **Ledger id.** The Experiment B test id in `results/predictions.json` was shortened from `B/DiD_layer5_minus_layer10` to `B/DiD`
   (an unbreakable id overflowed the claims table); the verdict and values are unchanged.
