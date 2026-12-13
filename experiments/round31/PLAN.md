# Round 31 plan (statistical round v20): same weekday, two laps

Written 2026-12-14 before any round-31 model run. Branch `cc/round31` from `679de1b6`. Everything is written under `experiments/round31/`;
earlier rounds are read only. Confirmation decodes happen only after `protocol.json` (written once by `lock31.py`, then committed).
No editor is trained in this round; no model, layer, rank or seed is added.

## 0. Question

The same model reads the same source sentence and the same random codebooks at step k and at step k+7: on the plus path of a weekday
chain both steps target the same day. An editor whose first lap (steps 1-7) answers both lookups right at every step, and whose copies
stay right in both laps, can still answer a lookup wrong in the second lap (steps 8-14). We count that case (L) and the reverse (W, first
lap wrong somewhere, second lap all right); each lap offers the same seven opportunities, so a difference L - W is a change of behaviour
between laps and not a cumulative score falling with the number of steps.

## 1. Post hoc analyses of round-30 records (section 1 of the brief; done before this plan, commit 0499fa90)

`posthoc31.py` rebuilt every flag from the raw texts; it is post hoc and cannot change a locked round-30 verdict. Its results (both new:
Gemma G 135, C3-U4 L 18/23/37, W 2/0/0; Qwen3 G 110, L 72/13/3, W 0/0/0; S-RRR-6 0/0 and 1/0) motivate Experiment A; Experiment A uses
new scenes, items, templates and codebooks and is the only confirmation of this round.

## 2. Experiment A: confirmation on new scenes (locked)

**Models and editors.** Qwen3 32B layer 28 (thinking off) and Gemma 2 2B layer 5, weekday, plus path (+1), 14 steps. Frozen editors with
the SHA-256 recorded in round 30's `protocol.json`: S-RRR-6 and every C3-U4 seed of round 30 (Qwen3 87, 88, 89; Gemma 84, 85, 86); no
seed is chosen from earlier results. These are trained weights tested on new scenes, not an independent training replication.

