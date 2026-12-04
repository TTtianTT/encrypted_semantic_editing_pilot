# v10 结果并入论文：给 Claude Code 的规格

- **日期**：2026-12-04（负责人与 Claude）
- **基线**：`paper/composability` 20b1043。本文件和 `DECISIONS.md` 的"v10 之后"一节在分支 `lead/round5`。
- **v10 结果**：`experiment/composability-mechanisms-v9` 1023cbb（锁定于 b7fc359，tag `v10-lock`）。负责人已核对 REPORT 与 `predictions.json`、`hp_*.json` 中的关键数值。

---

## 0. 分工与顺序

1. **这一轮（Claude Code）**：
   - 把 v10 并入台账、宏、表、图与附录；
   - 清理附录里的内部痕迹；
   - 写一份逐论断的**事实表**（第 6 节）。
   - **不要改 01–09 节的正文**，下一轮负责人会整体重写。唯一的例外是第 5 节第 4 条要求的机械替换。
2. **下一轮（负责人）**：按 `DECISIONS.md` 的"v10 之后"一节，用事实表重写标题、摘要和 01–09 节。
3. **再下一轮**：Claude Code 核对并合并负责人的重写，然后做第三轮审稿。审稿的做法同第二轮：三个没看过写作过程的子代理。

---

## 1. 负责人对 REPORT 第 10 节七处的决定

全部采纳，措辞由负责人在重写时定。要点如下。

1. **常向量**：两组结果都写，论断以 CV-best 为准。
   - 在 dev 上选学习率后，单个常向量从每个状态都能解码出一步，第 2 步失败，D = 1.00；
   - 用 C1 的训练设置时，常向量学不会，或只学会减一方向；
   - 注明两者只差在学习率与更新次数。
2. **TF**：
   - 闭合约束与逆约束在潜空间里得到满足（相对残差 ≤ 0.47），链仍在第 2 步失败；
   - TFinv 在交替路径上大体成立，即"写入再撤回"可行，单向链却失败；
   - T5 的 TFcycU 在训练视野内成功、2N 步失败：闭合约束下仍然学出了计数器；
   - BART 的 TFcycU 没有学会目标；T5 month 是单 seed。
3. **RK**：
   - 只在槽位上拟合时，8 个组合都在 N−1 处组合、在更低的秩上失败，与命题 1 一致（描述性）；
   - H-tokens 在判定的 5 格中成立 4 格，T5 month 为 mixed（0.55）；
   - RK_fund 为确认性结果，5/5；
   - RK-world 在 N−1 处精确是构造上的结果，只作参照；
   - hour 与 compass8 是在 v5 的 world 上重新拟合、重新解码的。
4. **ORD**：
   - C1 的指令写入在两种骨干上成立；
   - C3-U4 在两种骨干上组合；
   - RRR-16 在 BART 上组合，在 T5 上失败（R\_6 = 0，第 1 步正确，D = 0）。
5. **读出**：预测部分降级。
   - 线性探针与锁定读出相当，在 9B 上更好；
   - 相对 dev 链等格子层面基线的增益为 0.005–0.055；
   - 与第 1 步规则的差距约 0.30。
   - 主论断改为"D 检出指令写入"，以及"潜空间读出能不解码地预测，但不需要谐波权重"。
6. **HP**：
   - RRR-16 与 C3-U4 沿链贴近编码；
   - LoReFT-C3U4 在 BART month 上能组合，基频与第 2 平面贴近（≤ 0.26），高次谐波漂到 0.75–1.03；
   - 在 T5 month 上不能组合，偏离最大的是基频（1.40）。
   - 据此，"保持谐波编码"改为"保住低次谐波，尤其是基频"。
7. **DA、DR**：按 REPORT 第 8 节的数值写入。另外补一个数：v10 全部指令写入编辑器的 132 个（格子，路径）上，D 的最小值为 0.95。

---

## 2. 台账：新增论断条目

格式同现有条目（`en`、`zh`、`nature`、`predictions`、`counter`、宏列表及来源路径）。宏名按下面的写。来源路径由 Claude Code 填写，值以 JSON 为准；**与下面列出的值不一致时，停下来报告**。

### CL29：常向量写的是指令（v10 CV、CV-best）

