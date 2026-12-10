# R8 - full review (round 26, B94)

Three cold-start reviewers (r1, r2, r3), each acting independently as an ICML 2027 reviewer, read only the round-26 build (the B92
PDF, 111 pages: main text pp. 1-8 plus the appendices they chose) and its per-page text. None saw the others' work, the ledger, the
sources or any earlier review. A fourth subagent, as area chair, read the three reviews and wrote the meta-review. No reviewer could
render PDF pages (no rasteriser on the machine); all three judged the figures from captions, axis and legend text only.

| reviewer | soundness | presentation | contribution | overall | confidence |
|---|---|---|---|---|---|
| r1 | 3 | 2 | 2 | 4 (weak reject) | 4 |
| r2 | 3 | 2 | 2 | 4 (weak reject) | 4 |
| r3 | 3 | 2 | 2 | 4 (weak reject) | 4 |

Meta-review: provisional recommendation weak reject.


---

## Review r1

### Review (r1): "Decodable Is Not Composable: When Can Latent Edits Be Chained?"

### 1. Summary

The paper asks whether edits of a model's internal representations that pass the usual acceptance test (edit once, decode, check the output) can be applied repeatedly to their own output. This matters in pipelines that pass latents on without decoding them. The test bed is chosen so that composition can be measured exactly. A single-token cyclic attribute (weekday, month, hour, compass, ...) sits in templated sentences that a frozen encoder-decoder (BART-base, T5Gemma 2B-2B, with 9B-9B and smaller checks) reconstructs. The edit is applied to the encoder states k times without re-encoding, and the output is decoded after each step only to score it. A decoder-only variant edits the residual stream at the state token of a "repeat the sentence" prompt in Gemma 2 2B, Gemma 3 12B, Mistral-Small 24B and Qwen3 32B.

There are three headline findings. (i) Editors trained from the identity with the one-step decoder cross-entropy (C1, and LoReFT/MLP/full-rank/constant-vector variants, slot-only or context-only placement, closure/inverse/probe constraints, unrolled training) reach R1 = 1.00 but R2 = 0.00. A probe/readout shows that the slot still encodes the source state, so the editor writes an "instruction" that the decoder carries out rather than the next state. (ii) What composes is a write of the state. A closed-form reduced-rank regression fitted on clean (E(x), E(x+1)) pairs at the slot (S-RRR) composes at rank N-1 and fails at N-2 in all 16 model-domain combinations, also over 10N steps. Proposition 1 shows that N-1 is the minimum rank of any exact affine step on N codes in general position. Propositions 2-3 and Remark 2 give a harmonic-plane account of why a fit one rank short drops the fundamental and fails. Editors trained with an L2 "state target" towards the next state's encoding (C3, C3-U4) compose only in part: they often fail on the minus path, on alternating chains, or beyond 2N steps. (iii) Cheap checks screen but do not certify. A step-1 disagreement D between a slot readout and the decoded output flags the decoder-trained instruction writes, and latent-only replay predicts most decoded outcomes, but neither certifies composition. The work ran as 16 self-locked "rounds" with committed predictions. Every verdict is reported (195 decided tests: 101 as expected, 22 against, 72 without expectation), and a claim table and deviations log are provided.

### 2. Strengths

- **A clean, well-posed question with a memorable answer.** Separating "decodes correctly once" from "composes under iteration" is a useful distinction for representation editing, steering and latent-communication work. The paper builds a setting where composition can be scored exactly, with no proxy metrics.
- **The main negative result is striking and robust.** C1 has R1 = 1.00 and R2 = 0.00 on both backbones (Table 1, n = 480 each). The paper also explains the mechanism: the write is nearly constant across source states ("median cosine 0.986 between writes from different sources", p. 3), it is unrelated to the clean state difference, and the slot reads as the source state in 160 of 160 worlds. The same result holds across a large set of editor forms, placements and constraints (Tables 13-14), on number words without a cycle, on WikiText sentences, and in four decoder-only models.
- **The rank-threshold story ties theory and experiment together.** Proposition 1 is elementary, but the empirical pattern is unusually crisp: success at N-1 and failure at N-2 in all 16 combinations, also when replayed in latent space without the decoder (Figure 3, Table 29). The authors take the trouble to show why the inexact fit at N-2 fails (Remark 2 and the measured, slowly decaying spectrum in Table 28) rather than stopping at the bound. Appendix G's check that the ridge does not change the plane ordering (Table 38) is careful.
- **The reporting is unusually transparent.** All locked predictions, including the 22 that went against expectation, are listed (Tables 4, 5, 8). There is a claim-by-claim status table (Table 9) and a candid deviations appendix (B) that discloses dev-chain leakage, reused worlds, a gate failure and a Mistral prompt-format bug. Mixed and negative findings are kept in the main text: learned state writes compose only in part, D is not a certificate, and the binding editor decays by 100 steps.
- **Reasonable controls.** The paper includes scrambled state order, write-location decompositions (Figure 2), projection onto the clean-code span (SS-P), beam versus greedy decoding, unseen templates, a 9B-9B check, and seed-level intervals beside world-cluster intervals (Table 26).

### 3. Weaknesses (most serious first)

**W1. The setting is very far from the systems that motivate the paper, and the positive recipe relies on oracle information that those systems lack (significance; not fatal, but it limits the contribution).**
- **Where.** Page 1 motivates the work with encrypted inference, KV-cache exchange and continuous latent reasoning. The experiments use single-token cyclic attributes at a known, fixed slot in templated sentences, with a task (reconstruct or "repeat the sentence", p. 4 and App. G p. 107) in which the "next state" is fully known and its clean encoding is available.
- **What the paper concedes.**
  - p. 8: "Our results do not transfer directly to the systems that motivate this work".
  - p. 8 calls the state-target remedy "unavailable where no encoder of the next state exists, as for a step of latent reasoning".
  - The construction that composes best (S-RRR at rank N-1) needs clean encodings of all N states for training pairs, plus the slot position. The readout behind D and the latent screen needs "the clean encodings of every candidate state of the same world, which a developer testing an editor can compute and a deployed pipeline does not have" (p. 7).
  - The one non-cyclic, content-dependent case fails: "edits that must look content up elsewhere in the sentence did not compose" (p. 8; R100 = 0.01).
- **Why it matters.** The paper firmly establishes a negative result for one-step decoder training. On the constructive side, it mostly shows that a map fitted on clean successor pairs of a finite, known cycle composes, which is close to expected. What a practitioner of latent reasoning or KV-cache editing can take away is therefore mostly the advice "test chains as they will be used" (p. 7), which is sound but not new.
- **What would fix it.** At least one experiment where the edit operates inside a genuinely multi-step latent computation without an oracle next-state encoding, for example a latent-reasoning model or a KV-cache handoff between two models, even at small scale. Failing that, a much more explicit framing of the work as a controlled diagnostic study, with a narrower title and abstract claims.

**W2. The central negative result is close to expected from the objective, and its universal form rests on a finite set of configurations with a fixed optimizer (soundness of generalisation).**
- **The objective permits it.** The paper itself says, p. 3: "Nothing in C1's objective asks for more than one step, so its failure is permitted". The interesting claim is therefore the universal one in the abstract: "This holds for every editor form, write location, constraint and model that learned the step from the identity."
- **"Learned the step" does work in that sentence.** For example, the constant vector at C1's learning rate "learns only the minus step on BART-base and no step on T5Gemma" (p. 3).
- **All trained editors share one optimiser setting.** They use AdamW at learning rate 1e-3 with 600 or 1200 updates (p. 2; Table 39). Several results are visibly sensitive to optimisation:
  - "seed-median one-way R2N 1.00 after 600 updates against 0.06 after 450" for one-step C3 (p. 61);
  - LoReFT with the state target fails on T5Gemma and "the failure is not one of capacity; we did not test the optimisation further" (p. 61);
  - unrolled horizons of 8 or 16 mostly failed admission (p. 61: "3 of 21 editors were admitted after retraining").
- **Why it matters.** The paper's second conclusion is that learned state writes "compose only in part" (abstract; p. 6). It cannot be separated from under-optimisation or from the specific L2 weighting without at least a learning-rate, update-count and weight sweep.
- **What would fix it.** A modest hyperparameter sweep (learning rate, updates, L2 weight) for C1, C3-U4 and C3-U4-slot on two combinations, reporting whether (a) any C1 variant composes and (b) the alternating/minus failures of state-supervised editors shrink with better optimisation.

