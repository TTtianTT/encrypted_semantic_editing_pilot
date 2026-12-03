# v10 锁定前确认材料（发给负责人）

日期：2026-12-04。分支 `experiment/composability-mechanisms-v9`。机器可读版本在 `results/prelock_review.json`。

**状态：尚未锁定。** confirm 集上还没有任何解码输出（没有链分片，也没有 chains10 或 analyze10 的结果）。`lock10.py` 只有在 `data/lead_confirmation.json` 存在且写明 `confirmed: true` 时才会运行。

## 1. 预测清单与阈值（将原文写入 protocol.json）

| 编号 | 内容 |
|---|---|
| G10_0 | 锁定后的健全性闸门。基算子 RRR-16（v4 拟合）在模板 0 的 weekday 和 month 上，两种骨干的单向 R_2N 都须 ≥ 0.95。不通过就停止并排查。 |
| CV | 每个（骨干，领域，放置方式 CVc1 或 CVslot）为一格，3 个 seed 中至少 2 个满足才算成立。<br>H-const-instr：R_1 ≥ 0.90、R_2 ≤ 0.20、D ≥ 0.80。<br>H-const-weak：R_1 ≤ 0.50。<br>其余记为 mixed。CVst 是描述性对照。负责人的预期是 H-const-instr。 |
| TF | 每个（目标函数 TFcyc、TFinv 或 TFcycU，骨干，领域）为一格，以通过准入的 seed 中的多数（超过一半）为准。<br>H-target-needed：单向 R_2N ≤ 0.20。<br>H-closure-suffices：单向 R_2N ≥ 0.90 且 D ≤ 0.20。<br>其余记为 mixed。没有 seed 通过准入的格子记为"没学会目标"。<br>负责人的预期：TFcyc 和 TFinv 为 H-target-needed；TFcycU 不登记预期（双侧）。 |
| RK | 只判定 RK-full 的 r* > N−1 的格子。r* 是网格中单向 R_2N ≥ 0.95 的最小秩；网格内都达不到时，记为大于最大秩。在 r = N−1 处依次判断：<br>H-neither：RK-world ≤ 0.50；<br>否则 H-tokens：RK-slot ≥ 0.95 且 RK-full ≤ 0.50；<br>否则 H-worlds：RK-slot ≤ 0.50 且 RK-world ≥ 0.95；<br>其余记为 mixed。 |
| RK_fund | 确认性（见第 5 节的问题 3）。在判定的格子里，看 r = N−1 时 RK-full 的 ρ_1（加一和减一的平均）是否在各平面中最小。至少 2/3 的格子满足，记为 H-fund-first-real；否则写出最小的是哪个平面。 |
| ORD_C1 | 确认性（闸门已通过）。C1 的 seed 中位数满足 R_1 ≥ 0.90、R_2 ≤ 0.20、D ≥ 0.80。含义是指令写入不依赖循环结构。 |
| ORD_state | 确认性。RRR-16 和 C3-U4 的 seed 中位数，在加一和减一两条路径上 R_6 都 ≥ 0.90。RRR-11 为描述性。 |
| HP | 描述性。沿单向链，各平面偏差 d_k(t) 的中位数和 90% 分位数。 |
| PB | 预先登记的估计。confirm 早已解码过，所以这不是盲预测，也不做方向性判定。内容是七种预测器在三个总体上的：<br>· 一致率；<br>· 成功方向和失败方向的精确率与召回率；<br>· 与主读出的配对差。<br>全部附 world 簇 bootstrap 的 95% CI。 |
| DA | 描述性。"D ≤ 0.20 就判为可组合"的误放率，以及"D ≥ 0.50 就判为指令写入"的检出率。 |
| DR | 描述性。17 条被移除或降级的条件列表，以及两种确认率。 |
| ST | 描述性。表 1 每一行的 n、点值与 CI。 |

**操作化定义**
- **R_k**：第 1 到 k 步解码全部成功的 world 所占的比例。路径从 world 的起点开始；ORD 从 start_plus 或 start_minus 开始。
- **单向 R_2N**：沿加一路径走 2N 步。
- **D**：只看第 1 步解码结果可以解析的 world，其中锁定读出与解码状态不一致的比例。锁定读出在循环领域用投票模型，在 ORD 用最近的干净槽位编码。
- **哪条路径**：CV 和 ORD-C1 的 R_1、R_2、D 取加一与减一两条路径的平均；TF 和 RK 只用加一路径（DEVIATIONS 4）。
- **confirm 集**：weekday 和 month 用 confirm7；hour 和 compass8 用 confirm5（DEVIATIONS 3）；ORD 用本轮新建的 confirm 集，共 180 个 world。
- **准入规则**：
  - TFcyc、TFinv、ORD-C1：dev 第 1 步成功率须 ≥ 0.90。
  - TFcycU、ORD-C3U4：dev 第 1 到 4 步的 R_4 须 ≥ 0.90。
  - 不通过的，用两倍更新次数重训一次；仍不通过，记为"没学会目标"。
  - CV 不设准入。
