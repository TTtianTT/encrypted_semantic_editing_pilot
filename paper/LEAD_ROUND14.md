# 第 14 轮：回应第六轮审稿（负责人，2026-12-07 下午）

- **基线**：`lead/round13`（35ad4de）快进到 `cc/round14`（132f0fd；B45 在 f52219a 与 535b10f，B46 在 132f0fd）。
- **本轮分支**：`lead/round14`。
- **v14 计划**：`PLAN_v14.md`，等 `/dataset1` 清理出空间后开工。

---

## 1. B45 与 B46 的核对

- **B45**：
  - 负责人列出的宏全部一致；
  - CLmetaRounds = 13，GPU 合计 131.3 h；
  - check.py 通过；tectonic 81 页，余 11.0 行。
- **B46**：R6 为 6/10，置信度 4/5。审稿原文、核实备注与审计表都在 REVIEW_R6.md 与 REVIEW_LOG.md。
- **R6 的 M1 属实**，是负责人上一轮写错的。负责人查了各轮的训练代码：
  - lib4、lib5、lib6、lib7、lib8、lib10、lib11 的展开训练都是 `rng.choice(('plus', 'minus', 'alt'))`；
  - 所以 MP、LC、ALT 中的全部 C3-U4 族编辑器都在三种路径、长 1–4 上训练过。
- **R6 的 Q6（RRR-r 的算法）**：
  - 代码 `canonical_write_reachability_v1/fit.py` 的 `solve`：先白化，`a = (C+λI)^{-1/2} Σ_xy`，再对 `a` 做 SVD，得到 `B_r = B̂ V_r V_r^T`；
  - 这是（带岭项的）降秩回归，不是对 B̂ 的截断 SVD，所以命题 2 适用（λ → 0 时）。附录 D 已写成公式。
- **两件操作上的事**：
  - 子代理在登录节点误敲了一次空的 `python3 -`，没有执行任何东西。规则再次写明。
  - `/dataset1` 配额已满（见第 5 节）。

## 2. 对 R6 的回应（正文，本分支）

| 意见 | 修改 |
| --- | --- |
| **M1** 训练路径 | 摘要、引言、第 4 节、结论、CL54 与附录 G 都改为：展开训练本就含 plus、minus 与交替路径（长 1–4），这些编辑器在单向链上两个周期内组合，但在别的路径上、或更长时不可靠。附录 G 写明训练中见过的路径类型解释不了这个差异，几乎所有首次失败都在第 4 步之后。新的检验交给 v14 的 AU。 |
| **M2** "all started from a state write pass it without composing" | 摘要与引言改为 "every editor started from a state write, pass it whether or not they compose"；第 6 节同样改。 |
| **M3** 热启动比较挑了数据 | 第 4 节热启动段重写：<br>• 距离取两条路径、全部目标（0.11–0.73；C3-U4 为 0.18–0.48）；<br>• 写明平面内份额区分不了结果（C3-U4 为 0.77–0.93；TFinv 在 BART 上 0.78 却不保住任何单向链；T5Gemma weekday 上 C1 为 0.01 却保住 plus）；<br>• 写明 BART month 交替链上热启动不如从恒等映射训练的（0.33–0.72 对 0.84–1.00），T5Gemma month 上则较好；<br>• 写明 18 个锁定判定中 8 个违背预期（6 个 mixed）；<br>• 附录 G 引用 tab:ws-all（B48 生成），并列出两轮全部热启动及其训练损失。<br>L2 单独的热启动交给 v14 的 WL2。 |
| **M4** 指令 / 状态二分 | 第 3 节把 D ≤ 0.2 改称 readout-consistent first step，注明锁定检验中称为 state write，并给出四种行为的分类。标题改为 "Decodable Is Not Composable: Which Edits of Encoder Representations Can Be Applied Again?"（需作者确认，见第 6 节）。 |
| **M5** 链长 | 第 6 节改为 "two cycles of decoded chains do not certify composition"，并写明交替链只跑到 2N、所有链都不超过 4N；结论改为 "decoded one-way chains of two cycles still miss failures"。交替链到 4N、10N 子集与生存曲线交给 v14 的 LC2。 |
| **M6** 筛查 | 正文已写明筛查只看得到槽位里的错误。92/157 的扩展交给 B50。热启动的 D_re 交给 v14 的 DRE。 |
| **M7** 平面与命题 2 | 第 5 节：<br>• 平面"只对理想（循环）码正交"；<br>• 命题 2 只在理想槽位码上证明，作为对整序列拟合做锁定检验的动机；<br>• 附录 D 写出 RRR-r 的公式。<br>实测平面夹角交给 B50。 |
| **M8** 统计与收尾 | 第 3 节写明区间合并了 seed，凡是取决于多少个 seed 组合的论断都给逐 seed 的范围（B49 补进表）。<br>收尾各项：<br>• "224" 交给 B47；<br>• 表 6 已由 535b10f 补上；<br>• 表 21 加入两行热启动；<br>• D.4 中 RRR-16 的 0.92 改为 "composes on every path there, its alternating month chain on T5Gemma at 0.92"；<br>• "D ≤ 0.00" 改为 "D = 0.00"；<br>• 附录 A 的内部用语改写；<br>• AI Disclosure 仍待作者确认。 |
| **次要意见** | • "in either direction" 改为三种方向组合；<br>• "6 of the 18" 改为 8 of 18 违背预期；<br>• 较长的展开训练限定为 BART weekday；<br>• 表 2 的图注写明合并了两条单向路径；<br>• 引言中描述性的清点不再标为 locked；<br>• 附录 G 加上 WSS 中 PC-U4 的漏判；<br>• "will be released" 改为具体说明。<br>表 12 的区间与附录 F 的舍入交给 B47。第 2 节的扩写因篇幅暂缓。 |
| **建议移到附录的内容** | • 第 3 节的前九轮账目；<br>• 第 5 节冻结检验的细节（附录 G 新增 "The freeze test in full"）；<br>• 第 4 节约束权重网格的细节；<br>• 第 6 节后加的指令写入者（附录 G 新增一段）。 |