**W3. Presentation: the main text reads as a condensed lab notebook, and is hard to follow for a reader who did not run the study (clarity; fixable).**
- **Status tags crowd out the findings.** Almost every sentence carries a bookkeeping qualifier ("locked, as expected", "descriptive", "exploratory", "mixed, against our expectation"), and the numbers come from a shifting set of populations. Within a few pages the reader meets 167/33, 63/19 (p. 2), 97/12, 42/25, 61 (p. 6), 66/82, 157/92, 349/250, 148 (p. 6) and 199/36, 79/29 (p. 7) units, cells and seed-cells. Each is defined differently, and many conflate closed-form and learned editors.
- **Example of a hard-to-parse passage.** p. 4: "Every locked test held in 5 of the 7 combinations; decoded anyway, 3 of the 6 conditions that the latent pre-check had removed before the lock fail (the state-supervised editor on Gemma 3, the alternating half of the freeze signature on Mistral weekday), so every condition holds in only 3."
- **Abbreviations and Table 1 rows go unexplained.** The many abbreviations (C1, C3-U4, S-RRR, RRR-16, F{1}, F¬1, SS-P, D, R2N, U4, WS, ...) are not collected anywhere in the main text. Table 1 includes rows the main text never defines, such as "Readout-indexed steering, one-way plus R2N 1.00 ... confirmed". The appendix (p. 108) reveals this as an oracle-indexed construction that uses the locked readout of the world's clean codes at every step.
- **The supporting material is enormous.** The appendices run to about 100 pages, including 39 pages of protocol tables.
- **Why it matters.** An ICML reader should be able to extract the three findings and their evidence from pages 1-8 without decoding the protocol.
- **What would fix it.**
  - Move the per-sentence status labels into Table 9 and keep at most one status marker per paragraph.
  - Fix one population per claim, and add a notation box.
  - Cut Section 5's counts to the two or three numbers that carry the argument.
  - Define every Table 1 row in the text, or drop the rows that are oracle constructions.

**W4. The pre-registration framing promises more than it delivers (soundness of the inferential claims; fixable by re-framing).**
- **Self-administered lock.** The abstract and p. 2 foreground "We locked each round's predictions before decoding its confirmation chains". The authors are candid that "The lock is ours, not an external registry's, and it does not protect the choice of what to test next" (p. 3).
- **Dev-chain leakage and replication of dev.** In v11, "the dev chains of the label-target and target-free editors were decoded before the lock, and every confirmation verdict equals its dev verdict, so these units replicate dev results rather than test fresh predictions" (p. 14).
- **Reuse of worlds.** "the last seven rounds reused earlier rounds' worlds" (p. 3).
- **Dependent counts.** The headline 101/22/72 counts are "not counts of independent hypotheses" (Table 4 caption, p. 16).
- **Pre-check removal on dev.** A latent "pre-check" removed conditions before the lock that later failed when decoded (p. 4; Table 25). That is the kind of dev-based condition selection pre-registration is meant to prevent, even if disclosed.
- **Post-hoc parts of the rank-threshold explanation.** The explanation in Section 4 was assembled after a miss: "measured after the first simulation missed" (p. 6).
- **Assessment and fix.** None of this is hidden, and I do not doubt the measurements. But the reader is invited to weigh the results by the counts of locked verdicts, and those counts carry less evidential weight than the framing suggests. I would state the protocol in one paragraph, report the confirmatory status of the three main claims only, and not present the aggregate verdict counts in the abstract.

**W5. Statistical support for the trained-editor results is thinner than the intervals suggest (soundness; fixable).**
- **Few seeds.** "The main trained-editor results rest on seven or eight seeds in 3 combinations, the rest mostly on three and some on one" (p. 8).
- **Intervals that ignore seed variance.** The main-text intervals are world-cluster bootstraps that pool seeds. Where seeds disagree they are much too narrow, as the paper shows itself: "0.80 on the minus path of Table 1: [0.77, 0.83] against [0.49, 1.00]" (p. 3). Table 26 finds the two-level interval "at least twice as wide in 16" of 24 rows. Yet Table 1 and the text keep the world-cluster interval as the headline.
- **Where it matters.** This does not affect the 0.00/1.00 results. It does affect every "composes in part" claim for state-supervised editors, for example "the state-supervised slot editor composes in 13 of its 21 seeds" (p. 4) and "0.34 and 0.45" on T5Gemma (p. 6).
- **What would fix it.** Use the seed-then-world interval as the default in Table 1, Table 2 and the text wherever seeds are not all at 0 or 1, and add seeds for the partial-composition claims.

**W6. Internal inconsistencies left over from earlier versions (clarity; easy to fix, but they undermine trust in a paper whose selling point is bookkeeping).**
- p. 98 (end of App. D.11): "The second decoder-only family could not be tested: Qwen2.5, OLMo-2, Phi-3.5 and SmolLM2 ..." and "The decoder-only evidence therefore rests on one model and one domain."
- This directly contradicts p. 4 and Table 2, which report Gemma 2 2B, Gemma 3 12B, Mistral-Small 24B and Qwen3 32B on two domains.
- The Mistral results in Table 29 and Table 30 are partly from the run without control tokens (marked †), and it is not always clear in the main text which Mistral run a number comes from.

**W7. The theoretical contribution is modest and partly known (novelty; not fatal).**
- **The bound is elementary.** Proposition 1 is acknowledged to be elementary ("the bound is elementary, and the question is whether edits of real codes reach it", p. 5). It is the affine-dimension count for N points plus the fixed-point-free action of a cyclic shift.
- **The fitting view is known.** The closed-form step is DMD, whose mean-subtracted form reduces to the DFT, as the paper itself notes (p. 8).
- **The geometry is known.** The harmonic-plane geometry of cyclic features is known (Engels et al., 2025).
- **The new parts are mostly descriptive.** Proposition 2 (reduced-rank regression keeps planes by one-step energy) and Remark 2 (a cut fundamental can leave the code) are useful, but they are standard Eckart-Young/Ky Fan reasoning on an idealized code. Their link to the real codes is established descriptively and post hoc (D.10).
- **Conclusion.** The contribution is primarily empirical.

### 4. Questions for the authors

1. Hyperparameters (W2): did you try C1 or C1-U4 with substantially different learning rates, update budgets or weight decay, and did any composing C1 variant appear? For C3-U4 and C3-U4-slot, do the minus-path and alternating failures shrink with a larger L2 weight or longer training? A positive answer to the second would change the "learned state writes compose only in part" conclusion.
2. Can you show any result in a setting without an oracle next-state encoding, for example an editor trained only through a downstream multi-step latent computation, or a KV-cache handoff between two models? If the paper's lesson is "train with targets that encode the next state where they can be had", what do you recommend where they cannot be had?
3. The slot position is known and fixed by construction (App. H: template 0 "places the state word as a single token at a fixed encoder position"). How do S-RRR and the D check behave when the slot position must be inferred, or when the state word is multi-token?
4. Is "Readout-indexed steering" in Table 1 (R2N = 1.00, "confirmed") an oracle construction that uses the world's clean codes at every step (App. G, p. 108, B1c)? If so, why is it in the main results table, and what does it show beyond "an edit that knows the current state composes"?
5. Please reconcile p. 98 ("The decoder-only evidence therefore rests on one model and one domain") with Table 2, and state which Mistral run (with or without control tokens) every main-text Mistral number comes from.
6. How many of the 195 decided verdicts are on distinct questions, after merging per-backbone and summary entries? Which locked tests directly support each of the three headline claims, using fresh confirmation worlds whose dev chains were not decoded before the lock?
7. In the decoder-only setting the edit replaces the residual vector at a prompt token during prefill and the model then copies the sentence. Does the instruction-versus-state distinction survive when the edited latent is consumed by a later reasoning step rather than a copy?

### 5. Limitations

The paper is candid about most limitations: single-token states, natural text for months only, the failure of binding edits, the non-transfer to motivating systems (p. 8), the self-administered lock (p. 3), and the requirement of clean encodings for the readout (p. 7). Several things are missing or underplayed:
- The oracle information (slot position, clean codes of every state) needed by the composing constructions and by the checks.
- Sensitivity to optimisation hyperparameters.
- Seed-level uncertainty in the headline intervals.
- How the encryption motivation actually maps to the setting. Edits on homomorphically encrypted latents would have to be restricted function classes, and this is not discussed.

The Impact Statement is adequate for a diagnostic study. The AI disclosure is clear about the substantial use of an LLM in design, code and writing.

### 6. Scores

- Soundness: 3 - The core measurements (C1 fails at step two, the S-RRR rank threshold) are clean, exact and well controlled; the universal and "in part" claims about learned editors rest on a single optimiser setting, few seeds and intervals that ignore seed variance.
- Presentation: 2 - The main text is dense with protocol bookkeeping, shifting populations and undefined abbreviations and table rows, and a stale appendix passage contradicts the decoder-only results.
- Contribution: 2 - A useful conceptual distinction and a crisp negative result, but in a narrow, oracle-rich toy setting, with an elementary theory and little that transfers to the latent pipelines that motivate it.
- Overall: 4 - Careful and honest work on a good question, but at ICML standard its significance and the clarity of the main text do not yet justify acceptance.
- Confidence: 4 - I read the main text in full and the key appendices; figures were assessed from their text and captions (rendering was unavailable), and I did not re-run any numbers.

