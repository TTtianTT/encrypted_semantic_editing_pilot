# 负责人第 7 轮：回应第三轮审稿与外部 AI 审稿，改成 ICML 稿

- **日期**：2026-12-05
- **基线**：`paper/composability` 9d30b26。
- **材料**：
  - REVIEW\_LOG 第三轮：审稿、数学核对、论断审计，以及 Claude Code 的核实备注；
  - `lead/review-ai1` 上的 REVIEW\_AI\_1.md；
  - `notes/IMPL_V9.md` 与 `notes/V11_FEASIBILITY.md`；
  - `icml/fit-test`（fd2bcd3）。
- **三条线并行**：

  | 线 | 谁 | 分支 | 内容 |
  | --- | --- | --- | --- |
  | A | Claude Code | `experiment/composability-mechanisms-v10` | v11，见 `PLAN_v11.md` |
  | B | Claude Code | `cc/round7`（从 9d30b26 开） | 表格、台账与附录，只用 CPU，见第 2 节 |
  | C | 负责人 | `lead/round7` | 正文改成 ICML 稿，以及附录 C 与 G，见第 3 节 |

- **文件分工**（避免冲突）：
  - B 线可以改：`scripts/`、`generated/`、`claim_map.yaml`、`claims.yaml`、`FACTS.md`、`references.bib`，以及附录 A、B、D、E、F 的源文件。`C_figures.tex` 只改命名和轮次标签。
  - C 线改：`main.tex`、正文各节，以及附录 C、G。
  - B 线不碰 C 线的文件，反之亦然。需要对方改的，写进各自的报告。

---

## 1. 决定总表

处理方式写在"决定"栏；"谁"一栏中：

- **A**：v11；
- **B**：Claude Code 的表格、台账与附录；
- **C**：负责人改写正文与附录 C、G。

除了标明"不采纳"或"部分采纳"的，全部采纳。

### 1.1 第三轮审稿的主要意见

| 编号 | 意见 | 决定 | 谁 |
| --- | --- | --- | --- |
| M1 | 范围与实际意义；没有"第二个组件" | CONS（两个独立训练的编辑器交替作用，外加冻结的下游读取器）。摘要明写范围："单 token 属性、编码器–解码器的复述任务" | A、C |
| M2 | 秩的切分把拟合位置与作用位置混在一起 | FA 的 2×2。v11 之前一律写 "full-sequence operators need more rank; slot-only operators do not"；摘要里的 "because" 只在 H-fit 成立时保留 | A、C |
| M3 | 无目标约束只试了一个 β；"constraints are met" 说过头；缺少只用标签的状态目标 | PC、TFβ、WL。"met" 改为按 TFβ 的权衡曲线写；"The state target is needed" 按 PC 与 TFβ 的判定重写 | A、C |
| M4 | 汇总句把移除的条件算作成立；"decided" 没有说明是否符合预期 | ① 汇总句按原阈值给数（9B："four of six under the original thresholds"；自然文本：T5Gemma 的冻结条件为 0.31，未满足），由 C 做。② 表 5 加"负责人的预期"一列，每轮从锁定提交时的 PLAN 原文提取（`git show <lock>:PLAN.md`），注明文件与行号；没写预期的记"无"；"decided" 拆成"符合预期""违背预期""无预期"三类，确认率按三类重算，并给宏。这部分由 B 做，正文措辞由 C 定 | B、C |
| M5 | 读出被写成了验收检查 | 改为 "screen" 或 "predict"。读出的误放与 D 的并列给出：高估 6,601、低估 2,656；T5Gemma 留出模板上 482 比 27；成功精度 0.85–0.96。写明读出需要该实例每个候选状态的干净编码。结论里 "both properties can be checked without decoding a chain" 删去 | C |
| M6 | 边界上的区间退化；"at most 0.00" | 表 1 在 0 或 1 处改用 Clopper–Pearson（B）；正文一律写"数值与 n"（C）；表 2 每行给合并值、n 与区间（B） | B、C |
| M7 | 附录难审计；有匿名风险 | ① 表 8 全部改成文字或数学记号，去掉内部标识符，剩下的术语进一张词汇表（B）。② 所有表中的提交哈希改为轮次与锁定日期（B）。③ 表 6、9 去掉文件名、`precheck_*` 与 "(DEVIATIONS n)"，改成平白的描述（B）。④ 提到 "claim ledger" 的地方，改指新加的"论断—状态—所在节"表（B 生成，C 改引用）。⑤ 匿名补充材料包，1 月做，现在先定规格（B）。⑥ 正文加一段，说明研究是分轮、按上一轮结果设计的，以及在这种情况下预注册能保证什么、不能保证什么（C） | B、C |
| M8 | 四处措辞超出检验 | 第 1.3 节的 4、9、10、11 | C |

