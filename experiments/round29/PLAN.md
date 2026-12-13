# Round 29 plan: decodability, usability, composability

Written 2026-12-13, before any round-29 GPU job ran and before any dev evaluation. The thresholds in section 2.4 are fixed now.
Confirmatory hypotheses (sections 2.6, 3.5 and 4.4) are locked in `protocol_<unit>.json`, which is committed before that unit decodes any confirmation world.
Everything else (round-27 results, round-27 locks and round-27 code) stays unchanged. This directory imports round-27 modules read-only.

Question: can an edited representation produce the correct answer without supporting the correct computation?
The three capacities:
- **Decodability**: COPY of the edited state is correct.
- **Usability**: the same edited vector supports computations the editor never saw: PREV, NEXT and a dynamic codebook lookup.
- **Composability**: the vector accepts further edits and stays right.

Every hypothesis can fail. Every failure, gate failure and result against expectation is reported.

## 1. Data

### 1.1 confirm29: new confirmation worlds
There are 160 worlds per domain, for weekday and month. Each sentence is template 0: "The {o} event is scheduled for {X}. Its status is {st}. The {o} is {col}. There are {q} copies."

Template 0 has 8 × 5 × 9 × 3 = 1080 contexts (object, colour, quantity 1–9, status). The historical world files (every `experiments/*/data/**/worlds*.jsonl`) already use 1048 of them for weekday and 1051 for month, so only 29–32 contexts are unused.

The new worlds therefore draw contexts from:
- the unused contexts with quantity 1–9, plus
- all contexts with quantity 10–12, which no earlier split uses.

The draw is without replacement, seed 2901 for weekday and 2902 for month. Every confirm29 context is absent from every historical split: train, dev and all confirm splits. The start state is uniform, and people are drawn as in the earlier generators (template 0 does not print them).

Two caveats:
- The quantity range is new; it is written after the slot.
- In the decoder-only models the slot latent depends only on the prefix "...The {o} event is scheduled for {X}". At the latent level, worlds therefore differ only by object. The world-level variation lies in the decoded context and the codebooks.

Both caveats are reported. Old data is not relabelled as independent.

### 1.2 Codebooks
- Each world (dev and confirm29) gets two codebooks, A and B. Each is a one-to-one map from the N states to codes.
- **Alphabet:** the 23 upper-case letters other than A, I and O, which can be read as words or digits.
- **A:** a random N-subset of the alphabet in random order.
- **B:** drawn the same way, conditioned on B[s] ≠ A[s] for every state s, so every state's answer differs between the tables.
- **Row order:** shuffled independently for each table.
- **Randomness:** `random.Random(f"cb29/{world_id}")`. The codebooks are independent of the edit, the editor and the seed.
- **Tokenizer check:** the single-token property of every letter (bare, and after " = ") is checked per tokenizer and recorded.

### 1.3 Prompts
Each prompt is the model's chat template with one user message and the generation prompt, encoded with round-27 `E1Engine`'s template ids. The sentence always comes first.

| task | user message after "{S}\n\n" | answer |
|---|---|---|
| COPY | Repeat the sentence above exactly. | S(x) |
| PREV | Which {unit} comes right before the one in the sentence above? Answer with one word. | x−1 |
| NEXT | Which {unit} comes right after the one in the sentence above? Answer with one word. | x+1 |
| LKA / LKB | Use the following codebook to encode the {noun} mentioned in the sentence above.\n\n{rows}\n\nOutput only the corresponding code. | code(x) |
| P2 / M2 (backup) | Which {unit} comes two {units} after / before the one in the sentence above? Answer with one word. | x±2 |

- {unit} is "day of the week" or "month"; {noun} is "day" or "month"; {units} is "days" or "months".
- Each codebook row is "{Word} = {code}".
- **Token check:** for every world and state, all seven prompts must share token ids up to and including the slot. Worlds that fail are excluded and listed.

### 1.4 Parsing
- **COPY:** dlib.success; the decoded state comes from the dlib parser.
- **PREV, NEXT, P2, M2:** the first state word of the output (lib27d.answer).
- **LK:** the first standalone upper-case letter (regex `(?<![A-Za-z])[A-Z](?![A-Za-z])`). The answer is classified as:
  - correct: code(x_target);
  - source: code(x0);
  - other_code: another code in the table;
  - not_in_table;
  - state_word: no letter, but a state word (target_word if it is the target);
  - none.