### 7. What would raise my score

1. One experiment in a setting closer to the motivation, where the edited latent is consumed by a genuine multi-step latent computation and no oracle next-state encoding is available, showing whether the instruction-versus-state distinction and the D check still matter there.
2. A hyperparameter sweep for C1, C3-U4 and C3-U4-slot (learning rate, updates, L2 weight), establishing that the instruction writes and the partial composition of state writes are not artifacts of one optimiser setting.
3. A rewrite of Sections 1-5 around the three findings: one population per claim, a notation box, status labels moved to Table 9, seed-level intervals as the default, and oracle constructions (readout-indexed steering) either explained or removed from Table 1.
4. Fixing the stale and contradictory appendix text (p. 98) and making the Mistral provenance explicit.

### Appendix pages read

- **Read:** pp. 12-16 (App. A: protocol, Table 3, design flaws, Table 4, start of Table 5), pp. 39-40 (end of Table 8, Table 9 claim table), pp. 51-54 (Table 11 end, App. B deviations), pp. 55-59 (App. C theory: Lemma 1, Propositions 1-3, Remarks 1-2), pp. 60-61 (D.1), pp. 85, 87-88 (D.6/D.7 decoder-only, D.8 seed-level intervals), pp. 91-93 (D.10 non-ideal codes, Tables 28-30), pp. 97-98 (D.11 end, start of E), pp. 106-111 (G implementation, H data, I reproduction).
- **Not read in full:** the remaining pages of Tables 5 and 8, the per-round panels D.2-D.5, and E-F.
- **Format:** all pages were read via the page text files, because PDF rendering was not available in this environment.

---

## Review r2

### Review (r2): "Decodable Is Not Composable: When Can Latent Edits Be Chained?"

Note on materials: rendering the PDF pages failed in my environment (no rasteriser), so figures and tables were judged from the extracted page text. This was enough for the tables. For the plots I relied on the captions and the axis/legend text.

### 1. Summary

The paper asks whether an edit of a model's internal representation can be applied again to its own output. This matters for pipelines that pass latents on without decoding them (latent reasoning, KV-cache exchange, computation on encrypted states). The testbed is a single-token cyclic attribute (weekday, month, hour, compass, ...) in template sentences that a frozen encoder-decoder (BART-base, T5Gemma 2B-2B, with 9B-9B and smaller sizes as checks) reconstructs exactly. Edits act on the encoder output. A residual-stream version of the setup runs on four decoder-only models (Gemma 2 2B, Gemma 3 12B, Mistral-Small 24B, Qwen3 32B), which are asked to repeat the sentence. A chain applies plus/minus steps to the latent that the previous edit produced, and success R_k requires exact decoded output at every step.

The paper makes three claims. (i) Rank-16 affine editors trained through the frozen decoder on one-step cross-entropy (C1) pass the one-step test perfectly but fail at step 2 in every world. Their write is nearly constant across source states, and a probe still reads the edited slot as the source state. The authors call this an "instruction" that the decoder carries out, as opposed to a write of the next state. The finding holds across editor forms (LoReFT, full-rank linear, MLP, a constant vector), write locations (slot only, context only), unrolled training (a step counter that fails past its horizon), target-free closure/inverse constraints, and probe-label targets. (ii) What composes is a write of the state. A closed-form reduced-rank regression fitted on clean encoding pairs at the slot (S-RRR) composes at rank N-1 and fails at N-2 in all 16 model-domain combinations, and holds over 10N one-way steps. Proposition 1 shows that N-1 is the minimum rank of an exact affine step. A simulation with the measured (slowly decaying) harmonic spectrum reproduces the empirical threshold in 12/14 combinations. Learned editors supervised towards the next state's encoding (C3, C3-U4) compose on one-way chains but often fail on the minus path, on alternating chains, or at 4N/10N. (iii) A step-1 disagreement D, between a harmonic-plane readout of the edited slot and the decoded output, flags the decoder-trained instruction writes. A latent-only chain simulation predicts decoded outcomes (0.92/0.96 agreement). Neither certifies composition. The work is organised as 16 self-"locked" rounds with 476 locked entries, all reported in Appendix A.

### 2. Strengths

- **A clean, well-posed question.** "Is a one-step-correct latent edit also a correct input to the next edit?" is a real gap in how representation edits are evaluated. The title states the main message crisply, and Figure 1 conveys it well.
- **Unusually exhaustive negative-control design for the main phenomenon.** The instruction-write result survives changes of editor form, write location, constraint type, label-only targets, regularisers, unrolling, several templates, a non-cyclic ordinal attribute, natural WikiText sentences, a 9B-9B backbone, and four decoder-only models (Tables 13-14, 21-23, Section 3). The mechanism evidence (near-constant write, cosine 0.986; probe reads source; >=0.98 of the slot write outside the span of clean codes; projection onto the span leaves the slot at the source, Table 23) is convincing.
- **Exact, interpretable metrics.** Exact-match decoding at every step, long chains (to 10N one-way and 4N alternating), and separate one-way-minus and alternating paths. The long-chain result (Figure 5: 36 of 199 units that compose over 2N fail by 4N) is a useful methodological warning for anyone evaluating iterated edits.
- **Honest theory.** Proposition 1 is stated with a correct, short proof (Appendix C), and the authors themselves say it is elementary (p. 5). Proposition 2's reduced-rank analysis (which plane a rank-limited fit gives up) and Remark 2 (a "cut" plane is worse than a frozen one) are careful and correct as far as I checked. The ridge check in Table 38 closes an obvious loophole between the theory (lambda -> 0) and the implementation.
- **Transparency.** Every locked prediction, including failures, is listed (Tables 4-5, 9, 11), and deviations are documented in detail (Appendix B). Results that went against expectation are reported in the main text (e.g., beam search, p. 8; Gemma 3 and Mistral month, p. 4).

### 3. Weaknesses (most serious first)

**W1. The setting is far from the systems that motivate the paper, and the main positive remedy needs exactly the oracle that those systems lack. (Significance; I consider this the main reason against acceptance.)**
- p. 8: "Our results do not transfer directly to the systems that motivate this work, but they name the property those systems need from any edit applied inside them".
- p. 8: the state target is "needed only in training but unavailable where no encoder of the next state exists, as for a step of latent reasoning".
- Every method that composes (S-RRR, RRR-16, C3, C3-U4, SS-P, readout-indexed steering) is fitted or supervised on the clean encodings E(x±1) of the target sentence. In effect it learns the cyclic shift on the encoder's own code, given paired samples of that code. That such a map composes, and that an objective which never looks at the latent does not, is close to what one would expect a priori. Nothing in C1's objective constrains the latent to be a valid input (the authors say so on p. 3: "Nothing in C1's objective asks for more than one step, so its failure is permitted").
- The testbed is a reconstruction task: an encoder-decoder that copies a template sentence, or a decoder-only model "asked to repeat the sentence" (p. 4). It uses one single-token attribute with N <= 12 states. The one test closer to a real latent computation, an edit that must look content up elsewhere in the sentence, "did not compose" (p. 8; R100 = 0.01).
- The paper therefore shows the phenomenon convincingly in a toy regime. It shows neither how much it matters in latent reasoning or KV-cache pipelines, nor a remedy that applies there.
- Fix: at least one experiment in a setting where the next state has no encoder-provided target. Examples: Coconut-style continuous-thought steps; a KV-cache hand-off between two models; or an arithmetic/state-tracking task in a decoder-only LM whose intermediate latent is edited and re-used. Report whether decoder-trained edits there write instructions, and whether a target-free remedy exists.

**W2. Two of the three headline contributions are partly true by construction, and the theoretical contribution is admittedly elementary.**
- *D detects instruction writes, which are defined by D.* The paper defines an instruction write as an edit after which the slot still reads as the source while the decoder outputs the target (p. 3: "The edited slot reads as the source state"). D is "the fraction of worlds whose readout after one step differs from the decoded state" (p. 3). So "D flags instruction writes" (p. 6) is close to a restatement of that definition. The perfect separation "the smallest D over the 66 decoder-trained cells is 1.00, the largest over the 82 state-supervised cells 0.00" (p. 6) shows that D separates the two training objectives. It does not show that D predicts composition. The paper concedes this: "92 of the 157 cells of one round's full grid with D <= 0.2 do not compose, and across five rounds 250 of the 349 passing units of trained editors do not compose" (p. 6). D also misses probe-trained instruction writes ("in only 2 of 18 cells", p. 6).
- *The latent screen.* Its gain over a per-cell baseline is small: "a baseline that predicts from the same cell's dev chains falls short of it by only 0.005-0.055" (p. 6). It also needs "the clean encodings of every candidate state of the same world, which a developer testing an editor can compute and a deployed pipeline does not have" (p. 7).
- *Rank N-1.* The paper says "the bound is elementary" (p. 5). The interesting part is that real fits do not compose below the bound. This is explained only post hoc: the simulation reproduces it "in 12, all but Gemma 3, whose codes it does not capture at any rank (descriptive, measured after the first simulation missed; Appendix D.10)" (p. 6). It is the expected outcome when the harmonic spectrum is near flat (alpha 0.04-0.60, Table 28) and the readout cannot tolerate losing a plane.
- What remains novel is the empirical instruction-vs-state distinction and the long-chain fragility of learned state writes. These are useful observations, but on their own they are thin for an ICML main-track contribution.
- Fix: present D and the latent screen as diagnostics of mechanism rather than as checks of composability. Add a check that does not need clean candidate encodings (the readout-free D_re of Appendix D.5 goes in this direction). Frame Proposition 1 as a sanity bound, not a result.

