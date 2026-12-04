# 负责人第 6 轮：正文按论断重写（分支 `lead/round6`）

- **日期**：2026-12-05
- **基线**：`paper/composability` b926d1d。本分支有两个提交：
  - f9dc113：重写本身，见第 1–4 节；
  - 第二个提交：回应 Claude Code 的第一次核对，见第 5 节。
- **依据**：DECISIONS 的"v10 之后"、PLAN_v10 第 5 节、INTEGRATION_v10，以及 FACTS.md（所有数字都通过宏引用）。
- **负责人已做的检查**：
  - 用 latexmk（pdflatex）编译，没有未定义的引用或文献。第一个提交是 53 页，第二个提交后是 54 页；正文都到第 13 页结束。
  - 按 check.py 的规则 1、2、4 自查通过。规则 3、5 需要 slurm，未跑。
  - 重写的节里没有 overfull 盒子。剩下 5 个都在附录表格和 D\_implementation 里，本轮没有动它们。
  - 正文不含图表约 5600 词，在 6000 词目标以内。
  - 编译前在**构建副本里**临时改了一处，仓库里没有改，见 3.1 第 1 条。

## 1. 改了什么

| 文件 | 内容 |
| --- | --- |
| `main.tex` | 新标题与新摘要；节的 `\input` 改为新文件；在附录中加入 `G_analyses` |
| `sections/01_intro.tex` | 重写：动机收紧；三项发现（指令写入、状态编码、检测与预测）；协议与范围 |
| `sections/02_related.tex` | 压到约 460 词 |
| `sections/03_setup.tex` | 重写为 "Setting and protocol"。定义全部领域，包括 egoside、days-ago、ORD；写明编辑器的训练设置、阈值、读出与 D 的定义；预注册只用一段，写入移除与降级的条件 |
| `sections/04_instructions.tex`（新） | 指令写入：C1、写入几何、编辑器形式（含 CV-best）、视野、TF、ORD、能组合的是什么；放表 1 与 instr 表 |
| `sections/05_state_code.tex`（新） | 状态编码：谱、槽位上秩 N−1 足够（RK）、竞争下牺牲基频（CL32、CL10）、冻结（命题 3 的条件性与被移除的条件）、HP、CL11；放图 4 与图 2 |
| `sections/06_detection.tex`（新） | D 检测指令写入，但不能证明可组合（CL9、CL36）；读出与各基线（CL8、CL34）；放图 5 |
| `sections/07_scope.tex`（新） | 自然文本、规模、留出模板、decoder-only、binding、其他限制（含解码再重编码的耗时说明，m13） |
| `sections/08_conclusion.tex`（新） | 讨论与结论 |
| `sections/G_analyses.tex`（新，附录 "Supplementary analyses"，标签 `app:analyses`） | 从正文移出的细节，基本照搬原段落：读出模型、等权读出、学习基线、相对或绝对指令、理想化预测、预测器误差的两段、留出模板上的交替链、平面形状与旋转、binding 细节、decoder-only 细节 |
| `sections/C_figures.tex` | 删去 instr 表（已移到正文）；移入图 3、图 6 与 scale 表；figC1 的交叉引用改指 `app:analyses` |
| 删除 | `04_decodable_not_composable`、`05_instructions_vs_states`、`06_fourier_slot_code`、`07_prediction`、`08_scope`、`09_conclusion`（内容已并入上面的新文件或附录 G） |

浮动体按出现顺序编号，所以 PDF 里的编号和文件名不一致：

| 文件 | PDF 中的编号 |
| --- | --- |
| fig4 | 图 2 |
| fig2 | 图 3 |
| fig5 | 图 4 |
| instr 表 | 表 2 |

正文全部用 `\ref` 引用，编号变化不影响正文。

## 2. 写作上的原则

- 正文不出现轮次编号，只有第 3 节的协议段例外。
- 正文中不出现 CL 编号、路径、哈希或 "the lead"。
- 凡是 descriptive 或 exploratory 的结果，都在句中当场标明。
- 引用跨格子的极值时，写明格子集合。
- **失败的预测和被移除的条件**：对正文用到的每个论断，负责人都对照了 FACTS 第 5、6 项。凡涉及正文内容的，都在对应段落当场写出，或指向附录 A。本轮新增三处：
  - 第 4 节："a locked prediction that on BART-base it would reach R\_N ≥ 70% on every weekday and month seed failed on one of the three month seeds"。对应 v1 P5：C3 在 month 上 seed 43 为 0.444，低于 0.70。
  - 第 5 节：v2 R3 的失败。weekday 与 month 的差都是 0。第一个提交把它误写成组合，第二个提交已改正，见 5.1。
  - 第 7 节：9B 的冻结特征后面注明 "with one month condition removed before the lock"。对应 v8 G3 被移除的 F{1} 条件。
