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