**W3. The main text is very hard to read; the paper is organised around its bookkeeping rather than its findings. (Presentation; fixable, but it seriously limits what a reader can take away.)**
- Almost every sentence carries a status tag ("locked, as expected", "descriptive", "exploratory", "decided", "mixed, against our expectation"). The text also leans on a dense private vocabulary: C1, C3-U4, C1-ctx, SS-P, S-RRR, F{1}, F¬1, R2N, D, "freeze signature", "vote model", "the base operator".
- Table 2's caption reads (p. 5): "Locked tests (✓: all held, else the failed ones): DO1a/b S-RRR composes at N − 1 / fails at N − 3; DO2 freeze signature (DO2a: its alternating half); DO3 s1 smallest; DO4 C1 writes an instruction; DO5 C3-U4 composes ... Removed: conditions dropped by the latent pre-check before the lock". A reader cannot parse this without Appendix A.
- Main-text arguments depend on appendix-only objects. Examples: p. 6, "Freezing the fundamental breaks one-way chains at large displacements while alternating chains survive, as Proposition 3 predicts" (Proposition 3 and the freeze surgery are defined only in Appendix C/G); p. 4, "the freeze signature on Mistral month" (used before any definition).
- The paper is 111 pages, of which Appendix A alone takes about 39 pages of verdict tables.
- Fix: move the round/lock taxonomy into one paragraph and a single claim-status column. Define the freeze test and Proposition 3 in the main text or drop them from it. Use descriptive editor names (e.g., "CE-1step", "CE+state, 4-step unroll"). Rewrite the Table 2 caption so it can be read on its own.

**W4. The self-administered "locking" protocol is presented as a strength, but its evidential value is limited and the summary statistics invite misreading.**
- p. 3 says the authors know this: "The lock is ours, not an external registry's, and it does not protect the choice of what to test next". Each round was "planned after the previous round's results" (p. 3), so the 16 rounds are adaptive.
- Table 4's caption (p. 16) says: "Rows count every locked entry, including per-backbone sub-predictions and summary verdicts of the same question, so the counts are not counts of independent hypotheses". Yet the abstract and introduction report "of 195 decided tests, 101 went as we expected, 22 against our expectation, and 72 had none" (p. 2) as if it were a calibration statistic. I could not attach any inferential meaning to these counts.
- Several rounds weaken the lock further:
  - v11: "the dev chains of the label-target and target-free editors were decoded before the lock, and every confirmation verdict equals its dev verdict" (p. 14).
  - Later rounds "reused earlier rounds' worlds" (p. 3).
  - v14: after a failed gate, "The authors retested that combination with its base operator, which passed (1.00), and resumed the round" (p. 54).
  - Conditions that a dev pre-check put on the wrong side were "removed before the lock" (Table 11). For DO5 on Gemma 3 this removed a test that then failed when decoded (p. 4).
- None of this is misconduct, and the disclosure is commendable. But the protocol adds process more than it adds evidence, and it costs most of the paper's readability (W3).
- Fix: drop the hit-rate counts from the abstract and introduction. Report, per main claim, the number of independent confirmatory tests and whether any were adaptive or re-used.

**W5. Statistical support for the learned-editor claims is thinner than the pooled intervals suggest.**
- p. 3: "intervals that also resample seeds are much wider there (0.80 on the minus path of Table 1: [0.77, 0.83] against [0.49, 1.00]; Table 26)".
- p. 8: "The main trained-editor results rest on seven or eight seeds in 3 combinations, the rest mostly on three and some on one".
- Many learned-editor verdicts use rules of the form ">= 2 of 3 seeds" (Tables 21, 24), and seed ranges are wide (Table 1: C3-U4 minus 0.48-1.00; Table 22: Gemma 3 DO5 seeds 0.48/0.88/1.00 and 0.00/0.00/0.46).
- The pooled world-cluster intervals in Table 1 therefore overstate precision for exactly the claims where seeds disagree, i.e., which learned state writes compose.
- Fix: report seed-resampled intervals in Table 1 and Figure 2 as the primary intervals, and use more seeds (>= 5) for the C3-U4/SS/SS-P comparisons that support claim (ii).

**W6. The abstract overgeneralises.**
- p. 1: "This holds for every editor form, write location, constraint and model that learned the step from the identity."
- The scope "that learned the step" conditions on an outcome: editors that failed admission are excluded (e.g., "3 of 21 editors were admitted after retraining", p. 61; "TFcycU ... 0 of 6 seeds admitted", Table 14).
- "every ... form" is a finite list of seven or so parameterisations, all trained with AdamW at lr 1e-3 for 600 updates. At a different learning rate even a constant vector behaves differently (p. 60).
- The title-level claim also says nothing about methods that regularise toward the data manifold without target encodings, e.g., denoising/manifold penalties or a learned prior on clean codes. These were not tried.
- Fix: state the claim as "for the N editor families and training recipes we tested", and add at least one target-free on-manifold regulariser.

**W7. Internal inconsistencies and leftovers from earlier versions (minor, fixable).**
- p. 98 (Appendix D.11) states: "The decoder-only evidence therefore rests on one model and one domain." This contradicts Section 3 and Table 2, which report four decoder-only models in seven combinations.
- p. 82 refers to the authors' own review history: "The fifteenth round took up three requests of two external reviews".
- Figure 1 presents C3-U4 as a composing state write, but the caption hedges "(for C3-U4 on the minus path not for every seed, Section 4)". Table 1 lists that minus path as 0.80 with seed range 0.48-1.00 ("descriptive"). The headline figure should show a robust example (S-RRR at N-1) or show the minus path as well.

### 4. Questions for the authors

1. (W1) Can you show the instruction-vs-state distinction, and the failure of decoder-trained edits to compose, in any setting where the latent is the input to a further computation rather than to a copy/reconstruction? Examples: a continuous-thought step, a KV-cache passed to a second model, or a state-tracking prompt in a decoder-only LM. If the effect appears there, my assessment of significance would change substantially.
2. (W1/W6) Is there any learned editor that composes without access to target encodings E(x±1)? For example, a C1 editor with a penalty on distance to the affine span or manifold of clean slot codes estimated from unlabeled encodings, or with a denoising-autoencoder prior. SS-P projects onto a span estimated from clean codes; does that span need labels, or could it be estimated from unlabeled sentences?
3. (W2) Beyond the definitional link, what does D add over simply knowing the training objective? Is there any editor whose objective does not tell you whether it is an instruction write, but where D does?
4. (W5) With seed-resampled intervals, which of the learned-editor claims of Section 4 (C3-U4, C3-U4-slot, SS-P on alternating and long chains) remain decisive?
5. (W2) The rank-(N-2) failure is explained by a simulation calibrated after "the first simulation missed". Did you test the measured-spectrum explanation on held-out combinations or attributes, prospectively?
6. Why is the success criterion an exact match of the whole sentence rather than of the slot token? Do any C3-U4 failures on long chains come from context drift (Remark 1) rather than from the slot state?
7. For the decoder-only models, how sensitive are the results to the edited layer ℓ? It is chosen as the median of tied layers on dev.

### 5. Limitations

The paper is candid about its limits in Section 7: single-token states, natural text only for months, binding edits that do not compose, greedy decoding, and few seeds. It also states plainly that results "do not transfer directly to the systems that motivate this work". What is missing:

- The practical cost of the remedy. Every composing method needs paired clean encodings of the target state, and the paper should say plainly that this is the main thing a real latent pipeline lacks.
- An explicit statement that the decoder-only experiments are a repeat-the-sentence task.
- A limitations remark on the adaptive, self-administered nature of the locking protocol, beyond p. 3.

The Impact Statement is adequate for a diagnostic paper. The AI-disclosure statement is detailed: AI proposed hypotheses and designs and wrote all code. This is acceptable under the stated policy, and the authors take responsibility. No negative societal impacts beyond the generic dual use of steering methods seem to be overlooked.

### 6. Scores