## 2. Unit A: cross-task state reuse (P0)

### 2.1 Models, layers and editors
All are reused from round 27; nothing is retrained.

| model | domains | layer | C1-slot / C3-U4-slot seeds |
|---|---|---|---|
| Gemma 2 2B IT | weekday, month | 10 | 84–86 (protocol_E1.json) |
| Qwen3 32B, thinking off | weekday | 28 | 87–89 (protocol_E1b.json) |

- Gemma 3 12B is used only if Qwen3 fails the A gate. It is not trained for A unless that happens.
- The editors are C1-slot and C3-U4-slot, plus S-RRR-(N−1) and S-RRR-(N−2) from the round-27 fit files.
- Every editor was trained or fitted on COPY prompts of train worlds only. None has seen PREV, NEXT, LK, P2 or M2.

### 2.2 Edits
- h0 is the clean slot latent after layer l of the start state x0, taken from the COPY prompt. It is identical across the prompts because the prefixes are identical.
- Plus path: h_k = T_plus^k(h0) for k = 1..2N.
- At each k, the slot of the x0 prompt is replaced by h_k during prefill in all five task prompts. All five use the same vector.
- There is no re-encoding of a target sentence and no generated text fed back.
- Minus path: step 1 only (counterfactual direction).

### 2.3 Conditions
These are measured on confirm29, for every task and every world.

| # | condition | prompt / patch | answers about |
|---|---|---|---|
| 1 | unedited | x0 prompt | x0 |
| 2 | in-place refill | x0 prompt with the slot ← h0 | x0 |
| 3 | true target input | prompt of x0 ± 1 | x0 ± 1 |
| 4 | clean-target oracle patch | x0 prompt with the slot ← clean latent of x0 ± k | x0 ± k |
| 5 | editors | x0 prompt with the slot ← h_k | x0 ± k |

- Condition 4 is measured at every k on the plus path and at k = 1 on the minus path.
- Condition 5 is measured on the plus path for k = 1..2N and on the minus path for k = 1.

### 2.4 Gate
Dev worlds (the round-27 dev split), every state, all seven tasks. Thresholds fixed now:
- **G-base (unedited):**
  - COPY ≥ 0.95;
  - joint LK (LKA and LKB both correct) ≥ 0.90.
  - Dev covers every state, so the original and true-target inputs are the same population.
- **G-oracle (slot ← clean latent of x+1, answers about x+1):**
  - COPY ≥ 0.95;
  - joint LK ≥ 0.80.
- In-place refill is reported as a sanity check.
- **Task choice per (model, domain), fixed by this rule on dev only:**
  - LK is the usability task if G-base and G-oracle both pass.
  - Otherwise the backup P2/M2 is used if it passes the same two gates, with joint = P2 and M2 both correct.
  - Otherwise the primary comparison is not evaluable for that cell. This is reported as a limitation, and the cell is decoded descriptively.
  - If G-base passes and G-oracle fails, the single-slot interface has an application boundary. This is reported and analysed separately.
- Confirmation results can never change the task.

### 2.5 Measures (confirm29)
- **Per step k:**
  - COPY accuracy;
  - PREV and NEXT accuracy;
  - LKA, LKB and joint LK accuracy;
  - M1_k: the share of worlds whose single vector h_k gives COPY correct, LKA correct and LKB correct;
  - Mbar_k: M1 correct at every step 1..k;
  - J_k: COPY, PREV and NEXT all correct at every step 1..k;
  - the echo, source, state-word and none shares.
- **Counterfactual CF:** LK joint correct at plus step 1 and at minus step 1. The answer must move with the edit direction.
- **Subsets (auxiliary):**
  - worlds where S-RRR-(N−1) and C1 seed s both have COPY correct (paired COPY-correct subset);
  - worlds whose oracle patch at k = 1 gives the joint LK correct (oracle-solvable subset).
- Full-population results are primary; subsets are auxiliary.

