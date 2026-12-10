# 第七轮审稿（R7）

## 概要

- **对象**：`cc/round23` 上 B76 编译出的 PDF（提交 33c09e5，tectonic，107 页）。
- **方式**：按 LEAD_ROUND23 第 4 节 B77，派三个冷启动的 general-purpose 子代理，三者都没看过写作过程：
  - 审稿；
  - 数学；
  - 论断审计。
- **材料**：会话 scratchpad `round7/` 下的副本：
  - `paper.pdf`，以及 pypdf 逐页提取的 `text/page_NNN.txt`；
  - 台账 `claims.yaml`、`numbers.tex`、`predictions_all.json`；
  - `RULES.md`、各自的 `REQ_*.md`、作业模板 `run.slurm`。
- **约束**：
  - 不打开 `round7/` 以外的文件，不看计划、报告、LEAD_ROUND* 和 DECISIONS，不用 git；
  - Python 只能写成脚本，经 sbatch + srun 运行，脚本开头有 SLURM 断言；
  - 不装包，不改论文，只写 `round7/work/<角色>/`。
- **合规核对**（我核对过）：
  - 三个子代理都自报没有在登录节点运行任何以 python 开头的命令，也没有打开 `round7/` 以外的文件。
  - 只有数学子代理跑了 Python：作业 78982–78985，defq 上 srun 运行，均 COMPLETED；两份脚本开头都有断言。
  - `round7/` 下没有 venv、site-packages 或 wheel；报告中没有绝对路径。
- **限制**：
  - 集群没有 PDF 光栅化工具（pdftoppm），Read 工具无法显示 PDF 页面。三个子代理都只能从提取的文字、图注和附录表格判断图的内容。
  - 公式也只能从提取文字读取。
- **照录**：下面三份报告是子代理写成的文件，原文照录，未改一字。
- **抽查**：论断审计的两条 UNSUPPORTED 我对照台账核对过，都成立：
  1. p. 3 "the 17 conditions removed or demoted"：CL37 的 17 是第十轮时的计数，`predictions_all.json` 中现在有 24 条 demoted。
  2. p. 6 "held everywhere … 7 of its 8 alternating ones"：句子自相矛盾，原文如此。
  - 其余意见未逐条复核。

## 结论

- **审稿**：5/10，把握度 4/5（第六轮为 6/10，4/5）。
  - **主要意见**（每条附原文）：
    1. **decoder-only 的锁定检验写得过于有利。**
       - p. 4 "Every locked test of these units held in 5 of the combinations; the two exceptions are finer predictions of Section 4"。
       - 表 3 只标出 DO5 的移除。Gemma 3 month 的 DO1a 与若干 DO2 交替条件也在预检中被移除，表中没有标出。
    2. **任务过于玩具化**："a single-token cyclic attribute of a sentence (a weekday, a month)"（p. 1）；"our results do not transfer to them directly"（p. 8）。
    3. **N−1 的解释说过头。**
       - 摘要说 "as an exact step on their harmonic code must"（p. 1），结论说 "at the rank its harmonic code requires"（p. 8），而 p. 5 写着 "The bound alone does not force it"。
       - "On these codes no direction of S is weak enough to leave unmoved"（p. 5）没有限定语。
    4. **摘要过度概括。** "composes over ten cycles wherever we fitted it"（p. 1），而正文是 "all 16 of its one-way units to 10N, and 7 of its 8 alternating ones to 4N"（p. 6）。
    5. **正文离不开附录。**
       - "the first-order account of Remark 1 failed its locked tests"（p. 7），但 Remark 1 不在正文；
       - "the base operator (Appendix G)"（p. 3）在正文中没有定义；
       - H-ms、CV-best、TFcyc、DO2/DO3 等标签未定义。
  - **五个问题**：
    - (1) 论断 1 在正文中有充分支撑，论断 2、3 依赖附录。
    - (2) N−1 一段如实标为事后的描述性结果，但该段末句以及摘要、结论的措辞（"must"、"requires"）说过头。
    - (3) 与等变表示、群同态、Koopman/DMD、顺序编辑的区别只有一句话，Koopman 文献没有讨论。
    - (4) 表 3 的数字与正文一致，但 p. 4 那句有误导。
    - (5) 篇幅、匿名合规，两份声明齐全。附录中有内部路径（如 "composability_mechanisms_v4"、"paper/scripts/d_accept.py"），不能识别身份，但建议删去；AI Disclosure 指向的 "Section 2" 不对。
- **数学**：所有命题都正确，证明中没有错误步骤、常数或下标。
  - 正文命题 1：正确。
  - 附录 C 命题 1、2、3：正确。
  - 附注 1：作为恒等式正确。
  - 问题都出在正文对命题的使用上：
    1. **p. 5 引用命题 2 的那句**："retains the fundamental least"。命题 2 只在基频的每维能量最小时成立（命题 2(c)）。1/k 模拟恰好相反，而且该句所在的是全 token 那一段，命题 2 只对 slot-only 拟合证明过。
    2. **p. 5 秩 N−2 的说法**："leaves one direction of S unmoved"。
       - 秩 N−2 的最优拟合是切开基频平面，不是冻结一个方向，而且不唯一。
       - 数值例子：N = 12、等幅的理想码上，秩 N−3 从 12/12 个起点组合，秩 N−2 只从 4–6/12 个组合。
       - 这可以解释附录 p. 88 没有分析的不单调现象。
    3. **p. 102 的岭参数**："the reduced-rank regression of Proposition 2 (for λ→0)"。λ > 0 时平面按 e_k·v_k/(v_k+λ) 排序，被丢的平面可能从基频变成第 3 个平面。
    4. **p. 6 "as Proposition 3 predicts"**：只在其权重条件 (c)、(e) 下成立。
    5. **p. 5 的记号**：P_S 未定义；"rotation" 只对理想码成立。若改成"凡有精确仿射后继映射的码"，界可用一行特征值论证在真实码上严格成立。
    6. **p. 56 附注 1 的适用范围**："valid while t‖B±‖≪1"。在所述假设下公式对所有 t 都精确，所以这个一阶限制指的误差模型没有写出来。
    7. **p. 54（小问题）**：最小化解保留的那条直线是投影得到的，不是旋转，而且不唯一。
- **论断审计**：167 行，SUPPORTED 118，SCOPE 34，STATUS 10，UNSUPPORTED 5。
  - 所有印出的小数都与 `numbers.tex` 一致，界值的舍入方向全部安全。
  - 问题都在范围与状态，排序如下：
    1. "flags every instruction write"（p. 1、p. 6）：label-target 编辑器只在 2/18 格被标出，热启动的 C1 的 D = 0。UNSUPPORTED。
    2. p. 4 "held in 5 of the combinations"：其中两组靠预检移除失败的条件才成立；把所有条件都算上是 3/7。
    3. 摘要的三处过度概括："every editor form … we tried"、"wherever we fitted it"、"learned state writes keep one-way chains"。
    4. p. 6 "held everywhere … 7 of its 8"：自相矛盾。UNSUPPORTED。
    5. "all 18 model–domain combinations"：把 Mistral 算了两次（有无控制 token），去重后是 16 个。
    6. 协议描述过时：
       - "the last six rounds" 应为七轮；
       - "17 conditions removed or demoted" 台账中为 24 条；
       - AI Disclosure 指向的 "Section 2" 不对。
       - 前两项判为 UNSUPPORTED。
    7. p. 7 "the freeze test … fails on T5Gemma"：锁定的 v8 检验其实成立，失败的是锁定前移除的条件。9B–9B 照锁定时的定义是 6 项中 5 项成立，正文写 4 项。
    8. p. 6 "0.931 … against 0.630 … (locked)"：这是后来重新汇总的数字，锁定时 BART 为 0.922 对 0.583。
    9. "cosines up to 0.45"：只覆盖 BART 与 T5Gemma；Gemma 3 为 0.65 和 0.80，Mistral 为 0.50。
    10–12. 若干处省略了单向链的失败、状态标签缺失或标错，以及较小的夸大。详见下文审计报告 (c)。

