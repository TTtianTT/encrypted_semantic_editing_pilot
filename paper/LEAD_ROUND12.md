# 第 12 轮：审计复核的修改与 v13 的锁定决定（负责人，2026-12-07 上午）

- **基线**：`lead/round11`（5695c46）快进到 `cc/round12`（bd23708；B40/B41 在 22fd0c4，B42 在 bd23708）。
- **本轮分支**：`lead/round12`。
- **实验分支**：`experiment/composability-mechanisms-v12`（a9909d3、d7f72a8、e702457），只含 `experiments/composability_mechanisms_v12/` 下的文件，尚未锁定。

---

## 1. B40–B42 的核对

- **B40**：新宏与 kernel 中的求值一致（3、1.00、0.16、0.74、0.76）。tectonic 下第 8 页余 11.3 行，与本地 xelatex 的 13.4 行相差约 2 行，与以往一致。
- **B40 的 "v11" 检索**：附录 A 的轮次条目与附录 B 的 `\paragraph{v11.}` 是轮次标签，附录 A 已写明各轮在表中标为 v1–v12，所以保留。上一轮检索要求写得过严，不是问题。
- **B41**：表 1 的 C3-U4 minus 一行改由 CL4 的宏提供，生成的表与原来逐字节相同。同意。
- **B42**：审计复核的意见逐条处理，见第 2 节。复核备注中的两点事实都已核实：
  - MP 总体在 v12 锁定前确定（PLAN_v12 第 5 节、DEVIATIONS 第 15 项）。CL48 的 nature 原写 "amended"，容易被读成锁定后修改，已改写；
  - 锁定总体中有 3 个 Gemma 2B weekday 的 C3-U4 seed-格子，其 minus 链在锁定后才解码（`minus_scheduled`）。附录 A 原写 "known from earlier rounds"，不准确，已改。
- **闸门**：附录 A 写的 "G2-0 to G12-0, one per round" 是对的。第三轮的 G3_0 在 `experiments/composability_mechanisms_v2/results/predictions.json` 中（RRR-16 在 5 个领域上都是 1.00），只是没有进台账，交给 B44。

## 2. 正文的修改（审计复核的剩余问题）

| 问题 | 修改 |
| --- | --- |
| 1 "fail" 两种口径；第 6 节只写了一个漏判 | 引言与第 4 节改为 "do not compose (on the minus path)"；第 6 节改为两个漏判都写（0.89 与 0.00） |
| 2 标签目标编辑器 "pass it"，而 D 标出了 18 个中的 2 个 | 摘要与引言改为 "most editors trained against a probe of the slot, and all started from a state write, pass it"；第 4 节 "misses most of them"；第 6 节改为 "Of the 18 label-target cells the vote model flags 2, …" |
| 3 CONS2 的 mixed 没有写出 | 引言 "closed-form state writes still decode correctly … and trained ones mostly do"；第 4 节写出 C3-U4 的最低值 0.85 与 BART 两个 minus 方向的 mixed；结论 "the closed-form ones on every path we tried" |
| 4 MP 总体与 "known from earlier rounds" | 第 3 节 "mostly on chains whose decoded outcomes were already known"；附录 A 写明总体在锁定前确定，并写出 3 个锁定后解码的 Gemma 2B minus 链；CL48 的 nature 改写 |
| 5 未标注的非锁定结果 | 第 4 节的训练量（exploratory）、ORD 的 slot-only 拟合（descriptive）、C1 的平面内份额与交叉熵（descriptive）都已标注 |
| 6 对没学会这一步的配置做了概括 | 结论 "editors of every form we tested that learn the step"；第 4 节 "longer horizons do not help where editors learn the step"；第 7 节加 "in three units few or no editors were admitted" |
| 7 T5Gemma 上重编码目标的成功被省略 | 第 4 节写出：重编码目标在 BART-base 上没学会，在 T5Gemma 上 plus 路径组合（exploratory） |
| 8 摘要中 "rank N−1" 没有限定 | 摘要与结论改为 "a closed-form step needed rank N−1 in every combination we fitted" |
| 9 小问题 | GPU 小时的宏 CLmetaGpuVtwelve 改为一位小数；附录 G "24 steps per attribute ($2N$ for month)" |

**为容纳上述修改而压缩**：相关工作；第 4 节 LoReFT 的数字（表中已有）；第 5 节 "reserving rank" 一句；第 6 节 "Other readouts" 一段；第 7 节未见模板一句；引言 "Composable edits" 段末；结论第一段。

**版面**：本地 xelatex 下第 8 页结论后余 14.4 行，tectonic 下约 12 行。v13 写入时约有 4 行可用。

## 3. v13 的锁定决定（PLAN_v13 第 5 节）

1. 按现有计划锁定，假设、阈值与预期都不改。
2. LC 全做（199 个单元）。
3. 新增描述性参照 **WSC-ref** 与描述性清点 **ALT**。
   - 起因：看过预检之后，我查到从恒等映射训练的 C3-U4 在交替链上并不总是组合：
     - 第六轮在确认集上解码，BART month 为 0.825、0.925、1.00；
     - 第十轮 PB 的 dev 链解码中，T5Gemma month 为 0.00 与 0.09，BART hour 为 0.25–0.38，9B-9B month 为 0.16–0.19。
   - 论文第 6 节要求在两条单向链和交替链上检验组合，但正文从未报告状态监督编辑器的交替链。这是一个遗漏。v13 结果出来后写进第 4 节 "What composes"。
4. 在 lock13 中注明：
   - WSC 的交替链 dev 模拟偏低；
   - WS-C1 的模拟不可靠；
   - 上面那些交替链数值是在预检之后才查到的。
5. 预算：越过 6 小时不停，到 7.5 小时停下报告。

**对 WSC 的预判**（不改预期，只记录）：
- 锁定的预期仍是 H-ws-stay。
- 依据预检与从恒等映射训练的 C3-U4 的交替链数值，更可能的结果是：单向链保持，交替链不保持，判为 mixed。
- 若如此，正控制的结论只落在单向链上：同样的起点和流程，有状态目标就保住单向链（WS-C1 与 WS-PC1 保不住）。交替链的失败是 C3-U4 本身的性质。

## 4. B 线任务（Claude Code；只用 CPU、走 defq；推到 `cc/round13`，不合并）

**B43 重新生成与检查**
- 在 `lead/round12` 上运行 build_claims、claim_table、facts、predictions_table、各表脚本，以及 check.py。
- 报告：
  - CLmetaGpuVtwelve 应为 6.0；
  - CL48 的 nature 已更新到 claims.yaml。
- 用 tectonic 编译，报告：
  - 总页数；
  - 第 8 页结论之后的余量（须 ≥ 8 行；不够就报告，不要删正文）；
  - 未定义引用。

**B44 台账补上第三轮的闸门**
- 把 `experiments/composability_mechanisms_v2/results/predictions.json` 中的 G3_0 加进 `predictions_all.json`，ID 为 `v3/G3_0`，格式与其他闸门相同。
- 检查 G2_0 与 G4_0–G12_0 的条目是否齐全。
- 重新运行 check.py，报告有变化的表。