### 2.6 Hypotheses
These apply per (model, domain) cell, on the plus path, at step 1 unless stated. All are locked in protocol_A.json.

| id | claim | rule | expectation |
|---|---|---|---|
| A1 (primary) | reuse gap | Δ_s = M1(S-RRR-(N−1)) − M1(C1_s) for each seed s. **Holds** if Δ_s ≥ 0.50 in ≥ 2 of 3 seeds and the two-level bootstrap 95% CI of the seed-mean Δ has a lower bound > 0. **Fails** if Δ_s ≤ 0.20 in ≥ 2 of 3 seeds. Otherwise intermediate. | holds |
| A2 | decodable but not usable (C1) | Among C1 seeds with COPY ≥ 0.90: joint LK ≤ 0.20 in more than half of them. No such seed: not evaluable. | holds |
| A3 | state write usable (S-RRR-(N−1)) | M1_1 ≥ 0.90 and Mbar_2N ≥ 0.90 | holds |
| A4 | trained state-supervised write usable (C3-U4) | M1_1 ≥ 0.90 in ≥ 2 of 3 seeds | holds |
| A5 | usable once, not composable (S-RRR-(N−2)) | M1_1 ≥ 0.90 and Mbar_2N ≤ 0.20 | holds |
| A6 | counterfactual (S-RRR-(N−1)) | CF ≥ 0.90 | holds |

- On A1 and A2: the lookup only requires identifying the edited state. If C1 writes a target the model can identify, A1 and A2 fail. This would mean C1's failure on PREV (round 27) is specific to relational computation. The outcome would be reported as such.
- **Descriptive:** everything else, including C1 CF, NEXT, P2/M2 on the confirmation worlds, and the S-RRR-(N−2) per-step curve.

### 2.7 Statistics
- Bootstrap: 2000 resamples, seed 2903.
- Two-level resampling: seeds with replacement, then worlds with replacement. The world indices are shared by every editor in a resample, so comparisons are paired.
- Per-seed values carry world-bootstrap CIs. Raw counts (k/n) are always reported.
- Worlds are never counted once per seed.

## 3. Unit B: 2 × 2 factorial, state supervision × unrolling (P0)

### 3.1 Arms
Gemma 2 2B, weekday, layer 10, slot rank-16 affine editor (lib9.slot_pair), one per op.

| arm | loss | horizon |
|---|---|---|
| C1 | CE only | 1 |
| C3 | CE + state L2 | 1 |
| C1-U4 | CE only | 1–4 |
| C3-U4 | CE + state L2 | 1–4 |

- **Fixed across arms:**
  - initialisation slot_pair(dim, seed);
  - AdamW 1e-3 without weight decay, clip 1, batch 8;
  - train worlds and latents from round-27 E1;
  - 1200 updates per arm, with a checkpoint saved at 600.
- **Seeds:** 90, 91, 92, paired across arms.
- **Decoupling:** in round 9's do_prep.train_editor, the single argument `unrolled` switches both the path horizon and the L2 term. b29.py takes them as separate arguments:
  - **horizon:** 1 or "1–4";
  - **l2:** on or off.
- **Batches:** one RNG for batches, `Random(seed)`. Every arm draws the same 8 (world, state) items at update k.
- **Paths:**
  - Horizon 1 alternates plus and minus with k, as C1 does.
  - Horizon 1–4 uses a second RNG, `Random(seed + 1000)`. The path kind is uniform over plus, minus and alternating, and S is uniform in 1..4. Both horizon-1–4 arms share the path sequence.
- **L2:** the canonical L2 of do_prep: mean squared error to the clean target latent divided by the mean squared clean step, weight 1. The loss is (CE + L2) / S.
- **Cost recorded per arm:** CE calls, target and prompt tokens, GPU seconds (cuda-synchronised) and peak memory.
- **No admission rule.** Every trained arm and seed is evaluated. Dev single-step accuracy and dev plus R_4 are reported.

### 3.2 Evaluation
- confirm29 weekday, with the conditions and tasks of unit A.
- Plus and minus paths, k = 1..2N, all five tasks, at both checkpoints. The 1200-update checkpoint is primary.

