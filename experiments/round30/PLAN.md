# Round 30 plan (statistical round v19)

Written before any round-30 code ran on a model. Round-29 and earlier scripts, locks, editors and raw results are read only; every
round-30 output is written under `experiments/round30/`. Confirmation decodes happen only after `protocol.json` (written once by `lock30.py`; `protocol_lock.json` then records its commit; SHA-256 of this
plan, the code, the scene files, the editor and weight files) is committed. Train and dev data only before the lock; confirmation data
are never used to choose anything. Every Python entry calls `require_slurm()`; GPU jobs use B300q, `--gres=gpu:1`, at most two GPUs at
once including other jobs (`gpu_guard.sh`); CPU steps run on B300q while defq is down (user approval 2026-12-13). Shards are written
atomically; only infrastructure failures are retried, and every retry is logged in `DEVIATIONS.md`.

Units: P0-A (frozen editors on unseen prefixes), P0-B (Qwen3 PREV scoring and length), P1-A (Gemma 2 2B layer-5 two-by-two),
P1-B (long-chain counterexample on P0-A scenes, pre-registered).

## 1. Shared machinery

**Models and layers.** Qwen3 32B, layer 28, chat template with `enable_thinking=False` (round 27 `lib16.TEMPLATE_KW`). Gemma 2 2B,
layer 5 (round 29 Amendment 1, `a29_gate_gemma.json` `l_prime`). Weekday only ($N=7$). Every entry asserts the layer against these
values and against the editor files' recorded layer.

**Renderer (one renderer, every stage).** `lib30.render(scene, x)`:
`{PRE} {Day}. Its status is {status}. The {item} is {colour}. There are {q} copies.` where `PRE` is the template family's text with
the item filled in (it ends right before the day word), `Day` the state word, and the part after the day is the round-27 template-0
suffix. The ID family is the round-27 template 0 (`The {item} event is scheduled for`), so an ID scene renders exactly as
`symmetry_composability_v1.sym_semantics.render(world, x, 0)` (asserted on all ID scenes). COPY success, slot positions, clean latents,
editor inputs, controls and every prompt use `lib30.render`; nothing calls the round-27 renderer for a round-30 scene. The COPY target of
a step is the scene rendered at the target state, which differs from the source text only in the day word. The chain iterates the edit
vector; the prompt text stays the source scene at the start state for every step.

**Prompts and parsing.** The round-29 prompts (COPY, PREV, NEXT, LKA, LKB) and codebooks (23 letters without A, I, O; two tables per
scene, all codes different between tables, rows in a random order; seed from the scene id). Lookups are scored with the strict parser
(primary): the stripped output equals one capital letter. The round-29 first-letter parser is reported as a sensitivity. PREV / NEXT:
round-27 `answer` (first day word), plus the P0-B scorings as sensitivity.

**Items and template families.** Fixed now, before any model sees them:

* old items (in training): book, lamp, ticket, parcel, sensor, cup, box, key.
* new items, dev (12): kettle, violin, helmet, ladder, compass, blanket, trophy, bucket, candle, mirror, wallet, hammer.
* new items, confirmation (24): anchor, basket, blender, cabinet, camera, carpet, drone, guitar, jacket, kayak, lantern, magnet,
  microscope, notebook, pillow, printer, rocket, saddle, scooter, telescope, toaster, trumpet, umbrella, whistle.
* reserve, confirmation (used only to replace an item that fails the tokenizer check, in this order): backpack, bicycle, clock, globe,
  hammock, kite, puzzle, statue.
* ID family: `The {item} event is scheduled for`.
* new families, dev (4): `The {item} meeting has been booked for`, `We expect the {item} shipment to arrive on`,
  `Last week the {item} training was set for`, `The team scheduled the {item} launch for`.
* new families, confirmation (8): `Our records show that the {item} review falls on`, `According to the newsletter, the {item} workshop
  takes place on`, `After several delays, the {item} inspection was moved to`, `The committee agreed to hold the {item} auction on`,
  `In the shared calendar, the {item} demonstration appears on`, `Everyone was told that the {item} pickup would happen on`,
  `The final rehearsal with the {item} is planned for`, `As noted in the logbook, the {item} repair is due on`.
* reserve families, confirmation (in order): `The museum opened the {item} exhibit on`, `Rain postponed the {item} parade until`.

Dev and confirmation item lists and family lists are disjoint, and none of the new items or families occurs in any earlier world or
template file (checked by `lib30.novelty_audit`, which scans every `worlds*.jsonl` and template file of the main checkout).

**Tokenizer check (before the lock, no decoding).** For each model, item and family: the seven renderings of a scene have equal token
length in the COPY prompt, differ in exactly one position (the slot), and the seven day tokens are single tokens; the five task prompts
share the ids up to and including the slot. An item or family failing on either model is replaced by the next reserve; replacements
are recorded. Then the prefix audit: every distinct pre-slot prefix (chat template up to the slot) of the confirmation scenes is looked
up among the prefixes of the editors' training worlds; ID prefixes must be all seen, the three novel conditions must be all unseen,
otherwise the scene file is rebuilt with the next reserve (recorded).