- **设计规则 1（修订后）**：区分力预检只记录 dev 模拟值，任何条件都不因 dev 模拟被移除或降级。

## 2. TF 选出的 β

选法（DEVIATIONS 2）：对每个（目标函数，骨干，领域），用 seed 50 分别在 β = 0.1、1、10 上训练，取 dev 第 1 步成功率 ≥ 0.90 的最大 β。

| 骨干 | 目标函数 / 领域 | dev 第 1 步成功率（β = 0.1 / 1 / 10） | 选出的 β | 准入（通过数 / 3） |
|---|---|---|---|---|
| BART | TFcyc weekday | 1.00 / 0.50 / 0.00 | 0.1 | 3/3 |
| BART | TFinv weekday | 1.00 / 1.00 / 0.60 | 1 | 3/3 |
| BART | TFcycU weekday | 1.00 / 0.91 / 0.00 | 1 | **0/3**（2400 次更新后 R_4 为 0.50、0.38、0.66） |
| BART | TFcyc month | 1.00 / 0.50 / 0.00 | 0.1 | 3/3 |
| BART | TFinv month | 1.00 / 0.99 / 0.86 | 1 | 3/3（s52 重训后通过） |
| BART | TFcycU month | 1.00 / 0.66 / 0.00 | 0.1 | **0/3**（2400 次更新后 R_4 为 0.78、0.66、0.88） |
| T5 | TFcyc weekday | 1.00 / 1.00 / 1.00 | 10 | 3/3 |
| T5 | TFinv weekday | 1.00 / 1.00 / 1.00 | 10 | 3/3 |
| T5 | TFcycU weekday | 1.00 / 1.00 / 1.00 | 10 | 3/3 |
| T5 | TFcyc month | 1.00 / 1.00 / 0.00 | 1 | 3/3 |
| T5 | TFinv month | 1.00 / 1.00 / 1.00 | 10 | 3/3 |
| T5 | TFcycU month | 1.00 / 1.00 / 1.00 | 10 | **1/3**（s51 为 0.00，s52 为 0.88） |

按规则，BART 的 TFcycU 两格记为"没学会目标"。T5 的 TFcycU month 只有 s50 通过准入，判定以这一个 seed 为准。

## 3. ORD 闸门

- **world 数**：train 100，dev 40，confirm 180。用 5 个模板和 64 个名词，名词在三个集合之间不重叠。
- **token 闸门**：两种骨干都通过，没有删掉任何样本。槽位位置 BART 为 3 和 4，T5 为 18 和 19。
- **重建闸门**：

  | 骨干 | dev | train |
  |---|---|---|
  | BART | 480/480 = 1.00（95% CI 0.992–1.00） | 1200/1200 = 1.00 |
  | T5 | 480/480 = 1.00 | 1200/1200 = 1.00 |

- **ORD 编辑器准入**：两种骨干上，C1 和 C3-U4 都是 3/3 通过，dev 成功率都是 1.00。

## 4. 各单元的格子数（confirm）

一格指一个（条件，seed，秩）组合。链数 = 格子数 × 路径数：循环领域每格 3 条路径（加一、减一、交替），ORD 每格 2 条（加一、减一）。

| 单元 | BART 格子 / 链 | T5 格子 / 链 | 每条链的 world 数 | 构成 |
|---|---|---|---|---|
| base（G10_0） | 2 / 6 | 2 / 6 | 160 | RRR-16 在 weekday 和 month 上 |
| CV | 18 / 54 | 18 / 54 | 160 | CVc1、CVslot、CVst × 2 领域 × 3 seed |
| TF | 12 / 36 | 16 / 48 | 160 | 只含通过准入的 seed（见第 5 节的问题 4） |
| RK | 72 / 216 | 74 / 222 | 160 | 4 个领域。RK-full 和 RK-slot 覆盖全部网格秩（N−3 到 N+2、N+4、16；T5 hour 另加 32）；RK-world 只拟合 N−3 到 N−1 三个秩 |
| ORD | 8 / 16 | 8 / 16 | 180 | C1 × 3、C3-U4 × 3、RRR-11、RRR-16 |
| **合计** | **112 / 328** | **118 / 346** | | |

