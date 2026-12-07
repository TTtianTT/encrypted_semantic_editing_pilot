# 第六轮审稿（R6）

## 概要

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

### 审稿原文（照录）

# Part A - Sixth-round review

Submission: "Decodable Is Not Composable: Decoder-Trained Edits of Encoder Representations Write Instructions, Not
States" (anonymous, ICML 2027, 81 pages: 8 main + Impact + AI disclosure + references + appendices A-I).
Figures could not be inspected visually (no PDF rasteriser was available); figure statements are judged from the extracted
labels, legends and captions only.

## 1. Summary

The paper asks whether an edit of encoder states that decodes correctly once can be applied again to its own output
("compose"). On single-token cyclic and ordinal attributes of sentences reconstructed by frozen BART-base and T5Gemma
(2B-2B, checks at 9B-9B and on Gemma 2 2B), it shows that editors trained from the identity with the decoder's
cross-entropy (C1, any form: low-rank, full-rank, MLP, LoReFT, a constant vector; with closure or inverse constraints; with
a frozen-probe label) pass the one-step test but leave the slot at the source state ("instruction write") and fail at the
second step, while closed-form reduced-rank operators fitted on clean encodings and editors trained with the next state's
encoding as target (C3, C3-U4) compose on one-way chains. The slot code is described by DFT "harmonic planes"; rank,
rank-limited fits and frozen-plane signatures are derived (Appendix C) and tested. A step-1 disagreement D between a
slot readout and the decoder flags instruction writes; a latent simulation screens chains. Thirteen preregistered rounds
are reported with a ledger of 380 locked predictions. The thirteenth round adds a warm-start positive control (C3-U4 from
RRR-16), warm starts of PC-U4 and C1 on weekday, a locked latent screen of the warm starts (WSS), chains to 4N (LC), an
alternating-chain inventory (ALT) and reader controls (RC).

## 2. Strengths

- The core negative result (C1-type editors: R1 = 1.00, R2 = 0.00, D = 1.00 across forms, seeds, backbones, natural text,
  9B-9B, decoder-only) is very robust and simply explained; the constant-vector impossibility argument is clean.
- Unusually complete bookkeeping: I recomputed Table 4 from predictions_all.json and every round row matches (380
  entries; 119/79/19/66/31/42/7/17; rates 0.74/0.52/0.63).
- The authors now run and report results that go against them: LC (36 of 199 two-cycle-composing units fail by 4N,
  "against our expectation"), WSS (13 of 25 failures caught), the warm-start mixed verdicts, the reader drift.
- The theory in Appendix C is correct as stated (all propositions and the equal-amplitude corollary checked numerically;
  math.md) and the main text now keeps Remark 1 as an unconfirmed explanation.
- The recommendation was updated to follow the new evidence ("chains should be as long as the intended use"), and the
  Section 6 heading no longer oversells the step-1 check.

## 3. Major comments

M1. The new path-dependence headline contradicts the paper's own training recipe. Abstract: "Editors trained with the next
state's encoding as the target compose mainly along the chains they were trained on: most trained along unrolled one-way
chains fail on alternating ones"; Section 4 (p. 5): "On chains they were not trained along they compose less"; conclusion
(p. 8): "mainly along the chains they were trained on"; CL54; the D.4 reading. Appendix G (p. 77): "In unrolled variants
(U4) each update draws a path type (plus S, minus S, alternating) and a length S uniformly from {1, ..., 4}". C3-U4 was
therefore trained on minus and alternating chains, and still fails on 2N-step minus (12 of 97) and alternating (25 of 42)
chains. The observation is a length-by-path-type interaction, not "the chains they were trained on". Fix: either correct
the description (and the ALT reading) or show that the ALT/MP editors used a one-way-only recipe; then test the
explanation directly, e.g. C3-U4 trained with alternating paths up to 2N or with S <= N.

M2. A false sentence in the abstract and introduction about the screen. Abstract: "most editors trained against a probe
and all started from a state write pass it without composing"; introduction (p. 2) likewise. Table 17: warm-started C3-U4
on BART weekday composes on every path (H-ws-stay) with D = 0.00, warm-started C3-U4 composes one-way on BART month and
T5Gemma weekday, and Table 15: warm-started TFcyc composes one-way with D = 0.00. Fix: "all started from a state write pass
it, whether or not they compose".