---

# Part A - Review (reviewer sub-agent, verbatim)

# Review: "Decodable Is Not Composable: When Can Latent Edits Be Chained?"

Materials used: `paper.pdf` via the extracted page texts (`text/page_NNN.txt`; the PDF renderer was not available, so figures and
tables were read from their extracted text), plus `numbers.tex` and `claims.yaml` only to check two printed numbers. I read
pp. 1-10 in full. I opened appendix pages only where a question needed them, and say so at each place: Appendix A
(pp. 26-27, 38), Appendix B (p. 13), Table 10 (p. 45), Appendix D.10 (pp. 87-90), D.11 (p. 91), Appendix E (pp. 94-95) and
Appendix G (p. 102). Ligatures in quotes are written out ("fi" for the ligature). Line-break hyphens are joined.

## Summary

The paper asks whether an edit of a frozen model's internal representation, once accepted because the edited representation
decodes correctly, can be applied to its own output again: k applications should move the represented variable by k steps.
The test bed is a single-token cyclic attribute (weekday, month, hour, compass, ...) in template sentences that frozen
encoder-decoder models (BART-base, T5Gemma 2B-2B, with 9B-9B and smaller sizes as checks) reconstruct. A secondary test bed is
the residual stream of four decoder-only models (Gemma 2 2B, Gemma 3 12B, Mistral-Small 24B, Qwen3 32B) asked to repeat a
sentence. Edits are scored by decoding after every step of a chain. The paper makes three claims (p. 1):

1. *Decoder-trained edits write instructions.* A rank-16 affine editor trained on the target sentence's cross-entropy (C1)
   is perfect after one step and fails at the second in every world (R2 = 0.00, n = 480, Table 1). A readout of the edited slot
   still reports the source state. The decoder executes a nearly constant "instruction" instead of reading a new state. The
   same holds across editor forms (LoReFT, full-rank, MLP, vector; Table 2), write locations (Figure 2), unrolled training
   (a "step counter", Figure 4a), closure, inversion and probe constraints, and the decoder-only models (Table 3).
2. *What composes is a write of the state.* A closed-form reduced-rank-regression step fitted on clean slot encodings
   (S-RRR) composes from rank N-1. It fails at N-2 in all 18 model-domain combinations, decoded or replayed in latent space
   (Figure 3). Proposition 1 shows that an exact step needs rank >= dim S = N-1. A post-hoc simulation using the measured
   harmonic amplitude spectrum places the threshold at N-1 in 12 of 14 combinations. Editors trained towards the next state's
   encoding (C3, C3-U4) keep one-way chains, but many lose alternating or longer chains.
3. *Short checks screen but do not certify.* The step-1 disagreement D between slot readout and decoded output separates
   decoder-trained from state-supervised editors perfectly (Figure 4b), but most passing units do not compose. Latent chain
   replay predicts decoded outcomes for 0.931/0.959 of (world, cell) pairs, mostly at the cell level. Chains of 2N steps miss
   failures at 4N-10N (Figure 5).

The work ran in 16 self-locked rounds. The paper reports 195 decided tests: 101 as expected, 22 against, 72 without an
expectation.

## Strengths

- **A clear, useful negative result.** "One decoded step does not certify composition" (p. 3) is well demonstrated. C1 and
  RRR-16 share the same form and both pass the one-step test, yet one fails at k = 2 (R2 = 0.00 vs. 1.00, Table 1). This is
  a clean, reproducible failure of a common acceptance criterion.
