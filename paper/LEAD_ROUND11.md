# 第 11 轮：回应第五轮审稿，计划 v13（负责人，2026-12-07）

- **基线**：`lead/round10` 快进到 `cc/round11`（c3ee757）。其中 B35–B38 在 36fbeb0，B39 在 c3ee757；B37 的实验提交 3d06166 已经并入。
- **本轮分支**：`lead/round11`。
- **v13 计划**：`PLAN_v13.md`。

---

## 1. B35–B39 的核对（负责人）

- **正文未被改动**：Claude Code 没有改 `sections/*.tex`。
- **宏抽查**：与报告一致。
  - CLfortysevenScreenFail 48，CLfortysevenScreenPredOk 10；
  - CLmetaRounds 12，CLmetaGpuVtwelve 6.00；
  - CLthirtyeightTotal 368。
- **mixed 的处理**：三个 mixed 判定移入 counter_predictions（v12/WS/WS-TFcyc/bart、v12/WS/WS-TFcyc/t5、v12/CONS2/bart/C3U4/mm/decode）。同意。
- **WS 的训练记录**：
  - `train_ce` 的字段为 first、first_k、last_k、k；
  - β：BART 上 TFcyc 0.1、TFinv 1、PC1 1；T5Gemma 上 TFcyc 1、TFinv 10、PC1 1。与报告一致。
- **新核对的事实**（science kernel，只读结果文件）：
  1. WS-C1 的训练交叉熵在每个 seed、两个骨干上都至少下降 3 个数量级：BART 约从 2e-4 降到 1.5e-7，T5Gemma 约从 0.8 降到 3e-6。
  2. CONS2 的读取器：
     - 第 1 步读 RRR-16 为 1.00（BART，weekday）；
     - 第 48 步读 C3-U4 的 weekday 最低 0.16，随机为 1/7；
     - T5Gemma 上 S-RRR 的 weekday 为 0.74–0.76。这是锁定的预期内漂移，原正文没有写，现已补上。
  3. CL32：在每个组合中，基频的保留都低于其余每个平面。原句 "0.12–0.89 … at least 0.53" 容易误读，已改写。
  4. 每轮计数的口径：第 11、12 轮正文用的计数把 mixed 并入"违背预期"（有预期时）或"无预期"（无预期时），表 2 把 mixed 单列。两种口径并存，正是 R5 的 "62 vs 63"。

---

## 2. 对 R5 的回应（正文，本分支）

| 意见 | 修改 |
| --- | --- |
| M1 标题与"指令/状态"二分 | 第 3 节加 "Editors are trained from the identity unless stated"；摘要加 "from the identity"；D 的两个阈值改为"第一步的"指令写入与状态写入，并注明对后面的步骤不说明任何事。标题待作者决定（见第 5 节）。 |
| M4 引言漏了 WS 筛查的失误 | 引言的潜空间一句加上 "predicted that 10 of the 48 failing chains of warm-started editors would compose (post hoc)"。 |
| M5 CONS2 读取器缺对照 | 加上第 1 步的对照（RRR-16 读 1.00）、C3-U4 的最低值（0.16，随机 1/7）、T5Gemma 上 S-RRR 的 0.74–0.76，以及"只有 T5Gemma 上的 RRR-16 仍读对"。干净编码的对照放进 v13 的 RC。 |
| M6 MP 与 DXP 是对已解码链的再分析 | 第 3 节加一句：锁定在任何预测计算之前，但链的解码结果已知；附录 A 的 v12 一条同样写明；AI Disclosure 中"确认数据解码之前锁定"一句加上这个例外。 |
| M7 2N 没有在更长的链上验证 | 第 6 节加 "we have not tested whether two cycles suffice"；v13 的 LC 检验 4N。 |
| M8 v11 的残留；62 与 63 | 附录 A "v1--v11" 改为 "v1--v12"，闸门改为 "G2-0 to G12-0"；附录 D 的 GPU 列表加上第十二轮；附录 G 的 "did not run minus or mixed steps" 改为第十二轮已跑；第 11、12 轮的分轮计数移到附录 A，并写明 mixed 的计法；第 3 节只指向表 2。 |
| Q1 "the objective, not only the path, decides" 说过了头 | 删去。改为：C1 的写入只有不到 0.07 的能量留在槽位平面内（RRR-16 为 0.86–0.92），同时训练交叉熵下降至少 3 个数量级，所以解码器目标从状态写入出发也会离开它，C1 从恒等映射出发的失败不只是路径的问题。附录写明各目标的 β。正控制与其他领域放进 v13（WSC、WSP、WSD）。 |
| Q2 不加限定的 D 论断 | 第 3 节的定义（同 M1）；第 6 节 "Using the two checks" 改为"第一步是否把槽位留在源状态"；两个小标题改为 "One decoded step flags instruction writes, not all failures"；"92 of 157" 限定为那一轮的网格；CL9 与 CL36 的 en 文本加上"从恒等映射训练"。 |
| 数学 | Remark 1：只有 A = 0 的极小元（例如最小范数解）把误差原样带下去，一般的极小元另加 P_U A ε；Proposition 3 (c)(f) 改为非严格不等式，平局算错；附录 C 的 "ceiling" 改为一般的说法；Proposition 1 写明后继是循环的（N−1 ↦ 0）。 |
| 审计 STATUS | 摘要与结论中 TFcyc 的 "leave" 改为 "do not keep"；MP、DXP 的锁定状态见 M6；WS 筛查标为 post hoc。 |
| 审计 UNSUPPORTED | 表 1 中 C3-U4 minus 的 0.80 没有台账宏，交给 B41。 |