- **摘要与标题**：摘要只用已确认或已判定的结果，并写明两个保留：增益主要在格子层面，以及有被移除的条件。decoder-only 只有 Gemma 2 2B 一个家族可评估（CL25 为 partial），按 PLAN v9 第 7 节"部分复现"一行处理：
  - 摘要不写 decoder-only；
  - 标题限定为 "Edits of Encoder Representations"；
  - 第 7 节逐项写出。
- "能组合的编辑器都用了干净编码"只作为观察来写，措辞是 "In our experiments"。

## 3. Claude Code 要做的

### 3.1 核对（CPU 任务，用 srun 提交到 defq）

1. **修 `thresholds.tex` 里一处未译的中文**：v3 S5\_original 一行有 "A1-A3, R1-R2, B3 的方向与 BART 一致"，pdflatex 遇到它会报致命错误。在 `scripts/locked_en.py` 中把它译成英文，例如 "A1-A3, R1-R2, B3 in the same direction as on BART"，然后重新生成。顺带用 `grep -P '[\x{4e00}-\x{9fff}]' paper/generated -r` 查一下还有没有别的中文。
2. 运行 check.py（含第 5 步 FACTS 核对）与 build\_claims.py；用 tectonic 编译，确认三点：
   - 没有未定义的引用或文献；
   - 重写的节没有 overfull；
   - 页数约 53。
3. **逐句对照 FACTS.md**：重点核对引言、摘要、结论，以及第 3–7 节每个带数字或比较的句子。发现与事实表或台账冲突就停下报告，不要自行改负责人的措辞。负责人特别想确认以下几处：
   - **第 3 节**："Of the 224 predictions locked in the first nine rounds, 17 were removed or demoted ..., 3 of them removed outright where the latent simulation put the outcome on the wrong side of the hypothesis"。
     - 三个被移除的条件，是否都是因为 dev 或潜空间模拟落在了错误的一侧？
     - 其中 LoReFT-C3U4 在 T5 month 上的那一条，移除理由是否就是这个？
     - 不是的话请报告。
   - **第 4 节**："In all our experiments, every editor that composed was fitted on clean encodings or trained towards them"。请在台账里查有没有反例，也就是不用干净编码却能组合的编辑器。
   - **第 4 节**：新增的 v1 P5 一句。确认三点：
     - v1 的 C3 就是正文里的 one-step C3；
     - v1 的骨干只有 BART-base；
     - 失败的只有 month 的一个 seed。
   - **第 5 节**：新增的 v2 R3 一句。确认 R3 锁定规则的含义：single(natural) − single(scrmax) ≥ 0.20 at r = N−2。负责人把它理解为"自然顺序在 N−2 上比最乱的顺序更常组合"，请核对这个理解。
   - **第 5 节**："it held in all 8 locked cells (on month, one-way ...; Table 1)"。确认两点：
     - `\CLfiveVoneN` 的 8 个 v4 V1 格子，就是"冻结特征成立"的那 8 个；
     - 括号里的 month 数值来自表 1 的 ST 格子（v5），不是 V1 格子。如果这样混写会误导，请提出改法。
   - **第 6 节**："for instance closed-form operators below their rank threshold, whose first step already reads as a state write"。在 DA 的 92 个误放格子里，这类算子是否占多数？
4. 核对通过后，把 `lead/round6` 快进合并进 `paper/composability` 并推送。

### 3.2 第三轮对抗式审稿（合并之后）

做法同第二轮。开三个没看过写作过程的子代理，结果按原格式写进 `REVIEW_LOG.md`（第三轮），不要据此改正文：

1. **审稿**：只给编译好的 PDF 和前两轮的审稿要求。告诉它这是一篇 ICML 2027 投稿，请按 ICML 审稿人的标准独立打分（仍用 1–10，便于与前两轮比较），并且：
   - 给出第一阶段的判断：ICML 2027 先由 AC 筛掉 "would clearly not be accepted" 的稿子，它会不会被筛掉，理由是什么；
   - 对照第二轮列出的 M1–M9，逐条说明是否已解决；
   - 现在的版式还不是 ICML 模板，正文约 13 页单栏，不要因为篇幅扣分。但请列出：如果正文只能有 8 页 ICML 双栏，哪些内容必须留在正文，哪些可以移到附录。
