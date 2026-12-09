# PLAN v16：修正 Mistral 的提示、补第三个 decoder-only 家族、检验"写在张成里"的机制（第十六轮）

- **写于**：2026-12-09（负责人，第 20 轮）。
- **依据**：v15 的结果与两处偏离（PLAN_v15、`experiments/composability_mechanisms_v14/REPORT.md`）：
  - Mistral 的提示没有按其聊天格式编码（偏离 4），它的两个"复现"只对那个提示成立；
  - Qwen3 32B 因默认的思考模式没有过复述门禁；
  - 只改槽位的 state target 在 T5Gemma 上交替链不组合（0.45、0.34），同时约四分之一的写入落在干净编码的张成之外（BART 上至多 0.01）。
- **实验目录**：`experiments/composability_mechanisms_v15`。
- **实验分支**：`experiment/composability-mechanisms-v15`。
- **锁定 tag**：`v16-lock`；**闸门**：G16-0。

---

## 1. 单元

### DO-M：Mistral-Small 24B，用正确的提示重做（锁定）

**修正**：
- 提示用 `apply_chat_template(..., tokenize=True)` 直接得到 token；或在编码渲染文本时解析特殊 token。两种做法任选，但必须满足：
  - 对 Mistral，所得 token 与 `apply_chat_template(tokenize=True)` 逐个相同；
  - 对 Gemma 2 2B 与 Gemma 3 12B，所得 token 与 v15 所用的逐个相同。
- 修正只新增一条编码路径，不改已有路径的默认行为。
- 分词检查写进锁定文件。

**重做**（都用修正后的提示）：门禁、选层、潜表示、预检、DO4 与 DO5 编辑器的训练与准入。

**其余照 v15 的 DO**：
- 检验、阈值与判定规则照抄第九轮（DO1a、DO1b、DO2–DO6，含预检去掉条件的规则）；
- 确认集为 confirm7；
- seed 为 71–73。

**负责人的预期**：两个领域都复现。

**论文**：以 DO-M 为 Mistral 的主结果，v15 的 Mistral 结果作为"非标准提示下"的结果留在附录。

### DO-Q：Qwen3 32B，非思考模式（门禁在锁定前，检验锁定）

**提示**：Qwen3 的聊天模板加 `enable_thinking=False`，即助手回合前带空的思考块。
- 分词检查同 DO-M：与 `apply_chat_template(..., enable_thinking=False, tokenize=True)` 逐个相同。

**门禁**：同第九轮（状态词单 token；dev 逐字复述率 ≥ 0.99），逐领域判定。
- 通过的领域进入检验；
- 都没通过时如实报告，不换模型。

**其余照 DO-M**（选层规则同 v15，seed 71–73）。

**负责人的预期**：每个进入检验的领域都复现。

### SS-P：写入限制在干净编码的张成里（锁定）

**目的**：检验"T5Gemma 上交替链失败是因为写入落在张成之外"这一解释。

**编辑器**：在 v15 的 C3-U4-slot 之上，把槽位的更新投影到子空间 S。
- S 的取法：在训练 world 上，每个 world 先减去自己的槽位编码均值，再把全部 world 合起来做主成分分解，取前 N−1 个方向。S 只用训练 world 计算，写进锁定文件，并报告 S 所占的方差比例。
- 更新的形式：h_slot ← h_slot + P_S(Δ(h_slot))，其中 Δ 是秩 16 的仿射编辑器。
- 训练目标、路径、步数、更新数都与 C3-U4-slot 相同。

**格子**：BART-base 与 T5Gemma × weekday 与 month，template 0；确认集 confirm5（复用，论文写明）。

**seed**：65–67，与 v15 的 SS 相同，以便逐 seed 配对比较。

**准入**：同 v15。

**锁定假设**（逐格子，看准入的 seed）：
- **单向**：
  - **H-ssp-oneway**：≥ 2 个 seed 两条单向链的 R_2N 都 ≥ 0.90；
  - **H-ssp-oneway-fails**：≥ 2 个 seed 至少一条单向链 ≤ 0.50；
  - 其余为 mixed。
  - **预期**：四个格子都是 H-ssp-oneway。
- **交替**：
  - **H-ssp-alt**：≥ 2 个 seed 交替 R_2N ≥ 0.90；
  - **H-ssp-noalt**：≥ 2 个 seed ≤ 0.50；
  - 其余为 mixed。
  - **预期**：四个格子都是 H-ssp-alt。T5Gemma 的两个格子是对上述解释的检验：解释若对，投影应使交替链组合。

**描述**：
- R_4N（三条路径）、D、写入份额（张成外份额应接近 0）；
- 与 v15 同 seed 的 SS 逐 seed 对比交替 R_2N；
- 单步的逐平面增益与角度误差（同 B57 的定义）。

## 2. 规则

- **规则 10**：锁定前只允许以下几类工作，不解码任何确认集链：
  - 训练与准入（dev 第 1 步）；
  - DO 门禁、选层与分词检查；
  - dev 上 ≤ 32 个 world 的潜空间模拟（DO 按第九轮的预检规则）；
  - dev 上 ≤ 8 个 world 的冒烟测试。
- **规则 11**：CP 区间的 n 为不同 world 数。
- **计数**：有预期而判为 mixed 的计 against，mixed 另列。
- **区间**：按 world 与按 seed 两种，并列出每个 seed 的值（同 v15）。

## 3. 锁定前（Claude Code）

1. 写 `run16.py`、`train16.py`、`lock16.py`、`precheck16.py`。
2. 修正提示编码并做分词检查（第 1 节 DO-M）。
3. DO-M 与 DO-Q：门禁、选层、预检，训练 DO4 与 DO5 的编辑器并准入。
4. SS-P：算 S，训练并准入。
5. 预检：SS-P 每个锁定假设在 dev 32 个 world 上做潜空间预判，只记录。
6. 计时，估计用量；写 `PRELOCK_REPORT.md`。

**可以自行锁定的条件**（全部满足才锁定；否则停下报告）：
- SS-P 每个格子至少 2 个准入 seed；
- DO-M 两个领域都过门禁，且 DO4、DO5 各至少 2 个准入 seed（DO-Q 不设条件）；
- 估计用量不超过第 5 节的上限；
- 不需要任何计划外的选择。

预检若与预期相反，不改预期，只记录。

## 4. 锁定后

1. **G16-0**：基算子在 confirm5 的 weekday 与 month、两个骨干上，单向 R_2N 都 ≥ 0.95。
2. **运行**：两张卡并行，优先级为 DO-M → SS-P → DO-Q。
3. **报告**：中文 `REPORT.md`，格式同 v15，另加：
   - DO-M 与 v15 Mistral 的逐项对照；
   - SS-P 与 SS 的逐 seed 对照。

## 5. 预算

- **上限**：GPU 16 小时；到 12 小时仍未完成，先报告。
- **超出时的削减**：先删 DO-Q，再删 DO-M 的第三个 seed；SS-P 不削减。

## 6. 进论文（负责人）

- **DO-M**：替换第 7 节中 Mistral 的说法，删去"提示缺控制 token"那句；附录保留 v15 的 Mistral 结果。
- **DO-Q**：第 7 节的家族数与模型数。
- **SS-P**：第 4 节"What composes"一句；结果若与预期相反，就写明张成外的写入不足以解释 T5Gemma 的交替失败。
