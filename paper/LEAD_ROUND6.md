# 负责人第 6 轮：正文按论断重写（分支 `lead/round6`）

- **日期**：2026-12-05
- **基线**：`paper/composability` b926d1d。本分支只多一个提交。
- **依据**：DECISIONS 的"v10 之后"、PLAN_v10 第 5 节、INTEGRATION_v10，以及 FACTS.md（所有数字都通过宏引用）。
- **负责人已做的检查**：
  - 用 latexmk（pdflatex）编译：53 页，没有未定义的引用或文献。正文占第 1–13 页，结论在第 13 页上半页结束。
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
  - 第 5 节："a locked prediction that the natural order would compose more often than a maximally scrambled one at rank N−2 failed"。对应 v2 R3：weekday 与 month 的差都是 0。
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

1. **审稿**：只给编译好的 PDF 和前两轮的审稿要求，独立打分；对照第二轮列出的 M1–M9，逐条说明是否已解决。
2. **数学核对**：只给附录 C（第 4 轮修订后的版本）；逐行检查引理 1、命题 1–3、"When the signature appears" 一段与 Remark 1。
3. **论断审计**：给 PDF、FACTS.md 与 claims.yaml。对摘要、引言、结论以及第 3–7 节中每个带数字或带比较的句子，判为 SUPPORTED、SCOPE、STATUS 或 UNSUPPORTED。

子代理不得安装任何软件包；读 PDF 用 pdftotext 或 tectonic 自带的工具。

## 4. 之后

负责人回应第三轮审稿之后，依次做三件事：

1. 复现审计；
2. 发布包；
3. 会议模板。这一项需要负责人先定会议。