### 1.2 第三轮次要意见

| 编号 | 决定 | 谁 |
| --- | --- | --- |
| 1 | 附录 B 的 "(footnote in Section 3)" 指向不存在的脚注，改掉 | B |
| 2 | 附录 D 的 0.033 / 0.050 与表 12 的 0.029 / 0.048 不一致：两者的总体与口径不同，在附录 D 写明 | B |
| 3 | 第 6 节每个总体用一句话定义：66 / 82、33 / 165 / 157、132 | C |
| 4 | 命名统一：图、表 11 与正文一律用 RRR-r（全部 token）与 S-RRR-r（槽位）。图 2 图例去掉轮次标签 | B（图、表）、C（正文） |
| 5 | "keeps the source state" 改为 "reads as the source state" | C |
| 6 | 表 7：H-alloc 改为"在锁定的格子里（秩 ≥ N−1），保留基频修复了全序列算子"；H-inspan 注明"提出的原因，复现不稳定" | B |
| 7 | s₁ 的结论旁写出振幅条件（命题 2(c)） | C |
| 8 | 计时段删除 | C |
| 9 | 视野大于 4 的结论加限定：3 个通过准入，只在 BART weekday 上判定 | C |
| 10 | 表 1 的标题去重；"decided" 一列拆成"状态"与"假设"两列 | B（表）、C（标题） |
| 11 | 参考文献 [22]、[26]、[29] 补全作者 | B |
| 12 | 为什么没试 Llama 与 Mistral：B 给出事实，C 写一句 | B、C |
| 13 | ORD 上 T5Gemma 的 RRR-16 失败 | A（FA 的 ORD 分支） |
| 14 | 命题 1、2 作为支撑引理呈现，不当成贡献 | C |

### 1.3 第三轮"可能说过头的论断"与必查项

1–12 全部由 C 改写，第 13 条由 B 改（同 1.2 第 6 条）。要点：

- **2**："give up" 改为 "retain least"，并给出保留比例：0.12–0.89 对其余平面 ≥ 0.53。
- **4**："flags every decoder-trained editor that takes the decoded step (33 of 33) and none of the 165 closed-form or state-supervised cells"。"no editor that writes states" 是按定义成立的，删去。
- **5、6**：按原阈值计数。
- **7、8**：见 M5。
- **9**："The form of the editor does not change what the one-step objective writes"。同时写明：在状态监督下 LoReFT 在 T5Gemma month 上失败，而它的秩 16 高于闭式算子在 T5Gemma month 上需要的 13，所以不是容量问题。
- **10**：按 PC 与 TFβ 的结果写。
- **11**：补一行"循环和"论证：精确的状态写入在一圈上的写入之和为零，常数向量 b 的一圈和是 N·b，所以只能是 b = 0。
- **12**："we prove" 改为"we give conditions under which"。
- **必查项 a(i)**：表 5 中 name3 与 bind3fix 的行标为"control (no routing)"，由 B 做。

### 1.4 数学核对（附录 C，全部采纳，由 C 改）

- **引理 1**：
  - (a) 补一句"F 行满秩，所以 col(C̃) = S"；
  - 补一句 x ∈ ℤ\_N 在 cos(θ\_k x) 中有定义；
  - 写明 Ω 在 ℝⁿ 上按零延拓。
