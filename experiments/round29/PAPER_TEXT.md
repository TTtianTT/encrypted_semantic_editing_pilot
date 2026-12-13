# Round 29: English text for the paper (draft for the lead; nothing here is \input yet)

All numbers come from the round-29 result files named in brackets. Units A, A′, B, C2 are locked (protocol_A, _A2, _B, _C2); D is post hoc.

## Result paragraph: decodable, usable, composable (unit A / A′)

**Decodable is not usable.** We asked whether an edited slot vector that the model decodes correctly also supports computations that no editor was trained on. For each confirmation world (160 new worlds per domain, sentence contexts absent from every earlier split) we drew two random one-to-one codebooks (letters, row order shuffled, every state's code differing between the two tables) and asked the model to encode the day or month mentioned in the sentence; the same edited vector was patched into the copy prompt, both lookup prompts, and the PREV and NEXT prompts. In Qwen3 32B (layer 28) the C1 slot editor's step-1 write was copied correctly in every world of every seed (COPY 480/480), yet both lookups were right in only 7, 1 and 2 of 160 worlds (seeds 87–89); the dominant wrong answer was the code of the *source* day (50–69%). The closed-form S-RRR-(N−1) write, decoded equally well, supported both lookups in 159/160 worlds, as did the three C3-U4 editors. The paired gap in M1 (copy and both lookups correct from one vector) between S-RRR-(N−1) and C1 was 0.97 (two-level bootstrap 95% CI [0.94, 1.00]; per seed 0.95, 0.99, 0.98). Reversing the edit direction moved the lookup answer accordingly for S-RRR-(N−1) in 159/160 worlds and for C1 in 0/160. In Gemma 2 2B at layer 5 the picture is the same in both domains: C1 COPY 1.00 with M1 ≤ 0.013 in every seed, against S-RRR-(N−1) M1 0.975 (weekday) and 1.00 (month); paired gaps 0.96 [0.93, 0.99] and 0.99 [0.98, 1.00]. S-RRR-(N−2) separates usability from composability: its single write supported both lookups (M1 0.92–1.00) but not a single world kept M1 at every step up to 2N (Mbar_2N = 0 in all three model–domain cells).

**Where the read happens matters.** In Gemma 2 2B the pre-registered layer (10) failed the lookup gate even for the clean target code: patching the slot with the clean latent of x+1 gave COPY, PREV and NEXT 1.00 but both lookups 0/224 (weekday) and 0/384 (month); 222/224 and 384/384 answers were the code of the *original* day. An oracle-patch sweep on dev located the boundary: lookups succeed when the slot is replaced at layers 1–5 (joint 0.98–1.00), partly at 6–8 (0.12–0.20), and never from layer 9 on, while COPY, PREV and NEXT stay at 1.00 at every layer from 1 to 18. Positions after the slot (the codebook rows) read the day before layer 9; an edit made later is visible to the question but not to the table. Qwen3 32B at layer 28 has no such boundary (oracle lookup 224/224). A latent edit's usability is therefore a property of the edit, the reader and the depth, not of the decoded output.

## Result paragraph: state supervision vs unrolling (unit B)

[filled from results/b29_verdicts.json after the B run]

## Result paragraph: minimum rank of multi-step cyclic edits (unit C)

For N affinely independent state codes and a cyclic shift by s, an exact residual affine update needs rank N − gcd(N, s): on the direction space the update is P_s − I, whose kernel has dimension gcd(N, s) − 1, and the bound is attained (Appendix). For months (N = 12) this predicts a non-monotone rank profile, 11, 10, 9, 8, 11, 6 for s = 1, …, 6. Synthetic codes reproduce it exactly (first exact rank equals the prediction for every s and for random permutations of the same cycle type). On BART-base month codes, S-RRR fits to the s-step targets (not powers of the +1 map) show the training-residual knee exactly at N − gcd(N, s) for every s (relative residual ≤ 0.6% from that rank on). The decoded 24-step trajectories from every start state of 160 worlds follow the predicted shape — the threshold rises again at s = 5 and falls at s = 6 (locked comparison holds) — but sit at or below the exact rank: 11, 8, 8, 7, 9, ≤4 against 11, 10, 9, 8, 11, 6. Only s = 1 is exact. The decoder tolerates residuals in directions it does not read; the exact rank is an upper bound for decoding here, and the shape, not the value, transfers.

## Result paragraph: long chains (unit D, post hoc)

Re-reading the long-chain records with one pairing (same editor, backbone, seed, domain, split), 60 trained BART configurations compose at 2N on the plus, minus and alternating paths. At 4N, 51 still pass one-way plus, 54 one-way minus, but only 19 alternating; of the 48 passing both one-way paths, 29 fall below 0.90 when the directions alternate (14 of the 60 fail outright, ≤ 0.20). Month accounts for most of the drop (alternating 1/22 vs weekday 12/29). Passing one-way chains does not certify mixed-direction chains.

## Figure captions

**Figure (fig29_sweep).** Oracle-patch layer sweep, Gemma 2 2B dev worlds. The slot is replaced by the clean code of the next state at layer ℓ; curves show copy and PREV accuracy, joint accuracy on two random codebook lookups, and the share of lookup answers that give the code of the original state. Vertical line: the layer of the earlier experiments (10). Lookups read the state before layer 9; copy and PREV read it after.

**Figure (fig29_a).** M1_k (copy and both lookups correct from the same edited vector) along one-way plus chains, Gemma 2 2B at layer 5 (weekday, month). C1 decodes (dashed, copy accuracy) but its write supports neither lookup; S-RRR-(N−2) is usable at step 1 and fails as the chain continues; S-RRR-(N−1) and C3-U4 stay usable.

**Figure (fig29_b).** 2 × 2 factorial at a fixed budget (1200 updates, seeds 90–92, Gemma 2 2B weekday). [filled after B]

**Figure (fig29_c).** Minimum rank for a shift by s (month, N = 12): exact theory N − gcd(N, s) (squares), BART-base decode threshold for 24-step trajectories from every start state (circles; s = 6 censored at the smallest tested rank, 4), training-residual threshold (triangles), and random permutations with the same cycle type (crosses).