### 3.3 Measures
- R_1, R_2 and R_2N on each path;
- COPY, PREV and NEXT accuracy per step;
- M1_1;
- J_2N (the three-task trajectory);
- Mbar_2N.

### 3.4 Estimands
These are paired by seed and world, using the two-level bootstrap of section 2.7.

| effect | estimand |
|---|---|
| state effect at horizon 1 | Δ_state(1) = C3 − C1 |
| state effect at horizon 1–4 | Δ_state(U4) = C3-U4 − C1-U4 |
| interaction | Δ_state(U4) − Δ_state(1) |
| unrolling effects | C1-U4 − C1 and C3-U4 − C3 |

There are two primary outcome measures, M1_1 and J_2N (plus path). Both are reported, without a multiplicity adjustment; this is said in the report.

### 3.5 Decision rules
An effect is classified as:
- **positive:** the seed-mean ≥ 0.20, the CI lower bound > 0, and positive in ≥ 2 of 3 seeds;
- **null:** |mean| < 0.10 and the CI inside (−0.20, 0.20);
- **inconclusive:** otherwise.

The pattern across effects is then read as one of these competing hypotheses:

| hypothesis | pattern |
|---|---|
| H-state | the state effect is positive at both horizons |
| H-unroll | the state effect is null at both horizons, and unrolling is positive for CE-only |
| H-joint | the state effect is positive only at horizon 1–4 (positive interaction) |
| H-other | anything else |

- **Replication expectation:** C3-U4 − C1 is positive on J_2N, as round 27 found. There is no directional expectation for the decomposition.

## 4. Unit C: minimum rank for multi-step cyclic edits (P1)

### 4.1 Theory
- **Setting:**
  - N states with affinely independent codes c_0..c_{N−1} in R^d (N ≤ d + 1);
  - a cyclic shift by s, T(c_i) = c_{i+s mod N};
  - residual affine updates v ↦ v + A v + b.
- **Claim:** the minimum rank of A among exact maps is N − gcd(N, s).
- **Lower bound:**
  - A(c_i − c_0) = (c_{i+s} − c_i) − (c_s − c_0) for every i.
  - The vectors c_i − c_0 span the (N−1)-dimensional direction space V. Choose coordinates c_i = M e_i + t, with M injective on the zero-sum space V_0.
  - In those coordinates A acts on V as M (P_s − I) M^{-1}, where P_s is the cyclic permutation matrix.
  - On V_0, P_s has eigenvalues ω^{sk} for k = 1..N−1. ω^{sk} = 1 for exactly gcd(N, s) − 1 of these k.
  - Hence rank A ≥ rank (P_s − I)|V_0 = (N − 1) − (gcd(N, s) − 1) = N − gcd(N, s).
- **Achievability:** take A = M (P_s − I) M^+ on V and 0 on its complement. The bias absorbs c_0.
- **Without a bias:** with linearly independent codes the same count holds, because P_s − I kills the all-ones vector.
- **Random permutations:** for a permutation π with g cycles, r_min = N − g. Any π with the cycle type of the s-shift therefore has the same r_min.
- **Values for N = 12:**

| s | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| r_min | 11 | 10 | 9 | 8 | 11 | 6 |

- **Conditions:**
  - exact maps;
  - one shared map;
  - affine independence. It fails for N > d + 1, and it fails when world offsets must also be preserved. Then the exact map may not exist, and the bound is a statement about the code geometry only.

### 4.2 Synthetic check (CPU-level, run inside the C job)
- **Exact case:** random Gaussian codes, d = 64, N = 12, one world. Reduced-rank least squares with a bias, r = 1..12.
  - Prediction: the residual is 0, to float64 precision, iff r ≥ N − gcd(N, s).
- **Approximate case:** 96 worlds with world offsets and noise σ = 0.05. Residual against r, reported.
- **Control:** random permutations with each cycle type (seed 2904).

### 4.3 BART-base month
- **Data:**
  - train latents come from the round-27 lib11 caches (template 0, slot position 7);
  - confirm29 month worlds are encoded in this unit, which is new data.