- **命题 1**：其后的叙述写明，"多于 N−1 个方向"说的是非理想编码，并指向第 5 节。
- **命题 2**：
  - 要求 1 ≤ r < dim S；
  - 写"K 中的每个平面"；
  - Ky Fan 的等号条件用 YYᵀ 的特征空间表述；
  - (c) 的 "that is" 一句限定为 k ∈ K；Nyquist 一项以 N 为偶数且 N/2 ∈ K 为条件；
  - (c) 的证明中，"丢失的方向"改为"落在 e 最小的平面里"；
  - 并列情形写明"最小化解不必保持平面分解"；
  - 叙述中"就是命题 3 的冻结平面"只在恰好丢掉一个平面时成立；
  - 删去 "as first stated in the plan"；
  - "most degraded plane" 给出定义，或者删去。
- **命题 3**：
  - (e) 改为"在 K 的各平面上的投影与 c(x₀) 相同"；
  - 多个 world 时写 c\_w(y)；
  - 边际（margin）给出定义。
- **"When the signature appears"**：
  - 去掉 "odd N"，改为"对所有 N ≥ 9"。这个界是紧的；N = 8 是平局，平局按错误计；
  - 删去 "requires the fundamental to carry a large share"，改成正确的必要条件（与其余平面最弱的分离比较），并写明"份额 > 1/2"只是失败那一半的充分条件；
  - 删去 "not generic"；
  - "by (e)" 改为"两条链都在第 1 步失败"；
  - 写明 300 个随机构型的分布，B 提供（见第 2 节 B12）。
- **Remark 1**：
  - 假设写明 range(B±) ⊥ S；
  - 定义 minus 算子为 (Ω⁻¹ − I)P\_S；
  - "otherwise it grows linearly" 限定为 (B₊ + B₋Ω)c̃(x₀) ≠ 0 的起点；
  - "alternating drifts more" 限定为"对长链，除非 B₋Ω ≈ −B₊"。

### 1.5 论断审计（第三轮）

| 编号 | 决定 | 谁 |
| --- | --- | --- |
| 1、2 | 表 2 改为合并值、n 与区间，逐 seed 的范围放在括号里或附录，并给范围的宏。另外核对 `\CLtwentyoneLConeRtwo`（0.01）与合并值 `\CLtwentyoneLoReFTRtwoBartVal`（0.04）为什么矛盾：查明是格子集合或路径不同，还是宏写错了，然后改正 | B |
| 3 | 给 r\* 加宏（CL31）：BART hour 12、compass8 8；T5Gemma month 13、hour 32、compass8 16；L–L month | B |
| 4 | v1 P5 加进 CL4 的反例 | B |
| 5 | 协议常数（600、1200，B4 实际用的 2400，seed）作为宏，注明出处；正文写 "600 updates unless stated" | B、C |
| 6 | BART 上 FF 的最大值（0.54）作为宏，放在 CL10 下 | B |
| 7 | 删去"打乱顺序时排序会变"一句 | C |
| 8–10（STATUS） | 摘要与第 8 节的秩结果写明描述性或判定的状态；引言的冻结一句补上留出模板上的失败与镜像为 mixed；"keeps the slot on its code" 写明是描述性的 | C |
| 11–17（SCOPE） | 逐条加限定：常数向量的学习率是在 dev 上选的；视野大于 4 的情形；"in every world" 的范围；D 的总体，以及"takes the decoded step"；"at least 1.00 on five further seeds" 改为逐 seed 最小值 0.98；"the rest on three seeds" 列出例外；"a full cycle reveals the rest" 改写；命题 2 逐平面为 49/58；decoder-only 写明"one domain (weekday)" | C |
| 18 | 台账自相矛盾的三处：CL21 的两个宏；CL14 的反例列表与状态；CL37 的 224 写明只覆盖 v1–v9 | B |
| 19 | 加宏：v2 R3 的两个差值、C1 的秩 16、RK 规则中 50% 的界、表 2 中 CV 的 D 范围、TFcycU 的 0.95。CL21 的移除理由在台账里写为"锁定前在 dev 上的潜空间模拟（sim9.py）" | B |

### 1.6 外部 AI 审稿（REVIEW\_AI\_1，按其第 1 节）