## 2. P0-A: frozen editors on unseen prefixes

**Editors (frozen; no training in this unit).** Qwen3 32B: round-27 S-RRR-6, S-RRR-5 fits (`round27/local/e1_qwen3_32b_weekday_fits.pt`),
C1 and C3-U4 seeds 87–89 (`round27/results/e1_prep_qwen3_32b.json`). Gemma 2 2B, layer 5: round-29 A′ S-RRR-6, S-RRR-5 refits and C1,
C3-U4 seeds 84–86 (`round29/results/a2_prep_gemma.json`). Every file's SHA-256 is checked against the record that produced it and
written into the lock.

**Design (2 × 2, paired blocks).** 168 blocks = 7 start days × 24. Block $b$ ($0\le b<168$, $i=b \bmod 24$) has a start day, people,
colour, quantity (2–9), status and two codebooks, all drawn from seed 3001 and the block id, and four scenes sharing them:

| condition | item | family |
|---|---|---|
| ID | old item $i \bmod 8$ | ID |
| new item | new item $i$ | ID |
| new template | old item $i \bmod 8$ | new family $i \bmod 8$ |
| both new | new item $i$ | new family $i \bmod 8$ |

The (item, colour, quantity, status) of each ID scene does not occur in any earlier world file. Each item occurs in 7 blocks and each
family in 21 per condition. Dev: the same construction with the dev items and families, 7 start days × 12 blocks (84), seed 3002.

**Cells.** Per model and condition, plus path, step 1, tasks COPY PREV NEXT LKA LKB: the four controls and every editor. Controls:
unedited (source scene), in-place refill (slot replaced by its own clean latent), true target (the scene rendered at the target state,
no patch), clean-slot transplant (slot replaced by the clean latent of the target state of the same scene, under the same prefix). For
ID and both new, the chains continue to $2N=14$ steps (P1-B): COPY LKA LKB PREV NEXT at every step, for the clean-slot transplant
(target $x_0+k$), S-RRR-6, S-RRR-5 and C3-U4 (all seeds); C1 is run to step 2 only.

**Dev gates (per model × condition, on the dev blocks, before the lock; thresholds fixed now).** Unedited and true target: COPY ≥ 0.95
and both lookups (strict) ≥ 0.90; clean-slot transplant: COPY ≥ 0.95 and both lookups ≥ 0.80. A condition whose gate fails is not
evaluable for that model (its confirmation cells are still decoded and reported as descriptive). No threshold, prompt or parser is
changed after a dev result.

**Primary (one test per model; claim needs both).** $\Delta M_1$ = $M_1$(S-RRR-6) − $M_1$(C1) on the both-new condition, $M_1$ = COPY
and both strict lookups right at step 1, C1 averaged over its three seeds, paired by block. Claim conditions, all required, per model:
(i) the both-new gate passes; (ii) step-1 COPY ≥ 0.90 for S-RRR-6 and for each C1 seed; (iii) the 95% two-level bootstrap interval
(seeds, then blocks, 2000 resamples, seed 3003) of $\Delta M_1$ lies above 0; (iv) $\Delta M_1 > 0$ also on the subset of blocks where
S-RRR-6 and the C1 seed are both COPY-correct. Expectation: all four hold on both models. The claim is made only if both models meet
all four (intersection–union; no further adjustment).

**Secondary (descriptive, with intervals).** $\Delta M_1$ on ID, new item and new template; the novelty effects on $M_1$ per editor
(both new − ID, new item − ID, new template − ID) and their interaction; strict vs first-letter parser; C3-U4 and S-RRR-5 at step 1;
cluster sensitivity of the primary interval (resampling item clusters, then family clusters, instead of blocks).

## 3. P1-B: long-chain counterexample (pre-registered, on P0-A scenes)

Per model, condition (ID, both new) and C3-U4 seed, over the 168 blocks: $E$ = blocks where the clean-slot transplant keeps COPY and
both lookups right at every step $1..14$, C3-U4 is COPY-correct at every step, and both C3-U4 lookups are right at step 1; $F$ = some
step $2..14$ at which the two C3-U4 lookups are not both right. Report $|E|$, $|E\cap F|$, $|E\cap F|/|E|$, the first failing step,
and the unfiltered $\bar M_{14}$ and $R_{14}$ per seed. Expectation: $|E\cap F|\ge1$ for at least one seed of each model in each
condition. Descriptive otherwise; S-RRR-6 is reported with the same filter as a contrast.

## 4. P0-B: Qwen3 PREV after S-RRR-6, scoring and length

The U1′ verdict of round 27 stays failed whatever this unit finds.

**Re-scoring (no model).** The saved round-29 texts of Qwen3 weekday (`a29_run_qwen3_32b.json.gz`: S-RRR-6, clean target, every step)
are re-scored three ways: old (round-27 `answer`, first day word), strict word (stripped output, final period removed, is one day word),
last day word (sensitivity only).