- **nature**：decided。CV-best 在 4/4 格、12/12 个 seed 上满足 H-const-instr；CV 在 C1 设置下，BART mixed（只学会减一方向），T5 H-const-weak。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLtwentynineBestROneMin` | 0.99 |
  | `\CLtwentynineBestRTwoMax` | 0.00 |
  | `\CLtwentynineBestDMin` | 1.00 |
  | `\CLtwentynineBestSeeds` | 12 |
  | `\CLtwentynineBestCells` | 4 |
  | `\CLtwentynineBestLr` | 0.01 |
  | `\CLtwentynineCOneLr` | 0.001 |
  | `\CLtwentynineDefPlusMax`（BART，C1 设置，加一路径 R\_1 最大值） | 0.19 |
  | `\CLtwentynineDefMinusMin`（同上，减一路径最小值） | 1.00 |
  | `\CLtwentynineDefTfiveMax`（T5，C1 设置，R\_1 最大值） | 0.38 |
  | `\CLtwentynineStMax`（CVst R\_1 最大值） | 0.00 |

### CL30：没有目标编码的闭合约束与逆约束，不产生状态写入（v10 TF）

- **nature**：decided。判定的 10 格都是 H-target-needed；BART 的 TFcycU 没学会目标；T5 的 TFcycU month 为单 seed。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLthirtyCells` | 10 |
  | `\CLthirtyRtwoNMax`（通过准入的 seed，单向 R\_2N 最大值） | 0.00 |
  | `\CLthirtyROneMin`（TFcyc、TFinv） | 0.97 |
  | `\CLthirtyRTwoMax`（TFcyc、TFinv） | 0.00 |
  | `\CLthirtyDMin` | 0.97 |
  | `\CLthirtyResidMax`（dev 上的相对闭合或逆残差） | 0.47 |
  | `\CLthirtyInvAltBartLo` | 0.36 |
  | `\CLthirtyInvAltBartHi` | 0.98 |
  | `\CLthirtyInvAltTfiveLo` | 0.94 |
  | `\CLthirtyInvAltTfiveHi` | 1.00 |
  | `\CLthirtyCycUTfiveRTwo`（训练视野内） | 1.00 |
  | `\CLthirtyCycUBartAdmitted` | 0 |
  | `\CLthirtyCycUBartTried` | 6 |

### CL31：在槽位上，命题 1 的阈值精确；全序列算子多用的秩来自上下文 token（v10 RK）

- **nature**：decided。H-tokens 在判定的 5 格中成立 4 格，T5 month 为 mixed。"槽位 r\* = N−1"在 8 个组合上的结果是描述性的。RK-world 在 N−1 处精确是构造上的结果。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLthirtyoneSlotCells`（槽位 r\* = N−1 的组合数） | 8 |
  | `\CLthirtyoneSlotBelowMax`（RK-slot 在 r ≤ N−2 时单向 R\_2N 的最大值） | 0.29 |
  | `\CLthirtyoneJudged` | 5 |
  | `\CLthirtyoneTokens` | 4 |
  | `\CLthirtyoneTfiveMonthFull` | 0.55 |

- 各组合的 r\*（full 与 slot）由新表给出，见第 4 节。

### CL32：全序列算子牺牲的是基频（v10 RK_fund）

- **nature**：confirmed，5/5。ρ 由锁定前的 train 拟合算出，以 SHA256 封存。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLthirtytwoCells` | 5 |
  | `\CLthirtytwoFund` | 5 |
  | `\CLthirtytwoRhoOneLo` | 0.12 |
  | `\CLthirtytwoRhoOneHi` | 0.89 |
  | `\CLthirtytwoRhoOtherMin` | 0.53 |

### CL33：非循环的序数属性（v10 ORD）