| 编号 | 决定 | 谁 |
| --- | --- | --- |
| W8 | 附录 D 补第九轮全部基线，外加一张实现汇总表：骨干 × 编辑器族 × 层与 token × 秩 × 目标 × 更新次数 × 学习率 × seed。按 IMPL\_V9 写，那 10 条出入逐条处理（见 1.7） | B |
| W4 | 第 3 节加一句：C3 的状态目标就是 C1 已经在用的同一个目标句的编码，训练时不多用任何标签；多出来的只是读出所需的候选状态集合 | C |
| W9、W10 | 相关工作加幂等性与编码器–解码器对齐（IGN、REED-VAE、Encoder–Decoder Manifold Alignment），文献写入前逐条核对出处。另加一句区分权重编辑。DAS 交换干预的说明也放在这里（见 PLAN\_v11 第 0 节） | C |
| W6、Q7 | oracle 路由的结论写进第 7 节，一句话 | C |
| Q4 | 见 1.3 第 9 条 | C |
| W5、Q1、Q2 | DS、DX | A |

### 1.7 IMPL\_V9 的 10 条出入

全部写进附录 D，由 B 做：

| 编号 | 处理 |
| --- | --- |
| 1 | B4 实际用了 2400 次更新 |
| 2 | LoReFT 的初始化 W = R、b = 0；作用在编码器输出的全部 token 上，与原 ReFT 不同 |
| 3 | MLP 的初始化 |
| 4 | 查出 B1b 的 x₀ 是哪个词，写明 |
| 5 | B1c 的 minus 方向 |
| 6 | **B5 用的是该 world 自己在 confirm 中的干净编码**：写明这是逐实例的"神谕"构造，不是留出评测。C 同时检查正文中旋转编辑的措辞 |
| 7 | 查清 confirm7 的来历，改正 DEVIATIONS 与附录 |
| 8 | 计时段已删，附录里如仍保留计时，写明 batch |
| 9 | batch 8、micro-batch 2 |
| 10 | 准入阈值 0.90 引自哪一轮的规则 |

---

## 2. B 线：Claude Code 的任务（`cc/round7`，只用 CPU）

这一线与 v11 的锁定前工作并行，不占 GPU。完成后先报告，经负责人同意再合并进 `paper/composability`。

- **B1**：表 8 全部改成文字或数学记号，原始字典与列表一律不出现。做法：
  - 扩充 `locked_en.py` 的逐行英文覆盖；
  - 剩下的符号（E\_iso、κ\_N、S6、scrmax、σ\_max 等）进一张词汇表；
  - 改完给负责人 10 行样本先看。
- **B2**：所有表中的提交哈希改为"轮次 + 锁定日期"。补充材料单独列出每一轮的 protocol 与 lock 文件及其 SHA-256，不含作者信息，也不含 git 对象。
- **B3**：表 6 与表 9 去掉文件名、`precheck_*` 与 "(DEVIATIONS n)"，改成平白的描述。
- **B4**：新加"论断—状态—所在节"表，由 `claim_map.yaml` 生成，放在附录 A。
- **B5**：表 5 加"负责人的预期"一列，见 1.1 M4②。
  - 规则：只认锁定提交时 PLAN 里写着的预期；
  - 每一条注明文件与行号；
  - 三类计数与确认率给宏。
- **B6**：表 1：
  - 在 0 与 1 处用 Clopper–Pearson；
  - "decided" 一列拆成两列；
  - 标题由负责人改，你只告诉负责人表的结构变成了什么样。
- **B7**：表 2 改为合并值、n 与区间；逐 seed 的范围给宏；并查明 1.5 第 1 条的矛盾。
- **B8**：台账与宏：1.5 第 3、4、5、6、18、19 条，以及 1.2 第 6 条。
- **B9**：图与表 11 的命名统一；图 2 图例去掉轮次标签。
- **B10**：参考文献 [22]、[26]、[29] 补全作者；附录 B 的悬空脚注。
- **B11**：附录 D：第九轮基线一段与实现汇总表（1.6 W8、1.7）；0.033 / 0.050 与 0.029 / 0.048 的说明（1.2 第 2 条）。
- **B12**：给负责人的事实（不改正文）：
  - 附录 C 中"300 random configurations"的抽样分布、"9 of 9 settings"与"44 of 52 points"的出处；
  - Llama 与 Mistral 为什么没试；
  - 正文中所有 "at most 0.00 / at least 1.00 / minimum 1.00" 的位置，各自对应的宏、数值与 n（供 C 改写）。