- **Fits and ranks:** for each s ∈ {1, …, 6}, an S-RRR is fitted directly to the s-step targets with lib11.fit_srrr_X (nxt = i + s mod N). It is not the s-th power of the +1 operator. Ranks: r ∈ {4, …, 12}.
- **Control:** one random permutation per cycle type (gcd ∈ {1, 2, 3, 4, 6}, seed 2904), fitted and decoded in the same way.
- **Chains:** confirm29 worlds × all 12 start states, one-way chains of 24 steps. They are decoded with the BART decoder after the lock (protocol_C.json).
- **Measures per (s, r):**
  - fit error, i.e. relative residual on train and confirm29: ||T(X) − X_target||² / ||X_target − X||²;
  - latent readout accuracy: nearest clean slot code of the same world, at k = 24 and at k = 2·N/gcd(N, s);
  - decoded trajectory accuracy (dlib/Ev scoring), per step and at the same two horizons.
- **Thresholds:**
  - the decode threshold r*_dec(s) is the smallest r with trajectory accuracy ≥ 0.90 at both horizons;
  - the fit threshold is the smallest r with a train relative residual ≤ 0.05.

### 4.4 Hypotheses (protocol_C.json)

| id | rule | expectation |
|---|---|---|
| C1 | synthetic exact: residual < 1e-8 iff r ≥ N − gcd(N, s), for every s and every permutation | holds |
| C2 (BART, primary) | r*_dec(s) ordering follows r_min(s): r*_dec(5) > r*_dec(6) and r*_dec(1) > r*_dec(6) (non-monotonic in s) | holds |
| C3 | r*_dec(s) = r_min(s) exactly for each s | descriptive (no expectation); the exact-theory rank and the real decode threshold are reported separately, with no adjustment of the theory |

## 5. Unit D: re-analysis of existing records (P1, post hoc)
Everything here is post hoc. It changes no locked verdict.

### 5.1 D1
- **Source:** round-27 e1_run_gemma.json.gz.
- **Recomputed per step:** COPY, PREV and NEXT, and J_k (all three correct at every step 1..k).
- **Regression targets** (month, plus path; the D1 table in the round-29 brief) are recomputed from the raw records and compared:

| quantity | target |
|---|---|
| C1 step-1 COPY | 480/480 |
| C1 step-1 PREV | 0/480 |
| C1 step-1 NEXT | 0/480 |
| C1 echo on both PREV and NEXT | 458/480 |
| S-RRR-10 J_24 | 0/160 |
| C3-U4 J_24 | 322/480 |
| S-RRR-11 J_24 | 152/160 |

### 5.2 D2
- **Pairing:** long-chain records from v13 LC (one-way to 4N) and v14 LC2a (alternating to 4N), paired on (editor, backbone, seed, domain, split).
- **Configurations kept:** those with plus, minus and alternating R_2N all ≥ 0.90.
- **Expected:** 60 BART configurations; at 4N, plus 51/60, minus 54/60, alternating 19/60. Of the 48 that pass both one-way paths at 4N, 29 have alternating < 0.90.
- **Reported:** per-domain counts and a threshold sensitivity check (0.80, 0.85, 0.90, 0.95).
- **Wording:** ≥ 0.90 pass; ≤ 0.20 fail; otherwise intermediate.

## 6. Order and resources
- **Jobs:**
  - GPU jobs use B300q with --gres=gpu:1, at most two GPUs at once in total (gpu_guard.sh).
  - CPU jobs use defq.
- **Order:**
  1. Commit this plan.
  2. A gate, Gemma (dev) and Qwen (dev).
  3. B training.
  4. Commit the locks for A and B.
  5. A and B confirmation runs.
  6. C fits and the synthetic check.
  7. Lock C, then the C decode.
  8. D at any time.
- Every job resumes from saved partial results. Every result file records the SHA-256 of its inputs.

## 7. Amendment 1

Written 2026-12-13, after the Gemma A gate (dev only) and before any confirmation decode, any lock of unit A or B, and any B training.

### 7.1 What the gate found
Gemma 2 2B, layer 10, `results/a29_gate_gemma.json`.

| condition | weekday | month |
|---|---|---|
| unedited, joint LK | 0.98 | 1.00 |
| oracle patch (slot ← clean latent of x+1), COPY / PREV / NEXT | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| oracle patch, joint LK | 0.00 | 0.00 |
| oracle patch, LK answers that are the code of the original x | 222/224 | 384/384 |