M3. The warm-start comparison pools selectively, and the in-plane metric does not separate composing from failing
editors. Section 4 (p. 6): "C3-U4 moves comparably far from its start (relative distance 0.18-0.40, against 0.17-0.73
without it) but keeps 0.77-0.93 of its write's energy in the slot's planes (RRR-16: 0.82-0.93; without it at most 0.41)".
(i) 0.40 is the plus path only; minus reaches 0.48 (T5Gemma weekday). (ii) The "without it" distance range is v13 only;
v12 TFcyc (0.11-0.19) and C1 alpha = 0.5 (0.72-0.74) lie outside it. (iii) "At most 0.41" excludes v12 TFcyc (0.62-0.68)
and TFinv (0.78-0.79) on BART, both objectives without a state target. (iv) TFinv keeps 0.78 in-plane and fails every
one-way chain, while WS-C1 on T5Gemma weekday keeps 0.01 in-plane and composes on the plus path in 2-3 of 3 seeds. The
sentence implies a mechanism (state target -> in-plane write -> composition) that the paper's own tables do not support.
Also unexplained: warm-started C3-U4 on BART month is much worse on alternating chains (0.33/0.69/0.72) than the
identity-trained reference (0.84/0.96/1.00), which the text hides with "as for C3-U4 trained from the identity". Fix: one
table of all v12+v13 warm starts on both paths with distance, in-plane share and outcome; report training loss at start
and end for every objective (only C1's CE drop is given); add an L2-only warm start (state target without CE) to separate
the two terms of C3.

M4. The instruction-vs-state dichotomy (title, Section 3 definition of D) no longer covers the observed behaviours.
Section 3 (p. 3): "the locked tests call D >= 0.5 an instruction write and D <= 0.2 a state write at the first step";
Section 4 (p. 5) says the PC editors have D <= 0.02 yet "satisfy a probe of the slot without writing the state"; warm-
started C1 and PC-U4 on T5Gemma have D = 0.00 with 0.01-0.02 of the write in the slot planes. There are at least four
behaviours: instruction writes (D ~ 1), probe-satisfying non-state writes (D ~ 0, fail), readout-consistent writes that
compose only on some paths/lengths (C3-U4), and exact slot steps (S-RRR at N-1). Fix: rename D <= 0.2 ("readout-consistent
step"), add a short taxonomy, and either scope the title ("...Trained from the Identity...") or change it.

M5. Chain length: LC is a real improvement, but the conclusion "no fixed length of decoded chains certifies composition"
and "chains should be as long as the intended use" are extrapolated from one-way chains to 4N only; alternating chains
were run only to 2N, and no survival curve R_k(k) beyond 4N is shown. The first failures lie at 2.4N-3.9N, which invites a
drift-rate analysis (per-step hazard; distance of the slot from the clean code vs k) and a 8N-10N run on a subset,
including S-RRR (to test whether "held over four cycles in every case" is a property of exact slot steps or just of 4N).

M6. Screens: WSS shows that the slot readout is blind to context writes (9 of 12 misses are C1, whose write lies outside
the slot) and D passes every warm start. The paper now says so ("only for errors that show in the slot"), but the
false-acceptance statistic 92/157 is still from the tenth-round grid only; adding the PC (18) and WS (v12 + v13) cells
would show how often D <= 0.2 accepts a failing editor. D_re (distance to the re-encoded decoded sentence), which flags
context writes, was not computed on the warm starts. Fix: extend the 92/157 table; report D_re (or a full-sequence
distance) for WS editors.

M7. Harmonic-plane exposition. Section 5 states that DFT projection "yields orthogonal harmonic planes ... in which state
x sits at angle 2 pi k x/N"; this holds only for a circulant (ideal) code (math.md E1). Section 5 also invokes
Proposition 2 for full-sequence fits on real encodings, whereas it is proved for reduced-rank regression on ideal slot
codes; the estimator in Appendix G ("projects it on the top r right singular vectors of the fitted update") is ambiguous,
and a truncated SVD of the coefficient matrix violates Proposition 2 in 101 of 300 random ideal codes (math.md R1). Fix:
write the estimator as a formula, report inter-plane angles, and mark Proposition 2 as motivation for the locked rho test.

M8. Statistics and presentation. Intervals are world-cluster bootstraps over pooled world-seed records; most trained-
editor conclusions rest on 3 seeds, and the new results are seed-heterogeneous (minus path, warm starts: T5Gemma month one-
way in 1 of 3 seeds). Report seed-level intervals (seed-cluster bootstrap or per-seed ranges) wherever a claim depends on
how many seeds compose. Housekeeping still open: AI disclosure ends with "[v11: authors to confirm the wording.]" (p. 9);
"224 predictions locked in the first nine rounds" (p. 3, p. 40) is stale (225 since v3/G3_0 entered the ledger; 0.692 and
0.732 become 0.693 and 0.733); Table 6 has no v13 row; Table 21 has no warm-start editors; D.4 says the untrained RRR-16
"composes on every path there except the alternating month chain on T5Gemma (0.92)", which composes by the paper's own
0.90 rule; "D <= 0.00" (pp. 6-7); "after the lead had seen" (p. 13) is internal language.

## 4. Minor comments

- Section 4 "over 24 steps per attribute in either direction": CONS2 ran both up, both down and one mixed direction (month
  up, weekday down) only.
- Section 4 "6 of the 18 locked verdicts are mixed": two further (TFinv) verdicts went against expectation; say 8 of 18
  departed from expectation.
- "Longer horizons do not help where editors learn the step": decided on BART weekday only (CL22).
- Table 12 still prints "1.00 [0.99, 1.00] (240)" with a bootstrap interval where the convention elsewhere is an exact
  interval for 0/1 values.
- Table 2 pools plus and minus paths for R1/R2/D; say so in the column headers, not only via the range note.
- Section 2 is compressed; the comparison to distributed alignment search and to idempotent encode-decode work deserves
  two more sentences.
- The intro sentence "12 of the 97 ..., most trained along unrolled chains fail on alternating ones, and 33 of the 167 ...
  (locked)" puts a descriptive inventory under a "locked" tag.
- Appendix F: listed GPU hours sum to 131.4, the total says 131.3 (rounding; give one decimal more or note it).
- D.4 does not mention the PC-U4 miss of WSS (BART s59 minus, predicted 0.94).
- "Records will be released" should be concrete for a paper whose main contribution includes a ledger.

## 5. Questions

Q1. Was the U4 recipe of Appendix G (plus, minus and alternating paths, S <= 4) used for every C3-U4 editor of the MP, LC
and ALT inventories? If yes, how do you reconcile it with "trained along unrolled one-way chains"?
Q2. What are the C3 and L2 losses of warm-started C3-U4 at the start and end of training, and why does it lose the
BART month alternating chain that both its start (RRR-16, 1.00) and the identity-trained C3-U4 (0.84-1.00) keep?
Q3. Why does warm-started C1 on T5Gemma weekday keep the plus path while its write is 0.01 in-plane? Does the slot move at
all (distance to the clean target code per step)?
Q4. Does S-RRR at rank N-1 hold to 8N or 10N? Is R_k for the failing LC units monotone with a constant hazard?
Q5. What are the inter-plane angles of the measured DFT planes on each backbone and domain?
Q6. How is RRR-r computed exactly (projection of fitted values on their top-r output directions, or truncation of the
coefficient matrix)?
Q7. Which of the thirteenth-round predictions would you have locked differently had the earlier alternating values (read
while checking the warm-start reference, App. B) been unknown?

## 6. Three issues most likely to cause rejection

1. Significance and setting: the evidence is on single-token attributes of sentences that the model reconstructs; the
   motivating systems (encrypted inference, KV exchange, latent reasoning) are not tested, and the positive recipe (use
   the next state's encoding as target) is close to obvious. Reviewers may see a careful diagnostic of a narrow setting.
2. The story is no longer a clean dichotomy but the title and abstract still sell one; the abstract now contains two
   statements contradicted by the paper itself (M1, M2), and the warm-start paragraph pools selectively (M3). A careful
   reviewer who finds these will discount the rest.
3. Readability: 81 pages, a dense main text with many codes (C1, C3-U4, PC-U4, TFcyc, WS13, WSS, LC, ALT, RC, ...) and
   round numbers; the important results (Table 1, LC, warm starts) compete with ledger detail.

## 7. Missing baselines

- C3-U4 trained with long alternating and minus chains (S up to 2N), to test the path-dependence explanation (M1).
- L2-only (state target without CE) editors, from the identity and warm-started, to separate the roles of the two terms.
- Distributed alignment search / interchange-intervention-trained editors as a state-writing learned baseline.
- A decode-and-re-encode pipeline as a reference for the long-chain test (the paper has it only at 2N, CL28).
- A context-aware screen (D_re or full-sequence distance) on the warm starts, as baseline for WSS.
- A seed-cluster bootstrap as the interval baseline for seed-dependent claims.

## 8. Overstated claims

| quote | location | what the evidence supports |
|---|---|---|
| "most trained along unrolled one-way chains fail on alternating ones" / "compose mainly along the chains they were trained on" | abstract; Sec. 4 p. 5; Sec. 8 | 25 of 42 unrolled seed-cells fail 2N alternating chains although U4 training includes alternating and minus paths of length <= 4 (App. G) |
| "most editors trained against a probe and all started from a state write pass it without composing" | abstract; Sec. 1 p. 2 | all warm starts pass D; several compose (WS C3-U4 BART weekday all paths; WS C3-U4 and TFcyc one-way) |
| "started from a state-writing editor these objectives do not keep the state write" | abstract; Sec. 1 | true for C1/C1-U4/PC1/PC-U4 on most paths; TFcyc keeps one-way chains (1.00), C1 keeps the T5Gemma weekday plus path, TFinv the T5Gemma alternating path |
| "without it at most 0.41" | Sec. 4 p. 6 | v12 TFcyc 0.62-0.68 and TFinv 0.78-0.79 (BART) without a state target |
| "Composable edits move the slot along its state code" / "Editors that compose move the slot along its code" | abstract; Sec. 5; Sec. 8 | descriptive (CL35) for RRR-16 and identity-trained C3-U4; WS-C1 T5Gemma weekday composes on plus with 0.01 in-plane write |
| "yields orthogonal harmonic planes ... in which state x sits at angle 2 pi k x/N" | Sec. 5 p. 6 | true for ideal codes; measured inter-plane angles not reported |
| "no fixed length of decoded chains certifies composition" | Sec. 6 p. 7 | 2N does not certify (36/199 fail by 4N); longer lengths untested |
| "every editor still takes the first step as a state write (D <= 0.00)" | Sec. 4 p. 5-6 | D = 0.00, i.e. readout agreement; T5Gemma C1/PC-U4 put 0.01-0.02 of the write in the slot planes |

## 9. Required checks

### (a)(i) Statements that binding edits compose

None found. Introduction (p. 2): "binding edits ... did not compose (Section 7)"; Section 7 (p. 8): "Edits that must look
content up elsewhere in the sentence did not compose: ... R100 = 0.01 ... even given oracle routing (median R30 = 0.04)";
Table 9 CL13: "Binding edits do not compose over long chains". The appendix notes that K2 (H-closure) "did not replicate on
five new seeds". Consistent.

### (a)(ii) Latent predictor over-estimation "corrected/fixed"

No claim that the over-estimation was corrected. Appendix D.5 (p. 67): "These repairs are diagnostics that use the gold
state; they do not yield a better predictor"; Table 9 CL15 status includes "Q21 H-nofix"; Section 6: "its errors are mostly
over-estimates (post hoc; Appendix D)". The word "fix" appears only as the v7 unit name "predictor fix (U)" in Table 3, which
is a unit name, not a claim. Consistent.

### (a)(iii) Remark 1 treated as established

No. Section 7 (p. 8): "the first-order account of Remark 1 failed its locked tests"; CL16 status "Remark 1 stays an
unconfirmed explanation"; Appendix C keeps it as a remark with a stated first-order assumption. Consistent.

### (a)(iv) Abstract / introduction / conclusion consistency

Consistent on: the C1 result; forms and constraints; probe labels; S-RRR at N-1 and 4N; full-sequence rank and
fundamental; LC "a fifth"; WSS "screen, not a certificate". Inconsistent or overstated in all three: the path-dependence
explanation (contradicts App. G, M1); "all started from a state write pass it without composing" (abstract and intro;
the conclusion avoids it); "objectives without a state target do not keep it" (abstract and intro; Section 4 lists the
exceptions, conclusion says "kept at most the chains its target constrains"). The conclusion recommends decoding
"alternating" chains as long as the intended use, while the long-chain evidence is one-way only.

### ICML first-stage desk-reject check

| item | finding |
|---|---|
| template | ICML two-column style, line numbers, footer "Preliminary work. Under review by the International Conference on Machine Learning (ICML). Do not distribute." Letter size 612 x 792. OK |
| main text <= 8 pages | Sections 1-8 end on p. 8 (Conclusion); Impact Statement starts p. 8 and ends p. 9; AI Disclosure p. 9; references from p. 9. OK |
| anonymity | "Anonymous Authors", "Anonymous Institution"; PDF metadata author "Anonymous Authors"; no acknowledgements; no self-identifying links. Dates in Tables 3/6 and "Anthropic's Claude" do not identify authors. OK |
| Impact Statement | present (pp. 8-9) |
| AI Disclosure | present (p. 9) but ends with the placeholder "[v11: authors to confirm the wording.]" - not a desk-reject criterion as far as I know, but must be removed |
| verdict | not desk-rejectable on these criteria |

### Round-5 M1-M8 resolution

| round-5 item | status | evidence (page, quote) |
|---|---|---|
| M1 title / "instructions, not states" overreach; scope the claim to identity-trained decoder-objective editors | partly | abstract p. 1 now "editors trained from the identity with the decoder objective alone"; conclusion p. 8 "Trained from the identity ..."; title unchanged ("... Write Instructions, Not States"); Sec. 3 p. 3 still "D <= 0.2 a state write at the first step"; PC editors p. 5 "not instruction writes in the sense of Section 6" without a name |
| M2 warm-start test lacked a positive control and training details | partly | C3-U4 warm start added (Sec. 4 p. 6 "With the state target, the positive control, C3-U4 ..."); beta reported for v12 TF (p. 62); CE drop only for C1 ("falls by at least 3 orders of magnitude"); no start/end losses for other objectives; still 3 seeds and fifth-round confirmation worlds; Table 21 lacks WS editors |
| M3 step-1 check oversold | partly | Sec. 6 heading p. 7 "One decoded step flags instruction writes, not all failures"; "Using the two checks. D needs one decoded step and tells whether an editor's first step leaves the slot at the source"; CL9 and CL36 statements now scoped; but 92/157 not extended to PC/WS cells; "Editors started from a state write pass as well (D <= 0.00)"; abstract "all started from a state write pass it without composing" (new error, M2) |
| M4 latent screen and slot-only reading of the decoder | partly | intro p. 2 "only 13 of 25 failing chains of new warm-started editors, whose damage lies partly outside the slot"; Sec. 6 p. 8 "but only for errors that show in the slot"; CL15 statement unchanged; D_re not computed on warm starts |
| M5 two-attribute reader drift and wording | partly | RC added (D.4 p. 66 "reads all 84 state pairs ... from their clean encodings (1.00)"); Sec. 4 p. 5 gives "as few as 0.16 for C3-U4 (chance: 1/7)"; "in either direction" still in Sec. 4 and CL50; abstract silent; stale p. 57 text fixed ("These chains have 12 plus steps per attribute; the twelfth round ran 24") |
| M6 re-analyses presented as prospective | partly | Sec. 3 p. 3 "Two twelfth-round tests ... were locked before any of their predictions was computed but mostly on chains whose decoded outcomes were already known"; Tables 4/5 still do not flag them; LC re-decoding of known steps disclosed (App. A) |
| M7 chain-length recommendation unsupported beyond 2N | resolved (to 4N) | LC run: Sec. 6 p. 7 "of the 199 one-way units ... 36 fail by 4N (locked; mixed, against our expectation)"; conclusion p. 8 "chains should be as long as the intended use"; still no alternating chains beyond 2N and nothing beyond 4N (M5 above) |
| M8 housekeeping | partly | fixed: "13 rounds v1-v13", G2-0 to G13-0, GPU now 13 rounds (131.3), appendix lettering A-I, counting conventions explained (App. A p. 13); not fixed: AI disclosure placeholder p. 9, Table 12 bootstrap for 1.00, Table 2 pooled paths, "will be released"; new stale items: Table 6 lacks v13, Table 21 lacks WS editors, "224" (should be 225) |

### Thirteenth-round assessment

| unit | what was run | result as reported | assessment |
|---|---|---|---|
| C3-U4 warm start (positive control, WSC + WSD C3-U4) | C3-U4 trained from RRR-16, BART/T5Gemma month and weekday, seeds 59-61 | one-way kept on BART (both domains) and T5Gemma weekday; T5Gemma month one-way in 1 of 3 seeds; alternating kept only on BART weekday; verdicts mixed (WSC both, WSD T5Gemma), H-ws-stay (WSD BART) | Good addition and honestly labelled mixed. But it shows that warm-starting with the state target degrades paths the start already had (BART month alternating 1.00 -> 0.33-0.72), which the text hides ("as for C3-U4 trained from the identity"); in-plane/distance comparison selectively pooled (M3) |
| PC-U4 warm start (WSP) | PC-U4 (beta = 1) from RRR-16, month | H-ws-leave on both backbones (R2N 0.00 on every path, D = 0) | Clear; as expected |
| weekday C1 / C3-U4 (WSD) | C1 and C3-U4 from RRR-16, weekday | BART: C1 leaves, C3-U4 stays; T5Gemma: both mixed (C1 keeps plus 0.83-1.00) | The T5Gemma C1 plus-path result (0.01 in-plane, composes) is the most informative new data point and is only mentioned as an exception |
| WSS (locked screen) | latent readout on all warm-started one-way chains | 23/23 composing predicted; 13/25 failing caught; 9 of 12 misses are C1 | Visible in intro and Sec. 6; correctly narrows the screen's claim |
| LC (4N chains) | 199 units that compose at 2N extended to 4N | 163/199 hold (mixed, against expectation); S-RRR 16/16; RRR-16 fails 3/16 on hour; 33/167 state-supervised fail | The most important addition; visible in abstract, Sec. 6 and conclusion; changed the recommendation |
| ALT (descriptive) | alternating 2N chains for the 89 state-supervised seed-cells | 26 fail; unrolled 25/42, one-step 1/47 | Visible (abstract, intro, Sec. 4), but explained by a training-path story that contradicts App. G (M1); unlabelled in the intro |
| RC (descriptive) | reader on clean encodings and re-encoded decoded sentences | 1.00; no shortfall | Strengthens the drift reading of the two-attribute result; not labelled descriptive in Sec. 4 |

Against-expectation results are visible in the main text: LC ("locked; mixed, against our expectation", p. 7), the
warm-start expectations ("We had expected both constraints and C3-U4 to keep every path; 6 of the 18 locked verdicts are
mixed", p. 6), MP ("locked, against our expectation", p. 8). WSS was "no expectation". Missing: the two TFinv verdicts
against expectation in the 6-of-18 sentence.

Did the conclusions change? Chain length: yes - from "two cycles on both paths" to "a fifth of ... fail within four" and
"chains should be as long as the intended use"; S-RRR at N-1 is now singled out as the only family that held to 4N
everywhere. Objective vs path: partly - the paper now says "Each objective keeps at most the chains its target constrains"
and that C1 "does not fail from the identity only because of the path", i.e. the objective, not the initialisation, decides
on most paths; but the warm-start data (C1 keeping a plus path, C3-U4 losing paths its start had) show both matter, and the
new "trained-path" explanation of the state-supervised failures conflicts with the training recipe.

### Ranked list of what to move to the appendix

1. The bookkeeping paragraph of Section 3 beyond one sentence (224/17/5/79-of-164 detail) -> Appendix A.
2. Section 5 "Freezing the fundamental" detail (locked cells, exceptions, mirror half) -> one sentence + Appendix D.
3. Section 4 target-free beta-grid and residual details (0.02-0.21, beta set) -> Appendix D.
4. Section 6 readout-comparison numbers (3 and 2 of 165, D_re 20) -> Appendix D.3.
5. Section 7 scale/decoder-only enumerations -> a compact table in the appendix with one summary sentence.
6. Constant-vector paragraph's 4/4, 12/12, R1 >= 0.99 list -> Table 2 only.
Use the space for: a Table 1 row for C3-U4 alternating and for LC (4N), a short taxonomy of write types (M4), and the
warm-start table (M3).

## 10. Score and confidence

Score: 6 / 10 (earlier rounds 3, 4, 5, 6, 6). The thirteenth round adds the long-chain test and an honest positive
control, and the bookkeeping is exact apart from one stale count, but the new path-dependence explanation contradicts the
paper's own training recipe, one abstract sentence is false as worded, and the warm-start comparison pools selectively.
These are fixable in text; if M1 is not resolved I would move to 5.

Confidence: 4 / 5.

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

### 数学核对原文（照录）

# Part C - Check of the theory (Appendix C) and of the mathematical statements in the main text

Material checked: Appendix C (setting, Lemma 1, Proposition 1, Proposition 2 with proof, Proposition 3 (a)-(f) with the
equal-amplitude corollary and the N = 4 / K = {1, N/2} remarks, Remark 1), Appendix G (closed-form estimator), and the
main-text uses in Sections 4, 5 and 8. Every proof was followed line by line by hand; the numerical checks below were run
via `run.slurm` (scripts `work/theory_check.py`, output `work/theory_check.out.txt`, and `work/dft_planes.py`).

## C.1 Errors

E1 (main text, Section 5, p. 6; moderate). "Projecting them on the discrete Fourier modes of the cycle yields orthogonal
harmonic planes (k = 1, ..., floor(N/2)), in which state x sits at angle 2 pi k x / N." This is not a property of the DFT.
For the centred code matrix C (n x N), the plane-k vectors are A_k = C f_k^cos and B_k = C f_k^sin; the f's are orthogonal
in R^N (state-index space), but A_k . A_j = f_k^T (C^T C) f_j is zero for k != j only if the Gram matrix C^T C is
circulant, i.e. only if the code is shift-equivariant (the "ideal code" of Appendix C). Likewise "state x sits at angle
2 pi k x/N" holds only if |A_k| = |B_k| and A_k . B_k = 0 (a circle, not an ellipse). Appendix C assumes orthonormal planes
and Appendix D.5 measures ellipticity (>= 0.85) and angular error (<= 0.14 rad), but the paper never measures the angles
between different planes. Numerical check (`dft_planes.py`): an ideal 12-state code in R^64 gives exactly orthogonal DFT
planes; adding i.i.d. noise of 5% of the fundamental amplitude already gives a largest principal-angle cosine of 0.19
between two different planes (0.24 at 20%). Consequences: Lemma 1(c) (squared distance = sum of per-plane terms), the
vote model's per-plane distances and the energy shares "in the slot's planes" are exact decompositions only for orthogonal
planes. Fix: state that the planes are orthogonal for an ideal (circulant) code, report the measured inter-plane angles,
and say how the vote model and the in-plane shares handle non-orthogonal planes (e.g. joint projection on their span).

E2 (internal inconsistency between a mathematical description and a claim; serious for the narrative, not for the
theory). Appendix G (p. 77): "In unrolled variants (U4) each update draws a path type (plus S, minus S, alternating) and a
length S uniformly from {1, ..., 4} ... both editors are updated together." So C3-U4 is trained along minus and
alternating chains (of up to four steps), yet the abstract ("most trained along unrolled one-way chains fail on alternating
ones"), Section 4 ("On chains they were not trained along they compose less"), CL54 and the D.4 reading ("editors trained
along unrolled one-way chains learn to read their own outputs") describe them as trained only along one-way chains. As
stated, the path-dependence explanation is contradicted by the training recipe; the observed fact is a length x path-type
interaction (alternating chains of 2N steps fail although alternating chains of <= 4 steps were trained), not "the chains
they were trained on".

No error was found in the statements or proofs of Lemma 1, Proposition 1, Proposition 2, Proposition 3 or Remark 1 as
stated under their assumptions.

## C.2 Refinements (correct, but should be stated more carefully)

R1. Proposition 2 is a statement about reduced-rank regression proper (projection of the fitted values on their top-r
output directions). Appendix G describes RRR-r as "an ordinary least-squares map B-hat ... then projects it on the top r
right singular vectors of the fitted update". If "fitted update" means the coefficient matrix (B-hat - I), this is a
truncated SVD of the coefficient matrix, which is not RRR and for which Proposition 2 fails: in 300 random ideal codes
(N in {7, 8, 12}, amplitudes U[0.3, 2], 4 worlds with offsets orthogonal to S, rank = dim S minus the lowest-energy
plane) proper RRR always drops the predicted lowest-per-dimension-energy plane (0 of 300 mismatches), while the truncated
SVD of the minimum-norm OLS coefficient matrix drops a different plane in 101 of 300. If "fitted update" means the matrix
of fitted values (samples x features), the implementation is RRR and Proposition 2 applies. The paper should write the
estimator as a formula.

R2. Proposition 2(c) ranks planes by per-dimension energy e_k = 4 a_k^2 sin^2(pi k/N) / d_k, not by the per-plane step
s_k = 2 a_k sin(pi k/N) the main text cites ("s_1 is the smallest only if ..."). "s_1 smallest" implies "e_1 smallest"
(sufficient), but not conversely when a small Nyquist line is present: N = 8, a = (1, 1, 1, 0.35) gives s_4 = 0.70 < s_1
= 0.77, yet e_1 = 0.29 < e_4 = 0.49 and RRR at rank dim S - 1 drops half of plane 1 (rho_1 = 0.5), not the Nyquist line
(checked numerically). The main text should cite e_k or note the Nyquist case.

R3. Proposition 2 assumes slot-only training pairs on an ideal code with world offsets orthogonal to S; Section 5 invokes
it ("When rank is short, a least-squares fit keeps directions in order of their one-step energy and so retains the
fundamental least (Proposition 2)") for full-sequence fits on real encodings, where context directions compete. The locked
rho test (CL32) is the evidence there; the proposition is motivation, and the sentence should say so.

R4. Proposition 1 gives a lower bound (rank >= dim S) for exact steps on an ideal code; the main-text phrase "the bound for
an exact step on an ideal code" is correct, but "needed rank N - 1 wherever we fitted it" (abstract) is empirical
(descriptive CL31) and should not read as a consequence of the proposition. The proof is correct, including the Nyquist
line (the explicit operator Omega - P_S with bias -Delta mu has rank exactly dim S; checked numerically in 9 codes,
residual <= 2e-15, and RRR is first exact at rank dim S in 9 of 9 codes, including codes with missing harmonics and
decaying amplitudes).

R5. Equal-amplitude corollary of Proposition 3: correct. Margin >= lambda (N - 8) a^2 with equality for N = 0 mod 4;
strict one-way failure of the frozen-fundamental chain for N in {3, 4, 5, 7}, ties only (no strict failure) for N = 6 and
8, and no failure for N >= 9 (checked for N = 3..16). Since the confirmatory domains have N in {7, 8, 12}, the equal-weight
prediction is failure only on weekday and ties on compass8; the observed signature on month/hour (N = 12) therefore
depends entirely on unequal weights/amplitudes, which the paper says ("the signature depends on the readout weights").
The main text could add that the locked month/hour freeze predictions are not implied by the code geometry alone.

R6. Remark 1: the partial-sum bound ||B_+ sum_{s<t} c~(x0+s)|| <= ||B_+|| sum_k a_k / sin(pi k/N) holds but is loose
(observed maxima 0.28-0.44 of the bound in 5 random codes); the full-cycle cancellation is exact (residual <= 3e-16) and
the alternating error grows linearly in the number of pairs (checked). The remark rests on first-order error propagation
with error maps ranging outside S; this is an assumption, not a consequence, and the paper rightly keeps the remark as an
unconfirmed explanation (its locked tests A2, A3 failed).

R7. Section 4's argument that "no constant vector can write states exactly" is correct (increments sum to zero over a
cycle, N b != 0). It holds for b != 0; b = 0 trivially fails. It does not exclude a constant vector that decodes correctly
for many steps (the decoder is many-to-one), so "writes states exactly" is the right wording; the conclusion's "steering a
variable that will be edited again needs a write that depends on the current state" is a reasonable but empirical
extrapolation (CL20, CL29).

R8. Proposition 3 (a)-(f): all statements hold in 20,000 random configurations (N in {7, 8, 12}, amplitudes U[0.3, 2],
weights U[0, 3], configurations with a degenerate readout excluded): 0 violations of (a) the exact margin condition,
(b) success at t = 0 mod N/gcd(j, N), (c) failure when the frozen plane's weighted distance exceeds the others',
(d) success below the separation, (f) the mirror condition. The paper's implementation check ("131 of 300" random
configurations correct at step 1 and wrong at step floor(N/2)) is consistent with the rate 0.443 found here (expected
133 of 300, binomial s.d. 8.6). The tie for K = {1, N/2} between x0 + 1 and x0 - 1 (N = 4, 6, 8, 10, 12) and the eta_k
formula (2, or 2 cos(pi g/(2N)) for odd order) were confirmed.

## C.3 Numerical checks run

| check | method | result |
|---|---|---|
| Lemma 1(c) per-plane distances | 200 random ideal codes, all pairs | max abs error 3.7e-14 |
| Proposition 1 (explicit operator, rank) | 9 codes incl. missing harmonics, Nyquist, decaying amplitudes | rank = dim S, residual <= 2e-15 |
| RRR exact first at rank dim S | proper RRR on the same 9 codes | 9 of 9 |
| Proposition 2 (which plane is dropped) | 300 random codes, 4 worlds, rank = dim S - d_low | 0 of 300 mismatches for RRR; 101 of 300 for truncated SVD of the OLS coefficient matrix |
| Proposition 2(c) Nyquist edge | N = 8, a = (1, 1, 1, 0.35) | RRR drops plane 1 first though s_4 < s_1 |
| Proposition 3 (a)(b)(c)(d)(f) | 20,000 random configurations | 0 violations |
| "correct at 1, wrong at floor(N/2)" rate | same | 0.443 (paper: 131/300 = 0.437) |
| equal-amplitude corollary | N = 3..16 | fails N in {3,4,5,7}; ties only N = 6, 8; never N >= 9; min margin = N - 8 for N = 0 mod 4 |
| K = {1, N/2} tie | N = 4..12 even | exact ties |
| eta_k formula | N in {7, 8, 12}, all k | matches |
| Remark 1 | 5 random codes, small error maps outside S | bound holds (0.28-0.44 of it); full-cycle error 0; alternating error linear in pairs |
| DFT planes of a non-ideal code | 12-state code in R^64 plus noise | max inter-plane cosine 0 (ideal), 0.19 (5% noise), 0.24 (20%) |