- **nature**：
  - ORD\_C1 confirmed，两种骨干；
  - ORD\_state：BART 两个编辑器都 confirmed；T5 的 C3-U4 confirmed，RRR-16 failed。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLthirtythreeCOneROne` | 1.00 |
  | `\CLthirtythreeCOneRTwo` | 0.00 |
  | `\CLthirtythreeCOneD` | 1.00 |
  | `\CLthirtythreeRRRBart`（两条路径的最小值） | 0.99 |
  | `\CLthirtythreeRRRTfive` | 0.00 |
  | `\CLthirtythreeRRRTfiveROne` | 1.00 |
  | `\CLthirtythreeRRRTfiveD` | 0.00 |
  | `\CLthirtythreeCThreeMed` | 1.00 |
  | `\CLthirtythreeCThreeMin` | 0.84 |

### CL34：读出与各基线（v10 PB）

- **nature**：预先登记的估计，描述性。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLthirtyfourDevGainLo` | 0.005 |
  | `\CLthirtyfourDevGainHi` | 0.055 |
  | `\CLthirtyfourProbeNineB`（9B 上探针减主读出） | +0.016 |
  | `\CLthirtyfourProbeAbsMax`（其余总体上 \|Δ\| 的最大值） | 0.004 |
  | `\CLthirtyfourStepOneGapLo` | 0.30 |
  | `\CLthirtyfourStepOneGapHi` | 0.33 |
  | `\CLthirtyfourMainLo` | 0.929 |
  | `\CLthirtyfourMainHi` | 0.967 |

- 完整的 PB 表见第 4 节。

### CL35：沿链的平面偏差（v10 HP）

- **nature**：描述性。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLthirtyfiveStateMax`（RRR-16 与 C3-U4 各平面中位数的最大值） | 0.53 |
  | `\CLthirtyfiveLoReFTBartLow`（BART month，k = 1, 2 的最大值） | 0.26 |
  | `\CLthirtyfiveLoReFTBartHigh`（BART month，k ≥ 3 的最大值） | 1.03 |
  | `\CLthirtyfiveLoReFTTfiveFund`（T5 month，k = 1） | 1.40 |
  | `\CLthirtyfiveRandomPhase`（C1 与 TF 第 1 步之后的典型偏差，按 JSON 取中位数） | 约 2 |

### CL36：D 作为判据（v10 DA）

- **nature**：描述性。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLthirtysixDetect` | 33 |
  | `\CLthirtysixDetectN` | 33 |
  | `\CLthirtysixFalseAlarm` | 0 |
  | `\CLthirtysixFalseAlarmN` | 165 |
  | `\CLthirtysixFalseAccept` | 92 |
  | `\CLthirtysixFalseAcceptN` | 157 |
  | `\CLthirtysixInstrDMin`（v10 指令写入编辑器 132 个（格子，路径）上 D 的最小值） | 0.95 |
  | `\CLthirtysixInstrPaths` | 132 |

### CL37：被移除或降级的条件（v10 DR）

- **nature**：描述性。
- **宏**：

  | 宏 | 值 |
  | --- | --- |
  | `\CLthirtysevenConditions` | 17 |
  | `\CLthirtysevenRemoved` | 3 |
  | `\CLthirtysevenMet` | 9 |
  | `\CLthirtysevenNotMet` | 5 |
  | `\CLthirtysevenNotEval` | 3 |
  | `\CLthirtysevenRateTable` | 0.692 |
  | `\CLthirtysevenRateAll` | 0.732 |
  | `\CLthirtysevenPredictions` | 224 |

### 已有条目的补充

1. **CL7**：counter 中写明 V0 失败在振幅条件上。
2. **CL21**：LoReFT-C3U4 在 T5 month 上的结果（锁定前移除，观测值 0.00）同时进入 CL37 的表。
3. **CL5**：freeze 在 T5 自然文本与 9B month 上被移除的两个条件（0.31、0.48）同时进入 CL37 的表。

---

## 3. ST：带 n 与 CI 的数值宏（M9）

1. **对象**：表 1 的每一行，以及负责人重写时要在摘要和引言里引用的数字。至少包括：
   - CL1：C1 的 R\_1、R\_2，基算子 RRR 的 R\_2N；
   - CL2：写入余弦与探针；
   - CL4：C3-U4；
   - CL8：读出的一致率；
   - CL9：D 的分离；
   - CL17、CL18：自然文本与 9B；
   - CL24：8 个 seed；
   - CL25：Gemma。
2. **每个数字给四个宏**：`…Val`（点值）、`…N`（world × seed 的数目）、`…Lo`、`…Hi`（world 簇 bootstrap 的 95% CI）。
3. **跨格子的范围**另外给出 `…Min`、`…Max`、`…Cells`，不再用"at least / at most"这类界宏。
4. **宏名**：在原宏名后加后缀。例如 `\CLoneVfiveCOneRtwoMax` 对应 `\CLoneVfiveCOneRtwoVal`、`\CLoneVfiveCOneRtwoN` 等。同一个数如果是跨格子的极值，请在事实表里写明格子集合。