The P2/M2 backup fails G-base. Unedited joint P2/M2 is 0.05 on weekday and 0.10 on month: the model cannot do ±2.

Consequences under the rule of section 2.4:
- The primary comparison (A1) is not evaluable for Gemma at l = 10. This is the "G-base passes, G-oracle fails" case: a single-slot application boundary.
- The lookup reads the source state through a route the layer-10 slot patch does not reach. Positions after the slot read it at layers ≤ 10.

### 7.2 Separate analysis (exploratory, dev only)
- **Oracle patch layer sweep**, slot ← clean latent of x+1 at layer l:
  - Gemma: l ∈ {1, …, 12, 14, 16, 18};
  - Qwen3 32B: l ∈ {2, 4, …, 28}.
- Tasks: COPY, PREV, NEXT, LKA and LKB, with the class shares (source / correct) per layer.
- The same sweep runs for any model whose A gate fails G-oracle with G-base passing.

### 7.3 A′ rule (fixed now, before the sweep is seen)
- **Choosing l′:** for each (model, domain), take the deepest sweep layer l′ < l_v whose dev oracle patch passes:
  - COPY ≥ 0.95;
  - joint LK ≥ 0.80;
  - PREV ≥ 0.90.
- **If l′ exists**, unit A is repeated at l′ as A′. Locked in protocol_A2.json; hypotheses A1–A6 unchanged.
  - S-RRR-(N−1) and S-RRR-(N−2) are refitted in closed form on the train latents at l′.
  - C1-slot (600 updates) and C3-U4-slot (1200 updates) are retrained at l′, seeds as in 2.1 (Gemma 84–86, Qwen 87–89).
    - Same recipe as round 27 (do_prep.train_editor, COPY prompts of train worlds only).
    - Same admission rule (one retrain with twice the updates).
    - Every trained seed counts.
  - The confirm29 latents at l′ are encoded.
  - The dev gate at l′ is the sweep itself.
- **If no layer passes,** LK is not evaluable through a single-slot patch for that model and domain. This is reported as a limitation.
- **Unit A at l = 10 itself** is still locked and decoded on confirm29. Its rules become descriptive for the cells that fail the gate; COPY, PREV and NEXT replicate E1 on new worlds.

### 7.4 Unit B
- B stays at layer 10, the round-27 C1 / C3-U4 layer, for continuity.
- M1 is not evaluable there because the oracle joint LK is 0.00. B's primary outcome is therefore J_2N alone; M1 and LK are reported descriptively.

## 8. Amendment 2 (2026-12-13, during the C decode, before any C verdict)
The C confirmation decode on confirm29 (protocol_C.json, job 81244) stopped after 13 of 85 (map, rank) settings.

### 8.1 What failed
BART-base cannot reconstruct the confirm29 sentences whose quantity is 10–12:
- s = 1, r = 12: trajectory success is 168/168 chains for worlds with quantity ≤ 9 and 0/1752 for quantity ≥ 10.
- s = 1, r = 11 gives the same pattern.

This is a data-validity failure of the new worlds for this decoder. It is not an operator result. I should have caught it with a reconstruction gate before the C lock.

It does not affect units A and B: on the same worlds, the decoder-only controls have unedited COPY 1.00 for Gemma 2 2B and Qwen3 32B.

### 8.2 What changes
- C's decode moves to the BART month confirm7 split (`--split confirm7`, locked in protocol_C2.json). Its encodings come from composability_mechanisms_v6, with quantities 1–9.
- **Data reuse, disclosed:** earlier rounds decoded these worlds with ±1 operators. The s-step fits, the ranks and the decodes here are new.
- **Fits and rules:** unchanged. These are the same fits as protocol_C.json (fits_sha256), with the same C2/C3 rules and the same 24 steps from every start state.
- **New pre-condition:** the unedited reconstruction of every (world, state) of the split must be ≥ 0.95. Below that, the decoded measures are not evaluable.
- **The partial confirm29 run is kept and reported as a failed attempt:**
  - results/c29_run.json.gz (13 settings) and logs/81244.out;
  - its per-quantity split above;
  - its latent measures, which do not depend on the decoder.