- Soundness: 3. The individual experiments are careful, exact and well controlled, and the proofs are correct. However, two headline diagnostics are close to definitional, the rank-threshold explanation is post hoc, and learned-editor claims rest on few seeds with pooled intervals.
- Presentation: 2. The main message and Figure 1 are clear. The main text, though, is saturated with status tags, private acronyms and appendix-only concepts (e.g., the Table 2 caption, Proposition 3 on p. 6), and the 111-page appendix is mostly bookkeeping.
- Contribution: 2. The instruction-vs-state observation and the long-chain warning are useful. But the setting is a toy copy task far from the motivating pipelines, the composing remedies need target encodings, and the theory is admittedly elementary.
- Overall: 4 (weak reject). A carefully executed and honest study of a real evaluation gap, but its demonstrated significance for ICML is limited by the toy setting, the near-tautological diagnostics, and the readability of the main text.
- Confidence: 4. I read the main text in full and the key appendices (protocol, deviations, theory, the main supplementary analyses); I did not check every one of the 476 locked entries.

### 7. What would raise my score

1. One experiment in a setting where the edited latent feeds further computation, without a target encoding available at test time (latent-reasoning step, KV-cache hand-off, or in-context state tracking), showing that the instruction-write failure appears there.
2. A target-free, or label-free, training remedy that makes learned edits compose, or a clear negative result for natural candidates (manifold/denoising penalties, unlabeled-span projection).
3. A rewrite of Sections 2-5 with descriptive names, the freeze test and Proposition 3 either defined or removed, the hit-rate counts removed from the abstract, and seed-resampled intervals as the primary intervals.
4. More seeds (>= 5) for the learned state-write comparisons (C3-U4, C3-U4-slot, SS-P) on minus, alternating and long chains.

### Appendix pages read

Main text pp. 1-9 in full, including the Impact and AI Disclosure statements and the start of the references.

Appendices:
- pp. 12-16 (A: protocol, round list, design flaws, Table 4 and start of Table 5)
- pp. 39-42 (locked rules of v15-v16 and the claim table, Table 9)
- pp. 50-54 (Table 11 of removed/demoted conditions; B: Deviations)
- pp. 55-59 (C: Theory, Lemma 1, Propositions 1-3, Remarks 1-2)
- pp. 60-61 (D.1: Tables 12-14 and the details of Sections 3-7)
- pp. 82-86 (end of D.5 long chains; D.6 and D.7: fifteenth and sixteenth rounds, slot-restricted editors, decoder-only units)
- pp. 91-94 (D.10: non-ideal codes, measured spectrum, latent replay, Tables 28-31)
- pp. 98-99 (end of D.11 and E: related work in detail)
- pp. 106-111 (G: implementation details and Table 38; H: data and templates; I: reproduction)

---

## Review r3

### Review (r3): "Decodable Is Not Composable: When Can Latent Edits Be Chained?"

Note on materials: rendering of paper.pdf failed in my environment (no PDF rasteriser), so I read every page from the extracted text in text/page_NNN.txt. My understanding of the figures comes from their captions, axis labels and the text, not from seeing them.

### 1. Summary

The paper asks whether edits of a model's internal representations *compose*, meaning that applying an edit k times, each time to the latent the previous edit produced and with no re-encoding, moves the represented variable by k steps. This would matter for pipelines that pass latents on without decoding them (latent reasoning, KV-cache exchange, computation on encrypted representations). The testbed is deliberately exact. A single-token cyclic attribute (weekday, month, hour, compass, ...) sits in template sentences (plus 240 WikiText sentences mentioning a month) that frozen BART-base and T5Gemma 2B-2B reconstruct exactly. Edits act on the encoder output. There is a decoder-only variant where the slot's residual-stream vector is replaced in Gemma 2 2B, Gemma 3 12B, Mistral-Small 24B and Qwen3 32B, which are asked to repeat the sentence. Success R_k means the decoded sentence is correct at every step up to k.

There are three main claims:

1. **Decoder-trained editors write "instructions", not states.** Rank-16 affine editors (and LoReFT, full-rank, MLP and constant-vector variants) trained so that the decoder outputs the target sentence after one step pass the one-step test (R1 = 1.00) and fail at step 2 (R2 = 0.00). The edited slot still reads as the source state. Restricting the write location, unrolling over 4 steps (which yields a "step counter"), adding closure/inverse constraints or using probe-label targets does not change this.
2. **State writes compose.** A closed-form reduced-rank regression fitted on clean (E(x), E(x+1)) pairs at the slot (S-RRR) composes at rank N-1 over 10N one-way steps and fails at N-2 in all 16 model-domain combinations. This rank is the lower bound for an exact affine step on N codes in general position (Proposition 1). Harmonic-plane analysis and a measured slowly decaying amplitude spectrum explain why the threshold is attained (Proposition 2, Remark 2, a calibrated simulation). Editors trained with an extra L2 term towards the next state's encoding (C3, C3-U4) learn state writes but compose only partly: they fail on minus paths, on alternating chains and past 2N steps.
3. **Short checks screen but do not certify.** A step-1 disagreement D (slot readout vs decoded output) flags the instruction writes of decoder-objective editors, and latent chains predict most decoded outcomes. Neither certifies composition.

The work was run as 16 internally "locked" rounds. Every prediction and verdict is tabulated in a ~40-page appendix: 195 decided tests, of which 101 went as expected, 22 against and 72 had no expectation.

### 2. Strengths

- **A clear, useful conceptual distinction.** "Decodes correctly once" vs "can be re-applied" is cleanly framed (Figure 1), and the paper shows convincingly that standard one-step acceptance tests cannot tell the two apart. The C1 vs RRR-16 contrast (same form and rank; R2 = 0.00 vs R2N = 1.00 on both backbones, Table 1) is crisp.
- **Exact, well-controlled measurement.** Single-token slots, exact reconstruction gates, frozen models, text-level deduplication of confirmation worlds and exact correctness criteria leave little room for metric ambiguity.
- **Unusually thorough ablation of the instruction-write finding.** It covers five editor parameterisations, write location (slot only / context only / all tokens), unrolled horizons, target-free closure and inverse constraints, probe-label targets, norm penalty, input noise, multiple templates, warm starts from a state write, beam search, a non-cyclic ordinal domain and four decoder-only models (Tables 13, 14, 21-25).
- **Honest reporting.** Negative and contrary results are front and centre: 22 verdicts against expectation, a non-replicating binding result (p. 97), design flaws of earlier rounds (pp. 13-15), deviations (pp. 51-54), and seed-resampled intervals that are much wider than the pooled ones (p. 3, Table 26). Few submissions are this transparent.
- **The theory, though elementary, is correct and well matched to the measurements.** Proposition 1's proof (pp. 55-56) is short and right. Proposition 2's characterisation of reduced-rank minimisers via Ky Fan is correct, including the tie case. Remark 2 explains why cutting a plane can be worse than freezing it. The ridge analysis (Table 38) closes the obvious gap between theory (λ → 0) and the actual fits.
- **Long-chain evidence.** Decoding to 10N one-way and 4N alternating steps (Figure 5, Figure 6, p. 82) reveals late failures that 2N chains miss. This is a concrete, transferable methodological point.

### 3. Weaknesses (most serious first)

**W1. The testbed is far from the systems that motivate the paper, and the remedies do not apply there (significance; fixable only with new experiments).**
- p. 8: "Our results do not transfer directly to the systems that motivate this work, but they name the property those systems need from any edit applied inside them."
- p. 8: the state target is "unavailable where no encoder of the next state exists, as for a step of latent reasoning".
- p. 7, on the latent screen: "The readout needs the clean encodings of every candidate state of the same world, which a developer testing an editor can compute and a deployed pipeline does not have."

Every experiment is a reconstruction task (the encoder-decoder reconstructs the sentence; the decoder-only model is asked to "repeat the sentence", p. 4) on a single-token attribute with N ≤ 12 states. No experiment involves continuous-thought reasoning, KV-cache communication or an encrypted pipeline. As a result, the paper's actionable advice reduces to "test chains as they will be used" (p. 7), which is generic, plus remedies (state targets, clean-code subspaces) that need exactly the clean encodings such pipelines lack.

*Fix:* at least one experiment in a setting where an edit is genuinely iterated without access to clean target encodings, for example a Coconut-style latent step or a KV-cache handoff between two models. Alternatively, test whether a *target-free* subspace constraint suffices (see Q2).

**W2. Much of the headline content is expected or close to definitional, so the novelty is narrower than the framing (contribution).**
- On C1, p. 3: "Nothing in C1's objective asks for more than one step, so its failure is permitted". On the theory, p. 5: "the bound is elementary, and the question is whether edits of real codes reach it."
- Proposition 1 says that an affine map that cyclically permutes N affinely independent points must act with rank ≥ N-1 on their span. Proposition 2 is reduced-rank regression read off the SVD of the target.
- S-RRR is fitted on every transition c(x) → c(x+1) of codes that share a centred structure across worlds. At rank N-1 it is essentially the exact map of Proposition 1, so its composition at N-1 and failure at N-2 are largely what the construction implies, plus the (descriptive) observation that the fundamental is the cheapest plane.
- The "instruction write" is, on the paper's own evidence, an off-manifold perturbation that the decoder accepts. p. 3: "at least 0.98 of its write outside the span of the clean codes". p. 84: "the edited slot 3.0-8.0 chords from c(x+1): it moves the slot off the code, not along it." This is close to the known subspace-patching illusion (Makelov et al., cited on p. 7), and the "instruction" label is an interpretation (p. 3: "an interpretation; the measurements above are locked").