- **The mechanism is checked from several sides.** Writes are nearly source-independent ("median cosine 0.986", p. 3). Probes
  and the readout read the source state. More than 0.98 of the slot-restricted write lies off the span of the clean codes.
  The constant-vector impossibility argument ("the increments c(x+1) - c(x) of a state code sum to zero over a cycle, while a
  constant b != 0 sums to N b", p. 3) is simple and correct.
- **Unusual transparency about protocol and failures.** The paper reports verdicts against its own expectations (22),
  removed conditions (17), reused worlds, and the limits of the self-administered lock ("The lock is ours, not an external
  registry's", p. 3). Intervals are world-clustered. The paper shows that seed resampling widens them a lot (p. 2).
- **Breadth of ablations within the toy setting.** The ablations cover editor families, write locations, constraints,
  probe targets, warm starts, number words without a cycle, WikiText sentences, a 9B-9B model, beam search and four
  decoder-only models.
- **Actionable advice.** "test chains as they will be used" (p. 8), with a cheap pre-filter (D) and a ranking screen (latent
  replay) whose limits are stated.

## Weaknesses (most serious first)

**W1. The toy setting is far from the motivating systems, and the paper says its results do not transfer.** The abstract and
introduction motivate the work with "latent reasoning or models that exchange key-value caches" and encrypted computation
(p. 1). The evidence, however, is "a single-token cyclic attribute of a sentence (a weekday, a month) that a frozen
encoder-decoder model reconstructs" (p. 1), and the conclusion concedes "our results do not transfer to them directly"
(p. 8). The one step towards realistic edits failed: "edits that must look content up elsewhere in the sentence did not
compose: a two-layer attention editor ... decays by 100 steps on all eight seeds (R100 = 0.01), even given oracle routing"
(p. 8). Also, "States are single tokens, and natural text covers months only" (p. 8). The main remedy, "a target that
encodes the next state, needed only in training" (p. 7), requires the encoder's clean encoding of the target sentence. That
is easy for a template slot and unclear for a latent-reasoning step. Appendix E (p. 94; opened for Q3) adds that
"Decoding and re-encoding after every step therefore composes trivially when decoding is allowed". So the problem exists
only in the undecoded setting, and the paper never instantiates that setting. The ICML audience will want at least one
experiment in a real latent pipeline (e.g. a continuous-thought or cache-passing setup) or on multi-token attributes.

**W2. The decoder-only results are reported more favourably than the locked record allows.** On p. 4 the text says:
"Every locked test of these units held in 5 of the combinations; the two exceptions are finer predictions of Section 4".
Table 3 (p. 4) marks two of these "5" as ✓ but footnotes "†DO5 removed by the pre-check before decoding". DO5 is the
state-supervised (C3-U4) test, "median one-way R2N >= 0.95" (Appendix A, p. 38). The ledger shows that on Gemma 3 weekday,
which Table 3 counts as "✓†", DO5 was "dropped before the lock (dev prediction 0.094; decoded 0.875 (seeds 0.481, 0.875,
1.000))" (p. 26). Under its own rule (0.875 < 0.95), DO5 would have failed. On Gemma 3 month, DO5 decoded "0.000 (seeds 0.000,
0.000, 0.456)" (p. 26), and DO1a was also "dropped before the lock" there (p. 26), which Table 3 does not mark. For Mistral
weekday and Gemma 3 weekday, "DO2 F{1} alternating" was "dropped before the lock" (pp. 26-27), yet Table 3 shows a plain ✓
for Mistral weekday. The pre-check rule ("Conditions the dev latent pre-check puts on the other side are removed before the
lock", p. 38) removes exactly the conditions predicted to fail, which biases "held" counts upward. It also means the paper's
second main claim, "What composes is a write of the state", is untested as a locked prediction on the model family where the
learned state writer does worst: Table 3 shows 1/3 and 0/3 composing seeds on Gemma 3. To its credit, the text does report
"keeps one-way chains in 13 of its 21 seeds" (p. 4). However, "the two exceptions are finer predictions" frames the outcome as
better than it is.

**W3. The rank N-1 explanation is stated more strongly than the evidence.** The abstract says the step "needs rank N-1 for
N states, as an exact step on their harmonic code must" (p. 1). The conclusion says "at the rank its harmonic code requires"
(p. 8). Yet the paper itself says "The bound alone does not force it" (p. 5): a 90% composition criterion is not an exact
step, and a simulation with 1/k amplitudes "composes below N-1 in 8 of 14 combinations" (p. 5). The supporting explanation is
post hoc (correctly labelled, see Q2), but its last sentence is unhedged: "On these codes no direction of S is weak enough to
leave unmoved" (p. 5). The appendix version is hedged, "As far as this simulation goes" (p. 88; opened for Q2). It also says
the simulation "misses something about those codes beyond their amplitudes" for Gemma 3 (p. 88). Finally, it reports that a
flat spectrum, the extreme case of "no weak direction", reproduces the threshold in only 7 of 14 combinations and is "not
monotone in rank ... we have not analysed this" (p. 88). That last fact cuts against the intuitive account the main text
gives, and the main text does not mention it.

The theory itself is elementary. Proposition 1 is the statement that a map moving N affinely independent points needs rank
N-1 ("N-1 is also simply the dimension of the affine span of N points in general position", p. 5). The paper also offers a
second account of the threshold (Proposition 2: "a least-squares fit keeps directions in order of their one-step energy and
so retains the fundamental least", p. 5; Proposition 3: freezing the fundamental breaks one-way chains) and does not
reconcile it with the amplitude-spread account.

**W4. The abstract over-generalises the closed-form result.** The abstract says "the exact closed-form step on the
attribute's token composes over ten cycles wherever we fitted it" (p. 1). The body is narrower: "all 16 of its one-way units
to 10N, and 7 of its 8 alternating ones to 4N" (p. 6). The intro's "at rank N-1 it held on every one-way chain over ten
cycles" (p. 1) is correctly qualified. The fits span "all 18 model-domain combinations" (p. 5), but only 16 units were tested
to 10N. In latent replay, "Gemma 3 stays below 90%" (Figure 3 caption, p. 5). "Exact" is also a misnomer for a least-squares
fit that composes at a 90% criterion. The conclusion repeats the over-generalisation ("held over ten cycles", p. 8) without
"one-way".

**W5. The main text is not self-contained and is very dense.** Several items are referenced but never defined in pp. 1-8:
- "the first-order account of Remark 1 failed its locked tests" (p. 7). Remark 1 is never stated in the main text.
- "as does the base operator (Appendix G)" (p. 3). The base operator is RRR-16 itself in most cases (Appendix G, p. 102), so
  the sentence reads as a separate result. "base operator" is also a legend entry in Figure 5.
- Hypothesis labels in Table 1 ("H-ms", "H-cancel", "H-state-aware", "H-objective", "H-shortcut").
- Editor names in Table 2 ("CV-best", "TFcyc", "TFinv").
- Test ids in Table 3 ("DO2", "DO3").
- "egoside" (p. 2).

The reader must also juggle many different denominators: "33 of the 167" (p. 1), "12 of the 97 seed-cells ... 25 of the 42"
(p. 6), "36 of 199", "29 of 79" (p. 6), "92 of the 157", "250 of the 349" (p. 6), "61 state-supervised editors" (p. 6).
Units are sometimes cells, sometimes seed-cells, sometimes per path. Almost every paragraph defers to an appendix table
(Tables 5, 8, 10, 13, 14, 25, 31, 33, 34, 35; Figures 9, 15). A 107-page paper with a dense 8-page front matter is hard to
review. Much of the "Started from a state write" paragraph (p. 4: "10 of the 20 verdicts went against our expectation;
Appendices D.4 and D.5") cannot be assessed from the main text at all.

**W6. The self-locked, adaptive protocol supports less than "confirmatory" suggests.** The abstract says "Every confirmatory
test was locked before decoding, over 16 rounds" (p. 1). However, "each [round was] planned after the previous round's
results", "the last six rounds reused earlier rounds' worlds", and the lock "does not protect the choice of what to test
next" (p. 3). The paper also lists "the 17 conditions removed or demoted before or at their lock, and the units whose dev
chains were decoded before a lock" (p. 3). The AI Disclosure adds "(two re-analyses of earlier chains aside; Section 2)"
(p. 8), but Section 2 does not describe two re-analyses. They are in Appendix B (p. 13: "Its two re-analyses ... ran on chains
whose decoded outcomes were already known"; opened to check this reference). Appendix B also says that for the label-target
and target-free editors "the dev chains ... were decoded before the lock, and every confirmation verdict equals its dev
verdict, so these units replicate dev results rather than test fresh predictions" (p. 13). The headline count "101 went as we
expected, 22 against our expectation, and 72 had none" (p. 2) is hard to interpret. It mixes tests of very different weight,
and with 195 tests decided under thresholds the authors chose, a reader cannot tell what share is confirmatory in a
meaningful sense. The honesty is commendable. The rhetorical weight placed on the lock is too high.

**W7. Few seeds, and part of the mechanism evidence is exploratory.**
- On seeds: "The main trained-editor results rest on eight seeds in 3 combinations, the rest mostly on three and some on one"
  (p. 8). Pooled intervals understate uncertainty: "0.80 on the minus path of Table 1: [0.77, 0.83] against [0.49, 1.00]"
  (p. 2).
- On the instruction mechanism: the cosine evidence is "exploratory" (p. 3), and the explanation is "an interpretation; the
  measurements above are exploratory" (p. 3).
- On the probe and readout evidence: it is shown for one combination ("in 160 of 160 worlds (BART weekday)", p. 3).
- On circularity: the readout behind D is "a vote model over the harmonic planes ... calibrated once on decoded dev probes"
  (p. 3). D therefore inherits the harmonic account it is used to support.

**W8. The positioning against neighbouring areas is thin (details under Q3).** Each area gets one clause (p. 7). The
paper misses the closest prior points:
- The S-RRR step is a reduced-rank linear operator fitted on snapshot pairs, essentially dynamic-mode decomposition.
- That one-step-trained predictors do not iterate (and that multi-step losses fix this inside the horizon only) is standard
  in learned dynamics.
- Off-subspace interventions that change outputs through a dormant pathway are known as interpretability illusions.
- Multi-hop or ripple-effect evaluation exists in knowledge editing.

**W9. Smaller inconsistencies.**
- "D >= 0.83" (p. 4) cannot be read off Table 3, whose smallest C1 entry is ".84" (seed median).
- "keeps one-way chains in 13 of its 21 seeds" (p. 4) uses "seeds with R2N >= 0.95" (Table 3 caption), while "composes" is
  defined as "at least 90%" (p. 2).
- The intro's "33 of the 167 that compose over two cycles fail within four (locked)" (p. 1) omits that this verdict was
  "mixed, against our expectation" (p. 6).
- Appendix text contains internal code paths ("paper/scripts/d_accept.py", "composability_mechanisms_v4", p. 45;
  "generated/latent_replay.json", p. 88) that point to material a reviewer does not have.

## Questions for the authors

1. If the DO5 condition had not been removed by the pre-check, what would the decoder-only verdicts be per combination?
   Please confirm that Gemma 3 weekday (decoded seed median 0.875 < 0.95) would then not count among the "5 of the
   combinations" (p. 4). Why does Table 3 not mark the removed DO1a on Gemma 3 month or the removed DO2 alternating condition
   on Mistral and Gemma 3 weekday?
2. Can you show any experiment in a system that actually passes latents on (continuous-thought reasoning, KV-cache exchange)?
   Or at least on multi-token or non-template attributes, where clean next-state encodings are not given for free?
3. Proposition 1 assumes one mean µ. Your worlds have world-specific means (Appendix D.10 reports large in-span world offsets
   on Gemma 3). How does a single shared affine map compose there, and what does that imply for the theory's scope?
4. Please reconcile the two accounts of the threshold: the Proposition 2/3 ordering (the fundamental is retained least) and
   the amplitude-spread simulation. Why does a flat spectrum, which has no weak plane, compose below N-1 for N = 12?
5. Does projecting a C1 (decoder-trained) write onto the span S, as SS-P does for C3-U4, turn it into a state write? If not,
   what does the projected write do?
6. How much of D's separation depends on the plane vote model? Do the results hold with a readout that is not built on the
   harmonic decomposition (e.g. nearest clean code only)?
7. How does S-RRR relate to (reduced-rank) DMD on a periodic orbit? Is the rank N-1 threshold more than the number of
   non-trivial Koopman eigenfunctions of a period-N orbit?

## Score and confidence

**Score: 5 / 10 (borderline; leaning reject at ICML).** The core negative result is solid and the protocol is unusually
transparent. However, the setting is narrow and admittedly does not transfer to the motivating systems. The theory is
elementary, the main text overstates the rank account and the decoder-only replication, and the paper is very hard to read
without its 100 pages of appendix.

**Confidence: 4 / 5.** I read the main text in full and checked the decoder-only and rank-threshold claims against the
appendix ledger. I did not verify the code or rerun anything.

---

## Answers to the five questions

### 1. Are the three main claims supported in the main text, and can a reader follow them without the appendices?

**Claim 1 (decoder-trained edits write instructions).** Largely yes. Table 1 (p. 4) gives C1 at R1 = 1.00 and R2N = 0.00 on
both backbones, n = 480. Table 2 covers editor forms, Figure 2 write locations, Figure 4a the unrolled step counter, and the
text on p. 3 gives the probe and readout evidence ("reads the edited slot as the source state (median accuracy 1.00)").

Three gaps remain:
- The mechanism evidence is "exploratory" (p. 3), and the readout evidence covers one combination ("BART weekday", p. 3).
- Several sub-claims carry only a word in the main text. The probe-target editors get "R2N = 0.00; locked" (p. 3). "A norm
  penalty, input noise and training on several templates leave R2 <= 0.02" (p. 3) has no table.
- "No editor form, write location, training horizon, algebraic constraint or probe label that we tried changes this"
  (p. 1) is followable only through Table 2 plus prose. The named editors CV-best, TFcyc and TFinv are not defined in the main
  text.

**Claim 2 (what composes is a write of the state).** Partly. The closed-form part is supported in the main text: Figure 3 for
the rank threshold, Figure 5 for 10N, Proposition 1. The learned-editor part has three problems:
- It rests on many unconnected counts with no main-text table: "12 of the 97 seed-cells", "25 of the 42" (p. 6), "33 of the
  167" (p. 1).
- The "why N-1" explanation needs Appendix D.10.
- The paragraph "Started from a state write" (p. 4) is entirely deferred to Appendices D.4/D.5.

The decoder-only part is weaker than it reads (see Q4): the C3-U4 composition test was removed in 3 of 7 combinations.

**Claim 3 (short checks screen but do not certify).** Supported by Figure 4b and Figure 5. However, the latent-screen
evidence is mostly numbers in the text ("0.931", "0.959", "0.005-0.055", "AUC 0.89") with the support in appendix "Table 35"
and "Figure 15". The non-certification count "250 of the 349" is in "Table 31" (p. 6).

**Missing from the main text:**
- Remark 1, which is cited ("the first-order account of Remark 1 failed its locked tests", p. 7).
- Statements of Propositions 2 and 3.
- A definition of "base operator" (p. 3, Figure 5).
- The meaning of the hypothesis labels (Table 1) and test ids (Table 3).
- One consolidated table of the learned-editor long-chain and alternating counts.

### 2. Is the "why N-1" paragraph (Section 4) honestly labelled as post hoc and descriptive? Does anything say more than the evidence?

**Labelling.** Yes, the key sentence is honestly labelled: "with them the simulation puts the threshold exactly at N-1 in 12
combinations, all but Gemma 3, whose codes it does not capture at any rank (descriptive, measured after the first simulation
missed; Appendix D.10)" (p. 5). The preceding sentence also discloses the miss: "With harmonic amplitudes that decay as 1/k,
a simulation of non-ideal codes composes below N-1 in 8 of 14 combinations" (p. 5). Appendix D.10, which I opened for this
question, is explicit: "after the simulation above had missed the threshold; this check is post hoc" (p. 88). The numbers
match (Table 30(c): "4 of 14", "7 of 14", "12 of 14", p. 90).

**Sentences that say more than the evidence supports:**
- "On these codes no direction of S is weak enough to leave unmoved." (p. 5). This is stated as fact, without the appendix's
  hedge "As far as this simulation goes" (p. 88). It does not hold for the 2 Gemma 3 combinations the simulation cannot
  capture. It also sits awkwardly with the unreported flat-spectrum result (7 of 14, non-monotone in rank, "we have not
  analysed this", p. 88).
- "so the threshold belongs to the operators on these codes, not to the decoder" (p. 5). This is fine for the failure at N-2.
  At N-1, Gemma 3 does not compose in latent space under the nearest-code readout ("in latent space Gemma 3 stays below 90%",
  Figure 3 caption).
- Abstract: "needs rank N-1 for N states, as an exact step on their harmonic code must" (p. 1). This presents the threshold as
  forced by the bound, which p. 5 denies ("The bound alone does not force it").
- Conclusion: "at the rank its harmonic code requires" (p. 8). Same issue.
- Intro: "composes from rank N-1, the least an exact step on such a code needs" (p. 1). This is literally correct about
  exact steps, but invites the same reading.
- Figure 3 title: "The rank threshold is already there without the decoder." (p. 5). This is mostly right, with the Gemma 3
  caveat in the caption.

### 3. Novelty against equivariant representations, group homomorphisms, Koopman operators and sequential editing

The only main-text positioning is one sentence per area on pp. 6-7. Appendix E (pp. 94-95, opened for this question) adds
detail on editing and composition but nothing more on equivariance or Koopman.

**Equivariant representations.** The paper says equivariant learning "asks a learned representation to carry group actions
faithfully (Higgins et al., 2018; ...)" while "our representations are fixed by a frozen model, and we ask which edits act on
them as the cyclic group does" (p. 7). The contribution is therefore empirical: whether frozen LM codes admit a linear Z_N
action, and whether trained editors find it. An equivariance reviewer would object that the theory is textbook
representation theory. The "harmonic planes" are the real irreducible components of the regular representation of Z_N, and
the rank N-1 bound is the dimension of the regular representation minus the trivial one. Proposition 1 adds little beyond
this.

**Group homomorphisms (Keurti et al., 2023).** These learn representations in which observed transitions act as group
elements. Here the representation is frozen and the action is fitted. The distinction is stated (p. 7), but a reviewer would
ask why not fit a homomorphism-style operator ρ(g) with ρ(g)^N = I as a constraint. The closure constraints (TFcyc) come
close, but the paper reports them only as decoder-trained failures.

**Koopman operators.** One sentence, contrasted by "our representations are fixed" (p. 7). A Koopman/DMD reviewer would
object most strongly, on two points:
- S-RRR, a reduced-rank linear map fitted on pairs (E(x), E(x+1)), is essentially DMD on a period-N orbit, and the rank
  threshold is the number of non-trivial eigenfunctions.
- That one-step fitting does not guarantee stable iteration, and that multi-step losses help only within the horizon (the
  paper's "step counter", p. 3), are well-known facts about learned dynamics (compounding error, multi-step prediction
  losses, as in Lusch et al. themselves).

The paper does not engage with this literature.

**Sequential (model/knowledge) editing.** The paper says "sequential weight edits interfere with one another (Gupta et al.,
2024; Fang et al., 2025); we apply one edit to its own output" (pp. 6-7). The distinction (self-composition vs. interference
between different edits) is clear. An editing reviewer would note three things:
- The paper edits activations, not weights, so the comparison is loose.
- The closest editing notion of composition (multi-hop or ripple-effect consistency after an edit) is not discussed.
- The paper should cite prior evidence that off-subspace activation patches can change outputs without moving the variable
  (interpretability illusions), which is close to the "instruction write". Function vectors are cited (p. 6).

**Overall.** The contribution relative to each area (frozen representations, self-composition of activation edits, the
instruction/state distinction) can be inferred, but it is stated only in one-clause contrasts. The theoretical part is not
novel relative to equivariance or Koopman theory.

### 4. Does Table 3 support what the main text says about decoder-only models?

I checked each sentence against Table 3 (p. 4). For the removed conditions, I also opened the Appendix A ledger (pp. 26-27,
38).

- **"in the residual stream of four decoder-only models" (abstract, p. 1).** Supported: Gemma 2, Gemma 3, Mistral, Qwen3.
- **"No editor form ... changes this, and neither do four decoder-only models" (p. 1).** Supported for C1: R2N = .00 in
  every row.
- **"fails one rank below in all 18 model-domain combinations, decoded or replayed in latent space" (p. 1 and p. 5).**
  Supported for the decoder-only rows: N-2 values .14, .00, .03, .07, .07, .03, .04, .07, all <= 0.20. Note that the count
  of 18 includes the descriptive Gemma 2 month row.
- **"the decoder-trained slot editor writes an instruction in all 7 model-domain combinations (R2N = 0.00, D >= 0.83)"
  (p. 4).** Supported in substance: R2N .00 everywhere, and D .84-1.00. The "0.83" is not visible in the table, whose
  smallest seed median is .84. "7" correctly excludes the descriptive Gemma 2 month row (marked ∗).
- **"the readout agrees with decoding (0.88-0.99 against 0.47-0.67 naive)" (p. 4).** Supported: .88-.99 and .47-.67.
- **"the state-supervised slot editor keeps one-way chains in 13 of its 21 seeds" (p. 4).** Supported arithmetically:
  3+1+0+3+2+2+2 = 13 over the seven locked rows. The criterion is R2N >= 0.95 (caption), not the paper's 90% "composes"
  definition. The sentence also understates that on Gemma 3 month no seed composes (0/3) and on Gemma 3 weekday one does
  (1/3).
- **"Every locked test of these units held in 5 of the combinations; the two exceptions are finer predictions of Section 4,
  the order of the plane spectrum on Gemma 3 month and the freeze signature on Mistral month" (p. 4).** Literally consistent
  with the table: five ✓, with "DO3" on Gemma 3 month and "DO2" on Mistral month. But it is not supported in the sense a
  reader takes it, for three reasons:
  - One of the five ✓ (Gemma 3 weekday, "✓†") had its C3-U4 test DO5 removed by the pre-check. Its decoded value
    (0.875, p. 26) fails the locked rule ">= 0.95" (p. 38).
  - The removed DO1a on Gemma 3 month and the removed DO2 alternating condition on Mistral and Gemma 3 weekday (pp. 26-27)
    are not marked in Table 3 at all.
  - Calling the failures "finer predictions" while the coarser state-writer test was removed where it would have failed is
    misleading.
- **"in encoder-decoder and decoder-only models alike" (conclusion, p. 8).** Supported for instruction writes. However,
  "What composes is a write of the state" is not qualified for decoder-only learned state writers.

### 5. Compliance

**Page limit.** The main text ends on p. 8 with "...the property such systems need from any edit applied inside them
(limits: Section 7)." It is followed on the same page by the Impact Statement, the AI Disclosure Statement and References.
The main text is within 8 pages. I could not render the PDF to check for overflow visually, but the extracted page 8 shows
the closing sentence before the statements.

**Anonymity.** Compliant.
- The author block reads "Anonymous Authors1" with "Anonymous Institution, Anonymous City, ..." and "Anonymous Author
  <anon.email@domain.com>" (p. 1).
- There are no acknowledgements; a search for thank, grant and fund finds none.
- The only URL is a third-party model page in the references (Mistral AI).
- Minor risk: internal repository and script names in the appendix ("composability_mechanisms_v4", "paper/scripts/...",
  p. 45; "generated/latent_replay.json", p. 88). They do not identify the authors but should be removed. The AI Disclosure
  names the AI tool ("Anthropic's Claude"), which is not self-identifying.

**Statements.** Both are present on p. 8: "Impact Statement" and "AI Disclosure Statement". The latter cross-references
"Section 2" for "two re-analyses of earlier chains", but these are described in Appendix B (p. 13), not in Section 2.


---

# Part B - Mathematics (math sub-agent, verbatim)

# R7 mathematics report

Scope: Section 4 (main text, p. 5-6): Proposition 1, its proof sketch, and the steps the main text builds on it.
Appendix C (p. 53-57): the Setting, Lemma 1, Propositions 1-3 and Remark 1, with their proofs and the paragraphs between
them. Sources: `paper.pdf` and `text/page_NNN.txt` only. The PDF pages could not be rendered here because the page
renderer is missing, so formulas were read from the extracted text, which is unambiguous enough for every formula below.
Numerical checks: `work/math/check_props.py` (final run: job 78985), diagnostics `work/math/diag.py` (jobs 78983, 78984).
Outputs: `work/logs/r7-<jobid>.out`.

## Verdicts

| statement | verdict |
|---|---|
| Main-text Proposition 1 (p. 5) and its proof sketch | correct |
| Appendix C Proposition 1 (p. 53), with Lemma 1 | correct |
| Appendix C Proposition 2 (p. 53-55) | correct |
| Appendix C Proposition 3 (p. 55-56) and the "When the signature appears" claims | correct |
| Appendix C Remark 1 (p. 56-57) | correct as an identity under its assumptions; one statement about its range of validity needs clarifying |

The appendix statements are correct as stated, and every step of their proofs checks out. The problems are in how the
main text uses Propositions 2 and 3: it states their conclusions without the conditions they need, and it applies them to
fits outside their hypotheses (all-token fits, ridge λ > 0). Section 4 also explains the rank threshold with a mechanism
("one direction of S unmoved") that does not match what Proposition 2 says happens at rank N−2. See the ranked list at the
end.

---

## 0. Setting and Lemma 1 (p. 53)

**Setting.** The ideal code is c(x) = µ + Σ_k a_k (cos θ_k x · u_k + sin θ_k x · v_k), θ_k = 2πk/N, with orthonormal
mutually orthogonal planes (Nyquist plane = line u_{N/2}). K = {k : a_k > 0}, S = ⊕_{k∈K} plane k, Ω rotates plane k by
θ_k (negation on the Nyquist line), and δ_k(m) = 4a_k² sin²(πkm/N).

- Ω c̃(x) = c̃(x+1): this follows from the angle-addition formulas, and Nyquist gives cos π(x+1) = −cos πx. ✓
- δ_k is the squared in-plane distance: a_k²|e^{iθx} − e^{iθy}|² = 4a_k² sin²(θ(x−y)/2). ✓

**Lemma 1.** (a) C̃ = Q̂F, where Q̂ has orthogonal nonzero columns and F has orthogonal nonzero rows (DFT
orthogonality; squared row norms N/2 and N; rows sum to zero because k ≢ 0). So col(C̃) = S and Σ_x c̃(x) = 0. The
dimension count 2(N−1)/2 for odd N and 2(N/2−1)+1 for even N is correct. (b) Rot(θ) − I = 2 sin(θ/2) times a rotation,
which is nonzero because 0 < θ_k < π for k < N/2, and on the Nyquist line the map is −2. (c) This is the identity above.
The Nyquist case uses cos πx cos πy = cos π(x−y). **Correct.** Numerically, (a), (b) and (c) hold on 300/300 random ideal
codes (N = 3..13, random K, amplitudes in [0.2, 2], random orthonormal planes in R^n).

## 1. Proposition 1 (rank threshold)

**Restatement.** Let T(h) = h + Δh + b. If T(c(x)) = c(x+1) for all x ∈ Z_N, including N−1 ↦ 0, then rank Δ ≥ dim S =
Σ_{k∈K} d_k, which equals N−1 if K = {1, …, ⌊N/2⌋}. The pair Δ* = (Ω − I)P_S, b* = −Δ*µ is exact and has rank dim S.

**Proof check (appendix, p. 53).**
1. Averaging Δc(x) + b = c(x+1) − c(x) over x uses Σ c̃ = 0 on both sides, because the right side telescopes over
   the cycle. This gives Δµ + b = 0. The averaging needs the wrap pair. ✓
2. Hence Δc̃(x) = c̃(x+1) − c̃(x) = (Ω − I)c̃(x). Because the c̃(x) span S, Δ|_S = (Ω − I)|_S. ✓
3. Lemma 1(b) shows that Δ|_S is a bijection of S, so rank Δ ≥ dim S. ✓
4. Attainment: T(c(x)) = µ + c̃ + (Ω−I)c̃ = µ + Ωc̃(x) = c(x+1), and rank (Ω−I)P_S = dim S. ✓

**Main-text version (p. 5).** The statement agrees with the appendix: the same hypothesis, conclusion and extremal pair.
The proof sketch "Averaging the N equations gives ∆µ + b = 0, so ∆ equals Ω− I on S, which maps S onto itself because a
cyclic shift fixes no centred direction" is the appendix proof in short form. Two small presentational points:
- P_S is used in "∆⋆ = (Ω − I)P_S" but the main text never defines it.
- The main text defines Ω as "a rotation by 2πk/N in harmonic plane k". That holds only for the ideal code. The same page
  reports that measured planes are not orthogonal ("cosines up to 0.45") and then applies the bound to real codes ("The
  fitted operators sit at this bound"). The bound itself does not need the ideal code. Suppose an exact affine successor
  map exists for any N codes. Then (I+Δ)|_S is the induced shift Ω, with ΩC̃ = C̃P for the cyclic permutation P. Its
  eigenvalues on S are eigenvalues of P on R^N/ker C̃, and ker C̃ contains the all-ones vector 1. So they are nontrivial
  N-th roots of unity, Ω − I is invertible on S, and rank Δ ≥ dim S follows. The main-text phrase "a cyclic shift fixes no
  centred direction" is a statement about R^N. Carrying it over to S needs this one-line eigenvalue argument. For the
  ideal code, Lemma 1(b) already covers it.

**Hidden assumptions.** The bound needs the wrap pair N−1 ↦ 0. Without it, the smallest exact rank is N−2: rank N−2 was
the smallest exact rank in 79/79 all-harmonic random codes. The paper lists this assumption ("the training pairs include
that pair", p. 53), so this confirms that the assumption is needed, not a defect.

**Numerical test.** On 300 random ideal codes, (Δ*, b*) was exact with rank dim S. The optimal rank-(dim S − 1) fit
(reduced-rank regression) has positive residual equal to σ_min(Y)², in 290/290 codes with dim S ≥ 2. On 100 generic
non-harmonic codes (N Gaussian points), fits were exact at rank N−1 and inexact at N−2, and the eigenvalues of Ω on S were
nontrivial roots of unity in 100/100. This supports the general version above.

**Use in the main text.** Within hypotheses: "a state write … rotates every harmonic plane" (p. 3), "So an exact step must
move every harmonic plane", "N−1 is also simply the dimension of the affine span of N points in general position" (p. 5),
and "Proposition 1 rules out an exact map" below N−1 (p. 58). The main text also correctly says that the bound does not
by itself force failure below N−1 ("The bound alone does not force it", p. 5). But see Problem 2 on what happens at
N−2.

**Verdict: correct (main text and appendix).**

## 2. Proposition 2 (reduced-rank regression keeps directions by one-step energy)

**Restatement.** Training pairs are (c_w(x), c_w(x+1)) for all x and worlds w = 1..W. The worlds share c̃ and differ by
offsets with µ_w − µ_w' ⊥ S. Take 1 ≤ r < dim S. Let e_k = δ_k(1)/d_k (per-dimension one-step energy), and list the e_k,
each repeated d_k times, in decreasing order e_(1) ≥ … ≥ e_(dim S).
- (a) The minimizers are exactly the pairs with b = −Δµ̄, Δ(µ_w − µ̄) = 0, and Δ|_S = P_U(Ω − I)|_S, where U ⊆ S has
  dimension r, contains every plane with e_k > e_(r), and lies in the sum of the planes with e_k ≥ e_(r).
- (b) Under a gap e_(r) > e_(r+1), U is unique, the retained planes rotate exactly on µ_w + S, and the other planes stay
  where they are. Under a tie, the plane structure can be broken.
- (c) If 1 ∈ K and |K| ≥ 2: at r = dim S − 1, every minimizer drops exactly one direction of the fundamental if and only
  if e_1 < e_k for all other k. In that case, at r = dim S − 2 the fundamental is frozen.

**Proof check.**
- (i) Cross terms vanish because both Σ_x c̃ = 0 and Σ_w(µ_w − µ̄) = 0. So the objective is
  W‖Y − ΔC̃‖² + NΣ_w‖Δ(µ_w − µ̄)‖² with the optimal b = −Δµ̄. Replacing Δ by ΔP_S kills the second term without raising the
  rank, so a minimizer must make the second term zero and minimize the first. ✓
- (ii) {ΔC̃ : rank Δ ≤ r} is exactly the set of rank-≤ r matrices with row space in row(C̃); the witness is Δ = MC̃⁺. ✓
  Then ‖Y − M‖² ≥ ‖Y‖² − tr(P_U YY^T), with equality iff M = P_U Y, which is feasible. Ky Fan's maximum principle and its
  equality case (U contains the eigenspaces above σ_r² and lies in those ≥ σ_r²) are stated correctly. σ_r > 0 forces
  U ⊆ S. ✓
- (iii) Plane k contributes singular value 2a_k sin(πk/N)√(N/2) twice, and the Nyquist line contributes 2a√N once. So
  σ² = N e_k, and left and right singular vectors of different planes are orthogonal. ✓ Under a gap, U is a sum of whole
  planes. These planes are Ω-invariant, so P_U commutes with Ω and T acts on µ_w + S as Ω on U and the identity elsewhere.
  This uses Δ(µ_w − µ̄) = 0, i.e. it holds for training worlds, and the paragraph after the statement handles held-out
  worlds correctly. ✓
- (iv) With e_1 strictly smallest, the two copies of e_1 are the last two entries of the list. At r = dim S − 1 this is a
  tie inside plane 1, so U = (other planes) ⊕ (a line of plane 1). At r = dim S − 2 there is a gap e_(r) > e_(r+1) = e_1,
  so plane 1 is frozen. dim S ≥ 3, so r ≥ 1. The converse cases (a strictly smaller e elsewhere, or a tie with the
  fundamental) are handled correctly. The explicit inequalities a_1 sin(π/N) < a_k sin(πk/N) and
  a_1² sin²(π/N) < 2a_{N/2}² follow from e_1 = 2a_1² sin²(π/N), e_k = 2a_k² sin²(πk/N) and e_{N/2} = 4a_{N/2}². ✓
  Equal amplitudes satisfy them. ✓
- The paragraph after the proof is also correct: the minus fit has the same e_k because |e^{−iθ} − 1| = |e^{iθ} − 1|,
  several frozen planes revive at the lcm of N/gcd(j, N), and the η_k values of a frozen plane are 2 if N/gcd(k, N) is
  even and 2cos(π gcd(k, N)/(2N)) otherwise. The η_k formula checked exactly for all k and N = 3..30 (224/224).

**Numerical test.** 114 random codes with W = 2..4 worlds and offset differences ⊥ S:
- the RRR objective equals W·N·Σ_{i>r} e_(i) in 114/114;
- alternating least squares with random restarts never beats it in 114/114;
- σ² = N e_k in 114/114;
- the minimizer satisfies all conditions of (a) in 114/114;
- under a gap, U is the sum of the top planes, and along 2N steps the retained planes rotate exactly while the others and
  the off-S part stay fixed, in 33/33.

For (c), the condition matched the computed minimizer in 280/280 random codes, 30% of them with equal amplitudes. This
needed one fix in my own code: the default pinv tolerance was too tight, and jobs 78983/78984 isolated that bug.

**Hidden assumptions and scope.**
- (c) concerns rank dim S − 1, which is a tie. The "retained" line ℓ of the fundamental is not rotated: it is moved by
  P_ℓ(Ω_1 − I). The minimizer is also not unique (any line ℓ). This matters for the main text's account of rank N−2;
  see Problem 2.
- The proposition is for λ = 0, slot-only data, and offset differences ⊥ S. The implementation (p. 102) uses λ > 0
  "chosen per rank on an inner split", and the main text cites the proposition in the paragraph on all-token fits. See
  Problems 1 and 3.

**Verdict: correct.**

## 3. Proposition 3 (freeze signatures)

**Restatement.** The readout returns the unique maximizer of score(y) = −Σ_{k∈K} λ_k‖P_k(h − c(y))‖²; ties count as
errors. Assume injectivity: Σ_k λ_k δ_k(m) > 0 for m ≢ 0. Along a chain where plane j stays at x0 and every other plane is
at x0+t, the margin at step t is min_{m≢0}[Λ¬j(m) + λ_jδ_j(t+m)] − λ_jδ_j(t). The claims are:
- (a) the readout is correct iff the margin is positive;
- (b) the chain revives at multiples of N/gcd(j, N);
- (c) it fails if λ_jδ_j(t) ≥ Λ¬j(t), for t ≢ 0;
- (d) it succeeds if λ_jδ_j(t) < min_m Λ¬j(m);
- (e) an alternating chain succeeds at every step iff it succeeds at step 1;
- (f) a chain that moves only plane j fails at step 1 if λ_jδ_j(1) ≤ Λ¬j(1).

**Proof check.**
- Lemma 1(c) with δ even gives score(x0+t+m) = −Λ¬j(m) − λ_jδ_j(t+m), and the gold state scores −λ_jδ_j(t). This proves
  (a). ✓ The off-S component and the world offset do not enter, because candidates are taken from the chain's own world. ✓
- (b) N | jt gives δ_j(t) = 0 and δ_j(t+m) = δ_j(m). Injectivity then makes the gold state the unique maximizer. ✓
- (c) Take m = −t: the start state scores −Λ¬j(t) ≥ −λ_jδ_j(t). ✓ (d) Drop the nonnegative term δ_j(t+m). ✓
- (e) After even steps all projections equal those of c(x0). After odd steps they equal those at step 1. ✓
- (f) The start state scores −λ_jδ_j(1) and the gold state −Λ¬j(1). ✓
- The injectivity criterion (some k coprime to N with λ_k > 0) is correct. The vote-model and nearest-code readings are
  correct.

**"When the signature appears" (p. 56).** All of these claims are correct:
- The "more than half of the weighted distance" reading of (c).
- The K = {1, N/2} tie between x0±1 at step 1: verified 200/200 for random amplitudes and weights.
- Σ_k δ_k(m) = Na² for odd N, and Na² or (N+2)a² for even N (even/odd m).
- The margin bound λ(N−8)a²; "never fails for N ≥ 9"; "fails for every N ≤ 8 (N = 6 and N = 8 only by ties)"; "the
  margin bound is attained for N ≡ 0 (mod 4)"; and the N = 4 tie.

The exact computation for N = 3..20 with a = λ = 1 found:
- strict failure for N = 3, 4, 5, 7;
- failure only by ties for N = 6 and 8;
- a minimum margin > 0 for N ≥ 9;
- the bound attained exactly for N = 4, 8, 12, 16, 20 and for no other N.

**Numerical test.**
- On 600 random configurations (N = 3..16, random K, amplitudes and weights, random frozen j, a random off-S component
  added to h), the closed-form margin criterion (a) agreed with a vector implementation of the readout at 10468/10468
  steps. Claims (b)-(f) were never violated.
- Monte Carlo of the paper's 300-configuration check (N ∈ {7, 8, 12}, amplitudes U[0.3, 2], weights U[0, 3], fundamental
  frozen): P("correct at step 1, wrong at step ⌊N/2⌋") = 0.443 from 200,000 draws. The paper's 131/300 = 0.437 is
  consistent with this (two-sided binomial p = 0.87).

**Use in the main text.** The main text states the freeze signature without the conditions on weights and amplitudes
(Problem 4). D.10 (p. 87) uses (d) for codes with more than one dropped plane. The appendix's extension to several dropped
planes (p. 55) covers this.

**Verdict: correct.**

## 4. Remark 1 (one-cycle cancellation)

**Restatement.** The exact plus and minus operators are used, with additive errors ε±(x) = B±c̃(x) evaluated at the exact
state, where range B± ⊥ S, and errors are carried forward unchanged. One-way: after t steps the error is
B+Σ_{s<t}Ω^s c̃(x0). Its plane-k part has norm at most a_k/sin(πk/N) and vanishes at multiples of N/gcd(k, N); the whole
error vanishes every N steps. Alternating: each pair adds (B+ + B−Ω)c̃(x0), so the error grows linearly unless B−Ω = −B+
on S.

**Check.**
- |Σ_{s<t} e^{isθ}| = |sin(tθ/2)/sin(θ/2)| ≤ 1/sin(πk/N). ✓
- Exact operators annihilate S^⊥, and b* does not depend on h. So errors are carried forward unchanged, and a Prop-2
  minimizer with A = 0 does the same. ✓
- "Minimizers cannot themselves create errors B±, since their range lies in S." ✓
- The pair identity and the "iff" are correct because the c̃(x0) span S. ✓
- The bound ‖B+‖Σ_k a_k/sin(πk/N) is valid, though looser than the ℓ2 version. ✓

**Numerical test.** The one-way and alternating error formulas, the per-plane bound, the vanishing at multiples of
N/gcd(k, N) and at multiples of N, and exact cancellation when B− = −B+Ω^{−1} all held to 1e-10 in 100/100 random
instances.

**Clarity issue.** Under the stated assumptions the formulas are exact for every t; there is no higher-order term. So the
statement "treat the errors to first order, which is valid while t‖B±‖≪ 1" (p. 56) is either vacuous, or refers to a model
the remark does not state, one in which B acts on the perturbed latent and errors compound. If it is the latter, the
prediction "For long chains … alternating chains drift further off the manifold than one-way chains" is made at horizons
where that model's first-order approximation has not been shown to hold. The remark should say which model it means. The
paper's own conclusion ("Under its assumptions the cancellation is an identity, not a result"; "remains an unconfirmed
explanation", p. 57) is appropriately modest.

**Verdict: correct (an identity under its assumptions); the validity statement needs clarifying (Problem 6).**

---

## 5. Additional analysis: what Propositions 2-3 say at rank N−2 (relevant to Problem 2)

At r = N−2 = dim S − 1 (all harmonics present), the RRR minimizer is in the tie case of Proposition 2(b) whenever the
smallest per-dimension energy belongs to a two-dimensional plane. With the measured spectra, where s_1 is the smallest,
that plane is the fundamental. So rank N−2 does not freeze one direction cleanly. It keeps an arbitrary line ℓ of plane k
and applies I + P_ℓ(Ω_k − I) there. In the basis (ℓ, ℓ^⊥) this map is [[cos θ_k, −sin θ_k], [0, 1]]. The ℓ^⊥ coordinate
y0 is frozen, and the ℓ coordinate converges geometrically to −y0·cot(πk/N). For the fundamental this point is up to about
a_1·N/π from the centre, far off the code circle (radius a_1), and by step 2N the chain has mostly reached it
(cos(2π/N)^{2N} ≈ 0.04 at N = 12). Proposition 3 does not cover this case ("at ranks that cut a plane the proposition
gives no frozen plane", p. 55).

Numerical check on the ideal equal-amplitude N = 12 code with the nearest-code readout over 3 random codes:
- rank N−3 freezes the fundamental exactly, with margin ≥ λ(N−8)a² = 4 > 0. One-way chains of 2N steps were correct from
  12/12 start states in every code.
- rank N−2 cuts the fundamental (5 random choices of ℓ per code; every such choice is a minimizer). Chains were correct
  from only 4-6/12 start states.

This reproduces and explains the non-monotone threshold that D.10 reports and leaves open: "With equal amplitudes and
N = 12 the simulated threshold is not monotone in rank: rank N− 3 composes and N− 2 does not, in 5 combinations; we have
not analysed this." (p. 88). It also means the cut, rather than only the weakness of the dropped direction, can make rank
N−2 fail.

## 6. Ranked problems

1. **Main text applies Proposition 2(c) unconditionally and outside its setting.** "Short of rank, a least-squares fit
   keeps directions in order of their one-step energy and so retains the fundamental least (Proposition 2)" (p. 5).
   - The "retains the fundamental least" part holds only under the condition of Prop. 2(c): e_1 < e_k for every other
     k ∈ K. The paper's own 1/k simulation (p. 5, p. 88) violates it: with a_k ∝ 1/k, a_k sin(πk/N) decreases in k, so
     the fundamental has the largest one-step energy and is retained most. The paper also reports that the spectrum order
     failed a locked test on Gemma 3 month (p. 4).
   - The ordering is per dimension, not per plane. The appendix notes the two differ at the Nyquist line (49 vs 58
     matches, p. 55).
   - The sentence sits in the paragraph "Fits on all tokens spend rank on the context". But Prop. 2 is proved for
     slot-only data with world offsets orthogonal to S.

   Fix: state the condition, and tie it to the measured s_1 being smallest ("measured s1 is the smallest in 13 of 13
   cells on the two main backbones", p. 5). Strict per-plane smallness implies the per-dimension condition. Also say which
   fit the proposition covers.
2. **The main-text mechanism for failure at rank N−2 does not match Proposition 2.** "a ﬁt of rank N− 2 leaves one
   direction of S unmoved, which chains survive if that direction carries little of the code" and "On these codes no
   direction of S is weak enough to leave unmoved" (p. 5).
   - At rank N−2 = dim S − 1 the minimizer cuts a plane (a tie in Prop. 2(b); Prop. 2(c) at r = dim S − 1). It is
     non-unique, and the retained line of the cut plane is driven toward a fixed point up to a_k cot(πk/N) from the
     centre (≈ a_1 N/π for the fundamental). That is an off-code distortion, not just an unmoved direction (Section 5
     above).
   - On an ideal equal-amplitude N = 12 code, rank N−3 (clean freeze) composes from 12/12 starts, while rank N−2 (cut)
     composes from 4-6/12.
   - This explains the open non-monotonicity "we have not analysed this" (p. 88). It also weakens the stated reason for
     the threshold, "the threshold sits at the bound of Proposition 1 because no direction of the code is weak enough to
     leave unmoved" (CL77, p. 47).

   The authors should analyse the cut case or qualify the claim.
3. **Ridge λ > 0 changes the ranking that Proposition 2 predicts.** "This is the reduced-rank regression of Proposition 2
   (for λ→ 0)" together with "λ is chosen per rank on an inner split of the training worlds" (p. 102). With
   C = X^TX/n + λI, the squared singular value of C^{1/2}B̂ on plane k is e_k·v_k/(v_k + λ), where v_k is the plane's
   per-dimension input variance. Ridge therefore favours high-variance planes, typically the fundamental. In a numerical
   example (N = 7, a = (1.6, 0.95, 0.8), e = (0.96, 1.10, 1.22)), the rank-4 fit drops the fundamental for λ ≤ 0.1 but
   drops plane 3 for λ ≥ 0.3. The locked test "a locked test of this held in all 5 combinations" (p. 5) should report λ
   relative to the plane variances, or use the ridge-weighted ranking as the prediction. The bias works against the
   prediction, so the result is if anything conservative.
4. **The main text states the freeze signature without its conditions.** "Freezing the fundamental breaks one-way chains at
   large displacements while alternating chains survive, as Proposition 3 predicts" (p. 6). Prop. 3 predicts one-way
   failure only when λ_1δ_1(t) ≥ Λ¬1(t) (c), and alternating success only if step 1 succeeds (e). The appendix says so
   itself: "The proposition makes the freeze signature conditional on the readout weights" (p. 56). With equal weights
   and N ≥ 9 the one-way chain never fails, and with K = {1, N/2} both chains fail at step 1. The main-text sentence should
   carry the condition and the fact that the locked weights satisfy (c) near half a turn.
5. **Main-text Proposition 1: notation and generality.** "let Ω be the linear map on S that sends ˜c(x) to ˜c(x + 1), a
   rotation by 2πk/N in harmonic plane k" and "which maps S onto itself because a cyclic shift fixes no centred
   direction" (p. 5).
   - P_S is undefined in the main text.
   - "Rotation" holds only for the ideal code, whose planes are orthonormal, yet the same paragraph applies the bound to
     measured codes with non-orthogonal planes.
   - The bound holds for any code that admits an exact affine successor map: the eigenvalues of Ω on S are nontrivial
     N-th roots of unity. Stating it that way would make its use on real codes rigorous, and the "fixes no centred
     direction" step would then be justified on S, not on R^N.
6. **Remark 1's range of validity is unclear.** "treat the errors to ﬁrst order, which is valid while t‖B±‖≪ 1" (p. 56),
   followed by "For long chains, and unless B−Ω≈− B+, this predicts that alternating chains drift further" (p. 56). Under
   the stated assumptions the formulas are exact for all t (verified to 1e-10). The first-order proviso therefore refers
   to an unstated error model, and the long-chain prediction is made where that proviso may fail. The remark should state
   the error model.
7. **Minor: "retains … one direction" in Prop. 2(c).** "every minimizer retains all planes except one direction of the
   fundamental" (p. 54). The retained line is projected, not rotated, and it is not unique (any line of the plane). A
   phrase saying so would prevent the misreading behind Problem 2.

No wrong constants, indices or false steps were found in Lemma 1, Propositions 1-3 or Remark 1. The following were all
verified, analytically and numerically: δ_k, the dimension count, the singular values N e_k, the Ky Fan equality case,
the η_k values, Σ_k δ_k(m), the λ(N−8)a² bound and where it is attained, the N ≤ 8 failure pattern, and the partial-sum
bound a_k/sin(πk/N).


---

# Part C - Claim audit

The full audit (counts, sentence tables, ranked problems) is appended to REVIEW_LOG.md under "2026-12-10，第七轮审稿（R7，LEAD_ROUND23 B77）".
