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