2. **数学核对**：只给附录 C（第 4 轮修订后的版本）；逐行检查引理 1、命题 1–3、"When the signature appears" 一段与 Remark 1。
3. **论断审计**：给 PDF、FACTS.md 与 claims.yaml。对摘要、引言、结论以及第 3–7 节中每个带数字或带比较的句子，判为 SUPPORTED、SCOPE、STATUS 或 UNSUPPORTED。

子代理不得安装任何软件包。集群上没有 pdftotext，读 PDF 用 `.venv` 里现成的 pypdf。

## 5. 第二个提交：回应第一次核对

Claude Code 的第一次核对（本地提交 ea4d118，未推送）找出第 5 节两处与台账冲突，另有四条提醒。负责人逐条核对了台账，全部采纳。

### 5.1 改了什么

| 位置 | 问题 | 改法 |
| --- | --- | --- |
| 第 5 节，v2 R3 | "single" 是单步成功率，不是组合 | 改为："at rank N−2 the natural order would give higher single-step success than a maximally scrambled one; it failed, as single-step success was the same under both orders" |
| 第 5 节，冻结段 | "held in all 8 locked cells" 把镜像也算了进去；括号里的数来自 ST，不是 V1 | 拆成两半：冻结基频的一半在 V1 的 8 格、BART 自然文本、9B weekday 上成立；T5 自然文本与 9B month 的单向条件被移除，按失败计；镜像一半为 mixed，6/8，hour 在两个骨干上都不成立。month 的数值改为 "Table 1 shows it on month"，不再说它们就是锁定格子。原来段末关于被移除条件的一句移到这里 |
| 表 1 标题 | 数值与判定可能来自不同的 world | 写明每行的数值来自一组确认 world；"decided" 列是该行锁定检验的结论，那次检验可能用了别的 world 或 seed |
| 摘要 | "almost no chain survives the second" 不适用于展开训练 | 改为 "their chains break by the first step past the training horizon, which for one-step training is the second step"；结论第一段的 "executes once" 改为 "carries out ... over one step or several" |
| 第 5 节，FF | BART 与 9B 的秩都低于 N−1，容易和 T5 的 4 格混淆 | 改为 "The other ranks we tried were below N−1, where Proposition 1 rules out an exact map for an ideal code: there, ... helps only partly on BART-base ... and does not repair the operator at 9B--9B" |
| 引言、结论 | "before their lock" 与第 3 节和 CL37 的 "before or at" 不一致 | 统一为 "before or at their lock" |
| 第 5 节，CL7 | 13 = 6 + 7，9B 在 13 之外 | 改为 "13 of 13 ... on the two main backbones (6 of 6 ... and 7 of 7 ...), and in both domains of a second locked test at 9B--9B" |
| 第 6 节，D 的误放 | 45 + 34 个是构造出来的算子，审稿人可能说它们抬高了误放率 | 补上训练编辑器的数：所有用状态目标训练的格子都满足 D ≤ 0.2，其中 10 个不组合（da.json 的 `accept_trained_state`） |

### 5.2 新增的 7 个宏

宏写在 `claim_map.yaml`。`v4_v2b_held` 是新的派生量，加在 `build_claims.py` 的 DERIVED 里。负责人在 `generated/numbers.tex` 末尾手工追加了这 7 行，只是为了本地编译；请用脚本重新生成。

| 宏 | 论断 | 来源 | 本地算得的值 |
| --- | --- | --- | --- |
| `\CLtwelveMirrorHeld` | CL12 | derived `v4_v2b_held`：v4 V2b 中 cls 为 H-ms 的格子数 | 6 |
| `\CLtwelveMirrorN` | CL12 | v4 predictions.json `V/V2b/n` | 8 |
| `\CLtwelveMirrorBartHour` | CL12 | `V/V2b/cells/bart~1hour/value` | 0.00 |
| `\CLtwelveMirrorTfiveHour` | CL12 | `V/V2b/cells/t5~1hour/value` | 0.22 |
| `\CLthirtysixTrainedN` | CL36 | v10 da.json `accept_trained_state/cells` | 32 |
| `\CLthirtysixTrainedAccepted` | CL36 | `accept_trained_state/accepted` | 32 |
| `\CLthirtysixTrainedFail` | CL36 | `accept_trained_state/accepted_not_composable` | 10 |

正文只用了 `MirrorHeld`、`MirrorN`、`TrainedN` 和 `TrainedFail`。另外三个只进 FACTS.md，供论断审计核对。