---

## 4. 表与图

1. **表 1**：用 ST 重新生成，每一行给出 n 与 CI。"Decided" 一栏写出胜出的假设，与下面第 5 条的代码表一致。
2. **新增正文用表**，都由脚本从 JSON 生成，放在 `generated/tables/`：
   - **`instr.tex`（指令写入的证据）**：
     - 行：C1、CV（C1 设置）、CV-best、LoReFT-C1、满秩、MLP、TFcyc、TFinv、TFcycU、ORD-C1；
     - 列：骨干、R\_1、R\_2、单向 R\_2N、D、seed 数。
   - **`rank.tex`（秩）**：
     - 8 个（骨干，领域）一行；
     - 列：N、full 的 r\*、slot 的 r\*、r = N−1 时的 full 与 slot、r = N−2 时的 slot；
     - 判定格子再加一列：ρ\_1 与其余平面的最小值。
   - **`readout.tex`（PB）**：
     - 5 个总体 × 7 种预测器；
     - 一致率与 Δ，附 CI；
     - 成功与失败两个方向的精确率和召回率。
   - **`removed.tex`（DR）**：17 行，列为原锁定内容、移除或降级的理由、观测值、按原阈值的判定。
3. **图 4 重画**：
   - 8 个面板（2 骨干 × 4 领域），横轴为秩，纵轴为单向 R\_2N；
   - 线：RK-full 与 RK-slot，用 v10 的数据，world 相同；
   - 竖线标出 N−1；
   - FF-r 用 v5 的数据。只在 world 相同的面板（hour、compass8）叠加；其余面板不画，并在图注中说明。
4. **新增 HP 图**（候选图 5，正文还是附录由负责人定）：
   - 对象：RRR-16、C3-U4、C1；LoReFT-C3U4 的 BART month 与 T5 month；
   - 内容：沿单向链 t，各平面 d\_k 的中位数。
5. **次要意见**：
   - m15：图 2b 的图例字号放大；
   - m16：图 3a 按 N 分面。

---

## 5. 附录与清理（M8）

1. **附录 A**：
   - 轮次表：轮次、日期、锁定提交（短哈希）、单元；
   - 时间线；
   - 全部锁定阈值的总表；
   - 假设代码表（H-slot、H-instr、H-counter 等，取自各轮 PLAN）；
   - 预测总表：不出现原始字典，不截断单元格；
   - `removed.tex`；
   - 两种确认率。
2. **附录 B**：补上 v10 的 DEVIATIONS 1–15 摘要。
3. **附录 D**：补上以下各项的定义：
   - CV 与 CV-best：放置位置、学习率网格、选择规则；
   - TF：三种损失、β 的选择、残差的定义；
   - RK：三种拟合；
   - ORD：模板、名词划分、闸门；
   - PB：七种预测器；
   - HP：d\_k 的定义。
4. **匿名与内部痕迹**：
   - 作者改为 "Anonymous Authors"；
   - **附录**中删除 "the lead"、脚本路径、CL 编号与 git 哈希（附录 A 的锁定表除外）。
   - 正文中只做机械替换：把 `[TODO: authors]` 改为匿名。正文的其余部分留给负责人的重写。
5. **REVIEW_LOG**：记一笔"第二轮审稿意见的处理见 PLAN\_v10 与 INTEGRATION\_v10"。

---

## 6. 事实表 `paper/FACTS.md`（负责人重写的依据）

1. **范围**：每个论断一节，覆盖 CL1–CL37 与 THEORY。
2. **每节的内容**：
   1. 一句话陈述（英文，可直接进正文）；
   2. 状态：confirmed、decided、descriptive 或 exploratory；状态混合时逐项列出；
   3. 格子集合，以及每格的 n；
   4. 关键数字，写成"宏 = 值（n，CI）"；跨格子的极值写明格子集合；
   5. 反例预测与失败的预测；
   6. 被移除或降级的条件（如有）；
   7. 与其他论断的关系，例如"CL29 把 CL20 的常向量扩展到优化后的向量"。