**Scenes (conf31).** 21 new items x 8 new template families = 168 scenes, every item with every family once (`lib31.design`, seed 3101):
item and family indices are shuffled, and the start day is (shuffled item index + shuffled family index) mod 7, so each family has every
start day three times and each day 24 scenes. Colour, quantity (2-9) and status are drawn per scene. Items and family texts occur in no
earlier world, data or code file (audited), and are disjoint from dev31; world ids `wd_conf31_b###` give new codebooks (round-29 rule:
two one-to-one maps from the seven days into the 23 capital letters without A, I, O, no letter at the same position in both, rows shuffled
independently). The families are short, natural, have one weekday slot, no other date cue, and change only words before the slot; the
suffix (status, colour, quantity) is the round-30 suffix. Slot positions are reported per model next to the old ones (ID and round-30 both
new). Reserves (items: easel, ferret, goblet, harmonica, inkwell, javelin; families: 'The {item} picnic falls on', 'The {item} sermon is
given on') replace, in this order, an item or family that fails the novelty audit or a tokenizer check on either model; replacement is
decided before any model output. **dev31**: 14 other new items x 4 other families = 56 scenes (seed 3102), same rules.

**Tokenizer checks (both models, every scene, all seven states).** The seven COPY prompts differ in exactly one token (the slot), every
task prompt (COPY, PREV, NEXT, LKA, LKB) has the COPY prompt's ids up to and including the slot, and the token prefix up to the slot is
not a prefix of any training world of the editors.

**Procedure.** Source sentence, lookup prompts, codebooks and row order are fixed per scene for all 14 steps; only the slot changes. The
editor step T is applied to the previous step's vector only (V_0 = clean code of the start day, V_k = T(V_{k-1})); the same V_k is patched
into COPY, LKA and LKB, each decoded from the unchanged source prompt in a fresh forward pass (no cache across steps or tasks); outputs
are never fed back and the target sentence is never re-encoded. Greedy decoding, COPY at most 64 new tokens, LKA and LKB at most 8
(primary), every record keeps text, new token ids, EOS reached, stop reason and length; prompt hashes and generation parameters are saved,
and every V_k is saved (local, with SHA-256). Controls: unedited, refill (slot replaced by its own clean code) and true target sentence at
step 1; the clean slot (clean code of the target day of step k) at every step.

**Gates.** The round-30 thresholds: unedited and true target COPY >= 0.95 and both lookups >= 0.90; clean slot COPY >= 0.95 and both
lookups >= 0.80 (step 1). Checked on dev31 before the lock (admission; a smoke run of the clean slot and editors on 24 training worlds is
reported alongside) and on conf31's own controls (evaluability, part of the confirmation rule). A model that fails is reported and its
Experiment A is not evaluable; scenes, layers or substitutes are not chosen from confirmation outputs.

**Repeat decoding (numerical noise).** Fixed subset: conf31 scenes whose shuffled item rank plus family rank is 0 mod 8 (one per item, every
family represented, 21 scenes, 12.5%). For the four editors and the clean
slot, every step: (i) the chain recomputed from the start code, maximum absolute difference to the saved V_k; (ii) the saved V_k decoded
again alone (batch size 1, no padding) and (iii) again in a batch of the 21 subset scenes (different padding and batch); agreement of
texts with the main run per task. Plus, on all scenes, agreement of the clean slot's outputs at k and k+7 (identical vector and prompt).
If in (ii) or (iii) more than 2% of lookup records differ, or the subset's L or W of any editor changes, decoding noise is declared
material and the claim below is restricted to existence statements.

**Primary analysis (per model).** G: scenes where the clean slot has COPY, LKA and LKB right at all 14 steps and S-RRR-6 and the three
C3-U4 seeds have COPY right at all 14 steps (no tested editor's lookup is used). For each editor, A (B) = both lookups right at every step
1-7 (8-14); cells (A,B) in G; L = #(1,0), W = #(0,1). **D = mean over the three C3-U4 seeds of (L - W) / 168** (all scenes as the
denominator): the share of test scenes with a confirmed net loss, not a probability for a randomly trained editor. Expectation: D > 0.
Interval: paired bootstrap over the 21 items (each with its 8 scenes; models, seeds, editors and laps share the index), 5,000
replicates, seed 3105, 95% percentile. **Confirmation rule:** both models pass the gates (dev31 and conf31), and on each model D's lower bound > 0 and
L > W for at least two of the three seeds; then we state that the directional loss between laps was confirmed for these two sets of
model weights and this design. Otherwise, if some L > 0, an existence statement only. G empty: not evaluable.

**Reported alongside (no decision rule).** |G| / 168; the four cells and (L - W) / |G| per seed; S-RRR-6's cells and the paired
difference of D against S-RRR-6's (L - W) / 168 (same bootstrap); conditional rate L / (#(1,1) + L); leave-one-family-out D (8 values);
a two-way (item x family) bootstrap; on all 168 scenes the two-lap tables of three-task success (COPY, LKA, LKB) and of joint lookups;
per-editor filtered sets (clean slot right and that editor's COPY right at all steps); the common in-table subset (all 28 lookup answers
of S-RRR-6 and each C3-U4 seed are codes of the scene's tables; depends on the tested answers, format check only); paired transitions
k -> k+7; lookup errors by class (truncated: no EOS within 8 tokens; in-table wrong code; out-of-table letter; not a single letter).
A semantic decline is stated only with in-table wrong-code evidence; otherwise the change is described as a failure of the output protocol.

**Pre-specified truncation sensitivity.** If, for a model, more than half of the second-lap lookup errors of the L scenes (three C3-U4
seeds pooled) are truncated, every lookup of that model (all editors, the clean slot, all steps, all 168 scenes) is decoded again with at
most 64 new tokens and D is recomputed on it as a sensitivity result; the primary result stays the 8-token one. No other alternative.

## 3. Experiment B: the two layers on the same scenes (controlled re-test, not blind)

Layer 5 has been seen; this is a controlled comparison, not a confirmation. Gemma 2 2B weekday, test30 (168 scenes of round 30), C3 and
C3-U4 at 1,200 updates, paired seeds 90-92: layer 5 = the round-30 P1-A editors, layer 10 = the round-29 `b29` editors (hashes from
`round29/protocol_B.json`). Checks before the run: both layers' training latents list the same worlds, positions and order (the batches
and paths of seed s are then the same at both layers), the editor files' hashes, the layer of each file, the renderer (ID family equals
round 27's template on test30), the engine, tokenizer and precision. Run (plus path, 14 steps, COPY, PREV and NEXT, round-30 decoding
lengths): the six layer-10 editors, the clean slot at every step at both layers, the true target sentence at every step (no patch), and
the six layer-5 editors rerun with the same code (Gemma 2B is cheap; a rerun under one code path is the unified setting the brief asks
for if records cannot be matched). The primary comparison uses the reruns at both layers; the agreement of the layer-5 rerun texts with
the round-30 P1-A records is reported (and the round-30 records are not changed).

**Measure.** J14 per scene (COPY, PREV and NEXT right at every step 1-14; the round-30 parsers). **Difference in differences:**
DiD = mean over seeds of [J14(C3-U4) - J14(C3)] at layer 5 minus the same at layer 10, per scene; bootstrap over scenes (5,000, seed
3106, 95%) and an old-item cluster sensitivity. Expected (layer 5 seen): DiD > 0. Reported: R14, PREV and NEXT trajectories, J14 and the
first error step per seed and layer; PREV / NEXT errors classed as truncated, echo (names only the queried day) or wrong day. The text is
limited to two chosen layers and two recipes; unrolled training costs about 2.5 times the decoder passes, a confound, so no claim of a
pure unrolling effect or a general necessity. A missing weight file is skipped and reported, never retrained.

## 4. Order

1. Code and unit tests; `prep31 --part scenes` (audits, tokenizer checks), PLAN committed.
2. Dev gates and smoke on dev31 (both models), equality of the record-keeping decoder with the round-30 decoder on dev, B pre-checks and
   layer-10 clean codes, conf31 clean codes.
3. `lock31.py` writes `protocol.json`; commit.
4. `a31 --part run` (both models), `a31 --part repeat`, `b31 --part run`; then `a31 --part analyze`, `b31 --part analyze`, the truncation
   sensitivity if triggered; independent re-computation (`paper/scripts/r31_audit.py`).
5. Paper v3.