**Replay (GPU).** The 160 confirm29 weekday scenes, plus path, 14 steps, PREV only, three arms: S-RRR-6 chain, clean slot replacement
(target $x_0+k$), true target text (no patch). First at 16 new tokens: the decoded texts must reproduce the saved round-29 texts of
S-RRR-6 and the clean target (agreement reported; a mismatch above 1% stops the unit and is recorded). Then at 64 new tokens. Saved per
record: new token ids, text, EOS reached, length, stop reason (eos / length), the day of the step.

**Scorings fixed now.** (a) strict word: the stripped output, without a final period, is one day word. (b) unique semantic: the output
names exactly one day other than the queried one (the edited day for the patched arms, the sentence's day for true target), or names
only one day; else ambiguous. (c) constrained readout: log-likelihood of each of the seven day words as the full assistant answer
(teacher forced, the same patch), argmax. Every record stays in the denominator; ambiguous, empty and unfinished answers count as wrong
for (a) and (b). Reported per arm and token limit: $U_1$ and the trajectory share $\bar U_{14}$, errors by edited day, by stop reason,
and by class (format / semantic / truncation). No expectation.

## 5. P1-A: Gemma 2 2B layer-5 two-by-two

Round 29 unit B, moved to layer 5: arms C1, C3, C1-U4, C3-U4 (state target × horizon 1 / 1–4), rank-16 slot editors, seeds 90–92,
1,200 updates, checkpoints at 600 and 1,200, the round-29 recipe (`b29.train29`, verbatim except the layer, the files, and the cost
counters, whose prompt and target token lengths come from separate caches). Training on the round-27 train worlds' layer-5 latents
(`round29/local/a2_gemma_weekday_train.pt`); dev on the dev worlds. Every arm and seed is evaluated, admitted or not. Weights are
hashed into the lock after training and before any confirmation decode.

**Test set.** 168 new ID worlds (7 start days × 24, seed 3004, template 0, old items, (item, colour, quantity, status) unseen in any
earlier world file and in the P0-A scenes), with codebooks as in P0-A.

**Gate.** Dev, layer 5, clean-slot transplant: COPY ≥ 0.95 and both strict lookups ≥ 0.80. If it fails, the primary is not evaluable.

**Primary.** $\bar M_{14}$ (COPY and both strict lookups right at every step $1..14$, plus path) at 1,200 updates; two contrasts,
C3 − C1 and C3-U4 − C1-U4, each with a 97.5% two-level interval (seeds paired, then worlds; 2000 resamples, seed 3005). A contrast is
positive if its seed mean is at least 0.20, its 97.5% interval lies above 0 and it is positive in at least 2 of 3 seeds; null if
$|\text{mean}|<0.10$ and the interval lies inside $(-0.20, 0.20)$; otherwise inconclusive. Expectation: both positive.
**Secondary.** Unrolling contrasts (C1-U4 − C1, C3-U4 − C3), the 600-update checkpoint, $J_{14}$ (COPY, PREV, NEXT), $M_1$,
minus path step 1. **Compute** per arm: CE calls, prompt and target tokens, $L_2$ terms, GPU seconds, peak memory; equal updates are
not equal compute.

## 6. Order and resources

1. Code; tokenizer and novelty checks (CPU-side tokenizers on B300q); scene files; smoke on dev only (one model at a time).
2. P1-A training (Gemma, one GPU, about 1 GPU hour); dev gates of P0-A (both models); weight and data hashes.
3. Lock (`protocol.json`, SHA-256 of this plan and every input) and commit.
4. Confirmation: P0-A + P1-B Qwen3 (one GPU, about 2 h), P0-A + P1-B Gemma, P1-A run, P0-B replay; then analysis on CPU.
Estimated total: under 10 GPU hours. Two GPUs at most at any time.

## 7. Reporting

Every pre-registered test is reported with its verdict (as expected / against / not evaluable / no expectation) in
`results/predictions.json`; post hoc analyses are labelled as such. Deviations go to `DEVIATIONS.md` with the time and reason.

## Amendment 0 (2026-12-14, before the lock; no model output seen)

Section 2 and 5 asked that the (item, colour, quantity, status) context of every ID scene and test world occur in no earlier world
file. A count without any model (`ctx_count.py`, Slurm job on B300q) found only 1–5 such contexts per old item with quantities 2–9
(25–34 with quantities 1–12), against about 53 needed per item (conf30, dev30, test30). The criterion is therefore narrowed to what
the frozen editors and the P1-A editors saw: the context must not occur in the round-27 train and dev weekday worlds (the editors'
training and admission data) nor in the round-29 confirmation worlds, and the conf30, dev30 and test30 contexts are disjoint. About
100 contexts per old item remain with quantities 2–9, so the quantity range stays 2–9. How many ID contexts also occur in some other
earlier world file is reported (`prep30_scenes.json`, `context_overlap_any_earlier_file`); the codebooks and start days of every
block are new in any case.