### 5.3 Claude Code 要做的（取代 3.1 的第 1–2 条，3.1 第 4 条与 3.2 不变）

1. 把本地的 ea4d118 rebase 到新的 `origin/lead/round6` 上。两边改的文件不重叠。如果 `generated/numbers.tex` 或 `claims.yaml` 冲突，取负责人的版本，下一步会重新生成。
2. 用 srun 在 defq 上重新生成 `claims.yaml`、`generated/numbers.tex` 与 `FACTS.md`（build\_claims.py 与 facts.py）。确认上表 7 个宏的值一致，然后跑 check.py，再用 tectonic 编译。负责人本地编译的结果是 54 页，正文到第 13 页。
3. 核对 5.1 表里每一行的新措辞，对照台账和 FACTS.md。还有冲突就停下报告。特别请确认三点：
   - `accept_trained_state` 的 32 个格子确实都是用状态目标训练的编辑器；
   - 这 32 格是 165 格的子集；
   - "Most of these are closed-form operators below their rank threshold or with a plane frozen by construction" 与你重算的 45 + 34 个一致。
4. 第三轮审稿的子代理用 `.venv` 里现成的 pypdf 读 PDF，不要安装任何东西。

## 6. 投 ICML 2027 后新增的两件事（第三轮审稿完成之后做）

会议已定为 ICML 2027：摘要 1 月 14 日、全文 1 月 22 日截止（AoE），正文上限 8 页双栏，见 DECISIONS 的"会议"一节。

### 6.1 模板试排（只量页数，不改正文）

1. 从 icml.cc 的 ICML 2027 Author Instructions 页下载官方样式文件与示例论文。拿不到就停下报告，不要拿别的年份的样式冒充。
2. 在临时分支 `icml/fit-test` 上把 `main.tex` 套进 ICML 2027 模板。这个分支可以推送，但不合并。要求：
   - 匿名、双栏；
   - 正文到结论为止，附录照旧放在参考文献之后；
   - 图表按现在的内容放成单栏或通栏；
   - 不改任何措辞，不删内容。
3. 报告：
   - 正文到结论末尾共几页，超出 8 页多少；
   - 每个图表放在哪一页、占多大；
   - 有没有 overfull，样式需要的包是否齐全。

   不安装任何包；缺包就报告。

### 6.2 为第 7 轮和 v11 收集事实（只读，不用 GPU）

1. **第九轮基线的实现细节**：附录 D 完全没有写。范围是 B1 的均值差、单对差与读出索引向量，B2 LoReFT，B3 满秩与 MLP，B4 的 U8、U16、Urand，B5 旋转，B6 解码再重编码。
   - 从 PLAN\_v9 附录 A、v9 的代码与配置、REPORT 和 DEVIATIONS 里整理成表：参数化、作用位置（层、token）、秩、目标、学习率、更新次数、seed、准入规则、所用的 world。
   - 每一项注明出处（文件与行号），存为 `paper/notes/IMPL_V9.md`。
2. **v11 可行性**：候选单元见分支 `lead/review-ai1` 上 `paper/REVIEW_AI_1.md` 的第 2 节，有 DS、DX(a)、DX(b)、SC 四个。对每个单元写明：
   - 需要哪些检查点、编码和链，它们是否已经存着；
   - 用 GPU 还是 CPU，估计 GPU 小时。

   存为 `paper/notes/V11_FEASIBILITY.md`。
3. 两份笔记提交到 `paper/composability`，在第三轮审稿完成之后提交。`lead/review-ai1` 暂不合并，也不要给任何审稿子代理看。

## 7. 之后

负责人回应第三轮审稿与外部 AI 审稿，写第 7 轮修改与 PLAN\_v11。之后依次是：

1. v11；
2. 在 ICML 模板上压到 8 页，补上 Impact Statement 与 AI Disclosure Statement；
3. 第四轮审稿；
4. 复现审计、匿名代码包与匿名性检查。

## 8. 第三个提交：回应第二次核对

Claude Code 第二次核对找出 A、B、C 三处冲突。负责人对过台账，全部采纳。其中 B 牵出一处更要紧的披露，见 8.1 表中"第 5 节，FF"一行。

### 8.1 改了什么

