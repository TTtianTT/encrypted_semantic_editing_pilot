# 负责人决定记录（A 线）

| 日期 | 事项 | 决定 |
| --- | --- | --- |
| 2026-11-24 | A2 动机（引言主线） | 采用更宽的版本：以"中间状态不被解码的管线"作动机；加密只作为其中一个例子，不作主线；标题中不出现 encrypted。 |
| 2026-12-02 | 第 3 轮写作：标题、摘要、命题 4、新引用 | 见文末"第 3 轮写作"一节。 |

## 阶段 2 指令（2026-11-25），第 1 节"决定"（原文照录）

1. **阶段 2 开始**。顺序为：v7 并入论文 → 第一轮对抗审稿 → v8 锁定前的 GPU 工作。
2. **引言**：
   - 用 `01_intro_draft.tex` 替换 `paper/sections/01_intro.tex`。
   - CL15 不进引言。绑定只在"范围"段出现一句，由 K5 支撑。
   - 措辞不要改，只修宏名与引文键。发现问题写进 `REVIEW_LOG.md`，由负责人决定。
3. **标题（工作版本）**：*Decodable Is Not Composable: What Latent Edits Must Write and Preserve*。
   - v8 之后定稿：自然文本与规模都成立，就保持这个标题；否则在后面加 "in Encoder–Decoder Models"。
4. **v8 的模板 0 数据**：
   - G 单元与规模阶梯沿用 v6/v7 的 confirm 集（confirm6 = confirm7），train/dev 沿用原划分；不扩充词表。
   - DEVIATIONS 写明"文本沿用，对该模型为首次评测"。
5. **v8 新增两个探索性单元 E1、E2**（定义见第 5 节）。v8 锁定前，把它们写进 v8 的 PLAN，并在 DEVIATIONS 中记为计划变更。

## 第 3 轮写作（2026-12-02）

1. **标题**：去掉 "Must"（审稿 M4），定为 *Decodable Is Not Composable: What Composable Latent Edits Write and Preserve in Encoder–Decoder Models*。按 PLAN v9 第 7 节保留 "in Encoder–Decoder Models"（decoder-only 为部分复现）。
2. **摘要**：只写已确认或已判定的结果。按 PLAN v9 第 7 节不写 decoder-only，也不写探索性结果。
3. **命题 4 降为 Remark 1**（审稿 a(iii)）：在其一阶线性误差假设下，抵消是恒等式，不是结论。第 8 节相应改为 "Remark~1"。
4. **新增引用**：`gemmateam2024gemma2`、`geiger2024das`、`todd2024function`、`ilharco2023task`。`wu2024reft` 的元数据已核对，补了 volume 37 与 arXiv:2404.03592。核实记录见 `refs_verification.md`。
5. **引言措辞**：
   - 常数 steering 写成"没有常数向量能从每个状态都走对一步"，因为 B1b 的单对向量从它自己的起点能走对一步。
   - B4 只在 BART weekday 上判定，引言写"21 个编辑器中 3 个通过准入"，不推广。
6. **第 8 节 "Other limits"**：seed 一句改为反映 v9 的 8 个 seed（CL24）。
7. **论断方向（2026-12-03，回应 Claude Code 在合并前的核对）**：
   - 摘要、引言和结论只写必要方向，即"能组合的编辑器写的是状态"，不写充分方向"写状态（或有状态目标）就能组合"。
   - 结论里如实列出状态目标不够的四种情形，并标明哪些是探索性结果：
     - L-L month 上需要的秩超过命题 1 的界（探索性）；
     - 单步训练要收敛到位才能组合（探索性）；
     - LoReFT 加状态目标在 T5Gemma month 上没能组合，该条件在锁定前已移除；
     - binding 编辑即使用多步状态监督也会衰减。
   - "秩受限的拟合先丢掉基频"一律写成"在理想编码上"。