*Fix:* state the contribution more narrowly: a careful empirical demonstration plus a diagnostic, not a new phenomenon class. Sharpen what goes beyond "the decoder accepts off-manifold inputs", e.g. the relative-vs-absolute instruction analysis now relegated to an exploratory paragraph (p. 96).

**W3. The main text is very hard to read; it reads as a ledger rather than an argument (presentation; fixable).**
Almost every sentence carries status bookkeeping, round counts or nested qualifiers, and the acronym load is heavy: C1, C3, C3-U4, C1-U4, S-RRR, RRR-r, F{1}, F¬1, D, D_re, SS, SS-P, DO1a-DO6, WS, WL2, AU, LC2... Examples:
- Abstract (p. 1): "We locked each round's predictions before decoding its confirmation chains (two re-analyses of earlier chains aside), over 16 rounds, and report every verdict, including the 22 decided tests that went against our expectations."
- p. 4: "Every locked test held in 5 of the 7 combinations; decoded anyway, 3 of the 6 conditions that the latent pre-check had removed before the lock fail (the state-supervised editor on Gemma 3, the alternating half of the freeze signature on Mistral weekday), so every condition holds in only 3."
- p. 4, Table 2 caption: "Locked tests (✓: all held, else the failed ones): DO1a/b S-RRR composes at N − 1 / fails at N − 3; DO2 freeze signature (DO2a: its alternating half); DO3 s1 smallest; ..."
- p. 6: "projected onto that span, they keep alternating chains of 2N steps in three of four combinations (locked; one verdict mixed, against our expectation) but decay again by 4N".

The harmonic-plane readout used to define D in Section 2 (p. 3) is only explained in Section 4. The full submission runs to 111 pages. A reader at ICML must work hard to extract the three findings, and the 8-page text cannot stand alone.

*Fix:* write the main text around a few clearly stated results with one status convention (e.g., a single marker for "pre-registered" in tables). Move round-by-round bookkeeping to the appendix, cut the acronym set to what the main argument needs, and define the readout before using it.

**W4. The internal "locking" carries less evidential weight than the paper's emphasis on it suggests (soundness of the inferential framing; partly fixable).**
- Sixteen rounds were locked between 2026-11-22 and 2026-12-09 (Table 3, p. 13), each "planned after the previous round's results" (p. 3). The authors themselves note that the lock "does not protect the choice of what to test next" (p. 3).
- The tallies count non-independent entries. Table 4 caption, p. 16: "Rows count every locked entry, including per-backbone sub-predictions and summary verdicts of the same question, so the counts are not counts of independent hypotheses."
- In v11, dev chains were decoded before the lock. p. 14: "these units replicate dev results rather than test fresh predictions."
- Conditions were removed before the lock when a latent pre-check placed them on the wrong side. Several of these would have failed: p. 4 "3 of the 6 conditions that the latent pre-check had removed before the lock fail"; Table 11, N4 and G3 "not met". This mechanism systematically raises the confirmation rate.
- p. 54, v14: after the gate failed as written, "The authors retested that combination with its base operator, which passed (1.00), and resumed the round."

None of this invalidates the measurements, which are mostly near 0 or 1. But the main text repeatedly spends space on lock status, as if this were the source of credibility, and the "101 / 22 / 72" tally is not an interpretable statistic.

*Fix:* present the tallies as bookkeeping, not evidence. Report the headline effects with an analysis that does not depend on the lock. In the main text, state plainly that removal-by-pre-check excluded conditions that later failed.

**W5. Stale and inconsistent statements in the appendix (clarity/correctness; easily fixable but trust-relevant).**
- p. 98 (end of Appendix D.11, "Decoder-only details"): "The second decoder-only family could not be tested: Qwen2.5, OLMo-2, Phi-3.5 and SmolLM2 either split the state words ..." and "The decoder-only evidence therefore rests on one model and one domain." This directly contradicts p. 4 and Table 2 (four decoder-only models from three families, two domains) and Appendices D.6-D.7.
- p. 3 refers to "the 24 conditions removed or demoted before or at their lock". Table 11 (p. 50) lists "The 17 locked conditions of v1–v9", and the remaining seven (v15-v16, per Table 4) are not tabulated in the same form.
- Given the claim (p. 111) that "All numbers in the text are macros produced from the locked results by a build script" with a consistency check, stale prose like this is surprising.

*Fix:* remove or update the stale paragraph and extend Table 11 to all rounds.

**W6. Seed-level uncertainty is understated in the headline tables, and learned-editor claims rest on few seeds (soundness; fixable).**
- p. 3: "intervals that also resample seeds are much wider there (0.80 on the minus path of Table 1: [0.77, 0.83] against [0.49, 1.00]; Table 26)". Table 1 nevertheless reports the narrow world-cluster interval.
- p. 8: "The main trained-editor results rest on seven or eight seeds in 3 combinations, the rest mostly on three and some on one."
- The decoder-only state-supervised editor composes in "13 of its 21 seeds, but on Gemma 3 in 1 of 3 on weekday and 0 on month" (p. 4). Per-seed values range widely (Table 25: "1.00, 0.48, 1.00", "1.00, 1.00, 0.25").

Claims of the form "learned state writes compose only in part" therefore hinge on a handful of seeds per cell.

*Fix:* report seed-then-world intervals in Table 1 and Table 2, and add seeds for the learned-state-write cells that carry the "in part" conclusion.

**W7. Practical value of the proposed checks is limited (contribution).**
- D requires a readout against "the clean encodings of the same world's candidate states" (p. 3).
- D misses failing editors (p. 6: "it flags the instruction writes of editors trained against a probe of the slot in only 2 of 18 cells, and C1 started from a state write passes it although most of its chains break").
- As an acceptance rule, "250 of the 349 passing units of trained editors do not compose" (p. 6).
- The latent screen's gain is "mostly at the level of whole cells: a baseline that predicts from the same cell's dev chains falls short of it by only 0.005–0.055" (p. 6).

So the diagnostic only reliably rejects the specific failure mode the paper constructs. That is useful but modest.

*Fix:* evaluate a check that needs no clean encodings of the target state (the readout-free D_re is in the appendix, p. 82, but it "misses all 12 failing TFinv units"). Alternatively, scope Section 5's claims as developer-side diagnostics.

**W8. Missing control: a decoder-objective editor constrained to the clean-code subspace during training (soundness of claim 1 vs remedy 2; fixable).**
- The paper shows that confining the *state-supervised* editor to the span helps (SS-P, p. 6, Table 24).
- C1 restricted to the slot is unconstrained within the slot, and its in-span component is only analysed post hoc (Table 23).
- If C1 trained with its update projected onto S (no state target) learned a state write, the remedy "edits confined to the attribute's own state subspace" (p. 8) would be target-free in the encoding sense. That is exactly what the latent-reasoning motivation needs. If it did not, claim 1 would be stronger.

*Fix:* train C1 with the SS-P projection and report one-way and alternating chains.

**W9. Reproducibility at review time.** p. 111: "We will release them, with the code and the ledger behind every number, in a public repository with the camera-ready version." With this many units, rules and amendments, reviewers cannot check any number. An anonymised code and record archive should accompany the submission.

### 4. Questions for the authors