| 位置 | 问题 | 改法 |
| --- | --- | --- |
| 摘要 | C1-U4 第 5 步仍有链存活（weekday plus 的三个 seed 为 0.975、0.725、0.744），第 7 步才全部为 0；C1-UN 第 8 步仍有 0.23–0.76 | "their chains break within a few steps past the training horizon, at the second step for one-step training" |
| 第 4 节 | 同一个问题："fail just past it" 说得太紧，TFcycU 那句也是 | 改为 "fail within a few steps past it"；"TFcycU past its horizon" |
| 第 5 节，FF | 一是 T5 上做过 r = 13 的探索性 FF，这个秩不低于 N−1，所以 "The other ranks we tried were below N−1" 不对。二是负责人核对 v4 R1 时发现：Q16 的 4 个锁定格子正是按 v4 探索性结果挑的（composability\_mechanisms\_v4/PLAN.md 第 223 行："这四格在 v4 中 FF-r = 1.0"）；而 v4 R1 里 T5 上另外 4 个 r ≥ N−1、RRR 失败的格子（hour r11、r12；compass8 r7、r8），FF 最多只到 0.45。v4 与 v5 的 FF 代码相同（lib4.py 与 lib5.py 的 `solve_ff`、`fit_rrr4` 只差训练 world），所以这是同一方法的反例，必须写 | 改为：FF 在 4 个锁定格子修复了全序列算子；写明这 4 格是按早先的探索性结果挑的，其余 4 格最多 0.45；"On BART-base and at 9B--9B the ranks we tried were below N−1" |
| 第 6 节，D | `da.py` 第 21 行按前缀过滤，把 P2a、P2b、P2c 也排除了。composability\_mechanisms\_v5/PLAN.md 第 215 行明确把它们列为状态监督编辑器，数据里它们的 family 也是 state | 措辞不变，在源头改数据，见 8.2 |

Claude Code 说 v4 的 FF 构造与 v5 不同。负责人比对了两份代码，只有训练 world 不同。如果还有别的差别（例如平面的估计方式），请指出。

### 8.2 C 的处理：在源头改 `da.py`

1. `experiments/composability_mechanisms_v9/da.py`：trained-state 的过滤只排除 F、RRR、FF 开头的闭式算子与手术，不再排除 P2。
2. 用 srun 在 defq 上重跑 DA（CPU），然后对比新旧 `da.json`：
   - 只允许 `accept_trained_state` 变化，预期从 32 格变为 41 格，不组合的从 10 格变为 13 格；
   - 其他字段有任何变化，就停下报告。
3. 在 `experiments/composability_mechanisms_v9/DEVIATIONS.md` 记一条：日期；原因（前缀过滤误排了 P2a–c）；影响（只有 `accept_trained_state`，描述性结果，不涉及任何锁定判定）。
4. 正文措辞不变。`\CLthirtysixTrained*` 三个宏由 build\_claims.py 更新为 41、41、13。

### 8.3 新宏

| 宏 | 论断 | 来源 | 本地算得的值 |
| --- | --- | --- | --- |
| `\CLtenOtherN` | CL10 | derived `v4_r1_t5_other_n` | 4 |
| `\CLtenOtherFFMax` | CL10 | derived `v4_r1_t5_other_ffmax` | 0.45 |

- 派生函数 `_v4_r1_t5_other()` 加在 `build_claims.py` 里。它取 v4 R1 中 T5 上 r ≥ N−1、RRR 的单向 R\_2N < 0.90、且不属于 v5 Q16 四格的格子。
- CL10 在 `claim_map.yaml` 里加了一条 note，说明锁定格子是怎么挑出来的。
- 负责人在 `numbers.tex` 末尾手工追加了这 2 行，只为本地编译。

### 8.4 Claude Code 要做的（取代 5.3）

1. 本地的两个未推送提交：
   - 保留 f38808b（翻译），把它 rebase 到新的 `origin/lead/round6` 上；
   - 丢掉 86f23e1。它只含生成文件，下一步会重新生成。
2. 按 8.2 改 `da.py`、重跑 DA、对比 `da.json`、记 DEVIATIONS，提交到 `lead/round6`。
3. 用 srun 在 defq 上重新生成 `claims.yaml`、`numbers.tex` 与 `FACTS.md`。确认以下宏的值：
   - 5.2 表的 7 个宏，其中 `\CLthirtysixTrained*` 现在应为 41、41、13；
   - 8.3 表的 2 个宏。

   然后跑 check.py，再用 tectonic 编译。负责人本地是 54 页，正文到第 13 页。
4. 核对 8.1 表的每一行。还有冲突就停下报告。
5. 之后照旧：推送并快进合并（3.1 第 4 条）；第三轮审稿（3.2 节）；ICML 试排与两份笔记（第 6 节）。
