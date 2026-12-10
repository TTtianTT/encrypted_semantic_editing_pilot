# REVIEW_LOG（对抗审稿与发现的问题；由负责人决定处理）

## 2026-11-25，替换引言时发现的问题（Claude Code；引言措辞未改）

按阶段 2 指令，用 `01_intro_draft.tex` 替换引言，只修宏名与引文键。以下问题未改动原文，请负责人决定。

1. **"All editors in our main experiments are rank-limited affine maps"（第 2 段）**：
   - CE 与状态监督编辑器（C1、C3、C3-U4）和闭式算子（RRR-r）都是低秩仿射映射，代码已核实。
   - 绑定单元的注意力编辑器（Att1、Att2、Att2L、OR）是非线性的，而"范围"段又提到绑定。
   - 建议：要么写明"main experiments"不含绑定，要么改成"all editors outside the binding experiments"。
2. **`\CLoneVfiveBaseMin`（"composes for 2N steps on every backbone and domain"）**：
   - 宏取自 v5 G5-0：两个骨干、10 个模板 0 的（骨干，域）组合，全部 1.00。
   - v5 的多句式全序列 RRR-16 不在其中，它在训练句式的 dev 上就失败了。
   - "every backbone and domain" 在模板 0 的范围内成立。是否加"for the fixed-template domains"，请定。
3. **`\CLthirteenHundredMax`（"none of the editors we trained composes over 100 steps"）**：
   - 宏按指令取 Att2L-U8 8 个 seed 的最大 R\_100，为 0.06。
   - v7 中 Att2L-U4、Att1-U8 与 OR-U8 也跑了 100 步，R\_100 都是 0，所以这句话对 v7 的全部绑定编辑器成立。
   - v5、v6 更早的编辑器（Tok-U、Att1-U、Att2-U、OR-U4）没有跑到 100 步，但它们在 12–30 步内就已衰减。
   - 宏只覆盖 Att2L-U8，与"none of the editors"字面上不完全对应。
4. **CL7 的"smallest one-step energy"**：
   - 宏 `\CLsevenSoneSmallestAll` 统计的是"按平面计的一步变化 s\_1 最小"（13/13）。
   - 附录 C 的命题 2 改为按每个维度的能量排序。基频是二维平面，两种排序只在与一维 Nyquist 平面比较时才可能不同。
   - 引言的说法在数据上成立；如需与命题 2 完全一致，可写"per dimension"。
5. **§9（绑定）的结构**：计划 A4 的新结构把绑定单列为 §9；目前绑定仍在 §8"Scope"中，引言引用 `Section~\ref{sec:scope}`。若拆出 §9，引言中的引用需要一并改。
6. **第 1 层注意力**（仅供 §9 参考，不影响引言）：
   - 指令中的"0.89–1.00"是我在简报中只列出的 3 个 seed 的值。
   - 全部 8 个 seed 中有 7 个在 0.89–1.00；seed 45（表现最差，R\_30 = 0.08）的第 1 层完全不看名字。
   - §9 已据此写成"8 个 seed 中有 7 个"，区间按撑过 30 步的 seed 计算。

## 2026-11-25，第一轮对抗审稿

- **方式**：PLAN v7 A6。新开的审稿代理（general-purpose 子代理，冷启动）只拿到 `paper.pdf`（commit 564bc34 的编译结果，22 页）与 `claims.yaml` 两个文件的副本（`paper/local_review/round1/`）。按 ICML 审稿表审稿，并逐处做指令第 4 节的三项检查。
- **限制**：审稿人说明 PDF 渲染工具不可用，正文与图中标注是从 PDF 内容流中解析的，看不到曲线本身。
- **结论**：3/10，置信度 4/5。
- 审稿全文为英文，下面原文照录；其后是逐条回应。

### 审稿原文（照录）

# Review: "Decodable Is Not Composable: What Latent Edits Must Write and Preserve" (round 1)

*Reviewer note on method.* The Read tool could not render the PDF because poppler is not installed. I therefore pulled the text of all 22 pages out of the PDF's content streams, along with the axis and legend labels inside the embedded figures, and decoded the CMSY math glyphs (≤, ≥, ±, −). I could not see the plotted curves themselves. Figure comments rest on captions and embedded labels only. I opened no files other than the two named.

## 1. Summary

The paper studies whether latent edits applied to the encoder states of frozen encoder–decoder models (BART-base, T5Gemma 2B–2B) **compose**, meaning that k applications move a cyclic attribute (weekday, month, …) by k steps. The setting is synthetic, single-template sentences with one single-token "slot". It reports four main findings:
- A rank-16 affine editor trained through the decoder (C1) succeeds at step 1 but fails at step 2. The authors argue it writes an "instruction" rather than a state, while closed-form reduced-rank regression (RRR-16) composes.
- The slot carries a Fourier code. Least squares drops the slowest ("fundamental") plane first, which produces predictable frozen-plane failure signatures, and reserving rank for that plane (FF-r) repairs rank-deficient operators on T5Gemma.
- A latent-only readout predicts chain success better than a naive step-1 rule.
- Results transfer partly to held-out templates. Binding edits do not compose over 100 steps.

The paper rests on seven (or six, see below) "preregistered rounds" with a claim ledger.

## 2. Strengths

- **A clean, exactly scored testbed.** Composition can be measured unambiguously, and "decode only to score" is a sensible protocol.
- **Controlled comparison.** All main editors share the same function class (rank-limited affine residual maps), so differences really are about the fitting objective. This is the right control for the "instruction vs state" story.
- **A concrete, falsifiable mechanism.** Frozen-plane surgery makes mirror-image predictions (one-way fails, alternating survives, revival at t = N), and these were confirmed in 8/8 locked cells.
- **Unusual transparency.** Failed, mixed and non-evaluable predictions are listed. Design flaws of earlier rounds are itemised (Appendix A). Non-replication of the round-6 binding result is reported openly, and so are data contamination (v2) and duplicated editors (v6).
- **A practical, if modest, result.** FF-r turns T5Gemma rank-deficient RRR from R_2N ≤ 0.61 to 1.00 in 4/4 locked cells.
- **Honest negative results** on binding, on predictor over-estimation, and on Proposition 4.

## 3. Major comments

**M1. Significance and external validity (Intro, Sec. 3, Sec. 8 "Other limits").**
- The motivation cites homomorphic-encryption inference, KV-cache communication and continuous latent reasoning. The experiments, however, use synthetic templates, single-token cyclic attributes, two small encoder–decoder models, greedy decoding and rank-16 affine maps.
- None of the motivating systems edits a cyclic attribute with a learned affine map and re-applies it.
- The reader is left unsure whether any conclusion transfers. Three gaps stand out:
  - decoder-only models;
  - multi-token or non-cyclic attributes;
  - natural text.
- Even within the testbed, the full-sequence RRR-16 already fails on multi-template data (Sec. 8). The "composes on every backbone and domain" result is therefore fragile under a mild move toward realism.
- *Resolution:* at least one decoder-only model and one non-synthetic or multi-token setting (the v8 TODOs), plus a discussion that ties the findings to an actual undecoded-pipeline use case.

**M2. The central contrast is close to a strawman (Sec. 4–5).**
- C1 is trained only to make the decoder emit the target after one step. Nothing in its objective asks the output to stay in the encoder's distribution, so failure at step 2 is expected.
- RRR is fitted on (E(x), E(x+1)) pairs, so it maps encodings to encodings by construction.
- "Decodable is not composable" is therefore largely a restatement of the training objectives.
- The more interesting question is why CE plus longer unrolls (U4) learns a step counter. That is shown only up to S = 4, with no horizon sweep.
- *Resolution:*
  - frame the C1 result as the expected baseline;
  - add CE-only editors trained with longer and randomised horizons (U8/U16/random S);
  - add cycle-consistency or re-encoding objectives;
  - add a stronger state-free baseline such as the mean-difference steering vector (see Sec. 6 of this review).

**M3. The "instruction" evidence partly contradicts the authors' own erratum (Intro p.1; Sec. 5; Appendix A "v2, S1b … N1").**
- The intro says the CE editor "writes nearly the same vector whatever the source state (median cosine 0.986)". Appendix A states that round 2's "N1 assumed that a high write cosine implies a near-constant write, which is false (ERRATUM of v3, item 5)".
- The paper keeps using exactly that inference in the intro and Sec. 5.
- "Orthogonal to the canonical write (0.003)" has no null. In a d ≈ 768 or larger space, near-zero cosine is the default for unrelated vectors.
- The probe result (source state read at 1.00) shows source information remains. It does not show the target state is absent; no probe for the target is reported.
- *Resolution:*
  - report write norms and variance across sources, not only cosine;
  - add a random-direction null for the 0.003;
  - report a target-state probe;
  - drop or qualify "nearly the same vector".

**M4. The "Fourier code" claim is under-specified and partly tautological (Sec. 6 "Harmonic planes"; Intro p.1–2).**
- N centred points always decompose exactly into the ⌊N/2⌋ DFT "planes". Saying the representations "lie in a few harmonic planes" is therefore true of any N points.
- The substantive content is that each plane is a rotation: u_k ⟂ v_k, with equal norms. No circularity or ellipticity statistic is reported.
- The paper also gives no variance-explained figure for the slot code in the top planes versus the full centred span, and no comparison with a non-cyclic control.
- The scrambled-order result (Sec. 8: composable at r* = 16 instead of N−1) suggests the Fourier structure is not what makes composition possible. That sits uneasily with the contribution wording "what composable low-rank edits **must** preserve".
- *Resolution:* quantify circularity per plane, add a non-cyclic or random-label control, and soften "must".

**M5. The latent predictor is weaker than the framing suggests (Intro "Predicting composability without decoding"; Sec. 7).**
- **Weak naive baseline.** The naive rule ("succeeds iff step 1 decodes") is predictably bad: all CE cells succeed at step 1 and then fail.
- **Majority reference nearly matches it.** A per-cell majority reference reaches 0.889/0.909, against 0.922/0.959 for the predictor. Most of the predictor's value is therefore at cell level. The per-world refinement adds only about 3–5 points, and its CI is not reported.
- **"Without decoding" is not quite true.**
  - The vote weights are fitted by maximum likelihood on *decodable dev probes*, so the decoder is used for calibration. The equal-weight result helps, but it is exploratory.
  - The step-1 disagreement D, presented under the same heading, requires decoding step 1.
- **Systematic over-estimation.** Errors are 6,601 over-estimates against 2,656 under-estimates, and 482 vs 27 on unseen templates with T5Gemma. The round-7 attempts to fix this failed (Q21 H-nofix).
- **Unclear unit of agreement.** The intro says "of worlds", Sec. 7 says "(world, cell) pairs", and the Table 2 caption restricts to state-supervised cells.
- *Resolution:*
  - report agreement with CIs against the majority reference, with per-cell and per-world numbers separated;
  - add a simple learned baseline on cheap latent features;
  - state the calibration dependence plainly;
  - fix the unit of analysis;
  - move D out of the "without decoding" heading or qualify it.

**M6. The D test is validated against training-family labels, not against an independent measure of "instruction writing" (Intro; Sec. 7; Fig. 5b).**
- "Separates instruction writes from state writes in all 66 + 82 cells" means D separates CE-trained from state-supervised editors. Those families were defined by objective, not by measured write type, so the test is close to circular.
- D also does not detect composability: state-supervised cells with D ≤ 0.2 include the few-update C3 editors that fail.
- Sec. 5 says round 5 "confirms the signature on all 66 CE cells: after one step the latent readout of the slot is still the start state". The locked test (L3b) checks D ≥ 0.5, not "readout = start". The 160/160 counts are two examples.
- *Resolution:* say what was actually tested, and report the fraction of CE cells whose step-1 readout equals the start state.

**M7. The preregistration bookkeeping is internally inconsistent, and the counting inflates support (Intro contributions; Sec. 3; Table 1; Appendix A; Table 3; Appendix E/G).**
- **Six or seven rounds.** The intro says "7 preregistered rounds". Sec. 3 says "six preregistered rounds". Appendix A says "six preregistered rounds, labelled v1–v6". Compute (App. E) and the directory map (App. G) cover six.
- **Table 3 is not complete.** It is said to list "every locked prediction", but claims cite predictions absent from it:
  - v3/HS2 and v3/HS3 (CL5);
  - v5/G5_0 (CL1; gates G2_0 and G7_0 appear but G5_0 and G6_0 do not);
  - v5/F1 (CL10; only F/Q16 is listed);
  - v6/P1a (CL8b).
- **Failed predictions cited as support.** Several claims marked "confirmed" in the ledger cite predictions that Table 3 lists as failed:
  - CL1 cites v1/P5 (fail);
  - CL7 cites v4/V0 (fail), yet the text says "6 of 6 in the preregistered fourth-round test";
  - CL11 cites v2/R3 (fail).
- **Double counting.** Table 1 counts sub-entries and summary rows separately: per-backbone, "new", pooled and Q-summary rows for one hypothesis. For example, round 5 has 11 L-rows for essentially one hypothesis.
- **"Decided" is ambiguous.** It does not say whether the winning hypothesis was the one the authors expected. v6 K2 "H-closure decided" later failed to replicate.
- **Forking paths across rounds.** Each round was locked, but the narrative was assembled across seven sequential rounds. Designs were changed after failures, and there was a data-driven v1 amendment. Per-round preregistration does not control selection of which results enter the story.
- *Resolution:*
  - reconcile the round count;
  - complete Table 3;
  - mark in Table 1 which entries are independent hypotheses;
  - for each intro claim, cite the decisive locked test and its verdict;
  - add a short "what was decided before seeing what" narrative.

**M8. Replicability and seeds.**
- The binding K2 result (3 seeds, R30 ≈ 1.00/0.97/0.99) did not replicate on 5 new seeds. Most headline editor results (C1, C3, C3-U4; seeds 42–44) also rest on 3 seeds.
- Round 6 reused seeds and batch sequences, so some editors were bit-identical duplicates.
- Round-2 confirmation worlds overlapped 2–12% with round-1 train/dev data. These are exactly the worlds behind CL2 (instruction evidence) and CL11 (scrambled-order operators compose in 10/10 cells).
- *Resolution:*
  - re-run the CL2 and CL11 numbers on deduplicated worlds, or show they are unaffected;
  - report seed spread (min, max) next to medians for all trained-editor results;
  - add seeds for the C1/C3/C3-U4 headline cells.

**M9. Theory is incomplete and partly contradicted by data (Sec. 6; Appendix C; Intro contributions).**
- **Proofs.** All four propositions have "[TODO: proof]".
- **Proposition 2.** Its per-dimension ranking is verified on ideal codes only. On real encodings the fundamental is the most degraded plane in only 17 of 28 cells (exploratory).
- **Proposition 4.** Under its stated first-order linear assumption, cancellation over a full cycle is a one-line identity. It is labelled a "Proposition" yet its empirical tests failed.
- **Overclaims built on this.** The intro says least squares "therefore drops it first", and the contributions say the paper "derive[s] the rank bound and the freeze signatures".
- *Resolution:* supply the proofs, state Prop. 2's real-data match rate in the main text, and replace "drops it first" with the measured frequency.

**M10. Generality of "state supervision makes editors compose" (Intro p.1; Sec. 5; Fig. 1a; App. E).**
- Only C3-U4 is confirmed (CL4: "confirmed (C3-U4); exploratory (training length)").
- One-step C3 trained with the default 600 updates (App. E) composes on weekday but **not on month**: 0.35 at 900 updates, and 1200 are needed.
- Fig. 1(a) nonetheless labels the composing bottom edit "state write (RRR-16 / C3)".
- The "unconverged" criterion was abandoned because it does not separate outcomes. That means there is no principled stopping rule for C3.
- *Resolution:* restrict the claim to C3-U4, fix the Fig. 1(a) label, and give a convergence criterion that predicts composability, or state that none exists.

**M11. Readability (Secs. 7–8 especially).**
- Section 7 is a dense list of internal codes and round numbers: R-B, PUSH/PROJ/CTX, "fifth round", "unit D", "F_empty", "R4-B unstable", "cells", "worlds".
- Readers cannot reconstruct the experimental design from the main text.
- Directory names are off by one relative to round names (v2 = composability_mechanisms_v1).
- *Resolution:* add a glossary or table of experimental units, use descriptive names instead of round numbers in the main text, and move bookkeeping to the appendix.

## 4. Minor comments

1. **Macro artefacts.** Phrases such as "step-1 success at least 1.00", "R_2 is at most 0.00", "R_2N ≥ 1.00" and "C1-U4 R_2N ≤ 0.00" (Intro, Sec. 4, Sec. 5) are awkward. Write "= 1.00" or "1.00 in every cell".
2. **Table numbering.** Sec. 3 introduces Table 1 (prediction counts), but the main-results table is Table 2, with the caption "generated by …/table1.py". Make the numbering consistent.
3. **Empty Appendix D.** "D Supplementary figures" is an empty heading; Figures 7–10 float elsewhere.
4. **Unclear denominator.** "The threshold is sharp on 4 domains of the second round" (Sec. 6) gives no denominator.
5. **Gate notation.** "G·-0" (App. A) renders as an unreadable symbol.
6. **Table 2 binding row.** "median R30 (8 seeds) 0.98" has no ledger macro in CL13. Please add one, plus the min across seeds.
7. **Fig. 2 caption.** It says "Rank-deficient RRR on BART month"; the embedded labels show RRR-8/9/10. State the ranks in the caption.
8. **Mixed number formats.** "R_6 = 0.80" (Sec. 8) uses ledger macro CLthirteenBtwo = "B/B2/max", which mixes ".2f" and ".3f" precision across the paper. Unify.
9. **Ambiguous framing.** "Editors trained in that round … are predicted equally well (0.982 and 0.976)" reads as "equally" while the numbers are higher. Also give cell counts; "new" cells may be easier.
10. **Missing confidence intervals.** World-cluster bootstrap CIs are promised (Sec. 3), but most numbers, including all intro numbers except none, lack CIs. At minimum give CIs for the predictor agreements and the R_2N medians.
11. **Notation drift.** "R_k" (trajectory) and "A_t" (per-step) are both plotted. Fig. 8 uses A_t while the text cites R_2N.
12. **Unexplained figure symbols.** "F{1}" and "F¬1" appear in figures but are not defined in the main text.
13. **Wording.** "Symmetry is not necessary" (Sec. 8) should say "translation-symmetric ordering of state words is not necessary for closed-form operators".
14. **Motivating citation.** Ref [1] (THE-X, homomorphic inference) does not pass latent states between components in the sense used here. Choose a closer motivating example or explain the link.
15. **Missing related work.** Engels et al. [2] already performed interventions on circular representations. When the related-work section is written, compare explicitly.

## 5. The three issues most likely to cause rejection

1. **Limited significance and external validity (M1, M2).** A synthetic, single-token, cyclic-attribute setting on two small encoder–decoder models. The headline contrast largely follows from the training objectives (a one-step CE editor is not asked to stay on-manifold; RRR is fitted on-manifold by construction).
2. **Evidence and bookkeeping inconsistencies that undercut the "preregistered" selling point (M3, M7, M8):**
   - six vs seven rounds;
   - an incomplete "complete" prediction table;
   - claims marked confirmed that cite failed locked predictions (v1/P5, v4/V0, v2/R3);
   - the erratum-contradicted cosine inference in the intro;
   - contaminated round-2 worlds behind CL2 and CL11;
   - a 3-seed result that failed to replicate.
3. **The predictor contribution is weak relative to its framing (M5, M6).** Gains over a per-cell majority reference are small, the naive baseline is a strawman, decoder calibration and step-1 decoding are used despite the "without decoding" framing, there is systematic over-estimation that could not be fixed, and D validates against training-family labels.

## 6. Missing baselines or comparisons

- **Mean-difference steering vector** (ActAdd / representation-engineering style; the "canonical write" averaged over worlds) applied repeatedly. This is the most natural baseline for the editing literature the intro cites.
- **Existing low-rank representation-editing methods**, such as ReFT/LoReFT-style interventions, trained with one-step and multi-step objectives.
- **Decode-and-re-encode** at every step, as an upper bound and as the realistic alternative when decoding is possible.
- **Manifold projection or "snapping"** after each step: nearest canonical encoding, or projection onto the span of clean codes. This is the obvious fix suggested by the paper's own analysis and is not tried as an editor (PUSH/PROJ are used only as diagnostics).
- **An explicit rotation-in-harmonic-planes editor**, the analytic operator implied by the Fourier account. It would test whether the account is sufficient.
- **Longer and randomised-horizon CE unrolls** (U8, U16, random S) without L2, to test whether the step-counter shortcut is horizon-specific.
- **Full-rank linear and nonlinear (MLP) editors**, to separate fitting objective from capacity.
- **A random-direction null** for the 0.003 cosine, and a **target-state probe** next to the source-state probe.
- **Predictor baselines:**
  - a per-cell majority reference with CI on the difference;
  - logistic regression on cheap latent features such as step-1 slot distance and norm;
  - a step-1-latent-readout-only rule.
- **Decoder-only backbones and natural text** (acknowledged TODO).

## 7. Possibly overstated claims

1. "it writes nearly the same vector whatever the source state (median cosine 0.986)" (Intro; Sec. 5).
   - The paper's own Appendix A records the v3 ERRATUM that a high write cosine does not imply a near-constant write.
2. "A closed-form operator of the same rank … composes for 2N steps on every backbone and domain (R_2N ≥ 1.00)" (Intro).
   - The number covers only one-way *plus* chains on the 10 single-template (backbone, domain) combinations of round 5.
   - Sec. 8 says the full-sequence operator "failed on the training templates already" in the multi-template setting.
   - Binding domains are excluded.
3. "adding a target for the state itself makes the editors compose (Section 5)" (Intro).
   - Only unrolled C3-U4 is confirmed. One-step C3 at the default 600 updates does not compose on month (0.35 at 900).
4. "Least squares therefore drops it first when rank is scarce" (Intro).
   - On real encodings the fundamental is the most degraded plane in only 17 of 28 cells (App. C, exploratory), and Prop. 2 has no proof.
5. "it has the smallest one-step energy in 13 of 13 backbone–domain combinations" (Intro).
   - 7 of the 13 are exploratory (round 3).
   - The locked fourth-round prediction V0 is listed as **failed** in Table 3.
   - The 13 "combinations" pool two rounds and may not be distinct combinations.
6. "the result is a failure pattern we predicted before each confirmation run" (Intro).
   - On held-out templates the frozen-fundamental alternating test failed on weekday (v6 M3), so not "each".
7. "Because composability is a property of the latent trajectory, it can be predicted without running the decoder" (Intro).
   - The vote weights are fitted on decoded dev probes.
   - The predictor over-estimates systematically (6,601 vs 2,656), and the attempted fixes failed.
   - The companion D test decodes step 1.
8. "A single comparison at step 1 … separates instruction writes from state writes in all 66 … and 82 … cells" (Intro).
   - The ground truth is the training family, not an independent measure of write type.
9. "The fifth round confirms the signature on all 66 CE cells: after one step the latent readout of the slot is still the start state" (Sec. 5).
   - The locked test L3b checks D ≥ 0.5, not readout = start.
10. "The edited latent therefore does not encode the target state; it encodes an instruction that the decoder executes once" (Sec. 5).
    - No target-state probe is reported. Absence is inferred from cosines and a source probe.
11. "We identify what composable low-rank edits must preserve" (Contributions).
    - The evidence is surgery and correlation, which shows sufficiency at most.
    - Scrambled orderings compose at a different rank, so the claimed necessity is not shown.
12. "derive the rank bound and the freeze signatures this implies" (Contributions).
    - All proofs are TODO.
13. "Every result comes from 7 preregistered rounds" (Contributions).
    - Many reported results are explicitly exploratory or post-hoc (Sec. 5 training length, Sec. 7 error analysis, the equal-weight readout, the binding mechanism).
    - The text elsewhere says six rounds.
14. "on clean inputs the decoder reads the state from the slot only" (Sec. 7).
    - It rests on dev swap probes of one kind.
    - The same section reports context repair restoring 0.53 of new cases, which the locked rule classed as unstable.
15. "The editors under-write the state" (Sec. 7).
    - Stated as fact although the preregistered rule classified the R4 result as unstable.
16. "reserving it fixes rank-deficient operators" (Sec. 6).
    - Confirmed only on T5Gemma (4 cells); partial on BART.

## 8. Required checks

### a(i). Residual positive statements that binding edits compose

- **Intro:** none. The intro states "none of the editors we trained composes over 100 steps (R_100 ≤ 0.06)". This is correctly negative, though see 8b on scope.
- **Table 2 (main results), row "Binding (bind3), two-layer editor, median R30 (8 seeds) 0.98":**
  - **Borderline.** It reads as a success.
  - It hides that 3 of 8 seeds fall below 0.90 at step 30.
  - The decay row directly below (max R_100 0.06) partly offsets it.
  - The 0.98 has no macro in claims.yaml (CL13).
  - Suggest replacing it with "seeds with R30 ≥ 0.90: 5/8" or adding the min.
- **Table 3 (Appendix A):**
  - **Residual positive.** The rows "v6 K/K2 H-closure decided" and "v6 K/Q17prime … K2 H-closure … decided" list H-closure as decided, with no annotation that it did not replicate in round 7.
  - Add a footnote or "not replicated" marker.
- **Sec. 8 "Binding":** balanced. "survives 30 steps on 5 of eight seeds … but every seed decays by 100 steps", the non-replication of the round-6 three-seed result, and the oracle decay are all stated.
- **Appendix A design flaws, "v6, K2":** correctly negative.
- **Figure 9 and Figure 10 captions:** neutral. The Fig. 10 caption explicitly says "The write error grows steadily rather than contracting."
- **Appendix E:** describes the binding editors only, with no outcome claims.

### a(ii). Statements that the predictor's over-estimation can be corrected or fixed

- **No location found** that claims the over-estimation can be corrected.
- **Sec. 7 "Why the predictor over-estimates":** correctly states that "adding margin and off-manifold checks … does not help … the checked predictor reduces to the slot readout".
- **Sec. 7, context term:** "a context term calibrated on these probes receives weight zero and cannot change any prediction" is correctly negative.
- **Possible misreading, Sec. 7:** "placing the slot at the correct in-plane position … (PUSH) restores decoding in 0.98 … and 0.95". This is a repair of the *latent*, not of the predictor, but a reader could take it as a fix. Suggest an explicit sentence: "these repairs are diagnostics and do not yield a better predictor".
- **Not about the predictor:** "reserving it fixes rank-deficient operators" (Sec. 6) concerns operators.

### a(iii). Proposition 4 treated as established

- **Sec. 8 "Alternating chains on unseen templates":** correct. It "fits the training templates … (exploratory) but not the held-out ones …, so we keep it as an unconfirmed explanation."
- **Appendix C, Proposition 4 header:** correct. "(one-cycle cancellation; not confirmed)" and "It remains an unconfirmed explanation."
- **Appendix C body:** mis-characterisation. "its preregistered tests on held-out templates were **mixed**" understates the outcome. The ledger (CL16) records A2 and A3 as **failed** and Q22 as "only A1". "Mixed" should become "failed (A2, A3); only the drift asymmetry A1 was confirmed".
- **Appendix C body:** "The statement holds exactly on ideal codes" is asserted while the proof is TODO. Under the linear-error assumption it is a trivial identity, so it is better presented as such.
- **Intro, Table 2, captions:** no mention, so nothing treats Prop. 4 as established.

### b. Introduction numbers vs claims.yaml meaning

| # | Number in intro | claims.yaml macro and meaning | Match? |
|---|---|---|---|
| 1 | "step-1 success 1.00 on BART-base" | CLoneVfiveCOneRoneMin: v5 L, **BART** C1v1 cells (one-way paths), min step-1 decoded success | **Yes.** The backbone is stated. The restriction to one-way paths of C1v1 cells is unstated but harmless. |
| 2 | "R_2 = 0.00" | CLoneVfiveCOneRtwoMax: v5 G5-0, v1 C1 R_2, **BART weekday/month × 3 seeds**, max. Alternatively CLoneVoneCOneRtwoMax: v1 C1, max over domains × seeds (BART). | **Partial.** BART only, and in round 5 only weekday/month. The sentence is generic ("no world is correct"). T5Gemma C1 is not covered by any intro macro (it appears only in Table 2). |
| 3 | "composes for 2N steps on every backbone and domain (R_2N ≥ 1.00)" | CLoneVfiveBaseMin: v5 G5-0, base operator **plus** R_2N, min over 10 (backbone, domain) | **Partial / no.** Plus path only; "every domain" means the 10 round-5 single-template combinations. Multi-template full-sequence RRR fails (Sec. 8) and binding is excluded. "≥ 1.00" should be "= 1.00". |
| 4 | "median cosine 0.986" | CLtwoWriteCosSource: median cosine of writes across source states (round v2) | **The number matches its definition.** The inference "nearly the same vector" contradicts the v3 ERRATUM in Appendix A. Backbone and domain scope are not stated. |
| 5 | "orthogonal … (0.003)" | CLtwoWriteCosCanon: median cosine with the canonical write | **Yes.** No null baseline. |
| 6 | "linear probe still reads the source state (1.00)" | CLtwoProbeSource: M3/median_source, note null | **Yes, probably** (no note in the ledger). Scope unstated. |
| 7 | "13 of 13 backbone–domain combinations" | CLsevenSoneSmallestAll / CLsevenCellsAll: "v3 7/7 (exploratory) + v4 V0 6/6 (confirmatory)" | **Partial / no.** It pools exploratory and confirmatory cells while the following sentence implies everything was predicted. It counts cells across rounds, which may not be distinct combinations. The locked V0 is "failed" in Table 3. |
| 8 | "from at most 0.61" | CLtenRRRMax: max RRR-r R_2N over the F cells (claim "confirmed (T5Gemma)") | **Yes.** The sentence says T5Gemma. |
| 9 | "to 1.00" | CLtenFFMin: min FF-r R_2N | **Yes.** |
| 10 | "in all 4 evaluable cells" | CLtenCells: F/Q16/n = 4 | **Yes.** "Evaluable" is not a ledger term but is harmless. |
| 11 | "0.922 (BART-base)" | CLeightAgreeBart: L/per_backbone/bart/L1/latent | **Partial.** The intro says "of worlds"; Sec. 7 says "(world, cell) pairs"; the Table 2 caption restricts to state-supervised cells. Fix the unit. |
| 12 | "0.959 (T5Gemma)" | CLeightAgreeTfive | **Partial,** same unit issue as #11. |
| 13 | "0.583 and 0.639" (naive rule) | CLeightNaiveBart / CLeightNaiveTfive | **Yes.** |
| 14 | "all 66 decoder-trained" | CLnineCE: L/L3/L3a/n = 66 | **Yes** for the count. The meaning of "separates instruction writes" is contested (M6). |
| 15 | "82 state-supervised cells" | CLnineState (derived) | **Yes.** |
| 16 | "one-way R_2N between 0.98 and 1.00" (held-out templates) | CLfourteenBaseHour 0.98 (BART hour-mt); CLfourteenBaseWeekday / BaseMonth / BaseTfive 1.00 (v6 M1) | **Yes.** It covers 3 BART domains and 1 T5Gemma domain (month), on multi-field templates only; the sentence is generic. |
| 17 | "none of the editors we trained composes over 100 steps (R_100 ≤ 0.06), including one given oracle routing" | CLthirteenHundredMax: v7 K5, **max R_100 of Att2L-U8 over the 8 seeds** | **No.** The number covers only Att2L-U8 on bind3. The ledger has only a median R_30 (0.04) for the oracle editor OR-U8, no R_100 for Att2L-U4 or Att1-U8, and name3/bind3fix only to 30 steps. Either restrict the sentence or add ledger macros for the other editors. |
| 18 | "7 preregistered rounds" (Contributions) | CLmetaRounds = 7: "preregistered rounds with a lock commit" (bookkeeping) | **The number matches the ledger,** but it contradicts Sec. 3 ("six preregistered rounds"), Appendix A ("six … v1–v6"), App. E compute (six rounds) and App. G (directories for v1–v6 only). |
| 19 | Fig. 1 caption "rank-16" | No macro (design constant) | **Consistent** with Sec. 3 and App. E. |

### c. Introduction claims vs locked predictions in claims.yaml

| Intro claim | Ledger claim (nature) | Locked predictions | Verdict |
|---|---|---|---|
| C1 is correct at step 1 but fails at step 2 ("decodable is not composable") | CL1 (confirmed) | v1/P5, v2/G2_0, v5/G5_0 | **Weakly supported.** v1/P5 is listed as **failed** in Table 3. v2/G2_0 and v5/G5_0 are sanity gates, and G5_0 does not appear in Table 3. No locked prediction specifically about C1 failing is shown as confirmed. |
| RRR-16 composes for 2N steps on every backbone and domain | CL1 (gates) | v2/G2_0, v5/G5_0 | **Supported only as a gate,** for plus chains in the gate's domains. The scope is overstated (8b #3). |
| CE editors write instructions, not states (cosine, orthogonality, probe) | CL2 (confirmed) | v2/M1–M3 (H-instr decided), v5/L3b (confirmed) | **Supported by locked predictions.** The cosine inference conflicts with the v3 erratum, and the v2 worlds are partly contaminated. |
| Unrolled training learns a step counter that fails past the horizon | CL3 (confirmed) | v4/U1, U1b, U2 (H-shortcut decided), v5/L4 | **Supported.** |
| Adding a state target makes the editors compose | CL4 ("confirmed (C3-U4); exploratory (training length)") | v5/L4 | **Supported for C3-U4 only.** The general phrasing is overstated. |
| The slot encodes its state as a Fourier code in a few harmonic planes | No dedicated claim (implicit in CL5/CL6/CL7) | None specific | **Not backed by a locked prediction** (and partly tautological, M4). |
| The fundamental has the smallest one-step energy in 13/13 | CL7 ("confirmed (s_1); partial (a_1)") | v4/V0 | **Weak.** The only locked prediction (V0) is **failed** in Table 3; 7/13 cells are exploratory. |
| Least squares drops the fundamental first when rank is scarce | THEORY (no predictions; numerical check / exploratory) | None | **Not supported by a locked prediction.** Prop. 2 is unproven, and real data match in only 17/28 cells. |
| Predicted frozen-plane failure pattern (one-way fail, alternating survive, revival at N) | CL5 (confirmed) | v2/R1, R2; v3/HS1, HS2, HS3; v4/V1, V2a | **Supported.** v3/HS2 and HS3 are missing from Table 3. "Before each confirmation run" overreaches given v6 M3 weekday failed. |
| FF-r makes rank-deficient operators compose on T5Gemma, only partly on BART | CL10 ("confirmed (T5Gemma)") | v5/F1 | **Supported for T5Gemma.** v5/F1 is not in Table 3, which lists only F/Q16. |
| Composability can be predicted from latents (0.922/0.959 vs 0.583/0.639) | CL8 (confirmed) | v5/L1, L2 | **Supported.** See M5 on baseline strength and calibration. |
| A single step-1 comparison separates instruction writes from state writes (66/82) | CL9 (confirmed) | v5/L3a, L3b, L3c | **Supported as family separation.** Requires decoding step 1. |
| Section 7 reports where the predictor errs | CL15 (decided/mixed; U1/U2 exploratory; P post-hoc exploratory) | v6/CT1 (failed), CT2; v7/R0–R4, U3, Q21 | **Not a positive claim;** fine as a pointer. Many of the details in Sec. 7 are exploratory or post-hoc. |
| Slot-centred operators compose on held-out templates; the predictor is less accurate on T5Gemma | CL14 (mixed: M1 H-general; M5 holds; M3, M4 not met) | v6/M1–M5 | **Supported for the operator part (M1).** The overall verdict is mixed, which the intro partly acknowledges. |
| Binding edits: no editor composes over 100 steps, including oracle routing | CL13 (decided: K5 H-slow-decay, K7 H-unrepresentable; K6 mixed; K2 not replicated; mechanism exploratory) | v5/B2, B3; v6/K1–K4; v7/K5–K7 | **Supported for Att2L-U8 (K5) and the horizon-matched oracle (K7, at 30 steps).** "None of the editors" over 100 steps goes beyond the ledger numbers. |
| Contribution: "derive the rank bound and the freeze signatures" | THEORY (no predictions) + CL5 | None for the derivation | **Not supported.** Proofs are TODO; only the empirical signatures (CL5) are confirmed. |
| Contribution: "Every result comes from 7 preregistered rounds; Appendix A lists every locked prediction" | META (bookkeeping) | None | **Not supported as worded.** Many results are exploratory, the paper says six elsewhere, and Table 3 omits v3/HS2, v3/HS3, v5/G5_0, v5/F1 and v6/P1a. |

## 9. Score and confidence

**Score: 3/10 (reject in current form). Confidence: 4/5.**

The testbed is clean, the frozen-plane mechanism is genuinely predictive, and the bookkeeping is unusually transparent. But the headline contrast largely follows from the training objectives, and the setting is far from the motivating pipelines. Several intro claims overreach their locked evidence, including confirmed claims that cite failed predictions, a cosine inference the authors' own erratum retracts, and scope-mismatched numbers. Confidence is 4 rather than 5 because I could read the figures only through their captions and embedded labels, not the plotted curves.

### 逐条回应（Claude，2026-11-25）

**处理状态**：
- **已改**：已在本轮提交中修改。
- **局限**：写入 §8 Other limits。
- **待定**：引言措辞（引言措辞由 lead 定，Claude 未动），或者需要新实验，交 lead 决定。

#### 主要意见

**M1 外部效度** · 局限 + 待定
- 局限一句已写入 §8。
- 自然文本（N 单元）、规模（G 单元与梯度）、decoder-only（D 单元）都在 v8 内。
- "管线用例"的讨论属于 discussion，由 lead 写。

**M2 核心对比近乎稻草人** · 局限 + 待定
- §8 已写明：C1 的失败是目标函数下的预期基线，本文的增量在"写了什么"和"状态必须携带什么结构"。
- 缺失的基线（均值差 steering、ReFT、U8/U16/随机视野 CE、满秩或 MLP 编辑器）已在 §8 中列为没做的比较。
- 是否补做，由 lead 定。

**M3 指令证据与勘误冲突** · §5 已改；引言待定
- §5 已改：
  - 承认高 cosine 并不排除源相关分量（引用勘误）；
  - 0.003 改为"与无关方向同量级"；
  - 注明没有训练目标状态探针。
- 引言第 38–41 行仍写"nearly the same vector … orthogonal"。**建议 lead 改为**："writes highly similar vectors across source states (median cosine …), unaligned with the change between the canonical encodings, and a linear probe still reads the source state"。
- 随机方向零基线与目标状态探针需要 v2 的写入向量。v2 当时只存了汇总量（v4 DEVIATIONS 9），因此要在已存的 v5 C1 编辑器上新算，属于探索性计算。待定。

**M4 傅里叶码近乎同义反复** · 局限 + 待定
- §8 已写：任意 N 个点都可做平面分解，内容在于哪些平面携带状态；打乱顺序在另一秩上可组合，所以这是对这些域的描述，不是普遍必要条件。
- 引言 Contributions 里的 "must preserve" 和标题里的 "Must" 待 lead 决定。我的建议：Contributions 改为 "what composable low-rank edits preserve in these domains"。标题是 lead 的决定。
- 逐平面圆度统计可从 v5 的平面拟合离线算出，属于探索性计算。待定。

**M5 预测器弱于叙述** · 部分已改，局限 + 待定
- §8 已写明以下两点：
  - 投票权重用解码过的 dev 探针校准，D 检验要解码第 1 步；
  - 多数参考达到 0.889/0.909（探索性）。
- 引言待定的两处：
  - "predicted without running the decoder" 建议改为 "without decoding the chains"；
  - "of worlds" 应为 "of (world, cell) pairs on state-supervised cells"。核对：宏 `CLeightAgreeBart` 取自 `L/per_backbone/bart/L1/latent`，与 §7 的单位一致。
- 相对多数参考的差值置信区间，以及逻辑回归基线：待定（探索性，CPU）。

**M6 D 检验以训练族为标签** · §5 已改；引言待定
- §5 已改为锁定检验的实际内容：每个 CE cell 中至少一半 world 的第 1 步读出与解码不一致，160/160 只是两个例子。
- 引言 "separates instruction writes from state writes" 建议改为 "separates the decoder-trained from the state-supervised editors"。

**M7 预注册簿记不一致** · 已改
- **轮数**：§3、附录 A、D（计算量，新增 `\CLmetaGpuVseven`）、F（目录映射，并注明目录编号比轮次小 1）统一为 `\CLmetaRounds` = 7。
- **表 3 补全**：
  - `predictions_table.py` 现在能识别 v3 的 HS2、HS3、HS4。HS4 原是平局 "tie:complete+vote"，现记为 mixed。
  - 补入 G4_0、G5_0、G6_0 的门槛文件。
  - 共 148 条。
- **K2 标注**：v6 K/K2 与 K/Q17prime 两行加注 "(not replicated in v7)"。
- **引用拆分**：claim_map 新增 `counter_predictions` 字段，失败、mixed、不可评估的预测不再记为支持：
  - CL1：P5 移入反例；
  - CL7：V0 移入反例，nature 改为 partial；
  - CL10：F1 改为 Q16；
  - CL11：R3 移入反例；
  - CL12：V2b、D1 移入反例；
  - CL13：B2、K2–K4、K6 移入反例；
  - CL14：M2–M4 移入反例；
  - CL15：CT1、R1、R3、R4 移入反例；
  - CL16：A2、A3 移入反例；
  - CL8b 的 P1a 是事后探索性分析，移入 `exploratory_sources`。
- **check.py 新增规则 3b**：每个被引用的预测都必须能在预测表中找到；作为支持的预测必须是 confirmed 或 decided；nature 为 confirmed 或 decided 的论断，至少要有一个 confirmed 或 decided 的支持预测。这条规则当场抓出了 4 处 mixed 被当作支持的引用。
- **计数表**：移到附录 A，正文表 1 即主结果表。表注说明：计数含子预测与汇总行，不是独立假设数；"decided" 是否为预期假设，见 claims.yaml。
- **"先定了什么"叙述**：未写，交 lead。

**M8 可重复性** · 已改 + 局限
- §3 已写：在 v4 中去掉重复 world 后重跑锁定分析，所有重算的判定都不变（NOTE_DEDUPE_v1/v2）。v2 的写入几何量（M1–M4 的 cosine 与探针）只存了汇总量，无法重算。
- 审稿说重复率为 2–12%，实际为 0.087–0.325（v2 confirm2）。论文中如需给出，应以 NOTE_DEDUPE 为准。
- 种子数已写入 §8 局限。加种子要用 GPU，待定。

**M9 理论未完成** · 部分已改；证明与引言待定
- 附录 C 的命题 4 改为"在线性误差假设下为恒等式；预注册检验只有漂移不对称成立，一阶抵消与逆算子两项失败"。
- 命题 1–4 的证明仍是 TODO，按计划在对话中与 lead 完成。
- 引言待定：
  - "Least squares therefore drops it first" 建议加限定，例如 "on ideal codes; on the real encodings the fundamental is the most degraded plane in most but not all cells"（17/28 是探索性结果）；
  - "derive the rank bound and the freeze signatures" 要在证明完成后才成立。

**M10 状态监督使编辑器可组合的普适性** · §5 已改；引言与图待定
- §5 已加一句：默认 600 次更新的一步 C3 不保证可组合。
- 引言 "adding a target for the state itself makes the editors compose" 建议改为 "… makes unrolled editors compose"。
- 图 1(a) 下行标签 "state write (RRR-16 / C3)"：建议改为 "(RRR-16 / C3-U4)"。这是按第 3 节规格画的，需要 lead 确认。

**M11 可读性** · 待定
- 术语表或实验单元表，以及正文用描述性名称替换轮次编号，工作量较大，建议在 lead 定稿 §7–8 时一起做。
- 目录编号偏移已在附录 F 注明。

#### 次要意见
1. **宏的措辞**：§4 已改为"最低/最高……为"。引言 "\Rk{2N}\ge\CLoneVfiveBaseMin" 建议改为 "="，待定。§5 的 "C1-U4 … at most" 仍在，下轮一起改。
2. **表号**：已改（计数表移入附录 A）。
3. **附录 D 空标题**：补充图改为 [H] 浮动，现紧跟标题。
4. **分母**：已改为 "\CLfiveRstarSharp{} of \CLfiveRstarDomains{}"。
5. **G·-0**：已改为 "G2-0 to G7-0"。
6. **绑定行**：表 1 已加 "min R_30 (8 seeds)" 一行（由 table1.py 从锁定结果生成）。
7. **图 2 图注**：已注明秩 8、9、10。
8. **数字格式统一**：未改，下轮处理。
9. **"equally well"**：已改为 "at least as well"。cell 数未补。
10. **置信区间**：未补，待定（与 M5 一起）。
11. **A_t 与 R_k 记号**：未改。
12. **F{1} 记号**：未改，下轮在 §6 定义。
13. **小节标题**：已改为 "A translation-symmetric ordering of the state words is not necessary"。
14. **THE-X 引用**：引言由 lead 定。
15. **Engels 等人**：related work 由 lead 写。

#### 第 8 节的三项检查
- **a(i) 残留的绑定正面陈述**：表 1 已加最小值行；表 3 中 K2 已注明未复现。没有其他残留。
- **a(ii) "预测器可修正"**：§7 已加一句 "These repairs are diagnostics that use the gold state; they do not yield a better predictor"。
- **a(iii) 命题 4**：附录 C 已改，见 M9。
- **b/c 引言宏与论断对照**：需要 lead 改动的引言处汇总如下（Claude 未动引言措辞）：
  1. 第 36–37 行 "on every backbone and domain (\ge)"：范围是第五轮 10 个单模板组合的 plus 链。建议 "on every single-template backbone–domain combination (=)"。
  2. 第 35–36 行 R_2 只覆盖 BART，建议加 "on BART-base"。
  3. 第 38–41 行：cosine 推断，见 M3。
  4. 第 50 行 "13 of 13"：其中 7 个是探索性的，锁定的 V0 失败（V0 同时要求 a_1 最大）。CL7 已改为 partial。**这一句必须改**，例如 "in every one of the 13 … (6 in a locked test that failed on its second condition)"，或删去。
  5. 第 51 行 "therefore drops it first"：见 M9。
  6. 第 51 行 "predicted before each confirmation run"：v6 M3 weekday 失败。建议 "before the confirmation runs, and confirmed on the training templates"。
  7. 第 59 行 "without running the decoder"：见 M5。
  8. 第 62 行 "of worlds"：见 M5。
  9. 第 63–64 行 "separates instruction writes from state writes"：见 M6。
  10. 第 74 行 "none of the editors … R_100 ≤"：宏只覆盖 Att2L-U8（REVIEW_LOG 第一部分第 3 条）。
  11. 第 82 行 "must preserve"、第 83 行 "derive"：见 M4、M9。
  12. 第 87 行 "Every result comes from …"：建议 "All confirmatory results come from …; exploratory analyses are marked"。

### 审后状态
- check.py 通过（180 个数字，规则 3b 生效）。
- 编译 23 页，无未定义引用。
- **主要意见中，审稿人列为拒稿主因的簿记问题（M7）已全部修复。**
- 其余主要意见已写入局限或交 lead。
- 引言 12 处待 lead 改。
- 需要新计算的项（M3 零基线与目标探针、M4 圆度、M5 置信区间与基线、M2 基线编辑器、M8 种子）列为待定。

## 2026-11-26，引言第 2 版并入（负责人与 Claude 修订）

- 原文照录，未改措辞。全部宏与引用键都能解析，无需修正。
- 图 1(a) 下行标签已按要求改为 "state write (RRR-16 / C3-U4)"（M10）。
- 按引言注释更新了 claim_map 的引用：
  - CL5：+ v8 N4、G3；
  - CL7：+ v8 G4（9B 上锁定确认），nature 改为 "confirmed at 9B-9B"，v4 V0 保留为反例；
  - CL8：+ v8 N5、G5；
  - CL9：+ v8 G5。
- check.py 通过；编译 26 页。
- **第二轮审稿前仍需完成的事项**：
  - 贡献 2 写的是 "prove"，命题 1–3 的证明须在附录 C 完成；
  - 第一部分第 4 条仍需注意：引言说的 "one-step energy smallest" 按平面计（v4/v8 的 s_k），命题 2 按每维能量排序，两者要在 §6 与附录 C 中对上。

## 2026-11-29，v9 并入论文（回应第一轮审稿）

v9 对应第一轮审稿意见的处理如下：
- **M2**（§5，新增四段）：steering 向量（CL20）、LoReFT 与容量（CL21）、更长或随机视野（CL22）、8 个 seed（CL24）。
- **M3、M6**（§5 写入几何，CL26，探索性）：常数写入、零基线、目标状态探针、第 1 步读出等于起点。
- **M4**（§6，CL23）：解析旋转（描述性）与圆度统计（探索性）。
- **M5**（§7，CL27，探索性）：多数参考的 CI 与学习基线。
- **M1**（§8，CL25）：decoder-only 为部分复现，只有 Gemma weekday。
- **M7**（附录 A）：时间线表。
- **表 1**：加了四行（常数 steering、按读出的 steering、LoReFT、解码后重编码）。
- check.py 通过（294 个数字，224 条预测）；编译 29 页。

**需要负责人处理**：
1. **标题**：已按 PLAN v9 第 7 节（DO 部分复现）加上 "in Encoder--Decoder Models"；"Must" 的措辞（M4）仍待负责人定。
2. **引言**：按计划第 7 节，B1 的结果（H-cancel，且 B1c 可组合）可在引言加一句；措辞由负责人定，Claude 未改引言。
3. **引用**：`wu2024reft` 的元数据按记忆填写，需要核对（`refs_verification.md` 已标注）。
4. **B2 的例外要如实写**：T5Gemma month 上的 LoReFT-C3U4 不能组合（0.00），§5 已写明。
5. **第二轮审稿之前**：仍需完成命题 1–3 的证明、相关工作、讨论与结论。

## 2026-12-03，第二轮对抗审稿

- **对象**：`paper/composability` 9ca9252（lead/round3 快进合并后），tectonic 编译，36 页。
- **方式**：按 LEAD_ROUND3.md 第 2.3 节，开三个冷启动的 general-purpose 子代理。它们都没看过写作过程，各自只拿到 `paper/local_review/round2/` 下自己那一份文件副本，并被要求不打开仓库里的其他文件。
  1. **审稿**（`review/`）：只拿 `paper.pdf`，按第一轮的要求审稿，即 ICML 审稿表：主要意见、次要意见、最可能导致拒稿的三点、缺失的基线、可能夸大的主张、打分与置信度。必查项沿用第一轮的 a(i)–a(iii)（Proposition 4 改为 Remark 1），另加 a(iv)：摘要、引言、结论与第 4–8 节是否一致。第一轮的 b、c 两项要用 claims.yaml，改由论断审计做。
  2. **数学核对**（`math/`）：只拿 `C_theory.tex`，逐行检查引理 1、命题 1–3 的证明和 Remark 1。负责人做过的数值核对没有告诉它。它在 defq 上用 srun 跑了两个小数值检查，脚本在会话 scratchpad 里。
  3. **论断审计**（`audit/`）：只拿摘要、引言、结论的 tex，以及 `numbers.tex`、`claims.yaml`、`predictions_all.json/.tex`。逐句追到 claim 与预测。
- **限制**：集群上没有 pdftoppm。审稿代理自己往会话 scratchpad 装了 PyMuPDF，用来渲染页面图像，看过全部图页；它说从图上读的数值是近似值。这一安装之前在主会话里被权限检查拒绝过，主会话没有让子代理去装。仓库没有被改动。
- **结论**：
  - **审稿**：4/10（weak reject），置信度 4/5。第一轮是 3/10。
  - **数学**：
    - 引理 1、命题 1、命题 3 (a)–(f)：按所述成立。
    - 命题 2：在间隔条件下成立。"in particular"（基频最先丢）一句有可补的缺口。
    - 第 112–115 行的叙述比 (a)–(f) 能支持的更强，有反例：N=4；以及等幅、等权、N≥9。
    - Remark 1 有一个未写明的假设：误差在后续步骤中不变地传递。
  - **论断审计**：72 句。SUPPORTED 41、SCOPE 16、STATUS 10、UNSUPPORTED 5，VALUE 与 COUNTER 都是 0。所有宏的取值都与 claims.yaml 一致。
- **正文未改**。三份原文照录在下面，由负责人逐条决定如何回应。

### Claude 的核实备注（只陈述事实，不是回应）

1. **"four models from other decoder-only families"**（审计第 1 条判为 UNSUPPORTED）：
   - v9 的 REPORT 第 4 节与 DEVIATIONS 5–7 能核实这四个模型：
     - Qwen2.5-1.5B：复述时改写；
     - OLMo-2-1B、Phi-3.5-mini：分词不过；
     - SmolLM2-1.7B：完整闸门 0.950 < 0.99。
   - Mistral-7B 因磁盘配额未下载，不计入。
   - 审计查不到，是因为 claims.yaml 与预测表里只有 SmolLM2 一条（DO/smol/weekday → not evaluable）。"four" 也没有走宏。
2. **秩超过命题 1 的界**（审稿 M2、a(iv)#11；审计第 12 条）：
   - 第 3 节写明 hour 的 N=12。引言说 T5Gemma 上 hour 要 rank 32，所以超过命题 1 的界 N−1=11 的不只是结论列出的 L-L month。
   - 审稿人从图 4 读到 T5Gemma month、hour、compass8 的普通 RRR 在 N−1 处也不组合。这些读数是近似值，我没有用数据核对。
3. **审稿 M2 的机制解释**（全序列 RRR 把秩分给非槽位 token）是审稿人的推测，没有验证。

### 审稿原文（照录）

# Review: "Decodable Is Not Composable: What Composable Latent Edits Write and Preserve in Encoder–Decoder Models" (36 pp.)

Note on method: the Read tool could not render the PDF because pdftoppm is missing. I installed PyMuPDF into the session scratchpad, extracted the text and rendered page images. I then viewed every figure page (pp. 2, 7, 10–13, 32, 33). I opened no other repository file. All figures were legible. I read values off plots only approximately, and I say so where I do.

## 1. Summary

The paper studies whether latent edits **compose**, meaning that applying an edit k times moves an attribute by k steps.
- **Setup.** Edits act on the encoder states of frozen encoder–decoder models: BART-base and T5Gemma 2B–2B, plus T5Gemma B-B, L-L and 9B–9B, and Gemma 2 2B in its residual stream. Each edit moves a single-token cyclic attribute (weekday, month, hour, compass, …) by ±1 in templated sentences and in 240 WikiText month sentences. Each step is decoded only for scoring.
- **Claim 1: instructions, not states.** Editors trained with one-step decoder cross-entropy (C1) decode step 1 correctly but fail at step 2. The paper says they write an "instruction" rather than the next state. Its evidence is near-constant writes, cosine with the canonical write near zero, and a probe that still reads the source state. This also holds for LoReFT, full-rank and MLP editors. Constant steering vectors fail. Unrolled CE training learns a step counter.
- **Claim 2: state supervision composes.** Closed-form reduced-rank regression (RRR) on canonical encoding pairs composes. So does unrolled training with an L2 target on the next canonical encoding (C3-U4).
- **Claim 3: harmonic account.** The slot code decomposes into Fourier planes. The fundamental changes least per step, and on ideal codes a rank-limited least-squares fit drops it first (Prop. 2). Freezing a plane gives provable signatures (Prop. 3): one-way chains fail, alternating chains survive, and chains revive at t = N. A "fundamental-first" allocation (FF-r) repairs some operators.
- **Claim 4: latent predictor.** A plane-weighted nearest-state readout predicts chain success without decoding the chains: 0.922 / 0.959 agreement, against 0.583 / 0.639 for the naive step-1 rule. A step-1 disagreement D between readout and decoded output separates CE editors from state-supervised editors.
- **Preregistration.** All confirmatory results come from 9 "preregistered rounds" with git-locked predictions. Appendix A lists 224 locked entries.

## 2. Strengths

- **Clean testbed.** Composition can be measured exactly. The headline contrast (Fig. 1, Table 1) is clear and reproduced across backbones, seeds, natural text and 9B.
- **Mechanistic evidence for "instruction" writes** (p. 6–7): shared-component energy ≥ 0.974, a random-direction null for the cosine, and a probe for source vs. target. The objective-vs-parameterisation control (LoReFT, full-rank, MLP; p. 8) is a useful negative control.
- **Clear unrolled-CE result.** The unrolled-CE step-counter shortcut, including compass where the horizon equals one cycle (Fig. 5a), is a clean shortcut-learning demonstration.
- **Correct theory.** Appendix C is short and, as far as I checked (Lemma 1, Props. 1–3, Remark 1 algebra), correct.
- **Unusually transparent reporting.** Failed, mixed and non-evaluable predictions are reported (Tables 3–4). So are design flaws (App. A), deviations (App. B), a cell-majority reference that deflates the predictor's headline (p. 10, p. 16), and a decode-and-re-encode reference with timings (p. 16).
- **Careful binding negative result.** It is reported with a failed replication (p. 15, Fig. 9–10).

## 3. Major comments

**M1. The central contrast is close to expected, and the paper says so itself.** P. 16 states: "the failure of C1 is the expected baseline; what the experiments add is what the CE editors write instead … and which structure a state write must carry."
- A one-step CE objective has a large solution set, and nothing pushes the edited latent toward the encoding manifold. An L2 target to the canonical next encoding (C3/RRR) builds composition in almost by construction.
- So the headline "decodable ≠ composable" (title, abstract, Sec. 4) is mostly a demonstration that an under-constrained objective finds a non-composable solution.
- The real contributions are therefore the instruction-write diagnosis (Sec. 5) and the harmonic account (Sec. 6). The title, abstract and intro should be re-centred on these.
- **Fix:** frame Sec. 4 as a motivating baseline. Strengthen Sec. 5 with an experiment that is not already implied, for example whether any objective without canonical target encodings (cycle consistency, N-step identity, plus∘minus = id) yields state writes (see Sec. 6).

**M2. The rank-threshold and fundamental-first story conflicts with Fig. 4 on T5Gemma.**
- Prop. 1 and Sec. 6 (p. 9) present r⋆ = N−1 as the threshold, "sharp on 4 of 4 domains of the second round".
- Fig. 4 (p. 11, values approximate) shows ordinary T5Gemma RRR-r composing above N−1 or not at all:
  - month (N−1 = 11): about 0.61 at r = 11 and r = 12, 1.0 only at r = 13;
  - hour (N−1 = 11): 0 through r = 14;
  - compass8 (N−1 = 7): 0 through r = 10.
- The intro (p. 2) concedes that "rank 16, or 32 for hour on T5Gemma" is needed.
- So the four "rank-deficient" T5Gemma cells repaired by FF-r ("at most 0.61 → at least 1.00", p. 10) appear to sit **at or above** N−1, for example month r = 11/12 and hour r = 13/14. Below N−1, FF-r does not repair them: month r = 10 ≈ 0.26, hour r = 11 ≈ 0, weekday r = 5 ≈ 0.29, compass8 r = 6–9 ≈ 0.3–0.5.
- The likely cause is that full-sequence RRR spends rank on non-slot tokens (App. E: "over all tokens"). Prop. 2 assumes a slot-only fit with world offsets orthogonal to S. The claimed mechanism, "Because least squares sacrifices the fundamental first, reserving it repairs rank-deficient operators" (p. 10), is therefore not what Fig. 4 shows.
- On real encodings the fundamental is the most-degraded plane in only 17 of 28 cells (p. 30).
- **Fix:** state which (domain, rank) cells were the 4 locked ones and where they sit relative to N−1. Fit RRR on the slot only to test Prop. 2's regime directly. Rewrite the "rank-deficient" and "because" language. List every case where r⋆ exceeds N−1: T5Gemma hour, month and compass8 at 2B; L-L month; scrambled. The discussion (p. 16) mentions only L-L month.

**M3. "Confirmed" freeze signatures and other claims depend on conditions dropped before the lock by a dev-set simulation.**
- From v7 on, a "discriminability pre-check" demotes or drops conditions that a latent simulation on dev puts "on the wrong side" (App. B, v9; Table 3: 17 "demoted").
- The dropped conditions are exactly where the claims fail:
  - T5Gemma natural-text F{1} one-way = 0.31 (p. 14);
  - 9B month F{1} one-way = 0.48 (Table 2; Table 4 "G3/t5_9b/month/F1_plus dropped before the lock"; **not mentioned in the Sec. 8 text**);
  - LoReFT C3-U4 on T5Gemma month = 0.00 (p. 8).
- This selection inflates the confirmation rate. The abstract and intro still say the signatures "held … on natural text and at 9B–9B" (p. 3) and were "confirmed in preregistered tests" (abstract).
- **Fix:** report the dropped conditions next to the confirmed ones in the main text and in Table 2's discussion. Qualify the abstract and intro claims.

**M4. The latent predictor's added value is modest, and its "harmonic" content is not what drives it.**
- The per-cell majority reference reaches 0.889 / 0.909 against 0.922 / 0.959 (p. 10). On T5Gemma natural text the gain is 0.005 with a lower CI bound of −0.003.
- An equal-weight readout gets 0.897 / 0.945 (p. 10). Equal weights over all planes amount to nearest-clean-state in the centred slot subspace, so the harmonic decomposition and the fitted plane weights add only a few points.
- The predictor over-estimates heavily (6,601 vs 2,656 errors; on T5Gemma unseen templates 482 vs 27; p. 11).
- The naive step-1 rule is a straw man for state-supervised editors, which nearly all decode step 1.
- **Fix:** add a decoded dev-chain baseline (decode short chains on dev worlds per cell and extrapolate) and a linear-probe readout baseline. Report the predictor's precision and recall for success (not only for failure). Make the "cell-level" caveat part of the abstract.

**M5. The steering-vector claim is broader than the evidence and conflicts with the paper's own C1 result.**
- The abstract says "no constant steering vector implements the step from every state"; related work (p. 4) says the same.
- Only two constructions were tested: the mean difference and a single contrast pair (p. 8).
- Exact state-writing by a constant vector is trivially impossible (the sum over the cycle forces v = 0). But in the decoded sense, the paper's own C1 writes are ≥ 0.974 shared across source states (p. 7) and do produce the target from every state at step 1.
- An optimised constant vector (bias-only C1) might implement one step from every state as an instruction.
- **Fix:** test an optimised constant vector, or restrict the claim to "no constant vector is a state write / composes".

**M6. The D test is presented as an acceptance test, but it detects one failure mode only.**
- Fig. 5b shows state-supervised cells all at D ≈ 0 with one-way R2N spread across the whole range [0, 1], many near 0.
- So D separates editor *families*, not composable from non-composable edits.
- The discussion (p. 16) and conclusion ("both properties can be checked without decoding a chain") suggest more.
- D also requires decoding one step, and the readout requires clean encodings of every candidate state, which assumes the attribute is known.
- **Fix:** state explicitly that D is a necessary-condition detector for instruction writes only. Report its false-negative rate as an acceptance test.

**M7. Scope and external validity are narrow relative to the motivation.**
- The task is copy-reconstruction with one single-token cyclic attribute (N ≤ 12).
- The "natural text" is 240 sentences filtered to the form "in ⟨month⟩" (May excluded), each required to reconstruct exactly under every substitution by both backbones (App. F). That is quasi-templated.
- The decoder-only evidence is one model and one domain.
- None of the motivating systems (HE inference, cache-to-cache, latent reasoning; p. 1, p. 5, p. 17) is studied, and why "+1 weekday" edits matter for them is not argued.
- **Fix:** temper the motivation, or add at least one experiment in which an edited latent is consumed by a second component without a decode.

**M8. Presentation obstructs evaluation.**
- **Round-centric narrative.** Main-text results are indexed by round ("fifth round", "ninth round", …), so the reader must track 9 rounds and their scopes.
- **Uninterpretable appendix table.** Table 4 (pp. 22–26) uses undefined hypothesis codes (H-slot, H-instr, H-bind, H-ms, H-closure, H-nofix, …). It contains raw Python dicts and truncated cells: "{'fund': False, 'complete': False, '", "not evaluable (locked: fewer than", "K1 H-unrepresentable; K2 H-closu", "not evaluated (reconstruction gat".
- **Verifiability and anonymity.** The paper relies on internal artifacts: "paper/claims.yaml", script paths in captions, git hashes, "decided by the project lead", "the lead approved the compute beyond the cap", "CL11" (p. 16), and "[TODO: authors]". Table 5's v9 row has "see REPORT.md".
- **Locks cannot be checked.** The git commits are not public, so the "preregistration" cannot be verified by a reader. The process also adapted between rounds: "Each round's plan was written after the previous report" (p. 26).
- **Locked thresholds are never stated.** The composable / partial / fail thresholds are cited (p. 6) but not given anywhere.
- **Fix:** restructure by claim, define all verdict codes, state the thresholds, and remove internal references.

**M9. Statistical reporting in the main text is thin.**
- Most numbers are ceiling or floor values (1.00 / 0.00) given as seed medians over 3 seeds, with no CIs (Table 1). This is despite the statement that all CIs are world-cluster bootstraps (p. 6).
- Macro phrasing such as "at least 1.00", "at most 0.00", "R2N ≥ 1.00", "(R2 at most 0.00, 0.00 and 0.00)" and "1.00 on templates and 1.00 on natural text" hides the actual values and the n.
- **Fix:** report n (worlds × seeds) and CIs in Table 1. Replace the bound-style macros with values.

## 4. Minor comments

- **m1.** Sec. 5, p. 7: "median |cos| at most 0.032, against 0.014–0.025 for random Gaussian directions" is followed by "no larger than that of random directions". 0.032 exceeds the stated random range. Either the comparison is per-cell, which should be stated, or the claim is wrong.
- **m2.** P. 7: "reads the edited slot as the source state in at least 1.00 and as the target in at most 0.00", and p. 7 "minimum 1.00". These are bound phrasings for ceiling values; give the actual numbers.
- **m3.** P. 6, Sec. 4: "highest R2 … is 0.00 in the first round and 0.00 on fresh worlds in the fifth (its sanity gate; BART)". The parenthetical is unclear.
- **m4.** Fig. 5b plots all CE cells at D = 1.0. The text (p. 7) says some CE cells have D as low as 0.71 in round 5 and that the locked test only required ≥ 0.5. The figure appears not to show this spread, or the markers overlap.
- **m5.** "egoside" and "days-ago" (pp. 8–9) are never defined in Sec. 3's domain list.
- **m6.** Remark 1's heading "(one-cycle cancellation; formerly Proposition 4)" exposes revision history.
- **m7.** Remark 1 (p. 31) refers to "its preregistered tests on held-out templates (Section 8)". Sec. 8 (p. 14) labels the cycle-sum ratio "exploratory" and does not present preregistered verdicts. Align the two.
- **m8.** P. 16: the unlabeled paragraph after "Other limits" mixes limitations, timing and the Fourier caveat. Give it a heading.
- **m9.** Table 1 caption: "Prediction rows: … all state-supervised cells of the fifth round". The intro says "all editors not trained through the decoder". Fig. 6 shows 243 / 201 cells, while Sec. 7 counts 82 state-supervised cells. Define the cell population once.
- **m10.** Table 1 mixes rounds, domains and backbones (month only for editors). The binding rows sit in a "main results" table without the 100-step context in the same row group.
- **m11.** Sec. 5, "Seeds" (p. 8): "in all 3 cells". Which cells? Only Table 4 reveals them (bart weekday, bart month, t5 month).
- **m12.** Sec. 3 says the default one-step C3 runs 600 updates. On month it does not compose at 900 updates (p. 8, p. 12). The main "state supervision composes" message depends on training length, and this belongs in Sec. 3.
- **m13.** Timing (p. 16) compares decode-and-re-encode against "latent operator followed by the decode used to score it". This is the wrong comparison for a never-decode pipeline. Report the latent operator's cost alone.
- **m14.** Discussion (p. 16): "not on every backbone (Section 6)". The 9B failure is in Sec. 8.
- **m15.** Fig. 2b legend text is small but readable.
- **m16.** Fig. 3(a) mixes N = 4, 8, 12 domains on a shared k axis, and the N = 4 lines have only two points.
- **m17.** Sec. 8: "difference in R10N of −0.13" needs a sign convention.
- **m18.** Table 3: "Decided" (59 entries) does not say whether the expected hypothesis won; the reader is referred to claims.yaml, which they cannot see.
- **m19.** Reference years ([12], [20], [25]: 2026) and arXiv numbers 2602.x / 2605.x / 2610.x cannot be checked by a reader. Make sure they are accurate.
- **m20.** Table 5 shows all nine rounds within 2026-11-22 to 11-28. This is not wrong, but it raises the question of how thoroughly each round's design was vetted.

## 5. The three issues most likely to cause rejection

1. **Limited novelty and significance (M1, M7).** That a one-step CE objective does not yield composable edits, while a canonical-state target does, is expected, as the paper concedes (p. 16). The setting (single-token cyclic attributes in copy reconstruction) is far from the motivating pipelines.
2. **Mechanistic claims weaker than presented (M2, M4).** The harmonic / fundamental-first mechanism is not cleanly supported on real encodings: T5Gemma RRR fails at and above N−1, and the FF "repair" occurs at those ranks. The predictor's gain over a cell-majority reference is small, and equal weights nearly match it.
3. **"Preregistered and confirmed" framing that does not hold up (M3, M8).** Conditions are dropped before the lock by a dev simulation and the failures sit in exactly those conditions. Rounds are designed adaptively. Verdict tables are uninterpretable and the locks cannot be verified.

## 6. Missing baselines or comparisons

- **An optimised constant steering vector** (bias-only editor trained with one-step CE), to test the "no constant vector" claim in the decoded sense (M5).
- **Objectives without canonical target encodings:** cycle consistency (applying plus N times returns the input), plus/minus inverse consistency, or latent-space contrastive targets. These would test whether "state targets are needed" or only "some constraint against off-manifold writes".
- **A projection or snap-to-manifold step** after each CE edit, for example the nearest clean encoding, or the readout followed by re-encoding in latent space. This is a cheap latent analogue of decode-and-re-encode.
- **Interchange interventions or DAS-style subspace swaps** [5], which write a state by construction. They are cited but not compared.
- **For the predictor:**
  - a decoded dev-chain per-cell baseline, which decodes only dev worlds;
  - a linear-probe readout trained on clean encodings;
  - a nearest-clean-encoding readout on the full sequence.
  These isolate how much the harmonic weighting matters beyond equal weights.
- **A slot-only RRR**, to test Prop. 2's regime directly against full-sequence RRR (M2).
- **Multi-step evaluation of existing representation-editing methods** beyond LoReFT (e.g. RepE / ITI-style directions) on a non-cyclic attribute.

## 7. Possibly overstated claims (verbatim, with location and what the evidence supports)

1. **Abstract:** "Editors trained through the decoder to be correct after one step decode correctly at that step, yet no chain survives the second step"
   - *Supported:* C1 R2 = 0.00. But LoReFT, full-rank and MLP reach R2 ≤ 0.01 (p. 8), and Gemma 2 2B's decoder-trained editor reaches R2 = 0.07 (p. 15). "Almost no chain".
2. **Abstract:** "no constant steering vector implements the step from every state"
   - *Supported:* the mean-difference vector and single-pair vectors fail (p. 8). No optimised constant vector was tested, and C1's near-constant writes (p. 7) do implement one decoded step.
3. **Abstract:** "freezing it produces failure signatures that we prove for ideal codes and confirmed in preregistered tests"
   - *Supported:* confirmed in the round-4 cells and parts of later rounds. It missed on held-out weekday alternating (0.78, p. 13). Conditions where it would have failed were dropped before the lock: T5Gemma natural one-way 0.31 (p. 14) and 9B month one-way 0.48 (Table 2).
4. **Intro, p. 3:** "It held in all 8 locked single-template cells, on natural text and at 9B–9B"
   - *Supported:* held on BART natural text. On T5Gemma natural text and 9B month, the one-way failure did not occur (0.31, 0.48), and those conditions were excluded.
5. **Intro, p. 2:** "The instruction comes from the one-step objective, not from the editor's form or capacity"
   - *Supported:* four parameterisations under one-step CE all give instruction writes. The converse fails in one case: LoReFT with the state-supervised objective does not compose on T5Gemma month (p. 8). Acceptable if limited to the one-step direction.
6. **Sec. 5, p. 7:** "Its alignment with the canonical write is no larger than that of random directions (median |cos| at most 0.032, against 0.014–0.025 for random Gaussian directions), so 'unaligned' means exactly that and nothing more."
   - *Supported:* the reported numbers contradict "no larger" (0.032 > 0.025). At most, "comparable to random".
7. **Sec. 6, p. 9:** "Because least squares sacrifices the fundamental first, reserving it repairs rank-deficient operators on T5Gemma"
   - *Supported:* FF-r beats RRR-r at certain T5Gemma ranks that appear to be at or above N−1 (Fig. 4). Below N−1, FF does not repair. On real codes the fundamental is the most-degraded plane in 17 of 28 cells (p. 30). The causal "because" is not established.
8. **Sec. 6, p. 9:** "The threshold is sharp on 4 of 4 domains of the second round."
   - *Supported:* possibly for those BART round-2 domains. On T5Gemma, Fig. 4 shows the threshold is not at N−1 for month, hour or compass8.
9. **Sec. 7, p. 10:** "so the predictor does not need decoder calibration"
   - *Supported:* equal weights lose 0.025 on BART (0.897 vs 0.922) and 0.014 on T5Gemma. Roughly supported, but it also shows the harmonic weighting adds little.
10. **Discussion, p. 16:** "Because composability is a property of the latent trajectory, it can be predicted from encoder states alone"
    - *Supported:* the slot readout over-estimates, with 6,601 false positives (p. 11). In many failures the slot reads correctly but decoding fails, so composability is not captured by the slot readout alone.
11. **Discussion, p. 16:** "Second, the objective matters more than the editor."
    - *Supported:* true for one-step CE. But state-target training fails for one-step C3 below about 600–1200 updates and for LoReFT C3-U4 on T5Gemma month. "Needed but not enough" (next sentence) is the accurate version.
12. **Discussion, p. 16:** "With the decoder objective alone … none of our editors composed … In our experiments this was needed but not enough on its own."
    - *Supported:* shown for the editor families and objectives tested. "Needed" is shown only among CE-only alternatives; 18 of 21 longer-horizon editors simply did not train.
13. **Conclusion, p. 17:** "a composable edit writes the next state rather than an instruction and keeps the slot's harmonic code, fundamental included, and both properties can be checked without decoding a chain."
    - *Supported:* the instruction check (D) decodes a step, and the harmonic check requires clean encodings of all candidates. P. 16 itself says the Fourier account "describes these domains rather than a requirement of every composable edit", and scrambled orders compose. So "keeps the harmonic code" is descriptive for these domains.
14. **Related work, p. 5:** "we … find that composition depends on the whole multi-plane code, including the fundamental"
    - *Supported:* surgery shows that freezing planes breaks chains. The scrambled-order result (p. 13) and the p. 16 caveat limit "depends on".
15. **Intro, p. 2:** "Constant steering vectors [23, 28] fare worse"
    - *Supported:* only naive constructions were tested, on a task those methods were not designed for. The implied indictment of [23, 28] is broader than the test.

## 8. Required checks

### a(i) Statements or table entries that read as if binding edits compose

| Location | Text / entry | Classification |
|---|---|---|
| Intro, p. 3 (Scope) | "best editor … survives 30 steps on 5 of eight seeds but has decayed by 100 steps on all of them (R100 ≤ 0.06); oracle … R30 = 0.04" | correct |
| Table 1, p. 7 | "Binding (bind3), two-layer editor, median R30 (8 seeds) 0.98" in a "Main results" table | borderline. Read alone it looks like success; the min-R30 0.08 and max-R100 0.06 rows mitigate this. |
| Sec. 8 Binding, p. 15 | "survives 30 steps on 5 of eight seeds (at least 90% of worlds correct through step 30), but every seed decays by 100 steps" | correct |
| Sec. 8, p. 15 | "The result we reported after the sixth round … did not replicate" | correct |
| Fig. 9, p. 33 | name3 and bind3fix plotted only to 30 steps; bind3fix flat at 1.0 and most name3 seeds near 1.0; no 100-step evaluation or text discussion for these domains | borderline. Visually suggests composition on those domains. |
| Table 4, p. 22 (v2) | "B2 H-bind", "B4 H-bind", "Q2 H-bind"; p. 23 (v3) "B/B4p H-bind" | borderline. Undefined code; the reader cannot tell. |
| Table 4, p. 24 (v6) | "K/K2 (not replicated in v7) H-closure"; "K/Q17prime (K2 not replicated in v7) K1 H-unrepresentable; K2 H-closu[re]" (truncated) | borderline. The verdict "H-closure" stands; it is annotated but the cell is truncated. |
| Table 4, p. 24 (v7) | "K9 (secondary) {'name3': False, 'bind3fix': True}" | borderline. Unexplained; "True" for bind3fix could read as closure. |
| App. A, p. 21 (design flaws, v6 K2) | "did not replicate … no seed composed over 100 steps" | correct |
| Discussion, p. 16 | "For binding edits, even editors trained with multi-step state supervision decayed" | correct |
| Limitations, p. 17 | "Edits that must look up content … did not compose in our binding experiments" | correct |
| Fig. 10 caption, p. 33 | "The write error grows steadily rather than contracting." | correct |

No residual statement in the prose is overstated. The residual risk is in Table 1, Fig. 9 and Table 4.

### a(ii) Statements that the latent predictor's over-estimation can be corrected or fixed

| Location | Text | Classification |
|---|---|---|
| Sec. 7, p. 11 ("Where the predictor errs") | describes the over-estimates and does not claim a fix | correct |
| Sec. 7, p. 12 ("Why the predictor over-estimates") | "adding margin and off-manifold checks … does not help … the checked predictor reduces to the slot readout" | correct |
| Sec. 7, p. 12 | "PUSH restores decoding in 0.98 …" followed by "These repairs are diagnostics that use the gold state; they do not yield a better predictor." | correct ("restores" is a latent repair, explicitly not a predictor fix) |
| Sec. 7, p. 12 | "a context term … receives weight zero and cannot change any prediction" | correct |
| Sec. 7, p. 10 | "A logistic regression … reaches 0.87–0.90, below the readout" | correct |
| Table 4, p. 24 | "Q21 H-nofix" | correct |
| Sec. 6 "Failure modes", p. 11 | the oracle decoupling raises success but "returns the idealized category in only 31%" | correct (about idealized predictions, not a fix) |
| Limitations, p. 17 | "much of this agreement is already explained by the outcomes of whole cells" | correct |
| Abstract / intro / conclusion | no correction claim, but the over-estimation bias is not mentioned in the abstract or conclusion | borderline, by omission only |

No statement claims the over-estimation can be corrected.

### a(iii) Places where Remark 1 (one-cycle cancellation) is treated as established

| Location | Text | Classification |
|---|---|---|
| Sec. 8, p. 14 | "A first-order account … (Remark 1, Appendix C) fits the training templates (cycle-sum ratio 0.08–0.14, exploratory) but not the held-out ones (0.26–0.66), so we keep it as an unconfirmed explanation." | correct ("fits" is qualified) |
| Sec. 8, p. 14 | "Least squares thus fits a slightly contracting map … This is an explanation, not a tested prediction." | correct |
| App. C, Setting, p. 28 | "The code is noiseless; Remark 1 adds first-order errors." | correct (neutral) |
| App. C, Remark 1, p. 31 | "it remains an unconfirmed explanation: … only the drift asymmetry was confirmed … tests of first-order cancellation and of the inverse operator failed" | correct in status. Borderline in consistency: it calls these "preregistered tests … (Section 8)", while Sec. 8 labels the cycle-sum analysis "exploratory". The heading "formerly Proposition 4" is a leftover. |
| Abstract, intro, contributions, conclusion | Remark 1 is not invoked; the contributions list only Props. 1–3 | correct |

No place treats Remark 1 as established.

### a(iv) Consistency of abstract, introduction and conclusion with Sections 4–8

| # | Abstract / intro / conclusion | Body | Mismatch |
|---|---|---|---|
| 1 | Abstract: "no chain survives the second step" (decoder-trained editors) | p. 8: LoReFT, full-rank, MLP R2 ≤ 0.01; p. 15: Gemma C1 R2 = 0.07 | **value / scope** |
| 2 | Intro p. 2: closed-form "one-way R2N is 1.00 in every single-template domain on both main backbones (rank 16, or 32 for hour on T5Gemma)" | Sec. 4, p. 6: "RRR-16 … 1.00 over the ten single-template … combinations of the fifth" (no rank-32 exception); Fig. 4: T5Gemma hour RRR-r = 0 through r = 14 | **scope** (Sec. 4 overstates RRR-16) |
| 3 | Intro p. 3: freeze signature "held … on natural text and at 9B–9B" | p. 14: T5Gemma natural F{1} one-way 0.31, condition removed; Table 2: 9B month F{1} one-way 0.48, not discussed in Sec. 8 text (Table 4: dropped before the lock) | **scope / status** |
| 4 | Intro p. 3 and Discussion: FF "from at most 0.61 to 1.00 in all 4 cells" | Sec. 6, p. 10, same numbers; Fig. 4 shows FF < 1 at most T5Gemma ranks below N−1, and the 4 cells are unidentified | **scope** (which ranks; "rank-deficient" is ambiguous) |
| 5 | Intro p. 3: s1 smallest "in every backbone–domain combination we measured" | Sec. 6, p. 9: 13 of 13, of which 7 exploratory; 9B locked; Table 2 adds the B-B and L-L sizes, exploratory | **status** (mostly exploratory, presented as general) |
| 6 | Intro p. 2: unrolled CE "yields a step counter that fails one or two steps past the training horizon … (3 of 21 did)" | Sec. 5, p. 8: H-counter confirmed only on BART weekday; "the other combinations are descriptive" | **status** |
| 7 | Intro p. 2: C1 failure "over eight seeds"; C3-U4 "at least 0.98 on each of eight seeds" | Sec. 5, p. 8: eight seeds "in all 3 cells" | **scope** (intro omits the 3-cell restriction) |
| 8 | Intro p. 3: readout agreement "over all editors not trained through the decoder" | Table 1 caption: "all state-supervised cells of the fifth round"; Fig. 6: 243 / 201 cells; Sec. 7 D analysis: 82 state-supervised cells | **scope** (population undefined) |
| 9 | Intro p. 2: "LoReFT … also write instructions (R2 ≤ 0.01 and ≤ 0.01)" | Table 1: LoReFT R2 = 0.00 (seed median) | minor (max vs median; scope stated differently) |
| 10 | Intro p. 2: C1 "correct on every BART-base confirmation world after that step (step-1 success 1.00)" | Sec. 4, p. 6: "lowest step-1 success over the BART cells of the fifth round: 1.00" | minor ("every world" from a rounded value) |
| 11 | Discussion p. 16: "the rank needed can exceed the bound of Proposition 1 (T5Gemma L-L month, exploratory)" | Intro p. 2: T5Gemma 2B hour needs 32; Fig. 4: T5Gemma month needs about 13, compass8 > 10; Sec. 8: scrambled month 16 | **scope** (under-reports the exceedances) |
| 12 | Discussion p. 16: "not on every backbone (Section 6)" | the 9B FF failure is in Sec. 8 | cross-reference only |
| 13 | Abstract / conclusion: composable edits "preserve the harmonic code" | p. 16: "the account describes these domains rather than a requirement"; Sec. 8: scrambled order composes | **scope** |
| 14 | Intro p. 2: D separates "in all 66 and 82 cells, and in all 24 cells at 9B–9B" | Sec. 7 and Sec. 8, same numbers | consistent |
| 15 | Readout figures: intro 0.922 / 0.959 vs 0.583 / 0.639; natural 0.967 / 0.939; 9B 0.929; majority 0.889 / 0.909; Gemma 0.992 vs 0.644; held-out R2N 0.98–1.00; rotation 1.00 / 1.00 (descriptive) | Secs. 7–8 and Table 2 | consistent |
| 16 | Abstract: "confirmed in preregistered tests" (freeze signatures) | p. 13: held-out weekday alternating failed (0.78) | **status** (one locked failure, acknowledged in the intro but not the abstract) |
| 17 | Abstract: "predicts which chains succeed" | p. 11: strong over-estimation bias; p. 10: gain over the cell majority is 0.005 on T5Gemma natural text | **scope** (caveat present in intro and limitations, absent from abstract) |

## 9. Score and confidence

**Score: 4 / 10 (weak reject). Confidence: 4 / 5.**

The paper is carefully run and unusually honest in its appendices. The instruction-vs-state diagnosis (Sec. 5) and the unrolled-CE step-counter shortcut are clear and replicated.

However:
- The headline contrast is expected by the paper's own admission (p. 16).
- The harmonic / fundamental-first mechanism does not match Fig. 4 on T5Gemma. Ordinary RRR fails at and above N−1 and FF "repairs" there, which points to full-sequence rank sharing rather than Prop. 2's mechanism.
- The latent predictor barely beats a cell-majority reference, and equal weights nearly match it, so the harmonic content is not what makes it work.
- The "confirmed in preregistered tests" framing is weakened because conditions that would have failed were dropped before the lock by a dev simulation (T5Gemma natural F{1} 0.31, 9B month F{1} 0.48, LoReFT T5Gemma month 0.00). The 9B case is not even mentioned in the Sec. 8 text.
- The evaluation is a narrow toy (single-token cyclic attributes in copy reconstruction), far from the motivating pipelines.
- The main text is organised by round rather than by claim. The appendix verdict tables are uninterpretable (undefined codes, truncated cells), and internal artifacts ("[TODO: authors]", script paths, "the lead") remain.

A restructured paper would be considerably stronger. It would need to:
- centre Secs. 5–6;
- fix the rank / FF analysis with a slot-only fit and state which cells were locked;
- add an optimised constant-vector baseline and a target-free objective;
- add dev-chain and probe baselines for the predictor;
- report dropped conditions alongside confirmed ones.

### 数学核对原文（照录）

# Referee report: Appendix C (Theory), `local_review/round2/math/C_theory.tex`

I read only this file. I ran two small numerical checks on a compute node (scripts in `/tmp/claude-2006/-dataset1-zailong-workspace-encrypted-semantic-editing-pilot/bf1892b5-fce3-4bed-8388-da522a6490bb/scratchpad/math_review/check.py` and `check2.py`). They support findings below but do not replace the logic.

## Summary table

| Item | Verdict | Most serious issue |
|---|---|---|
| Lemma 1 | (a) proved as stated (small wording gaps) | (c) uses $\delta_k$ and $a_k$, which are defined only for $k\in K$. The statement says "for any states", but the planes are defined for every $k\le\lfloor N/2\rfloor$. |
| Prop. 1 | (a) proved as stated | None of substance. The ambient space and $\Delta$'s domain are never named. |
| Prop. 2 (main part) | (a) proved for the gap case; the existence claim is correct | Nothing wrong under $e_{(r)}>e_{(r+1)}$. But that condition **always fails** when $r$ cuts a 2-D plane in half, and the proof sentence and the surrounding text treat "dropped plane = identity" as unconditional (L79, L84–85). |
| Prop. 2 "in particular" (fundamental first to lose) | (b) true, proof has gaps | Only the "if" direction is argued, and only at $r=\dim S-2$. "First to lose a direction" is about $r=\dim S-1$, where the gap condition fails and the proposition's own uniqueness clause does not apply. It also assumes $1\in K$ without saying so. |
| Prop. 3 (a)–(f) | (a) proved as stated | The algebra is all correct. The narrative after it (L112–115) overstates. Counterexample: $N=4$, $K=\{1,2\}$ ties at step 1 however large the Nyquist weight is, so "alternating survives" never occurs. With equal amplitudes and weights and all harmonics, $N\ge9$, the one-way frozen-fundamental chain never fails. |
| Remark 1 | Correctly labelled a heuristic, but the derivation has an unstated assumption | "Errors sum to $B_+\sum_x\tilde c(x)=0$" assumes an error made at one step passes through later steps unchanged (the off-manifold action is the identity). The remark's own last sentence says fitted operators contract off the manifold, which contradicts this. |

---

## Lemma 1

**Claim.** Setting: $N\ge3$; orthonormal, mutually orthogonal planes $k=1..\lfloor N/2\rfloor$, with plane $N/2$ 1-D when $N$ is even; $c(x)=\mu+\sum_{k\in K}a_k(\cos\theta_kx\,u_k+\sin\theta_kx\,v_k)$ with $a_k>0$ on $K$.
- (a) The $\tilde c(x)$ span $S$, $\dim S=\sum_{k\in K}d_k$ ($=N-1$ when all harmonics are present), and $\sum_x\tilde c(x)=0$.
- (b) $\Omega-I$ is invertible on $S$.
- (c) $\|P_k(c(x)-c(y))\|^2=\delta_k(x-y)$.

**Proof check.**
- L22–23, factorisation $\tilde C=\sum_k a_kQ_kF_k$: correct.
- L24–25, orthogonality, zero sums and norms ($N/2$; $N$ for Nyquist): correct. For $1\le k,k'\le\lfloor N/2\rfloor$ we have $k\pm k'\not\equiv0$ except $k=k'$, and $2k\not\equiv0$ for $k<N/2$.
- L25–27, rank and column space: correct, but compressed. Write $\tilde C=Q\,\mathrm{diag}(a)\,F$ with $Q=[Q_k]$ having orthonormal columns (this needs the planes to be mutually orthogonal, not only "the columns of the $Q_k$ are orthonormal") and $F$ having full row rank. The count $N-1$ is correct for both parities.
- (a), "so $\dim S=\sum d_k$": a logic slip. $\dim S=\sum d_k$ holds by definition of $S$ as an orthogonal direct sum. The spanning claim is what gives $\operatorname{rank}\tilde C=\dim S$.
- (b), L28–29: correct, since $\mathrm{Rot}(\theta)-I=2\sin(\theta/2)\,\mathrm{Rot}(\theta/2+\pi/2)$. Wording: "is nonzero" should be "is a nonzero multiple of an orthogonal map, hence invertible". Block-diagonality also uses the orthogonality of the planes.
- (c), L30–31: correct, including the Nyquist identity $\cos\pi x\cos\pi y=\cos\pi(x-y)$ for integers.
- Gap (presentation): $\delta_k$ needs $a_k$, which exists only for $k\in K$. Either restrict (c) to $k\in K$ or set $a_k:=0$ for $k\notin K$.
- The direction convention of $\Omega$ ("rotates by $\theta_k$", meaning from $u_k$ towards $v_k$) is implicit.

**Verdict: (a).**

## Proposition 1

**Claim.** If $h\mapsto h+\Delta h+b$ maps $c(x)\mapsto c(x+1)$ for all $x$ (one world), then $\operatorname{rank}\Delta\ge\dim S$. Equality is attained by $\Delta^\star=(\Omega-I)P_S$, $b^\star=-\Delta^\star\mu$.

**Check.**
- L37 averaging: $\frac1N\sum_x c(x)=\mu$ (Lemma 1(a)), and the telescoping right side averages to 0. This gives $\Delta\mu+b=0$. Correct.
- L38–39: $\Delta|_S=(\Omega-I)|_S$, which is invertible on $S$ by Lemma 1(b), so $\operatorname{rank}\Delta\ge\dim S$. Correct.
- L39–40, attainment: $T(c(x))=\mu+\tilde c+(\Omega-I)\tilde c=c(x+1)$, and $\operatorname{rank}\Delta^\star=\dim S$. Correct.
- The ambient dimension $D$ (with $D\ge\dim S$) and "world" (L7) are never defined in the appendix.

**Verdict: (a).**

**L42–44 (follow-up remark).** "A chain can compose at a lower rank when the dropped plane carries little readout weight (Prop. 3(d))." This is fine as an existence claim, with two caveats:
- (d) must hold for all $t$: $\lambda_j\max_t\delta_j(t)<\min_{m\not\equiv0}\Lambda_{\neg j}(m)$, which needs the other planes to be injective on their own.
- The "lower rank" operator must freeze a whole plane, i.e. $r=\dim S-d_j$ with the Prop. 2 gap condition.

## Proposition 2

**Claim (restated).**
- Hypotheses: $W$ worlds with a common $\tilde c$ (same $u_k,v_k,a_k$); offsets $\mu_w$ with $\mu_w-\mu_{w'}\perp S$; all $N$ states in every world; $r<\dim S$.
- (i) $(\Delta_r,\,b=-\Delta_r\bar\mu)$ with $\Delta_r=\Pi_r(\Omega-I)P_S$ is a minimiser.
- (ii) If $e_{(r)}>e_{(r+1)}$: the retained subspace is unique and made of whole planes; every minimiser equals $\Delta_r$ on $S$; non-retained planes and the offsets are fixed by $T$.
- (iii) The fundamental is first to lose a direction iff $e_1<e_k$ for all other $k\in K$; this holds for equal amplitudes.

**Step check.**
- (i) L61–67: correct.
  - The optimal $b$ for fixed $\Delta$ is unique (strictly convex), $b=-\Delta\bar\mu$.
  - The cross term vanishes because $\sum_x(Y-\Delta\tilde C)_x=(\Omega-I-\Delta)\sum_x\tilde c(x)=0$ (and also because $\sum_w(\mu_w-\bar\mu)=0$).
  - Replacing $\Delta$ by $\Delta P_S$ is valid.
  - The statement names only $\Delta_r$; it should say the minimiser is the pair $(\Delta_r,-\Delta_r\bar\mu)$. $P_S\bar\mu$ need not be 0, so $b\neq0$ in general.
- (ii) L67–72: correct.
  - The reduction to unconstrained Eckart–Young is valid because $\operatorname{row}(Y)\subseteq\operatorname{row}(\tilde C)$, so the OLS fit is $Y$ itself. Since the loss is unweighted Frobenius in the output, no whitening is needed, and the reduced-rank regression solution is correctly characterised as the truncated SVD of $Y$.
  - $M=\Delta\tilde C\iff\Delta=M\tilde C^+$ (on the row-space constraint): correct.
  - Uniqueness: the total minimum equals $W\cdot\min\|Y-\Delta\tilde C\|^2+0$, so every minimiser must reach both minima. The text says this only implicitly; one sentence would make it explicit.
  - $\sigma_r>\sigma_{r+1}\iff e_{(r)}>e_{(r+1)}$ because $\sigma^2=Ne$ (shown in (iii)).
- (iii) L72–79: correct.
  - $\Omega_k-I=2\sin(\pi k/N)O_k$, $F_k=\sqrt{N/2}\,G_k$, and the singular values $2a_k\sin(\pi k/N)\sqrt{N/2}$ (twice) and $2a_{N/2}\sqrt N$ (Nyquist) give $\sigma^2=Ne_k$.
  - Left singular vectors are orthogonal across planes (orthogonal planes), and right singular vectors are orthogonal across planes (Fourier). So this is an SVD.
  - Numerical check ($N=8$, unequal amplitudes): $\sigma^2/N$ = {0.36, 0.2929×2, 0.2731×2, 0.25×2} matches $e_{N/2}, e_1, e_3, e_2$ exactly.
- **Gap at L78–79.** "On a retained plane $k$, $h\mapsto h+\Delta_rh$ acts as $\Omega_k$; on any other plane it is the identity." This holds only when $\Pi_r$ contains whole planes, which is guaranteed only under the gap condition. That condition fails automatically whenever $r$ splits a 2-D plane: the two copies of $e_k$ are adjacent in the list, so $e_{(r)}=e_{(r+1)}$.
  - Examples: $r=\dim S-1$ for odd $N$; or $r=\dim S-1$ whenever the smallest-$e$ plane is 2-D.
  - On a split plane, $\Delta_r$ projects $(\Omega_k-I)h$ onto an arbitrary line of the plane. That is neither a rotation nor the identity, and the line is not unique.
  - When planes tie ($e_k=e_{k'}$), the retained subspace can even be a generic subspace of $\text{plane}_k\oplus\text{plane}_{k'}$, not aligned with any plane.
  - So "the planes kept by the fitted operator" is undefined at those ranks. This matters for L84–85, which states the frozen-plane interpretation without the gap hypothesis, and for L87, where the count of matching ranks should be restricted to ranks where the gap holds.
- **"Unchanged" off $S$.** "Every minimiser leaves the other planes … unchanged" is true for planes in $K$, which lie in $S$. It is not true for planes $k\notin K$, or for any direction in $S^\perp$ other than the offset differences. There a minimiser's $\Delta$ is arbitrary with image in $\operatorname{range}\Pi_r$, because the rank budget is already used. Say "the other planes of $K$".
- **(iv) L79–82, the "in particular" clause.**
  1. Only the "if" direction is argued. "Only if" needs: if some $e_k<e_1$, that plane loses first; if $e_1$ ties for the minimum, the minimiser can drop either plane, or a non-aligned subspace, so "the fundamental is first" fails for some minimisers. This is easy to add, but "is the first plane to lose a direction" must first be defined: for every minimiser, or for some?
  2. The proof argues at $r=\dim S-2$, where the gap holds. "First to lose a direction as $r$ decreases" concerns $r=\dim S-1$, where (since $d_1=2$) the gap fails. To close it, use the tied-singular-value form of Eckart–Young: if $\sigma_{r'}>\sigma_{r'+1}=\dots=\sigma_{r+1}$, every minimiser is $U_{r'}U_{r'}^\top Y$ plus a rank-$(r-r')$ truncation inside the tied singular subspace. So at $r=\dim S-1$ every minimiser keeps all other planes and one line of the fundamental. That lemma is not stated anywhere.
  3. Unstated assumption: $1\in K$ (and $|K|\ge2$ for the claim not to be vacuous).
  4. L82: "$\sin(\pi/N)<\sin(\pi k/N)$ for $1<k\le N/2$" is the right comparison only for $k<N/2$. For Nyquist the needed inequality is $a^2\sin^2(\pi/N)<2a^2$. It is true, but it is not the inequality written.
- The criteria in the statement (L58–59) are correct: $e_1<e_k\iff a_1\sin(\pi/N)<a_k\sin(\pi k/N)$, and $e_1<e_{N/2}\iff a_1^2\sin^2(\pi/N)<2a_{N/2}^2$. Checked at $N=4$: both give $a_1^2<4a_2^2$.

**Verdict.** The main statement is (a) under its stated gap hypothesis. The "in particular" clause is (b): fixable by adding the tie version of Eckart–Young, the converse, and $1\in K$. The proof text at L78–79 and the remark at L84–85 should carry the gap/whole-plane condition. L84–85 should also say "the frozen plane" only when exactly one plane is dropped ($r=\dim S-d_j$); Prop. 3 covers a single frozen plane.

## Proposition 3

**Claim (restated).**
- Readout: $\mathrm{score}(y)=-\sum_{k\in K}\lambda_k\|P_k(h-c(y))\|^2$, $\lambda_k\ge0$, returning the unique argmax (ties count as errors).
- Injectivity: $\sum_k\lambda_k\delta_k(m)>0$ for $m\not\equiv0$. The stated sufficient condition (some $\lambda_k>0$ with $\gcd(k,N)=1$) is correct; it is not necessary.
- Chain: an exact one-way chain with plane $j$ ($j\in K$, unstated) held at $x_0$ and the others at $x_0+t$.

**Step check.**
- (a) L117–119: correct. Score of $y=x_0+t+m$ is $-\Lambda_{\neg j}(m)-\lambda_j\delta_j(t+m)$, using that $\delta$ is even. Strict inequality matches "ties are errors".
- (b) L120–121: correct. $N/\gcd(j,N)\mid t\Rightarrow N\mid jt$.
  - Note: for the fundamental, revival at $t=N$ is automatic for any chain whose moving planes are periodic, since every plane is back at $x_0$. It is not specific to freezing. The informative revival is at $t=N/\gcd(j,N)<N$ for $j$ not coprime to $N$ (e.g. every even $t$ for a frozen Nyquist plane).
- (c) L122: correct. It is vacuous when $t\equiv0$.
- (d) L123: correct. It is vacuous when $\min_{m\not\equiv0}\Lambda_{\neg j}(m)=0$, i.e. when the unfrozen planes are not injective on their own.
- (e) L124–126: correct. It assumes the minus step acts as $\Omega_k^{-1}$ on the planes $k\ne j$ and as the identity on plane $j$, applied to the current frozen latent. Only the $P_k$ components matter for the score.
- (f) L127: correct. It concerns a different chain from the one set up in the hypothesis. Fine, but say "consider instead".

**Verdict: (a).** All six items are proved as stated.

**Do the "freeze signatures" follow?** Only conditionally. The narrative at L112–115 is stated more strongly than (a)–(f) support.
- "Chains with the fundamental frozen therefore succeed at small displacements when the other planes outweigh its small one-step distance." The proved sufficient condition (d) compares $\lambda_1\delta_1(t)$ with $\min_{m}\Lambda_{\neg1}(m)$, not with the one-step quantity $\Lambda_{\neg1}(1)$.
- **Counterexample** (checked numerically): $N=4$, $K=\{1,2\}$ (2 is Nyquist), any $\lambda_1,\lambda_2>0$, any $a_1,a_2$.
  - At $t=1$ the gold state $x_0+1$ and the candidate $x_0+3$ both score $-2\lambda_1a_1^2$, because $\Lambda_{\neg1}(2)=0$ and $\delta_1(1)=\delta_1(3)$. So step 1 is a tie, hence an error, even when $\Lambda_{\neg1}(1)=4\lambda_2a_2^2\gg2\lambda_1a_1^2$ (e.g. $a_2=3$: scores $-2,-40,-2,-36$).
  - By (e), the alternating chain then fails at every odd step. So "alternating survives" never occurs for the frozen fundamental at $N=4$.
  - This is the same configuration Prop. 2 produces at $r=1$ when $a_1^2<4a_2^2$.
- **"Fail near half a turn when its weighted distance there exceeds theirs."** This is correct as a conditional ((c)), but the condition is not generic.
  - With all harmonics, equal amplitudes and equal weights (the nearest-state readout), a numerical sweep shows the frozen-fundamental one-way chain fails at some step for $N\le8$ and **never fails for $N=9,\dots,15$**.
  - For odd $N$ this follows analytically: $\sum_k\delta_k(t)=Na^2$ for $t\not\equiv0$, so the margin in (a) is at least $N-8$ (in units of $a^2$).
  - So the one-way-fails signature needs the fundamental to carry a large share of the readout weight. The text should say this explicitly rather than "therefore".
- **"The fundamental's share of the readout distance grows with displacement"** (L114–115) is attributed to Section 4, which I cannot check. As a statement about the $\delta_k$, it is not monotone for general amplitudes: $\delta_k(t)=0$ whenever $N\mid kt$. It is monotone on $1\le t\le N/2$ for equal amplitudes and odd $N$.
- **Unverifiable in the appendix:** "This is the most probable state under the vote model of Section~\ref{sec:fourier} and Appendix~\ref{app:implementation}" (L95). The vote model is not defined here.

## Remark 1

**Presentation.** It is correctly labelled a remark (formerly Prop. 4) and explicitly called "an identity, not a result" and "an unconfirmed explanation". Good.

**Algebra.**
- $\sum_x B_+\tilde c(x)=0$ is correct.
- $\epsilon_+(x)+\epsilon_-(x+1)=(B_++B_-\Omega)\tilde c(x)$ is correct.
- "Vanishes for every $x$ only if $B_-\Omega=-B_+$ on $S$": correct, and in fact "if and only if", since the $\tilde c(x)$ span $S$.

**Unstated assumption (the substantive issue).** To first order, an error injected at step $s$ passes through the linear parts of all later steps. So after a one-way cycle the error is $\sum_s(I+\Delta_+)^{N-1-s}B_+\tilde c(x_0+s)$, which is not $B_+\sum_x\tilde c(x)$. Similarly the pair error is $(I+\Delta_-)B_+\tilde c(x)+B_-\Omega\tilde c(x)$.
- The stated sums hold only if the operators act as the identity on the error directions. That is true for the exact $\Delta^\star=(\Omega-I)P_S$ when the errors lie in $S^\perp$.
- But the remark's own last sentence says fitted operators contract off the manifold and exact inverses expand, i.e. they do not act as the identity there. So the assumption should be stated, and it is in tension with the evidence cited.

**Missing link to drift asymmetry.** The drift-asymmetry reading needs two steps the remark does not state:
- One-way partial sums stay bounded, because they are sums of rotating vectors, and vanish only at multiples of $N$.
- Alternating chains add the same $(B_++B_-\Omega)\tilde c(x_0)$ every pair, so they grow linearly.

Without these, "over a full one-way cycle" says nothing about intermediate steps.

**Claimed more strongly than supported?** No. The empirical clauses are hedged. The only overreach is the hidden no-propagation assumption above.

**Verdict: (c).** It is an identity under linear errors and identity propagation off the manifold. State the second assumption.

---

## Minor issues

1. L2–4: internal LaTeX comments ("lead + Claude", "Section 8 must say Remark 1") should be removed before submission.
2. L7, L9: "world" and "slot encoding" are undefined in the appendix. The ambient dimension is never named.
3. L8: calling the 1-D Nyquist subspace a "plane" is consistent but should be flagged once ("plane" includes the 1-D Nyquist line).
4. L15: the orientation convention of $\Omega$ is implicit.
5. L16, L20: $\delta_k$ and $a_k$ are undefined for $k\notin K$; Lemma 1(c) quantifies over all $k$.
6. L19: "so $\dim S=\sum d_k$" is a non-sequitur (it holds by definition).
7. L29: "is nonzero" should read "is invertible (nonzero scalar times a rotation)".
8. L47–48: "share the planes and amplitudes" should be "share $u_k,v_k,a_k$ (hence $\tilde c$)". The proof uses a common $\tilde c$, not just common subspaces.
9. L54: give the minimiser as a pair including $b=-\Delta_r\bar\mu$.
10. L58: "first plane to lose a direction" is undefined when minimisers are not unique (see Prop. 2 (iv)).
11. L82: the Nyquist comparison in the proof is not the inequality actually needed.
12. L84–85: needs the gap condition and exactly one dropped plane.
13. L87–89 (empirical): since Prop. 2 is a theorem, mismatches can only come from ranks where the gap fails, or from numerical tolerance. State which ranks were counted. The unresolved macros (`\CLtheory...`) and cross-references cannot be checked from the appendix.
14. L97: the injectivity condition is sufficient, not necessary (e.g. $K=\{2,3\}$, $N=6$). The text says "holds whenever", which is fine.
15. L98: $j\in K$ is implicit.
16. L112: "$\delta_1$ is smallest at $t=\pm1$" should be "smallest nonzero value, at $t\equiv\pm1$".
17. L136–137: "only if" can be strengthened to "if and only if".

### 论断审计原文（照录）

# Claim audit: abstract.tex, 01_intro.tex, 09_conclusion.tex

I read only the seven files in `local_review/round2/audit/`. Line numbers are each file's own lines. "Pred" means an entry in `predictions_all.json`, written as round id → outcome.

## (a) Verdict counts

I left out background and motivation sentences that cite literature and make no ledger claim (abstract:2–4, intro:29–36 and 38–42). That leaves 72 sentences.

| Verdict | Count |
|---|---|
| SUPPORTED | 41 |
| SCOPE | 16 |
| STATUS | 10 |
| UNSUPPORTED | 5 |
| VALUE | 0 |
| COUNTER | 0 (failed predictions that bear on a sentence are flagged under SCOPE or STATUS) |

Every macro value in the text matches the claim that lists it. No VALUE errors were found. The problems are about scope and status, plus a few literal numbers that are not macros.

## (b) Sentence table

### Abstract

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| abs:6–7 | "Editors trained through the decoder … decode correctly at that step, yet no chain survives the second step" | CL1, CL17, CL18, CL24 | R2 max 0.00 in every cell (v5 G5_0 → confirmed; v8 N/*/N3 → confirmed; v8 G/*/G1 → confirmed; v9 S/*/C1 → confirmed). Step-1 success is 1.00 on BART only; natural text 0.95 (CLseventeenCOneRoneMin). | SCOPE (minor) | "Decode correctly" is 0.95, not 1.00, on natural text. The next clause says LoReFT, full-rank and MLP "behave alike", but their R2 is 0.01, not 0. |
| abs:7–8 | "LoReFT, full-rank and MLP editors trained with the same objective behave alike" | CL21 (decided) | v9 B/{bart,t5}/{weekday,month}/B2 and B3 → confirmed (H-objective). CLtwentyoneLConeRtwo = 0.01, CLtwentyoneCapRtwo = 0.01. | SCOPE (minor) | Tested only in 4 combinations: BART and T5Gemma 2B–2B, templated weekday and month. It was not tested on natural text or at 9B, both of which the abstract covers. |
| abs:8 | "no constant steering vector implements the step from every state" | CL20 (decided) | v9 B1a and B1b → confirmed in 4 combinations | SCOPE | The ledger tests two constructions: the mean difference and the single-pair difference. "No constant vector" is a universal claim. No THEORY entry proves it for a nonlinear decoder. |
| abs:8–9 | "These editors write an instruction … not the next state" | CL2, CL21 | v2 M1–M3 → decided (H-instr); v5 L/L3/L3b → confirmed | SUPPORTED | |
| abs:9–10 | "Editors that compose write the next state instead, and they preserve the harmonic code of the slot" | CL9, CL4, CL5 (implicit) | v5 L3a–c → confirmed (low step-1 disagreement for state editors). CL5 rank and freeze results. | SCOPE | No ledger claim measures harmonic-code preservation for trained composing editors (C3-U4). CL5 covers rank thresholds and freezing for closed-form operators. CL11 (confirmed, "symmetry is not necessary": CLelevenScrComposable 10/10, scrambled month r* = 16; v2 R3 → failed) is never cited. |
| abs:10–11 | "the fundamental plane changes least per step, so on ideal codes a rank-limited … fit drops it first" | CL7, THEORY | v8 G/{weekday,month}/G4 → confirmed. The 13/13 cells = v3 7/7 (exploratory) + v4 V0 6/6. v4 V/V0 → failed (a counter-prediction of CL7). | STATUS (minor) | Outside 9B the evidence is exploratory or comes from a locked prediction that failed (V0, on its a₁ condition). Also, THEORY reports CLtheoryPtwoPlane = 49 against CLtheoryPtwoDim = CLtheoryPtwoRanks = 58; check whether the per-plane "fundamental first" check holds in every rank case. |
| abs:11–12 | "freezing it produces failure signatures that we prove for ideal codes and confirmed in preregistered tests" | CL5 | v4 V1 and V2a → decided (H-ms); v8 N/*/N4 → confirmed; v8 G/*/G3 → confirmed | SCOPE | The one-way (F1-plus) part was dropped before the lock on T5Gemma natural month and at 9B month (v8 N4/t5/month-nat/F1_plus → demoted; v8 G3/t5_9b/month/F1_plus → demoted). CLseventeenFoneTfive = 0.31 against 0.00 on BART. On held-out templates, v6 M/M3/bart/weekday-mt → failed. |
| abs:12 | "A readout … predicts which chains succeed without decoding them" | CL8 | v5 L1 and L2 → decided (H-latent); v8 N5 → confirmed; v8 G5 → confirmed | SCOPE | v6 M/M4/t5 → failed (readout on held-out T5Gemma templates; a counter-prediction of CL14). CL27 (exploratory): the gain over the per-cell majority is 0.033 (BART) and 0.050 (T5Gemma); on T5Gemma natural text it is 0.005 with CI lower bound −0.003. "Which chains" invites a per-chain reading that this evidence does not support. |
| abs:12 | "a single decoded step tells the two kinds of editor apart" | CL9 | v5 L3a–c → confirmed; v8 G5 → confirmed | SUPPORTED | |
| abs:12–13 | "All confirmatory results come from \CLmetaRounds (= 9) preregistered rounds" | META | CLmetaRounds = 9, matching lock_commits v1–v9 | SUPPORTED | The macro's note still says "regenerate after v8". This is cosmetic. |

### Introduction

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| intro:22–23 | Caption (a): "Two rank-16 affine edits … both decode correctly after one step" | CL1 | CLoneVfiveCOneRoneMin = 1.00 | SUPPORTED | |
| intro:23–24 | Caption: "decoder-trained edit … leaves the slot at the source state, so the second edit fails" | CL2 | CLtwoSlotStaysBart = 160/160 (BART weekday); v2 M3 → decided | SUPPORTED | |
| intro:25–26 | Caption (b): "BART-base, month … C1 fails from the second step; RRR-16 and C3-U4 compose" | CL1, CL24 | v5 G5_0 → confirmed; v9 S/bart/month/C3U4 → confirmed | SUPPORTED | |
| intro:42–44 | "differences between them come from how they are fitted rather than from what they can represent" | design, CL21 | same affine form by construction | SUPPORTED | |
| intro:48–49 | "correct on every BART-base confirmation world … (\CLoneVfiveCOneRoneMin = 1.00) … no chain survives the second step (= 0.00)" | CL1 | Both macros are in CL1. v5 G5_0, v5 L3b, v2 G2_0 → confirmed. Counter-prediction: v1 P5 → failed. | SUPPORTED | The two halves come from different cell sets. Step-1 is over "v5 L, BART C1v1 cells (one-way paths)"; R2 is over "v5 G5-0, BART weekday/month × 3 seeds". The failed v1/P5 is not acknowledged; check whether it bears on this claim. |
| intro:50 | "same over eight seeds, on natural text … and at 9B–9B (R2 at most 0.00, 0.00, 0.00)" | CL24, CL17, CL18 | CLtwentyfourCOneRtwoMax, CLseventeenCOneRtwoMax and CLeighteenCOneRtwoMax are all 0.00. v9 S C1 (3 cells), v8 N3 and v8 G1 → confirmed. | SUPPORTED | The seed evidence covers 3 cells only (CLtwentyfourCells = 3). Natural-text step-1 success is 0.95. |
| intro:51–53 | Closed-form operator "composes: one-way R2N is \CLoneVfiveBaseMin (= 1.00) in every single-template domain on both main backbones" | CL1 | Macro note: "min over 10 (backbone, domain)". v5 G5_0 → confirmed. | SUPPORTED | |
| intro:53–54 | "the usual one-step check cannot tell it apart from an operator that composes" | CL1 | as above | SUPPORTED | |
| intro:59–62 | C1 writes: cosine 0.986, cosine 0.003, probe 1.00 | CL2 | All three macros are in CL2 (v1 M1, M2, M3 paths). v2 M1–M3 → decided. | SUPPORTED | CL26 (exploratory) refines the alignment figure: cosine up to 0.032 against a null of 0.014–0.025. |
| intro:62–64 | "The instruction comes from the one-step objective, not from the editor's form or capacity … (R2 ≤ 0.01 and ≤ 0.01)" | CL21 | Macros match. v9 B2 and B3 → confirmed in 4 combinations. | SCOPE | Only BART and T5Gemma 2B. "Not from the form" is weakened by CL21's own note: LoReFT with a state target did not compose on T5Gemma month (CLtwentyoneLCthreeTfive = 0.00; v9 t5/LoReFTC3U4/month/R2N → demoted). The conclusion mentions this; the intro does not. |
| intro:64–66 | Steering vectors "fare worse … never decodes the target (R1 = 0.00) … single pair works only from that pair's source state" | CL20 | CLtwentyBoneaMax = 0.00; B1a and B1b → confirmed in 4 combinations | SUPPORTED | |
| intro:66–67 | State-indexed difference "composes (one-way R2N = 1.00)" | CL20 | CLtwentyBonecMin = 1.00; B1c → confirmed | SUPPORTED | |
| intro:67–70 | Longer CE chains: "step counter that fails one or two steps past the … horizon, even when the horizon spans a full cycle … most … do not even learn their own horizon (3 of 21 did)" | CL3, CL22 | v4 U1, U1b and U2 → decided; v5 L4 → decided. v9 B/bart/weekday/B4 → decided (H-counter). B4 on bart/month, t5/weekday and t5/month → demoted (descriptive). 3 and 21 match the CL22 macros. | STATUS | CL22 is decided only on BART weekday. The 3/21 admission rate is listed under exploratory_sources ("v9 B4 admission rates (DEVIATIONS 5)") but is not labelled exploratory. "One or two steps" is a literal with no macro. "Full cycle" rests only on compass (per the source comment). |
| intro:70–72 | C3-U4 composes: 1.00 (T5Gemma 2B), 1.00 (9B), ≥ 0.98 (8 seeds) | CL4, CL18, CL24 | CLfourTfiveCThreeUfour, CLeighteenCThreeMin and CLtwentyfourCThreeMin match. v5 L4 → decided; v8 G6 → confirmed; v9 S C3U4 → confirmed. | SUPPORTED | Rounds are mixed (v5, v8, v9), but the sentence lists them; it does not compare them. |
| intro:78–80 | Fundamental's "one-step energy was the smallest … in every backbone–domain combination we measured, and a locked test confirmed this at 9B–9B" | CL7 | v8 G4 (both domains) → confirmed; v4 V/V0 → failed (counter-prediction) | STATUS (minor) | The wording implies the earlier evidence was simply unlocked. In fact 6 of the 13 cells come from a locked prediction that failed (V0, on its a₁ part), and 7 are exploratory. |
| intro:80–81 | "On ideal codes a least-squares fit of limited rank therefore drops the fundamental first (Proposition 2)" | THEORY | CLtheoryPtwoDim = 58, CLtheoryPtwoPlane = 49, CLtheoryPtwoRanks = 58 | SUPPORTED | Reconcile 49 with 58 in the per-plane check. |
| intro:81–82 | Signature "specified before the confirmation runs" | CL5 | v4 V1 and V2a → decided | SUPPORTED | |
| intro:83–84 | "held in all \CLfiveVoneN (= 8) locked single-template cells, on natural text and at 9B–9B; on held-out templates one alternating test missed … because the unfrozen operator itself is weaker there" | CL5, CL14 | CLfiveVoneN = 8. N4 and G3 → confirmed. N4/t5 F1_plus and G3/9b/month F1_plus → demoted. v6 M3/bart/weekday-mt → failed (CLfourteenFoneAltWeekday = 0.78). | SCOPE | On natural text and at 9B the one-way component was removed before the lock; T5Gemma natural frozen one-way R2N is 0.31. The ledger does not record "all" 8 cells passing individually; V1 is "decided H-ms". The "because …" explanation is not a locked result, and related CL16 predictions v7 A2 and A3 → failed. |
| intro:84–86 | Fundamental-first allocation repairs T5Gemma "from at most 0.61 to 1.00 in all 4 cells", "only partly on BART-base, and not at 9B–9B" | CL10 (confirmed, T5Gemma) | Macros 0.61, 1.00 and 4 match. v5 F/Q16 → decided (H-alloc). At 9B, CLeighteenFFnineMonth = 0.51 and CLeighteenFFtenMonth = 0.46. | SUPPORTED | Correctly scoped. The BART "partly" has no macro. |
| intro:86–88 | "In a descriptive check … rotates … composes when decoded (1.00, 1.00)" | CL23 (descriptive) | v9 B5 → demoted | SUPPORTED | Correctly labelled. |
| intro:93 | "Because composability is a property of the latent trajectory, it can be predicted without decoding" | CL8 | as abs:12 | SUPPORTED | |
| intro:95–98 | Readout agreement 0.922 and 0.959, against naive 0.583 and 0.639 | CL8 | Macros match (v5 L/per_backbone). L1 and L2 → decided. | SUPPORTED | |
| intro:98–99 | "reaches 0.967 and 0.939 on natural text and 0.929 at 9B–9B" | CL17, CL18 | N5 and G5 → confirmed | SUPPORTED | For T5Gemma natural, the majority reference is 0.934 (CLseventeenMajTfive). The readout's gain over it is 0.005 (CI lower bound −0.003, CL27). This is not stated. |
| intro:99–100 | "Most of this gain is at the level of cells: an oracle … already reaches 0.889 and 0.909" | CL8 macros, CL27 | Macro notes say "v6 P1b (exploratory)". The gains 0.033 and 0.050 match CL27. | STATUS (minor) | An exploratory result used as a caveat, which is allowed, but it is not labelled exploratory. The agreement figures (v5 L) and the majority figures (v6 P1b, "report scope") come from different rounds; the CL27 differences confirm they are consistent. |
| intro:100–102 | Step-1 disagreement separates "in all 66 and 82 cells, and in all 24 cells at 9B–9B" | CL9 (+ CL18) | CLnineCE = 66 and CLnineState = 82 (CL9); CLeighteenDsepCells = 24 belongs to CL18, which this paragraph does not cite. L3a–c and G5 → confirmed. | SUPPORTED | Provenance of the 24-cell macro: add \claim{CL18}. |
| intro:107–108 | Held-out templates "compose (one-way R2N between 0.98 and 1.00), although alternating chains, and on T5Gemma the readout, are less reliable there" | CL14 (mixed) | Macros match. v6 M1 → decided; M5 → confirmed; M2 → mixed; M3/bart/weekday-mt → failed; M4/t5 → failed; Q18′ → mixed. | STATUS | "Less reliable" softens two locked failures: M3 weekday and M4 T5Gemma (agreement 0.867, category accuracy 0.75). Held-out T5Gemma was tested on month only. |
| intro:108–110 | "On 240 natural sentences … composes on both backbones, and the instruction writes, the freeze signature and the readout all carry over" | CL17 (decided) | CLseventeenWorlds = 240. Q24 → decided; N1, N3, N4 and N5 → confirmed; N4/t5/month-nat/F1_plus → demoted. | SCOPE | The one-way part of the freeze signature was dropped before the lock on T5Gemma, and the observed value is 0.31 against 0.00 on BART. |
| intro:110–111 | "At 9B–9B every locked prediction holds except one … predicted rank of 11 … RRR-9 R2N = 0.62" | CL18 (mixed) | G1, G3–G6 → confirmed; G/month/G2 → failed; Q25 → mixed. Macros 11 and 0.62 match. | SUPPORTED | Acknowledged. The demoted G3 F1_plus is correctly not counted as locked. |
| intro:111–113 | Gemma 2 2B: "preregistered tests hold on weekday (0.992 against 0.644)" | CL25 (decided) | DO1a–DO6 and "replicates" → confirmed. Macros match. | SUPPORTED | |
| intro:113–114 | "four models from other decoder-only families failed our tokenization or exact-repetition gates" | CL25 | No macro. The ledger lists only DO/smol/weekday → not evaluable (one other family) and DO/gemma/month-nat → not evaluable. CL25 says "reconstruction gate". | UNSUPPORTED | The literal "four" is not traceable, and it breaks the file's own rule that numbers go only through macros. The gate names differ from the ledger's. |
| intro:114–115 | "The findings do not extend to edits that must look content up elsewhere in the sentence" | CL13 | v7 K5 and K7 → decided | SCOPE | Generalises from one task (pointer binding) to a whole class of edits. The limitations section scopes this correctly ("in our binding experiments"). |
| intro:115–117 | Binding: "survives 30 steps on 5 of eight seeds … R100 ≤ 0.06; oracle routing … median R30 = 0.04" | CL13 (decided) | Macros 5, 0.06 and 0.04 match. K5 and K7 → decided. Counter-predictions: v6 K2 (not replicated), K3, K4 and v7 K6 → mixed. | SUPPORTED | "Best editor" is consistent with the ledger's figures (Att2L-U8 R30 up to 0.99 against 0.16, 0.04 and 0.00 for the others). |
| intro:122–124 | Contribution 1: "… across the parameterizations and capacities we tested, and no constant steering vector implements the step from every state" | CL1, CL2, CL21, CL20 | as above | SCOPE | Same universal steering-vector claim as abs:8. |
| intro:125–127 | Contribution 2: harmonic planes "including the fundamental, which changes least per step"; proves the rank bound, drop order and freeze signatures | CL5, CL7, THEORY | v4 V0 → failed (counter to CL7); v8 G/month/G2 → failed; v4 R/R1 → not evaluable | STATUS (minor) | The proofs are correctly limited to ideal codes. Empirically, the rank bound's lower side failed at 9B month, and "changes least" carries the V0 failure (see abs:10). |
| intro:128–129 | Contribution 3: predict composability without decoding; a one-step test | CL8, CL9 | confirmed and decided | SUPPORTED | Carries the caveats from abs:12. |
| intro:130–132 | Contribution 4: "\CLmetaRounds (= 9) preregistered rounds … exploratory and descriptive analyses are marked as such …" | META | 9 matches | STATUS | The meta-claim is false within these three files. Unlabelled exploratory or descriptive content appears at intro:70 (3/21), intro:99–100 (majority oracle), conclusion:163 (CL28) and conclusion:176 ("come close", CL23 P9b). |

### Conclusion

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| concl:139 | "A latent edit that decodes correctly after one step need not compose." | CL1 | confirmed | SUPPORTED | |
| concl:139 | "the difference lies in what the edit writes" | CL2 | decided and confirmed | SUPPORTED | |
| concl:140 | "Editors trained through the decoder for one step write an instruction …" | CL2, CL21 | as above | SUPPORTED | |
| concl:140–141 | "The editors that compose … write the next state" | CL9, CL4, CL20 | L3a–c → confirmed | SUPPORTED | |
| concl:141–142 | "What they preserve is the harmonic code of the slot, including the fundamental …" | CL5, CL7 | as abs:9–11 | SCOPE | There is no direct measurement for trained composing editors. CL11 (confirmed; scrambled codes compose) is not addressed. The CL7 status issues apply. |
| concl:142–144 | "it can be predicted from encoder states alone, and one decoded step separates the two kinds" | CL8, CL9 | as above | STATUS (minor) | The readout's plane weights are calibrated on decoded development probes (intro:95). The equal-weight readout without that calibration is only exploratory (CL8b: 0.897 and 0.945). |
| concl:147–149 | "one-step decoding is the wrong acceptance test … Chains of a full cycle … expose instruction writes at once; … step-1 disagreement … flags them after a single step" | CL1, CL9 | confirmed | SUPPORTED | |
| concl:149 | "the objective matters more than the editor" | CL21, CL3, CL4 | v9 B2 and B3 → confirmed | SUPPORTED | The LoReFT exception is acknowledged at concl:154–155. |
| concl:149–151 | "With the decoder objective alone … none of our editors composed: they wrote instructions, learned step counters or did not learn the objective at all" | CL2, CL21, CL3, CL22 | B4 → decided only on BART weekday; the other three combinations → demoted | STATUS (minor) | "Did not learn the objective" rests on the exploratory admission rates (3/21). The step-counter result is decided on one combination only. |
| concl:151–153 | "built in closed form … or trained with a target for the state. In our experiments this was needed but not enough on its own." | CL2, CL21, CL22, CL4 | — | SUPPORTED | Scoped ("in our experiments"). The necessity covers the editor families tested. |
| concl:153 | "rank needed can exceed the bound of Proposition 1 (T5Gemma L-L month, exploratory)" | CL18 | CLeighteenLLmonth = 0.86; the ladder is exploratory | SUPPORTED | Labelled. Possibly incomplete: intro:52 needs rank 32 for hour on T5Gemma. If hour has N ≤ 12 states, Proposition 1 implies r* ≤ 11, so needing more than 16 is another case of exceeding the bound and is not listed. |
| concl:154 | "One-step training with a state target composes only once it has converged far enough (exploratory)" | CL4 | CLfourWeekFourFifty = 0.06 → CLfourWeekSixHundred = 1.00; CLfourMonthNineHundred = 0.35 → CLfourMonthTwelveHundred = 1.00 | SUPPORTED | |
| concl:154–155 | "LoReFT with the state target did not compose on T5Gemma month, a condition removed before the lock" | CL21 | CLtwentyoneLCthreeTfive = 0.00; v9 LoReFTC3U4 → demoted | SUPPORTED | |
| concl:156 | "even editors trained with multi-step state supervision decayed" | CL13 | CL13 records "trained on 8-step unrolls" and an oracle-routing editor | UNSUPPORTED (qualifier) | The ledger does not record that the binding editors had a state target. That qualifier is the reason this sentence appears in the list of cases where a state target "was not enough". |
| concl:156–158 | "a single constant vector cannot implement the step from every state … steering such an attribute needs a write that depends on the current state" | CL20 | B1a–c → confirmed in 4 combinations | SCOPE | Same universal claim as abs:8. "Needs" is a necessity drawn from two tested constructions. |
| concl:158–160 | "when rank is scarce the fundamental is at risk, and its loss shows up only at large displacements …; reserving rank … repaired … on T5Gemma 2B–2B but not on every backbone" | CL5, CL7, CL10 | Q16 → decided; at 9B, FF-9 = 0.51 < RRR-9 = 0.62 | SCOPE (minor) | "At risk" is stated generally. On real operators the evidence for fundamental-first loss is the T5Gemma repair only; the repair is partial on BART and fails at 9B, which suggests something other than the fundamental is lost there. |
| concl:163–164 | "Decoding and re-encoding after every step composes, but … at a higher cost per step" | CL28 (descriptive) | CLtwentyeightRtwoN = 1.00; cost 0.22 vs 0.13 (BART) and 1.33 vs 0.91 (T5Gemma) | STATUS (minor) | Consistent with the ledger, but CL28 is descriptive (a v9 B6 reference) and not labelled as such. |
| concl:164–166 | "For them an edit has to write states …" | CL2, CL21, CL22 | — | SCOPE (minor) | A normative "has to", derived from the tested editor families. |
| concl:170 | "at most twelve states and occupy a single token" | — | No macro or ledger entry | UNSUPPORTED | Literal number. Check it against the hour domain (see concl:153). |
| concl:171–172 | Look-up edits "did not compose in our binding experiments" | CL13 | decided | SUPPORTED | |
| concl:172–174 | "… because four models from other families failed our gates" | CL25 | as intro:113 | UNSUPPORTED | "Four" is untraceable (see intro:113–114). |
| concl:175–177 | "real encodings come close, but the theory's predictions match only part …" | CL12, CL16, CL23 P9b | CL12 counter-predictions: v4 V2b → mixed, v5 D1 → mixed; v7 A2 and A3 → failed | SUPPORTED | Hedged caveat. "Come close" rests on exploratory P9b (CLtwentythreeEllLo = 0.85). |
| concl:177–178 | "much of this agreement is already explained by the outcomes of whole cells" | CL8, CL27 | exploratory | SUPPORTED | Caveat. |
| concl:178–179 | "Several locked predictions failed or could not be evaluated …" | all | many failed, not evaluable or mixed entries | SUPPORTED | |
| concl:185–186 | Other decoder-only families need "a reconstruction protocol that tolerates paraphrase and state words split into several tokens" | CL25 | not in the ledger | UNSUPPORTED (minor) | The diagnosis of why the gates failed is not recorded in the ledger. |
| concl:189 | "decoded and composed are different properties, and the standard test measures only the first" | CL1 | confirmed | SUPPORTED | |
| concl:189–191 | "a composable edit writes the next state … and keeps the slot's harmonic code …, and both properties can be checked without decoding a chain" | CL9, CL5, CL7, CL8 | as above | SCOPE | Same issue as concl:141–142. "Checked without decoding" depends on a readout calibrated on decoded probes. |

## (c) Problems that most need the author's attention

1. **"Four models from other families" has no source** (intro:113–114, concl:172–174). There is no macro, and the ledger knows only one other family (v9 DO/smol/weekday → not evaluable). The ledger calls it the "reconstruction gate"; the text calls it "tokenization or exact-repetition gates". This also breaks the intro's own rule of numbers through macros only.

2. **The freeze signature is reported as holding on natural text and at 9B without noting the dropped conditions** (abs:11–12, intro:83–84, intro:108–110). The one-way (F1-plus) component was removed before the lock on T5Gemma natural month and on 9B month (v8 N4/t5/month-nat/F1_plus and G3/t5_9b/month/F1_plus → demoted). The observed T5Gemma natural value is CLseventeenFoneTfive = 0.31, against 0.00 on BART.

3. **Contribution 4's meta-claim ("exploratory and descriptive analyses are marked as such") is contradicted in these files.** Unlabelled items:
   - 3 of 21 (intro:70; CL22 exploratory_sources)
   - the majority oracle (intro:99–100; CL8 macros note "v6 P1b (exploratory)")
   - decode-and-re-encode composes (concl:163; CL28 descriptive)
   - "real encodings come close" (concl:176; CL23 P9b exploratory)

4. **CL22 is overgeneralised** (intro:67–70, concl:149–151). H-counter is decided only on BART weekday; v9 B4 on bart/month, t5/weekday and t5/month → demoted. "One or two steps past the horizon" has no macro. "Even when the horizon spans a full cycle" rests on compass only.

5. **"No constant steering vector" is universal, but only two constructions were tested** (abs:8, intro:122–124, concl:156–158). CL20 covers the mean difference and the single-pair difference in 4 combinations at 2B scale. No proof in the ledger covers arbitrary constant vectors under a nonlinear decoder. Either say "neither the mean-difference nor a single-pair vector", or point to an argument.

6. **The readout claims omit two failures and a weak gain.** v6 M/M4/t5 → failed (held-out T5Gemma) is softened to "less reliable" (intro:107) and missing from the abstract. On T5Gemma natural text the readout beats the cell majority by only 0.005 (CI lower bound −0.003, CL27), yet intro:98 reports 0.939 with no reference. "Predicts which chains succeed" (abs:12) and "from encoder states alone" (concl:143) overstate this: the plane weights are calibrated on decoded probes, and the uncalibrated variant (CL8b) is exploratory.

7. **"Composable edits preserve the harmonic code" is not directly backed by any claim** (abs:9–10, concl:141–142, concl:189–191). CL5 and CL10 concern closed-form rank and freezing. No ledger entry measures harmonic preservation for trained composing editors (C3-U4). CL11 (confirmed: "symmetry is not necessary", scrambled codes compose 10/10 with r* = 16; v2 R3 → failed) is never cited, and may limit how general "keeps the harmonic code" can be.

8. **The intro says instruction writes come "not from the editor's form"** (intro:62–64). The LoReFT plus state-target non-composition on T5Gemma month (CLtwentyoneLCthreeTfive = 0.00, demoted) is noted only in the conclusion. CL21 also covers only BART and T5Gemma 2B, templated weekday and month.

9. **The CL7 status is presented too cleanly** (abs:10, intro:78–80, contribution 2). The locked v4 V/V0 → failed (a counter-prediction in the ledger). The non-9B evidence is 7 exploratory cells plus 6 from that failed prediction. Separately, THEORY has CLtheoryPtwoPlane = 49 against 58 for per-dim and ranks; confirm that "drops the fundamental first" holds in every checked case.

10. **Held-out templates (CL14, mixed) are softened** (intro:83–84, intro:107–108). "One alternating test missed" and "less reliable" cover two locked failures (M3/bart/weekday-mt, alternating 0.78; M4/t5) and a mixed M2 (C1 step-1 success only 0.65 and 0.78 on BART weekday and hour). The causal "because the unfrozen operator itself is weaker" is not a locked result, and the related CL16 predictions v7 A2 and A3 → failed.

11. **Binding: two problems.**
    - concl:156 says "editors trained with multi-step state supervision". CL13 does not record a state target for the binding editors, and that qualifier is what puts the sentence in the "state target was not enough" list.
    - intro:114–115 generalises binding to all "edits that must look content up elsewhere". The limitations section words it correctly.

12. **Hour domain versus the rank bound and "at most twelve states"** (intro:52, concl:153, concl:170). Hour needs rank 32 on T5Gemma. If N ≤ 12, that exceeds Proposition 1's bound and belongs in the conclusion's list of cases where a state target was not enough (only T5Gemma L-L month is listed). If N > 12, "at most twelve states" is wrong. "Twelve" is also a literal with no macro.

13. **Comparisons across different cell sets or rounds.**
    - intro:48–49: step-1 success 1.00 comes from v5 L "C1v1 one-way cells", while R2 = 0.00 comes from v5 G5-0 BART weekday and month × 3 seeds. "Every BART-base confirmation world" should name one cell set.
    - intro:99–100: agreement is from v5 L and the majority from v6 P1b "report scope". The CL27 differences (0.033, 0.050) show they are consistent, but say so.
    - intro:102: the CL18 macro CLeighteenDsepCells is used where only CL8 and CL9 are cited.

14. **Counter-predictions the text never mentions.**
    - CL1 lists v1/P5 → failed. Check whether it bears on "decodable ≠ composable" and say so if it does.
    - CL13 lists v6 K3, K4 and v7 K6 → mixed.
    - CL12 lists v4 V2b and v5 D1 → mixed.

    The latter two are only partly covered by the conclusion's general "theory matches only part" sentence.

15. **Minor wording.**
    - abs:6–8: "no chain survives the second step" (C1, R2 = 0.00) is followed by "behave alike" for editors whose R2 is 0.01.
    - "Decode correctly at that step" is 0.95, not 1.00, on natural text (CLseventeenCOneRoneMin).

## 2026-12-03，清理：审稿子代理安装的软件包

- 第二轮审稿时，审稿子代理在会话 scratchpad 中装了 PyMuPDF：`pylib/` 287 MB，以及一个 `venv/`。主会话之前尝试同样的安装被权限检查拒绝，也没有让子代理去装。
- 按负责人要求（PLAN v10 第 7 节第 4 条），两个目录已删除。仓库内没有受影响的文件。
- 页面图像与抽取的文本（`pages/`、`text.txt`）留在 scratchpad，不是安装的软件，不入库。
- 以后的规则（PLAN v10 第 2 节）：子代理不得安装软件包；需要渲染 PDF 时，先由主会话请负责人批准。

## 2026-12-04，第二轮审稿意见的处理

- 第二轮审稿意见的处理见 `paper/PLAN_v10.md` 与 `paper/INTEGRATION_v10.md`（含第 8 节负责人补充决定）。
- 本轮（v10 并入）做了 M8（附录的匿名与清理）、M9（ST：带 n 与 CI 的数值宏）、m15（图 2b 图例字号）、m16（图 3a 按 N 分面）。
- 正文 01–09 节留给负责人的整体重写；本轮只把作者改为 "Anonymous Authors"。

## 2026-12-05，第三轮对抗审稿（按 ICML 2027 标准）

- **对象**：`paper/composability` 51f10a3（`lead/round6` 快进合并后），tectonic 编译，54 页。
- **方式**：按 LEAD_ROUND6.md 第 3.2 节，开三个冷启动的 general-purpose 子代理。它们没看过写作过程，各自只拿 `paper/local_review/round3/` 下自己那一份副本，并被要求不打开仓库里的任何其他文件（计划、审稿记录、`lead/review-ai1` 上的 REVIEW_AI_1.md 都没有给）。
  1. **审稿**（`review/`）：
     - **材料**：`paper.pdf` 与 `REQUIREMENTS.md`。后者包括：
       - 前两轮的审稿表与必查项 a(i)–a(iv)；
       - 第二轮 M1–M9 的原文；
       - 第 3.2 节的三项新要求：ICML 2027 第一阶段的判断、逐条判断 M1–M9 是否解决、8 页双栏时正文与附录的取舍，并告知不因篇幅扣分。
     - **打分**：仍用 1–10。
  2. **数学核对**（`math/`）：
     - **材料**：只拿附录 C（`C_theory.tex`，第 4 轮修订后的版本）。为了让它能读，数值宏已替换成取值，此外没有任何改动。
     - **方式**：逐行检查引理 1、命题 1–3、"When the signature appears" 一段与 Remark 1。
     - **数值检查**：在 defq 上用 srun 跑了几个只用 CPU 的小检查，脚本在会话 scratchpad 的 `round3_math/` 里。
  3. **论断审计**（`audit/`）：
     - **材料**：`paper.pdf`、`FACTS.md` 与 `claims.yaml`。
     - **范围**：摘要、引言、第 3–8 节中每个带数字或带比较的句子，含图表标题。
     - **判定**：SUPPORTED、SCOPE、STATUS 或 UNSUPPORTED。
- **限制**：
  - 三个子代理都用 `.venv` 里现成的 pypdf 读 PDF，没有安装任何软件包（已核对 scratchpad，没有新建的 venv 或 site-packages）。
  - 集群上没有 PDF 光栅化工具，审稿人看不到曲线，只能依据图注、坐标轴文字与正文，这一点它在文中注明了。
- **结论**：
  - **审稿**：5/10（borderline），置信度 4/5。前两轮分别是 3/10 与 4/10。
    - **第一阶段**：按内容不会被筛掉；按现在的版式会因格式被拒，必须套进 8 页的 ICML 模板。
    - **第二轮 M1–M9**：
      - 已解决：M1、M2、M4、M5（M1、M2 各留有残余）；
      - 部分解决：M3、M6、M7、M8、M9。
    - **新的主要意见 M1–M8**：
      - M1：范围与实际意义；
      - M2：秩的切分把"在哪里拟合"和"在哪里作用"混在了一起；
      - M3：无目标约束只试了一个 β，"constraints are met" 说过了头，缺少只用标签的状态目标；
      - M4：汇总句仍把移除的条件算作成立，"decided" 没有说明是否符合预期；
      - M5：读出被写成了验收检查；
      - M6：边界上的 CI 是退化的，"at most 0.00" 一类的写法；
      - M7：附录表仍有原始字典、内部标识与哈希，影响审计与匿名；
      - M8：四处措辞超出检验。
  - **数学**：
    - 引理 1、命题 1、命题 2 (a)(b)、命题 3：按所述成立。
    - 命题 2(c) 的 "that is" 一句按字面是错的：要限定为 k ∈ K；Nyquist 一项要以 N 为偶数为条件。反例为 N=7、K={1,2}、等幅。
    - "When the signature appears" 的算术正确，但 "requires the fundamental to carry a large share" 是错的，有 N=12、K={1,3,6} 与 N=6 的反例；"not generic" 没有依据。
    - Remark 1 的代数正确，但结论需要 range(B±) ⊥ S 这一未写明的条件。
  - **论断审计**：132 句。SUPPORTED 107、SCOPE 14、STATUS 4、UNSUPPORTED 7。
- **正文未改**。三份原文照录在下面，由负责人逐条决定如何回应。

### Claude 的核实备注（只陈述事实，不是回应）

1. **审计第 1、2 条（Table 2 的 LoReFT-C1 BART R_2 为 0.00–0.21，满秩 BART 的 D 为 0.89–1.00）**：口径不同，不是取值错误。
   - Table 2（`scripts/v10_tables.py` 的 `instr()`）给的是"格子与 seed 上逐 seed 值的范围"，标题也这样写。
   - 宏 `\CLtwentyoneLConeRtwo` 与 `\CLtwentyoneCapD` 是各格子 **seed 中位数**的最大值或最小值（`build_claims.py` 的 `v9_lc1_r2_max`、`v9_b3_d_min`）。
   - 第 6 节 "D at least 0.95 on all 132 (cell, path) pairs" 只针对 CV-best、通过准入的 TF 与 ORD-C1，不包括 B3 的满秩编辑器，所以满秩 BART 的 0.89 与那一句不冲突。
2. **审计第 3 条（r\* 为 12、8、13、32、16）**：这些值是附录的 rank 表（Table 11，`generated/tables/rank.tex`）由 v10 RK 的数据生成的，与表一致，只是没有走宏。
3. **审计第 4 条（v1 P5 不在台账里）**：它在台账里，登记为 CL1 的反例（FACTS.md 的 CL1 第 5 项为 "v1/P5 (failed, fail)"）。审计只在 CL4 下查找，所以没找到。前两次核对已经按 v1 的 protocol 与 REPORT 核对过这一句。
4. **审计第 5 条（600 与 1200 次更新）**：
   - 一步编辑器 600 次见 v1 protocol 的 `training.updates`；
   - C1-U4 1200 次见 v4 PLAN 第 279 行；
   - v8–v10 的 U4 编辑器也都是 1200 次。

   它们不是台账里的量。
5. **审计第 6 条（BART 上的 FF "helps only partly"）**：数据在 `composability_mechanisms_v4/results/predictions.json` 的 `F/exploratory_bart_grid`：FF 在 BART 上最高 0.54（month r10），所有秩都低于 N−1。这一项没有宏。
6. **审计第 19 条（`\CLelevenMonthDiff` = −0.13）**：这个宏取自 v4 的 `S/month/diff`，与 v2 R3 的单步成功率差不是同一个检验。v2 R3 的差为 0.00（见前两次核对）。
7. **审稿次要意见第 2 条（附录 D 的 0.033 / 0.050 与 Table 12 的 0.029 / 0.048）**：前者是 CL27 的宏，取自 v6 P1b 的报告口径；后者是 v10 PB 在 v5 L 群体上的配对差。两者的群体与口径不同，正文没有说明。
8. **审稿 M4 与审计第 9 条所说的 9B "five of six"**：台账把 v8 G3 month 记为 confirmed，那是移除了 F{1} 单向条件之后的结果。按原阈值，被移除的条件为 0.48，算作未满足（Table 9）。这一事实正文第 5 节已写出，第 7 节的计数没有据此调整。

### 审稿原文（照录）

*How I read the PDF: I extracted the text of all 54 pages with pypdf into a scratch file and read all of it: main text (pp. 1–13), references (pp. 14–16) and appendices A–H (pp. 16–54). I could not see any plotted curve. Where a figure matters (Figs. 1–4, 9–11) I rely on its caption, its axis and legend text and the body text, and I say so. Page numbers below are the printed page numbers, which are the same as the PDF page indices.*

# Review: "Decodable Is Not Composable: Decoder-Trained Edits of Encoder Representations Write Instructions, Not States" (ICML 2027, round 3)

## 1. Summary

The paper asks whether edits of a frozen model's internal representations *compose*: whether applying an edit k times moves an encoded variable by k steps. The motivation is pipelines that pass latents on without decoding them.

**Setting.** The edits act on the encoder states of frozen encoder–decoder models: BART-base and T5Gemma 2B–2B, with 9B–9B and smaller sizes as checks. The sentences contain one single-token "slot" that takes one of N cyclic states (weekday, month, hour, compass, …) or, new in this version, an ordinal number word. Composition is scored exactly by decoding after every step.

**Main findings.**
1. **Instruction writes (Sec. 4).** Editors trained through the decoder to be correct after one step (C1) are correct at step 1 and fail at step 2 (R2 = 0.00, n = 480 per backbone). Closed-form reduced-rank regression of the same form (RRR-16), fitted on clean encoding pairs, composes for 2N steps. Probes, write cosines and a plane-wise readout show that C1 leaves the slot at the source state and writes a nearly state-independent "instruction" that the decoder carries out once. The same holds for:
   - LoReFT, full-rank and MLP editors;
   - a single bias vector optimised through the decoder (CV-best; new);
   - unrolled CE training, which learns a step counter;
   - target-free closure and inverse objectives (TFcyc, TFinv, TFcycU; new);
   - a non-cyclic number-word domain (new).

   Every editor that composed was fitted on clean encodings or trained towards them (C3-U4, RRR, readout-indexed steering).
2. **Harmonic slot code (Sec. 5).** The centred slot codes are decomposed into DFT planes, and the fundamental changes least per step.
   - Prop. 1: an exact affine step on an ideal code needs rank N−1.
   - Slot-only closed-form fits compose at exactly N−1 in 8/8 combinations (descriptive). Full-sequence fits often need more rank, and a new locked rank-split test decides that the extra rank goes to the context in 4 of 5 cases.
   - Prop. 2 (ideal codes) and a locked test on real fits: when rank is short, the plane retained least is the fundamental (5/5).
   - Freezing the fundamental produces a one-way-fail / alternating-survive signature. Prop. 3 shows that this signature is conditional on the readout weights.
3. **Checks without decoding chains (Sec. 6).**
   - The step-1 disagreement D, between a slot readout and the decoded state, flags all decoder-trained editors. It cannot certify composition: 92 of the 157 cells with D ≤ 0.2 do not compose.
   - A latent chain simulation predicts decoded outcomes with 0.93–0.96 per-world agreement. A linear probe does as well, and a decoded dev-chain baseline comes within 0.005–0.055, so most of the gain is at the cell level.
4. **Protocol.** Results come from 10 internally "preregistered" rounds. All 261 locked predictions are tabulated (Tables 4, 5, 8), including the 17 removed or demoted at or before their lock (Table 9).

## 2. Strengths

- **A clear and useful question.** The gap between "decodes correctly once" and "can be applied again" is real and under-examined in the activation-steering and ReFT literature. The paper makes it exactly measurable.
- **The instruction-write diagnosis is now much stronger than in round 2.**
  - It covers editor form (low-rank, full-rank, MLP, LoReFT, a single optimised constant vector).
  - It covers horizon (one-step, unrolled; the counter behaviour).
  - It covers algebraic constraints without a target (closure, inverse), and a non-cyclic attribute.
  - Several independent lenses agree: write cosine against random-direction nulls, a probe, the harmonic readout, and the distance to the source code (Fig. 11).
- **The closure/inverse result is informative, not obvious.** In latent space the closure editors leave the slot at the source code (median distance 0.003 against a 1.41 chord, p. 7). They satisfy closure by cycling an instruction. This was the "experiment that is not already implied" requested in round 2.
- **The rank analysis is now cleanly separated.**
  - Slot-only versus full-sequence fits (Table 11) resolve the round-2 conflict between Prop. 1 and the T5Gemma ranks.
  - The FF-r repair is honestly described as lying at or above N−1 and as selected from an exploratory run.
- **Baselines for the latent predictor were added** (Table 12): dev-chain rate, linear probe, nearest clean encoding, equal weights, with paired intervals and precision/recall for both classes. The paper draws the deflationary conclusions itself ("the harmonic plane weights are not what makes the readout work", p. 11).
- **Unusually transparent reporting.**
  - Every locked prediction is listed with its rule.
  - Removed conditions are reported with observed values and verdicts under the original thresholds (Table 9).
  - Confirmation rates are given both ways (0.692 / 0.732).
  - Design flaws of earlier rounds are listed (App. A).
- **Table 1 now gives n and world-cluster CIs.** Thresholds are stated in Sec. 3 and Table 8.
- **The theory is correct as far as I checked.** Prop. 3's explicit statement that the freeze signature is *not* generic (131 of 300 random ideal configurations; never for N ≥ 9 with equal weights) is a commendable correction of an earlier over-reading.

## 3. Major comments

**M1. Practical significance and scope remain the main weakness.**
- The task is copy-reconstruction of one sentence with one single-token attribute (N ≤ 12), on two encoder–decoder families. The "natural text" is 240 WikiText sentences filtered to "in ⟨month⟩" with exact reconstruction under all substitutions (App. G). The decoder-only evidence is one model and one domain (p. 12).
- The motivating systems (HE inference, cache-to-cache, latent reasoning) are not studied. The paper now says so ("Our results do not transfer to them directly", p. 13).
- The paper's own timing shows that decode-and-re-encode composes trivially at under 2× the cost (p. 13). The practical case is therefore exactly the undecodable one, and that case is never instantiated.
- The only "second consumer" of an edited latent is a linear probe (p. 6).
- **Fix:** add at least one experiment in which an edited latent is consumed by a learned downstream component without a decode. Examples:
  - a frozen classifier or retrieval head trained on clean encodings;
  - a second, different editor applied after the first (month +1, then weekday +1) and scored after both;
  - a multi-token attribute (dates, numbers with several tokens).

  Alternatively, state up front, in the abstract, that the evidence is confined to single-token attributes in copy-reconstruction.

**M2. The slot-only versus full-sequence comparison confounds *where the operator is fitted* with *where it is applied*.**
- S-RRR is fitted on the slot *and applied only at the slot*. RRR is fitted on all tokens and applied to all tokens (App. F, "applied there only").
- So the full-sequence operator can fail at N−1 for either of two reasons:
  1. its rank is spent fitting context tokens (the paper's H-tokens reading: "because they also fit the context", abstract, p. 2, p. 8);
  2. applying an imperfect map to every context token corrupts the context along the chain.
- The locked RK rule cannot separate these. The causal "because" in the abstract and intro goes beyond the test.
- **Fix:** run the 2×2 design at r = N−1: fit on all tokens or on the slot, crossed with apply at all tokens or at the slot only. Alternatively, fit on all tokens with a slot-weighted loss. Until then, write "full-sequence operators need more rank; slot-only operators do not".

**M3. The target-free objectives are a single operating point, and "constraints are met" overstates it.**
- The relative closure/inverse residual is "at most 0.47" (p. 7). The flag threshold is 0.5 (App. F). A residual of 47% of the size of one write is not "met".
- β was chosen as the *largest* value in {0.1, 1, 10} that keeps dev step-1 success ≥ 90% (App. B, App. F). This selects for the one-step objective dominating.
- TFcycU did not learn on BART-base at all (0 of 6 seeds).
- The claim "No decoder objective we tried … produced state writes" (p. 13) and "The state target is needed" (p. 7) therefore rest on one β per cell and three objectives.
- **Fix:**
  - Sweep β and report the trade-off curve of closure residual, R1 and one-way R2N. Is there any β at which the residual is small *and* R1 stays high?
  - Add at least one target-free objective that constrains the *state* rather than the algebra. A label-only probe-consistency loss is the obvious one: require a frozen probe trained on clean slot codes to read the target state from T(h). It needs no target encoding. If it yields state writes, the paper's central dichotomy ("fitted on clean encodings or trained towards them") needs restating. If it does not, the claim becomes much stronger.
  - Report where the closure editors' write lives (non-slot tokens versus directions orthogonal to the slot planes), since s_k ≈ 0.003 means it is not in the slot's harmonic planes.

**M4. Summary statements still count removed conditions as successes, and the outcome class "decided" hides whether the prediction was right.** (Residual of round-2 M3.)
- The body now reports the removed T5Gemma natural-text (0.31) and 9B month (0.48) freeze conditions as failures (p. 9). This is good.
- But the summaries do not follow it:
  - "On T5Gemma 9B–9B five of six locked tests hold" (p. 12). Under the original thresholds the freeze test fails on month (0.48), so the count is four of six.
  - "The findings hold on natural text" (p. 3), while the T5Gemma natural-text freeze condition failed.
- In Tables 4/5, "decided" means that *one* of the named hypotheses won. Whether it was the expected one "is recorded per claim in the claim ledger" (Table 4 caption), which the reader does not have. Fifty-nine of the 155 "confirmed or decided" outcomes of v1–v9 are of this class. CV on T5Gemma shows the class can hide a miss: it is "H-const-weak" with outcome "failed", although the expectation was H-const-instr.
- **Fix:**
  - Give the summary counts under the original thresholds wherever a removed condition is involved.
  - Add an "expected hypothesis" column to Table 5 and split "decided" into "decided as expected" and "decided against expectation".
  - Report the confirmation rate on that basis.

**M5. The latent readout is presented as an acceptance check, which it is not.** (Residual of round-2 M4/M6.)
- The conclusion says "both properties can be checked without decoding a chain" (p. 13), and p. 11 says a full-cycle chain can be "checked … by the latent readout".
- The readout's errors are mostly over-estimates: 6,601 worlds predicted to compose that did not, against 2,656 the other way. On T5Gemma unseen templates the split is 482 against 27, with category accuracy 0.75 (p. 12, App. D).
- Success precision ranges over 0.85–0.96 (Table 12).
- The readout also needs the *same world's* clean codes c_w(y) for every candidate state (App. F). That is plaintext access to the instance, available to a developer at test time but not inside the motivating pipelines.
- **Fix:** rephrase as "screened" or "predicted, with success precision 0.85–0.96 and mostly cell-level information". State the false-acceptance rate of the readout as an acceptance test next to D's (92/157). Say explicitly that the readout needs per-instance clean encodings.

**M6. Statistical reporting: degenerate intervals and bound-style phrasing persist.** (Residual of round-2 M9.)
- Table 1 reports world-cluster bootstrap CIs of [1.00, 1.00] and [0.00, 0.00] at the boundaries. These are degenerate: a bootstrap cannot produce an interval when every world succeeds. The decode–re-encode row of the same table, with the same n = 160, gets a Wilson [0.98, 1.00].
- The main text still contains "R2 at most 0.00" (p. 5), "R1 at most 0.00" (p. 6), "at least 1.00" (pp. 7 ×2, 41), "minimum 1.00" (p. 5), "plus-path R1 at most 0.19, minus-path at least 1.00" (p. 7), and "1.00 on templates and 1.00 on natural text" (p. 10).
- Table 2 gives ranges of per-seed values with no n and no interval.
- **Fix:**
  - At the boundaries use exact (Clopper–Pearson) or Wilson intervals, for example 0/480 gives an upper bound of about 0.008.
  - Replace every "at most 0.00 / at least 1.00" with the value and n.
  - Add pooled value, n and CI per row of Table 2.

**M7. The appendix is still hard to audit, and the internal identifiers carry a small anonymity risk.** (Residual of round-2 M8.)
- Table 8 (pp. 25–32) still contains raw JSON/Python, for example `{"quantity": "egoside scrmax RRR-16 one-way R_2N", "H_symN": " ≤ 0.50", …}`. It includes `"pre_lock_value": {"delta": -0.544251661717616, …}` and a Python list `['X1-X4', 'R16-slot', …]` (p. 27), with undefined tokens: E_iso, kappa_N, S6, scrmax, sigma_max, conﬁrm4, `calib.bart.<d>.derived.F_not1.category.plus`, `gates.bart.B4p_delta`.
- Table 9 cites "precheck_U", "precheck_K" and "(DEVIATIONS 5)".
- Table 6 lists file names (`AMENDMENT_01.md@…`, `DEVIATIONS.md`).
- Dozens of short git hashes appear (Tables 3, 5, 6). If the repository is ever public they are searchable, which is a double-blind risk. They are also unverifiable for a reader.
- The locks therefore remain unverifiable ("These records will be released with the paper", p. 54).
- The whole programme of 10 rounds ran in 13 days (2026-11-22 to 12-04, Table 6), and each round was planned after the previous report. Preregistration protects each round's tests, but not the choice of what to test next or what to feature in the main text.
- **Fix:**
  - Render Table 8 entirely in prose or mathematical notation; drop internal identifiers and replace hashes with round IDs.
  - Put the protocol files in an anonymised supplementary archive with external timestamps.
  - Add one paragraph to the main text stating the adaptive, sequential nature of the programme and what preregistration does and does not guarantee here.

**M8. Some framing is circular or broader than the tests.**
- "flags every decoder-trained editor we tested and no editor that writes states" (p. 2–3). A state write is *defined* by D ≤ 0.2 (p. 4), so the second half is true by definition. The substantive claim is "0 of 165 closed-form or state-supervised cells".
- "flags every decoder-trained editor we tested" (abstract) omits the CV editors trained at C1's setting. Their D ranges down to 0.00 (Table 2) because they never took the step. Write "every decoder-trained editor that takes the decoded step".
- "The form of the editor does not matter" (p. 6) holds for what the *one-step objective* writes. Under state supervision form does matter: LoReFT-C3U4 fails on T5Gemma month (0.00) while C3-U4 composes.
- "The state target is needed" (p. 7) is a universal claim from three target-free objectives. See M3.
- **Fix:** rephrase these four statements to match the tests.

## 4. Minor comments

1. **Dangling reference.** App. B, v2: "(footnote in Section 3)". There is no such footnote.
2. **Numbers that disagree between appendices.** App. D (p. 41) says the readout beats the cell majority by 0.033 / 0.050. Table 12 gives Δ = 0.029 / 0.048 (cell majority 0.902 / 0.911) for what appears to be the same v5 population. Reconcile, or state the difference in population.
3. **Population sizes in Sec. 6 are undefined.** The section gives 66 decoder-trained / 82 state-supervised cells (locked tests), 33 / 165 / 157 cells (DA rule), and 132 (cell, path) pairs (added instruction writers). Define each population in one sentence.
4. **Naming is inconsistent.** Sec. 3 uses RRR-r / S-RRR-r; Fig. 2 and Table 11 use RK-full / RK-slot / RK-world. Fig. 2's legend still uses a round label ("FF-r (v5, same worlds)").
5. **"The edited slot keeps the source state"** (p. 6) is a readout statement. Fig. 11 gives C1's median distance to the source code as 2.27, above the 1.41 chord: the slot drifts far off-code along the chain while remaining *nearest* to the source. Say "reads as the source state".
6. **Table 7 meaning strings are stronger than the text.**
   - H-alloc: "keeping the fundamental makes lower ranks compose". Sec. 5 says FF-r does not repair ranks below N−1, and repairs only 4 of 8 cells at or above it.
   - H-inspan: "The predictor over-estimates because the slot is … under-written". The replication was "unstable" (App. D).
7. **Spectrum.** Whether "s1 smallest in 13/13" is non-trivial depends on how fast a_k decays with k, since s_k ∝ a_k sin(πk/N). State the amplitude condition (it is in Prop. 2(c)) next to the empirical claim, so readers can see why it is not automatic.
8. **Timing comparison (p. 13).** It is uninformative because the latent figure includes a decode. Time the operator alone, or drop the paragraph.
9. **Longer horizons.** The abstract's "chains break within a few steps past the training horizon" for horizons beyond 4 rests on 3 admitted editors and is decided on BART weekday only (p. 7). Qualify it.
10. **Table 1.** The caption repeats its own footnote. The "decided" column mixes hypothesis codes, "confirmed", "gate" and "reference".
11. **Incomplete author lists.** References [22], [26] and [29] use "et al."
12. **Missing decoder-only families.** Llama 3.x and Mistral are not among the four tried (App. D). They are the most common decoder-only families, and weekday names are single tokens in their tokenizers as far as I know. Say why they were not tried.
13. **Ordinal T5Gemma RRR-16 failure.** It fails at R6 = 0.00 although R1 = 1.00 and D = 0.00 (p. 7), and it is left unexplained. Since this is a closed-form operator, the slot-only fit would be informative here too.
14. **Prop. 1** is a straightforward linear-algebra bound, and Prop. 2 is Eckart–Young/Ky Fan applied to a block-diagonal case. Present them as supporting lemmas rather than contributions.

## 5. The three issues most likely to cause rejection

1. **Narrow scope and unproven practical relevance (M1).** The evidence is single-token attributes in copy-reconstruction, with no pipeline in which an edited latent is consumed without decoding. Decode-and-re-encode composes trivially when decoding is possible.
2. **The headline contrast is still partly expected, and the decisive alternative objective is untested (M3).** One-step CE is under-constrained. The target-free objectives are tested at one β, with residuals up to 0.47. A label-only state objective (probe consistency) is not tested. A reviewer can still read the main result as "an under-constrained objective finds a non-composable solution; supervising the target encoding fixes it".
3. **An auditability problem around the 10-round adaptive programme (M4, M7).** The internal locks cannot be verified, the "decided" outcomes do not say whether they were expected, the appendix tables contain raw internal artefacts, and summary counts still lean on removed conditions. A sceptical reviewer will discount the "preregistered" label.

## 6. Missing baselines or comparisons

- **Label-only state objectives without target encodings:** a probe-consistency loss, an adversarial or MMD loss towards the clean-encoding distribution, or a contrastive loss towards the target-state class (M3).
- **A β sweep for TFcyc/TFinv/TFcycU** with the closure-residual / R1 / R2N trade-off (M3).
- **The fit-domain × apply-domain 2×2 design** for the rank split (M2).
- **DAS-style interchange interventions** [5], which write a state by construction from a counterfactual source. This is a standard alternative that sits between "trained through the decoder" and "fitted on clean encodings".
- **Training with decode-and-re-encode targets.** The paper suggests this for pipelines (p. 13) but does not test it. It is the one practical recipe the discussion offers.
- **Exact (Clopper–Pearson) intervals** for the boundary rows of Table 1 (M6).
- **A second decoder-only family** (Llama 3.x or Mistral), and a multi-token attribute.
- **A comparison against the dev-chain rate in Table 1.** Table 1 still compares the latent predictor only with the step-1 rule (0.931 against 0.630), which the paper now agrees is a weak reference.

## 7. Possibly overstated claims

| # | Verbatim quote | Location | What the evidence supports |
|---|---|---|---|
| 1 | "The constraints are met in latent space (relative residual at most 0.47)" | p. 7 | The residuals are reduced to below the 0.5 flag at one β per cell, not met. |
| 2 | "the plane the full-sequence fits give up is the fundamental, as preregistered" | Abstract, p. 1 | The fundamental is the plane *retained least* (retained fraction 0.12–0.89 against ≥ 0.53 for the others). At 0.89 (T5Gemma month) it is hardly "given up". |
| 3 | "because they also fit the context" | Abstract; p. 2 | The extra rank is needed by full-sequence fit+apply. Fitting and applying are confounded (M2). |
| 4 | "flags every decoder-trained editor we tested and no editor that writes states" | pp. 2–3; abstract similar | Flags every decoder-trained editor *that takes the decoded step* (CV at C1's setting: D down to 0.00, Table 2). "No state writer" holds by definition of state write. |
| 5 | "The findings hold on natural text and largely at 9B–9B" | p. 3 | On natural text the T5Gemma freeze condition failed (0.31). At 9B, four of six locked tests hold under the original thresholds (rank test failed; month freeze 0.48). |
| 6 | "On T5Gemma 9B–9B five of six locked tests hold" | p. 12 | Four of six, if the removed month freeze condition is judged by its original threshold, as Table 9 does. |
| 7 | "both properties can be checked without decoding a chain" | Conclusion, p. 13 | D detects instruction writes. Composition can be *predicted* (0.93–0.96 per world, success precision 0.85–0.96, systematic over-estimation), largely from cell-level information. |
| 8 | "a chain over a full cycle has to be checked, by decoding or by the latent readout" | p. 11 | Only decoding checks it. The readout screens it with known false acceptances (482 against 27 on T5Gemma unseen templates). |
| 9 | "The form of the editor does not matter." | p. 6 (heading) | The form does not change what the one-step objective writes. Under state supervision LoReFT fails on T5Gemma month where C3-U4 composes. |
| 10 | "The state target is needed but not always sufficient." | p. 7 | No trained editor without a state target composed, among three target-free objectives at one β each. |
| 11 | "a constant steering vector … cannot move the state" | p. 13 | Exactly true for an exact state write (the write sums to zero over a cycle, a one-line argument that should be stated). In the decoded sense, the optimised vector did not write states in 4 of 4 combinations. |
| 12 | "a signature we prove for ideal codes" | p. 2 | Prop. 3 proves conditions under which the signature appears. It appears in 131 of 300 random ideal configurations. The intro sentence's later qualification should come first. |
| 13 | "H-alloc … keeping the fundamental makes lower ranks compose" | Table 7, p. 25 | FF-r repaired 4 cells at or above N−1, selected after an exploratory run. It reached ≤ 0.45 at the other 4 such cells and did not repair ranks below N−1 (p. 8, p. 12). |

## 8. Required checks

### a(i) Statements or table entries that read as if binding edits compose

- The main text is now clear. "they do not extend to binding edits" (p. 3); "Edits that must look content up elsewhere in the sentence are outside this account" (p. 12); R100 = 0.01 [0.01, 0.02] (p. 12, Table 1).
- Residual risks of misreading:
  - Table 1 gives "Binding (bind3), two-layer editor, R30 (8 seeds) 0.74 [0.72, 0.75]" without the 100-step row being visually tied to it (it is the next row, which is acceptable).
  - Table 7 defines H-closure as "composes past its horizon (v6 K2; not replicated in v7)", and Table 5 lists "v6 K/K2 … H-closure decided". Both are flagged as not replicated, which is acceptable.
  - Table 5 "v4 X/X1 True confirmed" (Att-L2 R6 ≥ 0.95 on name3 and bind3fix) and App. D's "survives 30 steps on 5 of eight seeds" could be quoted out of context. Name3/bind3fix need no lookup (App. G). Mark them "control (no routing)" in Table 5.
- No main-text statement claims that binding edits compose.

### a(ii) Statements that the latent predictor's over-estimation can be corrected or fixed

- None. App. D states that margin/off-manifold checks "do[] not help", and Table 7 records "H-nofix".
- The PUSH/PROJ/CTX repairs are described as "diagnostics that use the gold state; they do not yield a better predictor" (p. 42).
- The only borderline entry is Table 7's H-inspan, which states a *cause* of over-estimation ("because the slot is … under-written") although the replication was classed as unstable (App. D). It does not claim a fix.

### a(iii) Places where Remark 1 (one-cycle cancellation) is treated as established

- None in the current version.
  - p. 12: "the first-order account of Remark 1 failed its locked tests".
  - p. 40: "Under its assumptions the cancellation is an identity, not a result … The remark therefore remains an unconfirmed explanation".
  - p. 42: "we keep it as an unconfirmed explanation".
- p. 12 marks the drift asymmetry as "(confirmed)" separately. This is correct, because A1 was confirmed and A2 was not.

### a(iv) Consistency of the abstract, introduction and conclusion with the body

Mostly consistent now. Remaining mismatches:

1. Intro "findings hold on natural text and largely at 9B–9B" (p. 3) and Sec. 7 "five of six" (p. 12) count conditions removed before the lock as holding. The body (p. 9) and Table 9 count them as failures.
2. The conclusion's "both properties can be checked without decoding a chain" (p. 13) is stronger than Sec. 6, which says D "cannot certify composition" and the readout over-estimates.
3. Abstract and intro "because they also fit the context": the body's test (H-tokens) does not separate fitting from applying (M2).
4. The abstract's "flags every decoder-trained editor we tested" is contradicted by Table 2's CV rows (D 0.00–1.00 / 0.00–0.39) unless restricted to editors that take the step.
5. Abstract and intro "the plane … give up is the fundamental": the body says "retains least" (p. 8).
6. The abstract does not state that the slot-only N−1 result is descriptive (it is, p. 8).

### ICML 2027 first stage: would the paper be screened out?

No, on substance.
- An area chair skimming the paper finds a clearly posed question, a crisp main result with a figure, multiple backbones up to 9B, controls of form, objective and horizon, a non-trivial theory appendix and exceptionally full disclosure.
- None of the usual first-stage triggers applies: it is not out of scope, not incoherent, not obviously flawed and not trivial.

Two practical risks:
1. **Format.** In its current layout (single column, about 13 pages of main text) it would be desk-rejected for format, not merit. It must be put into the ICML template within 8 pages.
2. **Perception.** An AC could read it as a toy study (single-token copy task) with an expected headline. The abstract is dense and qualifier-heavy, which makes the contribution harder to see in a 1-minute skim. A sharper first two sentences of the abstract, saying what is new beyond "one-step CE does not compose" (constant vectors, closure and inverse constraints, the slot-code rank account, the D test), would reduce this risk.

Verdict: passes the first stage once formatted, and is likely to go to full review.

### Round-2 major comments M1–M9: status

**M1 (central contrast expected): Resolved, with one residual point.**
- p. 5: "Nothing in C1's objective asks for more than one step, so its failure is permitted; the point is that the usual one-step check cannot tell it apart from an operator that composes."
- The requested objectives without canonical targets were run: closure (TFcyc, TFcycU), "plus∘minus = id" (TFinv), and an optimised constant vector (pp. 6–7, Table 2). They yield instruction writes; closure is satisfied "by cycling an instruction" (p. 7). This is a non-implied result.
- The title subtitle and abstract are now centred on the instruction-write diagnosis.
- Residual: the target-free objectives are a single β per cell with residuals up to 0.47, and a label-only state objective is missing (new M3). Sec. 4 remains the headline rather than a "motivating baseline", but with the added controls I consider that justified.

**M2 (rank threshold vs. T5Gemma ranks): Resolved, with residuals.**
- Slot-only fits were run: "Fitted on the slot alone, closed-form operators compose at rank N − 1 and fail one rank below in all 8 backbone–domain combinations" (p. 8; Table 11).
- The FF-r cells are placed relative to N−1: "All these ranks are at or above N − 1, so the operators fall short of what a full-sequence fit needs, not of Proposition 1's bound" (p. 8). The non-repaired cells are listed: "hour at ranks 11 and 12, compass8 at 7 and 8 … at most 0.45" (p. 8).
- Every r⋆ > N−1 case is listed: BART hour 12 and compass8 8; T5Gemma month 13, hour 32, compass8 16; L–L month (p. 8); scrambled month 16 (p. 10).
- The "because least squares sacrifices the fundamental first" language is gone from the body.
- Residuals:
  - fit and apply are confounded (new M2);
  - "give up" in the abstract (claim 2 in Sec. 7);
  - Table 7's H-alloc text;
  - the main text does not name the four locked FF cells (month r = 11, 12; hour 14; compass8 10). They appear only in Table 8, v5 F1.

**M3 (dropped conditions inflate confirmation): Partly resolved.**
- The body reports them: "the observed one-way R2N of 0.31 and 0.48 are failures of the original prediction, and we count them as such (Table 9)" (p. 9). LoReFT T5Gemma month: "a condition removed before its lock (observed 0.00)" (pp. 7–8). Table 9 gives all 17 with verdicts under the original thresholds, and Sec. 3 gives "9 are met, 5 are not … 3 cannot be evaluated" (p. 5).
- The abstract now says "we report the conditions removed before locking". The intro qualifies the freeze claim: "two conditions removed before their lock did not show it" (p. 2).
- Not resolved:
  - "The findings hold on natural text and largely at 9B–9B" (p. 3);
  - "On T5Gemma 9B–9B five of six locked tests hold" (p. 12), which counts the freeze test with its failed month condition removed;
  - "The locked verdict is that the findings carry over on both backbones" (p. 12) is still reported as the verdict.

**M4 (predictor's added value modest): Resolved.**
- Dev-chain and linear-probe baselines were added, with precision and recall for both classes (Table 12).
- p. 11: "A linear probe on clean slot encodings does as well … so the harmonic plane weights are not what makes the readout work"; "most of its gain over the step-1 rule is at the level of whole cells; on T5Gemma natural text it adds essentially nothing beyond that".
- The cell-level caveat is in the abstract ("mostly at the level of whole cells").
- Minor residual: Table 1 still pairs the predictor with the step-1 rule only.

**M5 (steering-vector claim broader than evidence): Resolved.**
- An optimised constant vector was tested: "a constant vector optimised through the decoder with C1's objective … takes the decoded step from every state on both paths and fails at the second (4 of 4 combinations, 12 of 12 seeds: R1 ≥ 0.99, R2 = 0.00, D = 1.00)" (pp. 6–7).
- The abstract restates the claim accordingly ("This holds for … a single optimised constant vector").
- Small residual: p. 13 "cannot move the state" should cite the cycle-sum argument (claim 11).

**M6 (D presented as an acceptance test): Partly resolved.**
- The body is fixed. p. 10–11: "D is not a certificate of composition: of the 157 cells with D ≤ 0.2, 92 do not compose … all 41 cells of editors trained with the state target have D ≤ 0.2, and 13 of them do not compose. D tells whether the first step moved the slot, not whether the chain will hold." The abstract says "cannot certify composition".
- But the conclusion sentence quoted in round 2 survives verbatim: "both properties can be checked without decoding a chain" (p. 13). Also, p. 11 says a full chain can be "checked … by the latent readout", which over-estimates.
- The dependence on clean encodings of every candidate state is now stated (p. 11, p. 13).

**M7 (scope and external validity narrow): Partly resolved.**
- The motivation is tempered: "These systems motivate the question; we study it in a controlled setting" (p. 1); "Our results do not transfer to them directly" (p. 13).
- A non-cyclic ordinal domain was added (p. 7).
- Not addressed:
  - no experiment in which an edited latent is consumed by a second component without a decode, beyond "The probe is a second consumer of the edited latent" (p. 6);
  - natural text is still the filtered "in ⟨month⟩" set;
  - the decoder-only evidence is still "one model and one domain" (p. 12).

**M8 (presentation obstructs evaluation): Partly resolved.**
- Resolved:
  - The main text is organised by claim (Secs. 4–7), and round numbers are almost absent from it.
  - Thresholds are stated (p. 4: "composable if its one-way R2N is at least 90% and fails if it is at most 20%"; Table 8).
  - The hypothesis codes are defined (Table 7).
  - Table 5 has no truncated cells.
  - "paper/claims.yaml", "[TODO: authors]", "CL11", "project lead" and "see REPORT.md" are gone.
- Not resolved:
  - Table 8 still contains raw dicts and lists (p. 26: `{"quantity": "slot-predictability dev R2(bind3) - min(pron3, name3)", … "delta": -0.544251661717616 …}`; p. 27: `['X1-X4', 'R16-slot', …]`), plus undefined internal identifiers.
  - Table 9 cites "precheck_U" and "(DEVIATIONS 5)".
  - Table 6 lists `AMENDMENT_01.md@…` and `DEVIATIONS.md`.
  - The text cites a "claim ledger" (pp. 16, 18) that readers do not have.
  - Git hashes throughout.
  - The locks remain unverifiable ("will be released with the paper", p. 54).
  - Adaptivity is disclosed ("Each round's plan was written after the previous report", p. 24) but not discussed in the main text.

**M9 (statistical reporting thin): Partly resolved.**
- Table 1 now gives value, 95% world-cluster CI and n for every row (p. 5). This was the main request.
- Not resolved:
  - Bound-style phrasing remains: "(R2 at most 0.00)" (p. 5), "R1 at most 0.00" (p. 6), "one-way R2N at least 1.00 in all four combinations" (p. 7), "at least 1.00 on five further seeds" (p. 7), "1.00 on templates and 1.00 on natural text" (p. 10).
  - The bootstrap intervals at the boundary are degenerate ([1.00, 1.00]).
  - Table 2 has no n or CI.

### Length: what must stay in an 8-page two-column version

The main text (pp. 1–13) is about 7,800 words including figure and table text. An 8-page ICML version needs a cut of about 25–35%, mostly by moving material rather than deleting it.

**Must stay in the main text:**
- Intro, compressed to about 0.75 page, with Fig. 1 (panel b could be shrunk).
- Setting and protocol (Sec. 3) in about 0.6 page:
  - editors and metrics, with the composable/fail thresholds;
  - D;
  - one paragraph on the preregistration, the 17 removed or demoted conditions, the adaptive multi-round nature, and a pointer to App. A.
- Table 1, trimmed to the rows used in the text: RRR-16, C1, C1-U4, C3-U4, F{1} one-way/alt, latent vs. step-1 and dev-chain, natural text, CV-best, LoReFT, decode–re-encode.
- Sec. 4 core:
  - the C1 instruction evidence (write cosine with nulls, probe, readout);
  - "form does not change what the objective writes", with a compact version of Table 2 (one row per editor family, pooled values with n);
  - CV-best;
  - TF closure/inverse;
  - the counter result;
  - the ordinal domain (one sentence).
- Sec. 5 core:
  - harmonic planes and s1;
  - Prop. 1 statement;
  - the slot-only vs. full-sequence rank result (a 1-row-per-domain version of Table 11 or a reduced Fig. 2 with 4 panels);
  - the fundamental-retained-least test;
  - the freeze signature with Prop. 3 stated informally and Fig. 3b;
  - the dropped freeze conditions stated next to the confirmed ones.
- Sec. 6:
  - D with its false-acceptance numbers (92/157; 13/41) and Fig. 4b;
  - the latent predictor with a 4-row extract of Table 12 (step-1, dev-chain, probe, readout) and the over-estimation figure.
- Scope and limitations (about 0.5 page): natural text, 9B with the original-threshold count, decoder-only (one sentence), binding (two sentences), unseen templates (one sentence).
- Discussion and conclusion (about 0.4 page).

**Can move to the appendix:**
- Related work beyond one paragraph. Keep steering/ReFT/function vectors and circular features; move grid cells, model editing and task vectors.
- The details of Sec. 4:
  - the CV at C1's setting;
  - the longer-horizon U8/U16 runs;
  - one-step C3 training-length effects;
  - the LoReFT-C3U4 plane drift;
  - the s_k distances of the closure editors (keep one sentence).
- From Sec. 5:
  - Fig. 3a;
  - the FF-r repair details and the 9B/BART FF results;
  - the scrambled-order and amplitude-ordering results;
  - the analytic rotation edit;
  - the N ≥ 9 equal-weight argument;
  - Props. 2–3 in full.
- Fig. 4a: one sentence in the main text suffices.
- From Sec. 7: unseen-template details and drift ratios; the size ladder; the binding details; the decode–re-encode timing.
- All of Tables 3–12 except the extracts above, App. B deviations, and the implementation details. These are already in the appendix.

## 9. Score and confidence

**Score: 5 / 10** (borderline; below the acceptance bar as submitted, but close).

This version is a substantial improvement.
- The round-2 requests on target-free objectives, the optimised constant vector, the slot-only rank split, the predictor baselines, the stated thresholds and Table 1's statistics were all carried out, and the paper draws the deflationary conclusions honestly.
- The instruction-write finding is now well established across editor forms and objectives, and the closure-by-cycling observation is a genuinely informative result.

What keeps it at the borderline:
- the narrow single-token copy-reconstruction scope, with no pipeline experiment;
- the untested label-only state objective, which leaves the central dichotomy open to an "expected" reading;
- summary statements that still lean on removed conditions;
- an appendix that remains hard to audit.

Fixing M2–M8 is mostly writing plus two modest experiments (the β sweep or probe-consistency objective, and the 2×2 fit/apply design). With those fixes and one consumption experiment for M1, I would move to 6–7.

**Confidence: 4 / 5.** I read the whole paper carefully. I could not inspect the plotted curves, and I could not verify the preregistration records.

### 数学核对原文（照录）

# Referee report: Appendix C (Theory), `local_review/round3/math/C_theory.tex`

I read only the file named above. Line numbers refer to that file. The numerical checks are listed at the end. Every script ran on a CPU node (`srun -p defq`) and all of them are in
`/tmp/claude-2006/-dataset1-zailong-workspace-encrypted-semantic-editing-pilot/bf1892b5-fce3-4bed-8388-da522a6490bb/scratchpad/round3_math/`.

## Summary

| Item | Verdict | Most serious issue |
|---|---|---|
| Lemma 1 | (a) Proved as stated | In (a), one inference is left implicit: the stacked Fourier matrix has full row rank, so col(C̃) = S (l. 26). |
| Proposition 1 | (a) Proved as stated | The statement is correct. The narrative after it (l. 43–46) contains claims that cannot be checked here ("9 of 9", "more than N−1 directions"). |
| Proposition 2 | (a) and (b): (a) proved. (c): (c) false as literally written in its "that is" clause; true once restricted to k ∈ K | l. 65–66: "for 1<k<N/2" must read "for k ∈ K, 1<k<N/2". As written, the clause fails whenever a harmonic is missing (counterexample: N=7, K={1,2}), and a_{N/2} is undefined for odd N. Also, under a tie a minimizer can mix two planes, not only "cut" one (l. 63, 93). The follow-up narrative (l. 101–102) calls the unretained plane "the frozen plane of Prop. 3", but more than one plane can be dropped. |
| Proposition 3 | (a) Proved as stated (all parts) | Minor: in (e), "the latent equals c(x_0)" (l. 143) overstates what the hypotheses give. Only the projections onto the planes of K are determined, which is enough for the proof. |
| When the signature appears | Arithmetic is correct. The narrative is partly false (c) or cannot be checked (d) | l. 152–154: "the pattern … *requires* the fundamental to carry a large share of the readout weight at large displacements" is false. Counterexamples exist even with every harmonic present and all weights positive (fundamental share 0.6% at t=N/2, pattern present). "It is not generic" (l. 154) has no support and conflicts with the paper's own "131 of 300" (l. 159). |
| Remark 1 | The algebra is (a) correct. Its consequence is (b): it holds only under unstated conditions | Hidden assumptions: range(B_±) ⊥ S, a minus operator that is never defined, and a fitted Δ that vanishes on the error directions (Prop. 2 leaves Δ unconstrained there). "Predicts that alternating chains drift more than one-way chains" (l. 174) holds only asymptotically and only when (B_+ + B_−Ω)c̃(x_0) ≠ 0. At short horizons the bounded one-way error (up to ≈ ‖B_+‖a_1N/π) can be larger. |

---

## Lemma 1

**Statement (l. 19–20).** (a) The centred codes span S, dim S = Σ_{k∈K} d_k (equal to N−1 when every harmonic is present), and Σ_x c̃(x) = 0. (b) Ω−I is invertible on S. (c) ‖P_k(c(x)−c(y))‖² = δ_k(x−y).

**Verdict: (a) proved as stated.**

- **(a)** The proof writes C̃ = Σ_{k∈K} a_k Q_k F_k (l. 22) and observes: "the rows of all the F_k are nonzero, mutually orthogonal and sum to zero" (l. 24–25). It then concludes: "Since the columns of the Q_k are orthonormal and span S, the column space of C̃ is S" (l. 26). The missing link is short. Write C̃ = Q̂F with Q̂ = [a_kQ_k]_{k∈K}, which has full column rank because a_k > 0, and F = the stacked F_k, which has full row rank because its rows are orthogonal and nonzero. Then col(C̃) = col(Q̂) = S. Equivalently, C̃F^⊤ = Σ a_k Q_k F_kF_k^⊤ = Σ a_k (N/2 or N) Q_k. The paper has all the ingredients but never states that F has full row rank. This is a presentation gap, not a mathematical one. The dimension count (l. 26–27) and Σ_x c̃(x) = 0 are correct. The sine row sums to zero for every k. The cosine row sums to zero because k ≢ 0 mod N, as the paper says.
- **(b)** Correct. Rot(θ)−I has determinant 2−2cos θ = 4 sin²(θ/2), and it equals 2 sin(θ/2) times a rotation by θ/2+π/2. On the Nyquist line the map is −2.
- **(c)** Correct, including the identity cos πx cos πy = (−1)^{x+y} = cos π(x−y) for the Nyquist line (l. 31). For k ∉ K, both sides vanish because the planes are mutually orthogonal and a_k = 0.

**Hidden assumptions and undefined objects.**
- The statement "dim S = N−1 when every harmonic is present" silently requires n ≥ N−1, i.e. the ambient space must hold ⌊N/2⌋ mutually orthogonal planes. The setting assumes those planes exist, so this is implicit.
- x ∈ ℤ_N is used inside cos(θ_k x). This is well defined because Nθ_k ∈ 2πℤ. Worth one clause.
- Lemma 1(c) for k ∉ K needs u_k, v_k to exist for k ∉ K. The setting (l. 6) does define planes for every k ≤ ⌊N/2⌋, so this is fine, but the reader must notice that "plane k" is defined even when a_k = 0.

**Numerical check.** This used 200 random codes with N = 3…12, random K and random amplitudes. Checked: rank C̃ = Σ_{k∈K} d_k, Σ_x c̃ = 0, Ωc̃(x) = c̃(x+1), det(Ω−I)|_S ≠ 0, and (c) for all x, y, k. Failures: 0.

---

## Proposition 1 (rank threshold)

**Statement (l. 35–36).** If T(h) = h+Δh+b satisfies T(c(x)) = c(x+1) for all x, then rank Δ ≥ dim S. The bound is attained by Δ* = (Ω−I)P_S and b* = −Δ*μ.

**Verdict: (a) proved as stated.**

- The averaging step (l. 38) is correct: (1/N)Σ_x[Δc(x)+b] = Δμ+b, and (1/N)Σ_x[c(x+1)−c(x)] = 0.
- The step "Δ agrees with Ω−I on S and, by Lemma 1(b), maps S onto S; hence rank Δ ≥ dim S" (l. 39–40) is correct.
- Attainment (l. 40–41) is correct. T*(c(x)) = c(x) + (Ω−I)P_S(c(x)−μ) = μ + Ωc̃(x). Note that μ need not lie in S^⊥ for this to work, because b* cancels P_Sμ.
- Undefined object: Ω is defined only "on S" (l. 14), so (Ω−I)P_S should be read as ι_S∘(Ω−I)∘P_S, a map ℝ^n → ℝ^n. Trivial.

**Narrative (l. 43–46).**
- "the minimal exact rank of closed-form RRR equals dim S in 9 of 9 settings, including codes with missing harmonics": this follows from the proposition, so the count adds nothing. The settings cannot be checked from this file (d).
- "Under a nearest-state readout a chain can compose at a lower rank when the dropped plane carries little readout weight (Proposition 3(d))": acceptable as "can". The full argument, however, needs Prop. 2(b) with a gap that drops exactly one plane, plus Prop. 3(d) at every t, i.e. λ_j max_t δ_j(t) < min_{m≢0} Λ_{¬j}(m). "Little readout weight" means little *relative to the weakest separation of the other planes*, not little in absolute terms.
- "on real encodings the operators we fit can need more than N−1 directions": cannot be checked (d). It does not contradict the proposition, which concerns ideal codes, but the reader should be told that this is a statement about non-ideal codes.

**Numerical check.** For the same 200 codes, T* is exact and has rank dim S. Adding an arbitrary map on S^⊥ keeps the map exact, and its rank stays ≥ dim S. Failures: 0.

---

## Proposition 2 (reduced-rank regression keeps directions by one-step energy)

**Verdict: (a) and (b) are proved as stated. (c) is correct in substance, but its explicit "that is" reformulation is false as literally written. The follow-up narrative overreaches.**

### Proof of (a) and (b)

I checked steps (i)–(iii) line by line.

- **(i) (l. 70–77).** The bias b = −Δμ̄ is unique. The cross terms vanish because Σ_x(Y−ΔC̃)_x = 0. Note that Σ_w Δ(μ_w−μ̄) = 0 also kills them, so either reason suffices. The decomposition W‖Y−ΔC̃‖²_F + NΣ_w‖Δ(μ_w−μ̄)‖² is correct. The argument that replaces Δ by ΔP_S is correct, and so is the resulting "if and only if" characterisation.
- **(ii) (l. 77–85).** The parametrisation M = ΔC̃ ⇔ rank M ≤ r with row(M) ⊆ row(C̃) is correct, via Δ = MC̃⁺. The bound ‖Y−M‖² ≥ ‖(I−P_U)Y‖², with equality iff M = P_UY, is correct. The Ky Fan equality condition is also correct: U contains the eigenspaces of YY^⊤ for eigenvalues > σ_r² and lies in the sum of those for eigenvalues ≥ σ_r². The text says "contains every left singular vector with σ_i > σ_r". Under multiplicities, singular vectors are not unique, so this should say "the eigenspaces", but the meaning is clear. σ_r > 0 because rank Y = dim S > r, so U ⊆ S, as (a) asserts.
- **(iii) (l. 85–91).** The squared singular values are N e_k with multiplicity d_k. This is correct: 2N a_k² sin²(πk/N) for k < N/2 and 4N a_{N/2}² for Nyquist. Different planes give orthogonal left and right singular vectors. The translation to "planes with e_k > e_(r) / ≥ e_(r)" is correct.
- **(b), gap case.** This is correct. On μ_w+S, h+Δh+b = h + Δ(h−μ_w) + Δ(μ_w−μ̄) = h + P_U(Ω−I)(h−μ_w). Since Ω−I preserves each plane, each retained plane is rotated by Ω_k and every other plane is fixed. Chains started at c_w(x_0) stay in μ_w+S.

### Problems

1. **(c), the "that is" clause, is false as literally stated (l. 65–66).** "e_1 < e_k for every other k ∈ K, that is, a_1 sin(π/N) < a_k sin(πk/N) for 1<k<N/2 and a_1² sin²(π/N) < 2a_{N/2}²." The first half is quantified over K. The reformulation is quantified over *all* 1<k<N/2 and unconditionally includes the Nyquist inequality.
   - *Counterexample.* Take N = 7, K = {1,2} and a_1 = a_2 = 1. Then e_1 < e_2 (true, checked numerically). For k = 3 ∉ K, however, the clause reads sin(π/7) < 0, which is false. So the condition "holds" by the first formulation and "fails" by the second.
   - For odd N, a_{N/2} is undefined.
   - The sentence "With equal amplitudes the condition always holds" (l. 67) is true only under the K-restricted reading. Taken literally, any missing harmonic violates the clause, because a_k = 0.
   - *Fix:* "…for every k ∈ K with 1<k<N/2 and, if N is even and N/2 ∈ K, a_1² sin²(π/N) < 2a_{N/2}²."
2. **Proof of (c), "the direction lost at r=dim S−1 lies in plane k" (l. 96).** The lost direction lies in the plane, or sum of planes, with the *smallest* e, which need not be the k chosen with e_k < e_1. Example: N = 10, amplitudes {1:1, 2:0.4, 3:0.3, 5:2}. Here e_2 = 0.111 < e_3 = 0.118 < e_1 = 0.191, and the lost direction lies in plane 2, not plane 3. The conclusion that the fundamental is fully retained is unaffected.
3. **(b), the tie case, understates what can happen (l. 62–63, 92–93).** The statement says "a minimizer can cut a plane, which it then neither rotates nor leaves unchanged". The proof describes only the case "U may contain a single line of a plane". When the tie is *between two different planes* with equal e, U can be any r-dimensional subspace that meets the tied eigenspace in the right dimension. Such a U need not intersect either plane except in 0, and then P_U(Ω−I) *maps one plane into another*.
   - *Example (numerically verified).* Take N = 12, K = {1,3,5}, a_1 = 1, a_5 = sin(π/12)/sin(5π/12), a_3 = 2, so e_1 = e_5. At r = 4, the subspace U = plane 3 ⊕ span((u_1+u_5)/√2, (v_1+v_5)/√2) attains the minimum value. The resulting Δ has a nonzero block from plane 1 to plane 5.
   - In such cases the per-plane description ("cut", "rotate", "unchanged") does not apply. The statement should say that under a tie the minimizer need not preserve the plane decomposition.
   - Under a tie, minimizers that keep whole planes also exist. "Can" is therefore correct, but neither "a cut always happens" nor "a cut happens only on one plane" is.
4. **Non-uniqueness off the training affine subspaces.** The minimizers are unconstrained on S^⊥, apart from Δ(μ_w−μ̄) = 0. The statement correctly restricts (b) to "the affine subspaces μ_w+S that chains visit". The reader should still be warned that the action on an off-manifold perturbation, or on a new world whose offset difference is not in the span of the training offset differences, is *not* determined. This matters for Remark 1.
5. **Edge case.** e_(r) is undefined for r = 0. The proposition should state 1 ≤ r < dim S. In (c), r = dim S−2 ≥ 1 holds, because 1 ∈ K, |K| ≥ 2 and N ≥ 3 give dim S ≥ 3.

### Hidden assumptions (stated, but strong)

The proposition assumes:
- a balanced design, with every state of every world seen once;
- identical a_k, u_k, v_k across worlds;
- offset differences exactly orthogonal to S;
- a noiseless code;
- unweighted least squares.

These are assumptions, not gaps. The narrative on l. 109 acknowledges that real codes meet them only approximately.

### Narrative after the proposition (l. 101–109)

- "Under the gap of (b), a plane that the fit does not retain stays at its initial coordinates … it is the frozen plane of Proposition 3." **Overreach.** Under a gap, the fit can drop *several* planes (any r with e_(r) > e_(r+1)), but Proposition 3 freezes exactly one plane j. The sentence holds only when exactly one plane of K is dropped, i.e. r = dim S − d_j and plane j uniquely has the smallest e. Proposition 3 would need a version with a frozen *set* J to cover the general case.
- "58 of the 58 ranks", "Ranking per plane, as first stated in the plan, matches 49", "17 of 28 (backbone, domain, rank) cells": cannot be checked (d). "As first stated in the plan" refers to an internal planning document and should not appear in a paper. On real encodings, "most degraded plane" is not defined anywhere in the appendix.
- The theory itself shows that the per-dimension ranking (e_k) is the right one: Ky Fan works per singular value. Hence the per-plane ranking can differ only when d_k differs, which means the Nyquist line. This agrees with "every difference involves the one-dimensional Nyquist line".

**Numerical check.** A generic RRR solver (centre the data, take the top-r subspace of the fitted values) was run on 300 random codes with W = 3 worlds and offsets orthogonal to S, at every 1 ≤ r < dim S: 1,247 cases. Checked:
- singular values² of Y = N e_k with multiplicity d_k (0 failures);
- the attained minimum equals W(‖Y‖² − Σ_{i≤r}σ_i²) (0 failures);
- under the gap, every plane of K with e_k ≥ e_(r) is rotated exactly, every other plane is fixed, and nothing moves off μ_w+S (0 failures).

---

## Proposition 3 (freeze signatures)

**Verdict: (a) proved as stated, all parts (a)–(f).**

- **Readout (l. 112–115).** score(y) = −Σ_{k∈K}λ_k‖P_k(h−c(y))‖². Calling it "the most probable state under p(y|h) ∝ exp(score)" is trivially true. "Equal weights give the nearest clean state in S" is correct for λ > 0, read as "the y minimising ‖P_S(h − c(y))‖", i.e. the nearest after projecting onto S. Components of h outside S are ignored. The reference to Section/Appendix "implementation" cannot be checked (d).
- **Injectivity (l. 115–116).** The sufficient condition is correct. If gcd(k,N) = 1, k ∈ K and λ_k > 0, then δ_k(m) = 0 ⇔ N | km ⇔ N | m.
- **(a) (l. 135–137).** Correct. Candidate y = x_0+t+m scores −Λ_{¬j}(m) − λ_jδ_j(t+m), using Lemma 1(c) and the evenness of δ. Gold scores −λ_jδ_j(t). Because ties count as errors, the strict inequality is the right condition.
- **(b).** Correct. δ_j has period N/gcd(j,N) in its argument, so δ_j(t) = 0 and δ_j(t+m) = δ_j(m). The gold state then scores 0 and every other state scores < 0 by injectivity.
- **(c).** Correct. Take m = −t. If t ≡ 0, the hypothesis λ_jδ_j(t) > Λ_{¬j}(t) ≥ 0 cannot hold, so the parenthetical "(with t≢0)" is automatically satisfied.
- **(d).** Correct. It is vacuous when Λ_{¬j} itself is not injective, i.e. when the other planes alias; see the next section.
- **(e).** The conclusion is correct. "After an even step the latent equals c(x_0)" (l. 143) is stronger than the hypotheses allow. They fix only the projections of h onto the planes of K; components outside S (e.g. off-manifold errors) are unconstrained. Since the score depends only on those projections, the proof goes through. The sentence should say "has the same projections onto the planes of K as c(x_0)".
- **(f).** Correct.

**Hidden assumptions.**
- The proposition treats one world: candidates are c(y) of the same world. For several worlds it should be c_w(y).
- The chain is assumed *exact* on every other plane. Its link to Prop. 2 holds only under the gap with exactly one plane dropped, as noted above.
- The exact action of the minus step in (e) is a hypothesis. No minus operator is constructed anywhere in the file.

**Numerical check.** I used 400 random injective configurations (N = 3…12, random K, amplitudes and weights ≥ 0, random frozen plane j and start x_0) and t = 0…3N−1. Checked:
- the closed-form scores equal the vector-readout scores;
- (a) as an exact iff;
- (b), (c) and (d);
- (e) over 11 alternating steps;
- (f).

Failures: 0 for every item.

---

## "When the signature appears" (l. 147–162)

**Verdict.** The computations are correct (a). Several narrative sentences are false as stated (c) or cannot be checked (d).

### Correct

- The revival remarks (l. 148–150): for a Nyquist line, N/gcd(N/2,N) = 2.
- The (c)/(d)/(a) trichotomy (l. 150–152).
- Σ_kδ_k(t) = Na² for odd N and t ≢ 0 (l. 155), checked for N = 3…21.
- The margin bound λ(N−8)a² (l. 155), using δ_1 ≤ 4a² twice.
- "never fails for N ≥ 9" (l. 156). The threshold is sharp: N = 7 fails at t = 3, 4 and N = 5 fails at t = 2, 3. The restriction "odd N" is unnecessary. For even N, Σ_kδ_k(t) ∈ {Na², (N+2)a²} ≥ Na², so the same bound holds. Numerically, even N ≥ 10 never fails, while N = 8 fails by a tie at t = 4 and N = 6 by ties at t = 2, 3, 4. The paper could state "for all N ≥ 9".
- The N = 4, K = {1,2} tie (l. 157). The gold state and x_0+3 both score −2λ_1a_1², for any weights and amplitudes (checked numerically).

### Problems

1. **"the pattern 'small displacements succeed, about half a turn fails' requires the fundamental to carry a large share of the readout weight at large displacements" (l. 152–154). This is false.** Failure at t needs only λ_1δ_1(t) ≥ Λ_{¬1}(m) + λ_1δ_1(t+m) for *some* m ≢ 0 (Prop. 3(a)). Condition (c), "share > 1/2 at displacement t", is sufficient, not necessary. Failure can come from a competitor at an offset m where the *other* planes separate poorly, i.e. where they alias or nearly alias, whatever the fundamental's share at t.
   - *Counterexample, missing harmonics.* Take N = 12, K = {1,3,6}, a = (0.121, 1.535, 1.595), λ = (0.133, 1.385, 1.111). Steps ±1 succeed and t = 6 fails, yet the fundamental carries 0.06% of the weighted distance at t = 6. The winning competitor is at m = 8, where δ_3(8) = δ_6(8) = 0.
   - *Counterexample, all harmonics present, all weights > 0.* Take N = 6, a = (0.166, 0.109, 1.977), λ = (1.678, 0.305, 1.994). The pattern is present with a fundamental share of 0.6% at t = 3. The winning competitor is m = 4, where Λ_{¬1}(4) is 0.03% of max_m Λ_{¬1}.
   - In random searches, 1,961 of 9,367 pattern cases (general K) and 2,086 of 11,032 (all harmonics present) had share < 1/2 at t = ⌊N/2⌋.
   - The correct necessary condition compares λ_1δ_1(t) with min_{m≢0}[Λ_{¬1}(m) + λ_1δ_1(t+m)], so it is governed by the *weakest separation* the other planes provide.
2. **"It is not generic." (l. 154).** The file gives no argument for this. It conflicts with l. 159, where the pattern appears in 131 of 300 random configurations, i.e. 44%. In my own random draws the pattern appeared in roughly 37–47% of configurations. Either define the measure under which it is non-generic, or delete the sentence.
3. **"so by (e) neither one-way nor alternating chains survive" (l. 157–158).** Citing (e) here is misleading. Both chains begin with a +1 step, so a tie at step 1 makes both fail at step 1 directly. (e) adds only that the alternating chain fails at every odd step.
4. **"which is the condition under which the signature is predicted" (l. 160–161).** Giving the fundamental most of the distance near half a turn is the hypothesis of (c), so it is a sufficient condition for the *failure* half of the signature. The *success* half at small t needs (d), or (a), separately. As shown in item 1, it is not the condition, i.e. not a necessary one.
5. **Cannot be checked (d):** "300 random configurations … 131", "locked weights of Section …", "44 of 52 points (exploratory)". The distribution of the random configurations is not given, and without it "131 of 300" cannot be interpreted.

---

## Remark 1 (one-cycle cancellation)

**Verdict.** The first-order algebra is (a) correct. The claimed consequence is (b): it holds only under unstated conditions. The closing narrative is appropriately hedged.

### Correct

- **One-way.** The error after t steps is B_+Σ_{s<t}Ω^s c̃(x_0) (l. 169). The bound on the partial sums, a_k/sin(πk/N) per plane, is correct and tight for even N at t = N/2 (checked for N < 30, t < 4N). The error vanishes over a full cycle. In fact it vanishes per plane at every multiple of N/gcd(k,N).
- **Alternating.** Each pair adds (B_+ + B_−Ω)c̃(x_0), and this is zero for every x_0 iff B_−Ω = −B_+ on S (l. 171–172). Correct, because the c̃(x_0) span S.

### Hidden assumptions and undefined objects

1. **"off-manifold error" is undefined.** The proof needs range(B_±) ⊥ S. If B_± has a component in S, then Δ* rotates it, and "carried forward unchanged" fails even for the exact operator. The sentence "The exact operator Δ* does so for errors orthogonal to S" (l. 167) states the condition, but the remark never assumes it of B_±.
2. **The minus operator is never defined in the file.** Presumably it is (Ω^{-1}−I)P_S, which also carries S^⊥ errors unchanged.
3. **Fitted operators.** For the fitted operators of Prop. 2, Δ is unconstrained on S^⊥, apart from killing the offset differences. Whether errors are "carried forward unchanged" therefore depends on a choice the theory leaves open. The text says as much empirically ("fitted operators contract the off-manifold part", l. 175–176), but cannot support it from this file (d).
4. **"otherwise it grows linearly" (l. 172).** This should read "for the starting states with (B_+ + B_−Ω)c̃(x_0) ≠ 0". For a particular x_0 the error can vanish even when B_−Ω ≠ −B_+ on S.

### Narrative

- **"This predicts that alternating chains drift off the manifold more than one-way chains" (l. 174).** This holds only asymptotically, and only generically. The one-way error is bounded, but the bound can be large: up to ‖B_+‖·√(Σ_k a_k²/sin²(πk/N)), roughly ‖B_+‖a_1N/π for the fundamental. The alternating error grows like p‖(B_+ + B_−Ω)c̃(x_0)‖. Alternating exceeds one-way only once p is larger than the ratio of these quantities. When B_− ≈ −B_+Ω^{-1} (near-inverse errors), one-way dominates at every practical horizon. In a random instance (N = 12, independent B_±), alternating exceeded one-way from step 2 onwards. That confirms the generic tendency, not a universal prediction. The sentence should be qualified: "for long chains, unless B_−Ω ≈ −B_+".
- "Under its assumptions the cancellation is an identity, not a result" and "The remark therefore remains an unconfirmed explanation" are appropriately modest. The pointers to preregistered outcomes (l. 176–177) cannot be checked (d).

---

## Minor issues

1. **l. 14–15.** Ω is defined only on S, but it is used as a map on ℝ^n in Δ* = (Ω−I)P_S. Say that it is extended by zero, or composed with the inclusion.
2. **l. 16.** δ_k(m) is defined for all k ≤ ⌊N/2⌋; e_k (l. 55) is defined only for k ∈ K. State the domains explicitly.
3. **l. 50.** "(hence c̃)": c̃ also depends on the phase convention. Shared u_k, v_k, a_k suffice, so this is fine, but say "the same centred code c̃ in every world".
4. **l. 55–56.** Require 1 ≤ r < dim S so that e_(r) is defined.
5. **l. 59–60.** "contains every plane with e_k > e_(r)" should say "every plane of K".
6. **l. 81–83.** Phrase the Ky Fan equality condition with eigenspaces of YY^⊤ rather than "every left singular vector", because singular vectors are not unique under multiplicity, and every plane gives a multiplicity of 2.
7. **l. 107.** "as first stated in the plan" refers to an internal document and should be removed from a paper.
8. **l. 108.** "most degraded plane" is not defined in the theory.
9. **l. 113–114.** The vote model and Appendix "implementation" are referenced but not in this file. Whether the paper's vote readout matches the score in exactly this form (squared plane distances, weights λ_k ≥ 0, only k ∈ K) cannot be checked here.
10. **l. 155–156.** The "odd N" restriction can be dropped, since the bound holds for even N too. The threshold N ≥ 9 is sharp (fails at N = 5, 7, 8).
11. **l. 155.** "the margin in (a)" is not a defined quantity. Define it as min_{m≢0}[Λ_{¬j}(m) + λ_jδ_j(t+m) − λ_jδ_j(t)].
12. **Proposition 3.** "ties count as errors" makes every inequality strict. Prop. 3(d) and the N = 8 case (a tie at t = 4 with equal weights) depend on this convention. It is stated, but worth repeating where the N ≥ 9 claim is made.

---

## Numerical checks run

All scripts are in `/tmp/claude-2006/-dataset1-zailong-workspace-encrypted-semantic-editing-pilot/bf1892b5-fce3-4bed-8388-da522a6490bb/scratchpad/round3_math/`. Each ran with `srun -p defq -c 2 --mem=8G -t 20 .venv/bin/python <script>` (numpy only).

| Script | What it checked | Result |
|---|---|---|
| `check.py` | Lemma 1(a)(b)(c), Ωc̃(x) = c̃(x+1), and Prop. 1 (exactness and rank of T*, rank ≥ dim S for other exact maps), on 200 random codes (N = 3…12, random K) | 0 failures |
| `prop2.py` | Singular values of Y = N e_k; the generic RRR optimum equals W(‖Y‖² − Σ_{i≤r}σ_i²); under the gap, retained planes rotate exactly and others are fixed (1,247 (code, r) cases with 3 worlds). Literal (c) clause for N = 7, K = {1,2}. Proof-of-(c) example N = 10. Tie example N = 12 with a plane-mixing optimal U | 0 failures. Literal clause false (counterexample). Lost direction lies in plane 2, not 3. Mixing U is optimal and leaks plane 1 into plane 5 |
| `prop3.py` | Prop. 3: closed-form scores vs vector readout, (a)–(f), 400 injective configurations, t < 3N. Σδ_k = Na² and the exact minimum margin for odd N = 3…21. N = 4 tie for random weights | 0 failures. Bound holds. Frozen fundamental fails for N = 3, 5, 7, never for N ≥ 9. Tie confirmed |
| `sig_rem.py` | Search for "±1 succeed, t = ⌊N/2⌋ fails" without condition (c). Remark 1 partial-sum bound (N < 30). One-way vs alternating error in a random first-order instance | 1,961 of 9,367 pattern cases lack (c) (min share 0.06%). Bound holds and is tight. Alternating > one-way from step 2 in that instance |
| `sig2.py` | Same search with all harmonics present and all weights > 0 | 2,086 of 11,032 pattern cases have fundamental share < 1/2 (min 0.6%, N = 6) |
| `sig_even.py` | Equal amplitudes and weights, even N = 4…22: Σδ_k and the exact margin | Σδ_k ∈ {N, N+2}·a². Bound λ(N−8)a² holds. Never fails for N ≥ 10, fails for N ≤ 8 |

### 论断审计原文（照录）

# Claim audit, round 3 (paper.pdf against FACTS.md and claims.yaml)

Materials: `local_review/round3/audit/{paper.pdf, FACTS.md, claims.yaml}` only. The PDF text was extracted with pypdf to `round3_audit/paper.txt` (54 pages). Parts audited: the Abstract (p.1), Section 1 (pp.1-3), Sections 3-7 (pp.4-13) and Section 8 (p.13), with their figure and table captions and the bodies of Tables 1 and 2.

Conventions. A typeset number counts as matched when it equals the `text` value of a macro in claims.yaml (which is also the value in FACTS.md). "Not in ledger" means no macro, note or status string carries the value. A row gets UNSUPPORTED when its main number or claim is missing from the ledger or disagrees with it. When only a secondary detail cannot be traced, the row keeps its verdict and the note says so.

## (a) Verdict counts

| part | SUPPORTED | SCOPE | STATUS | UNSUPPORTED | rows |
|---|---|---|---|---|---|
| Abstract | 3 | 3 | 1 | 0 | 7 |
| 1 Introduction (incl. Fig. 1) | 8 | 5 | 1 | 0 | 14 |
| 3 Setting and protocol (incl. Table 1) | 15 | 0 | 0 | 1 | 16 |
| 4 Decoder-trained edits (incl. Table 2) | 30 | 1 | 0 | 3 | 34 |
| 5 State code (incl. Fig. 3) | 20 | 1 | 0 | 3 | 24 |
| 6 Detection and prediction (incl. Fig. 4) | 10 | 1 | 0 | 0 | 11 |
| 7 Scope | 15 | 1 | 0 | 0 | 16 |
| 8 Discussion and conclusion | 6 | 2 | 2 | 0 | 10 |
| **Total** | **107** | **14** | **4** | **7** | **132** |

Table 1 is audited in 9 row groups and Table 2 in 10 rows (caption plus one row per editor family). Each group counts as one sentence.

Sentences left out, and why:
- **Pure definitions and setup with no result.** These are: the model list in the Abstract and Section 1 ("BART-base and T5Gemma up to 9B-9B", "T5Gemma 2B-2B ... Gemma 2 2B as checks"); "applying an edit k times should move ... by k steps"; the backbone and bf16 setup; the domain sizes (N = 7, 12, 8, 4) and the non-cyclic ranges; the editor definitions (RRR-r, S-RRR-r, "FF-r reserves two of its r directions", U4 = "up to four steps"); "C1, C3 and RRR-r thus have the same form"; the metric definitions (R_k; composable >= 90 %, fails <= 20 %; r* at 95 %; D >= 0.5 / D <= 0.2; "2000 resamples"); "Individual tests use the locked thresholds listed in Table 8"; the harmonic-plane construction (k = 1..floor(N/2), angle 2πkx/N); the freeze construction; and "States are single tokens; natural text covers months only; decoding is greedy". The ledger does not record protocol constants, so these could not be traced either way. Only D <= 0.20 (CL36 notes) and the 95 % world-cluster bootstrap (FACTS header) appear in the ledger, and both match.
- **Figure 2 caption.** Its only number is the N - 1 reference line. The curves it shows are covered by the Section 5 rows on CL31 and CL10.
- **Sentences with neither a number nor a comparison.** These include the motivation paragraphs, "Pipelines that never decode", "Using the two checks", and the run-in headings. A heading that carries a comparison ("The fundamental changes least per step", "On the slot, rank N - 1 suffices", ...) is folded into the row for its paragraph.
- **Theorem statements**, such as "never fails once N >= 9 (odd N)". These are mathematical claims from Appendix C, and the ledger records only numerical checks of them (THEORY). Where such a statement shares a sentence with a measured value, the row is judged on the value and the note flags the theorem part.

## (b) Sentence tables

### Abstract

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| Abs p1 | "Editors trained through the decoder decode correctly after one step, yet their chains break within a few steps past the training horizon, at the second step for one-step training." | CL1, CL2, CL3, CL22 | v5/L3b confirmed; CLoneCOneRtwo{Bart,Tfive}Val = 0.00; v4/U1-U2, v5/L4 H-shortcut; v9 B4 H-counter on BART weekday only | SCOPE | Many decoder-trained editors do **not** decode correctly after one step: U8/U16/random horizons admit only CLtwentytwoAdmitted = 3 of CLtwentytwoTrained = 21; CV with the C1 setting has CLtwentynineDefTfiveMax = 0.38 (H-const-weak); BART TFcycU has 0 of 6 admitted; C1 on unseen templates has step-1 success of 0.65-0.78. Horizons > 4 are decided on BART weekday only. |
| Abs p1 | "This holds for low-rank, full-rank, MLP and LoReFT editors, for a single optimised constant vector, and for objectives that add closure or inverse constraints ...: they all write an instruction ... the edited slot does not move" | CL21, CL29, CL30, CL35 | v9 B2/B3 H-objective (4/4); v10 CVbest confirmed (4/4); v10 TF H-target-needed (10 judged cells) | SCOPE | The constant vector holds only with the learning rate chosen on dev. With the C1 setting it is mixed on BART (minus direction only; v10/CV/bart/* mixed) and H-const-weak on T5Gemma (counter-predictions failed). BART TFcycU is not learned (not evaluable). "Slot does not move" is measured directly for C1 (CL2). For the v9/v10 editors it rests on D and on the descriptive, post-lock HP s_k (CL35). |
| Abs p1 | "every editor that composed was fitted on clean encodings or trained towards them" | CL4, CL20, CL23, CL24, CL33, CL30 | C3-U4 1.00; readout-indexed vector 1.00 (built from clean encodings); no TF/CE editor composes | SUPPORTED | No single claim states this; it is a synthesis across claims, and no ledger counterexample was found. |
| Abs p1 | "Closed-form operators fitted on all tokens can need more rank ... because they also fit the context; fitted on the slot alone they compose at the predicted rank, and the plane ... give up is the fundamental, as preregistered." | CL31, CL32 | v10/RK H-tokens 4 of 5 (CLthirtyoneTokens = 4, CLthirtyoneJudged = 5; v10/RK/t5/month mixed); slot r* = N-1 in CLthirtyoneSlotCells = 8, **descriptive**; RK_fund 5/5 confirmed | STATUS | "as preregistered" applies only to the fundamental clause, but the sentence reads as if the whole of it were locked. The slot-only result is descriptive. The context explanation is decided in 4 of 5 combinations, with T5Gemma month mixed. Section 1 labels both; the abstract does not. |
| Abs p1 | "A one-step comparison ... flags every decoder-trained editor we tested but cannot certify composition" | CL9, CL36 | v5/L3a-c confirmed; CLthirtysixDetect = 33 of 33; CLthirtysixFalseAccept = 92 of 157 | SCOPE | The 33 of 33 and the 132 paths (CLthirtysixInstrPaths) cover specific populations. Table 2 shows decoder-trained CV (C1 setting) with D as low as 0.00 on both backbones (T5Gemma 0.00-0.39), which D >= 0.5 does not flag. Add "that takes the decoded step". |
| Abs p1 | "latent readouts also predict chain outcomes without decoding, mostly at the level of whole cells" | CL8, CL34 | v5/L1-L2 H-latent; CLthirtyfourDevGainLo-Hi = 0.005-0.055; CLthirtyfourStepOneGapLo-Hi = 0.30-0.33 | SUPPORTED | On unseen templates the locked prediction test (CL14 M4) was not met (T5Gemma category accuracy 0.75). The hedge "mostly" covers this here, and Section 7 states it. |
| Abs p1 | "All confirmatory results come from 10 preregistered rounds, and we report the conditions removed before locking." | META, CL37 | CLmetaRounds = 10; CLthirtysevenConditions = 17 | SUPPORTED | |

### Section 1 (Introduction)

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| Fig 1a p2 | "Two rank-16 affine edits ... both decode correctly after one step. The decoder-trained edit ... leaves the slot at the source state, so the second edit fails; the state-writing edit ... composes." | CL1, CL2, CL4 | CLoneCOneRone{Bart,Tfive}Val = 1.00; CLtwoSlotStays{Bart,Tfive} = 160 of 160; CLfourCThreeUfour{Bart,Tfive}Val = 1.00 | SUPPORTED | "rank-16" for C1 is a design fact that is not in the ledger. |
| Fig 1b p2 | "BART-base, month, one-way plus chains: C1 fails from the second step; RRR-16 and C3-U4 compose." | CL1, CL4 | CLoneCOneRtwoBartVal = 0.00; CLoneRRRRtwoNBartVal = 1.00; CLfourCThreeUfourBartVal = 1.00 | SUPPORTED | |
| §1 p2 | "An editor trained so that the decoder outputs the target ... does so in every world, yet fails at the second step in every world (R2 = 0.00 on both backbones, n = 480 each), while a closed-form operator of the same form composes" | CL1 | CLoneCOneRone/Rtwo{Bart,Tfive}: 1.00 / 0.00, n = 480, CIs [1.00, 1.00] / [0.00, 0.00]; CLoneRRRRtwoN = 1.00 | SCOPE | The values hold for month, template 0. "In every world" is not qualified: on natural text BART step-1 success is CLseventeenCOneRoneBartVal = 0.96, on unseen templates it is 0.65-0.78 (CL14), and decoder-only Gemma has R2 = CLtwentyfiveCOneRtwo = 0.07. Add "on month". |
| §1 p2 | "low-rank, full-rank, MLP and LoReFT editors behave alike, and a single constant vector, optimised through the decoder, takes the decoded step from every state and fails at the second" | CL21, CL29 | v9 B2/B3 H-objective; CLtwentynineBestROneMin = 0.99, CLtwentynineBestRTwoMax = 0.00 | SCOPE | Holds only for CV-best (learning rate chosen on dev). The C1 setting is mixed or H-const-weak (CLtwentynineDefPlusMax = 0.19, CLtwentynineDefTfiveMax = 0.38). |
| §1 p2 | "Nor does it depend on the horizon, the attribute or added algebra: unrolled training learns a step counter, the same happens on number words ..., and objectives that add closure or inverse constraints ... meet those constraints ... while their chains still fail." | CL3, CL22, CL33, CL30 | U1/U1b/U2/L4 H-shortcut; B4 H-counter on BART weekday only; ORD_C1 confirmed on both backbones; TF H-target-needed | SCOPE | Horizons beyond 4 are decided only on BART weekday, and the other combinations are descriptive (CL22 notes). Most such editors do not learn their horizon at all (3 of 21). The attribute evidence is one non-cyclic attribute. BART TFcycU was not learned. |
| §1 p2 | "every editor that composed was fitted on clean encodings or trained towards them" | as Abstract | as Abstract | SUPPORTED | |
| §1 p2 | "the fundamental, changes least from one state to the next" | CL7 | CLsevenSoneSmallestAll = 13 of CLsevenCellsAll = 13; v8 G4 confirmed (9B-9B) | SUPPORTED | v4/V0 failed, but on its a_1 condition, not on s_1 (CL7 notes). |
| §1 p2 | "an exact step needs rank N - 1; fitted on the slot alone, closed-form operators compose at exactly that rank in all eight ... (descriptive)" | CL5, CL31, THEORY | CLthirtyoneSlotCells = 8; CLthirtyoneSlotNminusTwoMax = 0.17; CLtheoryPoneHolds = 9 of 9 | SUPPORTED | Labelled descriptive, as the ledger has it. |
| §1 p2 | "Fitted on all tokens they often need more ... (decided in four of five tests), and the plane ... is the fundamental, as we preregistered (five of five)" | CL31, CL32 | CLthirtyoneTokens = 4 of 5; v10/RK_fund confirmed, CLthirtytwoFund = 5 of 5 | SUPPORTED | |
| §1 p2 | "Freezing the fundamental makes one-way chains fail ... a signature we prove for ideal codes and confirmed in locked tests; ... two conditions removed before their lock did not show it" | CL5, CL12, CL14, THEORY | v4/V1 H-ms (CLfiveVoneN = 8); v8 N4/G3 confirmed; dropped conditions observed CLfiveDroppedNat = 0.31 and CLfiveDroppedNineB = 0.48; CLtheoryPthreePattern = 131 of 300 | STATUS | (i) Another failed locked condition goes unmentioned: on unseen templates the frozen-fundamental test was not met (CL14 status "M3 and M4 not met"; weekday alternating CLfourteenFoneAltWeekday = 0.78). (ii) The mirror half is mixed (CL12, 6 of 8). (iii) "we prove for ideal codes": Proposition 3 makes the signature conditional, and only 131 of 300 random ideal configurations show it. Section 5 says so, but this sentence does not. |
| §1 p2-3 | "flags every decoder-trained editor we tested and no editor that writes states, although it cannot certify composition" | CL9, CL36 | 33 of 33; CLthirtysixFalseAlarm = 0 of 165; 92 of 157 | SCOPE | Same population issue as in the Abstract (CV with the C1 setting: D 0.00-0.39 / 0.00-1.00 in Table 2). |
| §1 p3 | "The same readout predicts ... but a linear probe does as well, and most of its gain ... is at the level of whole cells" | CL8, CL34 | CLthirtyfourProbeAbsMax = 0.004, CLthirtyfourProbeNineB = +0.016; CLthirtyfourDevGainLo-Hi = 0.005-0.055 | SUPPORTED | CL34 is descriptive; the sentence does not overclaim. |
| §1 p3 | "All confirmatory results come from 10 preregistered rounds ... including the 17 removed or demoted" | META, CL37 | CLmetaRounds = 10; CLthirtysevenConditions = 17 | SUPPORTED | |
| §1 p3 | "The findings hold on natural text and largely at 9B-9B, and the main ones replicate in one decoder-only model; they do not extend to binding edits" | CL17, CL18, CL25, CL13 | v8 Q24 H-natural; v8 Q25 mixed (G2 fails on month); v9 DO decided (partial); CL13 H-slow-decay | SCOPE | The decoder-only replication covers one domain (weekday) only; CL25 status is "partial". On natural text, the T5Gemma freeze condition was dropped and counted as a failure. Section 7 qualifies both points; this summary sentence does not. |

### Section 3 (Setting and protocol, incl. Table 1)

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| §3 p4 | "We also use 240 natural sentences from WikiText-103 that mention one month" | CL17 | CLseventeenWorlds = 240 | SUPPORTED | |
| §3 p4 | "(AdamW, learning rate 10^-3; 600 updates for one-step and 1200 for unrolled editors)" | CL29, CL4, CL15 | CLtwentynineCOneLr = 0.001 matches. The update counts are not in the ledger. | UNSUPPORTED | 600/1200 is not in the ledger. The ledger's training-length run (CLfourMonthNineHundred = 0.35, CLfourMonthTwelveHundred = 1.00; path `month~1C3n1200`) trains a **one-step** C3 on month for 1200 updates. "600 for one-step" is therefore not uniform, or needs a qualifier. |
| Tab 1 caption p5 | "Main results, month, template 0 unless stated. Values are pooled ... 95% world-cluster bootstrap ... Decided: the hypothesis that won the locked test for the row ..., which may have used other worlds or seeds" | all ST claims | FACTS header (ST families, world-cluster bootstrap); CL28 Wilson | SUPPORTED | |
| Tab 1 p5 | RRR-16 R1 and R2N: 1.00 [1.00, 1.00] (160) on both backbones; "gate" | CL1 | CLoneRRRRone*, CLoneRRRRtwoN* = 1.00, n = 160 | SUPPORTED | |
| Tab 1 p5 | C1 R1 1.00 (480), R2N 0.00 (480) on both; H-instr | CL1, CL2 | CLoneCOneRone*Val = 1.00; CLoneCOneRtwoN*Val = 0.00; v2/M1-M3 H-instr | SUPPORTED | |
| Tab 1 p5 | C1-U4 0.00 (480 / 320) H-shortcut; C3-U4 1.00 (480 / 320) confirmed | CL3, CL4 | CLthreeCOneUfour*; CLfourCThreeUfour*; v5/L4 | SUPPORTED | |
| Tab 1 p5 | F{1} one-way 0.00 / 0.00; alternating 1.00 / 0.91 [0.86, 0.96] (160); H-ms | CL5 | CLfiveFonePlus* = 0.00; CLfiveFoneAltBartVal = 1.00; CLfiveFoneAltTfiveVal = 0.91 [0.86, 0.96]; v4/V1 H-ms | SUPPORTED | |
| Tab 1 p5 | Latent agreement 0.931 [0.928, 0.934] (46,080) / 0.959 [0.956, 0.962] (33,120) H-latent; naive 0.630 [0.622, 0.637] / 0.641 [0.626, 0.654] | CL8 | CLeightLatent*Val, CLeightNaive*Val with CIs and n | SUPPORTED | ST values differ from the locked L1 statistic (CLeightAgree* = 0.922 / 0.959), as FACTS notes. |
| Tab 1 p5 | Unseen S-RRR-16 1.00 (160) H-general; natural S-RRR-16 1.00 [0.99, 1.00] (240) H-natural; natural C1 R2 0.00 (720) | CL14, CL17 | CLfourteenUnseen*Val = 1.00; CLseventeenSRRR*Val = 1.00 [0.99, 1.00]; CLseventeenCOneRtwo*Val = 0.00 | SUPPORTED | CL14 is mixed overall, but the row names the hypothesis for M1 only, as the caption defines. |
| Tab 1 p5 | Mean-difference R1 0.00 H-cancel; readout-indexed 1.00 H-state-aware; LoReFT R2 0.04 [0.03, 0.06] / 0.00 (480) H-objective | CL20, CL21 | CLtwentyBoneaRone*Val = 0.00; CLtwentyBonecRtwoN*Val = 1.00; CLtwentyoneLoReFTRtwo*Val | SUPPORTED | |
| Tab 1 p5 | Decode and re-encode 1.00 [0.98, 1.00] (160), reference | CL28 | CLtwentyeightReencode*Val, Wilson | SUPPORTED | |
| Tab 1 p5 | Binding R30 0.74 [0.72, 0.75], R100 0.01 [0.01, 0.02] (1,280) H-slow-decay | CL13 | CLthirteenBindRthirtyVal, CLthirteenBindRhundredVal; v7/K5 H-slow-decay | SUPPORTED | |
| §3 p5 | "The work ran in 10 preregistered rounds" | META | CLmetaRounds = 10 | SUPPORTED | |
| §3 p5 | "Of the 224 predictions locked in the first nine rounds, 17 were removed or demoted ..., 3 of them removed outright where the latent simulation put the outcome on the wrong side" | CL37, CL5, CL21 | CLthirtysevenPredictions = 224; CLthirtysevenConditions = 17; CLthirtysevenRemoved = 3 | SUPPORTED | The ledger gives 224 as the n of `rate_with` and does not say it covers v1-v9 only. For the CL21 condition the ledger says "dropped by the pre-lock check" and does not mention latent simulation. Both details should be checked. |
| §3 p5 | "judged by their original thresholds, 9 are met, 5 are not, including all three removed ones, and 3 cannot be evaluated" | CL37, CL5, CL21 | CLthirtysevenMet = 9, NotMet = 5, NotEval = 3; the three dropped conditions are "original rule: not met" (CL5 ×2, CL21) | SUPPORTED | |
| §3 p5 | "The tenth round removed no condition." | CL29-CL36 | "Removed or demoted conditions: none" for every v10 claim | SUPPORTED | |

### Section 4 (Decoder-trained edits write instructions, incl. Table 2)

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| §4 p5 | "on month its one-step success is 1.00 on BART-base and 1.00 on T5Gemma (n = 480 each)" | CL1 | CLoneCOneRone*Val = 1.00, n = 480 | SUPPORTED | |
| §4 p5 | "Applied a second time it fails in every world (R2 = 0.00 and 0.00)" | CL1 | CLoneCOneRtwo*Val = 0.00, CI [0.00, 0.00] | SUPPORTED | |
| §4 p5 | "RRR-16 ... composes for 2N steps (1.00 and 1.00), and so does the base operator in all ten single-template ... combinations (minimum 1.00)" | CL1 | CLoneRRRRtwoN*Val = 1.00; v5/G5_0 confirmed, CLoneVfiveBaseMin = 1.00 over 10 | SUPPORTED | |
| §4 p5 | "The C1 result holds on five further seeds in each of 3 combinations (R2 at most 0.00)" | CL24 | v9/S C1 confirmed ×3; CLtwentyfourCells = 3; CLtwentyfourCOneRtwoMax = 0.00 | SUPPORTED | |
| Tab 2 caption p6 | "ranges over cells and seeds of per-seed values ... Target-free rows include admitted seeds only. ORD-C1 chains have six steps" | CL29, CL30, CL33 | CL30 cells "admitted seeds only"; CL33 "plus and minus paths (6 steps)" | SUPPORTED | |
| Tab 2 p6 | C1 (new seeds): 1.00 / 0.00 / 0.00 / D 1.00; 2 cells, 10 seeds (BART); 1 cell, 5 seeds (T5Gemma) | CL24 | CLtwentyfourCOneRtwoMax = 0.00; 3 combinations × 5 seeds | SUPPORTED | R1 and D on the new seeds are not in the ledger. |
| Tab 2 p6 | CV (C1 setting): BART R1 0.00-1.00, D 0.00-1.00; T5Gemma R1 0.00-0.38, D 0.00-0.39; 4 cells, 12 seeds | CL29 | CLtwentynineDefPlusMax = 0.19, DefMinusMin = 1.00, DefTfiveMax = 0.38 | SUPPORTED | The D ranges and the 0.00 lower ends are not in the ledger. |
| Tab 2 p6 | CV-best: BART R1 0.99-1.00, T5Gemma 1.00; R2 0.00; D 1.00; 2 + 2 cells, 6 + 6 seeds | CL29 | CLtwentynineBestROneMin = 0.99, BestRTwoMax = 0.00, BestDMin = 1.00, BestSeeds = 12, BestCells = 4 | SUPPORTED | |
| Tab 2 p6 | LoReFT-C1: BART R2 **0.00-0.21**; T5Gemma 0.00; D 1.00 | CL21 | CLtwentyoneLConeRtwo = **0.01** (`derived:v9_lc1_r2_max`); ST pooled month CLtwentyoneLoReFTRtwoBartVal = 0.04 | UNSUPPORTED | The upper end, 0.21, disagrees with the ledger's maximum R2 for LoReFT-C1 (0.01). The ledger is also inconsistent with itself: a pooled 0.04 cannot exceed a per-seed maximum of 0.01 over the same cells. Fix the macro or the table. |
| Tab 2 p6 | Full-rank linear: BART D **0.89-1.00**; T5Gemma R2 0.00-0.01 | CL21 | CLtwentyoneCapD = **1.00** (`derived:v9_b3_d_min`); CLtwentyoneCapRtwo = 0.01 | UNSUPPORTED | The BART D minimum of 0.89 disagrees with the ledger's minimum D over the B3 editors (1.00). 0.89 is also below the "D at least 0.95" of §6. |
| Tab 2 p6 | MLP: 1.00 / 0.00 / 0.00 / 1.00 | CL21 | CLtwentyoneCapRtwo = 0.01, CapD = 1.00, CapRtwoN = 0.00 | SUPPORTED | |
| Tab 2 p6 | TFcyc: BART 1.00 / 0.00 / 0.00 / 1.00, T5Gemma 0.99-1.00; TFinv: BART 0.97-1.00, D 0.97-1.00 | CL30 | CLthirtyROneMin = 0.97, RTwoMax = 0.00, RtwoNMax = 0.00, DMin = 0.97 | SUPPORTED | CLthirtyROneMin covers the plus path only; the table covers both paths. |
| Tab 2 p6 | TFcycU: BART "0 of 6 seeds admitted"; T5Gemma R1, R2 and D 0.95-1.00, 2 cells, 4 seeds | CL30, CL36 | CLthirtyCycUBartAdmitted = 0 of 6; CLthirtyCycUTfiveRTwo = 1.00 (plus); CLthirtysixInstrDMin = 0.95 | SUPPORTED | The lower end of 0.95 for R1 and R2 is not in the ledger. CL30 status: "T5Gemma TFcycU month single seed". |
| Tab 2 p6 | ORD-C1: 1.00 / 0.00 / 0.00 / 1.00, 1 cell, 3 seeds | CL33 | CLthirtythreeCOneROne/RTwo/D | SUPPORTED | |
| §4 p6 | "median cosine 0.986 between writes ... (median cosine 0.003)" | CL2 | CLtwoWriteCosSource = 0.986; CLtwoWriteCosCanon = 0.003 | SUPPORTED | |
| §4 p6 | "probe ... median accuracy 1.00 ... start state in 160 of 160 worlds (BART weekday) and 160 of 160 (T5Gemma month, unrolled CE editor)" | CL2 | CLtwoProbeSource = 1.00; CLtwoSlotStaysBart = 160 (C1v1_s42); CLtwoSlotStaysTfive = 160 (C1U4n_s42) | SUPPORTED | Each count comes from one seed (s42); the sentence does not say so. |
| §4 p6 | "exploratory ... at least 0.974 ... |cos| at most 0.032 ... random directions (0.014-0.025)" | CL26 | CLtwentysixConstMin = 0.974, CosHi = 0.032, NullLo/Hi = 0.014/0.025 | SUPPORTED | Labelled exploratory. |
| §4 p6 | "LoReFT ..., full-rank ... and MLP all write instructions (on month, R2 pooled ... 0.04 and 0.00 for LoReFT and at most 0.01 for the full-rank and MLP)" | CL21 | v9 B2/B3 H-objective; CLtwentyoneLoReFTRtwo*Val = 0.04 / 0.00; CLtwentyoneCapRtwo = 0.01 | SUPPORTED | |
| §4 p6 | "mean difference ... never decodes the target (R1 at most 0.00 in all four combinations), and ... one pair ... works only from that pair's source" | CL20 | B1a H-cancel 4/4, CLtwentyBoneaMax = 0.00; B1b, CLtwentyBonebXzero = 1.00, Other = 0.00 | SUPPORTED | |
| §4 p6-7 | "a constant vector ... learning rate chosen on dev ... (4 of 4 combinations, 12 of 12 seeds: R1 >= 0.99, R2 = 0.00, D = 1.00)" | CL29 | v10/CVbest confirmed ×4; CLtwentynineBest* | SUPPORTED | |
| §4 p7 | "With C1's own setting (learning rate 0.001) ... minus direction only ... (plus R1 at most 0.19, minus at least 1.00) ... T5Gemma (R1 <= 0.38); ... differ only in learning rate and number of updates" | CL29 | CLtwentynineCOneLr = 0.001; DefPlusMax = 0.19; DefMinusMin = 1.00; DefTfiveMax = 0.38; CL29 notes | SUPPORTED | Mixed and failed outcomes are stated as such. |
| §4 p7 | "A vector chosen by the state read from the slot ... composes (one-way R2N at least 1.00 in all four combinations)" | CL20 | B1c H-state-aware 4/4; CLtwentyBonecMin = 1.00 | SUPPORTED | |
| §4 p7 | "C1-U4: one-way R2N = 0.00 and 0.00 ... even for compass, where four steps make a full turn" | CL3, CL22 | CLthreeCOneUfour*Val = 0.00; CL22 notes (compass, horizon = N = 4) | SUPPORTED | |
| §4 p7 | "horizons of eight, sixteen or random ... (3 of 21 admitted, exploratory) ... fail past it (decided on BART weekday only)" | CL22 | CLtwentytwoAdmitted = 3, Trained = 21; v9 B4 H-counter on BART weekday | SUPPORTED | Scope stated correctly. |
| §4 p7 | "relative residual at most 0.47 ... none of the 10 combinations ... (one-way R2N = 0.00) ... (R2 = 0.00, D >= 0.97)" | CL30 | CLthirtyResidMax = 0.47; CLthirtyCells = 10; RtwoNMax = 0.00; RTwoMax = 0.00; DMin = 0.97 | SUPPORTED | |
| §4 p7 | "TFinv ... alternating chains (0.94-1.00 on T5Gemma, 0.36-0.98 on BART-base)" | CL30 | CLthirtyInvAlt{Tfive,Bart}Lo/Hi | SUPPORTED | "work" is weak on BART-base (down to 0.36), but the range is shown. |
| §4 p7 | "TFcycU learns a counter again on T5Gemma (R2 = 1.00 inside the horizon) ... (0 of 6 seeds admitted)" | CL30 | CLthirtyCycUTfiveRTwo = 1.00; CycUBartAdmitted = 0 of 6 | SUPPORTED | T5Gemma month rests on a single seed (CL30 status). |
| §4 p7 | "Measured after the lock (descriptive) ... median distance 0.003, against 1.41 for the chord" | CL35 | CLthirtyfiveSrcCyc = 0.003 (post-lock); CLthirtyfiveChordRef = 1.41; CycMult = 0.001 | SUPPORTED | Labelled post-lock and descriptive. |
| §4 p7 | "On number words ... C1 ... (R1 = 1.00, R2 = 0.00, D = 1.00 on both paths, three of three seeds)" | CL33 | v10/ORD/*/ORD_C1 confirmed; CLthirtythreeCOne* | SUPPORTED | |
| §4 p7 | "C3-U4 reaches one-way R2N of 1.00 and 1.00 (n = 480 and 320), **at least 1.00 on five further seeds**, and 1.00 at 9B-9B" | CL4, CL24, CL18 | CLfourCThreeUfour*Val = 1.00; CLtwentyfourSCThreeMin = 1.00 (minimum of 3 **pooled** combinations); CLtwentyfourCThreeMin = **0.98**; T5Gemma pooled CI [0.99, 1.00]; CLeighteenCThreeMin = 1.00 | SCOPE | "at least 1.00" holds for the pooled per-combination values only. The per-seed minimum in the ledger is 0.98. Write "pooled 1.00 (per-seed minimum 0.98)". |
| §4 p7 | "On number words C3-U4 composes on both backbones (seed median R6 1.00); RRR-16 ... BART-base (R6 >= 0.99) but not on T5Gemma (R6 = 0.00), ... (R1 = 1.00, D = 0.00)" | CL33 | CLthirtythreeCThreeMed = 1.00; RRRBart = 0.99; RRRTfive = 0.00; RRRTfiveROne = 1.00; RRRTfiveD = 0.00; v10/ORD/t5/ORD_state/RRR16 failed | SUPPORTED | The failure is reported. The per-seed minimum of C3-U4 (CLthirtythreeCThreeMin = 0.84) is not mentioned, but "seed median" is stated. |
| §4 p7 | "One-step C3 composes only once trained long enough (... 1.00 after 600 updates against 0.06 after 450; exploratory), and **a locked prediction that on BART-base it would reach R_N >= 70% on every weekday and month seed failed on one of the three month seeds**" | CL4, CL15 | CLfourWeekSixHundred = 1.00; CLfourWeekFourFifty = 0.06 (exploratory) | UNSUPPORTED | The first clause is supported. The failed locked prediction is in neither file: CL4 lists no counter-predictions, and the only failed v6 C-unit prediction (v6/CT1, under CL15) is about latent category accuracy (paths `C/CT1/category_slot`, `agree_slot`), not R_N >= 70 %. Either add the prediction to the ledger, as a counter-prediction of CL4, or correct the text. |
| §4 p7-8 | "LoReFT with the state target composes in three of four combinations but not on T5Gemma month, a condition removed before its lock (observed 0.00)" | CL21, CL37 | CLtwentyoneLCthreeMin = 1.00 (kept); CLtwentyoneLCthreeTfive = 0.00; dropped (not met) | SUPPORTED | |
| §4 p8 | "every editor that composed was fitted on clean encodings or trained towards them" | as Abstract | | SUPPORTED | |

### Section 5 (What composable edits preserve, incl. Fig. 3)

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| §5 p8 | "s1 is the smallest in 13 of 13 ... (6 of 6 in a locked test and 7 of 7 in an exploratory analysis), and in both domains of a second locked test at 9B-9B" | CL7 | CLsevenSoneSmallestAll = 13 of 13; CLsevenSoneSmallest = 6 of CLsevenCells = 6; CLsevenSoneSmallestVthree = 7 of 7; v8 G4 weekday and month confirmed | SUPPORTED | The "locked test" is v4/V0, which failed overall (on a_1). The next sentence says so. |
| §5 p8 | "a1 is the largest in 8 of 11 cells, and the locked test failed on this condition; every exception is a parity mode of a domain with N = 4 or N = 8" | CL7 | CLsevenAoneLargestAll = 8, ACellsAll = 11; v4/V0 failed; exceptions BART egoside, T5Gemma compass (N = 4), T5Gemma compass8 k = 4 (N = 8) | SUPPORTED | |
| §5 p8 | "when the symmetry is broken, as with a scrambled order, the ordering can change" | CL11 | none: CL11 has no spectrum or amplitude measurement for scrambled orders | UNSUPPORTED | Hedged ("can"), but no ledger entry supports it. Cite an analysis or drop it. |
| §5 p8 | "an affine map that sends every state exactly to the next needs rank at least ... N - 1 (Proposition 1)" | CL5, THEORY | CLtheoryPoneHolds = 9 of 9 | SUPPORTED | Theory statement with a numerical check. |
| §5 p8 | "Fitted on the slot alone ... compose at rank N - 1 and fail one rank below in all 8 ... (one-way R2N at rank N - 2 at most 0.17; ... descriptive)" | CL31 | CLthirtyoneSlotCells = 8; CLthirtyoneSlotNminusTwoMax = 0.17 | SUPPORTED | At r = N - 3, T5Gemma month reaches CLthirtyoneSlotBelowMax = 0.29, which is above the 20 % "fails" line, but the sentence only claims N - 2. |
| §5 p8 | "r* is 12 for hour and 8 for compass8 on BART-base, and 13, 32 and 16 for month, hour and compass8 on T5Gemma, and no operator up to rank 16 composes on month with T5Gemma L-L (exploratory)" | CL31, CL18 | CLeighteenLLmonth = 0.86 (exploratory ladder); **no macro for the five RK-full r\* values** | UNSUPPORTED | The values 12, 8, 13, 32 and 16 are in neither file. Only the L-L clause traces. Add RK-full r* macros to CL31. |
| §5 p8 | "in 4 of the 5 combinations ... (decided); on T5Gemma month the full-sequence operator reaches 0.55 at N - 1, above the 50% bound ..., so that test is mixed" | CL31 | v10/RK H-tokens ×4; v10/RK/t5/month mixed; CLthirtyoneTfiveMonthFull = 0.55 | SUPPORTED | The 50 % bound is not in the ledger but is consistent with "mixed". |
| §5 p8 | "A slot operator fitted on a single world is exact at N - 1 by construction" | CL31 | status: "RK-world exact at N - 1 by construction" | SUPPORTED | |
| §5 p8 | "a least-squares fit of limited rank keeps directions in order of their one-step energy, so it drops the fundamental first (Proposition 2)" | THEORY, CL10 | CLtheoryPtwoDim = 58 of CLtheoryPtwoRanks = 58; **CLtheoryPtwoPlane = 49** of 58 | SCOPE | The numerical check holds per dimension at 58 of 58 ranks but per plane at only 49 of 58 (path `T1_holds/prop2_per_plane`). The per-plane reading ("drops the fundamental first") is the weaker one. Qualify it, or explain the 9 exceptions. |
| §5 p8 | "It held in all 5 combinations ... (retained fraction 0.12-0.89 for the fundamental, at least 0.53 for every other plane; computed from training fits before the lock and sealed by hash)" | CL32 | v10/RK_fund confirmed; CLthirtytwoCells = 5; RhoOneLo/Hi = 0.12/0.89; RhoOtherMin = 0.53; status "sealed by SHA256" | SUPPORTED | |
| §5 p8 | "FF-r repairs ... the 4 locked cells on T5Gemma 2B-2B: one-way R2N rises from at most 0.61 to 1.00" | CL10 | v5/Q16 H-alloc; CLtenCells = 4; RRRMax = 0.61; FFMin = 1.00 | SUPPORTED | |
| §5 p8 | "at the other 4 cells of that run ... (hour at ranks 11 and 12, compass8 at 7 and 8), reserving the fundamental reached at most 0.45" | CL10 | CLtenOtherN = 4; CLtenOtherFFMax = 0.45; CL10 notes | SUPPORTED | |
| §5 p8 | "All these ranks are at or above N - 1" | CL10 | notes: "r >= N - 1" | SUPPORTED | |
| §5 p8-9 | "On BART-base and at 9B-9B the ranks we tried were below N - 1 ...: reserving the fundamental **helps only partly on BART-base (exploratory)** and does not repair the operator at 9B-9B (descriptive)" | CL18, CL10 | CLeighteenFFnineMonth = 0.51, FFtenMonth = 0.46 (9B-9B); no BART FF macro | UNSUPPORTED | The 9B-9B clause traces. The BART-base FF result has no ledger entry (CL10 is T5Gemma only), although Fig. 2 draws v5 FF-r curves for BART. |
| §5 p9 | "The frozen-fundamental half held in all 8 locked cells (N >= 7 on both backbones), on natural text with BART-base and on weekday at 9B-9B; Table 1 shows it on month (0.00 and 0.00, alternating 1.00 and 0.91)" | CL5, CL17, CL18 | v4/V1 H-ms, CLfiveVoneN = 8; v8/N/bart/N4; v8/G/weekday/G3; CLfiveFone* | SUPPORTED | |
| §5 p9 | "For T5Gemma natural text and 9B-9B month ... removed; the observed one-way R2N of 0.31 and 0.48 are failures ... and we count them as such" | CL5, CL37 | CLfiveDroppedNat = 0.31; CLfiveDroppedNineB = 0.48; "original rule: not met" | SUPPORTED | |
| §5 p9 | "The mirror half was mixed: it held in 6 of the 8 locked cells and fell short on hour on both backbones" | CL12 | v4/V2b mixed; CLtwelveMirrorHeld = 6 of 8; MirrorBartHour = 0.00, MirrorTfiveHour = 0.22 (< 0.25) | SUPPORTED | |
| §5 p9 | "a chain with the fundamental frozen never fails once N >= 9 (odd N); with the calibrated weights, the fundamental carries most of the readout distance near half a turn ..., and success at small with failure at large displacements appears in only 131 of 300 random ideal configurations" | THEORY, CL6 | CLtheoryPthreePattern = 131; CLtheoryPthreeTrials = 300 | SUPPORTED | 131 of 300 traces. The "N >= 9" statement (theorem) and "carries most of the readout distance" have no ledger value. |
| §5 p9-10 | "RRR-16 and C3-U4 keep the slot close to the gold code on every plane (median deviation at most 0.53 ...; descriptive)" | CL35 | CLthirtyfiveStateMax = 0.53 | SUPPORTED | |
| §5 p10 | "LoReFT with the state target ... BART-base month ... (at most 0.26) ... (up to 1.03); on T5Gemma month it fails, and the plane that drifts most is the fundamental (1.40)" | CL35, CL21 | CLthirtyfiveLoReFTBartLow = 0.26, BartHigh = 1.03, TfiveFund = 1.40 | SUPPORTED | Descriptive (CL35), labelled at the start of the paragraph. |
| §5 p10 | "An edit that only rotates the slot ... (one-way R2N 1.00 on templates and 1.00 on natural text; descriptive ...)" | CL23 | CLtwentythreeRotTzero = 1.00; RotNat = 1.00; v9 B5 descriptive | SUPPORTED | |
| §5 p10 | "scrambling ... still gives composable closed-form operators in 10 of 10 cells, at a different rank (16 for scrambled month)" | CL11 | CLelevenScrComposable = 10 of 10; CLelevenRstarScrMonth = 16 | SUPPORTED | |
| §5 p10 | "We had also locked a prediction that at rank N - 2 the natural order would give higher single-step success than a maximally scrambled one; it failed, as single-step success was the same under both orders" | CL11 | v2/R3 failed | SUPPORTED | The failure traces. The reason ("the same under both orders") has no ledger value. The only natural-vs-scrambled month number is CLelevenMonthDiff = -0.13 (path `S/month/diff`); check that it is not this statistic. |
| Fig 3 p10 | "(a) RRR at ranks 8, 9 and 10, below r* = 11, on BART month: one-way chains fail and recover at t = N, alternating chains survive. (b) ... mirror-image curves on both backbones" | CL5, CL12 | v2/R1-R2, v3/HS1-HS3 confirmed (CLfiveRstarSharp = 4 domains with r* = N - 1); mirror half held except on hour | SUPPORTED | There is no BART-month-specific r* macro; it is implied by CL5. Panel (b) is month, where the mirror half held. |

### Section 6 (Detecting instruction writes and predicting composition, incl. Fig. 4)

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| §6 p10 | "every decoder-trained cell had D >= 0.5 and failed, and every state-supervised cell had D <= 0.2: the smallest D over the 66 ... is 1.00 [0.98, 1.00], the largest over the 82 ... 0.00 [0.00, 0.02]; ... all 24 editor cells at 9B-9B" | CL9, CL18 | v5/L3a-c confirmed; CLnineCEDMin = 1.00 [0.98, 1.00], CEDCells = 66; CLnineStateDMax = 0.00 [0.00, 0.02], StateDCells = 82; CLeighteenDsepCells = 24 | SUPPORTED | |
| §6 p10 | "Every instruction writer of Section 4 that was added later, from the constant vector to the closure editors and number words, has D at least 0.95 on all 132 (cell, path) pairs" | CL36 | CLthirtysixInstrDMin = 0.95 over CLthirtysixInstrPaths = 132; note: "CV-best and admitted TF on 3 paths, ORD-C1 on 2 paths" | SCOPE | The 132 pairs cover only CV-best, the admitted TF editors and ORD-C1. "Every instruction writer of Section 4 that was added later" also covers the v9 LoReFT, full-rank and MLP editors and CV with the C1 setting. Table 2 shows full-rank BART D down to 0.89 and CV down to 0.00. Name the population. |
| §6 p10 | "Used as a rule (descriptive), D >= 0.5 flags 33 of 33 decoder-trained cells and 0 of 165 other cells" | CL36 | CLthirtysixDetect = 33 of 33; FalseAlarm = 0 of 165 | SUPPORTED | |
| §6 p10 | "of the 157 cells with D <= 0.2, 92 do not compose" | CL36 | CLthirtysixFalseAccept = 92 of FalseAcceptN = 157 | SUPPORTED | |
| §6 p11 | "Most of these are closed-form operators ...: all 41 cells of editors trained with the state target have D <= 0.2, and 13 of them do not compose" | CL36 | CLthirtysixTrainedN = 41, TrainedAccepted = 41, TrainedFail = 13 | SUPPORTED | 92 - 13 = 79 other cells, so "most" holds. |
| Fig 4 p11 | "(a) Unrolled CE editors are exact inside their training horizon and fail after it. (b) ... completely separated"; legend "66 cells", "82 cells" | CL3, CL9 | CLnineCEDCells = 66; StateDCells = 82; CLnineCEDMin = 1.00 vs StateDMax = 0.00 | SUPPORTED | |
| §6 p11 | "the prediction agrees ... 0.931 [0.928, 0.934] ... (n = 46,080) and 0.959 [0.956, 0.962] ... (n = 33,120), against 0.630 and 0.641 ...; it reaches 0.967 and 0.939 on natural text and 0.929 at 9B-9B" | CL8, CL17, CL18 | CLeightLatent*Val/N; CLeightNaive*Val; CLseventeenAgreeBart = 0.967, AgreeTfive = 0.939; CLeighteenAgree = 0.929 | SUPPORTED | "all closed-form and state-supervised cells" = "all non-CE L cells" (ST note). |
| §6 p11 | "Two preregistered comparisons qualify this (Table 12; descriptive)" | CL34 | status "descriptive (v10 PB, preregistered estimate)" | SUPPORTED | |
| §6 p11 | "A linear probe ... does as well (within 0.004 on four populations; at 9B-9B the difference is +0.016 in the probe's favour)" | CL34 | CLthirtyfourProbeAbsMax = 0.004; CLthirtyfourProbeNineB = +0.016 | SUPPORTED | |
| §6 p11 | "a baseline that decodes dev chains ... comes within 0.005-0.055 of the readout ...; on T5Gemma natural text it adds essentially nothing beyond that" | CL34, CL27 | CLthirtyfourDevGainLo/Hi = 0.005/0.055; CLthirtyfourStepOneGapLo/Hi = 0.30/0.33; CLtwentysevenNatTfive = 0.005 (Lo -0.003) | SUPPORTED | |
| §6 p11 | "errors are mostly over-estimates (6,601 ... against 2,656 ...; exploratory)" | CL15 | CLfifteenOver = 6,601; CLfifteenUnder = 2,656 | SUPPORTED | |

### Section 7 (Scope)

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| §7 p11-12 | "On 240 WikiText-103 sentences ... slot-only operator composes (1.00 [0.99, 1.00] ... and 1.00 ...), C1 again writes instructions (step-1 success 0.96 and 1.00, R2 0.00 on both, D at least 0.97), the freeze signature holds on BART-base, and the latent prediction holds" | CL17 | CLseventeenWorlds = 240; SRRR*Val; COneRone*Val = 0.96 / 1.00; COneRtwo*Val = 0.00; DMin = 0.97; v8/N/bart/N4, N5 confirmed | SUPPORTED | The non-ST minimum, CLseventeenCOneRoneMin = 0.95, differs from the ST 0.96 used here. That is consistent, since they are different statistics. |
| §7 p12 | "The locked verdict is that the findings carry over on both backbones; the T5Gemma freeze condition was removed before the lock and is counted as a failure." | CL17, CL5 | v8/N/Q24 H-natural; N4/t5 F1_plus dropped, not met | SUPPORTED | |
| §7 p12 | "On T5Gemma 9B-9B five of six locked tests hold ...: instruction writes (R2 = 0.00, D separating all 24 ...), the freeze signature (with one month condition removed ...), the spectrum, the latent prediction (0.929 against 0.603 ...) and composition of the state-supervised unrolled editor (1.00)" | CL18 | Q25 mixed: G1, G3-G6 hold, G2 fails on month; CLeighteenCOneRtwoMax = 0.00; DsepCells = 24; Agree = 0.929; Naive = 0.603; CThreeMin = 1.00 | SUPPORTED | |
| §7 p12 | "The rank test fails on month: rank 11 composes ..., but operators below it do not all fail (RRR-9 0.62, RRR-10 0.17), and reserving the fundamental does not repair them (FF-9 0.51, FF-10 0.46; descriptive)" | CL18 | v8/G/month/G2 failed; CLeighteenRstarMonth = 11; RnineMonth = 0.62; RtenMonth = 0.17; FFnineMonth = 0.51; FFtenMonth = 0.46 | SUPPORTED | |
| §7 p12 | "The smaller sizes (exploratory, closed form only) repeat the weekday picture; on L-L month no operator up to rank 16 composes (RRR-16 0.86), and B-B month failed the reconstruction gate" | CL18 | ladder exploratory; CLeighteenLLmonth = 0.86; CLeighteenBBmonthRecon = 0.986 | SUPPORTED | "repeat the weekday picture" has no macro. |
| §7 p12 | "On templates never seen ..., the slot-only operator composes (1.00, 1.00 and 0.98 on BART-base for weekday, month and hour; 1.00 on T5Gemma month), while C1 transfers less (step-1 success 0.65-0.78 on BART-base, failing at the second step)" | CL14 | v6/M1 H-general; CLfourteenBase{Weekday,Month,Hour,Tfive} = 1.00/1.00/0.98/1.00; ConeRoneWeekday = 0.65, ConeRoneHour = 0.78 | SUPPORTED | No ledger value for C1 "failing at the second step" on unseen templates. |
| §7 p12 | "The locked verdict is mixed." | CL14 | status "mixed (v6 Q18')" | SUPPORTED | |
| §7 p12 | "The latent prediction holds on BART-base (0.931 against 0.728) but over-estimates on T5Gemma (category accuracy 0.75)" | CL14 | CLfourteenAgreeBart = 0.931; NaiveBart = 0.728; CatTfive = 0.75; M4 not met | SUPPORTED | |
| §7 p12 | "the frozen-fundamental test missed its absolute alternating threshold on weekday (0.78) while passing on month (0.84)" | CL14 | CLfourteenFoneAltWeekday = 0.78; FoneAltMonth = 0.84; status "M3 ... not met" | SUPPORTED | The ledger itself is inconsistent here: the counter list gives "v6/M3 (confirmed, True)" while the status says "M3 not met". |
| §7 p12 | "one-way chains shed their off-manifold part within a cycle, while alternating chains accumulate 4.5-58 times the one-way value after 2N steps (confirmed); the first-order account of Remark 1 failed its locked tests" | CL16 | v7/A1 confirmed; CLsixteenNOneMin/Max = 0.31/0.71; AltMin/Max = 4.5/58; v7/A2, A3 failed | SUPPORTED | "shed" is strong: 31-71 % of the step-1 off-manifold norm remains after N steps. The ledger calls it "proposition 4"; the paper calls it "Remark 1". |
| §7 p12 | Gemma 2 2B: "every locked test held on weekday: ... rank 6 composes (1.00), ... (0.00) ... (1.00), ... (R2 = 0.07, D = 0.84), ... (1.00), ... 0.992 ... against 0.644" | CL25 | DO1a-DO6 confirmed; CLtwentyfiveRstar = 6; RtwoN = 1.00; FonePlus = 0.00; FoneAlt = 1.00; COneRtwo = 0.07; COneD = 0.84; CThree = 1.00; Agree = 0.992; Naive = 0.644 | SUPPORTED | |
| §7 p12 | "4 models of other decoder-only families failed our tokenization or exact-repetition gates, so this evidence rests on one model and one domain" | CL25 | CLtwentyfiveOtherModels = 4 | SUPPORTED | |
| §7 p12 | "survives 30 steps on 5 of eight seeds but decays by 100 steps on all of them (R100 = 0.01 [0.01, 0.02], n = 1,280), and an editor given oracle routing decays by 30 steps (median R30 = 0.04)" | CL13 | v7/K5 H-slow-decay, K7 H-unrepresentable; CLthirteenSurvivors = 5; HundredMax = 0.06; BindRhundredVal = 0.01 [0.01, 0.02]; OrEightThirty = 0.04 | SUPPORTED | |
| §7 p12 | "Raising its write rank does not help (exploratory)" | CL13 | v8 E2/E2b exploratory; CLthirteenEtwoRthirtyMax = 0.04 | SUPPORTED | K8 was demoted to exploratory ("original rule: met"); its relation to this clause is not stated in the ledger. |
| §7 p12 | "The main trained-editor results rest on eight seeds in 3 combinations, the binding results on eight seeds, and the rest on three seeds." | CL24, CL13, CL30, CL2 | CLtwentyfourCells = 3 (8 seeds); CL13 8 seeds | SCOPE | "The rest on three seeds" is contradicted in places: T5Gemma TFcycU month uses a single admitted seed (CL30 status), and the 160 of 160 slot readouts use one seed (s42; CL2). |
| §7 p12-13 | "decoding and re-encoding ... composes trivially (one-way R2N = 1.00) but costs more: 0.22 s against 0.13 s ... and 1.33 s against 0.91 s ... (descriptive)" | CL28 | CLtwentyeightRtwoN = 1.00; BartRe = 0.22; BartLat = 0.13; TfiveRe = 1.33; TfiveLat = 0.91 | SUPPORTED | |

### Section 8 (Discussion and conclusion)

| loc | sentence | claims | evidence | verdict | note |
|---|---|---|---|---|---|
| §8 p13 | "An edit ... that decodes correctly after one step need not compose." | CL1 | v2/G2_0, v5/G5_0, v5/L3b confirmed | SUPPORTED | |
| §8 p13 | "Editors trained through the decoder write an instruction ..., in every form we tested, from a single constant vector to an MLP, over one step or several, and with every constraint we added short of a target encoding; the edited slot does not move to the next state." | CL2, CL3, CL21, CL22, CL29, CL30, CL35 | as in Abstract rows 1-2 | SCOPE | "every form we tested" includes CV with the C1 setting, which learns almost nothing on T5Gemma (H-const-weak), and BART TFcycU, which is not learned. Horizons beyond 4: 18 of 21 editors did not learn, and the decision covers BART weekday only. "Slot does not move" for the v9/v10 editors is descriptive or post-lock (CL35). |
| §8 p13 | "every editor that composed was fitted on clean encodings or trained towards them" | as Abstract | | SUPPORTED | |
| §8 p13 | "on the slot, an exact closed-form step needs rank N - 1, as predicted ...; fitted on all tokens, an operator can need more rank because it also fits the context, and then gives up the fundamental, the slowest plane, which only long chains test" | CL31, CL32, CL7, CL5 | slot r* = N - 1 in 8 (descriptive); H-tokens 4 of 5 (T5Gemma month mixed); RK_fund 5 of 5 confirmed | STATUS | This is the conclusion-level restatement of the slot result with no "descriptive" label, and "because it also fits the context" is stated without the mixed T5Gemma month test (as in the Abstract). |
| §8 p13 | "One decoded step does reveal instruction writes when ... compared with a readout ..., and chains of a full cycle, one-way and alternating, reveal the rest." | CL9, CL36, CL5 | CLthirtysixDetect = 33 of 33; composition is judged on R2N (two cycles) | SCOPE | The ledger has no test showing that one full cycle suffices. All composition verdicts use 2N steps, and the D-accepted failures (92 of 157) are identified with R2N. Write "two cycles" or soften. |
| §8 p13 | "No decoder objective we tried ... produced state writes; a target for the state, or a fit to clean encodings, did." | CL21, CL30, CL3, CL22, CL36 | 41 of 41 state-target cells have D <= 0.2 (CLthirtysixTrainedAccepted) | SUPPORTED | "State write" is meant in the D sense. 13 of those 41 still do not compose, and LoReFT-C3U4 on T5Gemma month and ORD RRR-16 on T5Gemma fail. Section 4 says this, but here a reader could take "did" to mean "composed". |
| §8 p13 | "a constant steering vector can move the decoded output by one step but cannot move the state" | CL20, CL29, CL35 | CVbest R1 >= 0.99, D = 1.00; mean-difference R1 = 0.00; CLthirtyfiveSrcCVbest = 0.46 (post-lock) | SUPPORTED | The mean-difference vector cannot move the decoded output either (R1 0.00); "can" refers to the optimised vector. |
| §8 p13 | "when rank is scarce, the fundamental is the plane to check: its loss shows up only at large displacements" | CL32, CL10, CL5, THEORY | RK_fund 5 of 5; Q16 H-alloc; freeze signature; 131 of 300 | SUPPORTED | It is conditional on the readout weight (Proposition 3), which Section 5 states. |
| §8 p13 | "two encoder-decoder families and one decoder-only model on one domain, ... and 5 locked conditions removed or demoted ... that would not have been met" | CL25, CL37 | CLthirtysevenNotMet = 5 | SUPPORTED | |
| §8 p13 | "In the settings we studied, a composable edit writes the next state rather than an instruction and keeps the slot on its code, fundamental included; both properties can be checked without decoding a chain." | CL35, CL4, CL9, CL8 | CLthirtyfiveStateMax = 0.53 (descriptive); CLthirtyfiveLoReFTBartHigh = 1.03 | STATUS | "Keeps the slot on its code" rests on descriptive HP results (CL35, part post-lock) but is stated as a general conclusion. One composing editor, LoReFT-C3U4 on BART month, lets the higher harmonics drift by up to 1.03 of the amplitude, so only "fundamental included" is firmly supported. |

## (c) Problems that most need the author's attention

**UNSUPPORTED (all 7 sentences)**

1. **Table 2, LoReFT-C1 BART R2 = 0.00-0.21 (§4, p.6).** The ledger's maximum is CLtwentyoneLConeRtwo = 0.01 (`derived:v9_lc1_r2_max`). That macro is itself inconsistent with the ST pooled month value CLtwentyoneLoReFTRtwoBartVal = 0.04, because a pooled rate cannot exceed a per-seed maximum over the same cells. Either the macro covers a different path or set of cells, or the table is wrong. Reconcile the two and add the 0.21 to the ledger if it is right.
2. **Table 2, full-rank linear BART D = 0.89-1.00 (§4, p.6).** The ledger's minimum is CLtwentyoneCapD = 1.00 (`derived:v9_b3_d_min`). This value also bears on the §6 sentence "D at least 0.95" (problem 10).
3. **RK-full r\* values "12 ... 8 ... 13, 32 and 16" (§5, p.8).** None of them is in the ledger; CL31 has no r* macros. Add them, since they carry the "they often need more" argument.
4. **"a locked prediction that on BART-base it would reach R_N >= 70% on every weekday and month seed failed on one of the three month seeds" (§4, p.7).** This prediction is not in the ledger. CL4 lists no counter-predictions, and v6/CT1 (CL15) is a latent-prediction test. If the failure is real, add it to CL4's counter-predictions and to the Table 9 accounting. Otherwise correct the text.
5. **"600 updates for one-step and 1200 for unrolled editors" (§3, p.4).** These are not in the ledger. The ledger's v6 training-length run trains a one-step C3 on month for 1200 updates (`month~1C3n1200`; 0.35 at 900), so "600 for one-step" is at least not uniform.
6. **"reserving the fundamental helps only partly on BART-base (exploratory)" (§5, pp.8-9).** There is no BART FF entry in the ledger (CL10 is T5Gemma only, and CL18 is 9B-9B). Add the macro or cite the source.
7. **"when the symmetry is broken, as with a scrambled order, the ordering can change" (§5, p.8).** The ledger has no spectral measurement under scrambled orders.

**STATUS**

8. **Abstract and §8: the rank results.** "fitted on the slot alone they compose at the predicted rank ... as preregistered" (Abstract) and "on the slot, an exact closed-form step needs rank N - 1 ...; ... because it also fits the context" (§8). The slot-only result is descriptive (CL31 status). The context explanation is decided in 4 of 5 combinations, with T5Gemma month mixed. Only the fundamental clause is preregistered and confirmed (CL32). Section 1 labels these correctly; the Abstract and §8 should too.
9. **§1: "confirmed in locked tests; ... two conditions removed before their lock did not show it".** This omits the locked frozen-fundamental test on unseen templates, which was not met (CL14 "M3 ... not met", weekday alternating 0.78). It also omits that the mirror half is mixed (CL12, 6 of 8). And "we prove for ideal codes" overstates Proposition 3, which is conditional: the pattern appears in only 131 of 300 configurations.
10. **§8, final sentence: "keeps the slot on its code, fundamental included".** It rests on descriptive or post-lock HP data (CL35), and LoReFT-C3U4 composes on BART month while the higher harmonics drift by up to 1.03.

**SCOPE (most consequential first)**

11. **The decoder-trained generalisation:** Abstract rows 1-2, §1 rows 3-5 and the §8 summary. Three qualifiers are missing:
    - the constant vector writes an instruction only with the learning rate chosen on dev; with the C1 setting it is mixed or H-const-weak (CL29 counter-predictions);
    - for horizons beyond 4, 18 of 21 editors did not learn, the decision covers BART weekday only, and BART TFcycU was not learned;
    - "in every world" holds on month, template 0; it fails on natural text (BART 0.96), on unseen templates (0.65-0.78) and on Gemma (R2 = 0.07).
12. **D as a detector:** Abstract, §1 and §6 ("Every instruction writer ... added later ... D at least 0.95 on all 132 pairs"). The ledger's 33 of 33 and 132 pairs cover specific populations (CV-best, admitted TF, ORD-C1). Table 2 shows full-rank BART at D 0.89 and CV (C1 setting) at D as low as 0.00. Restrict the claim to editors that take the decoded step, and name the population behind the 132.
13. **"at least 1.00 on five further seeds" (§4, C3-U4).** This is the minimum over pooled combinations. The ledger's per-seed minimum is CLtwentyfourCThreeMin = 0.98.
14. **"the rest on three seeds" (§7).** T5Gemma TFcycU month uses a single admitted seed (CL30), and the 160 of 160 slot readouts use one seed (CL2).
15. **"chains of a full cycle ... reveal the rest" (§8).** Every composition verdict in the ledger uses 2N steps; no test shows that one cycle suffices.
16. **Proposition 2's "drops the fundamental first" (§5).** The ledger's numerical check holds per plane at only CLtheoryPtwoPlane = 49 of 58 ranks, against 58 of 58 per dimension.
17. **§1: "the main ones replicate in one decoder-only model".** Add "on one domain (weekday)", as CL25 is partial.

**Ledger-side inconsistencies and untraceable details** (no verdict change, but worth fixing before the next audit)

18. Inconsistencies inside the ledger:
    - CLtwentyoneLConeRtwo (max 0.01) is smaller than the pooled CLtwentyoneLoReFTRtwoBartVal (0.04); see problem 1.
    - CL14's counter list gives "v6/M3 (confirmed, True)" while its status says "M3 ... not met".
    - CLthirtysevenPredictions = 224 is the n of `rate_with` and is not stated to cover v1-v9 only, as §3 says.
19. Details in SUPPORTED rows that have no ledger value:
    - "single-step success was the same under both orders" (v2/R3); the only nearby number is CLelevenMonthDiff = -0.13 (`S/month/diff`), which should be checked against this wording;
    - "never fails once N >= 9 (odd N)" and "the fundamental carries most of the readout distance near half a turn";
    - C1 being rank 16 (Fig. 1);
    - the 50 % bound of the RK rule;
    - the Table 2 D ranges for CV and the 0.95 lower end of TFcycU R1/R2;
    - the latent-simulation reason given for the CL21 removal (the ledger says "pre-lock check").

## 2026-12-06，第四轮对抗审稿

- **对象**：`cc/round8b` 907b8d1（lead/round8 fcfa497 加 B25a–d），tectonic 编译，62 页。
- **方式**：按 LEAD_ROUND8.md 第 8 节，开三个冷启动的 general-purpose 子代理。它们没看过写作过程，各自只拿 `paper/local_review/round4/` 下自己那一份副本，并被要求不打开仓库里的任何其他文件，也不上网。
  1. **审稿**（`review/`）：
     - **材料**：`paper.pdf` 与 `REQUIREMENTS.md`。后者包括：
       - 前三轮的审稿表与必查项 a(i)–a(iv)；
       - 第三轮 M1–M8 的原文（照录本文件第三轮审稿的 "Major comments"，已逐字核对）；
       - 第 8 节的四项新要求：ICML 2027 第一阶段（格式、正文 8 页、匿名、两份声明）、第十一轮各单元的设计与报告及"违背预期"部分是否如实写出、第 4 节 C3-U4 minus 路径的限定与摘要/引言/结论是否相容、再压篇幅时先移什么。
     - **打分**：仍用 1–10。
  2. **数学核对**（`math/`）：
     - **材料**：只拿 `C_theory.tex`，数值宏（11 个 `\CLtheory…`）替换成取值，此外没有任何改动。
     - **方式**：逐行检查引理 1、命题 1–3、"When the signature appears" 一段与 Remark 1。
     - **数值检查**：在 defq 上用 srun 跑了 4 个只用 CPU 的小脚本，在会话 scratchpad 的 `round4_math/` 里。
  3. **论断审计**（`audit/`）：
     - **材料**：`paper.pdf`、`FACTS.md`、`claims.yaml`、`predictions_all.json`。
     - **范围**：摘要、引言、第 3–8 节中每个带数字或带比较的句子，含图表标题与表 1、表 2 的各行；第十一轮的句子全部覆盖。
     - **判定**：SUPPORTED、SCOPE、STATUS 或 UNSUPPORTED。
- **限制**：
  - 三个子代理都用 `.venv` 里现成的 pypdf、numpy、yaml，经 srun 在 defq 上运行，没有安装任何软件包（已核对 scratchpad，没有新建的 venv、pyvenv.cfg 或 site-packages）。
  - 集群上没有 PDF 光栅化工具，审稿人看不到曲线，只能依据图注、坐标轴文字与正文，它在文中注明了。
  - 论断审计的子代理没能把报告写进文件（子代理不允许写报告文件），下面的原文取自它交回的全文；全文末尾一段说明"未能保存"的附言是写给我的，不属于报告，没有照录。审稿与数学核对交回的全文与它们写下的文件逐字相同。
- **结论**：
  - **审稿**：6/10（weak accept，略高于线），置信度 4/5。前三轮分别是 3/10、4/10、5/10。
    - **第一阶段**：不会被筛掉。ICML 模板双栏，正文到第 8 页结束，匿名，两份声明都在；AI Disclosure 末尾还有占位的 "[v11: authors to confirm the wording.]"，必须删掉。
    - **第三轮 M1–M8**：
      - 已解决：M2、M4、M6、M8（M4、M6 各有残余，M6 另提出一个新问题）；
      - 大体解决：M3、M5；
      - 部分解决：M1、M7。
    - **新的主要意见 M1–M7**：
      - M1：PC 编辑器（C1 的交叉熵加探针项）走一步后 D ≤ 0.02 且不组合，摘要、引言与第 6 节 "flags every decoder-trained editor" 的说法被自己的数据推翻；
      - M2：minus 路径的限定没有进入论断，"整周期"的建议抓不到第 13 步以后的失败，应改为 2N 步、两条单向路径；
      - M3：唯一的下游学习读出器（CONS）在 BART C3-U4 上只读对 0.30–0.62 的 weekday，却只在附录；范围其余照旧；
      - M4：PC 与 TFβ 的 dev 链在锁定前已解码，DR 的操作选择写于锁定之后，与 "All confirmatory tests were preregistered" 不合；
      - M5：目标与优化路径混在一起，需要从 RRR-16 或 C3-U4 热启动的对照；
      - M6：Clopper–Pearson 区间把同一批 world 的多个 seed 当作独立记录；
      - M7：附录残留内部标识、Python 布尔值、计划行号，claim 表中 "proposition 4" 等不一致。
  - **数学**：
    - 引理 1、命题 1–3 按所述成立，证明完整；约 100 个 gap 秩、3000 个随机读出配置与各闭式特例的数值检查全部通过。
    - 第 122 行括号 "a frozen plane gives ε_k = 2" 是错的：N/gcd(k,N) 为奇数时不成立（N=7、k=1 时为 1.950；N=12、k=4 时为 √3）。
    - 第 76–77 行与 190–191 行说命题 2 的极小元在流形外的作用"不确定"，只对一半：秩约束迫使 range Δ = U ⊆ S，S⊥ 分量被原样保留，只有 S⊥ → U 的泄漏块是自由的；因此 Remark 1 的 B± 不可能来自命题 2 的极小元，第 202–203 行 "fitted operators contract the off-manifold part" 对它们也不成立；对留出 world，自由块会改变链（有数值反例）。
    - Remark 1 的漂移对命题 3 的读出不可见（读出只看 K 中的平面），附录没有说漂移影响哪个可观测量；"first order" 的适用窗口 t‖B±‖ ≪ 1 应写明。
    - "The bound is sharp: N = 5 and N = 7 fail, and N = 8 fails by a tie" 正确但不完整：N = 3、4、6 也失败；边界 λ(N−8)a² 在 N ≡ 0 (mod 4) 时取等号。
  - **论断审计**：171 项。SUPPORTED 143、SCOPE 15、STATUS 2、UNSUPPORTED 11。
- **正文未改**。三份原文照录在下面，由负责人逐条决定如何回应。

### Claude 的核实备注（只陈述事实，不是回应）

1. **审稿 M1、审计 (c)2（PC 编辑器与 D）**：
   - `composability_mechanisms_v10/results/predictions.json` 的 18 个 PC1 / PC-U4 格子中，有 seed 的 D ≥ 0.5 的只有 T5Gemma month β = 0.1 的两个：PC1 0.56–0.62，PC-U4 0.79–0.95。
   - PC 格子不在 DX 的网格（第十轮的 198 个格子）里。
   - PC 单元的锁定状态判据本身含 D ≤ 0.20（`analyze11.py` 的 `pc_unit`：state = 两条单向 R_2N 都 ≥ 0.90 且 D ≤ 0.20）。
2. **审稿 M2 与 §8e（原 C3-U4 seed 的 minus 路径）**：
   - 表 1 的 C3-U4 行（BART 480、T5Gemma 320）只取 plus 路径：`composability_mechanisms_v9/st.py` 中 `C3U4_R2N` 取第五轮 month 的 `plus`，24 步；编辑器为 BART `C3U4v4` s42–44、T5Gemma `C3U4n` s42–43。
   - 第五轮的链记录（`composability_mechanisms_v4/results/chains.csv`）里有同一批编辑器的 minus 链，R_24 为：BART month s42 / s43 / s44 = 1.00 / 0.48 / 0.92；T5Gemma month s42 / s43 = 1.00 / 1.00。
   - 表 12 的 DS 面板只列了 T5Gemma 的这两个编辑器（贪心与 beam 4 的 minus 都是 1.00）。BART 的三个值我没有在正文、表 1 或表 12 中找到。
3. **审稿 M6（Clopper–Pearson 合并 seed）**：
   - 合并全部记录（seed 数 × n）是按 LEAD_ROUND8 B25b 与第三轮 M6 的修改做的，例如 0/480 的上界为 0.008。
   - 若只按 160 个不同的 world 计，0/160 的 Clopper–Pearson 上界为 0.0228。
4. **审稿 M7 与第一阶段（AI Disclosure 占位）**：那一句是 `sections/09_statements.tex` 中的 `\vXI` 标记。LEAD_ROUND8 第 2 节写明那里等作者定稿。
5. **审稿 a(iii)、M7 与审计 7.8（"proposition 4"）**：出自 `claims.yaml` 中 CL16 与 THEORY 的英文文本（第 2596、2598、6788 行），经 claim 表进入附录。
6. **审计 (c)1（"Only the tenth round's plan stated the expected outcome of every test"）**：
   - `predictions_all.json` 中 expected 为 none 的条目在 v2–v11 各轮都有，其中 v10 有 9 条；每条都有 expected 的只有 v1。
   - 101 个 decided 条目覆盖全部 11 轮，其中 v11 有 36 个。
7. **审计 (c)3（D_re 的状态）**：`predictions_all.json` 中 DX/D_re 的 outcome 为 "decided"，verdict 为 "depends on the readout"，decided_class 为 "against expectation"。
8. **审计 7.10（"two could not be run"）**：附录 D（`sections/G_analyses.tex` 第 233–236 行）写了两个：1B Llama 是 gated repository，7B Mistral 超出磁盘配额。台账 CL25 只记了 Mistral。
9. **审计 7.5（"Smaller sizes repeat the weekday picture"）**：表 13（`generated/tables/scale.tex`）有 B-B、L-L 与 9B-9B 的 weekday 行。台账的 ladder 条目只有 month。
10. **审计 5.12（"never appears for N ≥ 9"）**：
    - `C_theory.tex` 的 "When the signature appears" 一段给出了推导（margin ≥ λ(N−8)a²）。
    - 数学核对的第 3 项检查独立复核了这一点：N = 3…20 中，失败的恰为 N = 3…8。
11. **审计 3.6、3.8（20% 与 0.5 的阈值）**：
    - D 的 0.5 与 0.2 是 `main.tex` 的 `\Dhi`、`\Dlo`（注释为 v5 protocol L3a–c）。
    - 附录的阈值表中有 D ≥ 0.5 与 R_2N ≤ 0.20 的锁定条件（v5 L3a–b、v6 M5、v10 TF）。
    - 审计的材料里没有这张表。

### 审稿原文（照录）

*I read the PDF only through its text layer: pypdf extracted all 62 pages, run through srun. I also checked text positions and embedded fonts with pypdf to verify the layout. No rasteriser was available, so I did not see the plotted curves of Figures 1–14. Where a figure matters I rely on its caption, its axis and legend text and the body text. Page numbers below are the printed ones, which match the PDF page indices.*

# Review: "Decodable Is Not Composable: Decoder-Trained Edits of Encoder Representations Write Instructions, Not States" (ICML 2027 submission, round 4)

## 1. Summary

The paper asks whether an edit of an encoder representation composes: applied k times, does it move a represented variable by k steps? The setting is frozen encoder–decoder models: BART-base and T5Gemma 2B–2B as the main backbones, T5Gemma 9B–9B and smaller sizes as checks, and Gemma 2 2B (decoder-only) as an exploratory check. These models reconstruct template sentences that contain one single-token cyclic attribute (weekday, month, hour, compass and others), plus number words and 240 WikiText sentences. Composition is scored by decoding after every step. The main claims are:

1. **Decoder-trained edits write instructions.** Editors trained so that the decoder outputs the target after one step (C1) take the step in every world and fail at the second (R2 = 0.00, n = 480 per backbone). The edited slot still reads as the source state. The same holds for:
   - LoReFT, full-rank linear and MLP editors;
   - an optimised constant vector;
   - unrolled CE (a step counter);
   - closure- or inverse-constrained target-free objectives, now swept over β ∈ {0.1, …, 1000};
   - a new **label-only state target**: a frozen linear probe's cross-entropy added to the CE.

   Closed-form operators fitted on clean encodings (RRR/S-RRR) and editors trained with the target encoding as an L2 target (C3-U4) compose. In the new **two-attribute** unit, state-writing month and weekday editors applied in alternation compose for 24 steps, while C1 fails at the third step.
2. **What composable edits preserve.** The slot code decomposes into harmonic planes, and the fundamental has the smallest one-step change.
   - Slot-only closed-form fits compose at rank N−1 and fail at N−2 (8 of 8 combinations, descriptive). Full-sequence fits need more rank.
   - A new **fit-versus-apply 2×2** (locked) attributes the extra rank to fitting the context, not to applying the map there (4 of 5 combinations).
   - When rank is short, the fit retains the fundamental least (locked, 5 of 5).
   - Freezing the fundamental breaks one-way but not alternating chains (Proposition 3 gives conditions).
3. **Diagnostics.** The step-1 disagreement D between a slot readout and the decoded output flags 33 of 33 decoder-trained cells of the tenth-round grid and none of 165 others. A new readout-swap unit shows that a linear probe and equal plane weights give the same separation, while a readout-free variant fails at its locked threshold. Running chains in latent space predicts decoded outcomes (0.931 / 0.959 agreement). The paper calls this a screen rather than a certificate.
4. **Protocol.** There were 11 preregistered rounds. Every locked prediction is listed (Tables 4, 5, 8, 9, 11, 12), with outcomes split into "as expected", "against expectation" and "no expectation".

The eleventh round adds:
- label-only targets (PC);
- a β sweep (TFβ);
- fit and apply (FA);
- two attributes in alternation (CONS);
- beam/sampling decoding (DS);
- readout swaps for D (DX);
- write location (WL);
- an optional decoded-and-re-encoded target (DR).

## 2. Strengths

- **S1. Clear, well-isolated phenomenon.** Same-form operators that differ only in how they were obtained (C1, C3, RRR-16) separate cleanly. The instruction-write signature is consistent:
  - writes are nearly constant across sources (median cosine 0.986);
  - writes are unrelated to the clean source-to-target change (median cosine 0.003);
  - a probe reads the edited slot as the source state.

  This holds across two backbones, many editor families, five further seeds and natural text.
- **S2. Responsive and well-designed new experiments.** Four of the round-3 requests were run as locked units:
  - the fit × apply 2×2 at r = N−1, with a slot-weighted fit (FA);
  - a β sweep over four orders of magnitude (TFβ);
  - a label-only probe-consistency loss (PC);
  - a second, different editor applied after the first (CONS).

  FA in particular removes the confound that round 3 raised (p. 6; Table 12, p. 43).
- **S3. Transparent about failures.** Results that went against expectation are reported, and the bookkeeping makes them countable:
  - "We had expected the unrolled editors to compose at β ≥ 1; they did not." (p. 5)
  - the DS dependence on decoding (p. 8);
  - the failed readout-free Dre test (p. 7);
  - "43 of the 101 decided tests went as expected, 9 against, and 49 had no recorded expectation" (p. 3; Table 4, p. 13).

  The design-flaw list (pp. 11–12) is unusually candid.
- **S4. Statistical reporting has improved substantially.** Clopper–Pearson intervals at the boundaries (Table 1, p. 4). Pooled values with n and intervals per row of Table 2 (p. 5). A bootstrap panel for every locked interior proportion of round 11 (Table 12, pp. 45–47).
- **S5. Correct theory used with care.** Proposition 1, Proposition 2 (reduced-rank regression keeps directions by one-step energy) and Proposition 3 (freeze signatures) are correct as far as I can check. They are used as conditions, not as established mechanisms. Remark 1 is explicitly marked an "unconfirmed explanation" (p. 40).
- **S6. Honest framing of the readout.** "This is a screen, not a certificate" (p. 7). The paper also states that the readout needs per-instance clean encodings, "which a developer testing an editor can compute and a deployed pipeline does not have" (p. 7).

## 3. Major comments

**M1. The step-1 check D is defeated by the new label-trained editors, but the abstract, introduction and Section 6 still say it flags every decoder-trained editor.**

- The PC editors contain C1's cross-entropy: "PC: C1's cross-entropy plus β … times the probe's" (p. 4). They are therefore trained through the decoder. They take the decoded step (R1 = 1.00 in every PC1/PC-U4 cell, Table 12, p. 42) and none composes.
- Yet D is not raised. "the step-1 readout agrees with the decoded state (D ≤ 0.02 at β = 10), so these are not instruction writes in the sense of Section 6" (p. 4–5). From the D column of Table 12 (p. 42), only 2 of the 18 PC1/PC-U4 cells have D ≥ 0.5 (T5Gemma, β = 0.1).
- Had these cells joined the 33 decoder-trained cells of the DX grid, D would flag 35 of 51 (69%). The locked H-dx-robust criterion ("at least 90% of the … decoder-trained cells", p. 28) would fail.
- The paper's own framing still reads as universal:
  - Abstract (p. 1): "flags every decoder-trained editor that takes the step, with each readout we tried".
  - Introduction (p. 2): "flags every decoder-trained editor that takes the decoded step (33 of 33 cells)".
  - Section 6 (p. 6): "In the locked tests of all rounds, every decoder-trained cell had D ≥ 0.5 and failed".

  The last sentence is false as written for the eleventh round's locked PC cells, unless "decoder-trained" silently excludes editors with an auxiliary term.
- The mechanism matters. An editor optimised against a linear readout of the slot can satisfy that readout off the state code: at most 0.30 of the PC write energy lies in the planes, with 0.57–0.99 on context tokens (WL panel, p. 44). Section 6 mentions the PC editors only under "D is not a certificate" (p. 6). In fact they show that D also has false negatives for instruction-like writes when the editor is trained against a probe of the same kind as the readout.
- **Fix:**
  - Define "decoder-trained" in Section 3 as "trained with the decoder objective and no term on the edited state". C3, C3-U4 and PC also back-propagate through the decoder (Section 3, p. 3: "trained through the frozen decoder: C1 … ; C3 adds …").
  - Restate the claim as "flags every editor trained with the decoder objective alone".
  - Add one sentence to the abstract, the introduction and Section 6: an editor trained against a probe of the slot passes D (D ≤ 0.02) without composing.
  - Report D (vote, probe, equal) for the 18 PC cells next to the 33/165 grid.

**M2. State supervision on the minus path: the Section 4 qualification is not carried into the claims, and the paper's own acceptance recommendation would miss these failures.**

- The new minus-path data for the five further C3-U4 seeds show that only 10 of 15 seed-cells compose: 5, 2 and 3 of 5 on BART weekday, BART month and T5Gemma month (p. 5; Table 12, p. 44).
  - The non-composing values are 0.775, 0.894 and 0.481 on BART month, and 0.188 and 0.075 on T5Gemma month.
  - These seeds were admitted and confirmed on the plus path only (p. 47).
  - For the original BART C3-U4 seeds (42–44) the minus path is not shown in the DS panel, so I cannot tell whether Table 1's "one-way R2N 1.00 (480)" covers it.
- The failures appear "at step 13 or later, after a full cycle; on BART-base the failures come late in the second cycle" (p. 47). The paper's own operational advice would therefore not catch them:
  - "whether it composes has to be checked by decoding chains over a full cycle, one-way and alternating, and longer than any horizon the editor was trained on" (p. 7);
  - "only chains over a full cycle … show composition" (p. 8).

  On month a full cycle is 12 steps, and the failures start at step 13 or later.
- Several statements also outrun the data (quoted in §8e). Unspecified "one-way" sometimes means the plus path only ("TF and RK use the one-way plus path as in the ninth round", p. 36), while Section 3 defines one-way as "plus or minus".
- **Fix:**
  - Label every one-way number with its path (Table 1, Table 2, Section 7 "Scale").
  - Report the minus path of the original C3-U4 seeds.
  - Change the recommendation to "at least two cycles (2N steps) on both one-way paths and alternating".
  - Report whether the latent readout predicted the minus-path failures (a natural test of the screen).
  - Qualify "Given the state target, unrolled editors compose" (p. 5) and the conclusion's "gave trained editors that compose" (p. 8).

**M3. The only learned downstream consumer partly contradicts "state writes compose", and it is in the appendix. Scope otherwise remains as in round 3.**

- In CONS a frozen two-headed reader reads both attributes after 24 alternating steps for RRR-16. For BART-base C3-U4, however, it "reads the weekday in only 0.30–0.62 of the worlds … whose decoded chains are all correct: a learned downstream component can be less tolerant of drift than the decoder" (p. 47). The T5Gemma S-RRR weekday read is 0.61 (Table 12, p. 43).
- The paper's stated motivation is pipelines that pass latents to components other than the decoder (p. 1, p. 8). That makes this the single most relevant result for practice. It is descriptive and absent from the main text, which says only that "state writes compose for 24 steps" (p. 1) and that state-writing editors "compose with each other" (abstract).
- The CONS design is also lighter than the single-attribute criterion:
  - plus steps only;
  - 24 steps in all, so 12 month steps (one cycle, not 2N) and 12 weekday steps;
  - given M2, a minus or mixed-direction variant is needed.
- The rest of round-3 M1 stands:
  - single-token attributes only, with no multi-token attribute;
  - copy-reconstruction only;
  - the motivating systems are not instantiated;
  - decode-and-re-encode "composes trivially" whenever decoding is possible (p. 42).

  The abstract now states the scope ("Studying single-token attributes … of sentences that frozen encoder–decoder models reconstruct", p. 1), which is the right minimum.
- **Fix:**
  - Move the reader result into Section 4 with one sentence and say plainly that decoder-correctness and consumer-correctness diverge.
  - Make the reader confirmatory in a future round.
  - Run CONS for 2N steps per attribute and with minus or mixed steps.
  - If possible, add one multi-token attribute.

**M4. Preregistration status of the eleventh round is weaker than Section 3 suggests.**

- "After seeing the latent pre-check, the lead asked for the dev chains of all label-target and target-free editors to be decoded before the lock … every one of the 25 label-target and target-free verdicts on the confirmation worlds equals its dev verdict" (p. 37). So the PC and TFβ outcomes were known on dev before locking.
- Expectations were not changed, which is to the authors' credit. But the confirmatory verdicts for these two units are replications of dev results, not prospective tests. Section 3 says only that predictions "were committed before any confirmation world was decoded" (p. 3).
- The optional DR unit "was trained after the lock, and its operational choices were written then" (p. 37). Yet the abstract says "All confirmatory tests were preregistered" (p. 1), and DR appears as a locked "failed" entry (Table 5, p. 20).
- The PC unit decision is counted as "no expectation" although "our expectations implied [it] would be positive" (p. 3). Counting it as "against" would be the conservative choice.
- **Fix:**
  - In Section 3, state that dev chains of PC and TFβ were decoded before the lock and that all 25 verdicts matched dev.
  - Mark DR as exploratory, or exclude it from "All confirmatory tests were preregistered".
  - Count the PC unit decision as "against expectation" in Table 4, or give both counts.

**M5. The target-free and label-only conclusions confound the objective with the optimisation path.**

- A state write such as RRR-16 or C3-U4 is a near-global minimiser of every objective tried:
  - it decodes the target (CE);
  - it satisfies closure and inversion (TFcyc, TFinv);
  - the probe reads the target (PC).

  The finding is therefore that training from the identity reaches instruction writes. It does not show that these objectives fail to specify state writes.
- The conclusion nonetheless says "the objective decides what is written: targets that encode the next state gave trained editors that compose, a probe's label and algebraic constraints did not" (p. 8). Nothing tests whether a state write is even stable under the target-free or label-only objectives.
- The TFβ sweep shows a dichotomy rather than a trade-off. Admitted editors are instruction writers; the others do not learn the step (R1 ≤ 0.55, p. 4). For non-learners the relative closure residual degenerates to ≈ N (11.99 on month, Table 12, p. 42), so it is uninformative about how well closure is satisfied.
- **Fix:**
  - Warm-start TFcyc, TFinv and PC editors from RRR-16 (or C3-U4) and report whether they stay state writes. Do the same with a β schedule that starts high.
  - Report absolute residuals next to relative ones.
  - Rephrase the second consequence in the conclusion as a statement about what training from the identity finds.

**M6. Clopper–Pearson intervals pool seeds as if worlds were independent.**

- The boundary intervals are computed "over all its records pooled (seeds × n, e.g. 3 × 160 = 480)" (Table 12 caption, p. 42). The same 160 worlds recur across seeds, so the 480 records are not independent.
- Examples:
  - 0/480 gives [0, 0.008] (Table 1, p. 4), whereas the 160 distinct worlds support only about [0, 0.023];
  - Table 2's C1 BART row, [0, 0.002] on 1,600 records (p. 5), corresponds to at most 320 distinct worlds.
- This is inconsistent with the world-cluster bootstrap used everywhere else ("worlds are resampled with all their records", p. 11).
- **Fix:** compute exact intervals with n = number of distinct worlds, or report both and state which is the unit of inference.

**M7. Residual auditability and presentation problems (round-3 M7 residuals and new ones).**

- **Placeholder in a required statement.** The AI Disclosure ends with "[v11: authors to confirm the wording.]" (p. 9).
- **Internal identifiers remain:**
  - "LEAD_ROUND8 1.2" (Table 5, p. 19);
  - "INTEGRATION_v10 section 8" (Table 9, CL35, p. 31);
  - "DEVIATIONS 11" (CL46, p. 32);
  - "AMEND-MENT_03" (Table 5, p. 17);
  - "round 7 B5" (CL38), "v9 P9a, P9d" (CL26), "v7 unit T" (THEORY row).
- **Machine output and unverifiable references:**
  - Python-style "True"/"False" verdicts throughout Table 5 (e.g., "v2 G2_0 True", p. 13);
  - about 94 references to plan line numbers ("v11 plan l. 108, 111") in Table 5 that a reader cannot open;
  - "the lead" appears as an unexplained actor in Tables 4, 5 and 9 and in Appendix B.
- **Inconsistencies in the claim table:**
  - CL16 and the THEORY row refer to "proposition 4" and "propositions 1-4" (pp. 29, 32), but the paper has Propositions 1–3 and Remark 1;
  - claim IDs are out of order (CL15 before CL13, p. 29);
  - CL7 says "13 of 13 earlier, 7 exploratory" (p. 29), while p. 5 says "13 of 13 … (6 of 6 in a locked test, 7 of 7 exploratory)".
- The records that would make the locks verifiable "will be released with the paper" (p. 62), so they remain unverifiable at review time.
- **Fix:**
  - Remove the placeholder.
  - Replace internal identifiers with round/unit names.
  - Render Table 5 verdicts in words.
  - Drop plan line numbers or supply the plans in an anonymised supplement.
  - Rename "proposition 4" to Remark 1.

## 4. Minor comments

1. p. 4, "(3 of 21 admitted; exploratory, decided on BART weekday only)": the parenthesis calls the same result both exploratory and decided. Separate the two.
2. p. 4, "The constraint holds in latent space (cell-median residuals 0.02–0.21)": add "for admitted editors". Non-admitted editors have residuals up to 11.99 (p. 42).
3. p. 4, "at most 0.01 of its energy lies in the slot's harmonic planes": say where the energy goes. For admitted BART TFcyc editors it mostly lies in the slot outside the planes (0.84–0.85). For T5Gemma TFcyc it lies on context tokens (0.83–1.00). TFinv varies with β and backbone (WL panel, pp. 44–45). Round-3 M3 asked exactly this.
4. p. 7: the 6,601 / 2,656 over-estimate counts come from a post-hoc analysis of fifth- and sixth-round state-supervised cells (p. 48). The agreement figures in the same paragraph use the tenth-round population (288 / 207 cells, p. 61). Name the population.
5. p. 7: give the success precision of the locked readout (0.89–0.96 across the five populations of Table 15, p. 57) as its false-acceptance rate next to D's 92/157. Round-3 M5 asked for this.
6. p. 6, "the smallest D over the 66 decoder-trained cells is 1.00 [0.98, 1.00]": state what the interval is for, a minimum over cells or a pooled value, and its n.
7. DS (Table 12, p. 44): the plan references sampling results to "the recovery rate of clean encodings under the same strategy" (p. 28), but that rate is not reported. Without it, RRR-16 at 0.85 / 0.84 under sampling on T5Gemma cannot be interpreted.
8. FA (p. 41): the slot-only fit applied to every token (FA-sa) fails on hour on both backbones. Application does matter for slot fits. A clause in Section 5 would prevent over-reading "not lost by applying the map there".
9. FA: say whether hour and compass8 reuse the fifth round's worlds, as RK did (p. 36). If so, FA on those combinations is not on fresh confirmation worlds.
10. Abstract: "move the slot along its harmonic state code". Number words have no cycle, and "Without a harmonic code, D uses the nearest clean state" (p. 60). Write "along its state code (harmonic for the cyclic attributes)".
11. Figure 3 (p. 7) duplicates Figure 6(b), and Figure 4 (p. 7) duplicates Figure 7(b) (p. 51). Keep one copy of each.
12. p. 49, "1.00 on templates, 1.00 on natural text": give n. This is a residual of round-3 M6.
13. Table 9, CL17 (p. 29) still says on natural text "the freeze signatures and latent prediction all hold". Under the original threshold the T5Gemma freeze condition failed (0.31, p. 34). The main text (p. 8) is now correct; align the claim text.
14. Table 9, CL46 (p. 32): "does not replace the clean encoding". On T5Gemma, DR's minus path is "within the spread of C3-U4's own minus-path seeds" (p. 47), so the evidence there does not distinguish DR from C3-U4.
15. Table 4 caption (p. 13): "the lead's expectation". Say "the authors' expectation".
16. Related work: probe-guided counterfactual interventions are directly relevant to the PC result. Examples are AlterRep-style interventions, gradient-based counterfactual embeddings and amnesic probing. These methods are known to produce edits that satisfy a probe while being off-manifold.
17. Table 12 (pp. 42–44): the CP column lists generic intervals ("0: [0, 0.008], 1: [0.992, 1]") without saying which entries they belong to. Attach them to entries.

## 5. The three issues most likely to cause rejection

1. **Limited scope and practical significance (M3).** The work covers single-token attributes in copy-reconstruction. The only learned downstream consumer (descriptive) already shows decoder-correct state writes being misread. The motivating undecodable pipelines are not studied, and decode-and-re-encode solves the decodable case trivially.
2. **Headline diagnostic over-claimed (M1).** The abstract's "flags every decoder-trained editor that takes the step" is contradicted by the paper's own PC editors (D ≤ 0.02, no composition). An editor trained against a probe passes the check. A reviewer who notices this will discount the diagnostic contribution.
3. **Mechanism versus optimisation, and incomplete path coverage (M5, M2).** The central dichotomy ("the objective decides what is written") is not separated from optimisation from the identity. "State writes compose" holds on the plus path but only for 10 of 15 further seed-cells on the minus path, a fact that is absent from the abstract, introduction and conclusion.

## 6. Missing baselines or comparisons

- **Warm-started target-free and label-only editors:** initialise TFcyc, TFinv and PC at RRR-16 or C3-U4 (M5). This is the decisive control for "objective versus optimisation".
- **A label-only target with a manifold term:** PC plus a distance to the nearest clean slot code, or a non-linear or ensemble probe, or probes on several tokens. This tests whether the PC failure is specific to linear-probe gaming.
- **Latent-readout prediction of the C3-U4 minus-path failures** (M2). If the screen misses them, say so.
- **CONS for 2N steps per attribute and with minus or mixed steps.** Make the downstream reader confirmatory and add a second learned consumer, such as a retrieval or classification head on token states rather than mean-pooled states.
- **A multi-token attribute** (dates, multi-token numbers), requested in rounds 2 and 3 and still absent.
- **Feature-dictionary (SAE) steering** on clean encodings, as a further closed-form-like baseline that is common in the steering literature.
- **For DS sampling:** the clean-encoding recovery rate under the same strategy (Minor 7).

## 7. Possibly overstated claims

| # | Verbatim quote | Location | What the evidence supports |
|---|---|---|---|
| 1 | "flags every decoder-trained editor that takes the step, with each readout we tried" | Abstract, p. 1 | It flags every editor trained with the decoder objective alone (33 of 33 in one grid). PC editors (CE plus a probe term) take the step with D ≤ 0.02 and do not compose (pp. 4–5, Table 12). |
| 2 | "In the locked tests of all rounds, every decoder-trained cell had D ≥ 0.5 and failed" | p. 6 | False for the round-11 PC cells unless they are excluded by definition. 16 of 18 have D < 0.5 (Table 12, p. 42). |
| 3 | "Given the state target, unrolled editors compose" | p. 5 | They compose on the plus path. On the minus path 10 of 15 further seed-cells compose, and LoReFT-C3U4 fails on T5Gemma month. |
| 4 | "targets that encode the next state gave trained editors that compose, a probe's label and algebraic constraints did not" | Conclusion, p. 8 | Training from the identity with these targets found composing editors on the plus path. Whether the other objectives admit or retain state writes was not tested (M5). |
| 5 | "whether it composes has to be checked by decoding chains over a full cycle" (also p. 8: "only chains over a full cycle … show composition") | p. 7 | The paper's own minus-path failures begin at step 13 or later, after a full cycle (p. 47). At least 2N steps on both paths are needed. |
| 6 | "whereas state writes compose for 24 steps" | Introduction, p. 1 | Plus steps only, 12 per attribute. A learned reader misreads BART C3-U4's weekday in 38–70% of worlds after these 24 steps (p. 47). |
| 7 | "two such editors, for two attributes of one sentence, compose with each other" | Abstract, p. 1 | Same as 6. They compose by decoding on the plus path. |
| 8 | "No weight of the constraint changes this" | p. 4 | No weight in the grid {0.1, 1, 10, 100, 1000}, on month, three seeds, for TFcyc and TFinv (not TFcycU), trained from the identity. |
| 9 | "The main trained-editor results rest on eight seeds in 3 combinations" | p. 8 | On the plus path. On the minus path the five further C3-U4 seeds compose for 5, 2 and 3 of 5. |
| 10 | "All confirmatory tests were preregistered in 11 sequential rounds" | Abstract, p. 1 | DR's operational choices were written after the lock (p. 37). PC and TFβ dev outcomes were decoded before the lock (p. 37). |
| 11 | "On natural sentences … the freeze signatures and latent prediction all hold." | Table 9, CL17, p. 29 | The freeze test fails on T5Gemma natural text under its original threshold (0.31, p. 34). |
| 12 | "Third, no constant steering vector writes states" | p. 8 | Proven only for exact state writes on a cycle (p. 4: "No constant vector can write states exactly"). Add "exactly". |

## 8. Required checks

### a(i) Statements or table entries that read as if binding edits compose

- **Main text:** clean.
  - "binding edits, which must look content up elsewhere in the sentence, did not compose (Section 7)" (p. 2).
  - "Edits that must look content up elsewhere in the sentence did not compose" (p. 8).
- **Entries that can still be misread:**
  - Table 1 (p. 4): "Binding (bind3), two-layer editor, R30 (8 seeds) 0.74 [0.72, 0.75] … decided H-slow-decay". A reader may take 0.74 at 30 steps as partial success. The R100 row (0.01) sits next to it, which helps.
  - Table 7 (p. 21): "H-closure v6 A two-layer attention editor learns the two-hop pointer and composes past its horizon (v6 K2; not replicated in v7)". It is listed among hypotheses that "won a locked decision".
  - Table 5 (p. 16): "v6 K/K2 (not replicated in v7) H-closure decided, as expected". It is also counted in Table 4 as a v6 "as expected" entry.
  - p. 8 and p. 49: "survives 30 steps on 5 of eight seeds". The phrasing is positive, though the next clause states the decay.
- **Recommendation:** mark K2 as "superseded by v7 K5/K7" in Tables 5 and 7, and drop the R30 row from Table 1.

### a(ii) Statements that the latent predictor's over-estimation can be corrected or fixed

- **No such statement.**
  - p. 48: adding margin and off-manifold checks "does not help … the checked predictor reduces to the slot readout"; the latent repairs "are diagnostics that use the gold state; they do not yield a better predictor".
  - Table 7 (p. 21): "H-nofix … does not fix the predictor".
- **Naming residue only:**
  - Table 3 (p. 11): "v7 … predictor fix (U)";
  - Table 10 (p. 33): "families of cells for the predictor fix";
  - Table 7: "H-inspan" is listed as a hypothesis that won, with "its replication was unstable".

  Rename the unit "predictor-fix attempt".

### a(iii) Places where Remark 1 (one-cycle cancellation) is treated as established

- **None in the text.**
  - p. 40: "Under its assumptions the cancellation is an identity, not a result … The remark therefore remains an unconfirmed explanation."
  - p. 8: "the first-order account of Remark 1 failed its locked tests".
  - p. 48: "so we keep it as an unconfirmed explanation".
- **Inconsistency:** Table 9 CL16 (p. 29) calls it "proposition 4" ("proposition 4 stays an unconfirmed explanation"), and the THEORY row (p. 32) speaks of "propositions 1-4". Rename to Remark 1.

### a(iv) Consistency of the abstract, introduction and conclusion with the body

Mostly consistent. The counts check out against the tables:
- 33/33 and 165 (p. 2 vs. Table 12, p. 44);
- 92 of 157 (p. 2 vs. p. 6);
- 17 removed or demoted, and the five not met (pp. 3, 8, 33);
- 9B–9B "four of six … under the original thresholds" (p. 8);
- the v11 counts 24 / 7 / 12 (p. 3), which reconcile with Table 5 (24 decided as expected; 4 decided against plus 3 mixed with an expectation; 8 decided without one plus 4 mixed without one).

Inconsistencies:
1. **The D claim** (abstract p. 1, intro p. 2) versus the PC results (pp. 4–5) and Section 6's own caveat (p. 6): see M1.
2. **"Trained through the decoder."** In the abstract it means CE-only editors. Section 3 (p. 3) applies "trained through the frozen decoder" to C1 and C3, and PC also includes C1's cross-entropy. The abstract's "editors trained through the decoder pass the one-step test yet write an instruction" is false for C3-U4 under Section 3's wording.
3. **State-supervised composition** (intro p. 1, Fig. 1 caption p. 2, conclusion p. 8) versus the minus-path qualification (p. 5): see §8e.
4. **The CONS learned reader** (p. 47) is not reflected in the abstract's "compose with each other" (M3).
5. **"All confirmatory tests were preregistered"** (abstract) versus DR's post-lock operational choices (p. 37).
6. **"Harmonic state code"** (abstract) does not cover number words (p. 60).

### b) ICML 2027 first stage: would the paper be screened out?

**No.** I see no rule violation that warrants desk rejection, and the paper is not one that "would clearly not be accepted".

- **Format.** ICML submission template:
  - running header "Preliminary work. Under review by the International Conference on Machine Learning (ICML). Do not distribute." (p. 1);
  - margin line numbers;
  - Times-family fonts (NimbusRomNo9L in the font table);
  - two columns on pp. 1–10, as confirmed by the text x-positions (left column near x ≈ 40–60 pt, right column near x ≈ 300 pt);
  - the appendices (pp. 11–62) are single-column, which the ICML template allows for appendices.
- **Length.** The main text runs from p. 1 to the end of the Conclusion on p. 8: exactly 8 pages. The Impact Statement and AI Disclosure Statement (p. 9), the references (pp. 9–10) and the appendices (pp. 11–62) follow, and none of them counts.
- **Anonymity.**
  - Author block "Anonymous Authors", affiliation "Anonymous Institution"; the PDF metadata Author field is "Anonymous Authors".
  - No URLs, acknowledgements, grant numbers or identifying self-citations. The git hashes and file names that round 3 flagged are gone from Tables 3 and 6.
  - Low residual risks: internal file and role names ("LEAD_ROUND8", "INTEGRATION_v10", "DEVIATIONS 11", "the lead"), exact git-history dates (Table 6, p. 21), and the compute description (B300, Slurm). None identifies the authors. Naming Anthropic's Claude as a tool is not an anonymity issue.
- **Statements.** Both are present on p. 9: "Impact Statement" and "AI Disclosure Statement". The AI Disclosure still carries the bracketed placeholder "[v11: authors to confirm the wording.]". This is not a desk-reject reason, but an area chair will notice it, and it must be removed.
- **Other.** The PDF metadata Subject reads "Proceedings of the International Conference on Machine Learning 2027", which is harmless. The 52-page appendix is allowed, but reviewers are not obliged to read it, so main-text self-sufficiency matters (see §8f).

### c) Status of the round-3 major comments

**M1 (practical significance and scope): partly resolved.**
- The abstract now states the scope: "Studying single-token attributes (weekdays, months, number words) of sentences that frozen encoder–decoder models reconstruct from their encoder states" (p. 1).
- One requested experiment was added, a second, different editor after the first: "a month editor and a weekday editor, each fitted or trained alone, are applied in turn for 24 steps … Editors that write states compose with each other" (p. 5).
- A learned downstream component was added only descriptively and only in the appendix, and it partly goes against the claim: "reads the weekday in only 0.30–0.62 of the worlds for BART-base C3-U4 … a learned downstream component can be less tolerant of drift than the decoder" (p. 47).
- Still missing:
  - no multi-token attribute;
  - the motivating systems are not instantiated ("Our results do not transfer to them directly", p. 8);
  - "decoding and re-encoding after every step composes trivially" (p. 42).

**M2 (fit versus apply confound): resolved.**
- "The extra rank is spent on fitting the context, not lost by applying the map there (locked; 4 of 5 combinations): at rank N−1 the full-sequence fit, applied to the slot alone, still fails (one-way R2N ≤ 0.10), while the same fit with the slot weighted as much as the context composes in all 5 (R2N = 1.00; descriptive)" (p. 6).
- Table 12 (p. 43) gives all four FA cells and FA-w. T5Gemma month is honestly reported as mixed (p. 6). The causal "because" (p. 2) is now backed by a locked test.
- Remaining nuance (Minor 8): a slot-fitted map applied to all tokens fails on hour, so application matters for slot fits.

**M3 (target-free objectives a single operating point): largely resolved.**
- β sweep: "No weight of the constraint changes this: over β ∈ {10⁻¹, …, 10³} on month (locked, both objectives and backbones), every admitted editor takes the decoded step and fails at the second" (p. 4).
- Label-only target: "Given only the target state's label, through a linear probe on the slot that is frozen during training … no editor composes … (locked)" (p. 4).
- Write location: "at most 0.01 of its energy lies in the slot's harmonic planes, against 0.86–0.97 for RRR-16 and C3-U4 (descriptive)" (p. 4).
- The universal "The state target is needed" has become "Every editor that composed was given clean encodings of the states … a probe's label and constraints without a target were not enough" (p. 5).
- Residuals:
  - the sweep shows a dichotomy rather than a trade-off curve, and the relative residual degenerates for non-learners (11.99, p. 42);
  - the main text does not say whether the off-plane write sits in the slot or the context (Minor 3);
  - the optimisation-path confound (my M5).

**M4 (summary counts and "decided"): resolved, with small residuals.**
- 9B: "four of six locked tests hold on weekday and month under the original thresholds, five of six after the removal of one condition" (p. 8).
- Natural text: "Under its original threshold the freeze test holds on BART-base and fails on T5Gemma" (p. 8).
- "Decided" is split into "as expected / against / no expectation" (Table 4, p. 13), and Table 5 has an "expected (source)" column (pp. 13–20).
- Confirmation rates on that basis: "Counting only confirmed entries and decided entries that went as expected, the share is 0.52; leaving out the decided entries without an expectation, it is 0.62" (p. 28).
- CV on T5Gemma is now "H-const-weak / failed / expected H-const-instr" (p. 18).
- Residuals: CL17 (p. 29) still says the freeze signatures "all hold" on natural text, and the PC unit decision is counted as "no expectation" (my M4).

**M5 (latent readout presented as an acceptance check): largely resolved.**
- "This is a screen, not a certificate" (p. 7).
- "The readout also needs the clean encodings of every candidate state of the same world, which a developer testing an editor can compute and a deployed pipeline does not have" (p. 7).
- "the errors are mostly over-estimates: 6,601 … against 2,656 … and 482 against 27 on T5Gemma's unseen templates" (p. 7).
- Conclusion: "the latent readout can screen editors for it during development, when the clean encodings of the candidate states can be computed" (p. 8).
- Missing: the readout's false-acceptance rate or success precision is not stated in the main text next to D's 92/157 (Minor 5; 0.89–0.96 in Table 15, p. 57).

**M6 (statistical reporting): resolved, but with a new issue.**
- Table 1 now uses "† Clopper–Pearson, the value being 0 or 1" (p. 4).
- The "at most 0.00 / at least 1.00" phrasings are gone from the main text. For example, p. 41 now reads "minus-path R1 = 1.00 in every cell".
- Table 2 gives a pooled value, interval and n per row (p. 5).
- Residuals: "1.00 on templates, 1.00 on natural text" without n (p. 49). New: the exact intervals pool seeds as independent records (my M6).

**M7 (appendix auditability, identifiers, adaptive programme): partly resolved.**
- Resolved:
  - Table 8 is now "rendered in English (symbols in Table 10)" (p. 22), with a glossary (p. 33);
  - hashes and file names are gone from Table 6 ("amendment 1 (2026-11-22)", p. 21);
  - the adaptive nature is stated in the main text: "Each round was planned after the previous round's report. Preregistration therefore protects each round's tests from thresholds chosen after the fact, but not the choice of what to test next or what to report in the main text" (p. 3).
- Not resolved:
  - internal identifiers remain ("LEAD_ROUND8 1.2", p. 19; "INTEGRATION_v10 section 8", p. 31; "DEVIATIONS 11", p. 32; "AMEND-MENT_03", p. 17);
  - Python booleans remain in Table 5;
  - plan line numbers remain;
  - the records are still promised for later: "These records will be released with the paper" (p. 62);
  - no anonymised supplementary archive with external timestamps.

**M8 (circular or broad framing): resolved.**
- Abstract: "flags every decoder-trained editor that takes the step" (p. 1).
- Introduction: "none of the 165 closed-form and state-supervised cells" (p. 2), replacing the circular "no editor that writes states".
- "The editor's form does not change what the one-step objective writes" (p. 4), and "under state supervision the form can matter: LoReFT composes in three of four combinations but not on T5Gemma month" (p. 5).
- The universal "state target is needed" has been replaced (see M3).
- The new PC results re-open the first statement in a different way (my M1).

### d) The eleventh round: design, reporting and results against expectation

**PC (label-only state target), locked.**
- **Design:** sound as a first test.
  - three combinations, two branches, three β values, three seeds;
  - a frozen fitting probe and a separate evaluation probe;
  - a descriptive probe-only branch.
- **Limits:**
  1. A single linear probe class is used both to train and to evaluate (Pfit and Peval). "a second probe … reads the target state (1.00 in every cell)" (p. 4) therefore shows probe fooling, not state writing.
  2. There is no manifold term and no warm start (M5).
  3. Dev chains were decoded before the lock (M4).
- **Reporting:** honest and visible.
  - "We had expected the unrolled editors to compose at β ≥ 1; they did not" (p. 5).
  - Section 3 notes that the unit decision was implied positive (p. 3).
  - The design flaw is listed (p. 12).
- **Not visible:** the consequence for D (M1).

**CONS (two editors in alternation), locked.**
- **Design:**
  - a gate on single-attribute composition;
  - a fresh two-attribute template with exact reconstruction on both backbones;
  - n = 160;
  - expectations per family, all met (8 of 8, p. 5).
- **Weaknesses:** plus steps only, and only 12 steps per attribute (M3).
- **Reporting:** the descriptive learned reader, the most motivation-relevant result, is relegated to p. 47. It went against the narrative even though no expectation was recorded, and it should be in Section 4.

**FA (fit versus apply), locked.**
- **Design:** the cleanest unit of the round.
  - the requested 2×2 at r = N−1;
  - a slot-weighted fit;
  - a unit rule over five combinations.
- **Reporting:** H-fit holds in 4 of 5, as expected, and T5Gemma month is reported as mixed in the main text (p. 6).
- **Open questions:** whether the worlds of hour and compass8 are fresh (Minor 9), and the FA-sa caveat (Minor 8).

**TFβ (target-free weight), locked.**
- **Design:** adequate grid over five orders of magnitude, both objectives, both backbones.
- **Limits:**
  - month only;
  - TFcycU is not swept;
  - non-admitted editors are excluded from the verdict, which is harmless because they do not take the step;
  - the relative residual degenerates for them;
  - there is no warm start;
  - dev outcomes were known before the lock (M4).
- **Reporting:** as expected, and reported accurately.

**DS (decoding strategy), locked: beam 4; sampling exploratory.**
- **Reporting:** the verdict went against expectation because one cell moved from 0.906 to 0.887 (3 of 160 worlds). This is reported in the main text (p. 8) and the missing tolerance is listed as a design flaw (p. 12). Honest.
- **Visibility gaps:**
  - p. 8 says "the locked test records a dependence on the decoding strategy" but does not say this was against the stated expectation (H-ds-same);
  - the substantive by-product, the minus-path behaviour of C3-U4, is labelled descriptive;
  - the clean-recovery reference for sampling is missing (Minor 7).

**DX (readout of D), locked.**
- **Design:** sound. However, the grid is the tenth round's 198 cells and excludes the PC editors that matter most (M1).
- **Reporting:** Dre's failure is reported visibly: "so that test failed (AUROC 0.97), although the median ratios … do not overlap (0.50–0.73 against 1.19–3.62; post hoc)" (p. 7). The rescue is correctly labelled post hoc, and the uncalibrated threshold is listed as a design flaw (p. 12).
- **Abstract:** "with each readout we tried" is technically about readouts, not the readout-free Dre, but it reads as if every variant worked. Mention the Dre failure in the introduction.

**WL (write location), descriptive.** Useful and well-defined (p. 61). The main text uses only the in-plane share (Minor 3).

**DR (decoded and re-encoded target), optional.**
- **Design:** trained after the lock, with operational choices written after the lock (p. 37). It is therefore not confirmatory, though it appears as "failed" and "not evaluable" in Table 5.
- **Reporting:** both verdicts went against expectation. The main text mentions this only as "its optional unit added 2 more against" (p. 3). Details are on p. 47.
- The result bears directly on the conclusion's "pipelines that cannot supply such targets at inference time can still use them in training" (p. 8) and deserves one sentence in Section 4. On T5Gemma DR is indistinguishable from C3-U4's own minus-path spread (p. 47), so "failed" overstates what this optional unit shows.

**Overall.** Results against expectation are reported honestly, and most are visible in the main text: PC, DS and DX. Two are not visible enough: DR (only a count in Section 3), and the CONS reader together with the C3-U4 minus path (descriptive, with consequences not carried into the claims).

### e) C3-U4 on the minus path: compatible with the abstract, introduction and conclusion?

**The qualification (Section 4, p. 5):** "On the minus path, first run in the eleventh round, 5, 2 and 3 of those 5 seeds compose on BART weekday, BART month and T5Gemma month; the others fail only after 13 to 23 steps, far past the training horizon (descriptive)."

**Abstract:** compatible in letter, because it does not name C3-U4 or claim composition per seed or per path. It is incomplete in spirit. Its contrast "editors trained through the decoder … chains break within a few steps past the training horizon" versus "Composable edits instead move the slot along its harmonic state code" suggests a clean dichotomy. But some state-supervised editors also break past their horizon, only later.

**Sentences that conflict or are in tension:**
1. Figure 1 caption (p. 2): "the state-writing edit (bottom; the closed-form RRR-16 or the unrolled, state-supervised C3-U4) moves the slot and composes." Panel (b) shows only the plus path of BART month, the combination where only 2 of the 5 further seeds compose on the minus path.
2. Introduction (p. 1): "whereas state writes compose for 24 steps." This rests on plus-only CONS chains.
3. Section 4 (p. 5), the sentence just before the qualification: "Given the state target, unrolled editors compose".
4. Section 6 (p. 7): "whether it composes has to be checked by decoding chains over a full cycle". Conclusion (p. 8): "only chains over a full cycle, one-way and alternating and longer than any training horizon, show composition." Both conflict with "Where a minus chain fails, it first drops below 90% at step 13 or later, after a full cycle" (p. 47).
5. Section 7 (p. 8): "The main trained-editor results rest on eight seeds in 3 combinations". This holds only on the plus path.
6. Conclusion (p. 8): "targets that encode the next state gave trained editors that compose".
7. Section 7, Scale (p. 8): "composition of C3-U4 (1.00)" at 9B–9B. The path is unstated.

**A wording issue in the qualification itself.** "fail only after 13 to 23 steps" uses "fail" for the first drop below 90%. Under Section 3's definition (a cell fails if R2N ≤ 20%), the BART month seeds at 0.775, 0.894 and 0.481 neither compose nor fail. Give the per-seed values.

**Recommendation:**
- Add to the abstract or introduction: "with the state target, unrolled editors compose on the plus path for every seed and on the minus path for 10 of 15 further seed-cells".
- Fix the full-cycle advice to 2N steps.
- Label paths throughout.

### f) Length: what to move from the main text to the appendix first (ranked)

1. **Figure 3 (p. 7).** It is identical in content to Figure 6(b) ("as Figure 3"). Removing it frees about a third of a column at no cost.
2. **Table 2 (p. 5), the secondary rows.** Move CV at C1's setting, full-rank, MLP, TFcycU and ORD-C1 to the appendix. Keep C1, CV-best, LoReFT-C1, TFcyc and TFinv, or keep only a one-line summary in the text.
3. **Table 1 (p. 4), the reference and secondary rows.** Move the naive step-1 row, both binding rows, unseen templates, the natural-text C1 row and decode–re-encode. Keep about eight headline rows.
4. **Section 7 "Binding", "A decoder-only model" and "Scale" (p. 8).** Compress them into three sentences with pointers to Appendix D.
5. **Section 3 "Protocol" counts (p. 3).** The 224 / 17 / 9-5-3 numbers, 43 / 9 / 49 and the v11 24 / 7 / 12 can become one sentence plus Table 4. Keep the sentence on what preregistration does and does not protect.
6. **Section 5, the FF-r repair sentences (p. 6),** which concern cells selected after an exploratory run, and the "What the account claims" scrambled-order paragraph.
7. **Section 4, the constant-vector algebra sentence and the exploratory "3 of 21 admitted" horizons clause (p. 4).**
8. **Section 6, the secondary numbers of the latent prediction (p. 7):** natural-text agreement and the dev-chain baseline range.
9. **Figure 4 (p. 7),** which duplicates Figure 7(b). Move it last, because it is the headline D figure.

Use the space freed to add three things to the main text: the PC-versus-D caveat (M1), the minus-path and 2N advice (M2), and the CONS reader result (M3).

## 9. Score

**Score: 6 / 10** (weak accept, marginally above the threshold). **Confidence: 4 / 5.**

Since round 3, M2, M4, M6 and M8 are resolved, M3 and M5 are largely resolved, and M1 and M7 are partly resolved. The new locked experiments, especially FA, PC and the β sweep, strengthen the empirical core considerably, and the reporting of failed expectations is exemplary.

The score is held down by three things:
- the narrow scope, with no learned consumer in the main results;
- a headline overclaim newly exposed by the authors' own PC data: D does not flag probe-trained instruction-like editors;
- the missing separation between objective and optimisation path, together with the incomplete plus/minus coverage of the state-supervised claim.

If the abstract, introduction and Section 6 statements about D are not corrected as in M1, my score would be 5. If M1, M2 and M5 (a warm-start control) are addressed and the CONS reader is brought into the main text, I would consider 7.

### 数学核对原文（照录）

# Referee report: Appendix C (Theory), `local_review/round4/math/C_theory.tex`

## Summary

Within the idealized model (noiseless harmonic codes, cyclic successor, exact affine operators, a readout that projects onto the planes in $K$), Lemma 1 and Propositions 1–3 are correct as written, and their proofs are complete up to small gaps in wording. I found no false main statement. Every claim I could test numerically held: about 100 gap ranks of reduced-rank regression, 3000 random readout configurations, and the closed-form special cases.

The problems are in the parentheticals and the connecting narrative.

1. **A false parenthetical.** Line 122 says a frozen plane gives $\varepsilon_k=2$. This is false whenever $N/\gcd(k,N)$ is odd. For example, $N=7,k=1$ gives $\varepsilon=2\cos(\pi/14)\approx1.950$, and $N=12,k=4$ gives $\sqrt3$.
2. **Off-manifold action is partly determined.** Lines 76–77 and 190–191 say the fit does not determine the off-manifold action of the Proposition 2 minimizers. That is only partly true. Because $r<\dim S$, the rank constraint forces $\operatorname{range}\Delta=U\subseteq S$. So every minimizer preserves the component orthogonal to $S$ exactly. It can neither create nor contract an off-manifold error. Only the leakage $S^\perp\to U$ is free. Two things follow:
   - Remark 1's errors $B_\pm$ cannot come from Proposition 2 minimizers.
   - The observation in lines 202–203 that "fitted operators contract the off-manifold part" cannot hold for them either.
   - Separately, the free leakage block changes chains on held-out worlds. Proposition 2 covers only the training offsets.
3. **The drift in Remark 1 does not reach the Proposition 3 readout.** That readout scores only $P_k$, $k\in K$, so it is blind to the off-manifold drift Remark 1 analyses. The appendix never states what observable the drift affects.
4. **Smaller narrative overstatements** (sharpness list, "whatever share", "exactly when" under ties) are detailed below.

---

## Setting and definitions (lines 4–19)

- The construction is consistent. $\Omega$ is well defined on $S$, and $\tilde c(x+1)=\Omega\tilde c(x)$ holds: rotation from $u_k$ toward $v_k$ maps $(\cos\theta_kx,\sin\theta_kx)$ to the angle $\theta_k(x+1)$, and negation handles Nyquist. $\delta_k$ is well defined on $\mathbb Z_N$ because $\sin^2(\pi k(m+N)/N)=\sin^2(\pi km/N)$. Requiring the planes to exist for every $k$ (line 8) is what makes $P_k$ and Lemma 1(c) meaningful for $k\notin K$.
- **Hidden modelling assumptions.** These should be stated in the main text, since every result depends on them:
  - The successor is cyclic: $x=N-1\mapsto 0$, and the training pairs in Proposition 2 include that wrap-around pair.
  - All worlds share the phase origin of $x$, not only $u_k,v_k,a_k$.
  - The encoder of the first state is exact. The chain starts at $c(x_0)$.

  If the scale were ordinal (no wrap-around pair), $\sum_x\tilde c(x)=0$ would no longer hold over the training set. Proposition 1's averaging step and the cross-term cancellation in Proposition 2 (line 80) would both fail.
- $K$ may make the code non-injective (e.g. $K=\{3\}$, $N=9$). Lemma 1 and Proposition 1 do not need injectivity, and they remain correct. Proposition 3 assumes injectivity explicitly.

## Lemma 1 (lines 21–36)

**Statement:** correct.

**Proof:** complete and correct.
- (a) Rows of different $F_k$ are orthogonal because $k\pm l\not\equiv0\pmod N$ for $1\le k\ne l\le\lfloor N/2\rfloor$. The Nyquist sine row is identically zero, which is why it is omitted. $\hat Q$ has full column rank because $a_k>0$ on $K$. $F$ has full row rank. Hence $\operatorname{col}\tilde C=\operatorname{col}\hat Q=S$. The dimension count on line 31 is right.
- (b) $\mathrm{Rot}(\theta)-I=2\sin(\theta/2)\,\mathrm{Rot}(\theta/2+\pi/2)$, which is invertible for $0<\theta_k<\pi$, that is, $k<N/2$. The Nyquist factor is $-2$.
- (c) $2a^2(1-\cos\theta(x-y))=4a^2\sin^2(\pi k(x-y)/N)$. The Nyquist identity uses $(-1)^{x+y}=(-1)^{x-y}$, which is valid on $\mathbb Z_N$ because $N$ is even there.

**Minor:**
- (b) means invertibility as a map $S\to S$. It might help to say so, since line 18 reads $P_S$-maps as maps on $\mathbb R^n$.
- In (c), the $\mu$-projection cancels in $P_k(c(x)-c(y))$. That is why the identity holds for any $\mu$, including a $\mu$ with a component in $S$.

Numerically verified on 16 codes ($N=3,\dots,12$, with and without missing harmonics; check 1).

## Proposition 1 (lines 38–45)

**Statement:** correct.

**Proof:** complete.
- Averaging gives $\Delta\mu+b=0$, since $\frac1N\sum_x(c(x+1)-c(x))=0$.
- Therefore $\Delta|_S=(\Omega-I)|_S$, whose image is all of $S$, so $\operatorname{rank}\Delta\ge\dim S$.
- Attainment: $T(c(x))=c(x)+(\Omega-I)\tilde c(x)=\mu+\Omega\tilde c(x)$. This uses $P_S\tilde c(x)=\tilde c(x)$, which holds even if $\mu$ has a component in $S$ (the bias $b^\star=-\Delta^\star\mu$ cancels it).

**Hidden assumptions:**
- $T$ is affine. This is part of the statement.
- The equalities hold for all $N$ states, including the wrap-around.

**Narrative (lines 47–52).**
- "first becomes exact at rank $\dim S$ in all 9 codes" is implied by the proposition. It is only an implementation check, and the text says so.
- The lower-rank composition claim (lines 49–51) is correct under its hypotheses. It combines Proposition 2(b) (a gap, exactly one plane $j$ dropped, with $r=\dim S-d_j$) with Proposition 3(d), applied uniformly in $t$. The claim is non-vacuous: with equal amplitudes and $N\ge9$, the rank-$(N-3)$ RRR operator composes perfectly under nearest-state readout. Check 4 confirms this for $N=9,10,12$ from every start over $3N$ steps. It fails for $N=8$ (168/192 correct).
- Two qualifications are missing:
  - "nearest-state readout" means equal $\lambda_k$ and distance after projection onto $S$.
  - The statement holds only on the training worlds' affine subspaces $\mu_w+S$ (see Proposition 2, point 4).

## Proposition 2 (lines 54–110)

**Statement (a)–(c):** correct as written. I checked the proof step by step.

- **(i)** For fixed $\Delta$, the optimal $b$ is unique and equals $-\Delta\bar\mu$. The objective splits as $W\|Y-\Delta\tilde C\|_F^2+N\sum_w\|\Delta(\mu_w-\bar\mu)\|^2$. The cross term vanishes both because $\sum_x(\cdot)=0$ and because $\sum_w(\mu_w-\bar\mu)=0$; either suffices. The $\Delta P_S$ argument is correct, and so is the "iff" characterization: the total equals the first-term minimum plus 0 exactly when both terms are at their minima.
- **(ii)** The characterization of feasible $M=\Delta\tilde C$ is correct, via $\Delta=M\tilde C^+$. The Ky Fan step and its equality condition are standard and stated correctly. $\sigma_r>0$ gives $U\subseteq\operatorname{col}Y=S$.
- **(iii)** Correct. The squared singular values are $2Na_k^2\sin^2(\pi k/N)=Ne_k$ (twice) for $k<N/2$, and $4Na_{N/2}^2=Ne_{N/2}$ for Nyquist. Left singular vectors in different planes are orthogonal, and so are right ones, so the eigenspaces are sums of planes with equal $e_k$.
- **(b)** Under a gap, the number of list entries $\ge e_{(r)}$ is exactly $r$, so $U$ is forced. On $\mu_w+S$: $T(\mu_w+s)=\mu_w+s+\Delta(\mu_w-\bar\mu)+P_U(\Omega-I)s$. Since $\Omega$ preserves planes, $P_U(\Omega-I)s=0$ on dropped planes. Correct.
- **Tie case:** correct as an existence claim ("need not"). In every tie, the tied eigenspace has dimension $\ge2$ and $U$ meets it in a proper nonzero subspace, so one can choose a line not aligned with a plane. Check 2 builds both kinds of minimizer for $N=12$ with $e_1=e_2$: a single line in each tied plane, and lines mixing planes 1 and 2. Both reach the generic optimum to $10^{-15}$. The mixing minimizer has $\|P_2\Delta P_1\|=0.366$.
- **(c)** Both directions are correct, including the Nyquist inequality $e_1<e_{N/2}\iff a_1^2\sin^2(\pi/N)<2a_{N/2}^2$, and $\dim S\ge3$. Check 2 (N=8, $a_3=0.3$, so $e_3<e_1$) confirms that at $r=\dim S-1$ the lost direction is in plane 3 and the fundamental is kept whole.

**Issues:**

1. **Wording of the proof of (c), line 104.** "The two copies of $e_1$ occupy the last two positions of the list exactly when $e_1<e_k$ for every other $k$" is ill-posed when ties exist, because the position of tied entries in a sorted list is arbitrary. The "only if" direction is actually argued by the case analysis in lines 107–109, which is correct. Suggest rewording to: "every $r$-dimensional optimal $U$ at $r=\dim S-1$ contains all other planes iff …".

2. **The off-manifold action is partly determined (lines 64–66 and 76–77; also line 190–191).** Condition (a) includes $\operatorname{rank}\Delta\le r$, and $\Delta|_S=P_U(\Omega-I)|_S$ already has range $U$ of dimension $r$. Hence $\operatorname{range}\Delta=U\subseteq S$ for every minimizer, and $P_{S^\perp}\Delta=0$; also $b=-\Delta\bar\mu\in U$. So:
   - For every minimizer, $T(h)-h\in U\subseteq S$ for all $h\in\mathbb R^n$. The component of the latent orthogonal to $S$ is preserved exactly. It is never created, contracted or enlarged.
   - Only the block $S^\perp\cap\{\mu_w-\bar\mu\}^\perp\to U$ is undetermined. That block is the leakage of off-manifold content into the retained planes.

   The sentence on lines 76–77 therefore overstates the indeterminacy. It should say: "is determined up to a map from those directions into $U$; in particular the off-manifold component is carried forward unchanged". Check 2 adds a random block $P_UGP_{\text{free}}$ and finds the objective unchanged ($10.54229$ in both cases), rank still $r$, and $\|P_{S^\perp}\Delta\|=2.8\times10^{-15}$.

3. **Statement (a) leaves a condition implicit.** As written, (a) is correct but packs the "range in $U$" condition into "$\operatorname{rank}\Delta\le r$". Stating $\Delta=P_U(\Omega-I)P_S+P_UA(I-P_S)$ with $A(\mu_w-\bar\mu)=0$ would make the structure explicit and would directly serve Remark 1.

4. **Hidden assumption behind the narrative (lines 112–115, and line 49).** The guarantee "rotates exactly / leaves unchanged" holds on $\mu_w+S$ for training worlds only. Take a held-out world whose offset difference $\mu_{w'}-\bar\mu\perp S$ is not in the span of the training differences. Then $\Delta(\mu_{w'}-\bar\mu)$ is an undetermined vector in $U$, added at every step. Chains there need not show the frozen-plane pattern.
   - Check 2 (N=7, equal amplitudes, $r=4$) uses two minimizers with identical training loss.
   - The min-norm minimizer gives the predicted frozen-fundamental pattern on a held-out world (wrong at $t=3,4$, revival at $t=7$).
   - The other minimizer gives a different pattern (wrong at $t=1,2,4,5,8,\dots$).

   Any use of Proposition 2 to explain held-out behaviour therefore needs an extra assumption, for example a minimum-norm or ridge fit, which gives $\Delta=\Delta P_S$.

5. **Other implicit assumptions.**
   - Every pair $(w,x)$ has equal weight.
   - The bias is unpenalized and there is no ridge term. A ridge term would shrink the singular values but keep the eigenspaces, so (a)–(b) would survive with "exactly" replaced by "contracted".
   - All worlds share the phase origin.

6. **A missing remark that would strengthen Proposition 3(e).** $|e^{-i\theta}-1|=|e^{i\theta}-1|$, so the minus-direction fit has the same $e_k$. Under a gap it drops the same plane. This supports the hypothesis of Proposition 3(e) and is worth stating.

**Narrative (lines 117–124).**
- The per-plane versus per-dimension statement is consistent with the theory. The two rankings differ only through the Nyquist line, because every 2-D plane is scaled by the same factor 2.
- **Line 122, "(a frozen plane gives $\varepsilon_k=2$)", is false in general.** For a frozen plane, the action relative to the ideal rotation is $e^{-i\theta_k}$, so $\varepsilon_k=\max_{1\le t\le2N}|e^{-it\theta_k}-1|$. This equals 2 only if $N/\gcd(k,N)$ is even. Otherwise it equals $2\cos\bigl(\pi/(2N/\gcd(k,N))\bigr)$. Counterexamples (check 4):
  - $N=7$, $k=1$ or $k=3$: $1.9499$.
  - $N=9$, $k=3$: $1.7321$.
  - $N=12$, $k=4$: $1.7321$.

  Since the cells include odd $N$ (and $N=12$ with $k=4$), the parenthetical is wrong for some of them. Comparing planes by $\varepsilon_k$ is then biased by $k$.
- The definition of $\varepsilon_k$ assumes that the operator acts on plane $k$ as a complex scalar $\rho_ke^{i\phi_k}$. That is false at ranks that cut a plane (Proposition 2(b), tie case: rank-one action). It is generally false for real fitted operators. How $\rho_k,\phi_k$ are extracted (for example, the nearest similarity, or eigenvalues of the $2\times2$ block) should be stated.

## Proposition 3 (lines 126–162)

**Statement (a)–(f):** correct.

**Proof:** complete. I checked each step.
- (a) For $y=x_0+t+m$, Lemma 1(c) gives $\delta_k(-m)=\delta_k(m)$ for the moving planes and $\delta_j(x_0-y)=\delta_j(t+m)$ for the frozen plane. Gold is $m=0$ with $\Lambda_{\neg j}(0)=0$. Strict superiority over all $m\not\equiv0$ is exactly a positive margin.
- (b) Uses injectivity.
- (c) The hypothesis forces $t\not\equiv0$, because otherwise $0>\Lambda_{\neg j}(0)=0$.
- (d) Immediate.
- (e) Correct. The even-step state equals $c(x_0)$ on all planes of $K$, and the odd-step state equals the step-1 state.
- (f) Correct.

Check 3 confirms (a)–(f) with no violation in 3000 random configurations. For the first 300, scores from the vector readout equal the closed form.

**Hidden or unstated assumptions:**
- The readout candidates are the ideal codes $c_w(y)$, and the readout uses the same planes $P_k$ and the same set $K$ as the code. In other words, the readout knows the code's geometry exactly.
- The latent's projections onto the planes of $K$ are exactly those of the stated chain. Everything outside $S$ is ignored by construction.
- Injectivity is needed for (b) and (e). The text states it. Note that the claim at line 174 ("for any weights") includes $\lambda_1=0$, where injectivity fails for $N=4$, $K=\{1,2\}$. The tie still occurs, so the claim survives.
- The sufficient condition for injectivity (a coprime $k$ with $\lambda_k>0$) is correct but not necessary. For example, $N=12$, $K=\{2,3\}$ is injective. This is fine since the text says "for example".
- With several worlds, $P_kc_w(y)$ does not depend on $w$, because offset differences are orthogonal to $S$. Restricting candidates to the chain's own world only matters if the output is a (world, state) pair.
- "Exact one-way chain … plane $j$ stays at its initial coordinates": the link to Proposition 2 holds only under the gap with exactly one plane dropped, and only on training worlds (Proposition 2, point 4).

**Possible generalization (not an error).** Lines 113–115 say a frozen *set* is not treated. The proof extends verbatim: replace $\lambda_j\delta_j(t+m)$ by $\sum_{j\in F}\lambda_j\delta_j(t+m)$, and revival holds at multiples of $\operatorname{lcm}_{j\in F}N/\gcd(j,N)$. Adding this costs one sentence.

## "When the signature appears" (lines 164–183)

- Lines 165–167: correct. For the Nyquist line, $N/\gcd(N/2,N)=2$.
- Lines 167–169: correct. $\lambda_1\delta_1(t)>\Lambda_{\neg1}(t)$ is equivalent to the fundamental carrying more than half of $\sum_k\lambda_k\delta_k(t)$, which is the weighted start–gold distance.
- **Lines 170–171, "whatever share the fundamental carries", is loose.** Suppose the other planes alias exactly at $m^\ast$, so $\Lambda_{\neg1}(m^\ast)=0$. By (a), failure at $t$ still requires $\lambda_1\delta_1(t+m^\ast)\le\lambda_1\delta_1(t)$. So aliasing causes failure only at those $t$ where $x_0+t+m^\ast$ is at least as close (circularly) to $x_0$ as the gold state, not at every share and every $t$. A clean instance supports the intended point: for $K=\{1,N/2\}$ ($N$ even), gold $x_0+1$ and $x_0-1$ tie at step 1 for all amplitudes and weights. Check 3 confirms this for $N=4,6,8,10,12$. That is the correct generalization of the $N=4$ remark (lines 174–175), which it contains as a special case.
- **Lines 171–173.** The closed forms are correct:
  - odd $N$: $\sum_k\delta_k(m)=Na^2$;
  - even $N$: $Na^2$ for even $m$ and $(N+2)a^2$ for odd $m$;
  - margin $\ge\lambda(N-8)a^2$, so no failure for $N\ge9$ (assuming $\lambda>0$).

  Check 3 confirms these for $N=3,\dots,20$.
- **Line 173–174, "The bound is sharp: $N=5$ and $N=7$ fail, and $N=8$ fails by a tie."** Correct, but incomplete and slightly mis-aimed.
  - $N=3,4,6$ also fail:
    - $N=3$: $K=\{1\}$, so freezing it freezes everything.
    - $N=4$: ties at odd $t$.
    - $N=6$: ties at $t=2,3,4$.
  - The margin bound $\lambda(N-8)a^2$ is attained with equality for every $N\equiv0\pmod 4$ (computed for $N=8,12,16,20$). That is a stronger and more precise sense of "sharp".

  Suggest: "the frozen chain fails for every $N\le8$ and never for $N\ge9$; the margin bound is attained for $N\equiv0 \pmod 4$."
- Lines 174–175 (N=4): correct. $\delta_2(2)=0$ and $\delta_1(1)=\delta_1(3)=2a_1^2$.
- **Lines 177–179.** The 300-configuration experiment is consistent with the theory, so the agreement of closed form and vector readout is an implementation check, not evidence. The reported frequency 131/300 (43.7%) of "correct at step 1, wrong at step $\lfloor N/2\rfloor$" is plausible. My replication of the described distribution (fundamental frozen) gives 137/300 for the first 300 draws and 1338/3000 = 44.6% overall, so 131 is about one standard deviation away. The "uniform start state" is immaterial: by Lemma 1(c) all scores depend only on differences.
- Lines 180–183 rely on external material. The logical claim (that (c) gives the failure half and (d) or (a) is needed for the success half) is correctly stated.

## Remark 1 (lines 185–206)

**The algebra is correct:**
- One-way error after $t$ steps: $B_+\sum_{s<t}\Omega^s\tilde c(x_0)$.
- Per-plane partial sums have norm $a_k|\sin(\pi kt/N)|/\sin(\pi k/N)\le a_k/\sin(\pi k/N)$, and vanish at multiples of $N/\gcd(k,N)$.
- Alternating pair increment: $(B_++B_-\Omega)\tilde c(x_0)$.
- The iff condition $B_-\Omega=-B_+$ on $S$ holds because the $\tilde c(x_0)$ span $S$.
- $a_1/\sin(\pi/N)\approx a_1N/\pi$.

Check 4 verifies all of these for $N=7,8,12$.

**Issues:**

1. **"First order" (lines 188–189).** If the error is literally $B_\pm$ applied to the centred *code* of the exact state, the model is exact, not first order. The perturbed operator $T+B_+P_S(\cdot-\mu)$ carries $S^\perp$ errors forward exactly. If instead $B_\pm$ acts on the full centred latent (code plus accumulated error), the neglected terms are of order $t\|B\|^2$. In check 4's first, discarded run, $B$ scaled by 0.1 was allowed to act on the accumulated error, and the one-way error grew instead of cancelling. The conclusions are drawn "for long chains" (line 200), but the first-order treatment is only valid while $t\|B_\pm\|\ll1$. This validity window should be stated.
2. **Relation to Proposition 2 (lines 189–191).** As shown under Proposition 2, point 2:
   - Every Proposition 2 minimizer moves the latent only within $S$. It cannot create the errors $B_\pm$, and it necessarily preserves the $S^\perp$ component. That is half of the "carried forward unchanged" assumption, and it holds automatically rather than by assumption.
   - The undetermined part is the leakage $S^\perp\to U$. That leakage converts off-manifold error into on-manifold error, which the remark ignores.
   - The Proposition 2 operators with $r<\dim S$ do not rotate all planes. The formula with $\Omega$ would need $\Omega$ replaced by the reduced dynamics.

   So the sentence "for the fitted operators of Proposition 2 this is an assumption, since the fit leaves their action there undetermined" should be corrected. The remark really concerns full-rank or real-encoding operators, not the operators of Proposition 2.
3. **What observable is affected?** The readout of Proposition 3 depends only on $P_k$, $k\in K$, so it is invariant to $S^\perp$ errors. Within the appendix, the drift asymmetry therefore has no consequence for accuracy. Any link to observed accuracy needs another readout, or an encoder or decoder that is sensitive to $S^\perp$, or leakage into $S$. This should be said, because the remark is offered as an explanation of observed behaviour.
4. **Lines 202–203: "fitted operators contract the off-manifold part".** This cannot hold for exact Proposition 2 minimizers (point 2). If it is observed, it comes from noise, regularization, or full-rank fits on real encodings. The authors already label the remark an "unconfirmed explanation" (lines 205–206). That framing is appropriate, and "the cancellation is an identity, not a result" (line 202) is an honest and accurate description.

---

## Minor issues

1. Line 7 / line 19 / Proposition 2: $k$ ranges over $1,\dots,\lfloor N/2\rfloor$. State $k\ge1$ explicitly in the definition of $\delta_k$.
2. Line 131: $\sum_k\lambda_k\delta_k(m)$ implicitly sums over $K$ (the $\lambda_k$ are defined only there). Write $\sum_{k\in K}$.
3. Notation clash: $e_k$ (energy) versus $e^{it\phi_k}$ (line 121), and $\varepsilon_k$ (rotation error, line 121) versus $\epsilon_\pm$ (errors, line 187).
4. Line 64: write "$\Delta|_S=P_U(\Omega-I)|_S$" instead of "$\Delta=P_U(\Omega-I)$ on $S$", and state the consequence $\operatorname{range}\Delta=U$.
5. Line 66: "contains every plane of $K$ with $e_k>e_{(r)}$" means the planes as subspaces. Fine, but say "the sum of the planes".
6. Line 104: replace "occupy the last two positions … exactly when", which is ill-defined under ties (Proposition 2, point 1).
7. Line 113: "plane $j$ alone has the smallest $e$". A gap at $r=\dim S-d_j$ is what is needed, and that is equivalent. Fine, but cite (b).
8. Line 122: correct "$\varepsilon_k=2$" (see Proposition 2 narrative). Also define how $\rho_k,\phi_k$ are obtained when the action on a plane is not a similarity.
9. Line 156: "$-\sum_k\lambda_k\delta_k(m)<0$ by injectivity" uses $\delta_j(t+m)=\delta_j(m)$. Correct, but note that it is $\delta_j$'s period $N/\gcd(j,N)$ that is used.
10. Lines 173–174: list all failing $N\le 8$, and state that equality in the margin bound holds for $N\equiv 0\pmod4$.
11. Line 174: "for any weights" includes $\lambda_1=0$, where the injectivity assumption of Proposition 3 fails. Restrict to $\lambda_1>0$, or say that the tie holds regardless.
12. Line 178: the uniform start state is immaterial by translation invariance. Saying so would avoid suggesting otherwise.
13. Line 193: specify that $\epsilon_\pm(x)$ is evaluated at the exact state *before* the step. The derivation uses that.
14. Line 201: "about $\|B_+\|a_1N/\pi$ from the fundamental". The full bound is $\|B_+\|\sum_{k\in K}a_k/\sin(\pi k/N)$. The fundamental term dominates only for comparable amplitudes.
15. Lines 47–48, 117–119, 177–179: these are consistency checks of an implementation against a theorem, not evidence for the model. The text mostly says so; make it uniform.

## Numerical checks run

All checks were run with `/dataset1/zailong/workspace/encrypted_semantic_editing_pilot/.venv/bin/python` via `srun -p defq -c2 --mem=8G`. The scripts are in `/tmp/claude-2006/-dataset1-zailong-workspace-encrypted-semantic-editing-pilot/bf1892b5-fce3-4bed-8388-da522a6490bb/scratchpad/round4_math/`. Shared helpers (code construction, $\Omega$, $P_k$, $\delta_k$) are in `common.py`. Each run took seconds.

1. **`check1_lemma_prop1.py`: Lemma 1 and Proposition 1.**
   - Setup: 16 random codes with random orthonormal planes embedded in $\mathbb R^n$ and a random $\mu$ ($N\in\{3,4,5,6,7,8,9,12\}$; all harmonics, or a random subset; amplitudes in $[0.3,2]$).
   - Checked:
     - $\operatorname{rank}\tilde C=\dim S=\sum_{k\in K}d_k$, with $\operatorname{col}\tilde C=S$;
     - $\sum_x\tilde c(x)=0$ and $\Omega\tilde c(x)=\tilde c(x+1)$;
     - invertibility of $\Omega-I$ on $S$;
     - Lemma 1(c) for all $x,y,k$ (including $k\notin K$);
     - that $(\Delta^\star,b^\star)$ is exact with rank $\dim S$;
     - that the least-squares residual first reaches 0 at rank $\dim S$.
   - **Result:** all true in 16/16 codes.

2. **`check2_prop2.py`: Proposition 2.**
   - (a)/(b): a generic reduced-rank regression with bias was compared with the predicted $U$. The generic solver centres, projects onto the row space and takes a truncated SVD; it does not use the paper's structure. The comparison covered 40 random codes ($W=3$ worlds, offsets differing in $S^\perp$) and all gap ranks. Checked: $P_U$, $\Delta P_S=P_U(\Omega-I)P_S$, and the optimal value $W(\|Y\|^2-N\sum_{i\le r}e_{(i)})$. **Result:** 92/92 gap ranks agree.
   - (c), converse direction: $N=8$, $a=(1,1,0.3,1)$, giving $e_3=0.154<e_1=0.293$. At $r=\dim S-1$, plane 1 keeps both dimensions and plane 3 keeps 1. **Result:** as predicted.
   - Tie: $N=12$ with $e_1=e_2$, $r=9$. Two constructed minimizers, a mixing $U$ (lines $(u_1+u_2)/\sqrt2$, $(v_1-v_2)/\sqrt2$) and single lines of each tied plane, give objective $6.4307806$, equal to the generic optimum. The mixing minimizer gives $\|P_2\Delta P_1\|=0.366$. **Result:** confirms the tie statement.
   - Off-manifold block: $N=7$, equal amplitudes, $r=4$. Adding $P_UGP_{\text{free}}$ keeps rank 4 and the objective ($10.542285$), and gives $\|P_{S^\perp}\Delta\|=2.8\times10^{-15}$. An $S^\perp$ error keeps its $S^\perp$ part exactly and leaks a component of norm $3.81$ into $S$. On a held-out world (offset difference in a free direction), the min-norm minimizer reproduces the frozen-fundamental pattern (wrong at $t=3,4$ and at $10,11$; revival at 7 and 14). The alternative minimizer with the same training loss gives a different pattern (wrong at $t=1,2,4,5,8,9,11,12$). **Result:** supports points 2 and 4 under Proposition 2.

3. **`check3_prop3.py`: Proposition 3 and the signature paragraph.**
   - Random configurations: 3000 draws (frozen fundamental) from the paper's stated distribution ($N\in\{7,8,12\}$, all harmonics, amplitudes $U[0.3,2]$, weights $U[0,3]$, uniform $x_0$), over $t=1,\dots,2N$.
     - For the first 300, the vector readout (latent built from projections in $\mathbb R^n$) equals the closed-form scores. **Result:** true.
     - (a) margin $>0$ iff correct; (b) revival; (c); (d); (e) alternation iff step 1; (f). **Result:** 0 violations of each.
     - Pattern "correct at 1, wrong at $\lfloor N/2\rfloor$": 137 in the first 300 and 1338/3000 (44.6%) overall, compared with 131/300 reported.
   - Equal amplitudes and weights, $N=3,\dots,20$. **Result:**
     - $\sum_k\delta_k(m)\in\{N\}$ for odd $N$ and $\{N,N+2\}$ for even $N$ (with $a=1$);
     - the minimum margin is $\ge N-8$, with equality at $N=8,12,16,20$;
     - failing $N$ are exactly $3,\dots,8$, with ties at $N=4$ (odd $t$), $N=6$ ($t=2,3,4$) and $N=8$ ($t=4$);
     - no failure for $N\ge9$.
   - $K=\{1,N/2\}$, $N\in\{4,6,8,10,12\}$, 200 random amplitude and weight draws each ($\lambda_1>0$). **Result:** gold $x_0+1$ ties $x_0-1$ at step 1 in every draw.

4. **`check4_remark_eps_lowrank.py`: Remark 1, $\varepsilon_k$, and lower-rank composition.**
   - Remark 1, $N=7,8,12$, random amplitudes and random $B_\pm$ with range in $S^\perp$, exact $\Delta_\pm$, error model $\epsilon=B\,\tilde c(x)$. **Result:**
     - the one-way error equals $B_+\sum_{s<t}\Omega^s\tilde c(x_0)$ and vanishes at multiples of $N$;
     - per-plane partial sums are $\le a_k/\sin(\pi k/N)$ and vanish at multiples of $N/\gcd(k,N)$;
     - the alternating error after $p$ pairs equals $p(B_++B_-\Omega)\tilde c(x_0)$;
     - all true. Over $4N$ steps the maximum one-way error was 0.9–1.7, against final alternating errors of 12–18.

     A first run is not part of the evidence. In it, $B$ was allowed to act on the accumulated error too, and the closed forms failed through compounding. This illustrates the first-order caveat (Remark 1, point 1).
   - $\varepsilon_k$ of a frozen plane, $\max_{1\le t\le2N}|e^{-it\theta_k}-1|$. **Result:** 2 only when $N/\gcd(k,N)$ is even.

     | $N$ | $k$ | $\varepsilon_k$ |
     |---|---|---|
     | 7 | 1 | 1.9499 |
     | 7 | 3 | 1.9499 |
     | 8 | 1 | 2 |
     | 8 | 4 | 2 |
     | 9 | 3 | 1.7321 |
     | 12 | 4 | 1.7321 |
     | 12 | 1 | 2 |

   - Lower-rank composition (lines 49–51): equal amplitudes, generic RRR at $r=N-3$ (fundamental dropped), nearest-state readout after projection onto $S$, all starts, $3N$ steps. **Result:**
     - $N=9$: 243/243 correct;
     - $N=10$: 300/300 correct;
     - $N=12$: 432/432 correct;
     - $N=8$: 168/192, failing at $t\equiv4 \pmod 8$, as predicted by the tie.

### 论断审计原文（照录）

# Claim audit, round 4 (paper.pdf against FACTS.md, claims.yaml and predictions_all.json)

Materials: paper.pdf (62 pages; main text pp. 1–8), FACTS.md, claims.yaml (claims CL1–CL46, THEORY, META), predictions_all.json (307 entries, rounds v1–v11). Scope: Abstract, Section 1 (with Figure 1), Sections 3–8 (with Tables 1–2 and Figures 2–4). Section 2 is out of scope. I scored every sentence that has a number or a comparison. Purely definitional or methodological sentences with no empirical content (for example, the definition of plus/minus) were not scored. Each table row (both backbones together) counts as one item. Clopper–Pearson bounds marked † in Tables 1–2 were recomputed from the ledger's n (lower bound 0.025^(1/n) when every world succeeds); all agree with the printed values (for example, n = 160 gives 0.977 and n = 480 gives 0.992).

## (a) Verdict counts

| Section | Items | SUPPORTED | SCOPE | STATUS | UNSUPPORTED |
|---|---|---|---|---|---|
| Abstract | 6 | 4 | 2 | 0 | 0 |
| Section 1 (incl. Fig. 1) | 18 | 14 | 4 | 0 | 0 |
| Section 3 | 15 | 9 | 3 | 0 | 3 |
| Section 4 (text) | 33 | 30 | 2 | 1 | 0 |
| Section 4, Table 1 (19 rows + caption) | 20 | 20 | 0 | 0 | 0 |
| Section 4, Table 2 (19 rows + caption) | 20 | 15 | 0 | 0 | 5 |
| Section 5 (incl. Figs. 2–3) | 21 | 20 | 0 | 0 | 1 |
| Section 6 (incl. Fig. 4) | 14 | 11 | 2 | 1 | 0 |
| Section 7 | 16 | 14 | 0 | 0 | 2 |
| Section 8 | 8 | 6 | 2 | 0 | 0 |
| **Total** | **171** | **143** | **15** | **2** | **11** |

## (b) Sentence tables

### Abstract

| # | page | sentence | verdict | ledger source | note |
|---|---|---|---|---|---|
| A1 | 1 | "Studying single-token attributes ... (BART-base; T5Gemma up to 9B–9B), we find that editors trained through the decoder pass the one-step test yet write an instruction ... so their chains break within a few steps past the training horizon." | SUPPORTED | CL1, CL2, CL3, CL18, CL39 (R7 = 0.00) | |
| A2 | 1 | "This holds for low-rank, full-rank, MLP and LoReFT editors, for a single optimised vector, and for objectives with closure or inverse constraints; adding the target state's label, read by a frozen probe, does not make chains compose either." | SUPPORTED | CL21, CL29, CL30, CL42, CL39 | PC was tested only on BART weekday/month and T5Gemma month. |
| A3 | 1 | "Composable edits instead move the slot along its harmonic state code, and two such editors, for two attributes of one sentence, compose with each other." | SUPPORTED | CL35, CL45 (descriptive); CL40 (decided, 8 of 8) | CONS used one template (weekday + month). |
| A4 | 1 | "On the slot an exact step needs rank N−1, as for an ideal code, while operators fitted on all tokens spend rank on the context and, when short of it, retain ... the fundamental, least, as preregistered." | SCOPE | CL31, CL41, CL32 | The slot result N−1 is descriptive (CL31). "Spend rank on the context" was decided in 4 of 5 combinations, and T5Gemma month is mixed (CL41; FA/t5/month mixed). Only the fundamental part is the 5-of-5 preregistered result (CL32). |
| A5 | 1 | "Comparing a latent readout of the slot with the decoded output after one step flags every decoder-trained editor that takes the step, with each readout we tried, though it cannot certify composition." | SCOPE | CL36 (33/33, one round, descriptive); CL44; CL9; CL39 | PC editors are trained with C1's CE plus β times the probe term. They take the step (R1 min 1.00) yet have D ≤ 0.02 at β = 10 (CL39), so they are not flagged. |
| A6 | 1 | "All confirmatory tests were preregistered in 11 sequential rounds; we report every locked prediction, the conditions removed before locking and the expectations that failed." | SUPPORTED | META CLmetaRounds = 11; CL37; CL38 | The DR unit was trained with operational choices written after the lock (CL46, DEVIATIONS 11). |

### Section 1 (Introduction, incl. Figure 1)

| # | page | sentence | verdict | ledger source | note |
|---|---|---|---|---|---|
| 1.1 | 1 | "An editor trained so that the decoder outputs the target sentence after one step does so in every world, yet fails at the second step in every world (R2 = 0.00 on both backbones, n = 480 each), while a closed-form operator of the same form ... composes (Figure 1)." | SUPPORTED | CL1 (C1 R1 1.00, R2 0.00, n = 480; RRR-16 R2N 1.00) | The cells are month, which the sentence does not say. |
| 1.2 | 1 | "The edited slot still reads as the source state: the editor writes an instruction that the decoder carries out, not the next state" | SUPPORTED | CL2 (probe 1.00; 160 of 160) | |
| 1.3 | 1 | "...low-rank, full-rank, MLP and LoReFT editors, and a single constant vector optimised through the decoder, all write instructions." | SUPPORTED | CL21, CL29 | |
| 1.4 | 1 | "Training along longer chains yields a step counter, and closure or inverse constraints without a target encoding are satisfied by cycling an instruction." | SCOPE | CL3, CL22; CL35 | Cycling is shown only for the closure editors (median s_k 0.003 for TFcyc/TFcycU). The inverse editor drifts away from the source (median s_k 1.07 against a chord of 1.41; d_k 1.98). Section 4 states it correctly ("The closure editors ..."). |
| 1.5 | 1 | "The target state's label ... does not help: chains still break, those of editors trained on four-step chains within three steps past the fourth." | SUPPORTED | CL39 (R4 ≥ 0.95, R7 = 0.00) | |
| 1.6 | 1 | "With a month and a weekday editor applied in turn, instruction writes fail as soon as an attribute is edited again, whereas state writes compose for 24 steps." | SCOPE | CL40 | R3 = 0.00 and R24 = 1.00 match. However, on BART only 0.11–0.21 of C1 chains are still correct after one edit of each attribute (R_het(2)), so most BART chains fail before any attribute is edited again. |
| 1.7 | 1 | "The slot's states lie on harmonic planes, and the slowest, the fundamental, changes least from one state to the next" | SUPPORTED | CL7 (13 of 13; v8 G4) | |
| 1.8 | 1–2 | "Fitted on the slot alone, closed-form operators compose at rank N−1 ... and fail one rank below in all eight backbone–domain combinations tested (descriptive)." | SUPPORTED | CL31 (8; R2N at N−2 ≤ 0.17) | |
| 1.9 | 2 | "Fitted on all tokens they often need more rank, because the fit spends directions on the context, and the plane they then retain least is the fundamental, as preregistered (five of five)." | SCOPE | CL31 (5 of 8 need more); CL41; CL32 | The "because" clause was decided in 4 of 5 combinations (T5Gemma month mixed). "Five of five" applies only to the fundamental (CL32). |
| 1.10 | 2 | "Freezing the fundamental breaks one-way chains at large displacements while alternating chains survive." | SUPPORTED | CL5 (V1/V2a, 8 cells) | The exceptions follow in 1.11. |
| 1.11 | 2 | "...the locked tests found it in their main cells, and Section 5 lists the exceptions." | SUPPORTED | CL5, CL14, CL17, CL18 | |
| 1.12 | 2 | "...flags every decoder-trained editor that takes the decoded step (33 of 33 cells) and none of the 165 closed-form and state-supervised cells (with a linear probe or equal plane weights ..., at most 3 of them), but ... 92 of the 157 cells it accepts do not compose" | SCOPE | CL36 (33/33, 0/165, 92/157; descriptive, v10 DA); CL44 (3, 2) | The numbers match, but they come from one round's grid. The 165 cells also include frozen-plane cells. PC editors (CE + probe) take the step and are not flagged (CL39, D ≤ 0.02 at β = 10). |
| 1.13 | 2 | "Running chains in latent space predicts decoded outcomes, mostly at the level of whole cells." | SUPPORTED | CL8, CL34 | |
| 1.14 | 2 | "All confirmatory tests were preregistered in 11 rounds, each planned after the previous round's results." | SUPPORTED | META CLmetaRounds | |
| 1.15 | 2 | "We report every locked prediction, including the 17 removed or demoted before or at their lock, and how often our own expectations failed" | SUPPORTED | CL37 (17); CL38 | |
| 1.16 | 2 | "The evidence covers single-token attributes, two encoder–decoder families, and one decoder-only model on one domain; binding edits ... did not compose" | SUPPORTED | CL25, CL13 | |
| F1a | 2 | Fig. 1(a): "Two rank-16 affine edits ... both decode correctly after one step. The decoder-trained edit ... leaves the slot at the source state, so the second edit fails; the state-writing edit (RRR-16 or C3-U4) moves the slot and composes." | SUPPORTED | CL1, CL2, CL4; META CLmetaRank = 16 | |
| F1b | 2 | Fig. 1(b): "BART-base, month, one-way plus chains: C1 fails from the second step; RRR-16 and C3-U4 compose." | SUPPORTED | CL1 (BART), CL4 (BART 1.00) | The legend says "seed median"; the ledger gives pooled values (0/1, so they are the same). |

### Section 3 (Setting and protocol)

| # | page | sentence | verdict | ledger source | note |
|---|---|---|---|---|---|
| 3.1 | 2–3 | "The backbones are BART-base and T5Gemma 2B–2B in bf16, with T5Gemma 9B–9B and smaller sizes as checks; neither is ever updated." | SUPPORTED | CL18 (9B; ladder exploratory) | |
| 3.2 | 3 | "...weekday (N = 7), month and hour (N = 12), compass8 (N = 8), or compass, season and egoside (N = 4)." | SUPPORTED | CL22 (weekday N = 7, compass N = 4), CL18 (month r* 11), CL10 (compass8), CL7 (egoside Z4) | Season is not named in the ledger. |
| 3.3 | 3 | "Two domains have no cycle: days-ago and number words ('one' to 'twelve', ORD), where chains stop at the ends." | SUPPORTED | CL33, CL2b | |
| 3.4 | 3 | "We also use 240 WikiText-103 sentences ... and binding domains in which the slot points to one of three listed participants" | SUPPORTED | CL17 (240), CL13 (bind3) | |
| 3.5 | 3 | "Trained editors are rank-16 affine maps ... (AdamW, learning rate 10−3; 600 updates for one-step and 1200 for unrolled editors unless stated)." | SUPPORTED | META (CLmetaRank, CLmetaLR, CLmetaUpdatesOneStep / Unrolled) | |
| 3.6 | 3 | "A cell ... composes if its one-way R2N is at least 90% and fails if it is at most 20%; r⋆ is the smallest rank at which a closed-form operator reaches 95%." | UNSUPPORTED | CL43 note (0.90); CL31 note (0.95); CL31 CLthirtyoneRuleBound = 0.50 | The 20% failure bound is not in the ledger. The locked RK rule that Section 5 calls "fails there" used ≤ 0.50. |
| 3.7 | 3 | "Intervals are 95% world-cluster bootstraps, exact (Clopper–Pearson) intervals where every or no world succeeds." | SCOPE | FACTS header; CL9, CL28 | The ledger gives Wilson intervals for the D extremes used in Section 6 ([0.98, 1.00], [0.00, 0.02]) and for the re-encode reference. |
| 3.8 | 3 | "...the locked tests call D ≥ 0.5 an instruction write and D ≤ 0.2 a state write." | UNSUPPORTED | CL36 (D ≤ 0.20) | The 0.5 bound is not in the ledger. |
| 3.9 | 3 | "The work ran in 11 rounds." | SUPPORTED | META | |
| 3.10 | 3 | "In each, predictions, thresholds and decision rules were committed before any confirmation world was decoded; confirmation worlds were freshly generated and deduplicated against earlier renders, and sanity gates had to pass first." | SCOPE | META CLmetaReuseMin/Max; CL46 | The v3 audit found that 2–12% of round-2 confirmation worlds appear in round-1 train/dev. The DR unit's operational choices were written after the lock. |
| 3.11 | 3 | "Of the 224 predictions locked in the first nine rounds, 17 were removed or demoted ..., 3 of them removed outright after a latent simulation on dev put the outcome on the wrong side of the hypothesis." | SUPPORTED | CL37 (224, 17, 3); predictions_all (demoted: v7 3, v8 4, v9 10) | The dev-simulation reason is recorded only for the v9 LoReFT-C3U4 drop (CL21). No reason is recorded for the two v8 freeze drops (CL5). |
| 3.12 | 3 | "Judged by their original thresholds, 9 are met, 5 are not, including all three removed ones, and 3 cannot be evaluated; later rounds removed none." | SUPPORTED | CL37; CL5, CL21 (dropped: not met); predictions_all (no demotions in v10/v11) | |
| 3.13 | 3 | "Only the tenth round's plan stated the expected outcome of every test; counting ..., 43 of the 101 decided tests went as expected, 9 against, and 49 had no recorded expectation (Table 4)." | UNSUPPORTED | predictions_all; CL38 | 43/9/49/101 match CL38, but these counts cover all 11 rounds, including v11's 36 decided entries. predictions_all has expected = "none" for 9 of the 37 tenth-round entries (TFcycU ×4, RK ×5), including all 6 tenth-round decided entries. Only round 1 has an expectation for every entry. |
| 3.14 | 3 | "The eleventh round recorded our expectation for each unit: of its 43 locked tests, 24 went as expected, 7 against (3 with a mixed verdict) and 12 had none, including the unit decision on label-only targets ...; its optional unit added 2 more against." | SUPPORTED | CL38 (43/24/7/3/12/2); CL39 note; predictions_all v11 (24 decided as expected; 4 decided against + 3 mixed with an expectation; 8 + 4 with none; DR 2) | "For each unit" is loose, because the PC unit decision itself had no expectation. |
| 3.15 | 3 | "Results that were not locked are labelled exploratory or descriptive." | SCOPE | CL26, CL45, CL34 | Several unlocked numbers carry no label: the random-direction null 0.014–0.025 (CL26, exploratory), the PC write energy ≤ 0.30 (CL45, descriptive), and the probe-within-0.004 and dev-baseline 0.005–0.055 numbers (CL34, descriptive). |

### Section 4 (Decoder-trained edits write instructions), text

| # | page | sentence | verdict | ledger source | note |
|---|---|---|---|---|---|
| 4.1 | 3 | "...on month its one-step success is 1.00 on BART-base and 1.00 on T5Gemma (n = 480 each; Table 1)." | SUPPORTED | CL1 | |
| 4.2 | 3 | "Applied a second time it fails in every world (R2 = 0.00 and 0.00, n = 480 and 480)." | SUPPORTED | CL1 | |
| 4.3 | 3 | "RRR-16 ... composes for 2N steps (1.00 and 1.00), as does the base operator in each of the ten single-template backbone–domain combinations tested (one-way R2N = 1.00)." | SCOPE | CL1 (CLoneVfiveBaseMin, v5 G5-0); CL33; predictions_all v10 ORD/t5/ORD_state/RRR16 | The 10 combinations are v5's. On number words (tested in v10), RRR-16 on T5Gemma failed its locked prediction (R6 = 0.00). Sections 3–8 never report this. |
| 4.4 | 3 | "The C1 result holds on five further seeds in each of 3 combinations (R2 = 0.00 in every cell)." | SUPPORTED | CL24 | |
| 4.5 | 3 | "Nothing in C1's objective asks for more than one step ...; the point is that the usual one-step check cannot tell it apart from an operator that composes." | SUPPORTED | CL1 | |
| 4.6 | 3 | "C1's writes are nearly the same for every source state (median cosine 0.986 ...) and unrelated to the change between the clean encodings ... (median cosine 0.003; random directions give 0.014–0.025)." | SUPPORTED | CL2 (0.986, 0.003; v2 M1/M2); CL26 (null 0.014–0.025) | The null comes from an exploratory v9 analysis (CL26) and is unlabelled. In that analysis the C1 cosine itself reaches 0.032. |
| 4.7 | 4 | "A linear probe trained on clean encodings reads the edited slot as the source state (median accuracy 1.00), and so does the readout after one step in 160 of 160 worlds (BART weekday)" | SUPPORTED | CL2 (ProbeSource; SlotStaysBart, seed 42) | |
| 4.8 | 4 | "...a LoReFT intervention, a full-rank linear map and an MLP all write instructions (Table 2; on month, R2 pooled over seeds is 0.04 and 0.00 for LoReFT)." | SUPPORTED | CL21 (0.04, 0.00; month, n = 480) | Table 2 shows 0.06 for BART because it pools weekday and month (CL21 note), although its caption says "month" (see T2.20). |
| 4.9 | 4 | "So does a single vector added to the encoder states." | SUPPORTED | CL29 | |
| 4.10 | 4 | "The mean difference between consecutive states ... never decodes the target (R1 = 0.00 in all four combinations)" | SUPPORTED | CL20 (B1a max 0.00) | |
| 4.11 | 4 | "...a constant vector optimised through the decoder ... takes the decoded step from every state on both paths and fails at the second (4 of 4 combinations, 12 of 12 seeds: R1 ≥ 0.99, R2 = 0.00, D = 1.00; at C1's own setting it learns less ...)" | SUPPORTED | CL29 | At C1's setting the locked CV verdicts are mixed (BART) and failed, H-const-weak (T5Gemma). |
| 4.12 | 4 | "No constant vector can write states exactly: the increments ... sum to zero over a cycle, while a constant b ≠ 0 sums to Nb." | SUPPORTED | mathematical; consistent with CL20, CL29 | |
| 4.13 | 4 | "A vector chosen by the state read from the slot is a state write and composes (one-way R2N = 1.00 in all four combinations)." | SUPPORTED | CL20 (B1c min 1.00) | |
| 4.14 | 4 | "Training along chains of four steps with the decoder objective alone yields editors that are exact inside the horizon and fail within a few steps past it (C1-U4: one-way R2N = 0.00 and 0.00, n = 480 and 320), a step counter" | SUPPORTED | CL3 | The ledger does not give the accuracy inside the horizon. |
| 4.15 | 4 | "...with longer horizons most such editors do not learn their own horizon (3 of 21 admitted; exploratory, decided on BART weekday only)." | SUPPORTED | CL22 | |
| 4.16 | 4 | "...the relative residuals fall to at most 0.47, yet in none of the 10 combinations with an admitted editor do the chains compose (one-way R2N = 0.00); TFcyc and TFinv fail at the second step (D ≥ 0.97)." | SCOPE | CL30 (0.47, 10, 0.00, 0.97) | The 10 are (objective, backbone, domain) cells spread over 4 backbone–domain combinations, not 10 "combinations" in the paper's own sense. |
| 4.17 | 4 | "The closure editors satisfy closure by cycling an instruction: the slot stays at the source code (median distance 0.003 against a chord of 1.41; descriptive)." | SUPPORTED | CL35 (SrcCyc, ChordRef; post-lock) | |
| 4.18 | 4 | "...over β ∈ {10−1, ..., 10^3} on month (locked, both objectives and backbones), every admitted editor takes the decoded step and fails at the second (R1 ≥ 0.97, R2 = 0.00, D ≥ 0.97), and the others do not learn the step (R1 ≤ 0.55)." | SUPPORTED | CL42; predictions_all TFB ×4 (H-tradeoff, as expected) | The β grid endpoints are not in the ledger. The ledger qualifies the R1 minimum as "at the judged betas". R1 ≤ 0.55 is descriptive. |
| 4.19 | 4 | "The constraint holds in latent space (cell-median residuals 0.02–0.21), but ... at most 0.01 of its energy lies in the slot's harmonic planes, against 0.86–0.97 for RRR-16 and C3-U4 (descriptive)." | SUPPORTED | CL42, CL45 | |
| 4.20 | 4 | "Given only the target state's label ... (PC: ... β ∈ {10−1, 1, 10} ...), no editor composes: one-way and alternating R2N is 0.00 for all 63 editors on BART weekday and month and T5Gemma month (locked)." | STATUS | CL39 (63; R2N max 0.00); predictions_all PC entries | The numbers match. However, "(locked)" also covers the 9 PC-only-U4 editors, which have no locked prediction (predictions_all lists only PC1/PC-U4 cells; CL39 marks PC-only-U4 descriptive). |
| 4.21 | 4–5 | "After one step a second probe ... reads the target state (1.00 in every cell), and the step-1 readout agrees with the decoded state (D ≤ 0.02 at β = 10), so these are not instruction writes in the sense of Section 6" | SUPPORTED | CL39 (Peval min 1.00, PC1/PC-U4; DTenMax 0.02) | The locked PC verdicts are named H-label-instr: 12 of 18 cells were decided H-label-instr and 6 are mixed. The wording should be reconciled with those names. The ledger gives D only at β = 10. |
| 4.22 | 5 | "...at most 0.30 of the write's energy lies in the slot's planes, and unrolled editors succeed for their four training steps (R4 ≥ 0.95) and fail within three more (R7 = 0.00)." | SUPPORTED | CL45 (0.30, descriptive, unlabelled), CL39 | |
| 4.23 | 5 | "We had expected the unrolled editors to compose at β ≥ 1; they did not." | SUPPORTED | predictions_all PC/PCU4/b1/2of3 and b10/2of3 (expected ≥ 2 of 3 state; 0 of 3; against expectation) | |
| 4.24 | 5 | "...a month editor and a weekday editor ... are applied in turn for 24 steps (n = 160 worlds per pair)." | SUPPORTED | CL40 | |
| 4.25 | 5 | "RRR-16, S-RRR and C3-U4 reach R24 = 1.00 on both backbones for every seed." | SUPPORTED | CL40 (StateMin) | |
| 4.26 | 5 | "C1 fails as soon as an attribute is edited a second time (R3 = 0.00); after one edit of each attribute it is still correct in 0.88–1.00 ... on T5Gemma and 0.11–0.21 on BART-base (descriptive)." | SUPPORTED | CL40 | |
| 4.27 | 5 | "All eight locked tests went as expected." | SUPPORTED | predictions_all CONS ×8 (as expected); CL40 | |
| 4.28 | 5 | "C3-U4 reaches one-way R2N of 1.00 and 1.00 (n = 480 and 320), at least 0.98 per seed on the plus path for five further seeds, and 1.00 at 9B–9B." | SUPPORTED | CL4, CL24, CL18 | |
| 4.29 | 5 | "On the minus path, first run in the eleventh round, 5, 2 and 3 of those 5 seeds compose ...; the others fail only after 13 to 23 steps, far past the training horizon (descriptive)." | SUPPORTED | CL43 (5/2/3; 13–23), CL4 | Here "fail" means the first step with R_k < 0.90, not the ≤ 20% failure of Section 3. |
| 4.30 | 5 | "On number words ... C1 again writes an instruction (R2 = 0.00, D = 1.00 on both backbones) and C3-U4 composes (seed median R6 1.00)." | SUPPORTED | CL33 | The minimum over seeds and paths is 0.84. |
| 4.31 | 5 | "One-step C3 needs enough training to compose (Appendix D)" | SUPPORTED | CL4 (exploratory training length) | |
| 4.32 | 5 | "LoReFT composes in three of four combinations but not on T5Gemma month (0.00, a condition removed before its lock), although its rank of 16 exceeds the 13 a closed-form operator needs." | SUPPORTED | CL21; CL31 (r* 13, full-sequence) | The slot-only operator needs 11. LoReFT's rank is not in the ledger. |
| 4.33 | 5 | "Every editor that composed was given clean encodings of the states ...; a probe's label and constraints without a target were not enough." | SUPPORTED | CL4, CL20, CL30, CL39 | T5Gemma DR editors, trained on the re-encoding of their own decoded output, composed on the plus path (min 1.00, 3 seeds; minus 1 of 3; CL46). The sentence does not place them. |

### Section 4, Table 1 (p. 4)

| # | page | row | verdict | ledger source | note |
|---|---|---|---|---|---|
| T1.1 | 4 | RRR-16 one-step R1 1.00 (160), both; gate | SUPPORTED | CL1 | |
| T1.2 | 4 | RRR-16 one-way R2N 1.00 (160), both | SUPPORTED | CL1 | |
| T1.3 | 4 | C1 R1 1.00 [0.992, 1] (480), both; decided H-instr | SUPPORTED | CL1; CL2 (v2 M1–M3 decided H-instr) | |
| T1.4 | 4 | C1 R2N 0.00 [0, 0.008] (480), both; decided H-instr | SUPPORTED | CL1 | |
| T1.5 | 4 | C1-U4 R2N 0.00 (480) / 0.00 [0, 0.011] (320); decided H-shortcut | SUPPORTED | CL3 | |
| T1.6 | 4 | C3-U4 R2N 1.00 (480) / 1.00 [0.989, 1] (320); confirmed | SUPPORTED | CL4 | |
| T1.7 | 4 | F{1} one-way R2N 0.00 (160), both; decided H-ms | SUPPORTED | CL5 | |
| T1.8 | 4 | F{1} alternating 1.00 / 0.91 [0.86, 0.96] (160); decided H-ms | SUPPORTED | CL5 | |
| T1.9 | 4 | Latent prediction 0.931 [0.928, 0.934] (46,080) / 0.959 [0.956, 0.962] (33,120); decided H-latent | SUPPORTED | CL8 | |
| T1.10 | 4 | Naive step-1 0.630 [0.622, 0.637] / 0.641 [0.626, 0.654]; reference | SUPPORTED | CL8 | |
| T1.11 | 4 | Unseen templates S-RRR-16 1.00 (160), both; decided H-general | SUPPORTED | CL14 (M1) | |
| T1.12 | 4 | Natural text S-RRR-16 1.00 [0.99, 1.00] (240), both; decided H-natural | SUPPORTED | CL17 | |
| T1.13 | 4 | Natural text C1 R2 0.00 [0, 0.005] (720), both; decided H-natural | SUPPORTED | CL17 | |
| T1.14 | 4 | Constant steering vector R1 0.00 (160), both; confirmed H-cancel | SUPPORTED | CL20 | |
| T1.15 | 4 | Readout-indexed steering R2N 1.00 (160), both; confirmed H-state-aware | SUPPORTED | CL20 | |
| T1.16 | 4 | LoReFT one-step CE R2 0.04 [0.03, 0.06] / 0.00 (480); confirmed H-objective | SUPPORTED | CL21 | |
| T1.17 | 4 | Decode and re-encode R2N 1.00 [0.977, 1] † (160), both; reference | SUPPORTED | CL28 | The ledger interval is Wilson [0.98, 1.00]; it agrees numerically. |
| T1.18 | 4 | Binding R30 (8 seeds) 0.74 [0.72, 0.75] (1,280); decided H-slow-decay | SUPPORTED | CL13 | |
| T1.19 | 4 | Binding R100 0.01 [0.01, 0.02] (1,280); decided H-slow-decay | SUPPORTED | CL13 | |
| T1.20 | 4 | Caption: "Main results, month, template 0 unless stated, pooled over the worlds and seeds ...; Status: confirmed ..., decided ..., gate or reference" | SUPPORTED | CL1–CL28 ST notes | |

### Section 4, Table 2 (p. 5)

| # | page | row | verdict | ledger source | note |
|---|---|---|---|---|---|
| T2.1 | 5 | C1, BART: R1 1.00, R2 0.00, R2N 0.00, D 1.00; 1,600, 2 cells, 10 seeds | UNSUPPORTED | CL24 | R2, n and cells match the five further seeds (800 + 800). R1 = 1.00 and D = 1.00 for these seeds are not in the ledger. |
| T2.2 | 5 | C1, T5Gemma: R1 1.00, R2 0.00, D 1.00; 800, 1, 5 | UNSUPPORTED | CL24 | Same as T2.1. |
| T2.3 | 5 | CV (C1 setting), BART: R1 0.53 [0.52, 0.54] (0.00–1.00), D 0.61 [0.60, 0.63] (0.00–1.00); 3,840 | UNSUPPORTED | CL29 | The pooled R1 and D are not in the ledger. The ranges agree with CL29 (plus ≤ 0.19, minus 1.00; D range 0.00–1.00). |
| T2.4 | 5 | CV (C1 setting), T5Gemma: R1 0.05 [0.04, 0.06] (0.00–0.38), D 0.05 (0.00–0.39) | UNSUPPORTED | CL29 | The ranges match (0.38, 0.39), but the pooled values are not in the ledger. |
| T2.5 | 5 | CV-best, BART: R1 1.00 (0.99–1.00), R2 0.00, D 1.00; 1,920, 2, 6 | SUPPORTED | CL29 | |
| T2.6 | 5 | CV-best, T5Gemma | SUPPORTED | CL29 | |
| T2.7 | 5 | LoReFT-C1, BART: R2 0.06 [0.04, 0.07] (0.00–0.21), D 1.00; 960 | SUPPORTED | CL21 (pooled) | |
| T2.8 | 5 | LoReFT-C1, T5Gemma | SUPPORTED | CL21 | |
| T2.9 | 5 | Full-rank, BART: D 0.97 [0.96, 0.98] (0.89–1.00) | SUPPORTED | CL21 (FullD pooled); CapRtwo 0.01 | |
| T2.10 | 5 | Full-rank, T5Gemma: R2 0.00 [0.00, 0.01] (0.00–0.01), D 1.00 | SUPPORTED | CL21 | |
| T2.11 | 5 | MLP, BART: D 1.00 | SUPPORTED | CL21 | |
| T2.12 | 5 | MLP, T5Gemma: D 1.00 | SUPPORTED | CL21 | |
| T2.13 | 5 | TFcyc, BART | SUPPORTED | CL30 (R1 ≥ 0.97, R2 0.00, D ≥ 0.97) | |
| T2.14 | 5 | TFcyc, T5Gemma: R1 1.00 (0.99–1.00) | SUPPORTED | CL30 | |
| T2.15 | 5 | TFinv, BART: R1 1.00 [0.99, 1.00] (0.97–1.00) | SUPPORTED | CL30 | |
| T2.16 | 5 | TFinv, T5Gemma | SUPPORTED | CL30 | |
| T2.17 | 5 | TFcycU, BART: "target not learned (0 of 6 seeds admitted)" | SUPPORTED | CL30 | |
| T2.18 | 5 | TFcycU, T5Gemma: R1 0.99 (0.95–1.00), R2 0.99 (0.95–1.00), R2N 0.00, D 0.99; 1,280, 2, 4 | SUPPORTED | CL30, CL36 | |
| T2.19 | 5 | ORD-C1, both: R1 1.00, R2 0.00, R6 0.00, D 1.00; 1,080, 1, 3 | SUPPORTED | CL33 | |
| T2.20 | 5 | Caption: "Editors trained through the decoder, month unless stated, pooled over worlds, seeds and cells ..." | UNSUPPORTED | CL21 st3 notes ("pooled over worlds, seeds, both domains"); CL24 | The 2-cell rows pool weekday and month, so "month unless stated" contradicts the ledger. This also makes Table 2's BART LoReFT 0.06 look inconsistent with the text's "on month ... 0.04" (4.8). |

### Section 5 (What composable edits preserve: the slot's state code, incl. Figures 2–3)

| # | page | sentence | verdict | ledger source | note |
|---|---|---|---|---|---|
| 5.1 | 5 | "The one-step change of plane k is s_k ∝ a_k sin(πk/N) ..., so s_1 is the smallest only if no other plane has a much smaller amplitude (Proposition 2(c))." | SUPPORTED | THEORY | |
| 5.2 | 5 | "Measured, s1 is the smallest in 13 of 13 ... (6 of 6 in a locked test, 7 of 7 exploratory) and in both domains of a second locked test at 9B–9B, whereas a1 is the largest in only 8 of 11 cells, so the locked test failed on its amplitude condition." | SUPPORTED | CL7; predictions_all v4/V0 failed; v8 G4 confirmed | |
| 5.3 | 6 | "For an ideal code, an affine map ... needs rank at least ... N−1 when all harmonics are present (Proposition 1 ...)." | SUPPORTED | THEORY (P1 9 of 9) | |
| 5.4 | 6 | "Fitted on the slot alone, closed-form operators compose at rank N−1 and fail one rank below in all 8 ... (at rank N−2 at most 0.17; ...; descriptive)." | SUPPORTED | CL31 | |
| 5.5 | 6 | "r⋆ is 12 for hour and 8 for compass8 on BART-base, and 13, 32 and 16 for month, hour and compass8 on T5Gemma." | SUPPORTED | CL31 | |
| 5.6 | 6 | "In 4 of the 5 combinations ..., the slot-only operator composes at N−1 while the full-sequence one fails there (decided; on T5Gemma month ... 0.55, so that test is mixed)." | SUPPORTED | CL31; predictions_all RK | The locked rule's failure bound was 0.50, not the 20% of Section 3. |
| 5.7 | 6 | "The extra rank is spent on fitting the context ... (locked; 4 of 5 combinations): ... still fails (one-way R2N ≤ 0.10), while the same fit with the slot weighted ... composes in all 5 (R2N = 1.00; descriptive)." | SUPPORTED | CL41 | |
| 5.8 | 6 | "On T5Gemma month the full-sequence fit already captures much of the code at N−1 (0.59 and 0.67 ...), so that combination is mixed." | SUPPORTED | CL41; predictions_all FA/t5/month mixed | |
| 5.9 | 6 | "When rank is short, a least-squares fit ... retains the fundamental least (Proposition 2)." | SUPPORTED | THEORY, CL32 | |
| 5.10 | 6 | "We preregistered this ... and it held in all 5 combinations: the fit retains 0.12–0.89 of the fundamental's one-step change and at least 0.53 of every other plane's." | SUPPORTED | CL32 | The ranges overlap across combinations (0.89 > 0.53); the locked claim is per combination. |
| 5.11 | 6 | "...FF-r repairs the full-sequence operator in the 4 locked T5Gemma cells (from at most 0.61 to 1.00), cells we chose because an earlier exploratory run had shown the repair there; on the other 4 cells ... at most 0.45" | SUPPORTED | CL10 | |
| 5.12 | 6 | "...with equal weights and amplitudes it never appears for N ≥ 9." | UNSUPPORTED | THEORY (Prop. 3: 300 trials, 131 patterns only) | The N ≥ 9 bound is not in the materials. |
| 5.13 | 6 | "We locked both halves before the confirmation runs." | SUPPORTED | CL5, CL12 | |
| 5.14 | 6 | "The frozen-fundamental half held in all 8 locked cells (... 0.00 and 0.00, alternating 1.00 and 0.91), on natural text with BART-base and on weekday at 9B–9B." | SUPPORTED | CL5 | |
| 5.15 | 6 | "It failed in three places: on T5Gemma natural text and 9B–9B month, whose one-way conditions had been removed before the lock (observed 0.31 and 0.48), and on unseen templates ... weekday (0.78 ...)." | SUPPORTED | CL5, CL14 | After the removal, the locked outcomes for v8 N4/t5 and G3/month are "confirmed". The text judges by the original thresholds and says so. |
| 5.16 | 6 | "The mirror half was mixed: it held in 6 of the 8 locked cells and fell short on hour on both backbones." | SUPPORTED | CL12 | |
| 5.17 | 6 | "...scrambling ... still gives composable closed-form operators in 10 of 10 cells, at a different rank (16 for scrambled month; a locked prediction that the natural order helps at rank N−2 failed ...)." | SUPPORTED | CL11; v2/R3 failed | |
| 5.18 | 6 | "Editors that compose keep the slot near the gold code on every plane (descriptive; Appendix D)." | SUPPORTED | CL35 | |
| 5.19 | 6 | "...its slowest plane is the one a short chain does not test and a rank-limited fit retains least." | SUPPORTED | CL7, CL32, CL5 | |
| F2 | 7 | Fig. 2 caption: "One-way R2N against the rank for closed-form operators fitted on all tokens (RRR-r) or on the slot only (S-RRR-r) ...; All eight panels: Figure 5." | SUPPORTED | CL31 (8 combinations) | The plotted values cannot be checked against the ledger. |
| F3 | 7 | Fig. 3 caption: "Freezing the fundamental and freezing every other plane give mirror-image curves on both backbones (month)." | SUPPORTED | CL5, CL12 | |

### Section 6 (Detecting instruction writes and predicting composition, incl. Figure 4)

| # | page | sentence | verdict | ledger source | note |
|---|---|---|---|---|---|
| 6.1 | 6 | "In the locked tests of all rounds, every decoder-trained cell had D ≥ 0.5 and failed, and every state-supervised cell had D ≤ 0.2 ...: the smallest D over the 66 ... 1.00 [0.98, 1.00], the largest over the 82 ... 0.00 [0.00, 0.02], and the separation held in all 24 editor cells at 9B–9B." | SCOPE | CL9 (v5 L3 cells; Wilson intervals), CL18 (24) | The numbers match, but they cover v5 L3 and v8 G5, not all rounds. Locked v10 CV cells at C1's setting (trained through the decoder) have D down to 0.00 (T5Gemma max 0.39; CL29). Locked v11 PC cells (CE + probe) have D ≤ 0.02 at β = 10 (CL39). |
| 6.2 | 6 | "The instruction writers added later ... have D ≥ 0.95 on all 132 of their (cell, path) pairs." | SUPPORTED | CL36 | |
| 6.3 | 6 | "Used as a rule on the full grid of one round (descriptive), D ≥ 0.5 flags 33 of the 33 cells ... and none of the 165 closed-form, state-supervised and frozen-plane cells." | SUPPORTED | CL36 | |
| 6.4 | 6 | "D is not a certificate of composition: 92 of the 157 cells with D ≤ 0.2 do not compose." | SUPPORTED | CL36 | |
| 6.5 | 6 | "...all 41 cells of editors trained with the state target have D ≤ 0.2, and 13 of them do not compose; the editors trained with a probe's label have D ≤ 0.02 at β = 10, and none composes" | SUPPORTED | CL36, CL39 | |
| 6.6 | 6 | Heading: "The check does not depend on the readout." | SCOPE | CL44; predictions_all DX ×3 | This matches CL44's statement, but one of the three locked DX tests (D_re) was decided "depends on the readout", against expectation. |
| 6.7 | 6 | "On the same grid (locked), a linear probe or equal plane weights ... flag all 33 decoder-trained cells and 3 and 2 of the 165 others (AUROC 1.00)." | SUPPORTED | CL44; DX/D_probe and D_equal (H-dx-robust) | |
| 6.8 | 7 | "Without any readout (Dre ...), all 33 and 20 others are flagged, so that test failed (AUROC 0.97), although the median ratios ... do not overlap (0.50–0.73 against 1.19–3.62; post hoc)." | STATUS | CL44; predictions_all DX/D_re | The numbers match. The locked outcome is "decided" (verdict "depends on the readout", against expectation), not "failed". |
| 6.9 | 7 | "Over all closed-form and state-supervised cells, the prediction agrees ... 0.931 [0.928, 0.934] ... (n = 46,080) and 0.959 [0.956, 0.962] ... (n = 33,120), against 0.630 and 0.641 ..., and 0.967 and 0.939 on natural text." | SUPPORTED | CL8 (ST), CL17 | The population is the v5 L non-CE cells. |
| 6.10 | 7 | "A linear probe on clean slot encodings does as well (within 0.004 on four populations), so the plane weights are not what makes it work." | SUPPORTED | CL34 (descriptive) | On the fifth population (9B–9B) the probe is better by 0.016. The number is unlabelled descriptive. |
| 6.11 | 7 | "A baseline that predicts from the success rate of the same cell's dev chains comes within 0.005–0.055, so most of the gain over the step-1 rule is at the level of whole cells." | SUPPORTED | CL34 (gap to step-1 rule 0.30–0.33) | The number is unlabelled descriptive. |
| 6.12 | 7 | "...6,601 worlds predicted to compose that did not, against 2,656 the other way, and 482 against 27 on T5Gemma's unseen templates" | SUPPORTED | CL15 | |
| 6.13 | 7 | "An editor that passes it can still fail later, so whether it composes has to be checked by decoding chains over a full cycle, one-way and alternating, and longer than any horizon ..." | SUPPORTED | CL36, CL3, CL39, CL43 | |
| F4 | 7 | Fig. 4 caption/legend: "...in the locked tests: decoder-trained and state-supervised editors are completely separated." CE family (66 cells), state-supervised family (82 cells) | SUPPORTED | CL9 | The population is v5 L3 (see 6.1). |

### Section 7 (Scope)

| # | page | sentence | verdict | ledger source | note |
|---|---|---|---|---|---|
| 7.1 | 7–8 | "On 240 WikiText-103 sentences ..., the slot-only operator composes (1.00 [0.99, 1.00] ..., 1.00 [0.99, 1.00] ...), C1 again writes instructions (step-1 success 0.96 and 1.00, R2 = 0.00 on both, n = 720, D ≥ 0.97), and the latent prediction holds." | SUPPORTED | CL17 | |
| 7.2 | 8 | "Under its original threshold the freeze test holds on BART-base and fails on T5Gemma" | SUPPORTED | CL17, CL5 (0.31) | |
| 7.3 | 8 | "On T5Gemma 9B–9B, four of six locked tests hold ... under the original thresholds, five of six after the removal of one condition: instruction writes (R2 = 0.00; D separating all 24 editor cells), the spectrum, the latent prediction (0.929 against 0.603 ...) and composition of C3-U4 (1.00)." | SUPPORTED | CL18; predictions_all v8 G1–G6, Q25 | |
| 7.4 | 8 | "The freeze test fails on month under its original threshold (0.48), and so does the rank test: rank 11 composes ..., but operators below it do not all fail (RRR-9 0.62, RRR-10 0.17)." | SUPPORTED | CL18, CL5 | |
| 7.5 | 8 | "Smaller sizes repeat the weekday picture (exploratory, Table 13)." | UNSUPPORTED | CL18 ladder; CL31 | The ledger's ladder entries are month only (L-L month 0.86; r* > 16). No smaller-size weekday result is in the materials. |
| 7.6 | 8 | "On templates never seen ..., the slot-only operator composes and C1 transfers less" | SUPPORTED | CL14 | |
| 7.7 | 8 | "The locked verdict is mixed: the latent prediction over-estimates on T5Gemma (category accuracy 0.75) and the frozen-fundamental test missed its alternating threshold on weekday." | SUPPORTED | CL14; v6 M3/M4 | |
| 7.8 | 8 | "Alternating chains accumulate more drift ... (confirmed), but the first-order account of Remark 1 failed its locked tests." | SUPPORTED | CL16 (A1 confirmed; A2, A3 failed) | The ledger calls it proposition 4. |
| 7.9 | 8 | "In the residual stream of Gemma 2 2B ..., every locked test held on weekday: ... rank 6 composes (1.00), ... (0.00) ... (1.00), ... (R2 = 0.07, D = 0.84), ... (1.00), ... 0.992 ... against 0.644 ..." | SUPPORTED | CL25 | |
| 7.10 | 8 | "4 models of other families failed our tokenization or exact-repetition gates and two could not be run (Appendix D), so this evidence rests on one model and one domain." | UNSUPPORTED | CL25 (OtherModels note) | The 4 matches. The ledger names one model that could not be run (Mistral-7B, disk quota), not two. |
| 7.11 | 8 | "Edits that must look content up elsewhere in the sentence did not compose." | SUPPORTED | CL13 | |
| 7.12 | 8 | "...survives 30 steps on 5 of eight seeds but decays by 100 steps on all of them (R100 = 0.01 [0.01, 0.02], n = 1,280)." | SUPPORTED | CL13 | |
| 7.13 | 8 | "An editor given oracle routing also decays by 30 steps (median R30 = 0.04)" | SUPPORTED | CL13 | |
| 7.14 | 8 | "States are single tokens and the decoder reconstructs the sentence; natural text covers months only." | SUPPORTED | CL17 | |
| 7.15 | 8 | "...with beam search (width 4) C1 still fails at the second step (R2 ≤ 0.006) and RRR-16 still composes, but one C3-U4 cell falls from 0.906 to 0.887 (3 of 160 worlds), so the locked test records a dependence on the decoding strategy." | SUPPORTED | CL43 (beam 4 in zh statement); predictions_all DS (decided, against expectation) | |
| 7.16 | 8 | "The main trained-editor results rest on eight seeds in 3 combinations and the binding results on eight seeds; the rest use three seeds, except T5Gemma TFcycU on month (one admitted seed) and the slot readouts of Section 4 (one seed)." | SUPPORTED | CL24, CL13, CL30, CL2 | The CONS seed count is not in the ledger. |

### Section 8 (Conclusion)

| # | page | sentence | verdict | ledger source | note |
|---|---|---|---|---|---|
| 8.1 | 8 | "An edit of encoder representations that decodes correctly after one step need not compose." | SUPPORTED | CL1 | |
| 8.2 | 8 | "In every form we tested, editors trained through the decoder write an instruction ..., over one step or several and with closure or inverse constraints; ... adding a probe's label of the target state does not make chains compose." | SUPPORTED | CL2, CL3, CL21, CL29, CL30, CL42, CL39 | |
| 8.3 | 8 | "Editors that compose move the slot along its code, and editors of different attributes that do so compose with each other: on the slot an exact closed-form step needs rank N−1 ..., and operators fitted on all tokens spend rank on the context and, short of it, retain least the fundamental" | SCOPE | CL40, CL31, CL41, CL32 | Same issue as A4: the slot result is descriptive, and the context fit was decided in 4 of 5 with T5Gemma month mixed. |
| 8.4 | 8 | "First, decoding one step is the wrong acceptance test ...; compared with a readout of the slot, one decoded step reveals instruction writes, but only chains over a full cycle ... show composition." | SUPPORTED | CL1, CL9, CL36, CL44 | |
| 8.5 | 8 | "Second, the objective decides what is written: targets that encode the next state gave trained editors that compose, a probe's label and algebraic constraints did not" | SCOPE | CL4, CL24; CL36; CL21; CL43; CL46 | State targets did not always give composing editors: 13 of 41 state-target cells do not compose (CL36); LoReFT-C3U4 gives 0.00 on T5Gemma month (CL21); the minus path composes in 10 of 15 further-seed cells (CL43); the DR target failed (CL46). Section 4 itself says "the form can matter". |
| 8.6 | 8 | "Third, no constant steering vector writes states, so steering a variable that will be edited again needs a write that depends on the current state." | SUPPORTED | CL20, CL29 | |
| 8.7 | 8 | "Fourth, when rank is scarce, check the fundamental: its loss shows only at large displacements." | SUPPORTED | CL5, CL10, CL32 | |
| 8.8 | 8 | "Appendix A lists every locked prediction, the 5 removed or demoted conditions that would not have been met, and every expectation that failed." | SUPPORTED | CL37 (NotMet 5) | |

## (c) Problems that most need the authors' attention (ranked)

1. **The expectation bookkeeping contradicts predictions_all.json (p. 3, Section 3; UNSUPPORTED).** The paper says: "Only the tenth round's plan stated the expected outcome of every test; counting ..., 43 of the 101 decided tests went as expected, 9 against, and 49 had no recorded expectation." In predictions_all.json, 9 of the 37 tenth-round entries have expected = "none" (TFcycU ×4, RK ×5), including all 6 tenth-round decided entries (all classed "no expectation"). Round 1 is the only round with an expectation for every entry. The counts 43/9/49 of 101 are correct, but they cover all 11 rounds, including the 36 decided v11 entries (24 as expected, 4 against, 8 none). The following sentence then counts v11 again on a different basis (43 locked tests including mixed). The scope of each count should be stated, and the "only the tenth round" premise should be removed or corrected.

2. **The step-1 detection claim is stated more broadly than the ledger supports (p. 1 Abstract; p. 2 Section 1; p. 6 Section 6; SCOPE).** The abstract says "...flags every decoder-trained editor that takes the step, with each readout we tried". Section 1 says "flags every decoder-trained editor that takes the decoded step (33 of 33 cells)". Section 6 says "In the locked tests of all rounds, every decoder-trained cell had D ≥ 0.5 and failed".
   - The 66/82 separation comes from v5 L3 (+ v8 G5) (CL9).
   - The 33/33 and 0/165 come from one round's grid and are descriptive (CL36).
   - The v11 PC editors are trained through the decoder (C1's CE + β·probe), take the step (R1 min 1.00) and have D ≤ 0.02 at β = 10 (CL39), so they are not flagged.
   - The locked v10 CV cells at C1's setting have D as low as 0.00 (T5Gemma max 0.39; CL29).

   Section 6 itself lists the PC case as a gap, so the abstract and introduction should restrict the claim, for example to "CE-only editors", "instruction writers" or "the cells of one round", and Section 6's "all rounds" should be scoped.

3. **The DX readout test is reported with the wrong status, under a heading that contradicts its verdict (p. 6–7, Section 6; STATUS + SCOPE).** The text says: "...all 33 and 20 others are flagged, so that test failed (AUROC 0.97)". In predictions_all, DX/D_re is outcome "decided", verdict "depends on the readout" (against expectation), not "failed". The heading "The check does not depend on the readout" states the opposite of that locked verdict. CL44 supports the heading only for the linear probe and equal weights.

4. **A failed locked prediction is omitted where a sentence implies the opposite (p. 3, Section 4; SCOPE).** The text says: "...as does the base operator in each of the ten single-template backbone–domain combinations tested (one-way R2N = 1.00)." The ten are v5 G5-0's combinations. On number words (v10), the locked prediction ORD/t5/ORD_state/RRR16 failed (R6 = 0.00; CL33), and the full-sequence fit fails there too (CL41 OrdFullMax 0.00). Neither appears in Sections 3–8; Section 4's number-word sentence mentions only C1 and C3-U4.

5. **The Table 2 caption contradicts the ledger, and four rows have no ledger entries (p. 5; UNSUPPORTED).**
   - The caption says "month unless stated", but the ledger says the Table 2 values are "pooled over worlds, seeds, both domains" (CL21 st3 notes), and the 2-cell rows are weekday + month. This is why Table 2's BART LoReFT R2 (0.06) differs from the text's "on month ... 0.04".
   - These values are not in FACTS.md or claims.yaml:
     - the C1 rows' R1 = 1.00 and D = 1.00 for the five further seeds;
     - the CV (C1 setting) pooled R1 0.53 [0.52, 0.54] and 0.05 [0.04, 0.06];
     - the CV (C1 setting) pooled D 0.61 [0.60, 0.63] and 0.05.

6. **The PC paragraph's status labels and wording (p. 4, Section 4; STATUS).** "...R2N is 0.00 for all 63 editors ... (locked)" includes 9 PC-only-U4 editors, which have no locked prediction (CL39 marks them descriptive). Separately, "so these are not instruction writes in the sense of Section 6" sits beside locked verdicts named H-label-instr: 12 of 18 PC cells were decided H-label-instr and 6 are mixed (predictions_all). The terms should be reconciled, or the locked verdict names reported, so readers checking Appendix A are not confused.

7. **The introduction overgeneralises the cycling mechanism (p. 1, Section 1; SCOPE).** The text says "...closure or inverse constraints without a target encoding are satisfied by cycling an instruction." Cycling is shown only for the closure editors (s_k 0.003). The inverse editor drifts away from the source (median s_k 1.07 against a chord of 1.41; CL35). Section 4 says it correctly ("The closure editors ...").

8. **The claims that state targets suffice need their exceptions (p. 8 Conclusion; p. 5 Section 4; SCOPE).**
   - The conclusion says "targets that encode the next state gave trained editors that compose". This omits 13 of 41 state-target cells that do not compose (CL36), LoReFT-C3U4 on T5Gemma month (0.00, CL21), the minus path composing in only 10 of 15 further-seed cells (CL43), and the failed DR unit (CL46).
   - The DR unit (failed; both verdicts against expectation) appears in Sections 3–8 only as "its optional unit added 2 more against". Its result is not stated, even though "Every editor that composed was given clean encodings" (p. 5) leaves open how the T5Gemma DR editors fit: they composed on the plus path (min 1.00) and on the minus path in 1 of 3 seeds.

9. **The protocol description is broader than the ledger (p. 3, Section 3; SCOPE).** The text says "In each, predictions, thresholds and decision rules were committed before any confirmation world was decoded; confirmation worlds were freshly generated and deduplicated against earlier renders". The ledger records 2–12% reuse of round-1 train/dev text among round-2 confirmation worlds (META CLmetaReuseMin/Max, v3 audit). The DR unit's operational choices were written after the lock (CL46). Also, "Results that were not locked are labelled exploratory or descriptive" is not followed throughout: the null 0.014–0.025 (CL26), the PC energy 0.30 (CL45) and the CL34 numbers in Section 6 carry no label.

10. **The rank/context and CONS summaries are unqualified (p. 1 Abstract; p. 2 Section 1; p. 8 Conclusion; SCOPE).**
    - "operators fitted on all tokens spend rank on the context" was decided in 4 of 5 combinations, with T5Gemma month mixed (CL41). The slot result N−1 is descriptive (CL31). Only the fundamental sacrifice is the 5-of-5 preregistered result (CL32).
    - "instruction writes fail as soon as an attribute is edited again" (p. 1): on BART, only 0.11–0.21 of C1 chains survive the first edit of each attribute (CL40), so most fail earlier.

11. **Two counts in Section 7 lack ledger support (p. 8; UNSUPPORTED).**
    - "4 models of other families failed ... and two could not be run": the ledger names one model that could not be run (Mistral-7B; CL25).
    - "Smaller sizes repeat the weekday picture (exploratory, Table 13)": the ledger's ladder entries are month only (CL18, CL31).

12. **Thresholds and interval types in Section 3 are not in the ledger or conflict with it (p. 3; UNSUPPORTED / SCOPE).**
    - "fails if it is at most 20%": the 20% bound is not in the ledger, and the locked RK rule behind Section 5's "fails there (decided)" used ≤ 0.50 (CLthirtyoneRuleBound).
    - "D ≥ 0.5 an instruction write": the 0.5 bound is not in the ledger.
    - "Intervals are 95% world-cluster bootstraps, exact (Clopper–Pearson) ...": the D intervals quoted in Section 6 ([0.98, 1.00], [0.00, 0.02]) are Wilson intervals in the ledger (CL9).

13. **Minor wording (SCOPE / UNSUPPORTED).**
    - p. 4, "in none of the 10 combinations with an admitted editor": these are 10 (objective, backbone, domain) cells over 4 backbone–domain combinations (CL30).
    - p. 6, "with equal weights and amplitudes it never appears for N ≥ 9": not in the materials (THEORY lists only Prop. 3 trial counts).
    - p. 3, "3 of them removed outright after a latent simulation on dev": the dev-simulation reason is recorded only for the LoReFT-C3U4 drop (CL21), not for the two v8 freeze drops (CL5).


## 2026-12-07，第五轮对抗审稿

- **对象**：`cc/round11` 上 B35–B38 完成后的提交（lead/round10 加 v12 台账），tectonic 编译，75 页。
- **方式**：按 LEAD_ROUND10 第 3 节 B39，做法同第四轮（LEAD_ROUND8 第 8 节）。开三个冷启动的 general-purpose 子代理，没看过写作过程，各自只拿 `paper/local_review/round5/` 下自己那一份副本，并被要求不打开仓库里的任何其他文件，不装任何包。
  1. **审稿**（`review/`）：
     - **材料**：`paper.pdf` 与 `REQUIREMENTS.md`。后者包括：
       - 前四轮的审稿表与必查项 a(i)–a(iv)；
       - 第四轮 M1–M7 的原文，照录本文件第四轮审稿的 "Major comments"；
       - 第五轮的新要求：ICML 2027 第一阶段、第十二轮各单元（WS、MP、DXP、CONS2）的设计与报告、"违背预期"部分是否如实写出、篇幅；
       - LEAD_ROUND10 B39 的两个问题：热启动是否回答了"目标还是路径"；WS 编辑器第一步 D = 0 而链断，正文是否如实限定。
     - **打分**：仍用 1–10。
  2. **数学核对**（`math/`）：
     - **材料**：只拿 `C_theory.tex`，11 个 `\CLtheory…` 数值宏替换成取值，此外没有任何改动。
     - **数值检查**：在 defq 上用 srun 跑了 4 个只用 CPU 的脚本，在会话 scratchpad 的 `round5_math/` 里。
  3. **论断审计**（`audit/`）：
     - **材料**：`paper.pdf`、`FACTS.md`、`claims.yaml`、`predictions_all.json`。
     - **范围**：摘要、引言、第 3–8 节中带数字或比较的句子，含图表标题与表 1、表 2 的各行；第十二轮的句子全部覆盖。
     - **判定**：SUPPORTED、SCOPE、STATUS 或 UNSUPPORTED。
- **限制**：
  - 三个子代理都用 `.venv` 里现成的 pypdf、numpy、scipy、yaml，经 srun 在 defq 上运行，没有安装任何软件包。已核对 scratchpad 的 `round5_review/`、`round5_math/`、`round5_audit/`：没有 venv、pyvenv.cfg、site-packages 或 wheel。
  - 集群上没有 PDF 光栅化工具，审稿人看不到曲线，它在文中注明了。
  - 三份报告都是子代理交回的全文，没有写成文件。数学核对与论断审计中的会话 scratchpad 绝对路径缩写为 "the session scratchpad `round5_…/`"，除此之外未改一字。
- **结论**：
  - **审稿**：6/10（weak accept），置信度 4/5。前四轮分别是 3、4、5、6。
    - **第一阶段**：不会被筛掉。AI Disclosure 中的占位 "[v11: authors to confirm the wording.]" 仍在，应删除。
    - **第四轮 M1–M7**：M1、M2、M4、M6 已解决；M3、M5、M7 部分解决。
    - **B39 问题 1**（热启动是否回答"目标还是路径"）：部分回答。审稿人认为 "so the objective, not only the path, decides what is written" 说过了头。缺：起点与终点的损失值；C3-U4 热启动作为正对照；β 未报告；只有 PC1、只有 month。
    - **B39 问题 2**（D = 0 而链断是否如实限定）：摘要、引言、第 6 节 D 段与结论都如实写了。以下各处仍把 D 当作检测器：
      - 第 6 节 "Using the two checks"（"tells whether an editor writes instructions"）；
      - 两处标题；
      - 第 3 节 "D ≤ 0.2 a state write"；
      - claim 表的 CL9、CL36；
      - "92 of 157"，没有计入 PC 与 WS。
    - **新的主要意见 M1–M8**：
      - M1：标题与"指令 / 状态"二分已不符合 WS 的证据。WS-C1 的 D = 0，但写入不在平面内；WS-TFcyc 按第 3 节的定义算 decoder-trained，单向组合。
      - M2：WS 没有完全回答 M5（见问题 1）。
      - M3：D 的限定不一致（见问题 2）。
      - M4：潜空间筛查在 WS-C1 上漏判（10/48），引言只报成功，与 CL15 "decoder reads the state from the slot only" 冲突。
      - M5：CONS2 中 C3-U4 读取接近随机，只在附录；读取器缺对照；"either direction" 只覆盖了一种混合方向；附录 G 仍写着 "did not run minus or mixed steps"。
      - M6：MP 与 DXP 是对已解码链的再分析，前瞻性弱于第 3 节的说法；DXP 的 probe 可能就是 P_fit。
      - M7：2N 的建议没有在更长链上验证。
      - M8：残留的 v11 文字（附录 A "v1–v11"、"G2-0 to G11-0"、GPU 列表到第十一轮）；附录没有 F；正文 62 与表 4 的 63 口径不一致。
  - **数学**：
    - 引理 1、命题 1–3 与 "When the signature appears" 成立，数值检查全部通过。
    - Remark 1 第 205–206 行 "so does every minimizer of Proposition 2, whose range lies in S" 有误：只对 A e = 0 的极小元（例如最小范数解）成立，与本文第 79–83 行相矛盾。
    - 其余是细化：
      - 命题 3(c)(f) 可写为非严格不等式，以覆盖 N = 6 的平局；
      - 第 133 行 "ceiling" 只是冻结平面的取值；
      - 命题 1 应写明循环（wrap）假设；
      - 第 83 行 "ridge fit (A=0)" 应为最小范数解。
  - **论断审计**：138 项。SUPPORTED 111、SCOPE 22、STATUS 4、UNSUPPORTED 1。
    - 所有数字与 FACTS.md 一致，问题都在状态、范围与遗漏上。
    - STATUS 4 项：摘要与结论把 TFcyc 的 mixed 写成 "leave"；第 3 节的预注册表述与 MP、DXP、门槛不合；WS 筛查只标 "descriptive"，没标 "post hoc"。
    - UNSUPPORTED 1 项：表 1 的 C3-U4 minus 0.80 没有台账宏。
- **正文未改**。三份原文照录在下面，由负责人逐条决定如何回应。

### Claude 的核实备注（只陈述事实，不是回应）

1. **审稿 M6（DXP 的 probe 是否就是 P_fit）**：
   - `experiments/composability_mechanisms_v11/dxp.py` 用 `lib11.probe(bb, d)`：多项逻辑回归，拟合在 train 划分的干净槽位向量上，C 按 world 5 折交叉验证选。
   - PC 训练用的 P_fit 是 `lib11.probe_params(bb, d, 'train', 'dev')`。文档写明是同一配方（v9 A.5 / v10 PB），拟合在同一 train 划分上。
   - 因此两者是同一数据、同一配方得到的探针。
2. **审稿 M2 第 3 点（WS 的 β）**：
   - `lib12.py` 中 `TF_BETA10` 为 BART TFcyc 0.1、TFinv 1.0，T5Gemma TFcyc 1.0、TFinv 10.0，取自第十轮的选择。
   - `PC_BETA12 = 1.0`。
   - 正文与表 15 没有给出这些值。
3. **审计 T1-5（表 1 C3-U4 minus 0.80）**：
   - 该值由 `scripts/table1.py` 读自 `generated/c3u4_minus_v5.json`，由 `scripts/c3u4_minus_v5.py` 生成（LEAD_ROUND9 B26）。
   - `numbers.tex` 与 `claims.yaml` 中没有对应的宏。
4. **审计 (c)1 与审稿 M6（MP 总体）**：`claims.yaml` CL48 的 nature 原文是 "the locked population was amended before any prediction was computed; the inventory is descriptive"。审计把它读成"锁定后修改"，台账原文并没有说是在锁定之后。
5. **审计 6-16（WS 筛查只标 descriptive）**：
   - 正文 `sections/06_detection.tex` 第 53 行附近用了 `\CLfortysevenScreenFail` 与 `\CLfortysevenScreenPredOk`，标注是 "descriptive"。
   - 台账 CL47 的 note 是 "post hoc, descriptive"（B37）。
6. **审稿 M8 与 M5（残留的 v11 文字）**：都在负责人的 `sections/*.tex` 中，本轮按规定没有改动：
   - `A_protocol.tex` 第 4 行 "labelled v1--v11"，第 30 行 "gates G2-0 to G11-0"；
   - `D_implementation.tex` 第 222 行 GPU 列表只到 `\CLmetaGpuVeleven`（`\CLmetaGpuVtwelve` = 6.00 已定义）；
   - `09_statements.tex` 第 13 行的 `\vXI{authors to confirm the wording.}`；
   - `G_analyses.tex` 第 110 行 "we did not run minus or mixed steps, or $2N$ steps per attribute"。这一段描述的是第十一轮的 CONS 单元（CL40），不是第十二轮的 CONS2。
7. **数学 Remark 1**：`sections/C_theory.tex` 第 205–206 行原文为 "...minimizer of Proposition~2, whose range lies in $S$; such minimizers cannot themselves create errors $B_\pm$..."；第 83 行为 "such as a minimum-norm or ridge fit ($A=0$)"。
8. **审稿 M8（62 与 63）**：
   - 表 4 的 v12 行共 63 项：1 个门槛 G12_0（confirmed）、32 项 as expected、9 项 against、18 项 none、3 项 mixed。
   - 正文的 62 不计门槛，并把 2 个 TFcyc mixed 计入 against、1 个 CONS2 mixed 计入 none（审计 S3-10 也复算了这一点）。

### 审稿原文（照录）

*How I read the PDF: I extracted the text of all 75 pages with pypdf, run through `srun` on the defq partition. I had no way to render pages, so I could not see the plotted curves (Figures 1b, 2–12). For those I judged from the captions, the axis text and the body. Page numbers below are the PDF's page numbers.*

# Review: "Decodable Is Not Composable: Decoder-Trained Edits of Encoder Representations Write Instructions, Not States" (ICML 2027, round 5)

## 1. Summary

The paper asks whether edits of encoder states compose: applied k times, does an edit move a single-token attribute (weekday, month, hour, number word, …) by k steps? The setting is frozen encoder–decoder models that reconstruct the sentence (BART-base, T5Gemma 2B–2B; 9B–9B and smaller sizes as checks), plus one decoder-only model on weekday.

- **Main finding.** Editors trained with the one-step decoder cross-entropy pass the one-step test but write an "instruction" that the decoder carries out, while the slot still reads as the source state. Their chains break at step 2, or just past the training horizon for unrolled training. This holds across editor forms (low-rank, full-rank, MLP, LoReFT, a single optimised vector), for closure and inverse constraints without a target, and for a frozen-probe label target (PC).
- **What composes.** Closed-form operators fitted on clean encodings and state-supervised editors (C3-U4) compose. On the minus path, however, 12 of 97 plus-composing state-supervised seed-cells fail.
- **Mechanism.** The slot code is harmonic. On the slot an exact step needs rank N−1. Full-sequence fits spend rank on the context and retain the fundamental least.
- **Diagnostics.** A step-1 disagreement D between a slot readout and the decoded state flags identity-initialised decoder-objective editors. A latent simulation of chains predicts decoded outcomes, mostly at the level of whole cells.
- **New in the twelfth round:**
  - **WS:** warm starts from RRR-16 with C1, C1-U4, TFcyc, TFinv and PC1.
  - **MP:** an inventory of the minus path with a locked latent screen.
  - **DXP:** the probe, equal-weight and readout-free checks on the 18 label-target cells.
  - **CONS2:** two attributes alternated over 48 steps in three direction patterns, with a frozen reader.
- **Protocol.** Everything is wrapped in a 12-round preregistration protocol with a full ledger of locked predictions (368 entries).

## 2. Strengths

- **Clear, reproducible failure mode.** The C1 / RRR-16 contrast (Table 1, p. 5: R1 = 1.00, R2 = 0.00 against R2N = 1.00, same form) is clean and replicated across 8 seeds, both backbones, natural text and 9B–9B.
- **Results against expectation are reported visibly.** The twelfth round's against-expectation outcomes appear in the main text with that label:
  - WS: "we had expected both to keep the state write" (p. 6);
  - MP: "locked, against our expectation" (p. 7);
  - CONS2 reader drift: "(against our expectation)" (p. 5).

  Table 4 counts them (v12: 9 against). The PC unit decision is now counted against expectation (p. 12, p. 13).
- **WS is the right experiment.** It is the experiment round 4 asked for, and the result is informative. Starting at a state write, C1, C1-U4, PC1 and TFinv training moves away from it. TFcyc keeps exactly the one-way chains it constrains and TFinv keeps only alternating chains (on T5Gemma). "Each constraint keeps only what it constrains" (p. 6) is a crisp, falsifiable description.
- **The minus-path inventory is an honest self-audit.** It is shown in Table 15 (pp. 57–58). The new claim that the latent screen "predicted 10 of the 12 failures and all 85 successes" (p. 60) is robust to the population choice: on all seed-cells with a readout it predicts 48 of 50 failures and 93 of 94 successes.
- **Statistics fixed.** Exact intervals now use the number of distinct worlds (Table 1: "0.00 [0, 0.023] † (480)", p. 5).
- **Much of round 4's presentation debt is paid.** Internal identifiers, Python booleans, plan line numbers, "the lead" and "proposition 4" are all gone.

## 3. Major comments

### M1. The title and the instruction/state dichotomy no longer describe the paper's own evidence

The twelfth round produced decoder-objective editors that are neither instruction writers nor state writers.

- WS-C1 is trained with the decoder objective alone. It has D = 0.00 on both backbones (Table 15, pp. 55–56), so its slot readout after step 1 equals the decoded state. Yet only 0.06 (BART) and 0.01 (T5Gemma) of its step-1 write energy lies in the slot planes ("C1, whose share falls to at most 0.07 from 0.86–0.92", p. 60). Its chains break (R2N = 0.00) after surviving step 2 (T5Gemma R2 = 1.00 on every path).
- WS-TFcyc falls under the paper's own definition of "decoder-trained" ("with or without constraints that use no state", p. 3). It composes on both one-way paths (R2N = 1.00, 6 of 6 seeds), with 0.62–0.68 of its write in the planes on BART.

Statements this contradicts:

- Title: "Decoder-Trained Edits of Encoder Representations Write Instructions, Not States".
- Conclusion (p. 8): "In every form we tested, editors trained with the decoder objective alone write an instruction that the decoder carries out, over one step or several and with closure or inverse constraints".
- Section 3 (p. 3): "the locked tests call D≥ 0.5 an instruction write and D≤ 0.2 a state write". The PC and WS editors have D ≤ 0.02 and are not state writes.

**Fix:**
- Scope the title and the conclusion to "trained from the identity", or retitle around "decodable ≠ composable".
- Replace "D ≤ 0.2 = state write" with "slot-consistent at step 1".
- Name the third behaviour explicitly (a slot-consistent write plus a context perturbation; or a partial state write that holds one path type).

### M2. Warm starts (round-5 question 1): they move the M5 debate toward "objective", but they do not settle it

- **What WS shows (p. 5–6, p. 60, Table 15).** With the round-specific training recipe, the state write is not retained by C1, C1-U4, PC1 or TFinv. The trained operator moves a relative distance δ of 0.11–0.74 from RRR-16. So "training from the identity finds instruction writes" is no longer the whole story, and the paper's conclusion is suitably rephrased ("trained from the identity, only editors given targets that encode the next state composed", p. 8).
- **Overstatement.** The causal conclusion "so the objective, not only the path, decides what is written" (p. 6) needs more than WS provides:
  1. **No objective values.** Nowhere is the C1 / closure / inverse / probe loss reported at the RRR-16 start against the trained endpoint. M5's premise was that a state write is "a near-global minimiser of every objective tried". WS shows the optimiser leaves it, not whether it leaves for a lower loss (the state write is not a minimiser) or drifts along a flat valley (the path still matters).
  2. **No positive control for the recipe.** There is no warm start with C3 or C3-U4 (the state-target objective) from RRR-16. TFcyc keeping its one-way chains is a partial internal control. Only the state-target warm start shows that 600/1200 AdamW updates at learning rate 10⁻³ do not by themselves knock a closed-form operator off.
  3. **β is not reported, and no high-β or β-schedule variant was run.** That was round-4 M5's second fix. The WS β for TFcyc/TFinv appears neither in Table 15 nor in the "Warm starts" paragraph (p. 60: "with the recipe of the round that introduced it"). Since the closure editors keep "what they constrain", the verdict may well depend on β.
  4. **Coverage.** Only PC1 (not PC-U4, the variant the authors expected to compose), one domain (month), three seeds, and worlds reused from the fifth round.
  5. **Wording ambiguity.** "trained … on the fifth round's confirmation worlds" (p. 60) reads as training on confirmation data. Please state the training and evaluation splits explicitly. WS editors are also missing from Table 20 (p. 74; seeds 56–58).

**Fix:** report the losses at start and end; add a C3-U4 warm start as positive control; report β and run one high-β TFcyc/TFinv warm start; give R_t over training updates. Until then, phrase the result as "under these objectives and this recipe, the state write is not retained".

### M3. The step-1 check is qualified about the warm starts in the abstract, introduction and conclusion, but not consistently elsewhere (round-5 question 2)

Places where the qualification is honest:

- Abstract (p. 1): "editors trained against a probe of the slot or started from a state write pass it without composing, so the check is a screen, not a certificate."
- Introduction (p. 2): "editors trained against a probe of the slot or started from a state write pass it without composing (Section 6)".
- Section 6 (p. 7): "Editors started from a state write pass as well ( D≤ 0.00). D tells whether the first step moved the slot's readout, not whether the chain will hold."
- Conclusion (p. 8): "but not editors trained against a probe or started from a state write".

Places that still present D as a detector without qualification:

- Section 6, "Using the two checks" (p. 7): "D needs one decoded step and tells whether an editor writes instructions; such an editor should not be chained." PC editors are instruction-like (≤ 0.30 of the write in the planes, chains fail) and are not flagged. "Tells whether" is false; "flags some instruction writers" is what the evidence supports.
- Headings: "One decoded step detects instruction writes." (p. 6) and "One decoded step reveals instruction writes." (p. 2).
- Table 9, CL9 (p. 32): "Step-1 disagreement detects instruction shortcuts. | confirmed", with no qualification.
- Table 9, CL36 (p. 35): "it flags every decoder-trained cell, never flags a composing cell". This is now false for WS-C1 and WS-C1-U4, which are decoder-trained by Section 3's definition and have D = 0.
- The false-acceptance figure "92 of the 157 cells it accepts do not compose" (p. 2, p. 7) still uses only the tenth-round grid. Adding the 16 unflagged PC cells and the 30 WS (objective, backbone, seed) editors, none of which composes on every path, would raise it materially.
- Wording: "D ≤ 0.00" (p. 6, p. 7) should be "D = 0.00 [0, 0.023]".

### M4. The latent screen is fooled by the warm-started C1 editors; the introduction reports only the success, and a claim in the claim table is contradicted

- **The miss.** In the post hoc WS screen (Table 15, p. 56), T5Gemma WS-C1 is predicted to compose on both one-way paths in all three seeds (decoded / predicted "0.00 / 1.00"). The same holds for BART WS-C1 minus ("0.00 / 1.00", "0.00 / 0.94"). In all, 10 of 48 failing chains are predicted to compose.
- **Where it is reported.** Section 6 gives this in one descriptive clause (p. 7). The introduction gives only the success: "Running chains in latent space predicts decoded outcomes … including 10 of the 12 minus-path failures above (locked)" (p. 2).
- **Consequence.** The latent screen reads only the slot. Editors whose damage is in the context, which is WS-C1's mechanism ("C1 moving its write into the context", p. 6), are invisible to it.
- **Contradiction.** This contradicts CL15 (p. 32), "the decoder reads the state from the slot only", which was established on context-swap probes with clean slots. Here the slot reads gold at every step and decoding fails.

**Fix:**
- Report the WS miss in the introduction next to the MP success.
- Qualify CL15.
- Compute D_re (which reads the re-encoded decoded sentence, not the slot) on the WS editors: it may catch them.
- State the screen's blind spot: writes off the slot.

### M5. CONS2 (round-4 M3 follow-up): well designed, but the strongest practical result is under-reported and the reader is under-specified

CONS2 does what was asked: 2N steps for month, three direction patterns, and a locked reader verdict (Table 8, p. 31). The gaps are below.

- **Under-reporting.** The main text says only that the reader "misreads C3-U4's states on both backbones" (p. 5). Table 15 (p. 58) shows how badly:
  - BART C3-U4 weekday read 0.16–0.38 (chance 1/7 ≈ 0.14), month 0.22–0.69;
  - T5Gemma C3-U4 weekday 0.20–0.66;
  - all while the decoded chains are correct.

  For the paper's stated motivation ("pipelines that pass representations on without decoding them", p. 1), this is the most consequential finding of the round. It is absent from the abstract: "compose with each other when decoded" (p. 1) carries the whole caveat.
- **Reader specification.** The reader is "an MLP with one hidden layer and two heads on mean-pooled encoder states" (p. 74). Missing:
  - its accuracy on clean confirmation encodings;
  - its accuracy at step 0 and step 1, and the curve over steps (only RRR-16 BART is described qualitatively, p. 61: "falls gradually");
  - a slot-position reader as a matched control.

  Without these, "drift" cannot be separated from mean-pooling picking up all-token edits, which C3-U4 and RRR-16 make by construction.
- **Direction coverage.** "pm" is only month up / weekday down (p. 61). "In either direction" (p. 5) overstates the coverage.
- **Introduction inconsistency.** "state writes still decode correctly after 24 steps per attribute" (p. 2) omits the locked mixed cell (BART C3-U4 both-minus, 0.44–0.98), which Section 4 reports.
- **Stale appendix text.** "The chains have 12 plus steps per attribute; we did not run minus or mixed steps, or 2N steps per attribute." (p. 55) is now contradicted by p. 58.

### M6. Prospectivity of the twelfth round's re-analyses (MP, DXP) is weaker than Section 3 states

- **Section 3's statement.** Section 3 (p. 3) says predictions "were committed before the round decoded any confirmation chain". That is true literally, but DXP is applied to "the eleventh round's confirmation chains" (p. 58), which were already decoded.
- **The probe check was effectively known.** The eleventh round had already reported that "a second probe, fitted on other worlds, reads the target state (1.00 in every cell)" (p. 4), and R1 = 1. D_probe ≈ 0 was therefore effectively known at the lock.
- **The probe may be the training probe.** P_fit is "trained on the clean slot encodings of the train worlds" (p. 73), as was the tenth round's probe baseline used by DX. If the DXP probe is P_fit itself, "H-dxp-miss" for the probe is guaranteed by training. Please state whether the two probes are the same.
- **MP population.** For many MP seed-cells the decoded minus outcome was known before the lock (the v11 DS seeds). The population was "narrowed before any of its predictions was computed" (p. 13) by authors who knew those labels. The descriptive full population (48/50, 93/94) largely defuses this; say so in Section 3.
- **Counting.** Three of the 32 "as expected" v12 entries (DXP) should be flagged as non-prospective in Table 4.

### M7. The minus-path recommendation is calibrated on chains that stop at 2N

The recommendation is now "chains of at least two cycles (2N steps), on both one-way paths and alternating" (p. 7). But the failures on BART "come late in the second cycle, a slow drift" (p. 55), and binding editors that hold 30 steps decay by 100 (p. 8). No C3-U4 chain on a cyclic domain is reported beyond 2N.

**Fix:** run the C3-U4 seed-cells that compose at 2N to 5N–10N on both paths, or state that 2N is a floor that is not validated.

### M8. Residual presentation and auditability problems

- **Placeholder still in a required statement.** AI Disclosure (p. 9): "[v11: authors to confirm the wording.]". This was round-4 M7's first item. It is now also stale ("v11").
- **Stale v11 text:**
  - "12 preregistered rounds, labelled v1–v11 in the tables" (p. 11), while Table 3 has v12;
  - "gates G2-0 to G11-0" (p. 11), while G12_0 exists;
  - "GPU hours per round … for the first to the eleventh round, 125.4 in total" (p. 74), with v12 missing;
  - Table 20 has no WS row.
- **Appendix lettering skips F** (E → G).
- **Counting conventions differ** between the main text and Table 4 without explanation. Main text, p. 4: "Of the twelfth round's 62, 32 went as expected, 11 against and 19 had none". Table 4, p. 13: v12 = 63 entries with 9 against, 18 none and 3 mixed. The text folds the mixed entries into against/none and drops the gate; for v11 it says so, for v12 it does not.
- **Interval convention broken:**
  - Table 12, natural text: "1.00 [0.99, 1.00] (240)" (p. 46), a bootstrap interval where the convention calls for an exact one;
  - Table 2's "one-way R2N" column pools paths ("ranges over (seed, cell, path) units"), contrary to Section 3's "unless stated, one-way results are on the plus path".
- **Unverifiable records.** They "will be released with the paper" (p. 75), so the locks remain unverifiable at review time.
- **Readability.** The main text is extremely dense (e.g., the protocol paragraph, p. 3–4). Long ID lists such as CL50's ~50 prediction paths (p. 37) remain machine-like.

## 4. Minor comments

- **"decoder objective alone"** (p. 3): "decoder objective alone, with or without constraints that use no state" is self-contradictory. Use "decoder objective without a state target". Also state where PC falls: it is neither decoder-trained nor state-supervised by these definitions.
- **"its month accuracy stays at least 1.00"** (p. 61): should read "stays at 1.00".
- **WS reporting gaps:**
  - give the step at which the WS chains first fail. WS-C1 survives step 2 on T5Gemma (R2 = 1.00), so where does it break?
  - δ is "relative distance of the trained … operator" (p. 55): relative to what norm?
- **WS screen table (p. 56–57):** RRR-16 T5Gemma alternating decodes at 0.92 but is predicted 1.00. This is the start point itself, which is worth a remark.
- **MP:** one 9B–9B seed-cell was excluded because its prediction was printed (p. 13). Say whether its decoded minus chain composes, so readers can bound the effect.
- **Binding inventory (Table 15, p. 58):** "BART bind3 36 3 0" lists 3 binding seed-cells as "plus composing" (R ≥ 0.90 at the round's chain length). See a(i).
- **DXP:** the D_re false-positive rate (20 of 165) is from the tenth-round grid. The post hoc non-overlap of median ratios (0.50–0.73 against 1.19–3.62, p. 55) invites a dev-calibrated threshold. Lock one.
- **Table 9 ordering:** META sits between CL15 and CL16.

## 5. The three issues most likely to cause rejection

1. **Narrow, synthetic scope against a broad framing.**
   - Single-token attributes of sentences the model reconstructs, two encoder–decoder families, and one decoder-only model on one domain.
   - No multi-token attribute and no instantiated latent pipeline.
   - Decode-and-re-encode "composes" trivially wherever decoding is possible (Table 12).

   Reviewers will ask what transfers to the motivating systems; the paper concedes "Our results do not transfer to them directly" (p. 8).
2. **The central dichotomy is now visibly incomplete** (M1, M3, M4). The title says decoder-trained edits write instructions, yet the paper's own WS-C1 and WS-TFcyc editors, decoder-trained by Section 3's definition, are slot-consistent at step 1 and (for TFcyc) compose one-way. Both diagnostics (D and the latent screen) miss WS-C1.
3. **Readability and density.** Eight pages carry 12 rounds of results, with counts of counts (p. 3–4) and many qualifiers per sentence, plus a 67-page appendix. A reviewer will struggle to extract the main message and to verify any number without the promised records.

## 6. Missing baselines or comparisons

- **WS positive control:** C3/C3-U4 warm-started from RRR-16, with losses at start and end; a high-β warm start for TFcyc/TFinv; PC-U4 warm-started.
- **Readers in CONS2:** a slot-position reader; the reader's accuracy on clean confirmation encodings and over steps.
- **Readout-free check on WS:** D_re on the WS editors, and D_re with a threshold calibrated on dev.
- **Cost-matched baseline for the MP screen:** decoding a handful of dev minus chains. The paper itself reports that the dev-chain-rate baseline comes "within 0.005–0.055" on earlier populations (p. 7).
- **Longer horizons:** ≥ 5N on both paths for the composing C3-U4 seed-cells.
- **A composition-aware fix for decoder-trained editors:** e.g., projecting the slot onto the clean manifold after each step (the PROJ/SNAP diagnostics exist but are not evaluated as a pipeline method), or cycle-/idempotence-style training (Zhu et al., 2017; Shocher et al., 2024).
- **Scope items still open:** one multi-token attribute; one instantiated latent-passing pipeline.

## 7. Possibly overstated claims

| Quote | Location | What the evidence supports |
|---|---|---|
| "Decoder-Trained Edits of Encoder Representations Write Instructions, Not States" | Title | Decoder-objective editors *trained from the identity* write instructions; warm-started ones are slot-consistent at step 1 (D = 0) and WS-TFcyc composes one-way (Table 15). |
| "and started from a state-writing editor these objectives leave the state write." | Abstract, p. 1 | The locked TFcyc verdict is *mixed*: one-way chains are kept (R2N = 1.00, 6/6 seeds), alternating chains are lost. "Do not keep it on every path" is accurate. |
| "In every form we tested, editors trained with the decoder objective alone write an instruction that the decoder carries out, over one step or several and with closure or inverse constraints" | Conclusion, p. 8 | True only for editors trained from the identity. |
| "so the objective, not only the path, decides what is written." | Section 4, p. 6 | Under this recipe, these objectives do not retain the state write. Whether the state write is a minimiser is untested (no loss values, no positive control). |
| "D needs one decoded step and tells whether an editor writes instructions" | Section 6, p. 7 | D flags identity-initialised decoder-objective editors; it misses PC (16 of 18 cells) and WS editors. |
| "the locked tests call D≥ 0.5 an instruction write and D≤ 0.2 a state write." | Section 3, p. 3 | D ≤ 0.2 means slot-consistent at step 1, not a state write (PC, WS). |
| "whereas state writes still decode correctly after 24 steps per attribute" | Introduction, p. 2 | Except the locked mixed BART C3-U4 both-minus cell (0.44–0.98). |
| "Running chains in latent space predicts decoded outcomes … including 10 of the 12 minus-path failures above (locked)." | Introduction, p. 2 | It also predicts 10 of 48 failing WS chains to compose (all T5Gemma WS-C1 one-way chains). |
| "and the decoder reads the state from the slot only." | CL15, p. 32 | Holds for clean-slot context-swap probes; contradicted by WS-C1 (slot reads gold at every step, decoding fails). |
| "it flags every decoder-trained cell, never flags a composing cell" | CL36, p. 35 | False for WS-C1 and WS-C1-U4 (decoder-trained, D = 0). |
| "Binding. Edits that must look content up elsewhere in the sentence did not compose" | Section 7, p. 8 | By Section 3's 2N criterion some binding editors pass (5 of 8 survive 30 steps; Table 15 lists 3 bind3 seed-cells as plus-composing); they decay by 100 steps. |
| "over 24 steps per attribute in either direction" | Section 4, p. 5 | Mixed direction tested only as month up / weekday down. |
| "misreads C3-U4's states on both backbones" | Section 4, p. 5 | Understated rather than overstated: near-chance weekday reads (0.16–0.38 on BART) while decoding is correct. |

## 8. Required checks

**a(i) Binding edits read as composing.**
- The main text is clean: "binding edits … did not compose" (p. 2, p. 8).
- Table 15's minus-path inventory (p. 58) lists "BART bind3 36 3 0" under "plus composing", i.e., 3 binding seed-cells at R ≥ 0.90. Table 12 gives bind3 R30 = 0.74, and CL13 says "survives 30 steps on 5 of 8 seeds".
- The horizon at which binding "does not compose" (100 steps) differs from Section 3's definition (2N). State the binding criterion explicitly, and mark the inventory rows as short-horizon.

**a(ii) Over-estimation "corrected" or "fixed".**
- No such statement found.
- H-nofix: "Adding margin and off-manifold checks does not fix the predictor" (p. 24).
- "These repairs … do not yield a better predictor" (p. 62).
- The unit name "predictor fix (U)" (Table 3, p. 11) is only a label. Clean.

**a(iii) Remark 1 treated as established.**
- Not found.
- "the first-order account of Remark 1 failed its locked tests" (p. 8).
- "The remark therefore remains an unconfirmed explanation" (p. 46).
- CL16 and the THEORY row are consistent. Clean.

**a(iv) Consistency of the abstract, introduction and conclusion with the body.**
- Mostly improved; M1 and M2 of round 4 are carried through.
- Remaining inconsistencies:
  - abstract "leave the state write" against the TFcyc mixed verdict;
  - the conclusion's "In every form we tested …" against WS;
  - the introduction's "state writes still decode correctly after 24 steps per attribute" against the BART C3-U4 mixed cell;
  - the introduction reports the MP screen's success but not its WS misses;
  - CL9 and CL36 are not updated;
  - stale v11 text in Appendix A, D.2 and G (M8).

### ICML 2027 first stage (desk rejection)

- **Format:** ICML template recognisable: letter size, line numbers, running head "Decodable Is Not Composable", footer "Preliminary work. Under review by the International Conference on Machine Learning (ICML). Do not distribute." The extracted line lengths and numbering are consistent with two columns (not visually verified).
- **Length:** the conclusion ends on p. 8 and the Impact Statement begins on p. 8, so the main text is within 8 pages.
- **Anonymity:** "Anonymous Authors" in the text and the PDF metadata, no URLs, no self-citations. Mentions of B300/Slurm and "git history" are not identifying.
- **Statements:** both the Impact Statement (p. 8–9) and the AI Disclosure Statement (p. 9) are present.
- **Verdict:** I do not expect a desk rejection. The paper is substantive and complies with the rules. The one avoidable risk is the placeholder "[v11: authors to confirm the wording.]" in a required statement, which an area chair could read as an incomplete submission. Remove it. The 67-page appendix is allowed, but reviewers are not bound to read it, so the main text must stand alone.

### Round-4 major comments M1–M7

| Comment | Verdict | Evidence |
|---|---|---|
| **M1** (D defeated by label-trained editors) | **Resolved** | "Decoder-trained" is defined (p. 3: "We call editors trained with the decoder objective alone, with or without constraints that use no state, decoder-trained"). Abstract: "flags every editor trained from the identity with the decoder objective alone … but editors trained against a probe of the slot … pass it" (p. 1). Section 6 is scoped to "the locked tests of the fifth round" (p. 7). Probe/equal/re D for the 18 PC cells is in Table 15 (p. 58). Residual: CL9 and CL36 not updated (M3 above). |
| **M2** (minus path) | **Resolved** | Paths are labelled in Table 1 (p. 5: "one-way plus", plus a C3-U4 minus row at 0.80). Original seeds: "1 of the 3 seeds of Table 1 on BART-base" (p. 5). Recommendation: "at least two cycles (2N steps), on both one-way paths and alternating" (p. 7). The latent screen on the minus path is MP (p. 7, p. 57). Qualifications: "compose on the plus path of the main combinations" (p. 5); "though not on every path and seed" (p. 8). Residual: Table 2 path pooling; 2N not validated (M7 above). |
| **M3** (downstream consumer) | **Partly resolved** | The reader result is in Section 4: "Decoding correctly is not reading correctly" (p. 5). It is confirmatory in v12 (CONS2), with 2N steps for month and minus/mixed directions (Table 8, p. 31). Still missing: the abstract omits it; it is under-quantified (M5 above); the mixed direction is one-sided; there is no multi-token attribute and no instantiated pipeline; and p. 55 still says minus/mixed were not run. |
| **M4** (preregistration status) | **Resolved** for v11 | p. 3: "In the eleventh round the dev chains of the label-target and target-free editors were decoded before the lock … its optional re-encoding unit was specified after the lock and is exploratory." PC is counted against expectation (p. 12, Table 4). A new, analogous issue arises in v12 for DXP and MP (M6 above). |
| **M5** (objective vs optimisation path) | **Partly resolved** | Warm starts were run for C1, C1-U4, TFcyc, TFinv and PC1 (p. 5–6, Table 15). Absolute residuals were added (Table 14: "11.99 / 4.6e-4"). The conclusion is rephrased: "trained from the identity, only editors given targets that encode the next state composed" (p. 8). Not done: the high-starting β schedule; loss values; a positive control; PC-U4 (M2 above). |
| **M6** (Clopper–Pearson over pooled seeds) | **Resolved** | p. 3: "exact (Clopper–Pearson) intervals over the distinct worlds". Table 1: "0.00 [0, 0.023] † (480)". Table 2, C1 BART: "[0, 0.011] † (1,600)" (320 worlds). Residual: Table 12 natural text "1.00 [0.99, 1.00]". |
| **M7** (presentation and auditability) | **Partly resolved** | Internal identifiers, True/False, plan line numbers, "the lead", "proposition 4", CL order and CL7 are fixed (e.g., Table 5 now gives "(twelfth-round plan, unit WS)"). Not fixed: the AI-Disclosure placeholder (p. 9) and the records still "will be released with the paper" (p. 75). New stale-text problems are listed in M8 above. |

### The twelfth-round units: design and reporting

- **WS** (warm starts)
  - Design: sound in principle; locked; all editors admitted at step 1 for a stated reason (p. 13); seeds per objective.
  - Weaknesses: no state-target positive control, no loss values, β unreported, PC1 only, month only, reused worlds (M2 above).
  - Reporting: honest and visible, including the against-expectation outcome for TFcyc/TFinv (p. 6). The abstract compresses the TFcyc mixed verdict into "leave".
- **MP** (minus-path inventory and screen)
  - The inventory is valuable and the screen result is robust across populations.
  - Prospectivity of the population choice and the excluded 9B seed-cell are disclosed (p. 13).
  - There is no cost-matched dev-decoding baseline.
  - Reported as against expectation (p. 7).
- **DXP** (other readouts on label-target cells)
  - A re-analysis of already-decoded chains. The probe outcome was nearly foregone, and possibly tautological if the probe is P_fit (M6 above).
  - Reporting accurate (p. 7).
  - Its practical lesson (only the readout-free D_re catches PC, at a cost of 20/165 false flags) is stated, but not followed up on WS.
- **CONS2** (two attributes over 48 steps)
  - Addresses round-4 M3's design requests (2N for month, minus and mixed steps), with the reader locked.
  - Main gaps: reader controls, one-sided mixed direction, and stale text on p. 55.
  - The reader-drift results against expectation (RRR-16, S-RRR on BART) are reported as such (p. 5). The near-chance C3-U4 reads are understated (M5 above).

### Warm-start question 1: does WS answer whether the failure comes from the objective or the optimisation path (round-4 M5)?

Partly.

- **What it establishes.** Started at a closed-form state write, C1, C1-U4, PC1 and TFinv do not keep it, and TFcyc keeps only one-way chains. The paper states: "Trained from RRR-16 instead of the identity (locked …), the same objectives leave the state write … Each constraint keeps only what it constrains (we had expected both to keep the state write), so the objective, not only the path, decides what is written" (p. 5–6). So identity initialisation is not the sole cause.
- **What remains open:**
  - whether the state write is a (local) minimiser of these objectives at all (no start/end loss values);
  - whether the recipe alone moves any start (no C3/C3-U4 warm-start control);
  - the role of β (unreported; no high-β or schedule run);
  - PC-U4, other domains, fresh worlds;
  - the training trajectory (when, during training, chains break).

### Warm-start question 2: is the fact that warm-started editors pass the step-1 check (D = 0) yet break later qualified honestly wherever D is presented as a detector?

In the abstract, introduction, Section 6's D paragraph and the conclusion, yes (quotes in M3 above).

Not everywhere:

- Section 6's "Using the two checks" (p. 7: "tells whether an editor writes instructions");
- the section headings (p. 2, p. 6);
- Section 3's definition of D ≤ 0.2 as "a state write" (p. 3);
- Table 9's CL9 (p. 32) and CL36 (p. 35);
- the "92 of 157" false-acceptance figure, which excludes PC and WS.

The latent screen's analogous failure on WS-C1 is not mentioned in the introduction (M4 above).

### Length: what to move to the appendix first (ranked)

1. **The per-round prediction bookkeeping in Section 3** (p. 3–4, from "Of the 224 predictions locked…" to "…19 had none"). Keep one sentence and a pointer to Table 4.
2. **Section 6 "Other readouts"** (DX/DXP detail; p. 7). Keep one sentence: probe/equal readouts behave like the vote model; only the readout-free D_re catches PC, with 20/165 false flags.
3. **Section 7's 9B–9B / unseen-template / decoder-only detail** (p. 8). Condense to a three-line scope summary with pointers.
4. **Section 5 "Rank" sub-details**: the T5Gemma month mixed case, the weighted fit, the slot fit applied to all tokens, the FF repair sentence (p. 6).
5. **Section 5 "Freezing the fundamental" exception list and "What the account claims"** (p. 6). Keep the prediction and the headline result.
6. **Section 7 beam-search paragraph** (p. 8). One clause suffices.
7. **Figure 2.** Figure 3 already has all eight panels. Shrink it to two panels or move it.

Keep in the main text, and expand with the space freed: the WS result with its caveats, the minus-path failure rate, and the CONS2 reader numbers.

## 9. Score and confidence

**Score: 6/10** (weak accept). This is the same scale as rounds 1–4 (3, 4, 5, 6).

The round resolves four of the seven round-4 major comments (M1, M2, M4, M6) and partly resolves the other three (M3, M5, M7). It adds a genuinely informative warm-start experiment and an honest minus-path audit. The reporting of results against expectation is exemplary.

The score does not rise because:

- the new evidence exposes that the headline dichotomy and the title are too strong;
- both diagnostics miss the warm-started C1 editors;
- the warm-start design lacks the control and the loss values needed to answer M5 properly;
- the scope remains narrow;
- the main text is hard to read.

Fixing M1–M4 of this review (mostly rewriting, plus one control run) would justify a 7.

**Confidence: 4/5.** I read the full text, but I could not inspect the figures visually or verify any number against the records.

### 数学核对原文（照录）

# Referee report: Appendix "Theory" (C_theory.tex, round 5)

## Summary

The appendix sets up an idealised harmonic code (lines 3–20). It then proves a lemma on the code's geometry (Lemma 1), an exact rank threshold for successor maps (Prop. 1), a closed form for rank-limited least squares (Prop. 2), and a closed-form analysis of a weighted "vote" readout when one plane is frozen (Prop. 3). It ends with a discussion of when the freeze signature appears and a first-order error-accumulation remark (Remark 1).

I checked every algebraic step and reran each claim numerically. **The core mathematics is correct.**
- Lemma 1, Prop. 1, Prop. 2(a)–(c) and Prop. 3(a)–(f) are stated precisely enough and their proofs are complete.
- The constants check out: singular values, one-step energies e_k, the amplitude form of the condition in 2(c), the sums Σ_k δ_k(m), the margin bound λ(N−8)a², when that bound is attained, the frozen-plane η_k values, and the a_k/sin(πk/N) partial-sum bound.

**One sentence is wrong as written.** Remark 1 (lines 205–206) says every Prop. 2 minimizer carries an earlier off-manifold error forward unchanged. That is true only when the free block A does not act on the error, for example for the minimum-norm minimizer. It also contradicts the paper's own lines 79–83.

The other findings are refinements:
- Prop. 3(c) and (f) can be stated with non-strict inequalities, since ties count as errors. That would cover the N=6 tie case the paper cites later.
- η_k = 2 is called a "ceiling" (line 133), but it is only the frozen-plane value. It is not an upper bound in general.
- Line 50 mixes "nearest-state" with weighted readouts.
- Several small notational gaps.

No result needs to be withdrawn.

## Setting (lines 3–20)

**Verdict: correct and precise.**
- n ≥ N−1 follows from the mutually orthogonal planes, whose dimensions d_k sum to N−1 over k=1..⌊N/2⌋.
- c(x) is well defined on ℤ_N, and c̃(x+1)=Ω c̃(x), including the Nyquist sign flip.
- The three modelling assumptions on line 19 (cyclic successor including the wrap pair, shared phase/basis/amplitudes, exact start) are the ones the proofs use.

Minor points:
- Line 15 says Ω rotates "every plane k<N/2". Since Ω is defined on S, this should read "every plane of K with k<N/2".
- The cyclic assumption carries real weight (see Prop. 1), so Prop. 1 itself should cite it.

## Lemma 1 (lines 22–37)

**Verdict: correct and complete.**
- (a) The factorisation C̃ = Q̂F (Q̂ full column rank, F full row rank) gives col(C̃) = S, and dim S = Σ_{k∈K} d_k. Rows summing to zero needs k ≢ 0 (mod N), which holds. The row norms N/2 and N are right.
- (b) Rot(θ)−I equals 2 sin(θ/2) times a rotation. With 0<θ_k<π for k<N/2 it is invertible, and the Nyquist direction gives −2.
- (c) The 2-D identity holds. The Nyquist identity uses cos²(πx)=1 and cos πx · cos πy = cos π(x−y) for integers, which is correct. The case k∉K is trivial.

No issues.

## Proposition 1 (lines 39–46)

**Verdict: correct.**
- Averaging over x uses the cyclic wrap pair, through Σ_x (c(x+1)−c(x)) = 0. That gives Δμ+b=0.
- Δ then equals Ω−I on S, which maps S onto S, so rank Δ ≥ dim S.
- The pair (Δ*, b*) attains the bound: T(c(x)) = μ + Ωc̃(x).

Issue (minor, a missing explicit hypothesis): the statement "for every x" must mean every x ∈ ℤ_N, including the wrap N−1↦0. Without the wrap pair the threshold drops to dim S − 1: the first exact rank is N−2 instead of N−1 for N ∈ {4,7,8,12}. This is assumed on line 19, but Prop. 1 should cite it because its proof depends on it.

Lines 48–53 (the "9 of 9" check) agree with my independent replication of the 9 code types on lines 49–50.

Line 50: "Under a nearest-state readout … λ_j max_t δ_j(t) … Λ_{¬j}" mixes the equal-weight nearest-state readout with the weighted readout of Prop. 3. It should say "under the readout of Proposition 3".
- The sufficient condition itself is correct, via 3(d). The condition implies Λ_{¬j}(m) > 0 for m≢0, so injectivity comes for free.
- The claim also needs the chain to stay on a training world's μ_w+S, or a minimizer with A(μ−μ̄)=0. Otherwise the frozen-plane dynamics of Prop. 2(b) are not guaranteed (lines 79–83).

## Proposition 2 (lines 55–116)

**Verdict: correct. The proof is complete. The off-manifold caveat (lines 79–83) is accurate.**

Step (i), lines 85–92:
- The cross terms vanish because Σ_x c̃(x) = 0 and Σ_x (Ω−I)c̃(x) = 0. The second fact again uses the wrap pair.
- The optimal bias −Δμ̄ is unique.
- Replacing Δ by ΔP_S shows the second term must vanish at a minimum.

Step (ii), lines 92–101:
- The characterisation of {ΔC̃ : rank Δ ≤ r} with Δ = MC̃⁺ is right.
- The two-stage bound ‖Y−M‖² ≥ ‖Y−P_U Y‖² ≥ ‖Y‖² − Σ_{i≤r} σ_i² is right. Equality in both stages forces M = P_U Y with U optimal, so the "only if" direction is fully covered.
- The Ky Fan equality condition is stated correctly.
- U ⊆ S follows because σ_r > 0 and col(Y) = S.
- Minimizers have rank exactly r and range Δ = U. The decomposition Δ = P_U(Ω−I)P_S + P_U A(I−P_S) with A(μ_w−μ̄) = 0 is valid; one can take A = Δ.

Step (iii), lines 101–109:
- Each 2-D plane has singular value 2a_k sin(πk/N)·√(N/2) with multiplicity 2. The Nyquist line has 2a_{N/2}√N.
- In every case σ² = N·e_k. This confirms that the correct ranking is **per dimension** (e_k = δ_k(1)/d_k), not per plane.

(a) and (b) follow from this.

(c) Checked:
- The equivalence between e_1<e_k and the amplitude form agrees with brute force in 2000/2000 cases.
- The converse is argued correctly: either the smallest e lies elsewhere, or a tied minimum lets some minimizer keep the whole fundamental.
- dim S − 2 ≥ 1 holds.
- The equal-amplitude claim holds.

Issues:
1. **Minor, worth one sentence: the rank dim S − 1 case in (c).** At this rank, every minimizer acts on the fundamental as I + P_L(Ω_1 − I) for an arbitrary line L. That map is neither a rotation nor the identity, and L is not unique. Prop. 3 therefore says nothing about chains at this rank; only r = dim S − 2 gives a frozen fundamental. Lines 74–77 could be read as "the fundamental is dropped at dim S − 1".
2. **Minor, line 83.** "a minimum-norm or ridge fit (A=0)": the minimum-norm minimizer has A=0. The two column blocks are Frobenius-orthogonal, so the A-block adds to the norm and is minimised at zero. A ridge fit, however, is not a minimizer of the unpenalised problem, because it also shrinks the in-S block. Only its zero-penalty limit is. Suggest "minimum-norm (the ridge limit)".
3. (b) holds on μ_w+S for training worlds, as stated. Repeating "training" in (b) itself would help, since line 71 says "that chains visit".

Lines 118–124:
- The minus fit has the same e_k because |e^{−iθ}−1| = |e^{iθ}−1|, so it drops the same plane. Correct.
- With several dropped planes, revival at multiples of lcm_{j∈F} N/gcd(j,N) is correct: δ_j(t)=0 for all j∈F exactly when N | jt for all j∈F.

Lines 126–128 (per-plane versus per-dimension ranking): the theory implies that the two rankings can differ only when the Nyquist line is involved. For two 2-D planes both rankings use the same factor; for odd N they always agree. This matches the reported "every difference involves the Nyquist line".

Lines 129–133 (η_k):
- The frozen-plane values are right: η = 2 when N/gcd(k,N) is even, and 2cos(π gcd(k,N)/(2N)) otherwise. Verified for all k, N ∈ {5,6,7,8,9,12,15}.
- **Issue: "this ceiling" (line 133) is not a ceiling.**
  - For an expanding plane (ρ_k>1), η_k exceeds 2: ρ=1.05 at the exact angle with N=12 gives η = 2.23.
  - A non-frozen plane with the wrong angle can also reach 2.
  - 2 is an upper bound only when ρ_k ≤ 1.
  - Suggest "the frozen-plane value" and stating the ρ ≤ 1 condition.
- The phrase "scaled rotation nearest to the operator's action" is undefined for the 1-D Nyquist line. There it is a signed scalar.

## Proposition 3 (lines 137–174)

**Verdict: correct. The proofs of (a)–(f) are complete.**
- (a) The closed-form score −Λ_{¬j}(m) − λ_jδ_j(t+m) follows from Lemma 1(c) applied to the plane-wise components of h. It matched the vector readout exactly in every case tested.
- (b) N/gcd(j,N) | t implies N | jt, so δ_j(t)=0, and δ_j has period N/gcd(j,N). Injectivity then gives the result.
- (c) Take m = −t, which is legitimate.
- (d) Follows from δ_j ≥ 0.
- (e) Even steps reproduce c(x_0) on K, so injectivity applies. Odd steps repeat step 1.
- (f) Direct.
- The injectivity sufficient condition (a coprime k with λ_k>0) is right.

Issues:
1. **Sharpening, recommended: (c) and (f) can be non-strict.** Ties count as errors, so (c) can read "λ_jδ_j(t) ≥ Λ_{¬j}(t) with t≢0" and (f) "≤".
   - Under injectivity, equality with t≢0 forces both sides to be positive, because their sum is Σλ_kδ_k(t) > 0. So the start state and the gold state are two distinct maximal ties.
   - This boundary case is exactly the N=6 failure cited on line 187. With equal weights and fundamental frozen, at t=3 both sides equal 4a²λ and the scores tie. As written, strict (c) does not cover it and the text has to fall back on (a).
2. Minor, line 139: restricting candidates to the chain's own world is harmless but unnecessary. The offset differences are orthogonal to S and the score only reads planes of K, so scores do not depend on the world.
3. Minor: the chain hypothesis ("plane j stays at its initial coordinates and every other plane is rotated exactly") is the only link to Prop. 2(b). One clause would help: "e.g. any minimizer of Prop. 2 under a gap that drops exactly j, on a training world".

## "When the signature appears" (lines 176–198)

**Verdict: correct. Every quantitative claim checked out.**
- Σ_k δ_k(m) = Na² for odd N. For even N it is Na² when m is even and (N+2)a² when m is odd. The text says "Na² or (N+2)a²"; it should say which parity gives which. Verified for N = 3..20.
- The margin is at least λ(N−8)a², using δ_1 ≤ 4a² twice.
  - The frozen-fundamental chain never fails for N ≥ 9.
  - It fails for every N ≤ 8.
  - For N=6 and N=8 it fails only by ties (minimum margin exactly 0); for N=3, 4, 5, 7 the failure is strict.
  - The bound is attained exactly when N ≡ 0 (mod 4), at t = m = N/2. For other N the minimum margin is strictly larger.
- The K={1,N/2} tie between x_0+1 and x_0−1 at step 1 holds for all amplitudes and weights, verified for even N in 4..12. Note it holds even when λ_1=0, so the restriction "λ_1>0" on line 188 is unnecessary.
- For N=4 with K={1,2}, the tie with x_0+3 at step 1 is a special case of the above.

Minor points:
- Line 181: "min_m Λ_{¬1}(m)" should be min over m≢0, since m=0 gives 0.
- Lines 191–194: the text does not say which plane is frozen in the 300 random configurations. Presumably the fundamental. Under that reading, my simulation of the stated sampling scheme gives an expected count of 133.5 ± 8.6 for "correct at step 1, wrong at ⌊N/2⌋", consistent with the reported 131.

## Remark 1 (lines 200–224)

**Verdict: the derivations are correct. One justification is wrong.**
- One-way chains: the error is B_+ Σ_{s<t} Ω^s c̃(x_0).
  - Each plane's partial sum is bounded by a_k/sin(πk/N); the Nyquist bound a_k is also right.
  - The error vanishes at multiples of N, and the plane-k part vanishes at multiples of N/gcd(k,N).
- Alternating chains: each pair adds (B_+ + B_−Ω)c̃(x_0), which vanishes for all x_0 if and only if B_−Ω = −B_+ on S, since the c̃(x) span S. All verified to about 1e-13.
- "about ‖B_+‖ a_1 N/π" is fine; 1/sin(π/N) is slightly larger than N/π.

Issues:
1. **Error, lines 205–206: "so does every minimizer of Proposition 2, whose range lies in S".**
   - The off-manifold component of an error e is indeed carried forward unchanged.
   - But a minimizer with A e ≠ 0 also adds P_U A e ∈ S. This is the leakage described on lines 79–83, and it is not limited to "operators fitted on real encodings" as line 207 implies. In my check, an exact Prop. 2 minimizer with A ≠ 0 gave ‖P_S Δe‖ = 2.05‖e‖.
   - Also, Prop. 2 minimizers have rank r < dim S, so they are not the exact operators Δ_± the remark assumes.
   - At ranks r > dim S, which Prop. 2 does not cover, an exact fitted operator Δ = (Ω−I)P_S + A(I−P_S) need not even have its range in S.
   - Fix: restrict to the minimum-norm minimizer (A=0), or to minimizers with A e = 0. Drop "every".
2. Minor, line 204: if the step error depends only on the exact in-S state, as the remark assumes, the identities hold exactly for all t. The "first order / t‖B‖≪1" caveat only matters if B_± also acts on the accumulated off-manifold error. Say so; it makes clearer that "the cancellation is an identity" (line 218).
3. Minor, line 217: because the planes are orthogonal, the bound sharpens to ‖B_+‖ (Σ_k a_k²/sin²(πk/N))^{1/2}. The stated ℓ1 bound is valid.

## Minor issues (collected)

- Line 15: Ω rotates the planes of K, not "every plane k<N/2".
- Line 50: "nearest-state readout" should be "the readout of Prop. 3".
- Line 83: "ridge fit (A=0)" should be "minimum-norm fit (the ridge limit)".
- Line 71: say "training worlds" explicitly.
- Line 133: "ceiling" should be "frozen-plane value (an upper bound only if ρ_k ≤ 1)". Define the Nyquist case of η_k.
- Line 181: write min_{m≢0}.
- Line 185: state the parity split (Na² for even m, (N+2)a² for odd m).
- Line 188: "with λ_1>0" is unnecessary.
- Line 191: name the frozen plane in the 300-configuration experiment.
- Prop. 1: cite the cyclic wrap pair in the statement; without it the threshold is dim S − 1.

## Numerical checks run

All on defq, CPU, through srun. Scripts are in the session scratchpad `round5_math/` (shared helpers in `common.py`).

1. **`check_lemma_prop1_prop2.py`**
   - Lemma 1 (a)–(c), the shift identity Ω c̃(x) = c̃(x+1), and invertibility of Ω−I on S, on 200 random codes (N=3..15, random missing harmonics). Max error 5e-14; rank C̃ = dim S in every case.
   - Prop. 1: a general reduced-rank regression with free bias on the 9 code types of lines 49–50. The first exact rank equals dim S in 9/9. Δ*, b* are exact (error ~1e-15) with rank dim S.
   - Prop. 2: multi-world RRR (W=3, offsets orthogonal to S), 300 random codes.
     - The objective equals W(‖Y‖² − Σ_{i≤r} σ_i²) and σ² = N e_k, to relative error 3e-13.
     - At all 645 ranks with a gap, the per-dimension prediction matched the fitted operator: the retained planes, exact rotation on them, identity on the others, and an unchanged S^⊥ component on μ_w+S.
     - The per-plane ranking matched in 598/645.
   - Non-uniqueness: adding P_U A(I−P_S), with A killing the offset difference, leaves the objective unchanged (9.372583 in both cases) and the rank at 5, but maps a free off-manifold direction to norm 1.94 inside S.
   - Prop. 2(c): the amplitude form of the condition agrees with e_1<e_k in 2000/2000 random cases.
2. **`check_prop3_signature.py`**
   - Prop. 3 against the brute-force vector readout, 300 random configurations, t = 0..2N.
     - Closed-form scores equal the vector scores.
     - Violations: (a) 0/4702, (b) 0/1252, (c) 0/1186, (d) 0/2809, (e) 0/300, (f) 0/187. An initial run showed spurious (c) violations from floating-point zeros at t ≡ 0; adding a 1e-9 tolerance fixed them.
   - Boundary of (c): N=6, equal amplitudes and weights, fundamental frozen, t=3 gives λ_1δ_1(3) = Λ_{¬1}(3) = 4 and a tie, so the readout errs.
   - Equal amplitudes and weights, all harmonics, N = 3..20: the Σδ values, the minimum margin against N−8, attainment exactly when N ≡ 0 (mod 4), failure for every N ≤ 8 (only by ties at N=6, 8), and no failure for N ≥ 9.
   - K={1,N/2}: the step-1 tie verified for random amplitudes and weights.
   - Random-configuration experiment with the fundamental frozen: rate 0.445 over 20,000 draws, i.e. 133.5 ± 8.6 of 300, against the paper's 131.
   - η_k frozen-plane formula verified. A counterexample to "ceiling": ρ=1.05 gives η=2.23.
3. **`check_remark1.py`**
   - Simulated exact Δ_± with off-manifold errors B_± over 100 random codes.
     - The one-way error formula holds (deviation 6e-14).
     - The bound Σ a_k/sin(πk/N) holds, and the error vanishes at every full cycle.
     - The alternating error equals p(B_+ + B_−Ω)c̃(x_0) (deviation 8e-14).
   - The plane partial-sum bound holds.
   - 1/sin(π/N) versus N/π: 2.613 vs 2.546 at N=8, 15.290 vs 15.279 at N=48.
   - A Prop. 2 minimizer with A≠0 maps an off-manifold error e (‖e‖ = 0.01) to an in-S vector of norm 0.020. This confirms the Remark 1 issue.
4. **`check_noncyclic.py`**: the first exact rank with and without the wrap pair. Cyclic: N−1. Without the wrap: N−2, for N ∈ {4,7,8,12}. This shows the cyclic assumption is needed for Prop. 1.

### 论断审计原文（照录）

# Audit: claims vs. evidence ledger (round 5)

**Materials used:** `paper.pdf` (text extracted with pypdf on defq; main text is pp. 1–8), `FACTS.md`, `claims.yaml` and `predictions_all.json` (370 entries, 63 of them from v12). No other file was opened. My scripts and extracted text are in the session scratchpad `round5_audit/`.

**Abbreviations:** S = SUPPORTED, SC = SCOPE, ST = STATUS, U = UNSUPPORTED. "CLnn" is the claim in claims.yaml / FACTS.md; "vNN/…" is an entry in predictions_all.json.

## (a) Verdict counts

| Section | Rows | S | SC | ST | U |
|---|---|---|---|---|---|
| Abstract (p1) | 10 | 6 | 3 | 1 | 0 |
| 1 Introduction (pp1–2) | 19 | 15 | 4 | 0 | 0 |
| Figure 1 caption (p2) | 2 | 2 | 0 | 0 | 0 |
| 3 Setting and protocol (pp3–4) | 11 | 9 | 1 | 1 | 0 |
| 4 Decoder-trained edits (pp4–6) | 34 | 26 | 8 | 0 | 0 |
| Table 1 rows (p5) | 10 | 9 | 0 | 0 | 1 |
| Table 2 rows (p5) | 4 | 4 | 0 | 0 | 0 |
| 5 State code (p6) | 14 | 14 | 0 | 0 | 0 |
| Figure 2 caption (p7) | 1 | 1 | 0 | 0 | 0 |
| 6 Detection / prediction (pp6–7) | 16 | 13 | 2 | 1 | 0 |
| 7 Scope (p8) | 9 | 8 | 1 | 0 | 0 |
| 8 Conclusion (p8) | 8 | 4 | 3 | 1 | 0 |
| **Total** | **138** | **111** | **22** | **4** | **1** |

Every number I checked matches its macro value in FACTS.md and its source in claims.yaml.

I recomputed all the bookkeeping counts from predictions_all.json, and they match the paper:
- 224 locked predictions in v1–v9, of which 17 were demoted.
- 160 decided tests in total, split 75 as expected / 19 against / 66 with no expectation.
- v11: 43 tests, split 24 / 8 / 11.
- v12: 62 tests, split 32 / 11 / 19. The 63rd v12 entry is `G12_0 (post-lock gate)`.

The problems are about status, scope and what is left out, not about wrong numbers.

## (b) Sentence tables

### Abstract (p1)
| # | Sentence (shortened) | V | Reason / ledger entry |
|---|---|---|---|
| A1 | "editors trained with the decoder objective alone pass the one-step test yet write an instruction … chains break within a few steps past the training horizon" | S | CL1, CL2, CL3 (all confirmed) |
| A2 | "This holds for low-rank, full-rank, MLP and LoReFT editors, for a single optimised vector, and for objectives with closure or inverse constraints" | S | CL21 (B2/B3 confirmed), CL29 (4/4 combinations), CL30 (10 cells), CL42 |
| A3 | "adding the target state's label, read by a frozen probe, does not make chains compose either" | S | CL39 (v11/PC/unit decided "cannot"; R2N max 0.00 over 63 editors) |
| A4 | "started from a state-writing editor these objectives leave the state write" | **ST** | CL47: v12/WS/WS-TFcyc/bart and /t5 are **mixed**, not H-ws-leave. TFcyc keeps its one-way chains (CLfortysevenTFcycOneWayMin 1.00) |
| A5 | "two such editors, for two attributes of one sentence, compose with each other when decoded" | S | CL40 (8/8 decided); CL50 (RRR-16 and S-RRR 1.00 after 48 steps) |
| A6 | "On the slot an exact step needs rank N−1, as for an ideal code" | SC | CL31: slot r* = N−1 is **descriptive** and covers 8 combinations; the abstract states it without qualification |
| A7 | "operators fitted on all tokens mostly spend rank on the context and … retain the … fundamental, least, as preregistered" | S | CL41 (H-fit in 4 of 5; T5 month mixed); CL32 (5/5 confirmed) |
| A8 | "Comparing a latent readout … flags every editor trained from the identity with the decoder objective alone that takes the step" | S | CL9 (66/66), CL36 (33/33; D ≥ 0.95 on 132 pairs), CL18 (24 cells) |
| A9 | "editors trained against a probe of the slot or started from a state write pass it without composing" | SC | The vote-model D flags **2 of 18** label-target cells (CLthirtynineFlagged), so "pass it" holds for 16 of 18. The warm-start part is fine (CLfortysevenDMax 0.00) |
| A10 | "All confirmatory tests were preregistered in 12 sequential rounds; we report every locked prediction, the conditions removed before locking…" | SC | CLmetaRounds 12 and CL37 (17 removed) agree. But the ledger lists G11_0 and G12_0 as "post-lock gate" with outcome confirmed, and CL48's locked population "was amended" |

### 1 Introduction (pp1–2)
| # | Sentence (shortened) | V | Reason / ledger entry |
|---|---|---|---|
| I1 | "does so in every world, yet fails at the second step in every world (R2 = 0.00 on both backbones, n = 480 each), while a closed-form operator … composes" | S | CL1 ST: C1 R1 1.00 and R2 0.00 (n = 480 each); RRR-16 R2N 1.00 |
| I2 | "The edited slot still reads as the source state: the editor writes an instruction…" | S | CL2 (M1–M3 decided H-instr; probe 1.00; 160/160) |
| I3 | "low-rank, full-rank, MLP and LoReFT editors, and a single constant vector … all write instructions" | S | CL21, CL29 |
| I4 | "Training along longer chains yields a step counter" | S | CL3 (confirmed) |
| I5 | "a closure constraint without a target encoding is satisfied by cycling an instruction" | S | CL30 (decided). The mechanism rests on CL35 s_k = 0.003, which the ledger marks post-lock and descriptive; it is unlabelled here (Section 4 labels it) |
| I6 | "chains still break, those of editors trained on four-step chains within three steps past the fourth" | S | CL39: R4 ≥ 0.95, R7 max 0.00 |
| I7 | "instruction writes fail by the time an attribute is edited again, whereas state writes still decode correctly after 24 steps per attribute…" | SC | CL50: BART C3-U4 with both attributes moved down is **mixed** (0.44–0.98), and CLfiftyCThreeOtherMin = 0.85 elsewhere (below the 0.90 threshold). Only RRR-16 and S-RRR are 1.00 throughout |
| I8 | "12 of the 97 seed-cells that compose on the plus path fail on the minus path, mostly on month and hour" | SC | CL48 gives 97 / 12 / 11 (inventory descriptive). But "fail" there means R2N < 0.90, whereas Section 3 defines fail as ≤ 0.20. The set includes 0.48 (CL4) and 0.89 (CLfortyeightMissedMaxDec); in CL43, 3 of 5 lie between 0.20 and 0.90 |
| I9 | "Started from a closed-form state write, the objectives without a state target leave it, a constraint keeping at most the chains it constrains (locked…)" | S | CL47 (8 entries H-ws-leave; the TFcyc mixed result is covered by "at most") |
| I10 | "the fundamental, changes least from one state to the next" | S | CL7 (13/13; G4 at 9B confirmed) |
| I11 | "Fitted on the slot alone … compose at rank N−1 … fail one rank below in all eight … (descriptive)" | S | CL31: 8 combinations; at N−2 the maximum is 0.17 |
| I12 | "Fitted on all tokens they often need more rank, because the fit spends directions on the context (locked, four of five combinations)" | S | CL41 (decided in 4 of 5) |
| I13 | "the plane they then retain least is the fundamental, as preregistered (five of five)" | S | CL32 |
| I14 | "Freezing the fundamental breaks one-way chains … the locked tests found it in their main cells…" | S | CL5 (V1 8/8 H-ms); exceptions in CL5 and CL14 |
| I15 | "(33 of 33 cells in one round) and none of the 165 … (… at most 3 of them; without a readout, 20)" | S | CL36 (descriptive), CL44 (decided) |
| I16 | "92 of the 157 cells it accepts do not compose, and editors trained against a probe … pass it without composing" | SC | 92/157 matches CL36. The vote D flags 2 of 18 label-target cells (CL39) |
| I17 | "Running chains in latent space predicts decoded outcomes … including 10 of the 12 minus-path failures above (locked)" | SC | 10/12 matches CL48, but its population was amended after the lock. Not mentioned: on warm-started editors the same readout predicted that 10 of 48 failing chains compose (CL47, post hoc) |
| I18 | "We report every locked prediction, including the 17 removed or demoted…" | S | CL37 |
| I19 | "two encoder–decoder families, and one decoder-only model on one domain; binding edits … did not compose" | S | CL25, CL13 |

### Figure 1 caption (p2)
| # | Sentence | V | Reason / ledger entry |
|---|---|---|---|
| F1a | "Two rank-16 affine edits … both decode correctly after one step … state-writing edit … composes (for C3-U4 on the minus path not for every seed)" | S | CL1, CL2; CL4 (1 of 3 BART seeds below 0.90 on the minus path) |
| F1b | "C1 fails from the second step; RRR-16 and C3-U4 compose" | S | CL1 and CL4 ST |

### 3 Setting and protocol (pp3–4)
| # | Sentence (shortened) | V | Reason / ledger entry |
|---|---|---|---|
| S3-1 | N per domain; "240 WikiText-103 sentences"; "one of three listed participants" | S | CL17 (240 worlds); CL13 |
| S3-2 | "rank-16 affine maps … learning rate 10⁻³; 600 updates … 1200 for unrolled" | S | META: rank 16, LR 0.001, 600 / 1200 updates |
| S3-3 | Composes ≥ 90%, fails ≤ 20%, r* at 95% | S | META thresholds |
| S3-4 | "D ≥ 0.5 an instruction write and D ≤ 0.2 a state write" | S | META |
| S3-5 | "predictions, thresholds and decision rules were committed before the round decoded any confirmation chain; confirmation worlds were freshly generated (… rank, fit-versus-apply and warm-start tests … reused earlier rounds' worlds), and sanity gates had to pass first" | **ST** | Three conflicts with the ledger. (1) G11_0 and G12_0 are recorded as "post-lock gate" with outcome confirmed. (2) CL48: the "locked population was amended". (3) The v12 MP and DXP tests are scored on chains decoded in earlier rounds, and at least 6 of the 12 minus-path failures were already reported (CL4: 1 BART seed; CL43: 5 of the further seeds). MP and DXP are not among the listed reuse exceptions |
| S3-6 | "In the eleventh round the dev chains … decoded before the lock …; its optional re-encoding unit … is exploratory" | S | CL46; the DR entries are excluded and marked exploratory. The claim that dev verdicts equal confirmation verdicts is not recorded in the ledger, so I could not check it |
| S3-7 | "Of the 224 … 17 were removed or demoted …, 3 … removed outright …; 5 would not have been met, including all three" | S | CL37; predictions_all v1–v9 has 224 entries and 17 demoted; all 3 removed are "original rule: not met" |
| S3-8 | "75 of the 160 decided tests went as expected, 19 against and 66 had no recorded expectation" | S | CL38; decided_class counts in predictions_all |
| S3-9 | "of the eleventh round's 43 locked tests, 24 …, 8 against (3 … mixed, and the label-only unit decision) and 11 had none" | S | CL38; v11/PC/unit has expected "can" and is classed against |
| S3-10 | "Of the twelfth round's 62, 32 went as expected, 11 against and 19 had none" | S | CL38. Recomputed: against = 9 decided + 2 mixed TFcyc; none = 18 + 1 (CONS2 BART C3U4 mm) |
| S3-11 | "results that were not locked are labelled exploratory or descriptive" | SC | Several unlocked results in the main text are unlabelled or under-labelled. 4-32 rests on CL47 (descriptive). The ORD slot-only fit (CL41) is descriptive. Training length (CL4) is exploratory. The WS screen (CL47) is post hoc but labelled only "descriptive" |

### 4 Decoder-trained edits write instructions (pp4–6)
| # | Sentence (shortened) | V | Reason / ledger entry |
|---|---|---|---|
| 4-1 | "one-step success is 1.00 … and 1.00 (n = 480 each) … (R2 = 0.00 and 0.00 …)" | S | CL1 ST |
| 4-2 | "RRR-16 … composes for 2N steps (1.00 and 1.00), as does the base operator in each of the ten … combinations" | S | CLoneVfiveBaseMin 1.00 over 10 combinations |
| 4-3 | "holds on five further seeds in each of 3 combinations (R2 = 0.00 in every cell)" | S | CL24 |
| 4-4 | "median cosine 0.986 … 0.003; random directions give 0.014–0.025; exploratory" | S | CL2 (0.986, 0.003); CL26 (null range, exploratory). The cosines are labelled more cautiously than the ledger, which counts them under decided M1–M3 |
| 4-5 | "probe … median accuracy 1.00 … readout after one step in 160 of 160 worlds (BART weekday)" | S | CL2 (ProbeSource; SlotStaysBart = 160, one seed) |
| 4-6 | "LoReFT …, full-rank …, MLP all write instructions (… R2 … 0.04 and 0.00 for LoReFT)" | S | CL21 |
| 4-7 | "mean difference … never decodes the target (R1 = 0.00 in all four combinations)" | S | CL20, B1a max 0.00 |
| 4-8 | "constant vector optimised … (4 of 4 …, 12 of 12 seeds: R1 ≥ 0.99, R2 = 0.00, D = 1.00; at C1's own setting it learns less)" | S | CL29 |
| 4-9 | "No constant vector can write states exactly: increments … sum to zero" | S | Mathematical argument, consistent with CL20 |
| 4-10 | "A vector chosen by the state read from the slot … composes (1.00 in all four)" | S | CL20, B1c minimum 1.00 |
| 4-11 | "C1-U4: one-way R2N = 0.00 and 0.00, n = 480 and 320 … longer horizons do not help" | SC | The C1-U4 part matches CL3. "Longer horizons do not help" rests on CL22, which is decided only on BART weekday (3 of 21 editors admitted; other combinations descriptive) |
| 4-12 | "residuals … at most 0.47, yet in none of the 10 … cells … compose (0.00); … (D ≥ 0.97)" | S | CL30 |
| 4-13 | "slot stays at the source code (median distance 0.003 against a chord of 1.41; descriptive)" | S | CL35. The ledger marks this post-lock; "descriptive" is acceptable |
| 4-14 | "over β ∈ {10⁻¹,…,10³} … (locked …), every admitted editor … (R1 ≥ 0.97, R2 = 0.00, D ≥ 0.97), others … R1 ≤ 0.55" | S | CL42 (4/4 H-tradeoff). The bounds are "at the judged betas", and the 0.55 for unadmitted editors is descriptive |
| 4-15 | "residuals 0.02–0.21 … at most 0.01 … against 0.86–0.97 (descriptive)" | S | CL42, CL45 |
| 4-16 | "R2N is 0.00 for all 63 editors … (locked for the one-step and unrolled editors …)" | S | CL39. Note: 6 of the 9 PC1 cell verdicts are "mixed" in predictions_all |
| 4-17 | "second probe … reads the target state (1.00 …) … D ≤ 0.02 at β = 10" | S | CL39 (PevalMin, DTenMax) |
| 4-18 | "…not instruction writes …, and the step-1 check misses them" | SC | The vote D flags 2 of 18 cells (CL39) |
| 4-19 | "At most 0.30 … (descriptive) … R4 ≥ 0.95 … R7 = 0.00 …" | S | CL45, CL39 |
| 4-20 | "We had expected the unrolled editors to compose at β ≥ 1; they did not" | S | v11/PC/PCU4/b1 and b10: "0 of 3" against expected "≥ 2 of 3 state" |
| 4-21 | "applied in turn (n = 160 worlds)" | S | CLfortyWorlds |
| 4-22 | "Over 12 plus steps … R24 = 1.00 … every seed and C1 fails … (R3 = 0.00)" | S | CL40 (StateMin 1.00, COneThreeMax 0.00) |
| 4-23 | **(v12 CONS2)** "over 24 steps per attribute in either direction, RRR-16 and S-RRR still decode correctly (1.00), as does C3-U4 except … BART-base (0.44–0.98; locked)" | SC | The RRR-16/S-RRR part matches CLfiftyStateMin 1.00. But CLfiftyCThreeOtherMin = 0.85, so a C3-U4 seed outside the exception is below the 0.90 threshold. The exception's verdict is **mixed** (v12/CONS2/bart/C3U4/mm/decode), which the sentence does not say |
| 4-24 | **(v12 CONS2)** "frozen two-headed reader … weekday on BART-base … 0.82–0.88 for RRR-16 and 0.77–0.82 for S-RRR (against our expectation), and misreads C3-U4's states on both backbones" | S | CL50: values and the 6 "against" entries match. Omitted: T5Gemma S-RRR reads are also H-read-drift on all 3 direction pairs (as expected), so closed-form reader drift is not BART-only |
| 4-25 | "C3-U4 … 1.00 and 1.00 (n = 480 and 320), at least 0.98 per seed on five further seeds, and 1.00 at 9B–9B" | S | CL4, CL24, CL18 |
| 4-26 | **(v12 MP)** "12 of the 97 … fail there, 11 … on month or hour, among them 1 of the 3 seeds of Table 1 (descriptive…)" | SC | The counts match CL48 and CL4. "Fail" means R2N < 0.90, not the Section 3 definition (≤ 0.20); the Table 1 seed is at 0.48 |
| 4-27 | "number words … C1 (R2 = 0.00, D = 1.00) … C3-U4 (seed median R6 1.00) … RRR-16 fails on T5Gemma (0.00, against its locked prediction) and the slot-only fit composes there" | S | CL33 (C3-U4 minimum 0.84). The slot-only fit is CL41, descriptive and unlabelled here |
| 4-28 | "One-step C3 needs enough training to compose" | S | CL4 (exploratory; unlabelled here) |
| 4-29 | "LoReFT composes in three of four … not on T5Gemma month (0.00, removed before its lock) … rank 16 exceeds the 13" | S | CL21, CL37, CLthirtyoneRstarTfiveMonth = 13 |
| 4-30 | "every editor that composed was given clean encodings …; re-encoding … was not learned on BART-base (exploratory)" | SC | CL46: on **T5Gemma the re-encoding editor composed on the plus path** (TfivePlusMin 1.00; minus path 1 of 3 seeds, 0.49–0.93). This is omitted, and it bears directly on "every editor that composed" |
| 4-31 | **(v12 WS)** "Trained from RRR-16 … (locked; … month, 3 seeds each), the same objectives leave the state write, though each editor still takes the first step as one (D ≤ 0.00)" | SC | D, R1 and seeds match CL47. "Leave" is the verdict for 4 of 5 objectives; TFcyc is mixed (qualified two sentences later) |
| 4-32 | **(v12 WS)** "C1, C1-U4 and PC1 fail on every path (R2N ≤ 0.00), C1 moving its write into the context" | SC | R2N matches CLfortysevenNoStateMax. "Into the context" rests only on the descriptive in-plane share ≤ 0.07 (CLfortysevenCOneInplaneMax). That shows the write left the slot planes, not where it went, and it is unlabelled inside a "locked" paragraph |
| 4-33 | **(v12 WS)** "TFcyc keeps the one-way chains (1.00) but not the alternating ones (0.00), and TFinv no one-way chain and the alternating ones only on T5Gemma (0.86–1.00)" | S | CL47 numbers; TFcyc mixed |
| 4-34 | **(v12 WS)** "Each constraint keeps only what it constrains (we had expected both to keep the state write)…" | SC | On BART, TFinv keeps not even the alternating chains it constrains (CLfortysevenTFinvAltBartMax 0.04). The ledger supports "at most", as the intro says. The expectation matches (H-ws-stay) |

### Table 1 rows (p5)
| # | Row | V | Reason / ledger entry |
|---|---|---|---|
| T1-1 | RRR-16, R1 and R2N 1.00 (160), gate | S | CL1 ST |
| T1-2 | C1: R1 1.00, R2N 0.00 (480), decided H-instr | S | CL1, CL2 |
| T1-3 | C1-U4: R2N 0.00 (480 / 320), decided H-shortcut | S | CL3 |
| T1-4 | C3-U4 plus: R2N 1.00 (480 / 320), confirmed | S | CL4 ST; "confirmed" via CL24 (CL4's own entry v5/L4 is decided) |
| T1-5 | **(minus path)** C3-U4 minus: R2N **0.80 [0.77, 0.83] (480)** / 1.00 (320), descriptive | **U** | No macro for the pooled BART minus R2N in FACTS or claims. The ledger has only per-seed values (0.48–1.00; 1 of 3 below 0.90). T5 1.00 matches CLfourCThreeMinusTfiveMin |
| T1-6 | F{1}: plus 0.00 / 0.00; alternating 1.00 / 0.91 [0.86, 0.96] | S | CL5 ST |
| T1-7 | Latent agreement 0.931 / 0.959, decided H-latent | S | CL8 ST. This is the pooled st.py statistic, not the locked L1 statistic (0.922 / 0.959); the caption does not say so |
| T1-8 | Mean-difference vector R1 0.00, confirmed H-cancel | S | CL20 |
| T1-9 | Readout-indexed R2N 1.00, confirmed H-state-aware | S | CL20 |
| T1-10 | LoReFT R2 0.04 [0.03, 0.06] / 0.00 | S | CL21 |

### Table 2 rows (p5)
| # | Row | V | Reason / ledger entry |
|---|---|---|---|
| T2-1 | C1 rows (BART n = 1,600; T5 n = 800) | S | CL24 (SCOneROne, SCOneD, R2 0.00). The "seeds" column (10 for BART) counts (seed, cell) units; CL24 has 5 new seeds |
| T2-2 | CV-best rows (R1 0.99–1.00; R2 and R2N 0.00; D 1.00) | S | CL29 minimum and maximum values. The pooled intervals are not ledger macros |
| T2-3 | LoReFT-C1 (BART R2 0.06 [0.04, 0.07], range 0.00–0.21) | S | CL21 pooled macros |
| T2-4 | TFcyc and TFinv rows (R1 ≥ 0.97; R2 and R2N 0.00; D ≥ 0.97) | S | CL30 |

### 5 State code (p6)
| # | Sentence (shortened) | V | Reason / ledger entry |
|---|---|---|---|
| 5-1 | "s1 is the smallest in 13 of 13 (6 of 6 locked, 7 of 7 exploratory) … a1 largest in only 8 of 11 … failed on its amplitude condition" | S | CL7 |
| 5-2 | "compose at rank N−1 and fail one rank below in all 8 (≤ 0.17; descriptive)" | S | CL31 |
| 5-3 | "r* up to 32 for hour on T5Gemma" | S | CLthirtyoneRstarTfiveHour |
| 5-4 | "In 4 of the 5 … (≤ 0.50 …; decided; T5Gemma month 0.55 … mixed)" | S | CL31 |
| 5-5 | "applied to the slot alone, still fails (≤ 0.10) … weighted … composes in all 5 (1.00; descriptive)" | S | CL41 |
| 5-6 | "T5Gemma month … 0.59 and 0.67 … mixed" | S | CL41 |
| 5-7 | "applied to every token it fails on hour" | S | CLfortyoneSaHourMax 0.00 |
| 5-8 | "preregistered … held in all 5 …: 0.12–0.89 of the fundamental's … at least 0.53 of every other plane's" | S | CL32 |
| 5-9 | "Reserving rank … repairs … in cells chosen after an exploratory run, but not in the others" | S | CL10 (FF ≤ 0.45 in the other cells) |
| 5-10 | "with equal weights and amplitudes it never appears for N ≥ 9" | S | Proposition 3, a theoretical result; it is not a ledger number |
| 5-11 | "held in all 8 locked cells (… 0.00 and 0.00, 1.00 and 0.91), on natural text with BART-base and on weekday at 9B–9B" | S | CL5 (V1, N4 BART, G3 weekday) |
| 5-12 | "failed in three places: … removed before the lock (observed 0.31 and 0.48) … unseen templates (0.78)" | S | CL5, CL37, CL14. The paper is more cautious than predictions_all, which records N4/t5 and G3/month as confirmed after the removal |
| 5-13 | "mirror half was mixed: 6 of the 8 … fell short on hour on both backbones" | S | CL12 (6/8; 0.00 and 0.22) |
| 5-14 | "Scrambling … (10 of 10 cells) … keep the slot near the gold code (descriptive)" | S | CL11, CL35 |

### Figure 2 caption (p7)
| # | Sentence | V | Reason / ledger entry |
|---|---|---|---|
| F2 | "One-way R2N against the rank for … RRR-r … or S-RRR-r … All eight panels: Figure 3" | S | Consistent with CL31 (8 combinations) |

### 6 Detection and prediction (pp6–7)
| # | Sentence (shortened) | V | Reason / ledger entry |
|---|---|---|---|
| 6-1 | "smallest cell D over the 66 … 1.00 [0.98, 1.00], largest over the 82 … 0.00 [0.00, 0.02] … all 24 editor cells at 9B–9B" | S | CL9, CL18 |
| 6-2 | "D ≥ 0.95 on all 132 of their (cell, path) pairs" | S | CL36 |
| 6-3 | "(descriptive), D ≥ 0.5 flags 33 of the 33 … none of the 165" | S | CL36 |
| 6-4 | "92 of the 157 … all 41 … D ≤ 0.2, and 13 … do not compose" | S | CL36 |
| 6-5 | "flags only 2 of the 18 label-target cells (D ≤ 0.02 at β = 10), and none … composes" | S | CL39 |
| 6-6 | **(v12 WS)** "Editors started from a state write pass as well (D ≤ 0.00)" | S | CLfortysevenDMax |
| 6-7 | "linear probe or equal plane weights … flag all 33 … and 3 and 2 of the 165 others (AUROC 1.00)" | S | CL44 |
| 6-8 | "Without any readout … 20 others … decided, against our expectation, … depends on the readout (AUROC 0.97)" | S | CL44; v11/DX/D_re expected H-dx-robust |
| 6-9 | **(v12 DXP)** "On the 18 label-target cells, which the vote model misses, the probe and equal weights flag 0 and 2 and Dre all 18 (locked)" | SC | 0 / 2 / 18 matches CL49 (3 decided, as expected). But the vote model flags 2 of 18 (CL39), not none. DXP is also scored on v11 cells that were already decoded |
| 6-10 | "0.931 [0.928, 0.934] … (n = 46,080) and 0.959 … (n = 33,120), against 0.630 and 0.641" | S | CL8 ST |
| 6-11 | "linear probe … within 0.004 on the tenth round's four populations (descriptive)" | S | CL34 (9B, +0.016, correctly excluded) |
| 6-12 | "dev-chain baseline … within 0.005–0.055 … gain … at the level of whole cells" | S | CL34 |
| 6-13 | "0.89–0.96 … (post hoc … 6,601 … 2,656 … 482 against 27)" | S | CL34, CL15 |
| 6-14 | "chains of at least two cycles (2N steps) … failures after a full cycle occur" | S | CL22, CL3; CL43 (first failing minus steps 13–23 for N = 12) |
| 6-15 | **(v12 MP)** "on the minus path it predicted 10 of the 12 failures and all 85 successes … (locked, against our expectation), missing one chain that fails at 0.00 while the readout stays correct" | SC | 10/12, 85/85 and H-screen-catch against H-screen-miss all match CL48. But **two** failures were missed (CLfortyeightMissedMinDec 0.00, MaxDec **0.89**), and only one is described. The population was amended after the lock (CL48 nature), which is not disclosed. "Failures" means R2N < 0.90 |
| 6-16 | **(v12 post hoc WS screen)** "For the warm-started editors it predicted that 10 of their 48 failing one-way chains compose (descriptive)" | **ST** | 48 and 10 match CLfortysevenScreenFail/PredOk. The ledger labels the screen "**post hoc**, descriptive" (round 11 B37, after the v12 results); the paper says only "descriptive", the label it also uses for preregistered estimates. The screen covers α = 1 warm starts only |

### 7 Scope (p8)
| # | Sentence (shortened) | V | Reason / ledger entry |
|---|---|---|---|
| 7-1 | "240 WikiText … (1.00 and 1.00), C1 (R2 = 0.00, n = 720 …, D ≥ 0.97) … freeze holds on BART-base and fails on T5Gemma under its original threshold" | S | CL17 |
| 7-2 | "9B–9B, four of six … hold under the original thresholds, five of six after the removal … (0.929 against 0.603) … (1.00) … (RRR-9 0.62)" | S | CL18 (Q25 mixed; G2 month failed) |
| 7-3 | "Smaller sizes repeat the weekday picture (exploratory)" | S | CL18 ladder |
| 7-4 | "unseen templates … mixed … alternating chains drift further … (confirmed) … Remark 1 failed its locked tests" | S | CL14, CL16 |
| 7-5 | "Gemma 2 2B … rank 6 composes (1.00) … D = 0.84 … (0.992 against 0.644)" | S | CL25 |
| 7-6 | "4 models … failed … two could not be run … one model and one domain" | S | CL25 note |
| 7-7 | "decays by 100 steps on all eight seeds (R100 = 0.01, n = 1,280) … oracle routing (median R30 = 0.04)" | S | CL13 |
| 7-8 | "beam search … C1 R2 ≤ 0.006 … C3-U4 cell falls from 0.906 to 0.887 (3 of 160) … against our expectation" | S | CL43 |
| 7-9 | "eight seeds in 3 combinations … binding … eight; the rest use three, except T5Gemma TFcycU … (one) and the slot readouts (one)" | SC | Several units have fewer than three admitted seeds and are not listed: CL22 longer horizons (3 of 21 admitted; fewer than 2 per combination except BART weekday), CL30 BART TFcycU (0 of 6), CL46 BART DR (0 admitted) |

### 8 Conclusion (p8)
| # | Sentence (shortened) | V | Reason / ledger entry |
|---|---|---|---|
| 8-1 | "In every form we tested, editors trained with the decoder objective alone write an instruction …" | SC | True for the editors that learn the step. Several configurations did not learn it: CL29 CV at the C1 setting (BART minus only; T5 H-const-weak), CL30 BART TFcycU (0 of 6), CL22 (18 of 21 not admitted), CL42 unadmitted editors (R1 ≤ 0.55) |
| 8-2 | "slot does not move …; a probe's label … does not make chains compose" | S | CL2, CL39 |
| 8-3 | **(v12 CONS2)** "editors of different attributes that do so compose with each other when decoded" | SC | CL50: C3-U4 BART mm mixed (0.44–0.98); a C3-U4 seed at 0.85 elsewhere |
| 8-4 | "exact closed-form step needs rank N−1 … mostly spend rank on the context … retain least the fundamental" | S | CL31 (descriptive), CL41, CL32 |
| 8-5 | "one decoded step reveals … but not editors trained against a probe or started from a state write …" | SC | Vote D flags 2 of 18 label-target cells (CL39); the warm-start part matches CL47 |
| 8-6 | **(v12 WS)** "started from a state write these objectives leave it" | **ST** | The TFcyc warm-start verdicts are mixed (CL47 counter_predictions), and TFcyc keeps its one-way chains at 1.00 |
| 8-7 | "no constant steering vector writes states exactly" | S | Math, consistent with CL20 and CL29 |
| 8-8 | "when rank is scarce, check the fundamental: its loss shows only at large displacements" | S | CL5, CL32 |

## (c) Problems that most need the authors' attention (ranked)

1. **The protocol statement does not fit how v12 was run (S3-5; also A10, I17, 6-15, 6-9).**
   - Section 3 says predictions were committed before any confirmation chain was decoded, that worlds were freshly generated apart from three named reuse cases, and that gates passed first.
   - The ledger contradicts this in three ways:
     - CL48 records that the MP "locked population was amended".
     - The MP inventory and screen, and the DXP readouts, are scored on chains decoded in earlier rounds. At least 6 of the 12 minus-path failures were already in the ledger before v12 (CL4: 1 BART seed; CL43: 5 of the further seeds).
     - G11_0 and G12_0 are entered as "post-lock gate" with outcome confirmed.
   - MP and DXP should be named among the reuse exceptions, and the amendment should be stated where the MP result is called "locked".

2. **The TFcyc warm-start result is "mixed" but is written as "leave" (A4, 8-6; also 4-31 and 4-34).**
   - The abstract and conclusion say the objectives "leave the state write". In the ledger, TFcyc is mixed on both backbones and keeps its one-way chains (1.00).
   - Section 4's "Each constraint keeps only what it constrains" is too strong: on BART, TFinv keeps none of the alternating chains it constrains (0.04). The intro's wording, "at most", is the accurate one.

3. **"Fail" has two meanings in the minus-path results (I8, 4-26, 6-15).**
   - The 12 "failures" are chains with R2N < 0.90. They include values such as 0.48 and 0.89, while Section 3 defines "fails" as ≤ 0.20.
   - Section 6 describes only one of the two missed failures (the one at 0.00); the other, at 0.89, sits just under the threshold and is not mentioned.

4. **The two-attribute (CONS2) results are generalised beyond the evidence (I7, 4-23, 8-3; A5 is borderline).**
   - Only RRR-16 and S-RRR are 1.00 throughout.
   - For C3-U4, the BART exception (both attributes moved down) has a mixed verdict, and one other C3-U4 seed is at 0.85, below the 0.90 threshold.
   - The reader-drift description leaves out that T5Gemma S-RRR also drifts (H-read-drift on all three direction pairs). CL50's own statement ("on BART-base") is too narrow for the same reason.

5. **The post hoc screen of the warm-started editors is under-labelled and left out of the summary (6-16, I17).**
   - The ledger calls it "post hoc, descriptive"; the paper calls it only "descriptive". It also covers α = 1 warm starts only.
   - The intro credits the latent screen with catching 10 of 12 minus-path failures, but does not mention that it predicted 10 of 48 failing warm-started chains would compose.

6. **A counter-case to "every editor that composed was given clean encodings" is left out (4-30).** CL46 shows that the T5Gemma re-encoding editor composed on the plus path; the sentence mentions only the BART failure.

7. **One table value has no ledger entry (T1-5).** Table 1 gives the BART C3-U4 minus-path R2N as 0.80 [0.77, 0.83] (n = 480). No macro or source exists for it; the ledger has only the per-seed values.

8. **"Misses" and "pass" overstate the step-1 result for label-target editors (A9, I16, 4-18, 6-9, 8-5).** The vote-model D flags 2 of the 18 label-target cells, not none.

9. **Some unlocked results are unlabelled, and some scope statements are too broad (S3-11, A6, 4-11, 4-32, 7-9, 8-1).**
   - Unlabelled: the slot-rank result in the abstract (descriptive), "C1 moving its write into the context" (descriptive in-plane share only), the ORD slot-only fit, and training length.
   - Too broad: "longer horizons do not help" is decided on one combination only; "the rest use three" seeds ignores units with 0–2 admitted seeds; "every form we tested" holds only for editors that learned the step.

10. **Minor.**
    - Table 2's "seeds" column counts (seed, cell) units.
    - Table 1's latent row shows the pooled statistic (0.931), not the locked L1 statistic (0.922), without saying so.
    - Section 4 labels the M1–M3 cosines "exploratory" although the ledger counts them under decided tests (an under-claim).
    - Section 5 calls N4/G3 "failed" while predictions_all records them as confirmed after the condition removal (conservative).


## 2026-12-07，审计复核（LEAD_ROUND11 B42）

- **对象**：`cc/round12` 上 B40–B41 完成后的 tectonic 编译（75 页），即 lead/round11 的正文。
- **范围**：
  - 第五轮论断审计中判为 SCOPE、STATUS、UNSUPPORTED 的 27 行；
  - `git diff lead/round10..lead/round11 -- paper/sections paper/main.tex` 中改过的每一句。
- **不是**完整审稿。R6 等 v13 写入后再做。
- **方式**：一个冷启动的 general-purpose 子代理，只拿 `paper/local_review/round5b/` 下的材料：
  - `paper.pdf`；
  - `flagged_rows.md`：27 行，照录第五轮审计原文；
  - `changes.diff`：上述 diff，30 个 hunk；
  - `FACTS.md`、`claims.yaml`、`predictions_all.json`。
- **限制**：子代理用 `.venv` 中现成的 pypdf 与 yaml，经 srun 在 defq 上运行，没有安装软件包，也没有改论文。
- **照录说明**：原文中会话 scratchpad 的绝对路径缩写为 "the session scratchpad `round5b_audit/`"，此外未改一字。
- **结论**：
  - **27 行**：
    - 原 STATUS 4 行：3 行改判 SUPPORTED（A4、6-16、8-6），1 行改判 SCOPE（S3-5）；
    - 原 UNSUPPORTED 1 行（T1-5，表 1 的 0.80）：改判 SUPPORTED，现由 CL4 的新宏支持；
    - 原 SCOPE 22 行：5 行改判 SUPPORTED，17 行仍为 SCOPE，其中 13 行正文未改；
    - 合计 SUPPORTED 9、SCOPE 18，没有 STATUS 或 UNSUPPORTED。
  - **改过的句子**：另有 35 行。SUPPORTED 31 行；SCOPE 4 行：
    - N19：训练长度与 ORD 的 slot-only 拟合未标注；
    - N22：C1 的平面内份额与交叉熵是描述性的，但放在标 "locked" 的段落里；
    - N40："G2-0 to G12-0, one per round"；
    - N41：附录 A 的 "known from earlier rounds"。
  - **剩余问题前三项**：
    1. "fail" 有两种口径（< 0.90 与 ≤ 0.20）；第 6 节只写了 MP 筛查两个漏判中的一个；
    2. 标签目标编辑器中有 2/18 被 D 标出，而摘要、引言、第 4 节写 "pass it"、"misses"；第 7 页的 6-9 与上一句相互矛盾；
    3. CONS2 中 BART C3-U4 mm 为 mixed（0.44–0.98），另有一个 seed 为 0.85，正文没有写 mixed。

### Claude 的核实备注（只陈述事实，不是回应）

1. **MP 锁定总体是否"锁定后修改"**（剩余问题第 4 项，A10、S3-5）：
   - v12 的 `DEVIATIONS.md` 第 15 项写明，总体（含"不计 9B-9B month C3U4 seed 50"等约定）写在 `results/mp_population.json`，"锁定前提交，lock12.py 记录其哈希"。
   - `claims.yaml` CL48 的原文是 "the locked population was amended before any prediction was computed"，没有写"锁定之后"。
2. **N41（"known from earlier rounds"）**：
   - `mp_population.json` 锁定总体中有 3 个 seed-格子的 minus 链在 v12 锁定后才解码：Gemma weekday C3U4 s45–47，字段 `minus_scheduled` 为 true。
   - 这 3 个格子的解码结果在锁定时并非已知。
3. **N40（各轮闸门）**：`predictions_all.json` 中的闸门条目只有 G8_0（"third amendment"）、G9_0、G10_0、G11_0、G12_0。

### 审计复核原文（照录）

# Round-5b re-audit: 27 flagged rows and the revision's changed sentences

Materials checked: `paper.pdf` (75 pages, main text pp. 1–8), `changes.diff`, `FACTS.md`, `claims.yaml` and `predictions_all.json`. Ledger counts were recomputed from `predictions_all.json` (370 entries). Extracted text and scripts are in the session scratchpad `round5b_audit/`.

## (a) Counts

**The 27 flagged rows**

| original → new | SUPPORTED | SCOPE | STATUS | UNSUPPORTED | REMOVED | total |
|---|---|---|---|---|---|---|
| STATUS (4) | 3 (A4, 6-16, 8-6) | 1 (S3-5) | 0 | 0 | 0 | 4 |
| UNSUPPORTED (1) | 1 (T1-5) | 0 | 0 | 0 | 0 | 1 |
| SCOPE (22) | 5 (I17, 4-31, 4-32, 4-34, 8-5) | 17 | 0 | 0 | 0 | 22 |
| **total** | **9** | **18** | **0** | **0** | **0** | **27** |

- No row is left as STATUS or UNSUPPORTED.
- 13 of the 27 rows were not edited at all: A6, A9, A10, I8, 4-11, 4-18, 4-23, 4-26, 4-30, 6-9, 6-15, 7-9, 8-3. All of them stay SCOPE. I8 and 6-15 were re-wrapped in the source, but their wording did not change.

**Changed sentences**

There are 35 new rows (14 further changed sentences point to one of the 27 rows instead):

| verdict | count |
|---|---|
| SUPPORTED | 31 |
| SCOPE | 4 (N19, N22, N40, N41) |
| STATUS | 0 |
| UNSUPPORTED | 0 |

## (b) The 27 flagged rows

| # | orig | new | Revised sentence (page) | Basis |
|---|---|---|---|---|
| A4 | ST | **SUPPORTED** | "started from a state-writing editor these objectives do not keep the state write" (p1) | CL47 en: "do not keep it". The sentence now only rules out H-ws-stay. That is true for all five objectives, and it is compatible with TFcyc being mixed (v12 WS/WS-TFcyc/bart and /t5 are mixed; TFcycOneWayMin 1.00, TFcycAltMax 0.00). It no longer claims H-ws-leave. |
| A6 | SC | SC | "On the slot an exact step needs rank N−1, as for an ideal code" (p1; unchanged) | CL31: slot r* = N−1 is descriptive (CLthirtyoneSlotCells 8). Still stated without qualification. |
| A9 | SC | SC | "editors trained against a probe of the slot or started from a state write pass it without composing, so the check is a screen, not a certificate" (p1; unchanged) | CLthirtynineFlagged = 2 of 18, so "pass it" holds for 16 of 18 cells. The warm-start part holds (CLfortysevenDMax 0.00). |
| A10 | SC | SC | "All confirmatory tests were preregistered in 12 sequential rounds; we report every locked prediction, the conditions removed before locking and the expectations that failed." (p1; unchanged) | CLmetaRounds 12 and CL37 (17) hold. Residual: CL48's locked population "was amended" after the lock, and the MP and DXP re-analyses ran on chains already decoded. Both are disclosed only in §3 and App. A, not here. Weaker than before. |
| I7 | SC | SC | "With a month and a weekday editor applied in turn, state writes still decode correctly after 24 steps per attribute, though a learned reader of the edited states can misread them." (p1) | The instruction-write half was removed. The state-write half is unchanged in substance: v12 CONS2/bart/C3U4/mm/decode is **mixed** (0.44–0.98), CLfiftyCThreeOtherMin = 0.85, and Fig. 1 treats C3-U4 as a state write. |
| I8 | SC | SC | "Editors trained with the state target can compose, though 12 of the 97 seed-cells that compose on the plus path fail on the minus path, mostly on month and hour." (pp1–2; re-wrapped only) | CL48: 97/12/11 hold. But "fail" here means R2N < 0.90 (CLfortyeightFail note), while §3 (p3) defines failure as ≤ 20%. The set includes 0.48 (CL4) and 0.89 (CLfortyeightMissedMaxDec). |
| I16 | SC | SC | "92 of the 157 cells it accepts in that round do not compose, and editors trained against a probe of the slot or started from a state write pass it without composing" (p2) | "in that round" now scopes 92/157 correctly (CL36, descriptive, one grid). The probe part still conflicts with CLthirtynineFlagged = 2 of 18. |
| I17 | SC | **SUPPORTED** | "it caught 10 of the 12 minus-path failures above (locked), but predicted that 10 of the 48 failing chains of warm-started editors would compose (post hoc)" (p2) | CL48 (v12 MP/screen decided H-screen-catch) gives 10/12. CLfortysevenScreenPredOk/Fail = 10/48, post hoc. The omission flagged last round is fixed. The amended population is disclosed in App. A (p13). |
| S3-5 | ST | **SC** | "…committed before the round decoded any confirmation chain; … Two twelfth-round tests, the minus-path screen and the readout comparison, were locked before any of their predictions was computed but on chains whose decoded outcomes were already known." (p3) | Conflict (3) is fixed. Conflict (1) does not hold up: G11_0 and G12_0 are gates run after the lock, which matches "sanity gates had to pass first". Residual: CL48's "locked population was amended" (after the lock, before predictions) is not mentioned here, only in App. A (p13). "Locked before any prediction was computed" reads as if the locked population was used. |
| S3-11 | SC | SC | "Table 9 lists every claim with its status; results that were not locked are labelled exploratory or descriptive." (p3; unchanged) | Improved: the WS screen is now "post hoc", R7 is labelled "descriptive", and "into the context" was removed. Still unlabelled in the main text: the training-length need (CL4, exploratory; p5 "one-step C3 needs enough training"), the ORD slot-only fit (CL41, descriptive; p5), and the new C1 in-plane / cross-entropy numbers (CL47, descriptive) inside the "locked" WS paragraph (p6). |
| 4-11 | SC | SC | "(C1-U4: one-way R2N = 0.00 and 0.00, n = 480 and 320), a step counter; longer horizons do not help (Appendix D)" (p4; unchanged) | CL3 holds. CL22 is decided only on BART weekday; the other combinations are descriptive (< 2 admitted editors). |
| 4-18 | SC | SC | "…so they are not instruction writes in the sense of Section 6, and the step-1 check misses them." (p4; unchanged) | CLthirtynineFlagged 2 of 18. |
| 4-23 | SC | SC | "over 24 steps per attribute in either direction, RRR-16 and S-RRR still decode correctly (1.00), as does C3-U4 except with both attributes moved down on BART-base (0.44–0.98; locked)" (pp4–5; unchanged) | CLfiftyStateMin 1.00 holds. The exception's verdict is **mixed** (CONS2/bart/C3U4/mm/decode) and is not named. CLfiftyCThreeOtherMin 0.85 is below 0.90. |
| 4-26 | SC | SC | "12 of the 97 … fail there, 11 of them on month or hour, among them 1 of the 3 seeds of Table 1 on BART-base (descriptive; …)" (p5; unchanged) | Counts hold (CL48, CL4). "Fail" still means < 0.90, not the §3 definition (≤ 0.20); the Table 1 seed is at 0.48. |
| 4-30 | SC | SC | "Trained from the identity, every editor that composed was given clean encodings … re-encoding the editor's own decoded output as the target was not learned on BART-base (exploratory, Appendix D.2)." (p5; unchanged) | CL46: on T5Gemma the re-encoding editor composed on the plus path (minus path within the seed spread). This is still omitted. |
| 4-31 | SC | **SUPPORTED** | "Trained from RRR-16 instead of the identity (locked; BART-base and T5Gemma month, 3 seeds each), the same objectives do not keep the state write, although each editor still takes the first step as one (D ≤ 0.00)" (p5) | CL47 en "do not keep it"; CLfortysevenSeeds 3; CLfortysevenDMax 0.00. Consistent with 8 H-ws-leave verdicts plus 2 mixed. |
| 4-32 | SC | **SUPPORTED** | "C1, C1-U4 and PC1 fail on every path (R2N ≤ 0.00);" (p5) | CLfortysevenNoStateMax 0.00. "Into the context" was removed; the in-plane share moved to N22. |
| 4-34 | SC | **SUPPORTED** | "TFcyc keeps the one-way chains (1.00) but not the alternating ones (0.00), and TFinv no one-way chain and the alternating ones only on T5Gemma (0.86–1.00), although we had expected both constraints to keep the state write." (pp5–6) | TFcycOneWayMin 1.00, TFcycAltMax 0.00, TFinvOneWayMax 0.00, TFinvAltTfive 0.86–1.00. Expectation: H-ws-stay for TFcyc and TFinv (against expectation, or mixed). The overbroad "keeps only what it constrains" is gone. |
| T1-5 | U | **SUPPORTED** | Table 1: "Unrolled CE + L2 C3-U4, one-way minus R2N 0.80 [0.77, 0.83] (480) / 1.00 [0.977, 1]† (320), descriptive" (p5) | New macros: CLfourCThreeMinusBartPooled 0.80, Lo 0.77, Hi 0.83, N 480; CLfourCThreeMinusTfivePooled 1.00, Lo 0.977, N 320. The status (descriptive) matches CL4's nature. |
| 6-9 | SC | SC | "On the 18 label-target cells, which the vote model misses, the probe and equal weights flag 0 and 2 and Dre all 18 (locked)." (p7; unchanged) | CL49 0/2/18 holds (3 decided, as expected). "Which the vote model misses" contradicts the paragraph above on the same page ("D ≥ 0.5 flags only 2 of the 18", CL39). The known-chain reuse is now disclosed in §3. |
| 6-15 | SC | SC | "on the minus path it predicted 10 of the 12 failures and all 85 successes … (locked, against our expectation), missing one chain that fails at 0.00 while the readout stays correct." (p7; re-wrapped only) | CL48 10/12 and 85/85 hold. Two failures were missed (MissedMinDec 0.00, MaxDec 0.89), but the main text describes one; App. G (p60) describes both. "Failures" means < 0.90. The population amendment appears in App. A only. |
| 6-16 | ST | **SUPPORTED** | "For the warm-started editors it predicted that 10 of their 48 failing one-way chains compose (post hoc)." (p7) | CLfortysevenScreenFail/PredOk 48/10, "post hoc, descriptive", α = 1 warm starts (the editors of §4's WS paragraph). |
| 7-9 | SC | SC | "The main trained-editor results rest on eight seeds in 3 combinations … the rest use three, except T5Gemma TFcycU on month (one admitted seed) and the slot readouts of Section 4 (one)." (p8; unchanged) | Units with fewer than three seeds are still not listed: CL22 (fewer than 2 admitted outside BART weekday), CL30 BART TFcycU (0 of 6), CL46 BART DR (0 admitted). |
| 8-1 | SC | SC | "Trained from the identity with the decoder objective alone, editors of every form we tested write an instruction that the decoder carries out, over one step or several and with closure or inverse constraints…" (p8) | The "from the identity" qualifier fixes the warm-start case. Still overbroad for configurations that never learn the step: CL29 CV at the C1 setting, CL30 BART TFcycU 0/6, CL22 18 of 21 not admitted, CL42 R1 ≤ 0.55. |
| 8-3 | SC | SC | "editors of different attributes that do so compose with each other when decoded" (p8; unchanged) | CL50: BART C3-U4 mm mixed (0.44–0.98); one seed at 0.85 elsewhere. |
| 8-5 | SC | **SUPPORTED** | "compared with a readout of the slot it reveals instruction writes but not every edit that fails" (p8) | CL36 (33/33; 92/157 accepted without composing). Label-target editors are not instruction writes by §4's definition, so the 2 of 18 cells no longer conflict. |
| 8-6 | ST | **SUPPORTED** | "a probe's label and algebraic constraints did not suffice, and from a state write they kept at most the chains they constrain" (p8) | CL47: PC1 0.00 on all paths, TFcyc keeps one-way, TFinv alternating on T5 only (BART 0.04). "At most" covers all of these. |

## (c) Changed sentences in changes.diff

Rows that coincide with a flagged row are given by reference only.

| # | Location (file / hunk; PDF page) | New sentence (shortened) | Verdict | Basis |
|---|---|---|---|---|
| N1 | main.tex @@-34 (abstract; p1) | "editors trained from the identity with the decoder objective alone pass the one-step test yet write an instruction … chains break within a few steps past the training horizon" | SUPPORTED | CL1, CL3, CL21. The qualifier is correct now that WS exists. |
| N2 | main.tex @@-34 (p1) | "This holds for low-rank, full-rank, MLP and LoReFT editors, a single optimised vector, and closure or inverse constraints; the target state's label read by a frozen probe does not make chains compose either" | SUPPORTED | CL21 (4/4), CL29 CV-best (4/4, 12/12 seeds), CL30 (10/10 judged cells), CL39 (R2N max 0.00, 63 editors). The sentence is conditioned on editors that pass the one-step test. |
| — | main.tex @@-34 (p1) | "started from a state-writing editor these objectives do not keep the state write" | → A4 | |
| N4 | 01_intro @@-24 (p1) | "Training along longer chains yields a step counter, a closure constraint without a target encoding is satisfied by cycling an instruction, and the target state's label … does not help either." | SUPPORTED | CL3 (confirmed), CL30, CL39. The removed "within three steps past the fourth" detail is now in §4 as descriptive. |
| — | 01_intro @@-24 (p1) | "state writes still decode correctly after 24 steps per attribute, though a learned reader … can misread them" | → I7 | |
| — | 01_intro @@-24 (pp1–2) | "12 of the 97 seed-cells … fail on the minus path" (re-wrap) | → I8 | |
| N7 | 01_intro @@-24 (p2) | "Started from a closed-form state write, the objectives without a state target do not keep it (locked)." | SUPPORTED | CL47, same basis as A4. The locked WS unit has 8 H-ws-leave and 2 mixed verdicts, none H-ws-stay. |
| N8 | 01_intro @@-41 (p2) | Header "One decoded step flags instruction writes, not all failures." | SUPPORTED | CL36 (92 of 157 accepted cells fail). |
| N9 | 01_intro @@-41 (p2) | "…flags every editor trained from the identity … (33 of 33 cells in one round) and none of the 165 closed-form, state-supervised and frozen-plane cells, but it cannot certify composition" | SUPPORTED | CL36: Detect 33/33, FalseAlarm 0/165 (descriptive grid). The probe / equal-weights parenthetical was removed. |
| — | 01_intro @@-41 (p2) | "92 of the 157 cells it accepts in that round … pass it without composing" | → I16 | |
| — | 01_intro @@-41 (p2) | "it caught 10 of the 12 … (locked), but predicted that 10 of the 48 … (post hoc)" | → I17 | |
| N12 | 03_setup @@-19 (p3) | "Editors are trained from the identity unless stated." | SUPPORTED | Method statement. The only non-identity start is the WS unit (CL47), and it is stated. |
| N13 | 03_setup @@-34 (p3) | "…D ≤ 0.2 a state write at the first step, which says nothing about later steps." | SUPPORTED | CL36 (D ≤ 0.20 does not imply composition). |
| — | 03_setup @@-42 (p3) | "Two twelfth-round tests … were locked before any of their predictions was computed but on chains whose decoded outcomes were already known." | → S3-5 | |
| N15 | 03_setup @@-49 (p3) | "75 of the 160 decided tests went as expected, 19 against and 66 had no recorded expectation (Table 4 gives them by round)." | SUPPORTED | CL38: AsExpected 75, Against 19, None 66, Decided 160. Recomputed from predictions_all, including v12 (32/9/18). |
| — | 03_setup @@-49 (p3) | "results that were not locked are labelled exploratory or descriptive" | → S3-11 | |
| N17 | 04_instr @@-73 (p4) | "unrolled editors succeed for their four training steps (R4 ≥ 0.95) and fail within three more (R7 = 0.00; descriptive), although we had expected them to compose at β ≥ 1." | SUPPORTED | CLthirtynineUfourRfourMin 0.95, UfourRsevenMax 0.00. v11 PC/PCU4/b1 and b10 are against expectation. The chain failure itself is locked (CL39). |
| N18 | 04_instr @@-81 (p5) | "a frozen two-headed reader …, which reads RRR-16's states after the first step (1.00), reads the weekday after 24 steps per attribute in only 0.82–0.88 … for RRR-16 and 0.77–0.82 for S-RRR on BART-base (against our expectation), 0.74–0.76 for S-RRR on T5Gemma and as few as 0.16 for C3-U4 (chance: 1/7); only RRR-16 on T5Gemma is still read correctly (1.00)." | SUPPORTED | CL50: ReadRRRBartStepOne 1.00 (BART control), ReadRRRBart 0.825–0.875, ReadSRRRBart 0.769–0.819, ReadSRRRTfive 0.74–0.76, ReadCThreeWdMin 0.156, ReadRRRTfiveMin 1.00. "Against expectation" matches the six counter_predictions (BART RRR16 and SRRR read). |
| N19 | 04_instr @@-94 (p5) | "The state target is not always sufficient: one-step C3 needs enough training, and LoReFT trained with it composes in three of four combinations but not on T5Gemma month (0.00, a condition removed before its lock; Appendix D)." | **SCOPE** | The LoReFT part holds (CL21: LCthreeMin 1.00, LCthreeTfive 0.00; dropped condition in CL37). The training-length part is exploratory (CL4 nature) and unlabelled. The ORD slot-only fit in the same line is descriptive (CL41) and also unlabelled. |
| — | 04_instr @@-103 (p5) | "Trained from RRR-16 … do not keep the state write, although … (D ≤ 0.00)" | → 4-31 | |
| — | 04_instr @@-103 (pp5–6) | "C1, C1-U4 and PC1 fail on every path …; TFcyc keeps …, TFinv …, although we had expected both constraints to keep the state write." | → 4-32, 4-34 | |
| N22 | 04_instr @@-103 (p6) | "C1 keeps at most 0.07 of its write's energy in the slot's planes (RRR-16: 0.86–0.92) while its training cross-entropy falls by at least 3 orders of magnitude: the decoder objective leaves a state write even when started at one, so C1's failure from the identity is not only one of the path." | **SCOPE** | The numbers hold: CLfortysevenCOneInplaneMax 0.07, RefInplane 0.86–0.92, CEOrders 3. But all three are *descriptive* in the ledger and unlabelled inside a paragraph opened with "(locked; …)". The conclusion "leaves a state write even when started at one" rests on the locked WS-C1 H-ws-leave (bart, t5) and holds. |
| N23 | 05_state @@-24 (p6) | "On T5Gemma month the full-sequence fit already captures much of the code at N−1 (0.59 and 0.67 when applied to the slot), so that combination is mixed." (re-wrap; the slot-fit-on-all-tokens sentence was deleted) | SUPPORTED | CLfortyoneTfiveMonthPlus 0.59, Minus 0.67. CL41 nature: T5Gemma month mixed. |
| N24 | 05_state @@-24 (p6) | "the fit retains 0.12–0.89 of the fundamental's one-step change, in each combination less than of any other plane (at least 0.53)" | SUPPORTED | CL32 (confirmed, v10 RK_fund 5 of 5): RhoOne 0.12–0.89, RhoOtherMin 0.53, Fund 5. The per-combination ordering is what was locked. "At least 0.53" is a pooled minimum below 0.89, but "in each combination" makes the sentence correct. |
| N25 | 06_detect @@-1 (p6) | Header "One decoded step flags instruction writes, not all failures." | SUPPORTED | CL36 and CL9. |
| N26 | 06_detect @@-12 (p7) | "92 of the 157 cells of that grid with D ≤ 0.2 do not compose." | SUPPORTED | CL36 FalseAccept 92/157 (descriptive; the grid is labelled descriptive in the preceding sentence). |
| N27 | 06_detect @@-39 (p7) | "its errors are mostly over-estimates (post hoc; Appendix D)." | SUPPORTED | CL15: Over 6,601 vs Under 2,656; T5 482 vs 27. |
| N28 | 06_detect @@-39 (p7) | "D … tells whether an editor's first step leaves the slot at the source, as an instruction write does; such an editor should not be chained." | SUPPORTED | CL9 and CL36. The readout returns the source state in 160/160 worlds (p4). |
| N29 | 06_detect @@-39 (p7) | "failures after a full cycle occur (Section 4), and we have not tested whether two cycles suffice." | SUPPORTED | CL43 (minus-path drops at step 13 or later), CL48. A limitation, honestly stated. |
| — | 06_detect @@-39 (p7) | "on the minus path it predicted 10 of the 12 failures … missing one chain that fails at 0.00" (re-wrap) | → 6-15 | |
| — | 06_detect @@-39 (p7) | "…10 of their 48 failing one-way chains compose (post hoc)." | → 6-16 | |
| N32 | 07_scope @@-6 (p8) | "four of six locked tests hold under the original thresholds, five of six after the removal of one condition: instruction writes, the spectrum, the latent prediction (0.929 against 0.603) and C3-U4 on the plus path; the freeze test fails on month, and operators below the predicted rank do not all fail (RRR-9 0.62)" | SUPPORTED | CL18 (mixed, v8 Q25): G1 and G3–G6 hold, G/month/G2 failed, G3 month F1 dropped before the lock. CLeighteenAgree 0.929, Naive 0.603, RnineMonth 0.62. The numbers were only removed, not changed. |
| — | 08_concl @@-1 (p8) | "Trained from the identity … editors of every form we tested write an instruction…" | → 8-1 (8-3 unchanged) | |
| — | 08_concl @@-1 (p8) | "it reveals instruction writes but not every edit that fails" | → 8-5 | |
| — | 08_concl @@-1 (p8) | "…from a state write they kept at most the chains they constrain." | → 8-6 | |
| N38 | 09_statements @@-10 (p9) | "…committed before its confirmation data were decoded (two re-analyses of earlier chains aside; Section 3)." | SUPPORTED | Matches the new §3 and App. A disclosures (MP and DXP on known chains). The population amendment concerns the content of the lock, not its timing. |
| N39 | A_protocol @@-2 (p11) | "The work consists of 12 preregistered rounds, labelled v1–v12 in the tables" | SUPPORTED | CLmetaRounds 12; lock_commits v1–v12. |
| N40 | A_protocol @@-28 (p11) | "Every round opens its post-lock runs with a sanity gate … (gates G2-0 to G12-0, one per round …)" | **SCOPE** | The G12-0 extension holds (G12_0 confirmed). But predictions_all has no G3_0 (and no v1 gate), so "every round … one per round" is broader than the ledger. This problem predates the revision. |
| N41 | A_protocol @@-77 (p13) | "Its two re-analyses, the minus-path screen and the readout comparison, ran on chains whose decoded outcomes were known from earlier rounds; only their predictions were new." | **SCOPE** | Holds for DXP (v11 confirmation chains, CL49). For MP, App. G (p60) says the inventory decoded "the minus chains that had not been decoded" (CL48: inventory descriptive). The ledger does not record when, so "known from earlier rounds" is not established for those chains. §3's "already known" is the safer wording. |
| N42 | A_protocol @@-77 (p13) | "the eleventh round's 43 locked tests split into 24 as expected, 8 against (3 of them mixed) and 11 without an expectation, and the twelfth round's 62 (its gate aside) into 32, 11 and 19" | SUPPORTED | Recomputed. v11: 24/5/7 decided plus 7 mixed (3 with an expectation → against, 4 → none) = 24/8/11 of 43. v12: 32/9/18 plus 3 mixed (both TFcyc have an expectation → against; CONS2 C3U4 mm has none) = 32/11/19 of 62. Matches CLthirtyeightEleven* and CLthirtyeightTwelve*. |
| N43 | C_theory @@-38 (p43) | Prop. 1: "If T(c(x)) = c(x+1) for every x, the successor being cyclic (N−1 ↦ 0), then r ≥ dim S" | SUPPORTED | Math clarification; the statement is correct with the cyclic successor made explicit. |
| N44 | C_theory @@-130 (p44) | "…2cos(πgcd(k,N)/(2N)), slightly less, otherwise; comparisons of ηk across planes allow for this." | SUPPORTED | Ceiling checked: max over t of \|e^{iθt} − 1\| is 2 iff N/gcd is even, else 2cos(π gcd/(2N)). Wording change only. |
| N45 | C_theory @@-149/157/167 (p45) | Prop. 3(c): "wrong at step t ≢ 0 (mod N) whenever λjδj(t) ≥ Λ¬j(t), … start state then scores at least as high as the gold state (a tie counts as an error)"; (f) with "≤"; proof of (c) "…which is at least −λjδj(t), the gold state's score." | SUPPORTED | Checked: start score −Λ¬j(t) ≥ gold score −λjδj(t) iff λjδj(t) ≥ Λ¬j(t). In (f), start −λjδj(1) vs gold −Λ¬j(1). The tie convention is now stated consistently. |
| N46 | C_theory @@-203 (Remark 1; p46) | "…so does a minimizer of Proposition 2 with A = 0, such as the minimum-norm one; a general minimizer also carries such an error ϵ forward but adds P_U Aϵ to it. Minimizers cannot themselves create errors B±, since their range lies in S" | SUPPORTED | Consistent with Prop. 2(a), where Δ = P_U(Ω−I)P_S + P_U A(I−P_S): for ε ⊥ S, Δε = P_U Aε ∈ U ⊆ S. This fixes the R5 math issue. |
| N47 | D_impl @@-220 (p74) | GPU hours "… 30.7 and 6.00 for the first to the twelfth round, 125.4 in total" | SUPPORTED | CLmetaGpuVtwelve 6.00. The sum of v1–v12 is 125.4 = CLmetaGpuTotal. Cosmetic: "6.00" has two decimals, the others one. |
| N48 | G_analyses @@-108 (p55) | "These chains have 12 plus steps per attribute; the twelfth round ran 2N steps per attribute in both directions (Section 4)." | SUPPORTED | CL50 ran 24 steps per attribute with pp/mm/pm. Minor: 24 equals 2N for month but exceeds 2N for weekday (N = 7), so "at least 2N" would be exact. |
| N49 | G_analyses @@-150 (p60) | "…(C1-U4 trains its plus and minus editors together; TFcyc with β = 10⁻¹ on BART-base and 1 on T5Gemma, TFinv with 1 and 10, PC1 with 1), and tested on the fifth round's confirmation worlds; all editors passed admission at the first step." | SUPPORTED | Admission: CLfortysevenROneMin 1.00, Seeds 3. The β values are a method detail with no ledger entry: nothing contradicts them, but they cannot be checked against the ledger. |
| N50 | G_analyses @@-150 (p60) | "As C1 moved away from its start, its training cross-entropy fell by at least 3 orders of magnitude." | SUPPORTED | CLfortysevenCEOrders 3 (descriptive; this is the appendix analysis paragraph). |

(Numbering follows the source order. N3, N5, N6, N10, N11, N14, N16, N20, N21, N30, N31, N33–N37 are the references marked "—". Pure re-wraps without claims and deletions, such as the conclusion's last sentence and the old "§3 v11/v12 counts", have no row.)

## (d) Remaining problems, ranked

1. **Two meanings of "fail" in the minus-path screen, and one of its two misses left out (I8, 4-26, 6-15).** "12 … fail" uses R2N < 0.90, but §3 defines failure as ≤ 0.20. The set includes 0.48 and 0.89, and App. G itself says three chains end "between the two thresholds of Section 3". §6 says "missing one chain that fails at 0.00", but CL48 records two misses; the other is at 0.89. App. G (p60) states both. Suggested fix: say "do not compose (R2N < 0.90)" and "missing two chains, one at 0.89 and one at 0.00".
2. **The step-1 check and the label-target editors: "pass it" or "misses" against 2 of 18 flagged (A9, I16, 4-18, 6-9).** The conclusion is fixed (8-5), but the abstract, intro and §4 still say probe-trained editors pass. 6-9 ("which the vote model misses") contradicts the sentence just above it on p7 ("flags only 2 of the 18"). Suggested wording: "16 of 18 … pass".
3. **The two-editor result (CONS2) shown cleaner than its verdict (I7, 4-23, 8-3).** The BART C3-U4 both-minus verdict is *mixed* (0.44–0.98) and never called mixed, and one C3-U4 seed elsewhere is at 0.85 (< 0.90). Meanwhile the intro and conclusion say state writes "still decode correctly" and "compose with each other", with C3-U4 counted as a state write in Fig. 1.
4. **Minus-path screen protocol (S3-5, A10, 6-15, N41).** The post-lock amendment of the locked population (CL48 nature) appears only in App. A. §3 says "locked before any of their predictions was computed", which suggests the population was untouched. N41's "known from earlier rounds" sits uneasily with App. G's statement that the inventory decoded minus chains not decoded before.
5. **Unlabelled non-locked results in the main text (S3-11, N19, N22).**
   - Training length (CL4, exploratory), p5.
   - The number-words (ORD) slot-only fit (CL41, descriptive), p5.
   - The C1 in-plane share and cross-entropy drop (CL47, descriptive), p6: unlabelled inside a paragraph marked "locked".
6. **Generalisations over configurations that never learned the step (8-1, 4-11, 7-9).** "Editors of every form we tested write an instruction" and "longer horizons do not help" leave out the unadmitted or unlearned cells: CL22 (3 of 21 admitted), CL30 BART TFcycU (0/6), CL29 CV at the C1 setting, CL42 (R1 ≤ 0.55). The seed-count list in §7 does not mention these thin units either.
7. **The T5Gemma re-encoding success is still omitted (4-30).** CL46: the re-encoding editor composed on the plus path on T5Gemma. This bears on "every editor that composed was given clean encodings".
8. **Abstract states the slot rank N−1 without qualification (A6).** It is descriptive (CL31).
9. **Minor.**
   - "Gates G2-0 to G12-0, one per round" has no G3-0 (or v1 gate) in the ledger (N40).
   - "6.00" GPU hours has a different number of decimals from the other rounds (N47).
   - "2N steps per attribute" is exact only for month (N48).

## 2026-12-07，第六轮审稿（R6，LEAD_ROUND13 B46）

- **对象**：`cc/round14` 上 B45 完成后的提交 f52219a（lead/round13 加 v13 台账），tectonic 编译，81 页。
- **方式**：
  - 按 LEAD_ROUND13 第 5 节 B46，派一个冷启动的 general-purpose 子代理。它没看过写作过程。
  - **材料**：会话 scratchpad `round6/` 下的副本，共五个文件：
    - `paper.pdf`；
    - 台账 `claims.yaml`、`numbers.tex`、`predictions_all.json`；
    - `REQUIREMENTS.md`。
  - **REQUIREMENTS.md 的内容**：
    - 审稿表（第五轮的格式加"Questions"一节）；
    - 必查项 a(i)–a(iv)；
    - ICML 第一阶段；
    - 第五轮 M1–M8 的原文，照录本文件第五轮审稿的 "Major comments"；
    - 第十三轮各单元的设计与报告；
    - 篇幅；
    - 论断审计（SUPPORTED / SCOPE / STATUS / UNSUPPORTED）；
    - 附录 C 的数学核对。
  - **约束**：不得打开其他文件，不看计划与报告，不用 git，只写 `round6/work/`。
- **限制**：
  - **运行环境**：子代理用 `.venv` 里现成的 pypdf、numpy、scipy、yaml，没有安装软件包。已核对 `round6/`：没有 venv、pyvenv.cfg、site-packages 或 wheel。
  - **违规一次**：子代理自己报告，统计审计表时在登录节点误敲了一次空的 `python3 -`，没有带脚本，没有执行任何内容，也没有写任何文件。这违反了"Python 只经 run.slurm 运行"的要求。它的脚本 `theory_check.py`、`dft_planes.py` 等都经 `sbatch --wait` 在 defq 上用 srun 运行（作业 77395–77402）。
  - **看不到图**：集群上没有 PDF 光栅化工具，审稿人只能看图注与提取出的坐标轴文字。
  - **照录**：三份报告是子代理写成的文件，原文照录在下面，未改一字。报告中没有绝对路径。
- **结论**：
  - **审稿**：6/10，置信度 4/5。前五轮分别是 3、4、5、6、6。若 M1 不改，审稿人会降到 5。
    - **第一阶段**：不会被筛掉。AI Disclosure 中的占位 "[v11: authors to confirm the wording.]" 仍在。
    - **第五轮 M1–M8**：M7 已解决（到 4N）；其余七项部分解决。
    - **主要意见**：
      - M1：摘要、第 4 节、结论、CL54 与 D.4 说状态监督的编辑器"沿训练过的单向展开链组合"，但附录 G 写明 U4 训练会抽取 plus、minus 与交替路径（长 1–4）。
      - M2：摘要与引言的 "all started from a state write pass it without composing" 按字面是错的。热启动的 C3-U4 与 TFcyc 都是 D = 0 且组合。
      - M3：热启动的比较挑选了数据：
        - "at most 0.41" 漏掉了 TFcyc 与 TFinv；
        - 距离只算了 plus 路径；
        - 平面内份额区分不了组合与不组合；
        - BART month 交替链上，热启动不如从恒等映射训练的编辑器。
      - M4：指令 / 状态二分（标题；第 3 节把 D ≤ 0.2 称为 "a state write"）已不能涵盖观察到的行为。
      - M5：长链结论只有到 4N 的单向链支持，没有超过 2N 的交替链，也没有生存曲线。
      - M6：筛查看不到槽位以外的写入（WSS 12 个漏判中 9 个是 C1）；92/157 仍只来自第十轮的网格。
      - M7：第 5 节 "DFT 投影得到正交的谐波平面" 只对理想码成立；命题 2 被用于整序列拟合。
      - M8：区间没有反映 seed 间的变化。另有几处收尾问题：
        - 占位符；
        - "224" 应为 225；
        - 表 6 缺 v13；
        - 表 21 缺热启动编辑器；
        - D.4 说 RRR-16 在 0.92 "不组合"，而 0.92 高于 0.90 的阈值。
  - **数学**：
    - 引理 1、命题 1–3 与 Remark 1 在各自的假设下成立。20,000 个随机构型的数值检查中没有违反。
    - **E1**：第 5 节说平面正交，这只对循环（理想）码成立，文中没有测量平面之间的夹角。
    - **E2**：U4 的训练路径与"单向链"的解释相矛盾（同审稿 M1）。
  - **论断审计**：256 项，SUPPORTED 211、SCOPE 24、STATUS 7、UNSUPPORTED 14。
    - 用 predictions_all.json 复算的账目与表 4 完全一致：380 项；比率 0.74 / 0.52 / 0.63。
    - 唯一不符：v1–v9 应为 225 项，正文写 224。
- **正文未改**。由负责人逐条决定如何回应。

### Claude 的核实备注（只陈述事实，不是回应）

1. **224 与 225**：
   - `\CLthirtysevenPredictions` = 224，读自 `experiments/composability_mechanisms_v9/results/dr.json` 的 `rate_with/n`，是第十轮算的。
   - `predictions_all.json` 中 v1–v9 现在有 225 行（其中 demoted 17）。多出的一行是 B44 加入的 v3 门槛 `G3_0`（predictions_table.py INLINE_GATES）。
   - 正文中用到这个宏的地方：`03_setup.tex` 第 47 行，`A_protocol.tex` 第 179 行。
2. **审稿 M1 / 数学 E2（U4 的训练路径）**：
   - `D_implementation.tex` 第 16 行："each update draws a path type (plus$^S$, minus$^S$, alternating) and a length $S$ uniformly from $\{1,\dots,4\}$"。
   - 第五轮的训练代码 `experiments/composability_mechanisms_v4/lib5.py` 第 589 行：`kind = rng.choice(('plus', 'minus', 'alt'))`。
   - 本备注没有逐一核对 ALT 中每个 C3-U4 家族的编辑器是否都由这一函数训练。
3. **审计 R13-10（表 6 缺 v13）**：
   - 表 6 由 `scripts/timeline_table.py` 生成。B45 漏了 v13 一行。
   - 已在 `cc/round14` 535b10f 补上：首次提交、锁定与报告日期都取自 git。
   - 审稿人看的是补之前的 PDF（f52219a）。补后仍是 81 页，第 8 页余量仍是 11.0 行。
4. **表 21 缺热启动编辑器**：表 21 是 `D_implementation.tex` 中负责人手写的 `tab:impl`。按规定本轮没有改动。
5. **AI Disclosure 占位符**：在 `09_statements.tex` 的 `\vXI{authors to confirm the wording.}` 中，按规定保留。

### 审稿与数学核对

全文见 `paper/REVIEW_R6.md`。

### 论断审计原文（照录）

# Part B - Claim audit (round 6)

Sources used: paper.pdf (text extracted page by page with pypdf; figures could not be rendered, so figure contents are
judged only from their extracted axis labels/legends and captions), claims.yaml (claim ids CLn and macro values),
numbers.tex, predictions_all.json (ledger ids such as v13/WSS). Verdicts:
SUPPORTED = the sentence matches the cited claim/macro/ledger entry and its status;
SCOPE = the numbers are right but the sentence generalises beyond them, pools inconsistently, or omits an exception that
changes the reading;
STATUS = right content, wrong or missing status (locked/descriptive/exploratory, or a stale/missing record);
UNSUPPORTED = contradicted by the paper's own tables/appendices/ledger, or no source.

## (a) Counts per section

| section | rows | SUPPORTED | SCOPE | STATUS | UNSUPPORTED |
|---|---|---|---|---|---|
| Abstract | 15 | 9 | 4 | 0 | 2 |
| 1. Introduction | 29 | 23 | 2 | 2 | 2 |
| 3. Setting and protocol | 22 | 18 | 2 | 1 | 1 |
| 4. Decoder-trained edits write instructions | 53 | 42 | 8 | 1 | 2 |
| 5. What composable edits preserve | 21 | 18 | 2 | 0 | 1 |
| 6. Detecting instruction writes and predicting composition | 24 | 23 | 1 | 0 | 0 |
| 7. Scope | 14 | 14 | 0 | 0 | 0 |
| 8. Conclusion | 15 | 10 | 3 | 0 | 2 |
| Main-text figure and table captions | 8 | 7 | 1 | 0 | 0 |
| Table 1 rows | 14 | 13 | 1 | 0 | 0 |
| Table 2 rows | 10 | 10 | 0 | 0 | 0 |
| Thirteenth-round sentences outside the sections above | 31 | 24 | 0 | 3 | 4 |
| **total** | 256 | 211 | 24 | 7 | 14 |

## (b) Sentence tables

### Abstract (p. 1)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| A1 | Edits are usually accepted when the edited representation decodes once; pipelines that pass representations on need edits that compose | SUPPORTED | framing; citations in Sec. 1-2 |
| A2 | Single-token attributes of sentences reconstructed by frozen BART-base and T5Gemma up to 9B-9B | SUPPORTED | Sec. 3, CL18 |
| A3 | Editors trained from the identity with the decoder objective alone pass the one-step test yet write an instruction, so chains break | SUPPORTED | CL1, CL2 (confirmed); Table 1 C1 rows |
| A4 | Holds for every editor form tried and with closure or inverse constraints | SUPPORTED | CL21, CL29, CL30, CL42 (decided) |
| A5 | A probe's label of the target state does not help | SUPPORTED | CL39 (decided; probe-only branch descriptive) |
| A6 | Started from a state-writing editor these objectives do not keep the state write | SCOPE | v12/WS TFcyc keeps one-way chains on both backbones (1.00, Table 15, mixed) and v13/WS/WSD/WS-C1/weekday/t5 keeps the plus path in 2-3 of 3 seeds (0.83/0.96/1.00); CL47, CL51 |
| A7 | Composable edits move the slot along its state code, harmonic for the cyclic attributes | SCOPE | CL35/CL45 descriptive; counter-case in Table 17: WS-C1 T5Gemma weekday composes on the plus path (2 of 3 seeds >= 0.90) with 0.01 of its write in the slot planes and D = 0 |
| A8 | Editors trained with the next state's encoding compose mainly along the chains they were trained on: most trained along unrolled one-way chains fail on alternating ones | UNSUPPORTED | App. G: U4 updates draw plus, minus and alternating paths of length 1-4, so C3-U4 was trained along alternating chains; numbers (25/42, CL54) right, framing contradicted |
| A9 | A fifth of their one-way chains that compose over two cycles fail within four | SUPPORTED | CL53, v13/LC: 33/167 = 0.198 |
| A10 | The exact closed-form step on the slot needed rank N-1 wherever fitted and held over four cycles in every case | SUPPORTED | CL31 (8 combinations, descriptive), CL53 (16/16) |
| A11 | Fitted on all tokens, operators spend rank on the context and retain the fundamental least, as preregistered | SCOPE | CL41 decided in 4 of 5 (T5Gemma month mixed), CL32 5/5; "spend rank" stated without the exception |
| A12 | Comparing a latent readout with the decoded output after one step flags every identity-trained decoder-objective editor that takes the step | SUPPORTED | CL9 (66/66 locked), CL36 (33/33, 132 pairs) |
| A13 | ...but most editors trained against a probe and all started from a state write pass it without composing | UNSUPPORTED | as worded "all ... pass it without composing" is false: v13/WS/WSD/WS-C3U4/weekday/bart is H-ws-stay (1.00 on every path, D = 0.00); warm-started C3-U4 one-way chains and v12 TFcyc one-way chains compose with D = 0 (Tables 15, 17) |
| A14 | So the check is a screen, not a certificate | SUPPORTED | CL36 (92/157) |
| A15 | All confirmatory tests preregistered in 13 rounds; every locked prediction, removed conditions and failed expectations reported | SCOPE | Table 4 = 380 entries (recomputed); but the twelfth-round MP/DXP re-analyses ran on known outcomes (Sec. 3 says so), the "224" count is stale (225), Table 21 omits the warm-start editors |

### 1. Introduction (pp. 1-2)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| I1 | Representation-editing methods are judged by one round trip | SUPPORTED | citations |
| I2 | Some systems pass representations on without decoding (encrypted computation, KV-cache exchange, latent reasoning) | SUPPORTED | citations (not checked further) |
| I3 | An edit made there may be edited again; composition studied where it can be measured exactly | SUPPORTED | framing |
| I4 | One-step-trained editor decodes the target after one step in every world, yet R2 = 0.00 on both backbones (n = 480) | SUPPORTED | CL1 (CLoneCOneRtwoBartVal, ...TfiveVal) |
| I5 | A closed-form operator of the same form composes (Figure 1) | SUPPORTED | CL1 (RRR-16 R2N 1.00) |
| I6 | The edited slot still reads as the source state: an instruction, not the next state | SUPPORTED | CL2, CL26 |
| I7 | Neither form, longer chains (step counter), closure (cycling an instruction) nor a probe label changes this | SUPPORTED | CL21, CL3, CL22, CL30, CL35, CL39 |
| I8 | Editors trained with the state target compose mainly along the chains they were trained on: 12 of the 97 plus-composing seed-cells fail on minus | UNSUPPORTED | 12/97 right (CL48, v12/MP), but U4 editors were trained along minus and alternating chains (App. G), so "chains they were trained on" is contradicted |
| I9 | Most trained along unrolled chains fail on alternating ones | STATUS | 25/42 right (CL54) but ALT is descriptive and the sentence ends "(locked)" |
| I10 | 33 of the 167 one-way chains that compose over two cycles fail within four (locked) | SUPPORTED | CL53, v13/LC |
| I11 | Started from a closed-form state write, the objectives without a state target do not keep it | SCOPE | TFcyc keeps one-way chains (v12, mixed); WS-C1 T5Gemma weekday keeps plus (v13, mixed); CL47, CL51 |
| I12 | ...whereas the state target keeps the one-way chains on BART-base (locked) | SUPPORTED | CL51, Table 17 (BART month/weekday one-way 1.00) |
| I13 | With a month and a weekday editor in turn, closed-form state writes decode correctly after 24 steps per attribute | SUPPORTED | CL40, CL50 |
| I14 | The slot's states lie on harmonic planes; the fundamental changes least | SCOPE | CL7 (s1 smallest 13/13; locked V0 failed on a1); any N points decompose and the measured planes are not shown to be orthogonal (math.md E1) |
| I15 | Slot-only closed-form operators compose at N-1 and fail one rank below in all 8 combinations (descriptive) | SUPPORTED | CL31 |
| I16 | Fitted on all tokens they often need more rank because the fit spends directions on context (locked, four of five) | SUPPORTED | CL41 |
| I17 | The plane they retain least is the fundamental, as preregistered (five of five) | SUPPORTED | CL32 |
| I18 | Freezing the fundamental breaks one-way chains at large displacements while alternating survive, in the main locked cells | SUPPORTED | CL5; exceptions CL17, CL18, CL14 named in Sec. 5 |
| I19 | Heading: One decoded step flags instruction writes, not all failures | SUPPORTED | CL9, CL36 |
| I20 | Flags every such editor (33 of 33 in one round) and none of the 165 other cells | STATUS | CL36 is descriptive (v10 DA); intro does not say so (the locked basis is CL9's 66/82) |
| I21 | It cannot certify: 92 of the 157 cells it accepts in that round do not compose | SUPPORTED | CL36 (tenth-round grid only) |
| I22 | Most editors trained against a probe, and all started from a state write, pass it without composing | UNSUPPORTED | same as A13: warm-started C3-U4 (BART weekday all paths, one-way elsewhere) and TFcyc one-way compose with D = 0 |
| I23 | Running chains in latent space predicts decoded outcomes, mostly at the level of whole cells | SUPPORTED | CL8, CL34 (dev-chain baseline within 0.005-0.055) |
| I24 | It caught 10 of 12 non-composing minus paths but only 13 of 25 failing warm-started chains, whose damage lies partly outside the slot (both locked) | SUPPORTED | CL48 (v12/MP), CL52 (v13/WSS) |
| I25 | All confirmatory tests preregistered in 13 rounds, each planned after the previous results | SUPPORTED | Table 3, Table 6 (but Table 6 lacks v13) |
| I26 | Every locked prediction reported, including 17 removed or demoted | SUPPORTED | Table 4 demoted = 17 (recomputed), CL37 |
| I27 | How often our expectations failed (Sec. 3, App. A) | SUPPORTED | CL38, Table 4 |
| I28 | Evidence: single-token attributes, two encoder-decoder families, one decoder-only model on one domain | SUPPORTED | CL25 |
| I29 | Binding edits did not compose (Sec. 7) | SUPPORTED | CL13 |

### 3. Setting and protocol (p. 3)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| S3-1 | BART-base and T5Gemma 2B-2B (bf16), 9B-9B and smaller as checks; never updated | SUPPORTED | App. G |
| S3-2 | World/template/slot; N = 7, 12, 8, 4 | SUPPORTED | definitions, App. H |
| S3-3 | plus/minus move by +-1 mod N; days-ago and ORD have no cycle | SUPPORTED | definitions |
| S3-4 | 240 WikiText-103 sentences; binding domains (App. H) | SUPPORTED | CL17, CL13 |
| S3-5 | RRR-r / S-RRR-r by reduced-rank regression | SUPPORTED | App. G (estimator formula ambiguous; math.md R1) |
| S3-6 | Trained editors: rank-16 affine maps; C1, C3, U4 up to four steps; AdamW 1e-3; 600/1200 updates | SUPPORTED | App. G, Table 21 |
| S3-7 | The state target is the encoder's encoding of the target sentence, so C3 needs no label C1 lacks | SUPPORTED | definition |
| S3-8 | C1, C3 and RRR-r have the same form | SUPPORTED | definition |
| S3-9 | "Decoder-trained" vs "state-supervised"; trained from the identity unless stated | SUPPORTED | definition |
| S3-10 | Rk, n; compose >= 0.90, fail <= 0.20; one-way results on the plus path unless stated | SUPPORTED | definitions |
| S3-11 | r*, intervals (world-cluster bootstrap; Clopper-Pearson at 0/1) | SUPPORTED | definitions (seed variation not in the intervals; review M8) |
| S3-12 | Readout = vote model over harmonic planes calibrated on dev probes; linear probe alternative | SUPPORTED | CL6 |
| S3-13 | Locked tests call D >= 0.5 an instruction write and D <= 0.2 a state write at the first step | SCOPE | label contradicted by Sec. 4 PC editors (D <= 0.02 "without writing the state") and WS-C1/PC-U4 on T5Gemma (D = 0, in-plane 0.01-0.02); D <= 0.2 means "readout agrees with the decoder", not a state write |
| S3-14 | Rounds planned sequentially; predictions committed before decoding confirmation chains; fresh, deduplicated worlds; last four rounds reused worlds; gates first | SUPPORTED | App. A, Table 3 |
| S3-15 | Eleventh-round dev chains decoded before the lock; optional re-encoding unit exploratory | SUPPORTED | App. A, CL46 |
| S3-16 | Two twelfth-round tests locked before predictions computed but on known outcomes | SUPPORTED | CL48, CL49, App. A |
| S3-17 | Of the 224 predictions locked in the first nine rounds, 17 removed or demoted | UNSUPPORTED | predictions_all.json has 225 v1-v9 entries since v3/G3_0 was added (round 13); CLthirtysevenPredictions = 224 is stale (from v9 dr.json) |
| S3-18 | 3 removed outright after a dev latent simulation put the outcome on the wrong side | SUPPORTED | CL37 (CLthirtysevenDevNfour 0.592, DevGthree 0.750, DevLoReFT 0.000) |
| S3-19 | By original thresholds 5 would not have been met, including all three removed | SUPPORTED | CL37 (NotMet = 5); observed 0.31, 0.48, 0.00 |
| S3-20 | The appendix lists every locked prediction and every cell we ran | SCOPE | Table 21 omits the warm-start editor families/seeds (56-58, 59-61); Table 6 omits v13 |
| S3-21 | 79 of 164 decided as expected, 19 against, 66 without expectation | SUPPORTED | recomputed from predictions_all.json |
| S3-22 | Table 9 lists every claim with status; non-locked results labelled exploratory or descriptive | STATUS | several unlabelled descriptive numbers in the main text (I9, I20, S4-32) |

### 4. Decoder-trained edits write instructions (pp. 4-6)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| S4-1 | Heading: one decoded step does not certify composition | SUPPORTED | CL1 |
| S4-2 | C1 one-step success 1.00 on both (n = 480) | SUPPORTED | CL1 |
| S4-3 | Second application fails in every world (R2 = 0.00) | SUPPORTED | CL1 |
| S4-4 | RRR-16 composes for 2N; base operator R2N = 1.00 in ten single-template combinations | SUPPORTED | CL1 (CLoneVfiveBaseMin) |
| S4-5 | C1 holds on five further seeds in 3 combinations | SUPPORTED | CL24 |
| S4-6 | Nothing in C1's objective asks for more than one step; point is the check cannot tell | SUPPORTED | argument |
| S4-7 | C1 writes nearly identical (0.986), unrelated to the change (0.003; null 0.014-0.025; exploratory) | SUPPORTED | CL2, CL26 |
| S4-8 | Probe reads the source (median 1.00); readout 160 of 160 (BART weekday) | SUPPORTED | CL2 (one seed; Sec. 7 says so) |
| S4-9 | Instruction carried out by decoder; second application acts on an unclean latent | SUPPORTED | CL2 (interpretation) |
| S4-10 | Heading: form does not change what the one-step objective writes | SUPPORTED | CL21 |
| S4-11 | LoReFT, full-rank linear, MLP write instructions | SUPPORTED | CL21, Tables 2, 13 |
| S4-12 | A single vector also writes an instruction | SUPPORTED | CL29 |
| S4-13 | Mean-difference vector never decodes the target (R1 = 0.00, four combinations) | SUPPORTED | CL20 |
| S4-14 | Optimised vector: 4/4 combinations, 12/12 seeds, R1 >= 0.99, R2 = 0.00, D = 1.00 | SUPPORTED | CL29 |
| S4-15 | No constant vector can write states exactly (increments sum to zero) | SUPPORTED | correct (math.md R7) |
| S4-16 | A readout-chosen vector composes (R2N = 1.00 in all four) | SUPPORTED | CL20 |
| S4-17 | C1-U4: exact inside the horizon, R2N 0.00/0.00 (n = 480, 320), a step counter | SUPPORTED | CL3 |
| S4-18 | Longer horizons do not help where editors learn the step | SCOPE | CL22 decided only on BART weekday; other combinations descriptive (< 2 admitted editors) |
| S4-19 | Closure (TFcyc, TFcycU) and inversion (TFinv) constraints | SUPPORTED | definitions |
| S4-20 | Residuals at most 0.47; none of 10 cells composes (R2N = 0.00) | SUPPORTED | CL30 (CLthirtyResidMax) |
| S4-21 | TFcyc and TFinv fail at the second step (D >= 0.97) | SUPPORTED | CL30 |
| S4-22 | Closure satisfied by cycling an instruction (distance 0.003 vs chord 1.41; descriptive) | SUPPORTED | CL35 |
| S4-23 | No weight in beta grid changes this (locked); others R1 <= 0.55 | SUPPORTED | CL42 |
| S4-24 | Constraint holds in latent (0.02-0.21); <= 0.01 of write energy in slot planes vs 0.86-0.97 (descriptive) | SUPPORTED | CL42, CL45 |
| S4-25 | PC: no editor composes; R2N = 0.00 for all 63 (locked; probe-only descriptive) | SUPPORTED | CL39 |
| S4-26 | Second probe reads the target (1.00); D <= 0.02 at beta = 10 | SUPPORTED | CL39, CL49 |
| S4-27 | They satisfy a probe without writing the state, so they are not instruction writes in the sense of Sec. 6 | SCOPE | correct but exposes that the D <= 0.2 "state write" label of Sec. 3 is wrong for them; no name for this third behaviour |
| S4-28 | <= 0.30 energy in slot planes; unrolled R4 >= 0.95, R7 = 0.00 (descriptive); expected composition at beta >= 1 | SUPPORTED | CL39, CL45 |
| S4-29 | Two attributes, n = 160; C1 fails by R3 = 0.00 | SUPPORTED | CL40 |
| S4-30 | Over 24 steps per attribute "in either direction" RRR-16 and S-RRR decode correctly (1.00) | SCOPE | CONS2 ran both-up, both-down and one mixed direction (month up, weekday down) only; CL50 |
| S4-31 | C3-U4 mostly (>= 0.85), except both down on BART (0.44-0.98, mixed; locked) | SUPPORTED | CL50 |
| S4-32 | The frozen reader reads clean encodings and re-encoded decoded sentences correctly | STATUS | v13 RC reader control, descriptive; not labelled here |
| S4-33 | Reader: 0.82-0.88 (RRR-16), 0.77-0.82 (S-RRR) on BART (against expectation); as few as 0.16 for C3-U4 | SUPPORTED | CL50 |
| S4-34 | So the states drift off the clean encodings while still decoding correctly | SUPPORTED | CL50 + RC control (inference) |
| S4-35 | C3-U4 one-way R2N 1.00/1.00; >= 0.98 on five further seeds; 1.00 at 9B-9B | SUPPORTED | CL4, CL24, CL18 |
| S4-36 | On chains they were not trained along they compose less | UNSUPPORTED | App. G: U4 training includes minus and alternating paths; one-step C3 editors are trained on single plus/minus steps, neither on 2N chains |
| S4-37 | 12 of the 97 plus-composing seed-cells fail on minus; 11 on month/hour; 1 of 3 Table 1 seeds | SUPPORTED | CL48 (v12/MP), CL43 |
| S4-38 | 25 of 42 unrolled fail alternating, all 7 T5Gemma month <= 0.34, vs 1 of 47 one-step (descriptive) | SUPPORTED | CL54 |
| S4-39 | Over four cycles both kinds fail more often | SUPPORTED | CL53 (19/73, 14/94) |
| S4-40 | ORD: C1 R2 = 0.00, D = 1.00; C3-U4 R6 1.00; RRR-16 fails on T5Gemma against its prediction; slot fit composes (descriptive) | SUPPORTED | CL33 |
| S4-41 | One-step C3 needs enough training (exploratory) | SUPPORTED | CL4 |
| S4-42 | LoReFT with the state target composes 3 of 4, not T5Gemma month (0.00, removed before lock) | SUPPORTED | CL21, CL37 |
| S4-43 | From the identity every composing editor was given clean encodings; probe label and constraints not enough; re-encoding target not learned on BART, composed plus on T5Gemma (exploratory) | SUPPORTED | CL39, CL30, CL46 |
| S4-44 | Started from RRR-16 (locked; 3 seeds), every editor still takes the first step as a state write (D <= 0.00) | SCOPE | D = 0.00 (Tables 15, 17), but WS-C1 and PC-U4 on T5Gemma have 0.01-0.02 of the write in the slot planes; "state write" here only means readout agreement; "<= 0.00" should read "= 0.00" |
| S4-45 | C1, C1-U4, PC1, PC-U4 fail on every path except C1 on T5Gemma weekday plus (0.83-1.00) | SUPPORTED | CL47, CL51, Tables 15/17 |
| S4-46 | TFcyc keeps only one-way chains (1.00); TFinv only alternating on T5Gemma (0.86-1.00) | SUPPORTED | CL47, Table 15 |
| S4-47 | C3-U4 moves comparably far (0.18-0.40, against 0.17-0.73 without it) | SCOPE | 0.40 is the plus-path maximum (minus up to 0.48, T5Gemma weekday, Table 17); "without it" pools only v13 PC-U4/C1, while v12 TFcyc (0.11-0.19) and C1 alpha = 0.5 (0.72-0.74) fall outside the quoted range (Table 15) |
| S4-48 | ...but keeps 0.77-0.93 of its write in the slot planes (RRR-16 0.82-0.93; without it at most 0.41) | UNSUPPORTED | Table 15: TFinv BART 0.78-0.79 and TFcyc BART 0.62-0.68 in-plane, objectives without a state target; CLfiftyoneNoStateInplaneMax pools C1, C1-U4, PC1, PC-U4, C1 only |
| S4-49 | One-way chains kept on BART and T5Gemma weekday (1.00), T5Gemma month in 1 of 3 seeds (others down to 0.49) | SUPPORTED | Table 17, CL51 |
| S4-50 | Alternating chains hold only on BART weekday (elsewhere 0.16-1.00), as for C3-U4 from the identity (0.84-1.00 BART, 0.02-0.13 T5Gemma month) | SCOPE | "as for" hides that warm-started BART month alternating (0.33-0.72) is far below identity-trained (0.84/0.96/1.00); "elsewhere 0.16-1.00" includes a holding T5Gemma weekday seed |
| S4-51 | We had expected both constraints and C3-U4 to keep every path; 6 of the 18 locked verdicts are mixed | SCOPE | 6/18 mixed is right, but TFinv's two H-ws-leave verdicts were also against expectation (CL47), so 8 of 18 departed from expectation |
| S4-52 | Each objective keeps at most the chains its target constrains | SCOPE | post hoc synthesis; C1 (one-step target) keeps the 2N plus chain on T5Gemma weekday from a warm start |
| S4-53 | C1's CE falls by >= 3 orders of magnitude as it leaves the slot's planes; it does not fail from the identity only because of the path (descriptive) | SUPPORTED | CL51 (descriptive); training curves for other objectives not reported |

### 5. What composable edits preserve (pp. 6-7)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| S5-1 | Averaging centred clean slot encodings gives N points c(x) | SUPPORTED | definition |
| S5-2 | Projecting on DFT modes yields orthogonal harmonic planes with state x at angle 2 pi k x/N | UNSUPPORTED | true only for a circulant (ideal) code; inter-plane angles never measured (math.md E1) |
| S5-3 | Fundamental fixes the position on the cycle; higher harmonics separate neighbours | SUPPORTED | CL6 (interpretation) |
| S5-4 | s_k proportional to a_k sin(pi k/N); s1 smallest only if no other plane has a much smaller amplitude (Prop. 2(c)) | SUPPORTED | correct; Prop. 2(c) uses per-dimension energy (math.md R2) |
| S5-5 | s1 smallest in 13/13 (6/6 locked, 7/7 exploratory) and at 9B-9B; a1 largest in 8 of 11; locked test failed on amplitude | SUPPORTED | CL7 |
| S5-6 | An exact affine step on an ideal code needs rank >= dim, N-1 with all harmonics (Prop. 1) | SUPPORTED | math.md R4 |
| S5-7 | Slot-only operators compose at N-1, fail one rank below in all 8 (R2N <= 0.17; descriptive) | SUPPORTED | CL31 |
| S5-8 | Fitted on all tokens they often need more (r* up to 32 for hour on T5Gemma) | SUPPORTED | CL31, Table 19 |
| S5-9 | In 4 of 5 combinations slot-only composes at N-1 while full does not (decided; mixed T5Gemma month 0.55) | SUPPORTED | CL31 |
| S5-10 | Extra rank spent on fitting the context (locked; 4 of 5): fit applied to slot fails (<= 0.10), weighted fit composes in all 5 (descriptive); T5Gemma month 0.59, 0.67 | SUPPORTED | CL41 |
| S5-11 | When rank is short, a least-squares fit keeps directions by one-step energy and retains the fundamental least (Prop. 2) | SCOPE | Prop. 2 covers RRR on an ideal slot-only code and needs condition (c); invoked for full-sequence fits on real codes (math.md R1, R3) |
| S5-12 | Preregistered at rank N-1 for full-sequence fits; held in all 5 (0.12-0.89 of the fundamental retained, less than any other plane, >= 0.53) | SUPPORTED | CL32 |
| S5-13 | Reserving rank for the fundamental helped only in cells chosen after an exploratory run | SUPPORTED | CL10 |
| S5-14 | Freeze construction and predicted signatures (one-way fail, alternating survive, recovery at t = N; mirror) | SUPPORTED | Prop. 3 |
| S5-15 | Prop. 3 gives conditions; with equal weights and amplitudes the signature never appears for N >= 9 | SUPPORTED | checked numerically (math.md R5) |
| S5-16 | Frozen-fundamental half held in all 8 locked cells (month 0.00/0.00, alternating 1.00/0.91), on natural text (BART) and 9B weekday | SUPPORTED | CL5, CL17, CL18 |
| S5-17 | Failed on T5Gemma natural text and 9B month (removed before lock; 0.31, 0.48) and unseen templates (alternating 0.78) | SUPPORTED | CL17, CL18, CL14, CL37 |
| S5-18 | Mirror half mixed: 6 of 8, short on hour on both | SUPPORTED | CL5 |
| S5-19 | Any N centred points decompose into harmonic planes; the content is which planes carry the state | SUPPORTED | honest framing (the planes need not be orthogonal, E1) |
| S5-20 | Scrambled order still composable (10/10) at another rank; composing editors keep the slot near the gold code (descriptive) | SUPPORTED | CL11, CL35 |
| S5-21 | A composable edit moves the slot along the code of the states; slowest plane is one short chains do not test and rank-limited fits retain least | SCOPE | descriptive (CL35); WS-C1 T5Gemma weekday composes on plus with 0.01 in-plane write (Table 17) |

### 6. Detecting instruction writes and predicting composition (pp. 7-8)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| S6-1 | Heading: one decoded step flags instruction writes, not all failures | SUPPORTED | CL9, CL36 |
| S6-2 | An instruction leaves the slot at the source, so D exposes it | SUPPORTED | CL9 |
| S6-3 | Fifth round: decoder-trained D >= 0.5 and failed; state-supervised D <= 0.2; min 1.00 [0.98, 1.00] over 66, max 0.00 [0.00, 0.02] over 82 | SUPPORTED | CL9 |
| S6-4 | Separation held in all 24 cells at 9B-9B | SUPPORTED | CL9 (v8 G5) |
| S6-5 | Later instruction writers D >= 0.95 on all 132 pairs | SUPPORTED | CL36 |
| S6-6 | Full grid of one round (descriptive): flags 33/33, none of 165 | SUPPORTED | CL36 |
| S6-7 | 92 of the 157 cells with D <= 0.2 do not compose | SUPPORTED | CL36 (tenth-round grid only; PC and WS editors not added) |
| S6-8 | Mostly closed-form below threshold or frozen; all 41 state-target cells D <= 0.2 and 13 fail | SUPPORTED | CL36 |
| S6-9 | Probe-trained editors pass: D flags 2 of 18 label-target cells, none composes | SUPPORTED | CL39, CL49 |
| S6-10 | Editors started from a state write pass as well (D <= 0.00) | SUPPORTED | CL47, CL51 (should read D = 0.00; some of them compose) |
| S6-11 | Readout matters (locked, against expectation): probe/equal weights flag 3 and 2 of 165; D_re 20 and all 18 label-target | SUPPORTED | CL44, CL49 |
| S6-12 | D tells whether the first step moved the readout, not whether the chain holds | SUPPORTED | CL36 |
| S6-13 | Heading: chains can be screened without decoding, mostly at the level of cells | SUPPORTED | CL34 |
| S6-14 | Latent prediction 0.931 / 0.959 vs 0.630 / 0.641 from the first decoded step | SUPPORTED | CL8 |
| S6-15 | Screen, not certificate; linear probe within 0.004 (descriptive) | SUPPORTED | CL34 |
| S6-16 | Dev-chain baseline within 0.005-0.055; gain mostly at cell level | SUPPORTED | CL34 |
| S6-17 | Predicted-compose chains compose in 0.89-0.96 of worlds; errors mostly over-estimates (post hoc) | SUPPORTED | CL34, CL15 |
| S6-18 | The readout needs clean encodings of every candidate state | SUPPORTED | limitation |
| S6-19 | D tells whether the first step leaves the slot at the source; such an editor should not be chained | SUPPORTED | CL9 |
| S6-20 | No fixed length certifies composition: of 199 units 36 fail by 4N (locked; mixed; against expectation), first 2.4N-3.9N; 33 of 167 state-supervised and RRR-16 hour; S-RRR 16/16 | SCOPE | numbers right (CL53, v13/LC); "no fixed length" extrapolates beyond the tested 4N |
| S6-21 | Chains should be decoded on both one-way paths and alternating, for as many steps as applied | SUPPORTED | recommendation from CL53, CL54 |
| S6-22 | The screen works only for errors that show in the slot | SUPPORTED | CL52 |
| S6-23 | Minus path: predicted 10 of 12 failing and all 85 composing (locked, against expectation) | SUPPORTED | CL48 |
| S6-24 | Warm starts: all 23 composing predicted, 13 of 25 failing caught, 1 of C1's 10 (locked; mixed) | SUPPORTED | CL52, v13/WSS |

### 7. Scope (p. 8)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| S7-1 | 240 natural sentences reconstructed exactly; slot-only operator composes (1.00, 1.00) | SUPPORTED | CL17 |
| S7-2 | C1 writes instructions (R2 = 0.00, n = 720, D >= 0.97); latent prediction holds | SUPPORTED | CL17 |
| S7-3 | Freeze holds on BART, fails on T5Gemma under its original threshold | SUPPORTED | CL17, CL37 |
| S7-4 | 9B-9B: four of six locked tests hold (five after removal); freeze fails on month; RRR-9 0.62 | SUPPORTED | CL18 |
| S7-5 | Smaller sizes repeat the weekday picture (exploratory) | SUPPORTED | CL18 ladder |
| S7-6 | Unseen templates: slot operator composes, C1 transfers less (mixed) | SUPPORTED | CL14 |
| S7-7 | Alternating chains drift further (confirmed); Remark 1 failed its locked tests | SUPPORTED | CL16 |
| S7-8 | Gemma 2 2B weekday: every locked test held (rank 6, freeze, D = 0.84, state-supervised composes, 0.992 vs 0.644) | SUPPORTED | CL25 |
| S7-9 | 4 models failed the gates, two not run; one model, one domain | SUPPORTED | CL25 |
| S7-10 | Single-token states; natural text months only | SUPPORTED | limitation |
| S7-11 | Binding: two-layer editor decays by 100 steps (R100 = 0.01); oracle routing median R30 = 0.04 | SUPPORTED | CL13 |
| S7-12 | Beam search: C1 R2 <= 0.006; RRR-16 composes; one C3-U4 cell 0.906 -> 0.887 (3 of 160), against expectation | SUPPORTED | CL43 |
| S7-13 | Main trained-editor results on eight seeds in 3 combinations, binding eight, rest three, TFcycU one, slot readouts one | SUPPORTED | CL24, CL30, CL13 |
| S7-14 | In three units few or no editors were admitted | SUPPORTED | CL22, CL30, CL46 |

### 8. Conclusion (p. 8)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| S8-1 | An edit that decodes correctly after one step need not compose | SUPPORTED | CL1 |
| S8-2 | From the identity, decoder-objective editors of every form write an instruction, with or without closure/inverse | SUPPORTED | CL21, CL29, CL30, CL42 |
| S8-3 | A probe's label does not make chains compose | SUPPORTED | CL39 |
| S8-4 | Editors that compose move the slot along its code | SCOPE | descriptive (CL35); WS-C1 T5Gemma weekday plus composes with 0.01 in-plane |
| S8-5 | The exact slot step needed rank N-1 and composed after four cycles in every case | SUPPORTED | CL31, CL53 |
| S8-6 | Learned state writes compose mainly along the chains they were trained on | UNSUPPORTED | U4 training includes minus and alternating paths (App. G); see S4-36 |
| S8-7 | Operators fitted on all tokens spend rank on the context and retain the fundamental least | SUPPORTED | CL41 (4/5), CL32 |
| S8-8 | Decoding one step is the wrong acceptance test; with a slot readout it reveals instruction writes but not every failing edit | SUPPORTED | CL9, CL36 |
| S8-9 | Two-cycle chains on both one-way paths and alternating still miss later failures; chains should be as long as the intended use | SCOPE | LC tested one-way chains to 4N only; alternating chains beyond 2N not run |
| S8-10 | From the identity only editors given next-state targets composed, mainly along the chains they were trained on | UNSUPPORTED | first half SUPPORTED (CL39, CL30, CL46); "chains they were trained on" contradicted by App. G |
| S8-11 | From a state write each objective kept at most the chains its target constrains | SCOPE | post hoc; C1 keeps the plus chain on T5Gemma weekday |
| S8-12 | Pipelines that cannot supply targets at inference can use them in training | SUPPORTED | C3-U4 uses targets only in training |
| S8-13 | No constant steering vector writes states exactly; state-dependent write needed | SUPPORTED | CL20, CL29, math.md R7 |
| S8-14 | When rank is scarce, check the fundamental; its loss shows only at large displacements | SUPPORTED | CL32, CL5 |
| S8-15 | Results do not transfer directly to the motivating systems | SUPPORTED | hedged |

### Main-text figure and table captions

| # | caption sentence (shortened) | verdict | reason |
|---|---|---|---|
| C1 | Figure 1 title: Decodable is not composable | SUPPORTED | CL1 |
| C2 | (a) Two rank-16 affine edits both decode correctly after one step | SUPPORTED | Table 1 |
| C3 | Decoder-trained edit leaves the slot at the source; state-writing edit (RRR-16 or C3-U4) moves the slot and composes (C3-U4 minus not every seed) | SCOPE | C3-U4 fails alternating chains in all 7 T5Gemma month seed-cells (CL54) and 1 of 3 BART month seeds; caption names only the minus caveat |
| C4 | Intermediate states decoded only to score | SUPPORTED | protocol |
| C5 | (b) BART month plus: C1 fails from the second step; RRR-16 and C3-U4 compose | SUPPORTED | Table 1 (figure not rendered; legend matches) |
| C6 | Table 1 caption: pooled confirmation sets, intervals, n, status meanings; locked test may have used other worlds or seeds | SUPPORTED | definitions |
| C7 | Table 2 caption: pooled over worlds, seeds, cells; ranges over (seed, cell, path); target-free admitted only | SUPPORTED | st3 macros (CL21, CL24, CL29, CL30) |
| C8 | Figure 2 caption | SUPPORTED | CL31 (figure not rendered) |

### Table 1 rows (p. 4)

| # | row | verdict | reason |
|---|---|---|---|
| T1-1 | RRR-16 R1 1.00/1.00 (160), gate | SUPPORTED | CL1 (CLoneRRRRone*) |
| T1-2 | RRR-16 one-way plus R2N 1.00/1.00, gate | SUPPORTED | CL1 |
| T1-3 | C1 R1 1.00/1.00 (480), decided H-instr | SUPPORTED | CL1 |
| T1-4 | C1 R2N 0.00/0.00 (480), H-instr | SUPPORTED | CL1 |
| T1-5 | C1-U4 R2N 0.00/0.00 (480/320), H-shortcut | SUPPORTED | CL3 |
| T1-6 | C3-U4 plus R2N 1.00/1.00, confirmed | SUPPORTED | CL4 |
| T1-7 | C3-U4 minus R2N 0.80 [0.77, 0.83] / 1.00, descriptive | SUPPORTED | CL4, CL43 |
| T1-8 | F{1} plus R2N 0.00/0.00, H-ms | SUPPORTED | CL5 |
| T1-9 | F{1} alternating R2N 1.00 / 0.91 [0.86, 0.96], H-ms | SUPPORTED | CL5 |
| T1-10 | Latent prediction agreement 0.931 / 0.959, H-latent | SUPPORTED | CL8 |
| T1-11 | Constant mean-difference vector R1 0.00/0.00, H-cancel | SUPPORTED | CL20 |
| T1-12 | Readout-indexed steering R2N 1.00/1.00, H-state-aware | SUPPORTED | CL20 |
| T1-13 | LoReFT one-step CE R2 0.04 / 0.00, H-objective | SUPPORTED | CL21 |
| T1-14 | (missing row) C3-U4 alternating R2N | SCOPE | Table 1 shows C3-U4 on plus/minus only; alternating fails on T5Gemma month in all seed-cells (0.02-0.13 for the Table 1 seeds, CL54); a headline table of "what composes" should include it and an LC (4N) row |

### Table 2 rows (p. 5)

| # | row | verdict | reason |
|---|---|---|---|
| T2-1 | C1 BART: R1 1.00, R2 0.00, R2N 0.00, D 1.00 (1,600; 2 cells; 10 seeds) | SUPPORTED | CL24 (CLtwentyfourSCOne*BartN = 1,600) |
| T2-2 | C1 T5Gemma (800; 1 cell; 5 seeds) | SUPPORTED | CL24 |
| T2-3 | CV-best BART: R1 1.00 (0.99-1.00), R2/R2N 0.00, D 1.00 (1,920) | SUPPORTED | CL29 |
| T2-4 | CV-best T5Gemma | SUPPORTED | CL29 |
| T2-5 | LoReFT-C1 BART: R2 0.06 [0.04, 0.07] (0.00-0.21), D 1.00 (960) | SUPPORTED | CL21 (CLtwentyoneLoReFTRtwoBart*) |
| T2-6 | LoReFT-C1 T5Gemma: R2 0.00 | SUPPORTED | CL21 |
| T2-7 | TFcyc BART: R2N 0.00, D 1.00 (1,920) | SUPPORTED | CL30 |
| T2-8 | TFcyc T5Gemma: R1 1.00 [0.998, 1] (0.99-1.00) | SUPPORTED | CL30 |
| T2-9 | TFinv BART: R1 1.00 [0.99, 1.00] (0.97-1.00), D same | SUPPORTED | CL30 |
| T2-10 | TFinv T5Gemma | SUPPORTED | CL30 |

### Thirteenth-round sentences outside the sections above (Appendices A, B, D.4, F; Tables 3, 4, 6, 7, 8, 9, 17, 21)

| # | sentence (shortened) | verdict | reason |
|---|---|---|---|
| R13-1 | Table 3 v13 row: gate, WSC/WSP/WSD, WSS, LC; descriptive RC, WSC-ref, ALT | SUPPORTED | predictions_all v13 entries (11) |
| R13-2 | App. A: before the lock no confirmation chain of new editors decoded, no dev chain past step 1; 32-world dev latent simulation as discriminability check; screen predictions computed after the lock | SUPPORTED | self-report, consistent with CL52 status |
| R13-3 | LC re-decoded the first 2N steps (identical) and decoded later steps for the first time | SUPPORTED | CL53 (32,320 comparisons, 0 mismatches) |
| R13-4 | The two descriptive units were added before the lock, after the lead had seen the discriminability check and earlier alternating results; expectations unchanged | SUPPORTED | disclosed; internal word "lead" should be removed |
| R13-5 | Round-analysis convention: thirteenth round's 10 split 4, 5, 1 | SUPPORTED | recomputed |
| R13-6 | Table 4 v13 row 1/4/0/0/0/6/0/0 = 11; "all" row 119/79/19/66/31/42/7/17 = 380 | SUPPORTED | recomputed from predictions_all.json |
| R13-7 | Table 5/7 v13 verdict rows (WSC mixed x2, WSP H-ws-leave x2, WSD BART leave/stay, WSD T5Gemma mixed x2, WSS mixed, LC mixed) | SUPPORTED | predictions_all.json |
| R13-8 | Table 8 v13 rules (G13_0, WS admission, WS, WSS catch >= 80% / miss >= half, LC 90% / 70%) | SUPPORTED | WSS 13/25 = 52% caught, 48% missed -> mixed; LC 163/199 = 81.9% -> mixed |
| R13-9 | App. B v13 deviations (longer T5Gemma training; stored fifth-round alternating values read; template file copied) | SUPPORTED | self-report |
| R13-10 | Table 6 timeline "of the preregistered rounds" | STATUS | stops at v12; no v13 row |
| R13-11 | Table 17 caption (n = 160 per seed and path; intervals) | SUPPORTED | definitions |
| R13-12 | Table 17 WS13 panel (R1, R2N, D, delta, in-plane per seed) | SUPPORTED | CL51 macros (checked against all ranges quoted in Sec. 4) |
| R13-13 | WSS panel: 25 fail, 13 predicted to fail, 12 to compose; 23/23 composing predicted | SUPPORTED | CL52 |
| R13-14 | LC panel: 163 of 199 hold, mixed | SUPPORTED | CL53 |
| R13-15 | ALT panel: 89 seed-cells, 26 failing; minima per row | SUPPORTED | CL54 |
| R13-16 | D.4: C3-U4, PC-U4, C1 trained from the same factored RRR-16 operators; all 8 cells admitted every seed | SUPPORTED | Table 17 |
| R13-17 | "The untrained RRR-16 composes on every path there except the alternating month chain on T5Gemma (0.92)" | UNSUPPORTED | 0.92 >= 0.90 composes by the Sec. 3 definition; should read "is below 1.00 only on" |
| R13-18 | The C3-U4 reference uses stored Table 1 chains; no weekday C3-U4 of that recipe in round 5 | SUPPORTED | Table 17 |
| R13-19 | Of the 12 missed pairs most belong to C1 (write outside the slot); the two C3-U4 misses decode just below threshold | SUPPORTED | Table 17 (9 C1, 2 C3-U4 at 0.88/0.89; the PC-U4 miss, BART s59 minus predicted 0.94, is not mentioned) |
| R13-20 | LC: 199 units; 19 of 73 unrolled and 14 of 94 one-step fail by 4N; RRR-16 fails 3 of 16, all hour | SUPPORTED | CL53 |
| R13-21 | ALT reading: one-step editors map clean to clean, while editors trained along unrolled one-way chains learn to read their own outputs (untested) | UNSUPPORTED | premise contradicted by App. G (U4 training includes alternating paths); labelled untested but still misdescribes training |
| R13-22 | RC: reader reads all 84 state pairs from clean encodings (1.00) and re-encoded decoded sentences at least as well (shortfall 0.00) | SUPPORTED | CL50 (RC descriptive) |
| R13-23 | Table 9 CL51 statement (state target keeps write and BART one-way chains; PC-U4 and C1 weekday do not, except C1 T5Gemma plus; C3-U4 mostly loses alternating) | SUPPORTED | Table 17 |
| R13-24 | Table 9 CL51 status text | SUPPORTED | predictions_all.json |
| R13-25 | Table 9 CL52 statement (catches about half, almost none of C1's, predicts every composing chain) | SUPPORTED | CL52 |
| R13-26 | Table 9 CL53 statement (about a fifth fail by 4N; slot operator holds in every unit) | SUPPORTED | 36/199 = 0.18 |
| R13-27 | Table 9 CL54 statement: state-supervised editors "trained along unrolled one-way chains" often fail alternating | UNSUPPORTED | App. G training recipe (see A8) |
| R13-28 | Table 21: trained editor families and seeds | STATUS | no rows for the v12/v13 warm-start editors (seeds 56-58, 59-61) |
| R13-29 | App. F: GPU hours per round 0.8 ... 6.0, 6.0; 131.3 in total | SUPPORTED | listed values sum to 131.4; difference is rounding (minor) |
| R13-30 | App. A: "Of the 224 predictions locked in the first nine rounds" (repeat of S3-17, p. 40) | UNSUPPORTED | 225 after v3/G3_0 was added; rates 0.692/0.732 also stale (recomputed 156/225 = 0.693, 165/225 = 0.733) |
| R13-31 | AI Disclosure: "[v11: authors to confirm the wording.]" | STATUS | placeholder left in the submitted text (p. 9) |

## (c) Ranked problems

1. Training-path contradiction (A8, I8, S4-36, S8-6, S8-10, R13-21, R13-27). Abstract, introduction, Section 4,
   conclusion, CL54 and the D.4 reading say state-supervised unrolled editors "compose mainly along the chains they were
   trained on" and were trained "along unrolled one-way chains"; Appendix G says U4 updates sample plus, minus and
   alternating paths of length 1-4. The new headline about path dependence is therefore mis-explained. Fix: describe the
   observation as a length-by-path interaction (short alternating chains trained, 2N alternating chains fail) or show that
   the U4 recipe of the ALT editors differs from Appendix G.
2. "All started from a state write pass it without composing" (A13, I22). False as worded: warm-started C3-U4 composes
   (BART weekday on every path; one-way on BART month and T5Gemma weekday) and warm-started TFcyc composes one-way, all
   with D = 0. Fix: "and all started from a state write pass it, composing or not".
3. Selective pooling in the warm-start comparison (S4-47, S4-48). "Without it at most 0.41" omits the v12 TFcyc
   (0.62-0.68) and TFinv (0.78-0.79) in-plane shares on BART; the distance range 0.18-0.40 is the plus path only and the
   "without it" range is v13 only. As stated, the in-plane share does not separate composing from non-composing editors
   (TFinv 0.78 fails one-way; WS-C1 T5Gemma 0.01 composes plus). Fix: one table with all warm starts (v12 + v13), both
   paths, and drop the "at most 0.41" sentence or restrict it explicitly.
4. Headline overstatements on warm starts (A6, I11, S4-50, S4-51, S4-52, S8-11). Exceptions (TFcyc one-way, C1
   T5Gemma weekday plus, TFinv T5Gemma alternating, warm start worse than identity on BART month alternating) are absent
   from the abstract/introduction and softened in Section 4; "6 of 18 mixed" omits the two TFinv against-expectation
   verdicts.
5. "State write" for D <= 0.2 (S3-13, S4-27, S4-44, S6-10). D only certifies readout agreement; the label clashes with
   PC editors and the near-zero in-plane warm starts. Rename (e.g. "readout-consistent step").
6. Orthogonal-plane claim (S5-2, I14): see math.md E1.
7. Stale bookkeeping (S3-17, R13-30, R13-10, R13-28, R13-31, R13-17): 224 -> 225 and 0.692/0.732 -> 0.693/0.733;
   Table 6 lacks v13; Table 21 lacks warm-start editors; AI-disclosure placeholder; "composes ... except (0.92)".
8. Missing headline rows (T1-14, C3): Table 1 and Figure 1 present C3-U4 as the composing learned editor without its
   alternating or 4N behaviour.
9. Unlabelled descriptive numbers (I9, I20, S3-22, S4-32) and extrapolations (S6-20 "no fixed length", S8-9).

## (d) Recomputed bookkeeping vs the paper

| quantity | recomputed from predictions_all.json | paper | match |
|---|---|---|---|
| counted locked entries (excl. 2 excluded v11 DR) | 380 (382 incl. excluded) | 380 (Table 4) | yes |
| confirmed / as expected / against / no expectation / failed / mixed / not evaluable / demoted | 119 / 79 / 19 / 66 / 31 / 42 / 7 / 17 | same (Table 4) | yes, every round row |
| decided total | 164 | 164 | yes |
| rates (CL38): 0.7447, 0.5211, 0.6306 | 0.74, 0.52, 0.63 | 0.74, 0.52, 0.63 | yes |
| v11 / v12 / v13 round-analysis convention | 24/8/11; 32/11/19; 4/5/1 | same (App. A) | yes |
| v13 row | 1 confirmed, 4 as expected, 6 mixed = 11 | same | yes |
| predictions locked in v1-v9 | 225 | 224 (p. 3, p. 40; CLthirtysevenPredictions) | NO (stale since G3_0 entered the ledger) |
| share confirmed-or-decided in v1-v9 | 156/225 = 0.693 | 0.692 | NO (stale) |
| same with the 9 met demoted counted | 165/225 = 0.733 | 0.732 | NO (stale) |
| removed/demoted conditions | 17 (3 removed, 9 met, 5 not met, 3 not evaluable) | 17; "5 would not have been met" | yes |
| GPU hours | 0.8+1.0+4.0+6.9+6.5+3.7+4.2+13.6+24.1+23.9+30.7+6.0+6.0 = 131.4 | 131.3 | rounding only |
| WSS | 25 failing, 13 caught (52%), 12 missed (9 C1, 2 C3-U4, 1 PC-U4); 23/23 composing | same | yes |
| LC | 199 units, 163 hold (81.9%), 36 fail = 19/73 unrolled + 14/94 one-step + 3/16 RRR-16 (hour); S-RRR 16/16 | same | yes |
| ALT | 89 seed-cells, 26 fail; unrolled 25/42, one-step 1/47; T5Gemma month 7/7 <= 0.34 | same | yes |
| MP | 97 pop., 12 fail, 10 caught, 85/85; 11 on month/hour | same | yes |
| WS13 mixed verdicts | 6 of 18 (v12 + v13) mixed; plus 2 TFinv against expectation | "6 of the 18" | partial (omits the 2) |


## 2026-12-10，第七轮审稿（R7，LEAD_ROUND23 B77）

- 对象：cc/round23 上 B76 编译的 PDF（33c09e5，107 页）。
- 审稿与数学报告见 REVIEW_R7.md。
- 下面是论断审计子代理的报告，原文照录。
- 统计：167 行；SUPPORTED 118，SCOPE 34，STATUS 10，UNSUPPORTED 5。

# R7 claim audit: main text (pp. 1-8), Figures 1-5, Tables 1-3

Sources used: `paper.pdf` text (`text/page_001`-`page_008`, and appendix pages to check the main text), `claims.yaml`
(CLn, macros, `nature`), `numbers.tex`, `predictions_all.json` (round/id/verdict/outcome/expected). The PDF pages could not be
rendered (no rasteriser on the machine), so the figures were checked through their extracted text (legends, annotations, captions)
and the appendix tables that hold their data (Tables 14, 20, 24, 26-30). Verdicts: SUPPORTED / SCOPE / STATUS / UNSUPPORTED, as
REQ_audit.md defines them. "pa" = `predictions_all.json`; "Tn" = table n of the paper.

Every decimal in pp. 1-8 was matched against the printed macro values in `numbers.tex`. All match except 0.023 (a CI end printed
to three decimals, 0.0228), and the Table 2 pooled values 0.999 / 0.997, which have no macro. Those two are in T14 (p. 57) and
agree with it. Bound phrases checked for rounding direction:
"at least 0.98" (0.9843; 0.98125), "D ≥ 0.83" (0.8375), "D ≥ 0.96" (0.9665), "R2 ≤ 0.02" (0.0125), "cosines up to 0.45" (0.4485),
"up to 32" (32), "below 90%" (Gemma 3 latent 0.84/0.86), "fail one rank below" (max 0.17 ≤ 0.20), "R100 = 0.01" (0.0125). All round in
the safe direction. The problems below are about content, scope and status, not about rounding.

## (a) Counts

| section | rows | SUPPORTED | SCOPE | STATUS | UNSUPPORTED |
|---|---|---|---|---|---|
| Abstract | 11 | 4 | 7 | 0 | 0 |
| 1 Introduction (incl. "Protocol and scope") | 16 | 11 | 4 | 0 | 1 |
| Figure 1 | 4 | 4 | 0 | 0 | 0 |
| 2 Setting and protocol | 16 | 13 | 1 | 0 | 2 |
| 3 Decoder-trained edits write instructions | 20 | 13 | 4 | 3 | 0 |
| Table 1 (13 rows + caption) | 14 | 13 | 0 | 1 | 0 |
| Table 2 (5 rows + caption) | 6 | 6 | 0 | 0 | 0 |
| Table 3 (8 rows + caption) | 9 | 5 | 4 | 0 | 0 |
| 4 What composes, and why rank N-1 | 23 | 18 | 4 | 1 | 0 |
| Figures 2-3 | 3 | 1 | 1 | 1 | 0 |
| 5 Checking composability | 11 | 6 | 1 | 2 | 2 |
| Figures 4-5 | 3 | 2 | 1 | 0 | 0 |
| 6 Related work | 9 | 9 | 0 | 0 | 0 |
| 7 Scope and limits | 12 | 6 | 4 | 2 | 0 |
| 8 Conclusion | 7 | 5 | 2 | 0 | 0 |
| Impact statement / AI disclosure (p. 8) | 3 | 2 | 1 | 0 | 0 |
| **total** | **167** | **118** | **34** | **10** | **5** |

## (b) Sentence tables

### Abstract (p. 1)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| A1 | Edits are usually accepted when the edited representation decodes correctly once | SUPPORTED | literature (Sec. 1 citations) | framing, backed by the cited steering/ReFT work |
| A2 | Pipelines that pass representations on undecoded need edits that compose (k steps when applied k times) | SUPPORTED | definitional; Hao 2025, Fu 2026 | motivation and definition |
| A3 | Composition measured exactly on single-token cyclic attributes of reconstructed sentences, and in the residual stream of four decoder-only models | SUPPORTED | CL74 (four models, three families) | matches Sec. 2 and T3 |
| A4 | Decoder-trained editors pass the one-step test, write an instruction, and "their chains break at the second step" | SCOPE | CL1, CL2 confirmed; CL3, CL39, CL30, CL29 | true for one-step C1 (R1 1.00, R2 0.00), but unrolled decoder-trained editors break only past their horizon (C1-U4 exact inside it, CL3; PC-U4 R4 ≥ 0.95, CL39; TFcycU R2 = 1.00, CL30), and the constant vector with C1's setting does not pass step 1 (R1 0.05 on T5Gemma, CL29) |
| A5 | "This holds for every editor form, write location, constraint and model we tried." | SCOPE | CL21, CL29, CL30, CL39, CL66, CL74 / CL47, CL51 | holds from the identity. Started from RRR-16, closure-constrained TFcyc keeps both one-way chains (1.00, CL47) and C1 keeps the T5Gemma weekday plus path (0.83-1.00, CL51) |
| A6 | Exact closed-form step on the token "composes over ten cycles wherever we fitted it" | SCOPE | CL60 (16/16), CL59 (7/8) | 10N was run only on 16 one-way encoder-decoder units. 1 of 8 alternating S-RRR units fails by 4N (0.89, T5Gemma compass8). Decoder-only fits were decoded to 2N only. Natural text 0.996 |
| A7 | ... and needs rank N-1 for N states, as an exact step on their harmonic code must | SUPPORTED | Prop. 1 (THEORY P1 9/9); CL31, CL76 | bound is proved. Fits fail at N-2 everywhere (max 0.17). The empirical part is descriptive (CL76/CL77) |
| A8 | "learned state writes keep one-way chains but lose alternating ones over longer horizons" | SCOPE | CL53, CL60, CL48 | one-way chains are also lost: 33 of 167 state-supervised units by 4N (CL53), all 10 Table-1 C3-U4 units by 10N (CL60), 12 of 97 on the minus path (CL48) |
| A9 | Readout vs decoded output "flags instruction writes after one step", no short test certifies | SCOPE | CL9 / CL39, CL49, CL47 | flags decoder-objective editors from the identity (66/66), but label-target editors (verdict H-label-instr) pass in 16 of 18 cells and warm-started C1 has D = 0.00 |
| A10 | "Every confirmatory test was locked before decoding, over 16 rounds" | SCOPE | CLmetaRounds 16; App. A p. 13 | 16 correct. App. A: v12's two re-analyses "ran on chains whose decoded outcomes were already known", and v11 dev chains were decoded before the lock. The AI disclosure admits the exception, the abstract does not |
| A11 | "we report every verdict, including the 22 that went against our expectations" | SCOPE | CL38 (22); T5 | 22 counts decided entries only. T5 also has 33 failed directional predictions and 45 mixed verdicts, and the 2 v11 DR entries against expectation are not counted |

### 1 Introduction and "Protocol and scope" (pp. 1-2)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| I1 | Edit methods are usually judged by one round trip (Turner; Zou; Li; Wu) | SUPPORTED | citations | literature |
| I2 | Some systems pass representations on undecoded (Chen 2022; Fu 2026; Hao 2025) | SUPPORTED | citations | literature |
| I3 | Measured exactly: cyclic slot reconstructed by frozen enc-dec, and residual stream of decoder-only models | SUPPORTED | Sec. 2 | design statement |
| I4 | C1 one-step correct in every world, fails at step 2 in every world (R2 = 0.00 both backbones, n = 480); closed form composes (Fig. 1) | SUPPORTED | CL1: CLoneCOneRone*Val 1.00, CLoneCOneRtwo*Val 0.00, N 480; CLoneRRRRtwoN* 1.00 | matches T1 |
| I5 | Edited token still reads as source; editor writes an instruction | SUPPORTED | CL2 (v2 M1-M3 H-instr); CLtwoSlotStaysBart 160 | locked, decided |
| I6 | No editor form, location, horizon, constraint or probe label changes this, nor do four decoder-only models | SUPPORTED | CL21, CL29, CL3, CL30, CL39, CL66, CL74 | from the identity, as Sec. 2 stipulates |
| I7 | The states of a cyclic attribute lie on harmonic planes | SUPPORTED | CL23, CL56 | descriptive. p. 6 notes it holds for any N centred points |
| I8 | Slot fit composes from rank N-1 and fails one rank below "in all 18 model-domain combinations, decoded or replayed in latent space" | SCOPE | CL76 (descriptive); T28 | the 18 count Mistral-Small weekday and month twice (15th-round prompts without control tokens, and 16th round), so there are 16 distinct combinations, and Fig. 3 claims own-format runs only. In latent replay Gemma 3 does not compose at N-1 (0.84-0.95). No status is given |
| I9 | At rank N-1 it held on every one-way chain over ten cycles (locked) | SUPPORTED | CL60 (v14 LC2b H-exact-holds, as expected) | 16/16 at 1.00. These are encoder-decoder units only |
| I10 | State writes keep one-way chains, but 33 of 167 composing over two cycles fail within four (locked), and "most lose alternating chains", even when trained on chains as long as the test | SCOPE | CL53 (33/167; mixed, against expectation), CL54, CL59, CL57 | numbers right. "Most" holds only by 4N: 26 of 89 fail at 2N (CL54), 44 of 63 by 4N (CL59). The locked LC verdict was mixed and against expectation, which this sentence leaves out |
| I11 | Readout vs decoded output "flags every instruction write we trained from the identity" | UNSUPPORTED | CL9 / CL39, CL49; pa v11 PC/* (H-label-instr) | label-target editors (CE plus frozen probe, trained from the identity, decided H-label-instr) are flagged in only 2 of 18 cells (CLthirtynineFlagged), and the vote readout misses them (CL49). CL9 itself is limited to "the decoder objective alone" |
| I12 | Running chains in latent space predicts most decoded outcomes | SUPPORTED | CL8 (0.931 / 0.959) | locked H-latent (see S5-5 for the value) |
| I13 | Probe-trained editors pass step 1 without writing the state. Two-cycle chains miss later failures, more often on alternating paths (Fig. 5) | SUPPORTED | CL49, CL53 (36/199), CL59 (50 of 79 fail) | consistent |
| I14 | "Each of 16 rounds committed its predictions ... to a git tag before decoding any confirmation chain." | SCOPE | App. A p. 13 (v12) | v12's minus-path screen and readout comparison were decided on chains already decoded. App. A calls the lock a commit, not a tag |
| I15 | Of 195 decided tests, 101 as expected, 22 against, 72 none | SUPPORTED | CL38: CLthirtyeightDecided/AsExpected/Against/None | matches T5 and pa (decided_class counts) |
| I16 | Evidence: single tokens, two enc-dec families, four decoder-only models of three families; look-up edits did not compose | SUPPORTED | CL74, CL13 | consistent |

### Figure 1 (p. 2)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| F1-1 | (a) Two rank-16 affine edits both decode correctly after one step | SUPPORTED | CL1 (R1 1.00 for C1 and RRR-16) | T1 |
| F1-2 | Decoder-trained edit leaves the slot at source and fails. RRR-16 / C3-U4 move the slot and compose (C3-U4 minus path not every seed) | SUPPORTED | CL2; CL4 (minus 0.48-1.00) | caveat given. "Compose" is meant at 2N; C3-U4 fails by 10N (CL60) |
| F1-3 | Intermediate states decoded here only to score | SUPPORTED | method | design |
| F1-4 | (b) BART month one-way plus: C1 fails from step 2; RRR-16 and C3-U4 "both 1.00" | SUPPORTED | CLoneRRRRtwoNBartVal, CLfourCThreeUfourBartVal 1.00; CLoneCOneRtwoBartVal 0.00 | matches T1 |

### 2 Setting and protocol (pp. 2-3)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| S2-1 | BART-base, T5Gemma 2B-2B bf16; 9B-9B and smaller as checks; no model updated | SUPPORTED | CL18 | setting |
| S2-2 | Domains and N (7, 12, 8, 4); plus/minus ±1 mod N | SUPPORTED | setting | definitional |
| S2-3 | Number words have no cycle; 240 WikiText-103 sentences | SUPPORTED | CLseventeenWorlds 240 | matches |
| S2-4 | RRR-r / S-RRR-r closed form; rank-16 affine trained editors; AdamW lr 1e-3; 600 and 1200 updates | SUPPORTED | CLmetaRank 16, CLmetaLR 0.001, CLmetaUpdatesOneStep 600, CLmetaUpdatesUnrolled 1200 | exceptions (CV-best lr 0.01, B4/AU 2400 updates) are in the appendix |
| S2-5 | State target = encoder's own encoding of the target sentence; clean encodings needed only in training | SUPPORTED | design | definitional |
| S2-6 | C1, C3 and RRR-r have the same form | SUPPORTED | design | definitional |
| S2-7 | "decoder-trained" vs "state-supervised"; start from identity unless stated | SUPPORTED | definition | used consistently in Sec. 3 |
| S2-8 | Composes if one-way R2N ≥ 90%, fails if ≤ 20% | SUPPORTED | CLmetaThrCompose 0.90, CLmetaThrFail 0.20 | matches |
| S2-9 | 95% world-cluster bootstraps or exact Clopper-Pearson | SUPPORTED | App. A p. 12 | matches |
| S2-10 | Seed-resampling intervals much wider: 0.80 [0.77, 0.83] vs [0.49, 1.00] (T25) | SUPPORTED | CL72: ExPooled, ExWorldLo/Hi, ExSeedLo/Hi | descriptive (CL72), not labelled |
| S2-11 | Readout: vote model over harmonic planes calibrated once on dev probes | SUPPORTED | CL6 | method |
| S2-12 | D ≥ 0.5 instruction write; D ≤ 0.2 readout-consistent first step | SUPPORTED | CLmetaThrDHigh 0.5, CLmetaThrDLow 0.2 | matches |
| S2-13 | Locked before decoding on fresh worlds, "(the last six rounds reused earlier rounds' worlds for their rank, fit-versus-apply, warm-start, unrolling, long-chain and write-location tests)" | UNSUPPORTED | App. A p. 13 | the rank test is v10 ("v10 and v11, rank and fit-versus-apply ... reused the fifth round's confirmation worlds"), so seven rounds (v10-v16) reused worlds, not six. The v12 re-analyses on known outcomes are also left out |
| S2-14 | The appendix lists "the 17 conditions removed or demoted before or at their lock" | UNSUPPORTED | CL37 (CLthirtysevenConditions 17, v10 DR); T5; pa | stale. 17 is the v10 count over v1-v9. T5 and pa list 24 demoted entries (+5 in v15, +2 in v16) |
| S2-15 | 101 of 195 decided as expected, 22 against, 72 none (T5) | SUPPORTED | CL38 | matches |
| S2-16 | "Results that were not locked are labelled exploratory or descriptive" | SCOPE | CL7, CL76, CL56, CL69, CL64, CL36, CL55, CL34 | several unlocked results in pp. 1-8 have no label (p. 5 "13 of 13", latent replay, "cosines up to 0.45"; p. 3 "R2 ≤ 0.02"; p. 6 "92 of the 157", "250 of the 349", "0.005-0.055") |

### 3 Decoder-trained edits write instructions (pp. 3-4)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| S3-1 | C1 month one-step 1.00 / 1.00 (n = 480); R2 = 0.00 and 0.00 | SUPPORTED | CL1 macros | matches |
| S3-2 | RRR-16 composes for 2N (1.00, 1.00), as does the base operator in each of ten single-template combinations | SUPPORTED | CLoneRRRRtwoN*; CLoneVfiveBaseMin (v5 G5_0) | matches |
| S3-3 | C1 holds on five further seeds in 3 combinations (R2 = 0.00) | SUPPORTED | CL24: CLtwentyfourCOneRtwoMax, Cells 3; pa v9 S confirmed | matches |
| S3-4 | Nothing in C1's objective asks for more than one step; the one-step check cannot tell it apart | SUPPORTED | argument | reasoning |
| S3-5 | C1 writes nearly the same for every source (median cosine 0.986), unrelated to the clean change (0.003; random 0.014-0.025; "exploratory") | STATUS | CL2: CLtwoWriteCosSource, CLtwoWriteCosCanon (v2 M1/M2, decided H-instr); CL26 null | 0.986 and 0.003 are the locked v2 M1/M2 statistics (CL2 confirmed), not exploratory. Only the null range (CL26) is exploratory. App. A p. 12 also notes that a high write cosine does not imply a near-constant write |
| S3-6 | Linear probe reads source (median 1.00); readout source in 160 of 160 worlds (BART weekday) | SUPPORTED | CLtwoProbeSource 1.00; CLtwoSlotStaysBart 160 | matches |
| S3-7 | Editor writes an instruction; a second application breaks the chain | SUPPORTED | CL2 | interpretation of locked results |
| S3-8 | Why an instruction ... "(an interpretation; the measurements above are exploratory)" | STATUS | CL2 (v2 M1-M3 locked) | interpretation labelled, but the M1-M3 measurements above are locked and decided, not exploratory |
| S3-9 | Trained with C1's objective, LoReFT, full-rank, MLP and a single optimised vector all write instructions (T2) | SCOPE | CL21; CL29 (CV-best) / pa v10 CV/* | true for CV-best (lr 0.01). With C1's own setting the vector does not learn on T5Gemma (4 entries failed, H-const-weak) and learns only minus on BART (4 mixed) |
| S3-10 | Slot-restricted C1: instruction in every seed of 4 combinations (R2 = 0.00, D = 1.00; locked), ≥ 0.98 of the write off span; context-restricted R1 = 1.00 | SUPPORTED | CL66: SlotRtwoMax, SlotDMin, SlotOffMin 0.9843, CtxROneMin | bound direction fine. The context part is descriptive and has no label |
| S3-11 | C1-U4 exact inside the horizon, fails past it (R2N 0.00 and 0.00) | SUPPORTED | CL3 (v4 U1, v5 L4 H-shortcut) | matches |
| S3-12 | Closure and inversion constraints are met "by cycling an instruction while the slot stays at the source code, and no chain composes at any weight" (locked) | SCOPE | CL30, CL42 / CL35, p. 58 | one-way 0.00 holds. But TFinv's slot drifts from the source (1.07 chords vs 0.003 for TFcyc, CL35), and TFinv alternating chains reach 0.94-1.00 on T5Gemma |
| S3-13 | Label through frozen probe: satisfy probe, none composes (R2N = 0.00; locked) | SUPPORTED | CL39 (RtwoNMax 0.00, PevalMin 1.00) | locked. Partly against expectation, not stated |
| S3-14 | Norm penalty, input noise, several templates leave R2 ≤ 0.02 | STATUS | CL69 (0.0125), CL64 (0.00) | numbers right, but both are descriptive with no label. The multi-template C1 (v6 M2) had verdict "neither" (BART R1 0.65-0.78) |
| S3-15 | No constant vector writes states exactly: increments sum to 0, constant sums to Nb | SUPPORTED | CL20 (B1a H-cancel); math | correct |
| S3-16 | Number words: C1 R2 = 0.00, D = 1.00; C3-U4 seed median R6 1.00; RRR-16 T5Gemma R6 0.00 against prediction; slot-only composes (descriptive) | SUPPORTED | CL33; CL41 OrdSlotMin | matches |
| S3-17 | Decoder-only: slot vector replaced after an intermediate layer, KV cache reads it | SUPPORTED | method | design |
| S3-18 | Decoder-trained slot editor writes instruction in all 7 (R2N 0.00, D ≥ 0.83); readout 0.88-0.99 vs 0.47-0.67; state-supervised keeps one-way in 13 of 21 seeds | SUPPORTED | CL74: AllCOneRtwoNMax, AllCOneDMin 0.8375, AllAgree/Naive, AllCthreeCompose 13 / N 21 | matches (13/21 is plus path, ≥ 0.95) |
| S3-19 | "Every locked test of these units held in 5 of the combinations"; exceptions Gemma 3 month (spectrum), Mistral month (freeze) | SCOPE | CL74 (5/7) / pa v15, v16 demoted | 5/7 is right as locked. But two of the five pass only because the dev pre-check removed conditions that failed when decoded: Mistral weekday DO2 F{1}-alt (decoded 0.887, condition ≥ 0.90; v15 and v16) and Gemma 3 weekday DO5 (decoded median 0.875 < 0.95). Counting every condition, 3 of 7 replicate |
| S3-20 | Warm starts: first step consistent; without state target none keeps both kinds of chain, "and with it not every alternating one" (10 of 20 against expectation) | SCOPE | CL47, CL58 (20/10), CL51 | with the state target, WS-C3U4 on T5Gemma month also loses one-way chains (1 of 3 seeds keeps both; min 0.49, CL51) |

### Table 1 (p. 4)

| # | row | verdict | ledger entry | reason |
|---|---|---|---|---|
| T1-1 | RRR-16 R1 1.00 [0.977, 1]† (160) both, gate | SUPPORTED | CLoneRRRRone* | matches |
| T1-2 | RRR-16 one-way plus R2N 1.00 (160), gate | SUPPORTED | CLoneRRRRtwoN* | matches |
| T1-3 | C1 R1 1.00 (480), decided H-instr | SUPPORTED | CLoneCOneRone*; pa v2 M1-M3, v3 T/T2 | matches |
| T1-4 | C1 R2N 0.00 [0, 0.023] (480), decided H-instr | SUPPORTED | CLoneCOneRtwoN* | matches |
| T1-5 | C1-U4 R2N 0.00 (480 / 320), decided H-shortcut | SUPPORTED | CL3 macros; pa v4 U1, v5 L4 | matches |
| T1-6 | C3-U4 plus R2N 1.00 (480 / 320), confirmed | SUPPORTED | CLfourCThreeUfour*; pa v9 S C3U4 (confirmed) | CL4 also cites v5/L4, which pa records as "decided", so "confirmed" rests on v9 S |
| T1-7 | C3-U4 minus 0.80 [0.77, 0.83] (480; 0.48-1.00) / 1.00 (320), descriptive | SUPPORTED | CLfourCThreeMinusBartPooled*, CLfourCThreeMinusBartLo | matches |
| T1-8 | F{1} plus 0.00 / 0.00, decided H-ms | SUPPORTED | CLfiveFonePlus*; pa v4 V1 | matches |
| T1-9 | F{1} alternating 1.00 / 0.91 [0.86, 0.96], decided H-ms | SUPPORTED | CLfiveFoneAlt* | matches |
| T1-10 | Latent prediction 0.931 [0.928, 0.934] (46,080) / 0.959, decided H-latent | STATUS | CLeightLatent*Val (ST re-pooling) vs CLeightAgreeBart 0.922 / CLeightNaiveBart 0.583 (locked v5 L1) | printed value is the later pooling over all non-CE L cells. The locked L1 statistic on BART is 0.922 vs 0.583 |
| T1-11 | Constant steering R1 0.00, confirmed H-cancel | SUPPORTED | CLtwentyBoneaRone*; pa v9 B1a "confirmed" | matches pa. claims.yaml CL20 calls it "decided" (ledger inconsistency) |
| T1-12 | Readout-indexed steering R2N 1.00, confirmed H-state-aware | SUPPORTED | CLtwentyBonecRtwoN*; pa v9 B1c | as above |
| T1-13 | LoReFT R2 0.04 [0.03, 0.06] (480; 0.00-0.12) / 0.00, confirmed H-objective | SUPPORTED | CLtwentyoneLoReFTRtwo*; CLseedTabOneLoReFTRTwoBartHi 0.12 | matches |
| T1-cap | Caption: pooling, intervals, status classes; "the locked test may have used other worlds or seeds" | SUPPORTED | T8 | discloses the mismatch in general terms |

### Table 2 (p. 4)

| # | row | verdict | ledger entry | reason |
|---|---|---|---|---|
| T2-1 | C1 1.00/1.00, 0.00/0.00, 1.00/1.00 | SUPPORTED | CLtwentyfourSCOneROne*, CLtwentyfourSCOneD*; T14 | matches |
| T2-2 | CV-best 0.999/1.00, 0.00/0.00, 1.00/1.00 | SUPPORTED | CL29; T14 (no macro for 0.999) | matches T14 |
| T2-3 | LoReFT-C1 1.00/1.00, 0.06/0.00, 1.00/1.00 | SUPPORTED | CLtwentyoneLoReFTRtwoBartPooled 0.06, ...TfivePooled 0.00 | matches |
| T2-4 | TFcyc 1.00/0.999, 0.00/0.00, 1.00/0.999 | SUPPORTED | CL30; T14 | matches T14 |
| T2-5 | TFinv 0.997/1.00, 0.00/0.00, 0.997/1.00 | SUPPORTED | CL30; T14 | matches T14 |
| T2-cap | Pooled over worlds, seeds, cells, both paths; "one-way R2N = 0 in every row"; target-free admitted seeds only | SUPPORTED | CL21, CL29, CL30 (R2N max 0.00) | matches |

### Table 3 (p. 4)

| # | row | verdict | ledger entry | reason |
|---|---|---|---|---|
| T3-cap | Caption: "✓ if all hold, else the failed ones; †DO5 removed by the pre-check before decoding" | SCOPE | pa v15/v16 demoted entries; T24 | only DO5 removals are marked. The pre-check also removed DO2 F{1}-alt (Mistral weekday v15 and v16, Gemma 3 weekday) and DO1a S-RRR-11 (Gemma 3 month) |
| T3-1 | Gemma 2 wd: 1.00 / .14 / .00 / .84 / 3/3 / .99/.64 / ✓ | SUPPORTED | CL25; CLseventyfourAllNtwoMax 0.1375 | matches (D .84 here, "≥ 0.83" in the text, both from 0.8375) |
| T3-2 | Gemma 3 wd: ... 1/3 ... ✓† | SCOPE | pa v15 DO/gemma3_12b/weekday DO5, DO2-alt | ✓ only because DO5 (decoded median 0.875, needs 0.95) and DO2-alt were removed. DO2-alt is not marked |
| T3-3 | Gemma 3 mo: ... 0/3 ... DO3 † | SCOPE | CL68 (s1 330 > s6 308); pa DO1a removed | DO3 failure correct. DO1a (the N-1 rank test) was also removed before the lock, so its 1.00 is descriptive; not marked |
| T3-4 | Mistral wd: 1.00 / .07 / .00 / 1.00 / 3/3 / .99/.67 / ✓ | SCOPE | pa v16 DO-M/mistral_small/weekday DO2 F{1} alternating; CLseventyfourMistralFoneAlt 0.89 | ✓ hides a removed condition that failed when decoded (0.887 < 0.90) |
| T3-5 | Mistral mo: ... 2/3 ... DO2 † | SUPPORTED | CLseventyfourMistralFonePlus 0.31 (> 0.20) | matches |
| T3-6 | Qwen3 wd: ... 2/3 ... .97/.62 ✓ | SUPPORTED | CL74 | matches |
| T3-7 | Qwen3 mo: ... 2/3 ... .96/.57 ✓ | SUPPORTED | CL74 (NaiveLo 0.57) | matches |
| T3-8 | Gemma 2∗ mo (descriptive): 1.00 / .07 / ... ✓ | SUPPORTED | CL68 GtwoMonth (descriptive) | labelled ∗ |

### 4 What composes, and why rank N-1 (pp. 4-6)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| S4-1 | C3-U4 one-way R2N 1.00 / 1.00; ≥ 0.98 per seed on five further seeds; 1.00 at 9B-9B | SUPPORTED | CL4; CLtwentyfourCThreeMin 0.98125; CLeighteenCThreeMin | bound direction fine |
| S4-2 | Slot fit at N-1 holds in all 16 units over 4N and at 10N (locked); all-token operator fails in 4 of 8; every Table-1 C3-U4 unit fails (descriptive) | SUPPORTED | CL53 (SRRR 16/16), CL60 (16; base 4/8; C3 10/10) | matches |
| S4-3 | Harmonic planes; state x at angle 2πkx/N (Engels; Karkada) | SUPPORTED | definition | math |
| S4-4 | "measured planes are not exactly orthogonal (cosines up to 0.45)" | SCOPE | CL56 (10 enc-dec cells) / T29 | 0.45 is the encoder-decoder maximum. T29 gives largest principal-angle cosines 0.50 (Mistral†), 0.65 and 0.80 (Gemma 3) for the decoder-only codes of Fig. 3 |
| S4-5 | s_k ∝ a_k sin(πk/N); "measured s1 is the smallest in 13 of 13 cells on the two main backbones" | STATUS | CL7 (6 locked in v4 V0 + 7 exploratory); pa v4 V/V0 "failed" | count right, but no status: 7 cells are exploratory and the locked test (V0) failed on its a1 condition |
| S4-6 | Ω on S, rotation by 2πk/N in plane k | SUPPORTED | definition | math |
| S4-7 | Proposition 1 and the averaging argument | SUPPORTED | App. C; THEORY CLtheoryPoneHolds 9/9 | argument checks |
| S4-8 | An exact step must move every plane; N-1 = dimension of the affine span | SUPPORTED | Prop. 1 | math |
| S4-9 | Fitted operators compose at N-1 and fail one rank below "in all 18 model-domain combinations", also in latent replay, "so the threshold belongs to the operators" | SCOPE | CL76 (descriptive, round 21, existing caches); T28 | "18" counts the two Mistral no-control-token runs that the Fig. 3 caption excludes (16 distinct). No status is given for the descriptive replay |
| S4-10 | The bound alone does not force it; rank N-2 leaves one direction unmoved | SUPPORTED | Prop. 3(d); App. D.10 | consistent |
| S4-11 | With 1/k amplitudes the simulation composes below N-1 in 8 of 14 | SUPPORTED | CL75 (Below 8, Cells 14) | simulation |
| S4-12 | Measured amplitudes decay more slowly (α 0.04-0.60); threshold exactly at N-1 in 12, all but Gemma 3 (descriptive, post hoc) | SUPPORTED | CL77 (AlphaLo 0.037, AlphaHi 0.5996, MeasMatch 12) | labelled correctly |
| S4-13 | "On these codes no direction of S is weak enough to leave unmoved." | SCOPE | CL77; App. D.10 | a post hoc simulation inference stated as fact for all codes. D.10 hedges ("As far as this simulation goes") and the simulation does not capture Gemma 3 |
| S4-14 | All-token fits need more rank (r* up to 32, hour on T5Gemma; T34), because of the fit, not the application (locked, 4 of 5) | SUPPORTED | CL31 RstarTfiveHour 32; CL41 Hfit 4/5 | matches (T5Gemma month mixed) |
| S4-15 | Least squares retains the fundamental least (Prop. 2); locked test held in all 5 | SUPPORTED | CL32 (v10 RK_fund 5/5 confirmed) | matches |
| S4-16 | Freezing the fundamental: one-way breaks, alternating survives, in all 8 locked cells of its first test | SUPPORTED | CL5 CLfiveVoneN 8; pa v4 V1 | restricted to the first test (later M3, N4, DO2 exceptions exist) |
| S4-17 | Any N centred points decompose into planes; content = which planes carry the state | SUPPORTED | argument | correct |
| S4-18 | Scrambled order still composable (10 of 10), different rank; composing editors stay near the gold code (descriptive) | SUPPORTED | CL11 10/10 (confirmed); CL35 | "descriptive" fits only the second clause |
| S4-19 | Slowest plane = the one a short chain does not test and a rank-limited fit retains least | SUPPORTED | CL7, CL32 | interpretive, consistent |
| S4-20 | 12 of 97 plus-composing seed-cells fail minus; 25 of 42 unrolled fail alternating 2N (descriptive); also when trained to 2N (locked) | SUPPORTED | CL48 (97/12), CL54 (42/25), CL57 | numbers right ("training sampled ... four steps" applies to the unrolled editors only) |
| S4-21 | Slot-restricted: every one-way chain (locked); alternating BART 0.93, 0.94, T5Gemma 0.34, 0.45; a quarter of the write off span | SUPPORTED | CL67 (AltBart 0.925/0.940, AltTfive 0.335/0.446, OffTfive 0.22-0.25) | matches |
| S4-22 | Projected: alternating 2N kept in 3 of 4 (locked; one mixed, against expectation), decay by 4N | SUPPORTED | CL73 (R4N 0.19-0.90 on T5Gemma) | matches |
| S4-23 | "Those that fail on the minus path turn some harmonic plane with the wrong gain or angle in a single step (ρ = -0.60, -0.61 over 61; descriptive)" | SCOPE | CL70; T26 | ρ is right, but a moderate correlation is stated as a property of every failing editor. In T26 a failing editor (BART month seed 43) has fundamental gain 1.00, angle 0.01 |

### Figures 2-3 (p. 5)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| F2-1 | Title: "Where the first step writes decides whether chains compose" | SCOPE | CL45, CL66, CL67, CL73 (descriptive) / CL51, CL47 | causal claim from descriptive shares. Warm-started TFinv/TFcyc put 0.78 / 0.62-0.68 of the write in the planes and still fail, and SS-P writes in span yet decays by 4N |
| F2-2 | Decoder-trained write off span or on context and never compose; state-supervised write inside and keep one-way; projection raises T5Gemma alternating | SUPPORTED | CL66 (SlotOff 0.98, AllCtx 0.54-0.93, R2N 0.00); CL67; CL73 (6/6 raised) | matches |
| F3-1 | "The rank threshold is already there without the decoder"; own prompt format; fails at N-2 under both, composes at N-1 decoded; Gemma 3 latent below 90% | STATUS | CL76 (descriptive); T28 | figures match T28 (nearest readout 0.84/0.86). Descriptive and post hoc (existing caches), with no status. Its scope (own format) conflicts with the "18" in the text |

### 5 Checking composability (p. 6)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| S5-1 | Fifth round: every decoder-trained cell D ≥ 0.5 and failed, every state-supervised D ≤ 0.2 (min 1.00 over 66, max 0.00 over 82) | SUPPORTED | CL9 (CLnineCEDMin, CLnineStateDMax, cells 66/82) | locked, confirmed |
| S5-2 | "the separation held at 9B-9B and for every instruction writer added later." | UNSUPPORTED | CL18 (DsepCells 24) / CL39, CL49, CL47 | 9B-9B is right. Label-target editors added in v11 (verdict H-label-instr) are flagged in only 2 of 18 cells, and warm-started C1 has D = 0.00 |
| S5-3 | Not a certificate: 92 of 157 with D ≤ 0.2 do not compose; probe editors pass; warm starts all pass; 250 of 349 trained units do not compose (T31) | STATUS | CL36 (92/157), CL55 (250/349), CL47 | numbers right. Both counts are descriptive and unlabelled, next to a "locked" sentence. 92/157 includes closed-form cells that fail by construction |
| S5-4 | D tells whether the first step moved the readout, not whether the chain holds | SUPPORTED | CL9, CL36 | consistent |
| S5-5 | Latent chain predicts 0.931 (BART) and 0.959 (T5Gemma) vs 0.630 and 0.641 "(locked; Figure 15)" | STATUS | CLeightLatentBartVal / CLeightNaiveBartVal (ST; CL34 PB "preregistered estimate") vs CLeightAgreeBart 0.922, CLeightNaiveBart 0.583, CLeightNaiveTfive 0.639 (v5 L1) | the printed pair is the tenth-round re-pooling. The locked L1 statistic (0.922 vs 0.583 on BART) is not printed in the main text |
| S5-6 | Dev-chain baseline falls short by only 0.005-0.055; precision 0.89-0.96; errors mostly overestimates (T35) | SUPPORTED | CL34 (DevGainLo/Hi, PrecLo/Hi); CL15 (6,601 over vs 2,656 under) | numbers right (descriptive, not labelled) |
| S5-7 | Latent R2N ranks 61 editors' minus chains, AUC 0.89 (descriptive) | SUPPORTED | CL70 (N 61, LatentAUC 0.894) | matches |
| S5-8 | Readout needs clean encodings of every candidate state | SUPPORTED | design | correct caveat |
| S5-9 | 199 one-way units compose at 2N, 36 fail by 4N (locked; mixed, against expectation); 79 alternating, 29 hold at 4N (locked) | SUPPORTED | CL53 (199/36), CL59 (79/29) | matches |
| S5-10 | "Only the slot-only operator at rank N-1 held everywhere: all 16 of its one-way units to 10N, and 7 of its 8 alternating ones to 4N." | UNSUPPORTED | CL59 (SRRRHold 7 of 8, SRRRMin 0.894); App. D p. 79 | contradicts itself: the eighth alternating unit (T5Gemma compass8) ends at 0.89 < 0.90, so it did not hold everywhere |
| S5-11 | What to check: test both paths and alternating chains as long as use; "D rejects instruction writers cheaply" | SCOPE | CL39, CL47, CL49 | recommendation is sound, but D does not reject the label-target or warm-started writers |

### Figures 4-5 (p. 7)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| F4-1 | (a) Unrolled decoder-trained editors exact inside horizon, fail after it | SUPPORTED | CL3, CL22 | matches |
| F4-2 | (b) Fifth round: the two families completely separated by D; D does not tell which state-supervised compose | SUPPORTED | CL9; T31 (29 of 82 accepted fail) | matches |
| F5-1 | "Long chains separate operators ... Only the slot-only operator at rank N-1 stays at one; the C3-U4 editors of Table 1 fail within a few cycles." | SCOPE | CL60 (16 at 1.00; C3-U4 10/10 fail, max 0.88); CL59 | the bottom (alternating) panel holds one S-RRR unit that ends at 0.89, so it does not "stay at one" there |

### 6 Related work (pp. 6-7)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| R1 | Steering/RepE/ITI/ReFT are judged by one intervention | SUPPORTED | citations | literature |
| R2 | Steering vectors unreliable across inputs (Tan 2024) | SUPPORTED | citation | literature |
| R3 | One-step editors write instructions, like function vectors (Todd 2024) | SUPPORTED | CL2 | consistent |
| R4 | DAS writes a state by construction but needs the target encoding at every step | SUPPORTED | citation | characterisation |
| R5 | Probe-guided interventions; our probe-trained editors satisfy the probe without writing the state | SUPPORTED | CL39 | consistent |
| R6 | Weight editing / task arithmetic combine different edits; sequential edits interfere | SUPPORTED | citations | literature |
| R7 | Equivariant / Koopman learning vs fixed representations | SUPPORTED | citations | positioning |
| R8 | Cyclic attributes on circles; Fourier features; composition depends on the multi-plane code | SUPPORTED | CL5, CL12, CL77 | consistent |
| R9 | Idempotent encode-decode; instruction write = latent the decoder maps to the target (App. E) | SUPPORTED | CL2 | consistent |

### 7 Scope and limits (pp. 7-8)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| S7-1 | 240 WikiText-103 sentences: slot operator R2N 0.996 / 0.996; C1 R2 = 0.00, D ≥ 0.96; latent prediction holds | SUPPORTED | CL17 (SRRR 0.996, COneRtwo 0.00, DMin 0.9665); pa v8 N5 | matches |
| S7-2 | "the freeze test holds on BART-base and fails on T5Gemma." | STATUS | pa v8 N/t5/N4 "confirmed"; pa v8 N4/t5/month-nat/F1_plus "dropped before the lock"; CLseventeenFoneTfive 0.31 | the locked T5Gemma freeze test held. Only the F{1}-plus condition removed before the lock fails (CL17: "under its original threshold") |
| S7-3 | 9B-9B: "four of six locked tests hold (five after the removal of one condition)"; smaller sizes repeat weekday (exploratory) | STATUS | pa v8 G/* (G1, G3, G4, G5, G6 confirmed, G2 month failed); CLfiveDroppedNineB 0.48 | as locked, five of six hold. The removed condition was dropped before the lock, so "four of six locked" counts a non-locked condition |
| S7-4 | Unseen templates: slot operator composes, C1 transfers less (mixed); alternating drift (confirmed); Remark 1 failed | SUPPORTED | CL14, CL16 | matches |
| S7-5 | End-to-end decoder signal "produced instruction writes in every form we tried" | SCOPE | CL21, CL29, CL66, CL74 / pa v10 CV/t5 failed | the constant vector with C1's own setting learned no step on T5Gemma (H-const-weak) |
| S7-6 | "Two remedies worked here": state target and edits confined to the state subspace (projection approximates) | SCOPE | CL48, CL53, CL60, CL73 | Sec. 4 says learned state writes "compose only in part": minus path 12/97, 33/167 fail by 4N, 10/10 fail by 10N. Projection fails 1 of 4 at 2N and decays by 4N |
| S7-7 | Test the edit on chains as long as its use | SUPPORTED | recommendation | consistent |
| S7-8 | States are single tokens; natural text covers months only | SUPPORTED | CL17 | correct |
| S7-9 | "With two attributes in one sentence, editors applied in turn behave as when alone (Appendix D.3)" | SCOPE | CL40 (8/8) / CL50 | over 48 steps BART C3-U4 (both down) is mixed (0.44-0.98), and a frozen reader misreads the weekday for RRR-16/S-RRR on BART-base (6 verdicts against expectation, CLfiftyAgainst) |
| S7-10 | Look-up (binding) editor decays by 100 steps on all eight seeds (R100 = 0.01), even with oracle routing | SUPPORTED | CL13 (BindRhundredVal 0.0125, HundredMax 0.0625, OrEightThirty 0.04) | matches |
| S7-11 | Beam search: C1 still fails, RRR-16 composes, one C3-U4 cell 0.906 to 0.887, locked, against expectation | SUPPORTED | CL43 (Greedy 0.906, Beam 0.887) | matches |
| S7-12 | "main trained-editor results rest on eight seeds in 3 combinations" | SCOPE | CL24 (3 cells) / CL4 (T5Gemma C3-U4 "seeds 42-43"; T1 n = 320) | T5Gemma month C3-U4 has 2 + 5 = 7 seeds |

### 8 Conclusion (p. 8)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| C1 | One correct decoded step need not compose | SUPPORTED | CL1 | confirmed |
| C2 | Decoder objective alone: "editors of every form, write location and constraint we tested write an instruction", enc-dec and decoder-only alike | SCOPE | CL21, CL29, CL30, CL66, CL74 / pa v10 CV | the CV editor with C1's setting does not learn on T5Gemma. Decoder-only tested the slot form only |
| C3 | Exact step at the required rank held over ten cycles; learned state writes held on one-way chains but not reliably on alternating ones or for longer | SUPPORTED | CL60, CL53, CL54, CL59 | consistent (more accurate than the abstract) |
| C4 | One decoded step is the wrong acceptance test | SUPPORTED | CL1, CL53 | consistent |
| C5 | "Only editors given targets that encode the next state composed" | SCOPE | CL47 (TFcycOneWayMin 1.00), CL51 | warm-started TFcyc (closure only, no target) composes on both one-way paths by Sec. 2's definition. Warm-started C1 keeps T5Gemma weekday plus |
| C6 | No constant steering vector writes states exactly | SUPPORTED | CL20; math | correct |
| C7 | Results do not transfer directly but name the property | SUPPORTED | framing | hedged |

### Impact statement and AI disclosure (p. 8)

| # | sentence (shortened) | verdict | ledger entry | reason |
|---|---|---|---|---|
| X1 | One-step test can pass edits that fail when chained; checks catch some failures | SUPPORTED | CL1, CL9, CL8 | consistent |
| X2 | "Every reported number is generated by scripts from the experiment records" | SUPPORTED | claims.yaml / numbers.tex headers | ledger is generated. Table 2's 0.999 / 0.997 are not in numbers.tex (they match T14) |
| X3 | Locked before confirmation data were decoded "(two re-analyses of earlier chains aside; Section 2)" | SCOPE | App. A pp. 13-14 | Section 2 does not mention the re-analyses (it says "before decoding any confirmation chain"). v11 dev chains decoded before the lock are also left out |

## (c) Problems that most need the authors' attention (ranked)

1. **The step-1 check is said to catch every instruction writer, but it misses the label-target ones** (UNSUPPORTED).
   - p. 1: "flags every instruction write we trained from the identity".
   - p. 6: "the separation held at 9B–9B and for every instruction writer added later".
   - The v11 label-target editors were trained from the identity with CE plus a frozen probe, and most cells were decided H-label-instr (pa v11 PC/*). D flags only 2 of their 18 cells (CLthirtynineFlagged), and the vote readout misses them (CL49). Warm-started C1 has D = 0.00 (CL47).
   - CL9 itself is limited to "the decoder objective alone". The sentences should carry that restriction. The abstract's "flags instruction writes after one step" (p. 1) needs the same fix.

2. **Decoder-only replication counts depend on conditions the dev pre-check removed, and Table 3 hides most of those removals.**
   - p. 4: "Every locked test of these units held in 5 of the combinations". Table 3 shows "✓" for Mistral weekday and "✓†" for Gemma 3 weekday.
   - Removed before the lock, then decoded:
     - Mistral weekday DO2 F{1}-alternating: decoded 0.887, the condition needs ≥ 0.90 (v15 and v16; T24; CLseventyfourMistralFoneAlt).
     - Gemma 3 weekday DO5: decoded seed median 0.875, needs 0.95.
     - Gemma 3 month DO1a: S-RRR-11 is the rank test itself.
   - The caption marks only "†DO5 removed by the pre-check before decoding".
   - With every condition counted, 3 of 7 combinations replicate. The text and Table 3 should name all removals and their decoded values.

3. **The abstract generalises past the data.**
   - "their chains break at the second step. This holds for every editor form, write location, constraint and model we tried": unrolled and target-free decoder-trained editors break only past their horizon (CL3, CL30, CL39). Editors warm-started from RRR-16 keep one-way chains (TFcyc, CL47) or a plus path (C1 on T5Gemma weekday, CL51).
   - "composes over ten cycles wherever we fitted it": 10N covers only the 16 one-way encoder-decoder units (CL60). One of the 8 alternating units fails by 4N (CL59). Decoder-only fits were decoded to 2N only.
   - "learned state writes keep one-way chains": one-way chains also fail. 33 of 167 fail by 4N (CL53), all 10 Table-1 C3-U4 units fail by 10N (CL60), and 12 of 97 fail on the minus path (CL48). The conclusion's wording ("not reliably on alternating ones or for longer") is the accurate one.

4. **"Held everywhere" contradicts itself.**
   - p. 6: "Only the slot-only operator at rank N−1 held everywhere: all 16 of its one-way units to 10N, and 7 of its 8 alternating ones to 4N."
   - p. 7 (Figure 5): "Only the slot-only operator at rank N − 1 stays at one".
   - The eighth alternating unit (T5Gemma compass8) ends at 0.89 (CL59 SRRRMin 0.894; App. D p. 79). The appendix Figure 6 caption repeats "stay at 1 on both".

5. **"All 18 model–domain combinations" counts Mistral-Small twice, and the latent-replay result has no status.**
   - p. 1 and p. 5: "fails one rank below in all 18 model–domain combinations".
   - T28's 18 rows include Mistral-Small weekday and month twice: the fifteenth-round runs "no control tokens" and the sixteenth-round runs. That is 16 distinct combinations. Figure 3's caption claims the combinations were "run in the model's own prompt format".
   - The latent replay (CL76) is descriptive and post hoc on existing caches, but is given without a status on pp. 1, 5 and in Fig. 3. In latent replay Gemma 3 does not compose at N−1 (0.84–0.95).

6. **Protocol statements are stale or omit exceptions.**
   - Abstract "Every confirmatory test was locked before decoding" and p. 2 "before decoding any confirmation chain": v12's minus-path screen and readout comparison "ran on chains whose decoded outcomes were already known" (App. A p. 13). The AI disclosure's "(two re-analyses of earlier chains aside; Section 2)" points to a section that does not mention them.
   - p. 3 "the last six rounds reused earlier rounds' worlds for their rank, ... tests": the rank test is v10, so seven rounds reused worlds.
   - p. 3 "the 17 conditions removed or demoted": 17 is the v10 count over v1–v9 (CL37). T5 and pa list 24 demoted entries.
   - Abstract "the 22 that went against our expectations": 22 is the decided-entry count only. T5 also has 33 failed directional predictions and 45 mixed verdicts.

7. **Two pre-lock removals are reported in a way that misstates the locked verdict.**
   - p. 7: "the freeze test holds on BART-base and fails on T5Gemma". The locked v8 N/t5/N4 is "confirmed" in pa. The failing F{1}-plus condition was dropped before the lock (CL17: "under its original threshold").
   - p. 7: "four of six locked tests hold (five after the removal of one condition)". As locked, five of six hold (pa v8 G/*).
   - Both framings are conservative, but they mislabel what was locked.

8. **The latent-prediction numbers labelled "locked" are a later re-pooling.**
   - p. 6: "0.931 ... and 0.959 ..., against 0.630 and 0.641 ... (locked; Figure 15)". Table 1 row: "decided H-latent".
   - The locked v5 L1 statistic on BART is 0.922 against 0.583 (CLeightAgreeBart / CLeightNaiveBart). 0.931/0.630 is the tenth-round pooling over all non-CE L cells (CLeightLatent*Val; CL34 "descriptive, preregistered estimate").

9. **Plane cosines are understated for the decoder-only codes** (p. 5).
   - "measured planes are not exactly orthogonal (cosines up to 0.45)".
   - CL56's 0.45 covers BART/T5Gemma only. T29 gives 0.65 and 0.80 for Gemma 3 and 0.50 for Mistral†, which are in Figure 3's set.
   - This matters because D.10 ties the threshold to plane cosines "at the largest cosine we measured".

10. **The warm-start and remedy sentences leave out one-way failures with the state target.**
    - p. 4: "and with it not every alternating one". WS-C3U4 on T5Gemma month keeps both one-way chains in 1 of 3 seeds, with a minimum of 0.49 (CL51).
    - p. 7: "Two remedies worked here".
    - p. 8: "Only editors given targets that encode the next state composed". Warm-started TFcyc, which has no target, keeps both one-way chains at 1.00 (CL47).

11. **Status labels are missing or wrong on several unlocked or locked results.**
    - p. 5 "measured s1 is the smallest in 13 of 13 cells": 7 cells are exploratory, and the locked V0 failed overall.
    - p. 3 "(median cosine 0.986 ...; exploratory)" and "the measurements above are exploratory": these are the locked v2 M1–M3 statistics (CL2 confirmed). App. A p. 12 also warns that a high write cosine does not imply a near-constant write.
    - p. 3 "A norm penalty, input noise and training on several templates leave R2 ≤ 0.02": descriptive. The multi-template unit's verdict was "neither".
    - p. 6 "92 of the 157 ... 250 of the 349": descriptive.
    - These contradict p. 3's "Results that were not locked are labelled exploratory or descriptive".

12. **Smaller overstatements.**
    - p. 3, target-free constraints: "while the slot stays at the source code, and no chain composes at any weight we tried". TFinv drifts 1.07 chords from the source (CL35), and its alternating chains reach 0.94–1.00 on T5Gemma.
    - p. 3: "a single optimised vector all write instructions". With C1's own setting the vector failed to learn on T5Gemma (4 failed, 4 mixed entries in v10 CV).
    - p. 6: "Those that fail on the minus path turn some harmonic plane with the wrong gain or angle". This rests on ρ ≈ −0.6.
    - p. 5, Figure 2: "Where the first step writes decides whether chains compose". This is a causal claim from descriptive shares, with counterexamples (CL51).
    - p. 8: "eight seeds in 3 combinations". T5Gemma C3-U4 has 7 seeds.
    - p. 8: "editors applied in turn behave as when alone". CONS2 reader drift: 6 verdicts against expectation (CL50).

Ledger-internal notes (not main-text claims, for the maintainers):
- claims.yaml calls CL20/CL21 "decided", while pa records v9 B1a/B1c/B2 as "confirmed" (Table 1 follows pa).
- 0.0625 is printed "0.07" (CLthirteenHundredMax) and "0.06" (CLseedTabOneBindRHundredBartHi).
- 0.075 is printed "0.08" (CLseventyfourSRRRBelowMax) where Table 3 prints .07.
- 0.8375 is printed "0.84" (CLtwentyfiveCOneD) and "0.83" (CLseventyfourAllCOneDMin).
- The App. D Figure 6 caption ("stay at 1 on both") contradicts the 0.89 in its own text.

## 2026-12-10，R7b 复核（R7b，LEAD_ROUND24 B82）

冷启动子代理，只读 B81 的 PDF 与台账；复核 R7 中非 SUPPORTED 的 48 行与本轮改过的句子。数学复核见 paper/REVIEW_R7b.md。

# R7b audit: claim re-check

Materials used: `paper.pdf` (page texts in `text/`; the PDF could not be rendered, so Table 2's marks were read from the PDF's glyph stream: the Dingbats cross follows Gemma 3 wd DO5, Gemma 3 mo DO5 and Mistral wd DO2a, and nothing else), `claims.yaml`, `numbers.tex`, `predictions_all.json`, `R7_rows.md`, `changed_wordiff.txt`. Page numbers are those of the current PDF. Main text is pp. 1-8; the statements are on p. 9.

Verdicts: SUPPORTED, SCOPE, STATUS, UNSUPPORTED (as defined in REQ_audit.md); DELETED = the sentence is no longer in the PDF.

## (a) Counts

### Set 1: the 48 R7 rows (old verdict to new verdict)

| R7 verdict \ new | SUPPORTED | SCOPE | STATUS | UNSUPPORTED | DELETED | total |
|---|---|---|---|---|---|---|
| SCOPE | 22 | 8 | 2 | 0 | 1 | 33 |
| STATUS | 7 | 1 | 2 | 0 | 0 | 10 |
| UNSUPPORTED | 2 | 3 | 0 | 0 | 0 | 5 |
| **total** | **31** | **12** | **4** | **0** | **1** | **48** |

- One sentence was deleted: S4-13 ("On these codes no direction of S is weak enough to leave unmoved.").
- 39 of the 48 rows were reworded. The rows not touched in the text are S2-16 and F3-1. T1-10 and the four Table-3 rows (now Table 2) changed because the tables were regenerated, not through the word diff.
- No row is still UNSUPPORTED. All five old UNSUPPORTED rows are fixed or reduced to SCOPE.

### Set 2: sentences changed or added since R7 (main text, statements, and Appendices A, C, D, G of the diff)

| section | rows | SUPPORTED | SCOPE | STATUS | UNSUPPORTED | of which also in set 1 |
|---|---|---|---|---|---|---|
| Abstract (p. 1) | 6 | 3 | 3 | 0 | 0 | 6 |
| 1 Introduction (pp. 1-2) | 7 | 4 | 2 | 1 | 0 | 4 |
| 2 Setting and protocol (pp. 2-3) | 7 | 5 | 1 | 0 | 1 | 2 |
| 3 Decoder-trained edits (pp. 3-5, incl. Fig. 2, Table 1 caption) | 12 | 9 | 2 | 1 | 0 | 8 |
| 4 What composes (pp. 4-6) | 15 | 12 | 2 | 1 | 0 | 4 |
| 5 Checking composability (pp. 6-7, incl. Fig. 5) | 9 | 5 | 4 | 0 | 0 | 6 |
| 6 Related work (pp. 7-8) | 5 | 5 | 0 | 0 | 0 | 0 |
| 7 Scope and limits (pp. 7-8) | 7 | 6 | 1 | 0 | 0 | 6 |
| 8 Conclusion (p. 8) | 3 | 3 | 0 | 0 | 0 | 2 |
| AI disclosure (p. 9) | 1 | 1 | 0 | 0 | 0 | 1 |
| Appendices A, C, D.1/D.10, G (changed sentences with a number or claim) | 14 | 12 | 2 | 0 | 0 | 0 |
| **total** | **86** | **65** | **17** | **3** | **1** | **39** |

The 39 set-2 rows that are also set-1 rows have the same verdict in both sets. They cover 40 set-1 rows because A10 and A11 are now one sentence.

### Total

There are 95 distinct sentences: 48 set-1 rows (one deleted) plus 47 set-2 rows not in set 1. Of the 94 sentences still in the paper:
- 71 are SUPPORTED: 31 in set 1, 40 new;
- 18 are SCOPE: 12 in set 1, 6 new (In2, S4g, S4l, S5c, AG4, AG5);
- 4 are STATUS, all in set 1;
- 1 is UNSUPPORTED, new (S2d′).

Merging sentences that share one cause, the 23 non-SUPPORTED sentences make 13 ranked items in (c).

## (b) Tables

### Set 1: the R7 rows

| # | R7 row | sentence now (shortened, numbers kept) | page | R7 | new | ledger entry | reason (one line) |
|---|---|---|---|---|---|---|---|
| 1 | A4 | Decoder-trained editors pass the one-step test, write an instruction, "chains break as soon as they run past the steps they were trained on" (reworded) | 1 | SCOPE | SUPPORTED | CL2, CL3, CL39 (PC-U4 R4 >= 0.95, R7 0.00), CL30 (TFcycU R2 1.00 inside horizon) | The horizon now covers C1-U4, PC-U4 and TFcycU. The exceptions to "pass the one-step test" are carried by A5. |
| 2 | A5 | "This holds for every editor form, write location, constraint and model we trained from the identity." (reworded) | 1 | SCOPE | SCOPE | CL29 (CV at C1 setting: T5Gemma R1 0.05, H-const-weak; BART minus only); CL64 (multi-template C1 BART R1 0.65-0.78); CL30 (BART TFcycU 0 of 6 admitted) | "Pass the one-step test" fails for several decoder-objective editors trained from the identity. The conclusion (p. 8) and p. 8 Sec. 7 add "that learned the step"; the abstract does not. |
| 3 | A6 | Closed-form step on the token "kept every one-way chain we ran over ten cycles, and fails below rank N−1" (reworded) | 1 | SCOPE | SCOPE | CL60 (16/16 at 10N, decided as expected); CL31 CLthirtyoneSlotBelowMax 0.29; Table 28 p. 91 | 10N part fixed. "Fails" is defined on p. 3 as R2N <= 20%, but T5Gemma month at N−3 reaches 0.29 decoded (0.53 vote readout). Below N−1 it does not compose; it does not always fail. Minor. |
| 4 | A8 | "learned state writes compose only in part, and many lose alternating or longer chains" | 1 | SCOPE | SUPPORTED | CL53 (33/167), CL59 (19/63), CL60 (10/10 C3-U4 by 10N) | Now matches. |
| 5 | A9 | Readout vs decoded output "flags the editors trained from the identity on the decoder objective alone" | 1 | SCOPE | SCOPE | CL9 (detects "the instruction writes" of such editors); CL29 CLtwentynineCVDTfiveMax 0.39 | Label-target and warm-start issues fixed. Residual: the CV at C1's learning rate (decoder objective, from zero) has D <= 0.39 on T5Gemma and is not flagged. It also learns no step, so this is harmless, but "flags the editors" is literal. Needs "that learned the step". Minor. |
| 6 | A10 | "We locked each round's predictions before decoding its confirmation chains (two re-analyses of earlier chains aside), over 16 rounds" | 1 | SCOPE | SUPPORTED | CLmetaRounds 16; App. A p. 14 (v12 re-analyses; v11 dev chains are dev, not confirmation) | The exception is now stated. |
| 7 | A11 | "...report every verdict, including the 22 decided tests that went against our expectations" (same sentence as A10) | 1 | SCOPE | SUPPORTED | CL38 CLthirtyeightAgainst 22 of 195 decided; Table 4 | "Decided tests" now qualifies the 22. The v11 DR entries are exploratory and not counted (Table 4 caption). |
| 8 | I8 | Composes from N−1, "fails one rank below in all 16 model–domain combinations, decoded or replayed in latent space without the decoder (Figure 3)"; 10N "(locked)" | 1-2 | SCOPE | STATUS | CL76 (descriptive, round 21, existing caches) CLseventysixCombos 16; CL31 (slot r* = N−1 descriptive); DO1b locks N−3, not N−2 | The count is fixed (16 distinct). The rank-threshold and latent-replay claim is descriptive and post hoc, but carries no label. The only label in the sentence, "(locked)", belongs to the 10N clause. App. D.10 p. 90 still says "all 18 combinations ... both compose in 16", so the same "16" means distinct combinations in the main text and cells excluding Gemma 3 in the appendix. |
| 9 | I10 | State writes "compose only in part: 33 of the 167 ... (locked; mixed, against our expectation), and of the 63 ... only 19 still do at four (locked)" | 2 | SCOPE | SUPPORTED | CL53 (partial, mixed, against expectation); CL59 (decided, no expectation); CL57 | Numbers and status now match. |
| 10 | I11 | "flags every editor that we trained from the identity on the decoder objective alone" | 2 | UNSUPPORTED | SCOPE | CL9; CL29 (CV at C1 setting, D <= 0.39 on T5Gemma) | Label-target editors are now excluded, so the claim is no longer contradicted. Same residual as A5/A9: needs "that learned the step". Minor. |
| 11 | I14 | "Each of 16 rounds committed ... to the repository before decoding any of its confirmation chains (two re-analyses of earlier chains aside; Appendix A)" | 2 | SCOPE | SUPPORTED | App. A pp. 12-15 | "Tag" replaced by "repository"; the re-analyses are named. |
| 12 | S2-13 | "...on freshly generated worlds (the last seven rounds reused earlier rounds' worlds for their rank, fit-versus-apply, warm-start, unrolling, long-chain, write-location and projection tests)" | 3 | UNSUPPORTED | SCOPE | App. A pp. 14-15 (v10-v16) | Seven is now right. The list still omits the decoder-only units of v15 and v16, which "used the ninth round's confirmation worlds" (App. A p. 15). |
| 13 | S2-14 | Appendix lists "the 24 conditions removed or demoted before or at their lock" | 3 | UNSUPPORTED | SUPPORTED | CL37 CLthirtysevenDemotedAll 24; Table 4 demoted 24; predictions_all 24 "demoted" | Matches. |
| 14 | S2-16 | "Results that were not locked are labelled exploratory or descriptive; Table 9 lists every claim with its status." (unchanged) | 3 | SCOPE | SCOPE | CL76 (descriptive), CL75 (simulation) | Most R7 instances are now labelled. Still unlabelled: the latent replay and N−2 threshold (p. 2, p. 5, Fig. 3 caption) and the 8-of-14 simulation (p. 5). |
| 15 | S3-5 | C1 writes "(median cosine 0.986 ...) ... (median cosine 0.003; locked), below the 0.014–0.025 of random directions (exploratory)" | 3 | STATUS | SUPPORTED | CL2 CLtwoWriteCosSource 0.986, CLtwoWriteCosCanon 0.003 (v2 M1/M2 locked); CL26 null 0.0136-0.0250 (exploratory) | Status now right. |
| 16 | S3-8 | "(an interpretation; the measurements above are locked)" | 3 | STATUS | STATUS | CL2 (locked); CL26 (exploratory) | Reversed overcorrection: the paragraph above includes "0.014–0.025 of random directions (exploratory)". Write "the measurements above are locked except the random-direction null". Minor. |
| 17 | S3-9 | LoReFT, full-rank, MLP and a single vector "all write instructions (Table 13 in Appendix D; at C1's own learning rate the vector does not learn the step on T5Gemma)" | 3 | SCOPE | SCOPE | CL29 (CV-best H-const-instr 4/4; CV at C1 setting: BART mixed, minus direction only; T5Gemma H-const-weak) | T5Gemma exception added. The BART half is still missing: at C1's rate the vector learns only the minus step (4 mixed verdicts). Minor. |
| 18 | S3-12 | Closure/inversion "are met without writing the state, and no one-way chain composes at any weight we tried (locked); under inversion, alternating chains often hold ..." | 4 | SCOPE | SUPPORTED | CL30 (H-target-needed 10/10; TFinv alternating 0.36-0.98 BART, 0.94-1.00 T5Gemma); CL42 | Both R7 points addressed. |
| 19 | S3-14 | Norm penalty, input noise, several templates "leave R2≤ 0.02 (descriptive; with several templates C1 also misses the first step on BART-base)" | 4 | STATUS | SUPPORTED | CL69 CLsixtynineRtwoMax 0.0125 (printed 0.02, rounded up for a bound, correct); CL64 (descriptive; v6 M2 verdict neither, BART R1 0.65-0.78) | Labels and exception added. |
| 20 | S3-19 | "Every locked test held in 5 of the 7 combinations; decoded anyway, 3 of the 6 conditions ... fail ..., so every condition holds in only 3." | 4 | SCOPE | SUPPORTED | CL74 (AllReplicate 5/7, RemovedN 6, RemovedFail 3, AllCondHold 3); predictions_all v15/v16 demoted entries | Checked against the six demoted entries: Gemma 3 wd DO2a passes (0.988), DO5 fails (0.875); Gemma 3 mo DO1a passes, DO5 fails; Mistral wd DO2a fails (0.887); Mistral mo DO5 passes (median 1.000). |
| 21 | S3-20 | From RRR-16 "without the state target each loses every chain its objective does not constrain, and with it not every chain (locked; 10 of the 20 ...)" | 4 | SCOPE | SCOPE | CL51 (WS-C1 on T5Gemma weekday keeps the plus path, CLfiftyoneCOneTfivePlusLo 0.83 to 1.00; WSD C1 mixed, against expectation); CL47; CL58 (10/20) | The old point (WS-C3U4) is now covered by "not every chain". New wording is contradicted by WS-C1 on T5Gemma weekday: C1's objective constrains no chain, yet it keeps the plus path. The cited Appendices D.4/D.5 omit D.3 (the twelfth-round WS). |
| 22 | T1-10 | Table 1: latent prediction 0.922 [0.919, 0.926] (38,880) / 0.959 [0.956, 0.962] (32,160), decided | 4 | STATUS | SUPPORTED | CL8 CLeightAgreeBart 0.922, CLeightAgreeTfive 0.959 (v5 L1 locked, decided H-latent as expected); CLtwentysevenVfive*Records 38,880 / 32,160 | Now the locked L1 statistic. No macro holds the BART interval [0.919, 0.926]; the T5Gemma interval equals the re-pooled one (CLeightLatentTfiveLo/Hi), plausibly because both values are 0.959. |
| 23 | T3-cap | Table 2 caption: "✓ if all held, else the failed ones. Removed: conditions that the latent pre-check removed before the lock, ✗ if they fail when decoded (DO2a ...)" | 5 | SCOPE | SUPPORTED | predictions_all v15 DO / v16 DO-M demoted entries; CL74 | Every removed condition is now listed; crosses match the decoded outcomes. |
| 24 | T3-2 | Gemma 3 wd: 0.00 / 1.00 / 1/3 / 0.88/0.61 / ✓ / DO2a, DO5✗ | 5 | SCOPE | SUPPORTED | v15 DO/gemma3_12b/weekday DO2 alt (decoded 0.988), DO5 (0.875) | Matches. |
| 25 | T3-3 | Gemma 3 mo: 0.03 / 1.00 / 0/3 / 0.90/0.47 / DO3 / DO1a, DO5✗ | 5 | SCOPE | SUPPORTED | CL68 (DO3 against expectation); v15 DO1a (decoded 1.000), DO5 (0.000) | Matches. |
| 26 | T3-4 | Mistral wd: 0.07 / 1.00 / 3/3 / 0.99/0.67 / ✓ / DO2a✗ | 5 | SCOPE | SUPPORTED | v16 DO-M/mistral_small/weekday DO2 alt (decoded 0.887 < 0.90) | Matches. |
| 27 | S4-4 | "cosines up to 0.45 on the encoder–decoder models and 0.80 on the decoder-only ones; descriptive" | 5 | SCOPE | SUPPORTED | CL56 CLfiftysixCosMax 0.448, CLfiftysixCosMaxDec 0.796 | Both bounds rounded up, correct for "up to". |
| 28 | S4-5 | "s1 is the smallest in all 13 cells ... (6 of them in a locked test, the others exploratory), though not on Gemma 3 month" | 5 | STATUS | SUPPORTED | CL7 (6 locked, 7 exploratory; v4 V0 failed on its a1 condition, not on s1); CL68 | Status given. V0's failure concerns another condition. |
| 29 | S4-9 | "Fitted on the slot alone, the operators compose at rank N−1 and fail one rank below in all 16 ..., and they fail there also when replayed in latent space ... (Figure 3), so the threshold belongs to the operators on these codes." | 5 | SCOPE | STATUS | CL76 (descriptive, round 21, existing caches; Gemma 3 latent 0.84-0.95 at N−1); CL31 (slot r* descriptive) | Count fixed. The sentence carries no status, although the whole claim, including its inference, rests on descriptive post-hoc replay. |
| 30 | S4-13 | "On these codes no direction of S is weak enough to leave unmoved." | – | SCOPE | DELETED | CL77 | Removed. The replacement text is rows 59-61 of set 2. |
| 31 | S4-23 | "Failing on the minus path goes with turning some harmonic plane with the wrong gain or angle ... (ρ = −0.60 and −0.61 over 61 editors; descriptive)" | 6 | SCOPE | SUPPORTED | CL70 CLseventyGainRho −0.60, CLseventyAngleRho −0.61, N 61 | Now an association, not a property of every editor. |
| 32 | F2-1 | Fig. 2: "Where the first step writes, and whether chains compose"; "Only the editors that write inside the span compose." | 5 | SCOPE | SUPPORTED | CL45, CL66, CL67, CL73 | No longer causal. "Only" is a necessary condition and holds for the editors in the figure. |
| 33 | F3-1 | Fig. 3: "The rank threshold is already there without the decoder." ... "Every combination fails at N−2 under both, and composes at N−1 when decoded" (unchanged) | 6 | STATUS | STATUS | CL76 (descriptive, post hoc); Table 28 | Values match Table 28; the scope conflict is gone (16 in the text). Still no "descriptive" in the caption. |
| 34 | S5-2 | D separation "also at 9B–9B and for every later editor trained from the identity on the decoder objective alone" | 6 | UNSUPPORTED | SCOPE | CL18 (DsepCells 24); CL9; CL29 (CV at C1 setting, D <= 0.39 on T5Gemma) | Label-target and warm-start cases are now stated as exceptions (next sentence). Residual: the sentence says every such editor "had D ≥ 0.5", but the CV at C1's rate (no step learned) did not. Minor. |
| 35 | S5-3 | "92 of the 157 ... and ... 250 of the 349 passing units ... do not compose (both descriptive; Table 31)" | 6 | STATUS | SUPPORTED | CL36 (descriptive), CL55 (descriptive) | Labelled. |
| 36 | S5-5 | "0.922 ... and 0.959 ..., against 0.583 and 0.639 ... (locked; over all later cells 0.931 and 0.959 against 0.630 and 0.641, descriptive; Figure 15)" | 6 | STATUS | SCOPE | CL8 CLeightAgree* (L1 locked), CLeightLatent*Val / CLeightNaive*Val ("pooled over all non-CE L cells"); App. G p. 108 | Status fixed. "All later cells" misdescribes the second population, which is the fifth round's 288 / 207 closed-form and state-supervised cells, fixed in the tenth round (p. 108). They are not later cells. |
| 37 | S5-10 | "Only the slot-only operator at rank N−1 held nearly everywhere: all 16 ... to 10N, and 7 of its 8 ... to 4N (the eighth ends at 0.89)" | 7 | UNSUPPORTED | SUPPORTED | CL60 (16/16), CL59 (SRRRHold 7 of 8, SRRRMin 0.894) | Self-contradiction removed. |
| 38 | S5-11 | "The step-1 disagreement cheaply rejects editors trained on the decoder objective alone" | 7 | SCOPE | SCOPE | CL47, CL51 (every warm-started editor has D = 0.00; WS-C1 is trained on the decoder objective alone) | Label-target writers are excluded now. But C1 started from a state write is trained on the decoder objective alone and passes D, as the page says one column earlier ("C1 started from a state write passes it", p. 6). The recommendation needs "from the identity" (the p. 3 convention "start from the identity unless stated" is easy to miss in a recommendation). |
| 39 | F5-1 | Fig. 5: "Only the slot-only operator at rank N−1 stays near one (one of its alternating units ends at 0.89)" | 7 | SCOPE | SUPPORTED | CL59, CL60 | Fixed. |
| 40 | S7-2 | "the freeze test holds as locked on both backbones, although on T5Gemma the condition removed before the lock ... does not (R2N = 0.31)" | 8 | STATUS | SUPPORTED | CL17; predictions_all v8 N4/t5 demoted; CLseventeenFoneTfive 0.31 | Status now right. |
| 41 | S7-3 | "On T5Gemma 9B–9B five of six locked tests hold, the lower side of the rank threshold failing on month ... (exploratory, Table 33)" | 8 | STATUS | SUPPORTED | CL18 (G1, G3-G6 hold, G2 fails) | Fixed. |
| 42 | S7-5 | "that signal produced instruction writes in every form that learned the step" | 8 | SCOPE | SUPPORTED | CL21, CL29, CL66, CL74 | Qualifier added. |
| 43 | S7-6 | "Two remedies helped here, for learned editors only in part: ..." | 8 | SCOPE | SUPPORTED | CL48, CL53, CL60, CL73 | Hedged as asked. |
| 44 | S7-9 | "With two attributes in one sentence, state writes applied in turn still decode correctly, though a frozen reader ... misreads the weekday for several of them (Appendix D.3)" | 8 | SCOPE | SCOPE | CL50 (CONS2: BART C3-U4 both moved down mixed, 0.44 to 0.98; others >= 0.85); CL40 | The reader caveat is added. "Still decode correctly" omits the mixed BART C3-U4 cell. Minor. |
| 45 | S7-12 | "The main trained-editor results rest on seven or eight seeds in 3 combinations" | 8 | SCOPE | SUPPORTED | CL24 CLtwentyfourCells 3; Table 1 T5Gemma n 320 (2 seeds) + 5 further | Fixed. |
| 46 | C2 | "Trained from the identity with the decoder objective alone, editors of every form, write location and constraint we tested that learned the step write an instruction ..." | 8 | SCOPE | SUPPORTED | CL21, CL29, CL30, CL66, CL74 | Fixed. |
| 47 | C5 | "Among editors trained from the identity, only those given targets that encode the next state composed" | 8 | SCOPE | SUPPORTED | CL47, CL51, CL39, CL30, CL46 | Fixed. |
| 48 | X3 | AI disclosure: "...committed before its confirmation data were decoded (two re-analyses of earlier chains aside; Appendix A)" | 9 | SCOPE | SUPPORTED | App. A p. 14 | Now points to where the re-analyses are described. The v11 dev chains are dev data. |

### Set 2: changed or added sentences, by section

"= R7 X" marks a sentence that is also set-1 row X (same verdict, reason in the set-1 table).

**Abstract (p. 1)**

| # | sentence (shortened) | verdict | ledger | reason |
|---|---|---|---|---|
| Ab1 | = R7 A4: chains "break as soon as they run past the steps they were trained on" | SUPPORTED | CL3, CL39, CL30 | see A4 |
| Ab2 | = R7 A5: "This holds for every editor form ... we trained from the identity." | SCOPE | CL29, CL64, CL30 | see A5 |
| Ab3 | = R7 A6: "kept every one-way chain we ran over ten cycles, and fails below rank N−1" | SCOPE | CL60; CL31 (0.29 at N−3) | see A6 |
| Ab4 | = R7 A8: "learned state writes compose only in part ..." | SUPPORTED | CL53, CL59, CL60 | see A8 |
| Ab5 | = R7 A9: "flags the editors trained from the identity on the decoder objective alone" | SCOPE | CL9, CL29 | see A9 |
| Ab6 | = R7 A10/A11: "We locked each round's predictions ... (two re-analyses ... aside), over 16 rounds, and report every verdict, including the 22 decided tests ..." | SUPPORTED | CLmetaRounds 16; CL38 22 | see A10/A11 |

**1 Introduction (pp. 1-2)**

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| In1 | "As in such a pipeline, each edit is applied to the latent that the previous edit produced, never to a re-encoding; we decode after every step only to score the chain." | SUPPORTED | Sec. 2 Metrics; Table 12 (re-encoding only as a reference) | Matches the method. |
| In2 | "No editor form, write location, training horizon, algebraic constraint or probe label that we tried changes this when training starts from the identity, and neither do four decoder-only models." | SCOPE | CL29 (CV at C1 setting learns no step on T5Gemma, minus only on BART) | Same residual as A5: one form at C1's own setting writes nothing. Needs "that learned the step". Minor. |
| In3 | = R7 I8: "... fails one rank below in all 16 model–domain combinations, decoded or replayed in latent space ... (locked)" | STATUS | CL76, CL31 | see I8 |
| In4 | = R7 I10: "33 of the 167 ... (locked; mixed, against our expectation), and of the 63 ... only 19 ..." | SUPPORTED | CL53, CL59, CL57 | see I10 |
| In5 | = R7 I11: "flags every editor that we trained from the identity on the decoder objective alone" | SCOPE | CL9, CL29 | see I11 |
| In6 | "Neither certifies composition: editors trained against a probe of the slot write instructions that pass the step-one check, and decoded chains of two cycles miss failures that come later, more often on alternating paths (Figure 5)." | SUPPORTED | CL39 (flagged 2 of 18); CL53 (36/199 one-way), CL59 (50/79 alternating) | Matches. |
| In7 | = R7 I14: "Each of 16 rounds committed ... to the repository ... (two re-analyses of earlier chains aside; Appendix A)" | SUPPORTED | App. A | see I14 |

**2 Setting and protocol (pp. 2-3)**

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| S2a | "compass, season and egoside (front, right, back, left; N = 4)" | SUPPORTED | App. H | Definition. |
| S2b | "The base operator of a combination is RRR-16 (RRR-32 on T5Gemma hour), the reference for warm starts and long chains." | SUPPORTED | App. G p. 104; CL60 (G14-0 retest with RRR-32) | Matches. |
| S2c | "A chain applies k operations ..., each to the latent the previous one produced." | SUPPORTED | Sec. 2; App. G | Definition. |
| S2d | = R7 S2-13: "...on freshly generated worlds (the last seven rounds reused ... rank, fit-versus-apply, warm-start, unrolling, long-chain, write-location and projection tests)" | SCOPE | App. A pp. 14-15 | see S2-13 |
| S2d′ | Same sentence, added clause: "(from the tenth round on as a tagged commit)" | UNSUPPORTED | none: App. A p. 12 says "The commit that adds it is the lock of the round"; Table 3 and claims.yaml list commits only | No source in the paper or ledger for tags. Add the tag names to Table 3 or drop the clause. |
| S2e | "Two re-analyses in the twelfth round used chains decoded earlier (Appendix A)." | SUPPORTED | App. A p. 14 (v12) | Matches. |
| S2f | = R7 S2-14: "the 24 conditions removed or demoted" | SUPPORTED | CL37 CLthirtysevenDemotedAll 24 | see S2-14 |

**3 Decoder-trained edits write instructions (pp. 3-5)**

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| S3a | "RRR-16 ... composes for 2N steps (1.00 and 1.00), and so does the base operator in each of the ten single-template combinations tested." | SUPPORTED | CL1 CLoneRRRRtwoN*Val 1.00; CLoneVfiveBaseMin 1.00 over 10 | Matches. |
| S3b | = R7 S3-5 (0.986; 0.003 locked; 0.014–0.025 exploratory) | SUPPORTED | CL2, CL26 | see S3-5 |
| S3c | = R7 S3-8: "(an interpretation; the measurements above are locked)" | STATUS | CL2, CL26 | see S3-8 |
| S3d | = R7 S3-9: "... at C1's own learning rate the vector does not learn the step on T5Gemma" | SCOPE | CL29 | see S3-9 |
| S3e | = R7 S3-12: closure/inversion "met without writing the state ... (locked); under inversion, alternating chains often hold ..." | SUPPORTED | CL30, CL42 | see S3-12 |
| S3f | = R7 S3-14: "R2≤ 0.02 (descriptive; with several templates C1 also misses the first step on BART-base)" | SUPPORTED | CL69, CL64 | see S3-14 |
| S3g | = R7 F2-1: Fig. 2 title and "Only the editors that write inside the span compose." | SUPPORTED | CL45, CL66, CL67, CL73 | see F2-1 |
| S3h | Decoder-only: "writes an instruction in all 7 ... (R2N = 0.00, seed-median D 0.84–1.00), the readout agrees with decoding (0.88–0.99 against 0.47–0.67 naive), and the state-supervised slot editor composes in 13 of its 21 seeds, but on Gemma 3 in 1 of 3 on weekday and 0 on month (Table 2)" | SUPPORTED | CL74 (AllCOneRtwoNMax 0.00; AllCOneDLo 0.8375 / Hi 1.00; AllAgree 0.880-0.992; AllNaive 0.475-0.670; AllCthreeCompose 13/21; G3 1, 0 of 3) | All match Table 2. Ranges are not bounds, so the ordinary rounding of 0.8375 to 0.84 is acceptable. |
| S3i | = R7 S3-19: "Every locked test held in 5 of the 7 ...; ... 3 of the 6 ... fail ...; ... only 3" | SUPPORTED | CL74 | see S3-19 |
| S3j | "The locked failures are the order of the plane spectrum on Gemma 3 month and the freeze signature on Mistral month (against our expectation; Appendix D.7)." | SUPPORTED | CL68 (DO3 against expectation); CL74 (DO-M month against expectation) | Content right. Cross-reference: the Gemma 3 month failure is reported in D.6 (p. 83), not D.7. |
| S3k | = R7 S3-20: "without the state target each loses every chain its objective does not constrain ..." | SCOPE | CL51, CL47, CL58 | see S3-20 |
| S3l | Table 1 caption: "decided (one of the round's locked hypotheses won; Table 7)" | SUPPORTED | predictions_all outcome "decided" | Definition matches. |

**4 What composes, and why rank N−1 (pp. 4-6)**

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| S4a | "The closed-form operator fitted on the slot alone holds at rank N−1 in all 16 of its one-way units over 4N steps and still at 10N (locked, as expected), where the operator fitted on all tokens fails in 4 of 8 combinations and every C3-U4 unit of Table 1 fails (descriptive; Figure 5)." | SUPPORTED | CL53 (SRRRHold 16/16), CL60 (H-exact-holds as expected; BaseFail 4/8, CThreeFail 10/10 descriptive) | Matches. |
| S4b | = R7 S4-4 (cosines 0.45 / 0.80; descriptive) | SUPPORTED | CL56 | see S4-4 |
| S4c | = R7 S4-5 (s1 smallest in all 13; 6 locked) | SUPPORTED | CL7 | see S4-5 |
| S4d | "let Ω be the linear map on S that sends c̃(x) to c̃(x+1); it exists whenever the N codes are in general position, and it advances harmonic plane k by the angle 2πk/N" | SUPPORTED | App. C | Correct: in general position the only linear relation Σ c̃ = 0 is shift-invariant. Note: App. C's Proposition 1 (p. 55) still says "N−1 when every harmonic is present", while the main text says "for N codes in general position". These are not the same wording; align them. |
| S4e | Prop. 1: "rank ∆ ≥ dim S, which is N−1 for N codes in general position" | SUPPORTED | App. C p. 55 | Correct (see S4d note). |
| S4f | "a vector of S that Ω fixes equals its own average over the cycle, which is zero, so Ω−I maps S onto itself" | SUPPORTED | App. C | Correct (Σ_t Ω^t = 0 on S). |
| S4g | "One map serves all worlds when their offsets lie outside S (Proposition 2)." | SCOPE | App. C Prop. 2 ("offsets µw whose differences are orthogonal to S"); CL71 | One shared exact map needs ∆(µw − µw′) = 0, that is, offset differences orthogonal to S (the hypothesis of Prop. 2). "Lie outside S" is weaker: a vector outside S can still have a component in S, and in-span offsets break one-way chains (CL71, D.10). |
| S4h | "So an exact step must move every harmonic plane. N−1 is also the dimension of the affine span ... and of the cyclic group's regular representation without its trivial part: the bound is elementary ..." | SUPPORTED | App. C | Correct. |
| S4i | = R7 S4-9 ("... fail there also when replayed in latent space ..., so the threshold belongs to the operators on these codes") | STATUS | CL76 | see S4-9 |
| S4j | "Short of rank, a least-squares fit on the slot keeps the planes in order of their one-step change per dimension (Proposition 2); at rank N−2 it keeps one line of the plane that changes least, ... (Remark 2, Appendix C), at a cost that grows with that plane's share of the code." | SUPPORTED | Prop. 2(a),(c); Remark 2 | Correct for the least-squares fit (λ → 0). Not counted as an issue, but note: the real fits use λ > 0 chosen per rank, which by App. G p. 104 "favours planes of large amplitude, usually the fundamental", and the main text does not say this. A Nyquist plane that changes least is dropped whole (Remark 2), not cut. |
| S4k | "With amplitudes decaying as 1/k that plane is a high harmonic, and a simulation of non-ideal codes composes below N−1 in 8 of 14 combinations." | SUPPORTED | CL75 CLseventyfiveBelow 8 / Cells 14; CL77 FundLeastInvK 0 | Matches. The simulation has no status label (see S2-16). |
| S4l | "The measured amplitudes decay far more slowly (... α from 0.04 to 0.60), which makes the fundamental the plane that changes least in 14 of the 14 combinations (0 under 1/k) and the largest in 13; with them the simulation puts the threshold at N−1 in 12, all but Gemma 3 ... (descriptive, ...)" | SCOPE | CL77 (AlphaLo 0.037, AlphaHi 0.600, FundLeast 14, FundLargest 13, MeasMatch 12); Table 27 p. 90; App. D.6 p. 83 | Numbers right, but three problems. (1) The "14 combinations" are not the 16 of the sentences before: Table 27 has no Qwen3 and uses Mistral prompts without control tokens (†). (2) "Changes least in 14 of 14" includes Gemma 3 month, where the locked DO3 test found the Nyquist plane changing less (s6 = 308 < s1 = 330, p. 83; this page says s1 is "not" smallest there). The per-dimension measure here and the per-plane s_k of DO3 are not distinguished. (3) The real fits are ridge (App. G p. 104). |
| S4m | "Fitted on all tokens at rank N−1, ... they give up the fundamental first, as Proposition 2 predicts ... (locked, all 5 combinations judged)." | SUPPORTED | CL32 (RK_fund 5 of 5 confirmed) | Matches. App. G notes the ridge bias works against this test, so a pass is conservative. |
| S4n | "Freezing the fundamental breaks one-way chains at large displacements ..., as Proposition 3 predicts when the fundamental carries most of the readout's distance, as the locked weights give it near half a turn; this held in all 8 locked cells of its first test" | SUPPORTED | CL5 CLfiveVoneN 8 | Count matches. The "near half a turn" weight statement has no ledger number (not checked). |
| S4o | = R7 S4-23 (ρ −0.60, −0.61 over 61; descriptive) | SUPPORTED | CL70 | see S4-23 |

**5 Checking composability (pp. 6-7)**

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| S5a | Heading: "One decoded step flags decoder-trained instruction writes." | SUPPORTED | CL9 | Matches CL9's own wording. |
| S5b | = R7 S5-2 ("... for every later editor trained from the identity on the decoder objective alone") | SCOPE | CL9, CL29 | see S5-2 |
| S5c | "D misses other failing editors: it flags the instruction writes of editors trained against a probe of the slot in only 2 of 18 cells, and C1 started from a state write passes it although its chains break." | SCOPE | CL39 (Flagged 2 / Cells 18); CL47; CL51 (WS-C1 T5Gemma weekday plus path 0.83-1.00) | 2/18 is right. "Its chains break" is too broad: started from a state write, C1 on T5Gemma weekday keeps the plus path (WSD mixed, against expectation). Minor. |
| S5d | = R7 S5-3 (92/157, 250/349, both descriptive) | SUPPORTED | CL36, CL55 | see S5-3 |
| S5e | = R7 S5-5 ("... over all later cells 0.931 and 0.959 ...") | SCOPE | CL8, App. G p. 108 | see S5-5 |
| S5f | "... it does in 0.89–0.96 of the worlds, its errors being mostly over-estimates (a locked estimate without a directional prediction; Table 35)" | SUPPORTED | CL34 (descriptive, "locked estimate"; PrecLo 0.890, PrecHi 0.965) | Status wording matches the ledger. |
| S5g | = R7 S5-10 ("held nearly everywhere ... (the eighth ends at 0.89)") | SUPPORTED | CL59, CL60 | see S5-10 |
| S5h | = R7 F5-1 (Fig. 5 caption) | SUPPORTED | CL59, CL60 | see F5-1 |
| S5i | = R7 S5-11 ("cheaply rejects editors trained on the decoder objective alone") | SCOPE | CL47, CL51 | see S5-11 |

**6 Related work (pp. 7-8)**: literature statements, checked only for presence in the reference list and plausibility. The ledger has no entries for them.

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| RW1 | "... sequential weight edits interfere with one another (Gupta et al., 2024; Fang et al., 2025), and an edited fact should carry over to its consequences (Cohen et al., 2024); we apply one activation edit to its own output." | SUPPORTED | references p. 9 | Citations present and apt. |
| RW2 | "An instruction write resembles the illusion of subspace patching ... (Makelov et al., 2024)." | SUPPORTED | references p. 10 | Analogy, cited. |
| RW3 | "Equivariant and homomorphic representation learning asks ... (Higgins; Keurti); ours are fixed by a frozen model, and we ask which edits act on them as the cyclic group does." | SUPPORTED | references p. 10 | OK. |
| RW4 | "The closed-form step is a one-step linear model fitted on successive states, as in dynamic mode decomposition (Schmid, 2010), which with the mean subtracted reduces to the discrete Fourier transform (Chen et al., 2012), whose modes on a cycle of N states are our harmonic planes." | SUPPORTED | references pp. 9-10 | Chen, Tu and Rowley (2012) show mean-subtracted DMD equals the temporal DFT. |
| RW5 | "Koopman methods ... (Lusch et al., 2018), and one-step models are known to drift when iterated (Venkatraman et al., 2015); we ask where ... an edit must write to be iterated at all." | SUPPORTED | references pp. 10-11 | OK. |

**7 Scope and limits (pp. 7-8)**

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| S7a | = R7 S7-2 (freeze test as locked; T5Gemma removed condition 0.31) | SUPPORTED | CL17 | see S7-2 |
| S7b | = R7 S7-3 (9B–9B five of six) | SUPPORTED | CL18 | see S7-3 |
| S7c | "alternating chains drift further off ... (confirmed), but the first-order account of that drift, under which one-way errors cancel over each cycle while alternating ones accumulate, failed its locked tests (Remark 1 in Appendix C; Appendix D)" | SUPPORTED | CL16 (A1 confirmed; A2, A3 failed) | Matches. |
| S7d | = R7 S7-5 ("every form that learned the step") | SUPPORTED | CL21, CL29 | see S7-5 |
| S7e | = R7 S7-6 ("Two remedies helped here, for learned editors only in part ..."; "Either way, the edit should be tested on chains as long as its use.") | SUPPORTED | CL48, CL53, CL60, CL73 | see S7-6 |
| S7f | = R7 S7-9 (two attributes "still decode correctly ...") | SCOPE | CL50 | see S7-9 |
| S7g | = R7 S7-12 ("seven or eight seeds in 3 combinations") | SUPPORTED | CL24 | see S7-12 |

**8 Conclusion (p. 8)**

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| C1 | = R7 C2 ("Trained from the identity ... that learned the step write an instruction ...") | SUPPORTED | CL21, CL29, CL66, CL74 | see C2 |
| C2 | "What composes is a write of the state: a closed-form step on the attribute's token, at rank N−1, the least an exact step can have, held on every one-way chain over ten cycles, whereas learned state writes held only in part, least on alternating chains and over longer horizons." | SUPPORTED | CL60 (16/16 at 10N), CL53, CL59 | Matches. |
| C3 | = R7 C5 ("Among editors trained from the identity, only those given targets that encode the next state composed") | SUPPORTED | CL47, CL51 | see C5 |

**AI disclosure (p. 9)**

| # | sentence | verdict | ledger | reason |
|---|---|---|---|---|
| X1 | = R7 X3 ("(two re-analyses of earlier chains aside; Appendix A)") | SUPPORTED | App. A p. 14 | see X3 |

**Appendices (changed sentences that state a number or claim)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| AA1 | App. A: "The work consists of 16 locked rounds, labelled v1–v16"; renamed headings "Locked protocol ...", "Locked rounds ...", "Timeline of the locked rounds" | 12-13 | SUPPORTED | CLmetaRounds 16; lock_commits v1-v16 | Terminology now matches the lock described on p. 12. |
| AC1 | Table 33 caption: "9B-9B is the locked unit; B-B and L-L are exploratory." | 101 | SUPPORTED | CL18 ("ladder exploratory") | Matches. |
| AC2 | Prop. 2(c): "(it keeps one line of the fundamental, which can be any line of it, and acts there as a projection of the rotation; Remark 2)" | 55 | SUPPORTED | App. C proof (iv) | Consistent with the proof (tied e1 eigenspace). |
| AC3 | "at ranks that cut a plane the proposition gives no frozen plane, and Remark 2 describes what happens instead" | 56 | SUPPORTED | App. C | OK. |
| AC4 | Remark 2: x_{t+1} = x_t cos θ1 − y0 sin θ1 converges "with ratio cos θ1, to −y0 cot(π/N)"; distance "up to a1/sin(π/N) ≈ a1N/π"; "a chain can fail at rank dim S−1 where it succeeds at dim S−2: the simulation of Appendix D.10 shows this with equal amplitudes at N = 12" | 56 | SUPPORTED | App. C; CL77 FlatBelow 5 | Algebra rechecked: fixed point −y0 sinθ/(1−cosθ) = −y0 cot(π/N); norm |y0|/sin(π/N). The D.10 cross-reference matches. |
| AC5 | Remark 1 assumptions: "... neglects terms of order ‖B±‖‖ε‖ and is the first-order part of this model, valid while t‖B±‖≪1; ... Under these assumptions the formulas below are exact." | ~58 | SUPPORTED | App. C | Wording of assumptions; no ledger number (left to the math reviewer). |
| AC6 | "Of the locked tests on held-out templates, the drift asymmetry was confirmed, while ..." | ~58 | SUPPORTED | CL16 | Matches. |
| AD1 | App. G implementation: "With λ > 0 it ranks plane k by e_k v_k/(v_k + λ) instead of e_k, ... which favours planes of large amplitude, usually the fundamental; the plane given up first can then differ from the one Proposition 2 names, a bias against the locked test of that ordering (Section 4)." | 104 | SUPPORTED | App. G; CL77 FundLargest 13 of 14; CL32 | Rechecked: the per-plane squared singular value of C^{1/2}B̂ is v_k²‖Ω_k−I‖²/(v_k+λ) = e_k v_k/(v_k+λ). |
| AG2 | Table 13 (moved to D.1) and caption: C1, CV-best, LoReFT-C1, TFcyc, TFinv; "one-way R2N = 0 in every row" | 59 | SUPPORTED | CL21 (LoReFTRtwoBartPooled 0.06), CL29 (BestROneMin 0.98, BestDMin 1.00), CL30 (RtwoNMax 0.00, ROneMin 0.97) | Matches. |
| AG3 | D.10: "The other 2 are the Gemma 3 combinations, where the simulation composes at no rank under any of the three spectra: with their large offsets inside the span it fails where the real fits compose ..." | 90 | SUPPORTED | CL77 MeasNoRank 2; CL75 offsets 0.26/0.44 | Matches. |
| AG4 | D.10: "... rank N−3 composes and N−2 does not, in 5 combinations. Remark 2 (Appendix C) accounts for this: at rank N−3 the fit drops the whole fundamental, ..., while at rank N−2 it keeps one line of it and pulls the chain off the code." | 90 | SCOPE | CL77 FlatBelow 5; Remark 2 | 5 is right. The R7 text said "we have not analysed this"; now a post-hoc attribution is stated as fact. It is not checked on the simulated chains (for example, their off-code distance at N−2 against N−3), and Remark 2 is proved for ideal codes while D.10 simulates non-ideal ones. Minor. |
| AG5 | D.10: "Under the measured spectra the fundamental is the plane that changes least in 14 of the 14 combinations, against 0 under 1/k, and the plane with the largest amplitude in 13, so the plane that a fit of rank N−2 cuts carries much of the code." | 90 | SCOPE | CL77 FundLeast 14, FundLargest 13; App. D.6 p. 83; App. G p. 104 | Same as S4l: Gemma 3 month is among the 14, but DO3 found s6 < s1 there. "The plane that a fit of rank N−2 cuts" assumes λ → 0, while App. G says the ridge fits favour keeping the fundamental. |
| AG6 | D.10: "As far as this simulation goes, that is why the real threshold sits at the bound of Proposition 1." | 90 | SUPPORTED | CL77 (descriptive, post hoc) | Hedged, and the paragraph states it is post hoc. |
| AG7 | "preregistered" renamed "locked" in D.11 (pp. 93-94: "Section 5 reports the locked comparison with six predictors ...", "the locked criterion ...", "no threshold in the locked grid ...", "removing only the locked rule ...", "keeps 0.968 of them, just below the locked bound") | 93-94 | SUPPORTED | App. A lock definition | Terminology only; the Section 5 cross-reference is now correct. |

## (c) Sentences still not SUPPORTED, ranked by how much they matter

1. **Rank threshold and latent replay carry no status, though Sec. 4's headline inference rests on them** (I8 / In3, S4-9 / S4i, F3-1; S2-16). Ledger: CL76 is "descriptive (round 21 B66; existing caches, CPU only)"; the N−2 failures are descriptive (DO1b locks N−3; CL31 "slot r* = N − 1 in 8 combinations descriptive").
   - p. 2: "and fails one rank below in all 16 model–domain combinations, decoded or replayed in latent space without the decoder (Figure 3); at rank N− 1 it held on every one-way chain over ten cycles (locked)."
   - p. 5: "Fitted on the slot alone, the operators compose at rank N− 1 and fail one rank below in all 16 model–domain combinations, and they fail there also when replayed in latent space without the decoder (Figure 3), so the threshold belongs to the operators on these codes."
   - p. 6 (Fig. 3): "The rank threshold is already there without the decoder."
   - These contradict p. 3: "Results that were not locked are labelled exploratory or descriptive". Also, App. D.10 (p. 90) still says "At rank N− 2 the latent chains fail in all 18 combinations ... and at rank N− 1 both compose in 16". There "16" means the cells without Gemma 3, while the main text's 16 counts distinct combinations including Gemma 3.

2. **Warm-start summary contradicted by a locked cell** (S3-20 / S3k). p. 4: "without the state target each loses every chain its objective does not constrain, and with it not every chain (locked; 10 of the 20 verdicts went against our expectation; Appendices D.4 and D.5)". C1's objective constrains no chain, yet started from RRR-16 on T5Gemma weekday it keeps the plus path. CL51 records this ("C1 on T5Gemma weekday keeps the plus path", 0.83–1.00, WSD mixed, against expectation). The twelfth-round warm starts (D.3) are not cited.

3. **Spectrum account: population and measure switch silently** (S4l, AG5). p. 5-6: "which makes the fundamental the plane that changes least in 14 of the 14 combinations (0 under 1/k) and the largest in 13; with them the simulation puts the threshold at N− 1 in 12, all but Gemma 3". p. 90: "so the plane that a fit of rank N− 2 cuts carries much of the code."
   - The 14 are Table 27's cells: no Qwen3, and Mistral prompts without control tokens (†). They are not the 16 of the sentence before.
   - Gemma 3 month is counted as "changes least" although the locked DO3 test found "the weakest plane was the Nyquist plane ( s6 = 308 ), not the fundamental ( s1 = 330 )" (p. 83). The text also says on p. 5 that s1 is smallest "though not on Gemma 3 month". The per-dimension and per-plane measures need to be named.
   - The account assumes the λ → 0 ordering, but App. G p. 104 says the real ridge fits favour keeping the fundamental.

4. **Recommendation omits the warm-start exception** (S5-11 / S5i). p. 7: "The step-1 disagreement cheaply rejects editors trained on the decoder objective alone, and a latent screen can rank candidates". p. 6 states the exception, "C1 started from a state write passes it although its chains break". CL47/CL51 give D = 0.00 for every warm-started editor. Add "from the identity" (the p. 3 convention "editors start from the identity unless stated" is easy to miss in a practical recommendation).

5. **Missing qualifier "that learned the step"** (A5 / Ab2, A9 / Ab5, I11 / In5, In2, S5-2 / S5b). The conclusion and Sec. 7 now carry the qualifier; these five sentences do not:
   - p. 1: "This holds for every editor form, write location, constraint and model we trained from the identity."
   - p. 1: "flags the editors trained from the identity on the decoder objective alone"
   - p. 2: "flags every editor that we trained from the identity on the decoder objective alone"
   - p. 1: "No editor form, write location, training horizon, algebraic constraint or probe label that we tried changes this when training starts from the identity"
   - p. 6: "also at 9B–9B and for every later editor trained from the identity on the decoder objective alone."
   - Counterexamples: the single vector at C1's learning rate does not pass step 1 on T5Gemma (R1 0.05, D ≤ 0.39, CL29 H-const-weak) and learns only the minus step on BART. C1 on several templates misses step 1 on BART (R1 0.65–0.78, CL64), and BART TFcycU admitted no seed (CL30).
   - These are harmless for D, since such editors fail the one-step test anyway, but the sentences are stated universally. A5 matters most because it is in the abstract.

6. **Protocol transparency** (S2-13 / S2d, S2d′). p. 3: "on freshly generated worlds (the last seven rounds reused earlier rounds’ worlds for their rank, fit-versus-apply, warm-start, unrolling, long-chain, write-location and projection tests)". This omits the decoder-only units of v15 and v16, which "used new seeds on the ninth round’s confirmation worlds" (App. A p. 15). Also p. 3: "(from the tenth round on as a tagged commit)". No source: App. A p. 12 defines the lock as "The commit that adds it", and Table 3 lists no tags (UNSUPPORTED).

7. **Warm-started C1's chains do not all break** (S5c). p. 6: "and C1 started from a state write passes it although its chains break." On T5Gemma weekday it keeps the plus path (CL51).

8. **Two attributes** (S7-9 / S7f). p. 8: "With two attributes in one sentence, state writes applied in turn still decode correctly". BART-base C3-U4 with both attributes moved down is mixed, 0.44–0.98 (CL50).

9. **Abstract's "fails" uses the defined term too broadly** (A6 / Ab3). p. 1: "and fails below rank N− 1 for N states". T5Gemma month at N−3 reaches 0.29 decoded and 0.53 by the vote readout (CLthirtyoneSlotBelowMax; Table 28 p. 91), above the p. 3 failure line of 20%. "Does not compose below N−1" would be exact.

10. **Re-pooled latent agreement population misnamed** (S5-5 / S5e). p. 6: "(locked; over all later cells 0.931 and 0.959 against 0.630 and 0.641, descriptive; Figure 15)". These are the fifth round's 288 / 207 closed-form and state-supervised cells, a population fixed in the tenth round (p. 108). They are not "later cells".

11. **Constant vector at C1's learning rate, BART half missing** (S3-9 / S3d). p. 3: "at C1’s own learning rate the vector does not learn the step on T5Gemma". On BART it learns only the minus step (CL29: BART mixed, minus direction only).

12. **Blanket "locked"** (S3-8 / S3c). p. 3: "(an interpretation; the measurements above are locked)". This comes directly after "below the 0.014–0.025 of random directions (exploratory)".

13. **Theory wording** (S4g, AG4).
    - p. 5: "One map serves all worlds when their offsets lie outside S (Proposition 2)." Proposition 2 assumes offset differences orthogonal to S, and in-span offsets break chains (CL71); "outside S" is weaker.
    - p. 90: "Remark 2 (Appendix C) accounts for this". This is a post-hoc attribution, not checked on the simulated chains; until R7 the text read "we have not analysed this".

Minor cross-reference notes (not counted as verdicts):
- p. 4 cites "Appendix D.7" for the Gemma 3 month DO3 failure, which is in D.6 (p. 83).
- App. C's Proposition 1 (p. 55) says "N− 1 when every harmonic is present", while the main text now says "for N codes in general position".

## 2026-12-10，R7c 复核（R7c，LEAD_ROUND25 B87）

冷启动子代理，只读 B86 的 PDF 与台账；复核 R7b 中非 SUPPORTED 的句子与本轮改过的句子。数学复核见 paper/REVIEW_R7c.md。

# R7c audit: re-check of the R7b rows and of the changed sentences

Basis: the current `paper.pdf` (110 pages) read through `text/page_NNN.txt` (page rendering is not available here), `claims.yaml`,
`numbers.tex`, `predictions_all.json`, `R7b_rows.md`, `changed_wordiff.txt`. Page numbers are those of the current PDF. Printed
appendix letters are used throughout. In the word diff the file `G_analyses.tex` prints as Appendix D (Supplementary analyses) and
`D_implementation.tex` prints as Appendix G (Implementation details).

One numerical check was run (sbatch, CPU, script `work/audit/remark2_check.py`, log `work/logs/r7c-79181.out`). It covers Remark 2 on
ideal codes with equal amplitudes, using the nearest-state readout on S and one-way plus chains of 2N steps:

| N | frozen fundamental: starts correct at every step | cut fundamental: (line, start) pairs correct | lines with every start correct |
|---|---|---|---|
| 4 | 0/4 | 0/720 | 0/180 |
| 6 | 0/6 | 360/1080 | 0/180 |
| 7 | 0/7 | 286/1260 | 0/180 |
| 8 | 0/8 | 360/1440 | 0/180 |
| 12 | 12/12 | 804/2160 | 0/180 |

This confirms the new wording of Remark 2 (p. 57): "with equal amplitudes and N = 12 the frozen chain is correct at every step and
the cut one is not ..., while for N ≤ 8 freezing the fundamental can cost more than cutting it". The ledger has no record of this check.

## (a) Counts

### Set 1: the 16 R7b set-1 rows (old = R7b verdict)

| old \ new | SUPPORTED | SCOPE | STATUS | UNSUPPORTED | deleted | total |
|---|---|---|---|---|---|---|
| SCOPE | 10 | 2 | 0 | 0 | 0 | 12 |
| STATUS | 3 | 1 | 0 | 0 | 0 | 4 |
| total | 13 | 3 | 0 | 0 | 0 | 16 |

No set-1 sentence was deleted. Some were reworded: rows 2, 3, 5, 8, 10, 12, 16, 17, 21, 29, 33, 34, 36, 38 and 44. Row 14 is
unchanged.

The 21 R7b set-2 rows include 14 repeats of set-1 sentences, which take the verdict of their set-1 row. The other 7 are:

| R7b row | R7b verdict | new verdict |
|---|---|---|
| In2 | SCOPE | SUPPORTED |
| S2d′ | UNSUPPORTED | deleted (the clause "(from the tenth round on as a tagged commit)" is gone) |
| S4g | SCOPE | SUPPORTED |
| S4l | SCOPE | split into two sentences: the first is SCOPE, the second SUPPORTED |
| S5c | SCOPE | SUPPORTED |
| AG4 | SCOPE | SUPPORTED |
| AG5 | SCOPE | SUPPORTED |

All 37 R7b rows: 30 rows are now SUPPORTED. Six rows are SCOPE: 10/In5, 29/S4i, 34/S5b and the first half of S4l. One row (S2d′)
is deleted.

### Set 2: changed or added sentences (judged items; a table's rows count as one item)

| section | items | SUPPORTED | SCOPE | STATUS | UNSUPPORTED |
|---|---|---|---|---|---|
| Abstract | 3 | 3 | 0 | 0 | 0 |
| 1 Introduction | 3 | 2 | 1 | 0 | 0 |
| 2 Setting and protocol | 1 | 1 | 0 | 0 | 0 |
| 3 Decoder-trained edits | 5 | 5 | 0 | 0 | 0 |
| 4 What composes (incl. Fig. 3) | 9 | 6 | 2 | 1 | 0 |
| 5 Checking composability (incl. Figs. 4, 5) | 6 | 4 | 2 | 0 | 0 |
| 7 Scope and limits | 3 | 3 | 0 | 0 | 0 |
| 8 Conclusion | 2 | 2 | 0 | 0 | 0 |
| Tables 1 and 2 (rows, captions) | 5 | 3 | 0 | 2 | 0 |
| **main text** | **37** | **29** | **5** | **3** | **0** |
| App. C (theory) | 8 | 8 | 0 | 0 | 0 |
| App. D (analyses, incl. Tables 12, 23, 32) | 12 | 12 | 0 | 0 | 0 |
| App. G (implementation) | 1 | 1 | 0 | 0 | 0 |
| **all of set 2** | **58** | **50** | **5** | **3** | **0** |

### Total over distinct sentences

Set 2 has 58 items. Row 14 adds 1 (unchanged, so not in set 2). The deleted R7b clause S2d′ adds 1. That gives 60 distinct items,
59 of them still printed:

| verdict | items |
|---|---|
| SUPPORTED | 51 |
| SCOPE | 5 |
| STATUS | 3 |
| UNSUPPORTED | 0 |
| deleted | 1 |

All 8 that are not SUPPORTED are minor. None is contradicted by the paper's own tables.

## (b) Tables

### Set 1 (R7b rows)

| # | R7b row(s) | sentence now (shortened, numbers kept) | page | old | new | ledger entry | reason (one line) |
|---|---|---|---|---|---|---|---|
| 1 | 2 (A5), Ab2 | "This holds for every editor form, write location, constraint and model that learned the step from the identity." (reworded) | 1 | SCOPE | SUPPORTED | CL21, CL29 (CV at C1 setting: minus step only on BART, R1 ≤ 0.39 on T5Gemma), CL30 (TFcycU BART 0/6 admitted), CL64, CL66, CL74 | "that learned the step" excludes the editors that wrote nothing. Every editor that learned the step has one-way R2N = 0.00 and D well above 0.5 (Tables 13–14: D ≥ 0.89 per unit where printed; CL64 D ≥ 0.85; CL74 seed-median D ≥ 0.83). |
| 2 | 3 (A6), Ab3 | "...kept every one-way chain we ran over ten cycles, and does not compose below rank N − 1" (reworded from "fails") | 1 | SCOPE | SUPPORTED | CL60 (16/16 at 10N, decided H-exact-holds); CL31 CLthirtyoneSlotBelowMax 0.29 (value 0.294); CL76 (Table 29: below N−1 decoded at most 0.29, latent at most 0.53) | Every value below N−1 is under 0.90, so "does not compose" holds. The "fails" (≤ 20%) issue is gone. |
| 3 | 5 (A9), Ab5 | "...flags the instruction writes of editors trained from the identity on the decoder objective alone" | 1 | SCOPE | SUPPORTED | CL9 (en: "detects the instruction writes of editors trained from the identity with the decoder objective alone"; confirmed) | The wording matches CL9. The claim is generic (no "every"), so the T5Gemma CV case of rows 5 and 13 does not falsify it. |
| 4 | 8 (I8), In3 | "...fails one rank below in all 16 model–domain combinations, decoded or replayed in latent space without the decoder (descriptive; Figure 3); at rank N − 1 it held on every one-way chain over ten cycles (locked)." | 1 | STATUS | SUPPORTED | CL76 (descriptive; CLseventysixCombos 16, NtwoLatentMax 0.17 ← 0.1625, NtwoDecodedMax 0.17 ← 0.169); CL60 (locked) | The label is now there. N−2 fails under both readouts and decoded (Table 29 max 0.17). D.10 (p. 91) now says "18 runs ... 16 model–domain combinations", so the count clash is gone. |
| 5 | 10 (I11), In5 | "...flags the instruction writes of every editor that we trained from the identity on the decoder objective alone" | 2 | SCOPE | SCOPE | CL9; CL29 CLtwentynineDefTfiveMax 0.39 (0.381), CLtwentynineCVDTfiveMax 0.39; Table 14 p. 59 | "Every" still covers the constant vector at C1's learning rate on T5Gemma. In some units it takes the step (R1 0.00–0.38, D 0.00–0.39), and those steps are instruction writes, but no unit reaches D ≥ 0.5. "That learn the step" would close it. Minor. |
| 6 | 12 (S2-13), S2d | "...on freshly generated worlds (the last seven rounds reused earlier rounds' worlds for their rank, fit-versus-apply, warm-start, unrolling, long-chain, write-location, projection and decoder-only tests)" | 3 | SCOPE | SUPPORTED | App. A pp. 14–15 (v10–v16 bullets); Table 3 p. 13 | "decoder-only" is added and matches the v15/v16 bullets ("the decoder-only units those of the ninth round"; "on the ninth round's confirmation worlds"). The tag clause (S2d′) is deleted. |
| 7 | 14 (S2-16) | "Results that were not locked are labelled exploratory or descriptive; Table 9 lists every claim with its status." (unchanged) | 3 | SCOPE | SUPPORTED | CL75, CL76, CL77 (now labelled on pp. 1, 5, 6) | The three R7b instances (latent replay p. 1 and p. 5, Fig. 3 caption, the 8-of-14 simulation) now carry "descriptive". The reverse mislabel in row 13 of set 2 (locked shown as descriptive) does not break this sentence. Separate problem: Table 9's sections column, see (c). |
| 8 | 16 (S3-8), S3c | "(an interpretation; the measurements above are locked, except the random-direction null)" | 3 | STATUS | SUPPORTED | CL2 (confirmed: 0.986, 0.003, 1.00, 160/160); CL26 (exploratory: 0.014–0.025) | The fix suggested by R7b, verbatim. |
| 9 | 17 (S3-9), S3d | "...(Table 13 in Appendix D; at C1's own learning rate the vector learns only the minus step on BART-base and no step on T5Gemma)" | 3 | SCOPE | SUPPORTED | CL29 DefPlusMax 0.20 (0.194), DefMinusMin 1.00, DefTfiveMax 0.39; App. D p. 59–60 | The BART half is added. Note: App. D says "little on T5Gemma (R1 at most 0.39)", while "no step" is shorthand that R7b already accepted (pooled R1 0.05). |
| 10 | 21 (S3-20), S3k | "...every objective keeps a readout-consistent first step; without the state target most of the chains break, and with it not every chain (locked; 10 of the 20 verdicts went against our expectation; Appendices D.4 and D.5)" | 4 | SCOPE | SUPPORTED | CL47 (DMax 0.00; C1, C1-U4, PC1 all 0.00; TFcyc one-way 1.00; TFinv alt T5 0.86–1.00); CL51 (WS-C1 T5 weekday plus 0.83–1.00, others ≤ 0.66); CL58 (10/20) | "Most of the chains break" holds: of the 30 path cells of the twelfth round without a state target, 25 break, plus WSP and WS-C1 in the thirteenth round. Table 19 (in D.4, p. 77) covers the twelfth-round warm starts, so the citation is adequate. |
| 11 | 29 (S4-9), S4i | "Fitted on the slot alone, the operators compose at rank N − 1 and fail one rank below in all 16 model–domain combinations; in latent space, without the decoder, they also fail below N − 1 in all of them and compose at N − 1 in all but Gemma 3 (descriptive; Figure 3), so the threshold belongs to the operators on these codes." | 5 | STATUS | SCOPE | CL76 (descriptive; NoneAgree 16 = "both readouts and decoding at least 0.90"; GthreeLo/Hi 0.84–0.95); Table 29 p. 92 | The status is fixed. The latent clause is right only for the nearest-code readout of Fig. 3. Under the paper's vote readout (Table 29), Gemma 3 composes at N−1 (0.95 weekday, 0.92 month) and T5Gemma month reaches 0.53 at N−3, which is not "fail" (≤ 20%). Name the readout. Minor. |
| 12 | 33 (F3-1) | Fig. 3: "The rank threshold is already there without the decoder (descriptive). ... Every combination fails at N − 2 under both, and composes at N − 1 when decoded; in latent space Gemma 3 stays below 90%" | 6 | STATUS | SUPPORTED | CL76; Table 29 (nearest readout: N−2 max 0.16, Gemma 3 at N−1 0.86 / 0.84) | "(descriptive)" is added. The caption names the nearest-code readout, so the values match. |
| 13 | 34 (S5-2), S5b | "...also at 9B–9B and for the instruction writes of every later editor trained from the identity on the decoder objective alone; a readout that uses no harmonic model, the nearest clean code, gives the same D in all 148 cells of the fifth round (descriptive; Table 32)." | 6 | SCOPE | SCOPE | CL9, CL18 (DsepCells 24); CL29 (CV T5Gemma D ≤ 0.39); CL78 (148, 66, 82, Differ 0) | The added CL78 clause is right. The "every later editor ... had D ≥ 0.5" residual is the same as row 5: the T5Gemma CV at C1's learning rate has instruction writes in some worlds and D ≤ 0.39. Minor. |
| 14 | 36 (S5-5), S5e | "...against 0.583 and 0.639 ... (locked; over all non-CE cells of the fifth round 0.931 and 0.959 against 0.630 and 0.641, descriptive; Figure 15)" | 6 | SCOPE | SUPPORTED | CL8 CLeightLatent*Val / CLeightNaive*Val (note: "pooled over all non-CE L cells"); App. G p. 109 (288 / 207 cells) | The population is now named correctly. Wording note: "non-CE" is undefined in the main text, and C3-U4 also trains with CE. App. G's "closed-form and state-supervised cells" is clearer. |
| 15 | 38 (S5-11), S5i | "The step-1 disagreement cheaply rejects the instruction writes of editors trained from the identity on the decoder objective alone, and a latent screen can rank candidates, but neither replaces decoded chains of that length." | 7 | SCOPE | SUPPORTED | CL9, CL47, CL51 | "From the identity" excludes WS-C1 (D = 0.00). The claim is generic. The CV units that D accepts (Table 33: 49 of 96 CV and CV-best units) learn little or no step and fail the one-step check anyway. |
| 16 | 44 (S7-9), S7f | "With two attributes in one sentence, state writes applied in turn mostly still decode correctly, though a frozen reader ... misreads the weekday for several of them (Appendix D.3)" | 8 | SCOPE | SUPPORTED | CL50 (StateMin 1.00; C3-U4 other ≥ 0.85; BART C3-U4 mixed 0.44–0.98) | "Mostly" covers the mixed BART C3-U4 cell. |

R7b set-2-only rows (the S2d′ clause is deleted; the others are judged in set 2 below):

| R7b row | old | new | where in set 2 |
|---|---|---|---|
| In2 | SCOPE | SUPPORTED | 1.1 |
| S2d′ | UNSUPPORTED | deleted | (clause removed from p. 3) |
| S4g | SCOPE | SUPPORTED | 4.4 |
| S4l | SCOPE | first sentence SCOPE, second SUPPORTED | 4.7, 4.8 |
| S5c | SCOPE | SUPPORTED | 5.2 |
| AG4 | SCOPE | SUPPORTED | D.5 |
| AG5 | SCOPE | SUPPORTED | D.6 |

### Set 2, by section

**Abstract (p. 1)**

| # | sentence (shortened) | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| A.1 | = set 1 #1 ("...that learned the step from the identity") | 1 | SUPPORTED | CL21, CL29, CL30, CL66, CL74 | see set 1 #1 |
| A.2 | = set 1 #2 ("...does not compose below rank N − 1") | 1 | SUPPORTED | CL60, CL31, CL76 | see set 1 #2 |
| A.3 | = set 1 #3 ("flags the instruction writes of editors...") | 1 | SUPPORTED | CL9 | see set 1 #3 |

**1 Introduction (pp. 1–2)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| 1.1 | "No editor form, write location, training horizon, algebraic constraint or probe label that we tried changes this for editors that learn the step from the identity, and neither do four decoder-only models." | 1 | SUPPORTED | CL21, CL29, CL30, CL3, CL39, CL66, CL74 | The R7b residual (the CV that writes nothing) is excluded by "that learn the step". |
| 1.2 | = set 1 #4 (rank threshold "(descriptive; Figure 3)"; 10N "(locked)") | 1 | SUPPORTED | CL76, CL60 | see set 1 #4 |
| 1.3 | = set 1 #5 ("flags the instruction writes of every editor...") | 2 | SCOPE | CL9, CL29 | see set 1 #5 |

**2 Setting and protocol (p. 3)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| 2.1 | = set 1 #6 (protocol, "seven rounds ... decoder-only tests"; tag clause deleted) | 3 | SUPPORTED | App. A pp. 14–15 | see set 1 #6 |

**3 Decoder-trained edits write instructions (pp. 3–4)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| 3.1 | = set 1 #8 ("...locked, except the random-direction null") | 3 | SUPPORTED | CL2, CL26 | see set 1 #8 |
| 3.2 | = set 1 #9 ("learns only the minus step on BART-base and no step on T5Gemma") | 3 | SUPPORTED | CL29 | see set 1 #9 |
| 3.3 | "...restricted to the slot it still writes an instruction in every seed of the four combinations (R2 = 0.00, D = 1.00; locked, as expected), with at least 0.98 of its write outside the span of the clean codes; projected onto that span, its first write keeps a median 0.04–0.10 of its norm and leaves the slot read as the source state (share 1.00; descriptive, Table 23)." | 3 | SUPPORTED | CL66 (SlotRtwoMax 0.00, SlotDMin 1.00, SlotOffMin 0.98 ← 0.984); CL79 (NormLo 0.04 ← 0.040, NormHi 0.10 ← 0.096, Source 1.00; descriptive); Table 23 p. 83 (norm 0.09 / 0.10 / 0.04 / 0.05; src 1.00) | Values and status match. "At least 0.98" rounds down correctly. A share of ≥ 0.98 off the span is consistent with ≤ 0.10 of the norm inside it. |
| 3.4 | "The locked failures are the order of the plane spectrum on Gemma 3 month and the freeze signature on Mistral month (against our expectation; Appendices D.6 and D.7)." | 4 | SUPPORTED | predictions v15 DO/gemma3_12b/month/DO3 failed; v16 DO-M/mistral_small/month/DO2 failed | The citation is corrected to the fifteenth and sixteenth rounds. |
| 3.5 | = set 1 #10 ("without the state target most of the chains break...") | 4 | SUPPORTED | CL47, CL51, CL58 | see set 1 #10 |

**4 What composes, and why rank N − 1 (pp. 5–6)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| 4.1 | "Any N centred points decompose so; the account claims which planes carry the state and how edits treat them (with the state words scrambled, closed-form operators still compose, at another rank, in 10 of 10 cells; descriptive)." | 5 | STATUS | CL11 (confirmed; CLelevenScrComposable 10 / ScrTotal 10, source "v2_a2_scrambled_composable"); predictions v2 A2 "H-slot, decided"; Table 8 p. 31 (A2: "RRR-16 one-way R2N for every scrambled order ... H-slot: all ≥ 0.95") | The 10 of 10 comes from a locked, decided test, and Table 9 lists CL11 as "confirmed". It is labelled "descriptive". This understates rather than overstates. Minor. |
| 4.2 | "...let Ω be the linear map on S that sends c̃(x) to c̃(x + 1); it exists whenever the N codes are in general position, and it advances each harmonic plane k, before orthonormalization, by the angle 2πk/N." | 5 | SUPPORTED | App. C Prop. 1 (p. 55) | In general position Ω is well defined (App. C proof). For the DFT coefficient C_k = Σx c̃(x) e^(−2πikx/N), Ω C_k = e^(2πik/N) C_k, which is a rotation by 2πk/N in the (Re C_k, Im C_k) coordinates before orthonormalization. |
| 4.3 | "Averaging the N equations gives ∆µ+b = 0, so ∆ equals Ω−I on S; a vector of S that Ω fixes equals its average over the cycle, and that average vanishes on every c̃(x), which span S, so Ω − I maps S onto itself." | 5 | SUPPORTED | App. C Prop. 1 proof (p. 55) | Correct: the average operator is zero on a spanning set, so Ω − I is injective and hence onto in finite dimension. |
| 4.4 | "Worlds that share c̃ share one exact map when their offset differences are orthogonal to S (Proposition 2)." | 5 | SUPPORTED | App. C Prop. 2 hypothesis (p. 55); D.10 p. 90 ("offsets orthogonal to the span") | R7b S4g is fixed. As a sufficient condition ("when") it is correct. |
| 4.5 | = set 1 #11 (latent replay "...compose at N − 1 in all but Gemma 3 (descriptive; Figure 3)...") | 5 | SCOPE | CL76, Table 29 | see set 1 #11 |
| 4.6 | "On an ideal code, a least-squares fit short of rank keeps the planes in order of their one-step change per dimension (Proposition 2); at rank N − 2 it keeps one line of the plane that changes least, and the step pulls that plane's coordinates up to a_k/sin(πk/N) from the centre (Remark 2, Appendix C)." | 5 | SUPPORTED | App. C Prop. 2(c), Remark 2 (pp. 55–57) | rank N − 2 = dim S − 1. The fixed point (−y0 cot(πk/N), y0) lies at distance \|y0\|/sin(πk/N) ≤ a_k/sin(πk/N). "On an ideal code" now scopes it. |
| 4.7 | "With amplitudes decaying as 1/k that plane is a high harmonic of small a_k; with the measured amplitudes, which decay far more slowly (a_k ∝ k^−α, α from 0.04 to 0.60), it is the fundamental in 14 of the 14 combinations measured (the encoder–decoder ones, Gemma 2 and 3, and Mistral-Small without control tokens), and the fundamental has the largest amplitude in 13 of them, one a tie." | 5 | SCOPE | CL77 (AlphaLo 0.04 ← 0.037, AlphaHi 0.60, FundLeast 14, FundLargest 13); Table 28 p. 91 (largest: T5Gemma compass8 a4 0.65 > a1 0.51; Gemma 3 month a1 = a2 = 0.53, the tie); Table 22 p. 83 (DO3 Gemma 3 month "330 / s6, fails") | The numbers are right and the 14 combinations are now named (R7b problem 1 fixed). Problem 2 remains on this page: the same page says "measured s1 is the smallest ... though not on Gemma 3 month", and here the fundamental "changes least" in all 14, including Gemma 3 month. The per-dimension RMS ranking and the locked per-plane DO3 test are reconciled only in D.10 (p. 91), not here. The same holds for the ridge caveat (problem 3). Minor. |
| 4.8 | "A simulation of non-ideal codes composes below N − 1 in 8 of these combinations with the 1/k spectrum and in none with the measured one, which puts the threshold at N − 1 in 12, all but Gemma 3, whose codes it does not capture at any rank (descriptive, measured after the first simulation missed; Appendix D.10)." | 5 | SUPPORTED | CL75 CLseventyfiveBelow 8 (simulation); CL77 MeasMatch 12 (descriptive, post hoc); Table 31(c) p. 93 | Recounted from Table 31(c). Under 1/k, r* is below N−1 in BART weekday, month, hour and compass8, T5Gemma month and hour, Gemma 2 month and Mistral month (8). Under the measured spectrum r* = N−1 in 12, and Gemma 3 has none. The 8-of-14 result is now labelled. |
| 4.9 | = set 1 #12 (Fig. 3 caption) | 6 | SUPPORTED | CL76, Table 29 | see set 1 #12 |

**5 Checking composability (pp. 6–7)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| 5.1 | = set 1 #13 ("...for the instruction writes of every later editor ...; ... the same D in all 148 cells ... (descriptive; Table 32)") | 6 | SCOPE | CL9, CL29, CL78 | see set 1 #13 |
| 5.2 | "D misses other failing editors: it flags the instruction writes of editors trained against a probe of the slot in only 2 of 18 cells, and C1 started from a state write passes it although most of its chains break." | 6 | SUPPORTED | CL39 (Flagged 2 / Cells 18); CL47 (C1 all paths 0.00); CL51 (WS-C1: BART 0.00; T5Gemma weekday plus 0.83–1.00, minus and alternating ≤ 0.66) | "Most of" fixes R7b S5c. |
| 5.3 | Fig. 4 caption: "(a) ... fail after it: a step counter. (b) Step-1 disagreement D against one-way R2N (fifth round, locked): D separates the two families but not which state-supervised editors compose." | 7 | SUPPORTED | CL3; CL9 (CEDMin 1.00 over 66, StateDMax 0.00 over 82, confirmed) | |
| 5.4 | = set 1 #14 ("over all non-CE cells of the fifth round 0.931 and 0.959 against 0.630 and 0.641, descriptive") | 6 | SUPPORTED | CL8 | see set 1 #14 |
| 5.5 | Fig. 5 caption: "...Thin lines are units, thick lines family medians. The C3-U4 editors of Table 1 fail within a few cycles." | 7 | SCOPE | CL60 CLsixtyCThreeFail 10 of 10, CLsixtyCThreeMax 0.88 (0.881) at 10N (descriptive); App. D p. 81; Table 20(c) p. 80; Table 18 LC p. 75 (BART month plus, unrolled: 6 of 10 units hold at 4N) | All 10 fail by 10N, but the best is still at 0.88 after ten cycles, and some units of this family hold four cycles. The ledger gives no first-failure step for these units. "Fail by 10N (the best at 0.88)" would match the record. Minor. |
| 5.6 | = set 1 #15 ("cheaply rejects the instruction writes of editors trained from the identity...") | 7 | SUPPORTED | CL9, CL47 | see set 1 #15 |

**7 Scope and limits (p. 8)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| 7.1 | "Edits or adapters trained end to end through a decoder see only the decoded output, C1's signal, which here produced instruction writes in every form that learned the step." | 8 | SUPPORTED | CL21, CL29, CL30, CL66 | Scoped by "that learned the step". |
| 7.2 | "Two remedies helped, for learned editors only in part: a target that encodes the next state, ...; and edits confined to the attribute's own state subspace, which the exact step uses and projection approximates." | 8 | SUPPORTED | CL4, CL48, CL53, CL59 (state target in part); SS-P predictions v16 (decided, one mixed); p. 6 ("projected onto that span, they keep alternating chains of 2N steps in three of four combinations ... but decay again by 4N") | |
| 7.3 | = set 1 #16 ("mostly still decode correctly") | 8 | SUPPORTED | CL50 | see set 1 #16 |

**8 Conclusion (p. 8)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| 8.1 | "For latent edits, one decoded step is the wrong acceptance test ...: test chains as they will be used, train with targets that encode the next state where they can be had, and expect no constant steering vector to write states." | 8 | SUPPORTED | CL1, CL4, CL20 (constant mean difference: R1 0.00, decided), CL29 (CV-best instruction 4/4); p. 4 ("No constant vector can write states exactly at all") | |
| 8.2 | "Our results do not transfer directly to the systems that motivate this work, but they name the property those systems need from any edit applied inside them (limits: Section 7)." | 8 | SUPPORTED | none needed (framing) | The non-transfer is stated. |

**Tables 1 and 2 (regenerated)**

| # | item | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| T.1 | Table 1, 12 rows (RRR-16 gate, C1 R1 / R2N, C1-U4, C3-U4 plus / minus, F{1} plus / alt, latent 0.922 / 0.959, constant vector R1 0.00, readout-indexed 1.00, LoReFT R2 0.04 (0.00–0.12) / 0.00) | 4 | SUPPORTED | CL1 (CLoneRRRRtwoN*, CLoneCOneRone*, CLoneCOneRtwoN*), CL3, CL4 (CLfourCThreeUfour*, CLfourCThreeMinusBartPooled 0.80 [0.77, 0.83], seeds 0.48–1.00), CL5 (CLfiveFone*), CL8, CL20 (CLtwentyBonea*, Bonec*), CL21 (CLtwentyoneLoReFTRtwo*, CLseedTabOneLoReFT*) | Every value, interval and n matches its macro. The RRR-16 one-step row is gone (moved to Table 12). |
| T.2 | Table 1 caption: "...Status: confirmed (a directional prediction held), decided (one of the round's locked hypotheses won; Table 7), gate or reference; the locked test may have used other worlds or seeds." | 4 | STATUS | CL4 (C3-U4 minus row: descriptive) | The status key omits "descriptive", which the C3-U4 minus row carries. Minor. |
| T.3 | Table 2 rows: Gemma 2 wd, Gemma 3 wd / mo, Mistral wd / mo, Qwen3 wd / mo (S-RRR N−2, C1 D, C3-U4 seeds, readout / naive, locked, removed) | 5 | SUPPORTED | CL74 (AllNtwoMax 0.14, AllCOneDLo 0.84, Cthree 13/21, Agree 0.88–0.99, Naive 0.47–0.67, RemovedN 6, RemovedFail 3, CondHold 3); predictions v9 / v15 / v16 DO (Gemma 3 mo DO3 failed; DO-M Mistral mo DO2 failed; DO2a / DO5 / DO1a demoted); Table 29 decoded N−2 column | Every row matches. The fails-when-decoded marker sits on Gemma 3 wd DO5, Gemma 3 mo DO5 and Mistral wd DO2a, matching the decoded values in predictions (0.875 < 0.95; 0.000; 0.887 < 0.90). |
| T.4 | Table 2, row "Gemma 2∗ mo 0.07 1.00 3/3 0.99/0.62 ✓ –" with the caption key "∗Descriptive (not locked)" and "Locked tests (✓: all held, ...)" | 5 | STATUS | predictions: no locked DO entry for Gemma 2 month; Table 22 p. 83 ("Gemma 2 2B month is descriptive"); Table 29 "(fifteenth; descriptive)" | A ✓ in the "locked" column of a row that the caption marks as not locked. Use "–" or a distinct mark such as "(✓)". Minor. |
| T.5 | Table 2 caption (new): layers 10 / 18 / 16 / 28; "In every row S-RRR composes at rank N − 1 and C1 has R2N = 0.00"; DO1a/b ... DO6 key | 5 | SUPPORTED | CL74 (AllNoneMin 1.00, AllCOneRtwoNMax 0.00); App. G p. 106 (layers); Table 8 p. 39 (DO rules) | |

**Appendix C (theory; changed sentences with a claim)**

| # | sentence (shortened) | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| C.1 | "This holds for any code c(x) = µ + c̃(x), not only the ideal one; S is the span of the c̃(x)." / "The bound concerns exact maps on one code." | 55 | SUPPORTED | THEORY | The proof uses only Σx c̃(x) = 0 and linearity. |
| C.2 | Prop. 1: "r ≥ dim S, which is N − 1 for N codes in general position and for the ideal code with every harmonic present. A linear map Ω ... then exists ...; such an Ω exists whenever the N codes are in general position." | 55 | SUPPORTED | THEORY (CLtheoryPoneHolds 9 / 9) | |
| C.3 | Proof: "If Ωv = v ... v = 0. Thus ∆ = Ω − I is injective on S ... For N codes in general position the only linear relation among the c̃(x) is Σx c̃(x) = 0, which the cyclic shift preserves, so Ω is well defined" | 55 | SUPPORTED | — | Checked. |
| C.4 | Prop. 2(c): "(it keeps one line ℓ of the fundamental ... and acts there as I + Pℓ(Ω1 − I): the coordinate along ℓ becomes that of the rotated vector and the one along ℓ⊥ is kept; Remark 2)" | 55 | SUPPORTED | — | Consistent with P_U(Ω − I) on a line U = ℓ. |
| C.5 | Remark 2: "...tends to the point (−y0 cot(π/N), y0), at distance \|y0\|/sin(π/N) from the centre: off the circle of radius a1 ..., outside it when \|y0\| > a1 sin(π/N), and up to a1/sin(π/N) ≈ a1N/π away" | 56 | SUPPORTED | — | Fixed point x* = −y0 sinθ1/(1 − cosθ1) = −y0 cot(π/N). Its distance and the outside condition check. |
| C.6 | Remark 2: "Whether it does depends on N and the amplitudes: with equal amplitudes and N = 12 the frozen chain is correct at every step and the cut one is not, as in the simulation of Appendix D.10, while for N ≤ 8 freezing the fundamental can cost more than cutting it." | 57 | SUPPORTED | no ledger entry (THEORY checks only rankings "none of which cuts a plane"); this audit's check above | My ideal-code check agrees: at N = 12 frozen is 12/12 and no cut line is correct from every start. At N ∈ {6, 7, 8} frozen is 0/N while cut is 286–360 correct pairs. Note: add the ideal-code check to the ledger. |
| C.7 | "The same holds for whichever two-dimensional plane changes strictly least, with θk in place of θ1; a Nyquist line that changes least is dropped whole instead." | 57 | SUPPORTED | — | |
| C.8 | Remark 1 rewrite: "Under these assumptions the formulas below are exact. They are the first order of a model in which the error map acts on the whole latent ... small while t‖B±‖ ≪ 1." | 58 | SUPPORTED | CL16 (Remark 1 unconfirmed; stays an explanation) | No number. The scope is now explicit. |

**Appendix G (implementation; file `D_implementation.tex`)**

| # | sentence | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| G.1 | "On an ideal slot code with λ > 0 it ranks plane k by e_k v_k/(v_k+λ) instead of e_k, ...; and it shrinks every retained plane by v_k/(v_k+λ), so no ridge fit is exact and a chain lags by about (1 − v_k/(v_k+λ)) sin θk per step in plane k. For fits on all tokens neither statement applies as such." | 105 | SUPPORTED | App. C Prop. 2 (e_k = 4a_k² sin²(πk/N)/d_k, an energy) | σ_k² of C^(1/2)B̂ ∝ e_k · v_k/(v_k+λ) holds with e_k as energy. Angle lag d/dr at r = 1 gives (1 − r) sin θk. |

**Appendix D (supplementary analyses; file `G_analyses.tex`)**

| # | sentence (shortened) | page | verdict | ledger | reason |
|---|---|---|---|---|---|
| D.1 | "Projected onto the span ... the first writes of the 12 C1-slot editors keep, as medians per backbone and domain, 0.04–0.10 of their norm and 0.24–0.37 of the distance between the clean codes of source and target (as trained, 3.2–7.1 times that distance), and every world still reads as the source state in latent space (descriptive; Table 23)" | 83 | SUPPORTED | CL79 (Editors 12; NormLo/Hi 0.04/0.10; StepLo/Hi 0.24/0.37; WriteLo/Hi 3.2/7.1; Source 1.00) | Table 23 does not print the 3.2–7.1; it is in the ledger only. |
| D.2 | Table 23 (new) rows and caption | 83 | SUPPORTED | CL79 | norm 0.09 / 0.10 / 0.04 / 0.05, step 0.32 / 0.28 / 0.24 / 0.37, src 1.00, tgt 0.00. |
| D.3 | D.10: "offsets orthogonal to the span and small rotations of the planes or noise barely touch it" | 90 | SUPPORTED | CL71; Table 31(a), factor (e): 1.00 at every level | |
| D.4 | D.10: "At rank N − 2 the latent chains fail in all 18 runs (at most 0.17) as the decoded ones do (at most 0.17; 0 runs compose in latent space only), and at rank N − 1 both compose in 16 of the 18 runs (16 model–domain combinations, Mistral-Small run with and without its control tokens); on Gemma 3 the latent readouts reach only 0.84–0.95" | 91 | SUPPORTED | CL76 (Cells 18, NtwoLatentMax 0.1625 printed 0.17, NtwoDecodedMax 0.169, LatentOnly 0, NoneAgree 16, Gthree 0.84–0.95) | The R7b count clash is fixed. The latent bound is rounded upward, which is correct for "at most", though Table 29 prints 0.16. |
| D.5 | D.10: "Remark 2 (Appendix C) suggests why, though we have not tested it beyond ideal codes: at rank N − 3 the fit drops the whole fundamental ..., while at rank N − 2 it keeps one line of it and pulls the chain off the code." (AG4) | 91 | SUPPORTED | CL77 FlatBelow 5; Remark 2; this audit's check | It is now hedged. The ideal-code behaviour is confirmed above, but no ledger record exists. |
| D.6 | D.10: "Under the measured spectra (the 14 combinations of Table 28, without Qwen3 and with Mistral-Small without its control tokens) the fundamental is the plane that changes least in 14 of them, against 0 under 1/k, and the plane with the largest amplitude in 13 (one a tie), so the plane that a fit of rank N − 2 cuts carries much of the code." (AG5) | 91 | SUPPORTED | CL77 FundLeast 14, FundLeastInvK 0, FundLargest 13; Table 28 | Read together with D.7, the R7b points are addressed here. |
| D.7 | D.10: "These orderings use the root mean square over the training worlds; the locked per-plane test of the spectrum found the Nyquist plane changing less than the fundamental on Gemma 3 month (Appendix D.6), and with the ridge of our fits the plane given up first can differ (Appendix G)." | 91 | SUPPORTED | predictions v15 DO/gemma3_12b/month/DO3 failed; Table 22 ("330 / s6, fails") | |
| D.8 | D.11: "Recomputed with the nearest clean code ..., D is unchanged in all 148 cells of the fifth round's locked test, 1.00 for each of the 66 decoder-trained cells and 0.00 for each of the 82 state-supervised ones (descriptive; Table 32)." | 94 | SUPPORTED | CL78 (148, 66, 82, CEDMin 1.00, StateDMax 0.00, Differ 0) | |
| D.9 | D.11: "The step-1 vectors were recomputed ... and the locked vote readout of them matches the readout the chains recorded in every world." | 94 | SUPPORTED | CL78 RecomputeMin 1.00 | |
| D.10 | Table 32 (new) rows and caption | 94 | SUPPORTED | CL78 | |
| D.11 | Table 12 (continuation) rows: RRR-16 one-step R1 1.00 (gate); naive 0.583 [0.576, 0.589] (38,880) / 0.639 [0.624, 0.653] (32,160); unseen 1.00; natural 0.996; C1 natural 0.00; re-encode 1.00; binding R100 0.01, R30 0.74 | 59 | SUPPORTED | CL1 (CLoneRRRRone*), CL8 (CLeightNaiveBart/Tfive = L1 records, n 38,880 / 32,160), CL17, CL13; predictions v6 M1 decided, v8 N decided | The naive row now uses the locked L1 population, the same n as the latent row of Table 1. |
| D.12 | Table 12 caption: "Further results in the format of Table 1: the step-1 prediction ..., unseen templates, natural text, decoding and re-encoding ..., and binding." | 59 | SUPPORTED | — | Note: the list does not name the RRR-16 one-step row that moved here from Table 1. |

## (c) Still not SUPPORTED, ranked by how much they matter

1. **p. 5, 4.5 / set-1 row 29 (SCOPE).** "in latent space, without the decoder, they also fail below N − 1 in all of them and compose
   at N − 1 in all but Gemma 3 (descriptive; Figure 3), so the threshold belongs to the operators on these codes." This holds for
   the nearest-code readout of Figure 3. Under the paper's own vote readout (Table 29, p. 92) Gemma 3 composes at N − 1 (0.95 and
   0.92). T5Gemma month reaches 0.53 at N − 3, which is above the "fails" bound of p. 3 (at most 20%). Fix: "(nearest clean code
   as readout; Figure 3)".
2. **p. 5, 4.7 / first half of R7b S4l (SCOPE).** "it is the fundamental in 14 of the 14 combinations measured (the
   encoder–decoder ones, Gemma 2 and 3, and Mistral-Small without control tokens)". On the same page the paper says "measured s1
   is the smallest ... though not on Gemma 3 month". The locked DO3 test found s6 = 330 < s1 there (Table 22: "330 / s6, fails").
   Only D.10 (p. 91) explains that one ranking is the RMS per dimension and the other per plane, and that the ridge can change which
   plane is given up first. A clause on p. 5 would do it, for example "by the RMS per dimension; the locked per-plane test differs on
   Gemma 3 month".
3. **p. 2, 1.3 / row 10 (SCOPE).** "flags the instruction writes of every editor that we trained from the identity on the decoder
   objective alone". "Every" covers the constant vector at C1's learning rate on T5Gemma. Its units step in up to 38% of worlds,
   and those steps are instruction writes, yet D ≤ 0.39 < 0.5 (Table 14, p. 59; CL29). Fix: "every editor ... that learned the
   step".
4. **p. 6, 5.1 / row 34 (SCOPE).** "also at 9B–9B and for the instruction writes of every later editor trained from the identity on
   the decoder objective alone". This is the same residual and the same fix as item 3. The added clause ("the same D in all 148
   cells ...") is SUPPORTED.
5. **p. 5, 4.1 (STATUS).** "(with the state words scrambled, closed-form operators still compose, at another rank, in 10 of 10
   cells; descriptive)". The count comes from the locked v2 A2 test (decided, H-slot), and Table 9 lists CL11 as "confirmed". The
   label understates the status. Fix: "locked" or drop the label.
6. **p. 7, 5.5 (SCOPE).** Figure 5 caption: "The C3-U4 editors of Table 1 fail within a few cycles." All 10 fail by 10N, but "the
   best at 0.88" (p. 81) after ten cycles, and the ledger has no first-failure step for them. Fix: "fail by 10N (the best at 0.88)".
7. **p. 5, T.4 (STATUS).** Table 2 row "Gemma 2∗ mo ... ✓ –" carries a ✓ under "locked", while the caption says "∗Descriptive (not
   locked)" and no locked DO entry exists for Gemma 2 month.
8. **p. 4, T.2 (STATUS).** The Table 1 caption's status key lists "confirmed ..., decided ..., gate or reference" but not
   "descriptive", which the row "Unrolled CE + L2 C3-U4, one-way minus R2N ... descriptive" uses.

### Further findings (outside the two sets, or notes on SUPPORTED items)

- **Table 9's "sections" column uses stale numbers (pp. 39–49).** For example "CL9 ... 1, 6", "CL78 ... 6, G", "CL79 ... 4, G",
  "CL11 ... 5, G", "CL76 ... 1, 5, G". The printed sections are 5 (Checking composability) for CL9 and CL78, 3 for CL79, 4 for
  CL11, and 1 and 4 for CL76. "G" points to the analyses appendix, which prints as Appendix D; the printed Appendix G is
  Implementation details. The column seems to use source-file numbers. Since p. 3 sends readers to Table 9 ("Table 9 lists every
  claim with its status"), this is worth fixing. The statuses themselves are correct.
- **p. 6, "non-CE cells".** The term is not defined in the main text, and C3 / C3-U4 also train with CE. App. G p. 109 says "every
  closed-form and state-supervised cell, 288 and 207 cells". Use that wording.
- **The Remark 2 statements (C.6, D.5)** are correct on ideal codes by this audit's check, but the ledger (THEORY) has no record of a
  cut-plane check ("none of which cuts a plane", p. 57).
- **Rounding of the bounds in the changed text.** All are in the safe direction: "at least 0.98" (0.984), "at most 0.17" (0.1625
  and 0.169), "at most 0.39" (0.381), "within 0.18 chords" (0.176), "at most 0.32 in a seed" (0.319), "at most 0.16 on average"
  (0.160). No bound in the changed text is printed in the wrong direction.

## 2026-12-10，R7d 复核（R7d，LEAD_ROUND26 B93）

冷启动子代理，只读 B92 的 PDF 与台账；复核 R7c 中仍不成立的句子与本轮改过的句子。数学复核见 paper/REVIEW_R7d.md。

# R7d audit: re-check of the claims

Inputs: `paper.pdf` and `text/page_NNN.txt` (111 pages), `claims.yaml`, `numbers.tex`, `predictions_all.json`, `R7c_rows.md`,
`changed_wordiff.txt`. No Python was needed. Every check below was made by reading the page text, the macro values and the
ledger entries. Printed section numbers: 1 Intro, 2 Setting, 3 Decoder-trained edits, 4 What composes, 5 Checking
composability, 7 Scope. Printed appendices: A protocol, B deviations, C theory, D supplementary analyses (D.10 = theory on
non-ideal codes), E related work, F supplementary figures, G implementation, H data. Source file names map to printed letters
as follows: `C_theory` is C, `G_analyses` is D, `C_figures` is F, `D_implementation` is G.

## (a) Counts

### Set 1: the 8 R7c (c) sentences plus the 2 further findings that name a sentence

| old verdict (R7c) | new: SUPPORTED | new: SCOPE | new: STATUS | new: UNSUPPORTED | deleted | total |
|---|---|---|---|---|---|---|
| SCOPE | 5 (items 1, 2, 3, 4, 6) | 0 | 0 | 0 | 0 | 5 |
| STATUS | 3 (items 5, 7, 8) | 0 | 0 | 0 | 0 | 3 |
| further finding (ungraded) | 1 ("non-CE cells") | 0 | 1 (Table 9 "sections") | 0 | 0 | 2 |
| **total** | **9** | 0 | **1** | 0 | **0** | **10** |

The authors reworded all 10 sentences and deleted none. Item 7 is a table cell, now changed from ✓ to –.

### Set 2: changed or added sentences (judged as printed), by printed section

| printed section (source file) | items judged | SUPPORTED | SCOPE | STATUS | UNSUPPORTED | skipped (no number/status/claim) |
|---|---|---|---|---|---|---|
| 1 Intro (`01_intro`) | 1 | 1 | 0 | 0 | 0 | 1 ("we decode after each step only to score the chain") |
| 3 (`04_instructions`) | 3 | 3 | 0 | 0 | 0 | 0 |
| 4 (`05_state_code`) | 8 | 8 | 0 | 0 | 0 | 0 |
| 5 (`06_detection`) | 3 | 3 | 0 | 0 | 0 | 0 |
| 7 (`07_scope`) | 1 | 1 | 0 | 0 | 0 | 0 |
| App. B (`B_deviations`) | 1 | 1 | 0 | 0 | 0 | 0 |
| App. C (`C_theory`) | 9 | 9 | 0 | 0 | 0 | 0 |
| App. D (`G_analyses`) | 4 | 4 | 0 | 0 | 0 | 0 |
| App. F (`C_figures`) | 1 | 1 | 0 | 0 | 0 | 0 |
| App. G (`D_implementation`, incl. Table 38) | 5 | 4 | 0 | 0 | 1 | 0 |
| Regenerated tables (Table 2 Gemma 2 row; Table 9 sections) | 2 | 1 | 0 | 1 | 0 | 0 |
| **total** | **38** | **36** | **0** | **1** | **1** | **1** |

All 10 set-1 items are also changed sentences, so they appear again in set 2 (marked "= S1-n").
**Distinct sentences judged: 38** (10 in both sets plus 28 only in set 2): 36 SUPPORTED, 1 STATUS, 1 UNSUPPORTED. The section
"Further findings" lists four Table 9 rows and two unchanged passages that are outside both sets. They are not counted above.

## (b) Tables

### Set 1

| # | R7c item | old | sentence as printed now (shortened) | page | change | new | ledger entry | reason |
|---|---|---|---|---|---|---|---|---|
| S1-1 | (c)1 | SCOPE | "replayed in latent space without the decoder and read by the nearest clean code, they also fail below N−1 in all of them and compose at N−1 in all but Gemma 3 (descriptive; Figure 3; for the vote readout see Appendix D.10)" | 5 | reworded | SUPPORTED | CL76 (descriptive, B66); CLseventysixCombos 16; Table 29 | Under the nearest readout (Table 29), N−3 and N−2 are at most 0.16 and N−1 is 1.00 everywhere except Gemma 3 (0.86 and 0.84). The vote readout is now kept separate. See F5 for the D.10 text this points to. |
| S1-2 | (c)2 | SCOPE | "it is the fundamental in 14 of the 14 combinations measured (... Mistral-Small without control tokens; per dimension on each world's own planes, unlike the locked test above, Appendix D.10)" | 5 | reworded | SUPPORTED | CL77 CLseventysevenFundLeast 14, Cells 14; CL68 counter v15/DO/gemma3_12b/month (DO3) | The added clause now explains the difference from DO3 (s6 = 308 < s1 = 330, p. 85). D.10 (p. 92) gives the same distinction. |
| S1-3 | (c)3 | SCOPE | "flags the instruction writes of every editor that learned the step from the identity on the decoder objective alone" | 2 | reworded | SUPPORTED | CL9 (confirmed: v5/L3a-c, v8/G/G5); CL29 (T5Gemma CV at C1 setting "H-const-weak"); Table 14 | "Learned the step" now excludes the T5Gemma constant vector at C1's rate (R1 0.05, D 0.05). Every editor in Table 14 that learned a step has D ≥ 0.89 per unit. BART CV-c1 pools to D 0.61 because its plus path is unlearned (R1 ≤ 0.20), and its minus path has R1 = 1.00. |
| S1-4 | (c)4 | SCOPE | "also at 9B–9B and for the instruction writes of every later editor that learned the step from the identity on the decoder objective alone" | 6 | reworded | SUPPORTED | CL9; CL78 CLseventyeightCells 148; CL29 | Same fix as S1-3. "148 cells" = CLseventyeightCells. |
| S1-5 | (c)5 | STATUS | "(with the state words scrambled, closed-form operators still compose, at another rank, in 10 of 10 cells; locked)" | 5 | reworded | SUPPORTED | CL11 (confirmed); v2/A2 "H-slot", decided; CLelevenScrComposable 10, CLelevenScrTotal 10 | The label now matches the locked test. |
| S1-6 | (c)6 | SCOPE | Fig. 5 caption: "All 10 one-way C3-U4 units of Table 1 fail by 10N, the best ending at 0.88 (descriptive)." | 7 | reworded | SUPPORTED | CL60 CLsixtyCThreeN 10, CLsixtyCThreeFail 10, CLsixtyCThreeMax 0.88125 (descriptive per CL60 nature) | This is R7c's suggested fix. "Fail" follows the CL60 convention (R10N < 0.90), not the "at most 20%" of p. 3, but the caption prints 0.88, so the reader can see this. |
| S1-7 | (c)7 | STATUS | Table 2 row "Gemma 2∗ mo 0.07 1.00 3/3 0.99/0.62 – –" | 5 | changed (✓ → –) | SUPPORTED | CLsixtyeightGtwoMonth 1 ("descriptive"); no locked DO entry (v9 DO/gemma/month-nat "not evaluable"); Table 29 decoded N−2 = 0.07 | The "locked" column no longer shows ✓, which matches "∗Descriptive (not locked)". 0.99/0.62 lies inside CL68's 0.88–0.99 / 0.47–0.65. |
| S1-8 | (c)8 | STATUS | Table 1 caption: "Status: confirmed (...), decided (...), descriptive, gate or reference" | 4 | reworded | SUPPORTED | Table 1 row "C3-U4, one-way minus ... descriptive" | The key now covers every status used in the table. |
| S1-9 | further: Table 9 "sections" | finding (stale source-file numbers) | Table 9 "sections" column | 39–49 | regenerated | STATUS | Table 9 vs. printed text | The column now uses printed numbers. 32 of 41 rows checked are right (e.g. CL11 "4, D", CL9 "1, 5", CL76 "1, 4, D"). 9 are wrong or incomplete: CL28 "7" and CL37 "1" (neither section states them), CL38 "A" (stated in 1 and 2), CL45 "–" (in D.2), THEORY "–" (in C); CL8, CL24, CL42, CL80 each miss one section. See the sample table below. |
| S1-10 | further: "non-CE cells" | finding (undefined term) | "(locked; over all fifth-round cells but the decoder-trained ones 0.931 and 0.959 against 0.630 and 0.641, descriptive; Figure 15)" | 6 | reworded | SUPPORTED | CL8 CLeightLatentBartVal 0.931, CLeightLatentTfiveVal 0.959, CLeightNaiveBartVal 0.630, CLeightNaiveTfiveVal 0.641 (n 46,080 / 33,120) | The term is replaced by plain words. App. G p. 110 defines the population as "every closed-form and state-supervised cell, 288 and 207 cells (46,080 and 33,120 records)", which matches the n of the macros. |

### Set 2 (grouped by printed section)

**Section 1 (Intro)**

| # | sentence (shortened) | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| 1.0 | "we decode after each step only to score the chain" | 1 | skipped | – | A one-word edit (every → each). It states no number, status or claim. |
| 1.1 | = S1-3 | 2 | SUPPORTED | CL9 | see S1-3 |

**Section 3**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| 3.1 | = S1-8 (Table 1 status key) | 4 | SUPPORTED | – | see S1-8 |
| 3.2 | "No constant vector can write states exactly: the increments c(x+1)−c(x) of a state code sum to zero over a cycle, a constant b≠0 to Nb." | 4 | SUPPORTED | CL20 (decided, B1a H-cancel); algebra | The algebra is correct: the N increments sum to 0, while N copies of b sum to Nb ≠ 0. The overclaim "at all" was removed. |
| 3.3 | "(locked; 10 of the 20 verdicts against our expectation; Appendices D.4 and D.5)" | 4 | SUPPORTED | CL58 CLfiftyeightAllAgainst 10, CLfiftyeightAllTests 20 ("locked warm-start verdicts of v12-v14") | predictions_all: v12 WS-TFcyc ×2 (mixed) and WS-TFinv ×2 (against); v13 WSC ×2 and WSD T5Gemma ×2 (mixed vs. expectation); v14 WL2-ws ×2 (mixed vs. H-ws-stay). That makes 10. Table 19 in D.4 lists the twelfth-round warm starts too. |

**Section 4**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| 4.1 | = S1-5 (scrambled, 10 of 10, locked) | 5 | SUPPORTED | CL11; v2/A2 | see S1-5 |
| 4.2 | "in the coordinates of each harmonic plane's Fourier pair, before orthonormalization, it is the rotation by 2πk/N (Appendix C)" | 5 | SUPPORTED | App. C "Two consequences (i)" p. 55 | Checked: comparing coefficients gives ΩA_k = A_k cos θ_k + B_k sin θ_k and ΩB_k = B_k cos θ_k − A_k sin θ_k, a rotation by θ_k in the (A_k, B_k) basis. |
| 4.3 | Prop. 1 sketch: "If Ωv = v ... v = (1/N)Σ_{t<N} Ω^t v, and this average of the powers of Ω sends every c̃(x), and so all of S, to 0; hence v = 0, Ω−I is injective on S and rank ∆ ≥ dim S." | 5 | SUPPORTED | App. C proof p. 55 | Correct: Ω^t v = v, and the average maps c̃(x) to the mean of the c̃, which is 0. |
| 4.4 | "Worlds that share c̃ share one exact map if and only if their offset differences span a space that meets S only at 0, as when they are orthogonal to S (Appendix C)" | 5 | SUPPORTED | App. C (ii) pp. 55–56 | Both directions checked: ∆ = 0 on D, and Ω−I is injective on S. Conversely, a complement of S that contains D exists, and b = −∆µ_w is the same for all w. |
| 4.5 | = S1-1 (latent replay, nearest clean code) | 5 | SUPPORTED | CL76; Table 29 | see S1-1 |
| 4.6 | = S1-2 (14 of 14, per dimension) | 5 | SUPPORTED | CL77 | see S1-2 |
| 4.7 | "the fundamental has the largest amplitude in 13 of them (all but T5Gemma compass8)" | 5 | SUPPORTED | CL77 CLseventysevenFundLargest 13; Table 28 | T5Gemma compass8 a4 = 0.65 > a1 = 0.51. Gemma 3 month ties (a1 = a2 = 0.53), and D.10 says so ("one a tie"). The main text dropped that note, which does not change the reading. |
| 4.8 | "The real fits agree: their ridge is negligible (λ at most 0.03% of the fundamental's input variance), and at rank N−2 they give up the fundamental in 32 of 32 fits (descriptive; Appendix G)" | 5–6 | SUPPORTED | CL80 CLeightyLamPctMax 0.0277 (round: up), CLeightyNtwoDropFund 32, CLeightyNtwoFits 32 | The bound is rounded in the safe direction (0.0277 → 0.03). The status matches CL80 ("descriptive"). |

**Section 5**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| 5.1 | = S1-4 | 6 | SUPPORTED | CL9, CL78 | see S1-4 |
| 5.2 | = S1-10 (fifth-round cells but the decoder-trained ones, 0.931 / 0.959 vs 0.630 / 0.641) | 6 | SUPPORTED | CL8 CLeightLatent*/CLeightNaive* | see S1-10 |
| 5.3 | = S1-6 (Fig. 5 caption) | 7 | SUPPORTED | CL60 | see S1-6 |

**Section 7**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| 7.1 | "Two remedies helped learned editors only in part: a target that encodes the next state, ...; and edits confined to the attribute's own state subspace, which the exact step uses and projection approximates." | 8 | SUPPORTED | CL4/CL57/CL59 (state target: partial); CL67/CL73 (slot / projection: alternating chains decay by 4N) | Only the punctuation changed. The claim matches §4 p. 6. |

**Appendix B**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| B.1 | "two descriptive additions were made for this paper, the distance q_k to the source code with CV-best added to the plane-deviation analysis, and n with world-cluster intervals ..." | 53 | SUPPORTED | CL35 (descriptive, v10 HP) | Renamed s_k → q_k, consistent with Fig. 16 and App. G p. 109. The Table 9 row CL35 still says "s_k" (see F3). |

**Appendix C**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| C.1 | Prop. 1: "This holds for any code c(x) = µ + c̃(x) with µ the mean of the N codes, so that Σ_x c̃(x) = 0, not only the ideal one" | 55 | SUPPORTED | THEORY CLtheoryPoneHolds 9 / Cases 9 | The proof uses only Σ c̃ = 0. |
| C.2 | "Two consequences. (i) ... ΩA_k = A_k cos θ_k + B_k sin θ_k and ΩB_k = B_k cos θ_k − A_k sin θ_k" | 55 | SUPPORTED | algebra | Re-derived. The functions cos(kθ_1x) and sin(kθ_1x) form a basis on Z_N. |
| C.3 | "(ii) Worlds w ... share one exact map if and only if the differences µ_w − µ_w′ span a space D with D ∩ S = {0} ... still of rank dim S" | 55–56 | SUPPORTED | algebra | Both directions hold. |
| C.4 | Remark 2: "converges geometrically (with ratio cos θ_1; for N = 4 in one step) to −y_0 cot(θ_1/2) ... at distance |y_0|/sin(θ_1/2) ... outside the circle of radius a_1 ... exactly when |y_0| > a_1 sin(θ_1/2), and up to a_1/sin(θ_1/2) ≈ a_1N/π away" | 57 | SUPPORTED | algebra | Fixed point x* = −y_0 sin θ/(1−cos θ) = −y_0 cot(θ/2). The distance follows from √(cot² + 1) = 1/sin. For N = 4, cos θ_1 = 0. |
| C.5 | "the fundamental contributes 2λ_1⟨P_1(h−µ_w), P_1(c_w(y)−c_w(y′))⟩ to the score difference between two candidates y, y′ in world w" | 57 | SUPPORTED | algebra | Expanding with equal norms ‖P_1(c_w(y)−µ_w)‖ = a_1 gives exactly this term. The world index is now correct. |
| C.6 | "A cut fundamental can therefore weigh up to 1/sin(θ_1/2) times as much as a frozen one" | 57 | SUPPORTED | algebra | The ratio of the radii, a_1/sin(θ_1/2) against a_1. |
| C.7 | "With every harmonic present, equal amplitudes and equal weights (the nearest clean code), the frozen chain composes from every start for N ≥ 9 and from none for N ≤ 8 (Proposition 3)" | 57 | SUPPORTED | THEORY CLtheoryRtwoFrozenAllMin 9, CLtheoryRtwoFrozenNoneMax 8 | Matches the ledger. For N ≤ 8, Prop. 3(c) gives the failure (2δ_1(t) ≥ Σδ_k(t)). |
| C.8 | "in a numerical check (180 lines, every start, chains of 20N steps), from some for every N from 5 to 12, among them every start with |y_0| ≤ a_1 sin(θ_1/2) when N ≥ 8, and from none for N = 3 and 4" | 57 | SUPPORTED | THEORY CLtheoryRtwoLines 180, Steps 20, CutNoneMax 4 (CutThree = CutFour = 0.000), CutFive..CutTwelve 0.128–0.361 > 0, InsideAllMin 8 (InsideSeven 0.789, InsideEight..Twelve 1.000) | The numbers are typed into the text rather than set by macros, but every value matches the ledger. This closes R7c's note that "the ledger (THEORY) has no record" of this check (B90). |
| C.9 | "For N ≥ 9 a cut fit thus fails as an operator where a frozen one composes, as in the simulation of Appendix D.10, while for 5 ≤ N ≤ 8 cutting the fundamental costs less than freezing it." | 57 | SUPPORTED | THEORY CutNine..CutTwelve < 1, FrozenAllMin 9, FrozenNoneMax 8; D.10 p. 92 (N = 12 non-monotone in 5 combinations) | The conclusion follows from C.7 and C.8. |

**Appendix D**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| D.1 | Table 12 caption: "the one-step gate of the closed-form base operator, the step-1 prediction ..." | 60 | SUPPORTED | Table 12 row "Closed-form RRR-16, one-step R1 1.00 ... gate"; CLeightNaiveBart/Tfive 0.583/0.639 | The caption now describes the table's first row. |
| D.2 | "and the plane with the largest amplitude in 13 (one a tie; the exception is T5Gemma compass8, whose Nyquist line is larger)" | 92 | SUPPORTED | CL77 CLseventysevenFundLargest 13; Table 28 | a4 = 0.65 > a1 = 0.51 (T5Gemma compass8). The tie is Gemma 3 month, at 0.53 / 0.53. |
| D.3 | "These orderings are per dimension, from the root mean square over the training worlds of each world's own Fourier planes; the locked test of the spectrum, which measures each plane's step on planes shared across worlds and orthonormalized in order of k, found the Nyquist line changing less than the fundamental on Gemma 3 month (Appendix D.6)" | 92 | SUPPORTED | CL68 counter v15/DO/gemma3_12b/month; CLsixtyeightGthreeSone 330, CLsixtyeightGthreeSsix 308; App. G p. 106 (shared planes, Gram–Schmidt in k) | s6 = 308 < s1 = 330 (p. 85). Per dimension even these numbers rank the fundamental lowest (330²/2 < 308²), which is consistent with the stated distinction. |
| D.4 | "The ridge of our fits leaves the order unchanged, and the real fits of rank N−2 give up the fundamental in 32 of 32 (Appendix G)." | 92 | SUPPORTED | CL80 CLeightyFundFirst 64/64, CLeightyNtwoDropFund 32/32 | – |

**Appendix F**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| F.1 | Fig. 16 caption: "Rows 3–4 (added after the lock): distance q_k(t) to the code of the source state ... Pooled medians: q_k is 0.003 for the closure editors, 2.27 for C1, 1.07 for TFinv and 0.46 for CV-best, against a chord reference of 1.41." | 104 | SUPPORTED | CL35 CLthirtyfiveSrcCyc 0.003, SrcCOne 2.27, SrcInv 1.07, SrcCVbest 0.46, ChordRef 1.41 | All five values match. Status: "added after the lock" = descriptive. |

**Appendix G**

| # | sentence | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| G.1 | "a retained plane steps by (1−γ_k)I + γ_kΩ_k instead of Ω_k, with γ_k = v_k/(v_k+λ), so no ridge fit is exact: to first order in 1−γ_k each step falls (1−γ_k) sin θ_k behind the rotation and shrinks the plane's radius by the factor 1−(1−γ_k)(1−cos θ_k), which is exact on a Nyquist line (θ_k = π, no lag)" | 106 | SUPPORTED | algebra | Ridge gives B̂ = γ(Ω−I) on the plane. The eigenvalue ε + (1−ε)e^{iθ} (ε = 1−γ) has |λ|² = 1 − 2ε(1−ε)(1−cos θ) and arg ≈ θ − ε sin θ. At θ = π, \|2ε−1\| = 1−2ε exactly. The old text ("shrinks every retained plane by v_k/(v_k+λ)") was wrong; the new text is correct. |
| G.2 | "In our slot fits neither effect is visible (Table 38; descriptive): over the 64 S-RRR fits at ranks N−1 and N−2 in the 16 combinations of Figure 3, λ is at most 0.03% of v_1 and 1−γ_k at most 0.12% on every retained plane, the ordering gives up the fundamental first in 64 of them, as e_k alone does, and another plane would come first only for λ ≥ 0.18 v_1" | 106 | SUPPORTED | CL80 CLeightyFits 64, CLeightyCombos 16, CLeightyLamPctMax 0.0277 (up), CLeightyGammaPctMax 0.1129 (up), CLeightyFundFirst 64, CLeightyCritMin 0.1833 (down) | Every bound is rounded in the safe direction: "at most" rounded up, and the "only for λ ≥" threshold rounded down. "Not visible" is borne out: with 1−γ ≤ 0.0012, the lag over 2N steps is ≤ 0.03 rad, against a state spacing ≥ 0.52 rad. |
| G.3 | "at rank N−2 the fit's output span holds a share 0.55–0.80 of the fundamental's squared one-step change and at least 0.91 of every other plane's, so the real fits give up the fundamental in 32 of 32" | 106 | SUPPORTED | CL80 CLeightyRhoOneLo 0.547, RhoOneHi 0.803, RhoOtherMin 0.912 (down), NtwoDropFund 32 | "At least 0.91" is safe. The range end 0.547 prints as 0.55 (nearest rounding, inside a range rather than a bound). |
| G.4 | Table 38 (ridge table), caption and values: "rel: log10 of the relative ridge ..., λ = rel · tr C/dim; λ/v_1: largest over the four fits; ... γ_min: smallest (rounded down) ..." | 107 | UNSUPPORTED (caption formula only) | CL80 | The values are consistent with the ledger: max λ/v_1 = 2.8·10⁻⁴ (Gemma 2 mo) → 0.03%; min λ*/v_1 = 0.18 (Mistral wd) = CritMin; min γ_min = 0.9988 (Gemma 3 mo) ↔ 1−γ ≤ 0.12%; "1st" and "fit" = 1 in all 16 rows, so 64/64 and 32/32. The caption formula is wrong as printed: "rel" is defined as a log10, so "λ = rel · tr C/dim" gives a negative λ for the printed rel = −3. It should read λ = 10^rel · tr C/dim. |
| G.5 | "Added after the lock (descriptive): the distance to the source code q_k(t) = ‖P_k(h_t − c_w(x_0))‖/a_k ..." | 109 | SUPPORTED | CL35 | A rename only. The status is right. |

**Regenerated tables**

| # | item | page | verdict | ledger entry | reason |
|---|---|---|---|---|---|
| T.2 | = S1-7, Table 2 Gemma 2 month row | 5 | SUPPORTED | CLsixtyeightGtwoMonth | see S1-7 |
| T.9 | = S1-9, Table 9 "sections" column | 39–49 | STATUS | Table 9 | see S1-9 and the sample below |

#### Table 9 sample: sections column against where the claim is made (41 rows)

✓ = the printed sections match the text; ✗ = wrong or incomplete.

| claim | printed | made in (page) | | claim | printed | made in (page) | |
|---|---|---|---|---|---|---|---|
| CL1 | 1, 3, D | p. 2, p. 3, D.1 | ✓ | CL37 | 1, 2 | §2 p. 3 ("24 conditions removed or demoted"); §1 has no such sentence | ✗ |
| CL2 | 1, 3 | p. 2, p. 3 | ✓ | CL38 | A | §1 p. 2 and §2 p. 3 (101/22/72 of 195) | ✗ |
| CL3 | 3, D | p. 3 "a step counter", p. 61 | ✓ | CL39 | 3, 5, D | p. 3–4, p. 6 | ✓ |
| CL4 | 4, D | p. 5 | ✓ | CL42 | D | also §3 p. 3 "no one-way chain composes at any weight we tried (locked)" | ✗ (omits 3) |
| CL5 | 1, 4, D | p. 1–2, p. 5 | ✓ | CL45 | – | D.2 p. 66 (WL table); related Fig. 2 in §3 | ✗ |
| CL7 | 4 | p. 5 | ✓ | CL53 | 1, 4, 5, D | p. 2, p. 5, p. 7 | ✓ |
| CL8 | 5 | p. 6; also §1 p. 2 "running chains in latent space predicts most decoded outcomes" | ✗ (omits 1) | CL57 | 1, 4, D | p. 2, p. 6 | ✓ |
| CL9 | 1, 5 | p. 2, p. 6 | ✓ | CL59 | 1, 5, D | p. 2, p. 7 | ✓ |
| CL11 | 4, D | p. 5 | ✓ | CL60 | 1, 4, 5, D | p. 1, p. 5, p. 7 | ✓ |
| CL13 | 7, D | p. 8 | ✓ | CL66 | 1, 3, D | p. 2, p. 3 | ✓ |
| CL14 | 7, D | p. 8 | ✓ | CL67 | 4, D | p. 6 | ✓ |
| CL17 | 7, D | p. 8 | ✓ | CL70 | 4, 5, D | p. 6, p. 6–7 | ✓ |
| CL18 | 7, D | p. 8 | ✓ | CL72 | 2, D | p. 3 | ✓ |
| CL21 | 1, 3 | p. 2, p. 3 | ✓ | CL74 | 1, 3, D | p. 2, p. 4 | ✓ |
| CL24 | 3 | p. 3; also §4 p. 5 "at least 0.98 per seed on five further seeds" | ✗ (omits 4) | CL76 | 1, 4, D | p. 1, p. 5 | ✓ |
| CL28 | 7, D | D.1 Table 12 p. 60, G p. 108; §7 (p. 8) has no decode-and-re-encode statement | ✗ ("7") | CL77 | 4, D | p. 5–6, p. 92 | ✓ |
| CL29 | 1, 3, D | p. 2, p. 3, p. 60 | ✓ | CL78 | 5, D | p. 6 | ✓ |
| CL30 | 1, 3, D | p. 2, p. 3 | ✓ | CL79 | 3, D | p. 3 | ✓ |
| CL31 | 1, 4 | p. 2, p. 6 | ✓ | CL80 | 4, G | p. 5–6, p. 106; also D.10 p. 92 | ✗ (omits D) |
| CL33 | 3, D | p. 4 | ✓ | THEORY | – | App. C pp. 56–57 | ✗ |
| CL36 | 1, 5, D | p. 2, p. 6 | ✓ | | | | |

Result: 32 ✓, 9 ✗. R7c's examples are all fixed: CL9 "1, 5", CL78 "5, D", CL79 "3, D", CL11 "4, D", CL76 "1, 4, D".

## (c) Sentences still not SUPPORTED, ranked by how much they matter

1. **Table 9, "sections" column (pp. 39–49), STATUS.** p. 3 sends readers to this table ("Table 9 lists every claim with its
   status"), and p. 39 says the column gives "the sections that make it". Nine of the 41 sampled rows are wrong:
   - "CL28 Decode-and-re-encode reference (not a prediction). ... 7, D" (p. 42): Section 7 (p. 8) makes no such statement.
   - "CL37 Seventeen locked conditions were removed or demoted ... 1, 2" (p. 43): Section 1 does not make it.
   - "CL38 ... A" (p. 43): the counts are stated in Section 1 (p. 2, "of 195 decided tests, 101 went as we expected, 22 against
     our expectation, and 72 had none") and Section 2 (p. 3).
   - "CL45 ... –" (p. 43): the claim is made in D.2 (p. 66, WL).
   - "THEORY Numerical checks of Propositions 1-3 and Remark 1 (seventh round). ... –" (p. 49): the checks are reported in App. C
     (pp. 56–57). The row's statement also predates the Remark 2 check that the ledger now holds.
   - CL8 "5" omits 1; CL24 "3" omits 4; CL42 "D" omits 3; CL80 "4, G" omits D (p. 92).

   Fix: derive the column from where the text states each claim, or add the missing \claim tags.
2. **Table 38 caption (p. 107), UNSUPPORTED as printed (typo level).** "rel: log10 of the relative ridge chosen on the inner
   split, the same at both ranks (plus/minus where they differ), λ = rel · tr C/ dim". With rel = −3, as printed in the table, this
   gives a negative λ. Fix: "λ = 10^rel · tr C/dim". The table values themselves agree with CL80.

No other sentence in either set remains SCOPE, STATUS or UNSUPPORTED. Every bound in the changed text is rounded in the safe
direction:

| printed | ledger value | rounding |
|---|---|---|
| at most 0.03% | 0.0277 | up |
| at most 0.12% | 0.1129 | up |
| only for λ ≥ 0.18 v_1 | 0.1833 | down |
| at least 0.91 | 0.912 | down |
| γ_min "rounded down" 0.9988 | – | consistent with 0.12% |

The range "0.55–0.80" prints its lower end 0.547 to the nearest digit, which is acceptable because it is a range, not a bound.

## Further findings (outside the two sets; not counted)

- **F1. Table 9 row CL38 (p. 43), UNSUPPORTED.** The row reads "the plan at the lock named the winner as its prediction in
  some, the loser in others, and no favourite in most." The ledger (CLthirtyeightDecided 195, AsExpected 101, Against 22,
  None 72) and pp. 2–3 give no expectation in 72 of 195 (37%), and the plan named the winner in 101. The word "most" is
  contradicted, apparently a stale ledger text.
- **F2. Table 9 row CL37 (p. 43), STATUS (stale).** The row reads "Seventeen locked conditions were removed or demoted before or
  at the lock". p. 3 says "the 24 conditions removed or demoted" (CLthirtysevenDemotedAll 24). The 17 are the tenth-round
  subset; the row does not say so.
- **F3. Table 9 row CL35 (p. 43), STATUS (stale notation).** The row reads "the distance to the source code s_k was added after
  the lock". The paper renamed this quantity q_k (pp. 53, 104, 109), and s_k is the one-step change of Section 4.
- **F4. Table 9 row CL76 (p. 48), SCOPE.** The row reads "the fitted slot operators show the same rank threshold in every
  combination". Under the nearest readout, Gemma 3 does not compose at N−1 (0.86 and 0.84, Table 29; p. 5 now says "all but
  Gemma 3"). The ledger's CLseventysixNoneAgree is 16 (of 18 runs).
- **F5. D.10, p. 92, SCOPE.** p. 5 now says "for the vote readout see Appendix D.10". D.10 says: "at rank N−1 both compose in
  16 of the 18 runs ...; on Gemma 3 the latent readouts reach only 0.84–0.95 where decoding reaches 1". Under the vote readout,
  Gemma 3 composes at N−1 (0.95 and 0.92 ≥ 0.90; Table 29), so the vote readout composes in 18 of 18. T5Gemma month reaches
  0.53 at N−3 under the vote readout. Neither fact is stated in words, and the destination of the new pointer reads as if no
  latent readout composes on Gemma 3.
- **F6. p. 6, unchanged sentence.** "A simulation of non-ideal codes composes below N−1 in 8 of these combinations ... which puts
  the threshold at N−1 in 12". "These combinations" are the 14 of CL75/CL77. The inserted sentence about the 32 fits (16
  combinations) now stands between this sentence and that antecedent, so "these" can be misread. Low importance.
- **Resolved from R7c:** "non-CE cells" (now defined by its wording; S1-10); the Remark 2 cut-plane check now has a ledger record
  (THEORY CLtheoryRtwo*); Table 9 now prints section numbers, not source-file numbers (residual rows in (c)1).