1. (Could change my score most.) Can you show the instruction-vs-state distinction, and the failure of decoder-trained edits to chain, in one setting where latents are actually passed on and re-processed by a model without access to clean target encodings (e.g., a continuous-thought step or a KV-cache handoff)? Even a small positive demonstration would substantially raise significance.
2. Does C1 trained with its slot update projected onto the clean-code span S during training (SS-P's projection, no state target) learn a state write and compose (W8)? If yes, the subspace constraint is a remedy that needs only the span, not the next state's encoding.
3. Is an "instruction write" anything more than an off-manifold perturbation that the decoder happens to accept? What experiment would distinguish "instruction" from "adversarial off-manifold input", e.g. transferability of the write across sentences, contexts or decoders beyond the transplant analysis on p. 96?
4. For S-RRR at rank N-1, how far are the fitted operators from the exact map ∆⋆ = (Ω − I)P_S of Proposition 1 on held-out worlds? Is composition over 10N anything more than the existence of a near-exact shared map (offset differences nearly orthogonal to S)? Why does Gemma 3 deviate (large in-span offsets, p. 92)?
5. With seed-resampled intervals throughout, which of the "learned state writes compose only in part" statements remain significant?
6. The stale decoder-only paragraph on p. 98: which statement is current? Are there other paragraphs generated in earlier rounds that were not updated?
7. How would the picture change for multi-token attributes or attributes whose state is spread over several positions? Binding already fails (p. 8). Is the rank-threshold account expected to extend?

### 5. Limitations

The authors are candid about scope in Section 7: single-token states; natural text covering months only; non-transfer to the motivating systems; binding failures; beam-search dependence; few seeds. This is better than most submissions.

What is missing or under-weighted in the main text:
- The remedies and checks require clean target encodings that the motivating settings lack. This is stated, but only in passing.
- The confirmation-rate tallies are inflated by pre-lock removal of conditions and by counting non-independent sub-predictions.
- Everything runs on a reconstruction ("repeat the sentence") task.

The Impact Statement is minimal but adequate for this type of work. The AI disclosure is appropriate.

### 6. Scores

- Soundness: 3. The measurements are exact, heavily controlled and honestly reported, and the theory is correct. However, uncertainty is under-reported at the seed level, several claims rest on three seeds, and the lock tallies are presented as more evidential than they are.
- Presentation: 2. The main text is a dense ledger of status qualifiers and acronyms that obscures three simple findings, with forward references and stale, contradictory appendix text (p. 98).
- Contribution: 2. The decodable-vs-composable distinction is useful and carefully demonstrated, but on a toy reconstruction testbed with elementary theory and no evidence in the systems that motivate it. Its remedies require information those systems lack.
- Overall: 4. A careful, transparent study of a real but narrow phenomenon whose significance for ICML is limited by the toy setting and whose readability needs a substantial rewrite.
- Confidence: 4. I read the main text in full and the protocol, theory, deviations and key supplementary appendices. I could not view the rendered figures, and I did not verify the numbers.

### 7. What would raise my score

1. One experiment in a real latent-passing pipeline (latent reasoning step, KV-cache exchange, or an encrypted/linear setting) showing that the instruction-vs-state distinction and its consequences carry over.
2. The target-free subspace-constrained C1 control (W8/Q2), which would either strengthen claim 1 or yield a practically relevant remedy.
3. A rewrite of the main text: three findings stated plainly, status markers confined to tables, a much smaller acronym set, seed-level intervals in Tables 1-2. Also fix the stale appendix text (p. 98) and Table 11's coverage.
4. An anonymised code and record release with the submission.

### Appendix pages read

Main text pp. 1-9 in full; references pp. 9-11. Appendix A pp. 12-16 (protocol, Table 3, design flaws, Table 4), p. 39 (part of the locked rules), p. 50 (Tables 10-11) and p. 51 (Table 11 continued). Appendix B pp. 51-54 (deviations). Appendix C pp. 55-59 (theory: Lemma 1, Propositions 1-3, Remarks 1-2). Appendix D.1 pp. 60-61. D.5-D.8 pp. 82-89 (long chains, fifteenth and sixteenth rounds, decoder-only tables, seed-level intervals). D.9-D.10 pp. 89, 91-92 (minus-path diagnostics, non-ideal code simulation, amplitude spectrum). D.11 pp. 95-98 (Tables 32-34, further analyses, binding, decoder-only details, start of Appendix E). Appendix G pp. 106-110 (implementation, Tables 38-39, compute). Appendices H and I p. 111.

---

## Area chair meta-review

### Meta-review (R8): "Decodable Is Not Composable: When Can Latent Edits Be Chained?"

All three reviewers read the main text in full and the protocol, theory, deviation and key supplementary appendices. None could render the PDF, so they judged the figures from captions and axis text. I checked the disputed points in the page text (`text/`); where I quote the paper, I give the page and the words.

### 1. Scores

| Reviewer | Soundness | Presentation | Contribution | Overall | Confidence |
|---|---|---|---|---|---|
| r1 | 3 | 2 | 2 | 4 | 4 |
| r2 | 3 | 2 | 2 | 4 (weak reject) | 4 |
| r3 | 3 | 2 | 2 | 4 | 4 |
| Mean | 3.0 | 2.0 | 2.0 | 4.0 | 4.0 |

The scores are identical across reviewers, and so is the shape of the reasoning behind them. Each reviewer arrived at the same assessment independently.

### 2. Consensus

### Strengths (all three agree)

- **S1. A clear, well-posed question.** The paper separates "decodes correctly once" from "composes under iteration" and builds a test bed where composition is scored exactly, with frozen models, single-token slots and exact-match decoding at every step. Figure 1 and the C1 vs RRR-16 contrast make the point clearly. Table 1: same form and rank; C1 has R1 = 1.00 and R2 = 0.00 on both backbones (n = 480 each), while RRR-16 composes over 2N steps.
- **S2. The instruction-write finding is robust and well dissected.**
  - Mechanism evidence: the write is nearly constant ("median cosine 0.986 between writes from different sources", p. 3), and the probe and readout read the source state ("160 of 160 worlds", p. 3). The slot-restricted write lies mostly off the clean-code span ("at least 0.98 of its write outside the span", p. 3).
  - The finding survives every variation tried: editor form, write location, unrolled horizon, closure/inverse constraints, probe labels, norm penalty, noise, a non-cyclic domain, WikiText sentences, 9B-9B and four decoder-only models.
- **S3. The rank-threshold result is crisp.** S-RRR composes at N-1 and fails at N-2 in all 16 model-domain combinations, both decoded and in latent replay (Figure 3). The theory is short and correct as far as any reviewer checked. This covers Proposition 1, the Ky Fan argument of Proposition 2 and Remark 2. The ridge check (Table 38) closes the gap between λ → 0 and the actual fits.
- **S4. Long chains matter.** Decoding to 10N one-way and 4N alternating steps exposes late failures that 2N chains miss (Figure 5). Reviewers see this as a transferable methodological point.
- **S5. Exceptional transparency.** Every locked prediction is listed, including the 22 that went against expectation. There is a claim-status table (Table 9) and a candid deviations log (Appendix B). Negative and mixed results stay in the main text.

### Weaknesses (all three agree)

- **W-A. Significance.** The setting is far from the motivating systems, and the remedies need oracle information that those systems lack.
  - The paper concedes both points: "Our results do not transfer directly to the systems that motivate this work" (p. 8). The state target is "unavailable where no encoder of the next state exists, as for a step of latent reasoning" (p. 8).
  - Every experiment is a reconstruction or "repeat the sentence" task on one single-token attribute with N ≤ 12.
  - Every composing method is fitted or supervised on clean encodings of the target state. So is the readout behind D and the latent screen.
  - The one content-dependent (binding) case "did not compose" (p. 8).
  - All three reviewers name this the main reason against acceptance.
- **W-B. Presentation.** The main text reads as a ledger. Three points are raised by all reviewers:
  - Pervasive status tags and a heavy private acronym set.
  - Shifting populations behind the counts (units, cells, seed-cells).
  - Main-text arguments that depend on objects defined only in the appendix: the Table 2 caption, "freeze signature" on p. 4, Proposition 3 on p. 6, and on p. 3 the harmonic-plane readout before Section 4.

  The submission runs to 111 pages.
- **W-C. The evidential weight of the self-administered lock is overstated.**
  - The rounds are adaptive: "each planned after the previous round's results" (p. 3).
  - The 101/22/72 tally counts non-independent entries (Table 4 caption, p. 16).
  - In v11, dev chains were decoded before the lock (p. 14). Later rounds reused worlds (p. 3). In v14 a combination was retested after a failed gate (p. 54).
  - The pre-check removed conditions before the lock, and some of them later failed: "3 of the 6 conditions that the latent pre-check had removed before the lock fail" (p. 4).
  - None of the reviewers suspects misconduct. All three say the tally belongs in bookkeeping and should not appear as evidence in the abstract and introduction.
- **W-D. Seed-level uncertainty is understated for the learned-editor claims.** Table 1 headlines world-cluster intervals that pool seeds. The paper itself shows seed-resampled intervals are much wider ("[0.77, 0.83] against [0.49, 1.00]", p. 3; Table 26), and several claims rest on three seeds (p. 8). This does not touch the 0/1 results. It does weaken "learned state writes compose only in part" (abstract; p. 6).
- **W-E. The theory is modest.** The paper says itself that "the bound is elementary" (p. 5). DMD/DFT and harmonic-plane geometry are known. All reviewers rate the contribution as mainly empirical.
- **W-F. Stale text contradicts the main results.** I confirmed this. p. 98 says "The second decoder-only family could not be tested ..." and "The decoder-only evidence therefore rests on one model and one domain", which contradicts Table 2 and Section 3 (four decoder-only models, two domains). This matters more than a typo would in a paper whose selling point is bookkeeping. p. 111 says every number is a macro checked by a build script.

### 3. Disagreements and my judgement

1. **Is D, the step-1 disagreement, a substantive check or close to definitional?**
   - r2 (W2) calls "D flags instruction writes" close to a restatement of the definition. r3 (W7) calls its practical value modest. r1 lists D among the findings and does not question it.
   - **My judgement: r2 is largely right.** An instruction write is identified by the slot reading as the source while the decoder outputs the target (p. 3: "The edited slot reads as the source state"), and D measures exactly that disagreement (p. 3). So the perfect separation of the 66 vs 82 cells (p. 6) separates two training objectives; it does not test whether D predicts composition.
   - The paper concedes the limits: "250 of the 349 passing units of trained editors do not compose" (p. 6). D also catches probe-trained instruction writes "in only 2 of 18 cells" (p. 6). And it needs the clean encodings of every candidate state (p. 7).
   - D remains a legitimate mechanism diagnostic. Claim (iii) should be framed that way, not as a composability check.
2. **Is the "instruction write" more than an off-manifold input that the decoder accepts?**
   - Only r3 (W2, Q3) raises this; r1 and r2 accept the mechanism account.
   - **My judgement: r3's point is fair.** The paper's own numbers describe an off-span perturbation ("at least 0.98 of its write outside the span", p. 3). The paper also labels the instruction reading "an interpretation" (p. 3).
   - I do not count this as a soundness flaw. It narrows the novelty claim, and the authors should say what "instruction" adds beyond the subspace-patching illusion they cite.
3. **Which missing control matters most?** The reviewers propose different ones.
   - r1 (W2) asks for a learning-rate / update / L2-weight sweep. I checked: only the constant vector had its learning rate chosen on dev (CV-best, p. 60; Table 39: "All use AdamW with learning rate 0.001 (CV-best: 10× or 100×, chosen on dev)"). C1, C3 and C3-U4 were never swept, so r1 is right that "compose only in part" cannot yet be separated from under-optimisation.
   - r2 (W6) asks for a target-free on-manifold regulariser. The "regularized C1" controls exist (p. 84), but they are a norm penalty and noise, not an on-manifold penalty. So r2's request is not met either.
   - r3 (W8) asks for C1 trained with its update projected onto the clean-code span S. In the paper the projection is applied only post hoc to C1 (Table 23) and in training only to the state-supervised editor (SS-P).
   - **My judgement: r3's control is the most informative single experiment.** Its outcome matters either way. If C1 composes, the paper gains a remedy that needs the span but not the next state's encoding, which is closer to the motivation. If C1 still fails, the claim that state targets are needed becomes stronger. r2's request is a broader version of the same experiment. r1's sweep is the cheaper, necessary robustness check for the "in part" claim.
4. **Does the abstract overgeneralise?**
   - r2 (W6) objects to "every editor form, write location, constraint and model that learned the step from the identity" (p. 1): it conditions on admission, and "every" covers a finite list trained with one optimiser setting. r1 (W2) makes a related point. r3 does not raise it.
   - **My judgement: I agree with r2 and r1.** The sentence should read "every ... that we tested". The admission conditioning should be stated in the abstract or in Section 3.
5. **Points raised by only one reviewer, which I checked.**
   - **Table 11 coverage (r3, W5): confirmed.** p. 3 says "the 24 conditions removed or demoted". Table 11 (p. 50) covers "the 17 locked conditions of v1-v9". The claim table entry CL37 (p. 43) says "Seventeen locked conditions were removed or demoted". The remaining seven decoder-only pre-check removals are described only in prose (p. 15; D.6/D.7).
   - **Reference to the review history (r2, W7): confirmed.** p. 82: "The fifteenth round took up three requests of two external reviews". This is not de-anonymising, but it is inappropriate in a submission and should go.
   - **Reproducibility (r3, W9): valid.** p. 111 promises release "with the camera-ready version". With 476 locked entries, an anonymised archive at review time would materially help.
   - **Readout-indexed steering (r1, Q4): confirmed.** It appears in Table 1 as "confirmed" (p. 4), and App. G (p. 108) shows it is oracle-indexed: "at each step the locked readout gives ŷ". It should be explained in the main text or removed from the main results table.

### 4. Issues most likely to lead to rejection (ranked)

1. **Limited significance: a toy reconstruction setting, and remedies that need oracle clean encodings (W-A).**
   - *New experiments:* at least one setting where an edited latent feeds further computation and no next-state encoding is available at test time, for example a Coconut-style latent step, a KV-cache handoff between two models, or an in-context state-tracking prompt in a decoder-only model. The authors would show there whether decoder-trained edits write instructions, and whether D still flags them. A target-free remedy (r3's span-projected C1, or r2's unlabeled-span or manifold penalty) would partly address this even without a new setting.
   - *Writing:* reframe the paper explicitly as a controlled diagnostic study. Narrow the abstract and introduction claims about latent reasoning, KV caches and encryption. State plainly in the main text that every composing construction and every check needs clean candidate encodings.
2. **Main text not readable as an argument (W-B, W-F). Fixable in writing, but the revision is large.**
   - Restructure around the three findings.
   - Use one status marker, kept in the tables.
   - Add a notation box and use descriptive editor names.
   - Fix one population per claim.
   - Define the readout, the freeze test and Proposition 3 before use, or drop them from the main text.
   - Rewrite the Table 2 caption so it can be read on its own.
   - Explain or remove the oracle rows of Table 1.
   - Remove the stale p. 98 paragraph and the p. 82 review reference.
   - Reconcile 24 vs 17 removed conditions.
   - Make the Mistral run provenance explicit.
3. **Novelty narrower than the framing (W-E; disagreements 1 and 2).**
   - *Writing:* C1's failure is "permitted" by its objective (p. 3). D is near-definitional for instruction writes. Proposition 1 is elementary. The rank-N-2 explanation was "measured after the first simulation missed" (p. 6). The authors should claim (a) the empirical instruction-vs-state distinction together with its exhaustive ablation, (b) the rank threshold actually being attained by real codes, and (c) long-chain fragility. D should be presented as a mechanism diagnostic.
   - *New experiments:* would raise novelty. Examples are a prospective test of the measured-spectrum account on held-out combinations or attributes (r2, Q5), and evidence that separates "instruction" from "off-manifold input the decoder accepts" (r3, Q3).
4. **The "learned state writes compose only in part" claim is under-supported (W-D; disagreement 3).**
   - *Writing:* make the seed-then-world intervals the primary intervals in Tables 1-2 and the text wherever seeds disagree.
   - *New experiments:* at least 5 seeds for the C3-U4 / SS / SS-P cells. Add a modest sweep of learning rate, updates and L2 weight on two combinations to rule out under-optimisation.
5. **Inferential framing of the lock (W-C). Writing only.**
   - Remove the 101/22/72 tally from the abstract and introduction.
   - For each headline claim, list the independent confirmatory tests and flag those that were adaptive, re-used worlds, or replicated dev results.
   - State in the main text that the pre-check removal excluded conditions that later failed.
   - Qualify "every ... form" in the abstract (disagreement 4).

### 5. Points a rebuttal could clear up quickly

- Confirm that the p. 98 paragraph is stale, and state which Mistral run (with or without control tokens) every main-text Mistral number comes from (r1 Q5; r3 Q6).
- Reconcile "24 conditions" (p. 3) with Table 11 and CL37 ("17"), and point to where the other seven are tabulated.
- Explain the status of "Readout-indexed steering" in Table 1: is it an oracle construction, and why is it among the main results (r1 Q4)?
- Give seed-resampled intervals for the learned-editor claims of Section 4 and say which remain decisive (r1 W5; r2 Q4; r3 Q5). Table 26 already has most of these numbers.
- Clarify whether the clean-code span S used by SS-P needs labelled state encodings or could be estimated from unlabeled sentences (r2 Q2).
- Say whether any C1 learning-rate or update variants were run beyond CV-best (r1 Q1).
- Explain whether whole-sentence exact match conflates slot failure with context drift (r2 Q6). Explain the sensitivity to the edited layer in the decoder-only models (r2 Q7).
- Confirm that an anonymised code and record archive can be provided to reviewers (r3 W9).
- Count how many of the 195 decided verdicts are on distinct questions, and which fresh, non-dev-replicating tests carry each headline claim (r1 Q6).

### 6. Provisional recommendation

**Weak reject.**

The reviewers agree, and I concur after checking the disputed points, that this is a careful, exact and unusually transparent empirical study of a real gap in how representation edits are evaluated. The C1 instruction-write result and the attained N-1 rank threshold are solid.

Acceptance at ICML is held back by three things:

- **Significance.** The results are shown only on a single-token reconstruction task. Every composing remedy and every check needs clean encodings that the motivating pipelines do not have, and the paper says so itself (p. 8).
- **Narrow novelty.** C1's failure is permitted by its objective, the D diagnostic is near-definitional, and the bound is elementary.
- **Presentation.** The main text cannot yet stand alone, and it contains stale statements that contradict the results.

The presentation and framing issues are fixable in writing. The significance issue needs at least one new experiment: either a setting without oracle next-state encodings, or a target-free remedy such as the span-projected C1 control. A convincing result on either in the rebuttal would move this paper to borderline or weak accept.