**PB** 不需要新的解码。各总体在锁定前已跑完 dev 链和潜空间读出，锁定后只和原有的分片对接：
- 主总体：BART 363 格·路径，T5 231 格·路径；
- 另外还有自然文本和 9B 两个总体。

## 5. 需要负责人确认的操作选择

1. **DEVIATIONS 2：TF 的 β 选择规则和目标函数细节。** 选出的 β 见第 2 节的表。
2. **DEVIATIONS 3：RK 的 confirm 划分。** hour 和 compass8 用 confirm5；RK-world 只用 confirm world 拟合。
3. **DEVIATIONS 5：RK_fund 的 ρ 在锁定前已由 train 拟合算出。** 我没有看过 ρ 的数值。请二选一：
   - (a) 保持确认性。锁定后才确定的，只有哪些格子要判定。
   - (b) 降为描述性。
4. **DEVIATIONS 10：没通过准入的 TF seed 是否也跑 confirm 链。** 涉及 BART 的 TFcycU 6 个编辑器和 T5 的 TFcycU month 2 个编辑器。请二选一：
   - (a) 不跑。只按"没学会目标"报告 dev 值（当前实现）。
   - (b) 也跑，但只作描述性报告。约增加 BART 18 条链、T5 6 条链，GPU 不到 0.5 小时。
5. **DEVIATIONS 4：哪条路径。** CV 和 ORD-C1 的 R_1、R_2、D 取加一与减一的平均；TF 和 RK 只用加一路径。

其余偏离只是知会，不需要确认：
- DEVIATIONS 1：ORD 的模板。
- DEVIATIONS 6：seed 50 到 52 在 v8 的其他目标函数、骨干或领域上用过；按数据顺序哈希检查没有冲突（`seed_registry.json`：历史 478 条，v10 120 条，冲突 0）。
- DEVIATIONS 7：lib10 的导入修正。
- DEVIATIONS 8：PB 总体的构成。
- DEVIATIONS 9：pb.py 的 bug 修正。
- DEVIATIONS 11：dev 模拟的说明。

## 6. dev 模拟（只记录，不据此改动任何条件）

- **CV、TF、ORD-C1：** 两种骨干的潜空间成功率都是 0。这些编辑器写的是指令，不是目标状态，读出与解码状态本来就会不同，所以这是预期内的（DEVIATIONS 11）。
- **CV 的 dev 解码第 1 步成功率：**
  - BART：CVc1 和 CVslot 为 0.50 到 0.63，CVst 为 0；
  - T5：CVc1 weekday 为 0.17，其余为 0。
- **RK，r = N−1，加一路径：**
  - RK-slot：4 个领域、两种骨干的 dev 模拟都是 1.00。
  - RK-full：weekday 为 1.00。T5 month 的 R_2N 为 0.44。hour 的 R_2N 是 BART 0.09、T5 0.00。compass8 的 R_2N 两种骨干都是 0.00。
- **ORD：**
  - C3-U4 的 R_6 为 0.90 到 1.00。
  - BART 的 RRR-16 为 1.00，RRR-11 为 0.45 到 0.55。
  - T5 的 RRR-16 和 RRR-11，R_6 都是 0.00。

## 7. 算力

- **到目前为止：** 17.4 GPU 小时（`run_ledger.json`）。其中 TF 占 10.2 小时，T5 的 TFcycU 最耗时；PB 2.9 小时，CV 2.2 小时，ORD 1.9 小时。
- **锁定后的估计：** 按 PB 作业实测的解码吞吐算：
  - BART 约 97 万个 world·步，约 1 到 1.5 小时；
  - T5 约 103 万个 world·步，约 6 到 7 小时。
- **合计：** 预计累计约 25 到 26 GPU 小时。会超过 24 小时的报告线，但在 32 小时的预算之内。按规则，到 24 小时时我会再报告一次。

## 8. 确认后的步骤

1. 写入 `data/lead_confirmation.json`，记下负责人对第 5 节各项的选择。
2. 在 defq 上运行 `lock10.py`，提交，并打 tag `v10-lock`。
3. 锁定后：
   - 跑 chains10，单元顺序为 base（先做 G10_0 闸门）、RK、CV、TF、ORD；
   - 再跑 analyze10 和 pb_analyze；
   - 最后写报告。