3. **质量要求**：
   - 只写台账与 JSON 支持的内容；
   - 不写推测；
   - 事实表中的每个值都要与 `numbers.tex` 一致（脚本核对）。

---

## 7. 检查与提交

1. 用 srun 在 defq 上运行 check.py 与 build\_claims.py；用 tectonic 编译。
2. 核对新宏的值与第 2 节列出的值一致；不一致就停下报告。
3. 提交并推送到 `paper/composability`，从 `lead/round5` 快进开始，因为本分支只多出 DECISIONS 与本文件。
4. 用中文报告：
   - 新宏的数目；
   - 新表与新图；
   - 事实表的位置；
   - 任何与本规格不一致的地方。

---

## 8. 负责人补充决定（2026-12-04）

Claude Code 核对第 2 节的宏值时发现，`\CLthirtyfiveRandomPhase` 的"约 2"与 JSON 不符：按不同定义得到的值在 0.07 到 5.85 之间，没有一种落在 2 附近，因为 TF 编辑器在 t 为 N 的倍数时回到起点附近。规格里的"约 2"是负责人的错，没有按 JSON 核对。决定如下。

1. **CL35 按编辑器分开给宏**，取消 `\CLthirtyfiveRandomPhase`。
   - 数值都是 d\_k(t) 的中位数，在骨干、领域、平面、步上合并取中位数。值以 JSON 为准，括号内是负责人的复算。

     | 宏 | 编辑器 | 步 | 负责人的复算 |
     | --- | --- | --- | --- |
     | `\CLthirtyfiveCOneMed` | C1 | t ≥ 2 | 2.61 |
     | `\CLthirtyfiveCOneEnd` | C1 | t = 2N | 5.85 |
     | `\CLthirtyfiveCycOther` | TFcyc 与 TFcycU | t ≥ 2 且 t 不是 N 的倍数 | 约 1.56 |
     | `\CLthirtyfiveCycMult` | TFcyc 与 TFcycU | t 为 N 的倍数 | 约 0.01 |
     | `\CLthirtyfiveInvMed` | TFinv | t ≥ 2 | 1.98 |
     | `\CLthirtyfiveInvEnd` | TFinv | t = 2N | 3.22 |

2. **新增一个描述性的量：到源状态编码的距离**。它是锁定后添加的，FACTS.md 与附录 D 中要注明这一点。
   - 定义：s\_k(t) = ‖P\_k(h\_t − c(x0))‖ / a\_k。
   - 计算对象：C1、TFcyc、TFcycU、TFinv、CV-best。CV-best 原来不在 HP 里，这次 d\_k 与 s\_k 都要补算。
   - 参照值：槽位停在源状态不动时，它与金标编码的弦长 2|sin(πkt/N)|，在同样的 N、k、t 上取中位数。
   - 宏：
     - `\CLthirtyfiveSrcCOne`、`\CLthirtyfiveSrcCyc`、`\CLthirtyfiveSrcInv`、`\CLthirtyfiveSrcCVbest`：各自 s\_k 在 t ≥ 1 上的中位数；
     - `\CLthirtyfiveChordRef`：参照值。
   - 负责人的预期：
     - TFcyc 与 TFcycU 的 s\_k 接近 0，即槽位不动；
     - C1 与 CV-best 的 s\_k 随 t 增大，即常量写入在累加。
     - 按实际结果写，不符合预期也照实报告。
   - HP 图加一行，画 s\_k(t)。
3. **CL31 的两个值都保留**，FACTS.md 中写明各自的定义：
   - `\CLthirtyoneSlotNminusTwoMax`：只看 r = N−2（0.17）；
   - `\CLthirtyoneSlotBelowMax`：r ≤ N−2 的最大值（0.29，来自 T5 month 的 r = N−3）。
4. **准备工作**：都同意，按 v7–v9 的做法进行。
   - 合并提交 019a7b5；
   - 在实验分支补 v10 的 `protocol_lock.json`（锁定提交 b7fc359）；
   - 在 `predictions_table.py` 中加 `v10_rows`。
5. **之后的工作**：按规格继续台账、ST 宏、表与图、附录、FACTS.md。
   - check.py 与 build\_claims.py 用 srun 在 defq 上运行，用 tectonic 编译。
   - 通过后推送到 `paper/composability`，用中文报告。