**新的派生值**（`derived_v13.py`，在 kernel 中逐项求值）：

| 派生值 | 值 |
| --- | --- |
| v13_ws_all_against | 8 |
| v13_ws_dist_all_lo/hi | 0.11/0.73 |
| v13_wsc_dist_both_lo/hi | 0.18/0.48 |
| v12_ws_tfinv_inplane_bart_min | 0.78 |
| v12_ws_tfcyc_inplane_bart_lo/hi | 0.62/0.68 |
| v13_wsd_c1_t5_inplane_max | 0.01 |
| v13_wsc_bart_month_alt_lo/hi | 0.33/0.72 |
| v13_wsc_t5_month_alt_lo/hi | 0.16/0.53 |
| v13_wss_pcu4_miss_dec/pred | 0.00/0.94 |

## 3. 版面

本地 xelatex 预览（新宏取自 kernel，tab:ws-all 尚未生成）：结论之后余 13.4 行，tectonic 估计约 11 行。

---

## 4. B 线任务（Claude Code；只用 CPU、走 defq；从 lead/round14 开 cc/round15，推送，不合并）

**B47 重新生成与收尾**
- `CLthirtysevenPredictions` 改为从 predictions_all 计 v1–v9 的锁定预测数（应为 225），依赖它的比率宏一并改（审稿人算出 0.693 与 0.733）。
- 表 12 中 0 或 1 的值改用精确区间（Clopper–Pearson，n 为不同 world 数），与全文一致。
- 附录 F 的 GPU 小时：列出的各轮之和与合计因舍入差 0.1，改为多给一位小数，或加一句舍入说明。
- 重新生成全部台账与表，运行 check.py。
- 用 tectonic 编译，报告：
  - 总页数；
  - 第 8 页结论之后的余量（结论最后一行是 "(limits: Section 7)."，须 ≥ 8 行）；
  - 未定义引用（tab:ws-all 由 B48 生成）。

**B48 全部热启动一张表（tab:ws-all）**
- 生成 `generated/tables/ws_all.tex`，标签为 `\label{tab:ws-all}`。附录 G 的第十三轮一节已用 `\IfFileExists` 引入这个文件，不需要改正文。
- 收录 v12 与 v13 的全部热启动编辑器（含 v12 的 α = 0.5），每行一个编辑器。列为：
  - 目标、骨干、领域、seed；
  - 两条单向路径离起点的距离；
  - 写入在平面内的份额；
  - R_1；
  - 三条路径的 R_2N；
  - D；
  - 训练损失各项（CE、L2、探针、约束）的起点（first_k）与终点（last_k）。
- 来源文件：ws_*.json、ws_train_*.json、ws13_*.json、ws13_train/*.json。
- 表太宽就分两块，或用 longtable。

**B49 逐 seed 的范围**
- 表 1 与表 2（tab:instr）中，凡是合并了多个 seed 的训练编辑器行，加一列逐 seed 的 R_2N（或 R_2）的最小–最大值。
- 数值进台账（claim_map 加宏）。
- 若某行只有一个 seed，写 "–"。

**B50 两项描述性分析**
1. **D 的接受率扩展到全部轮次**：
   - 列出所有 D ≤ 0.2 的格子，并注明单向 R_2N 是否组合。范围包括：第五轮的锁定格子、第十轮的网格、第十一轮的标签目标格子（18 个）、v12 与 v13 的热启动格子。
   - 按来源汇总"D ≤ 0.2 但不组合"的个数。
   - 结果写进附录表，汇总数进台账。
2. **实测谐波平面的夹角**：
   - 对每个（骨干，领域），用读出所用的平面基（同 lib 中 `planes` / `gram_planes`）计算不同平面之间的主角余弦，报告最大的 |cos|。
   - 结果写进附录表，全局最大值进台账。
   - 若计算需要 GPU 或大文件，先报告再做。

## 5. 磁盘与空间（需要用户处理）

- Claude Code 先报告：
  - 配额与已用量（`lfs quota` 或 `df`，以集群为准）；
  - 工作目录下按目录的用量（`du -sh`，前 30 项）；
  - 可删的候选：临时文件、预览目录、可重新生成的缓存、重复的 checkpoint，各附大小与是否可重新生成。
- 除本轮自己产生的临时文件外，**不得删除任何文件**，由用户决定删什么。
- 空间清出后，按第十四轮报告的建议再处理 `.git/worktrees/-paper-worktree/gc.log`。

## 6. 等作者决定

1. **标题**：已改为 "Decodable Is Not Composable: Which Edits of Encoder Representations Can Be Applied Again?"。R5 与 R6 都指出原副标题与证据不符；作者不同意可改回或另定。
2. **AI Disclosure**：措辞须由作者确认，确认后删除占位。
3. **仓库**：审稿期间是否设为私有，是否准备匿名的补充材料。
4. **空间**：清理 `/dataset1`，顺便删除 `.lead8-preview/`。