- **B13**：匿名补充材料包的规格（1 月做）：
  - 包含的内容：代码、protocol 与 lock 文件、各轮 REPORT 的英文摘要、复现脚本；
  - 去掉作者信息的方式；
  - 体积估计。

- **B14**（C 线追加，随下一次 prompt 发出）：正文的浮动体要压缩，才能放下 v11 的内容。
  - fig2 只留 (b)，做成单栏宽，作为正文图 3；(a) 移到附录。
  - fig5 只留 (b)，做成单栏宽，作为正文图 4；(a) 移到附录。
  - fig4 改为一行四个面板，通栏，高度约为现在的一半：BART month、BART hour、T5Gemma month、T5Gemma hour。完整的八个面板移到附录。
  - 文件名用新名字（例如 `fig2b.pdf`、`fig5b.pdf`、`fig4_main.pdf`），旧文件保留给附录。

---

## 3. C 线：负责人的任务（`lead/round7`）

1. **以 `icml/fit-test` 的导言为底，正文改成 ICML 稿**，按审稿人的"8 页内必须留下"一节分配篇幅：
   - 引言约 0.75 页，加图 1；
   - 设置与协议约 0.6 页，含适应性一段；
   - 第 4 节核心：C1 的证据、精简的表 2、CV-best、TF 与 β、PC、计数器、ORD 一句、CONS；
   - 第 5 节核心：s₁、命题 1 的陈述、槽位与全序列的秩以及 FA、基频保留最少、冻结特征（命题 3 非形式地写）连同被移除的条件；
   - 第 6 节：D 及其误放；读出与 4 个基线的对比摘要；
   - 范围约 0.5 页；结论约 0.4 页；
   - 相关工作正文只留一段，其余移到附录。
2. **摘要**：4–6 句；前两句直接说新东西；写明范围。
3. **改写**：1.1–1.6 中标 C 的全部条目。
4. **附录 C**：1.4 全部条目。
5. **附录 G**：接收从正文移出的内容。
6. **Impact Statement 与 AI Disclosure Statement**：负责人起草，作者定稿。
7. **v11 报告之后**：把结果写进正文，压到 8 页，交第四轮审稿。

---

## 4. 作者要定的事

1. **仓库是否在审稿期间设为私有**：
   - 负责人建议：1 月 8 日投稿系统开放之前设为私有。
   - 不论怎么定，论文里都不再出现提交哈希（M7）。
   - 设为私有之前，先确认集群上的 git remote 带认证。
2. **AI Disclosure Statement 的措辞**：负责人起草，作者定。
3. **是否在 OSF 登记 v11**：
   - 用匿名的只读链接，给审稿人一个外部时间戳；
   - 需要作者的账号，可选。
4. **互审作者**：每篇投稿要指定一位作者做互审。

---

## 5. 日程（更新 DECISIONS 的草案）

| 时间 | A（v11） | B | C |
| --- | --- | --- | --- |
| 12/5–8 | 锁定前：CONS 闸门、训练、准入 | B1–B13 | ICML 稿：不依赖 v11 的部分；附录 C |
| 12/8 | 锁定前报告 → 负责人决定 → 锁定 | 报告，合并 | — |
| 12/9–10 | confirm 运行、报告 | — | 继续 |
| 12/11–14 | — | — | 并入 v11，压到 8 页 |
| 12/15–20 | — | — | 第四轮对抗式审稿（ICML 版 PDF）与修改 |
| 12/21–1/10 | — | 复现审计；匿名补充材料；匿名性检查 | 定稿前的修改 |
| 1/11–14 | — | — | OpenReview 提交摘要 |
| 1/15–21 | — | — | 终稿检查，1/21 提交 |