**新的派生值**（`scripts/derived_v12.py`，在 kernel 中求值）：

- `v12_ws_c1_ce_orders` = 3 → `CLfortysevenCEOrders`；
- `v12_c2_read_rrr_bart_step1` = 1.00 → `CLfiftyReadRRRBartStepOne`；
- `v12_c2_read_c3_wd_min` = 0.16 → `CLfiftyReadCThreeWdMin`；
- `v12_c2_read_srrr_t5_lo` / `hi` = 0.74 / 0.76 → `CLfiftyReadSRRRTfiveLo` / `Hi`。

**压缩**：为给 v13 留出约 3 行，压缩了下列文字：

- 摘要的 WS 一句；
- 引言：标签一句与 CONS 一句合并；D 段去掉其他读出的括号；
- 第 3 节：分轮计数移到附录；
- 第 4 节：标签段末两句合并；"What composes" 中 C3 与 LoReFT 两句合并；
- 第 5 节：删去 "Conversely, a fit made on the slot…"（附录 G 已有）；
- 第 6 节：高估的明细移到附录（附录 G 已有）；
- 第 7 节：9B 的括号；
- 结论：第一段与末段。

---

## 3. 版面

本地 xelatex 预览（新宏取自 kernel 的求值）：第 8 页上，结论之后余 13.4 行。上一轮 tectonic 比 xelatex 少约 2 行，所以 tectonic 下约 11 行。B40 用 tectonic 实测。

---

## 4. B 线任务（Claude Code；只用 CPU、走 defq；推到 `cc/round12`，不合并）

**B40 重新生成与检查**
- 运行 build_claims、claim_table、facts、predictions_table、各表脚本，以及 check.py。
- 报告新宏的值（应为 3、1.00、0.16、0.74、0.76）。
- 用 tectonic 编译，报告：
  - 总页数，第 8 页结论之后的余量（须 ≥ 8 行；不够就报告，不要自行删正文）；
  - 未定义引用；
  - 检索 lead、LEAD_、DEVIATIONS、AMENDMENT、True、False、" l. "、"v11"（正文与附录中不应再有指轮次的 "v11"，表中的轮次标签除外）。
- 只有 `\vXI`（AI Disclosure）可以保留。

**B41 表 1 的 C3-U4 minus 进台账**
- 表 1 中 C3-U4 minus 一行（0.80）现在来自 `generated/c3u4_minus_v5.json`，台账里没有对应的宏。
- 在 claim_map 的 CL4 下加宏（值、区间、n），表 1 的生成脚本改为从台账取值，或把这个 json 列为 CL4 的来源，使 facts 与 check.py 覆盖它。
- 报告做法与新宏的值。

**B42 审计复核**
- 只复核 R5 审计中标为 SCOPE、STATUS、UNSUPPORTED 的 27 行，加上本轮改过的句子（`git diff lead/round10..lead/round11 -- paper/sections paper/main.tex` 中的每一处）。
- 每行给出：原判、新判、依据（原文与来源文件）。
- 一个冷启动子代理执行，不得安装软件包，不得修改论文。结果追加到 `paper/REVIEW_LOG.md`。
- 完整的第六轮审稿（R6）等 v13 写入之后再做。

## 5. 实验任务（Claude Code；GPU；按 `PLAN_v13.md`）

- 从 `lead/round11` 开出 `experiment/composability-mechanisms-v12`，建目录 `experiments/composability_mechanisms_v12`。
- 只做第 3 节第 1 步的锁定前工作，交锁定前报告。负责人回复后才锁定。

## 6. 等作者决定

1. **标题**。R5 的 M1 指出，副标题 "Decoder-Trained Edits … Write Instructions, Not States" 与 WS 冲突：WS-C1 是解码器训练的，第一步 D = 0；WS-TFcyc 是解码器训练的，单向链却组合。负责人的建议：**"Decodable Is Not Composable: Instruction and State Writes in Edits of Encoder Representations"**。
2. **AI Disclosure**：草稿已改（加上两项再分析的例外），`\vXI` 占位仍在，须作者确认措辞后删除。
3. **仓库**：`TTtianTT/encrypted_semantic_editing_pilot` 目前公开。双盲审稿期间建议设为私有，另备匿名的补充材料。
4. **`.lead8-preview/`**：请删除。
