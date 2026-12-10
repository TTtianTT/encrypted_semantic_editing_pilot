# 第 24 轮：按 R7 修改正文；B74–B77 的核对（负责人，2026-12-10）

- **起点**：`lead/round23`（95380b8）。
- **合并**：`cc/round23`（84e60a8，B74–B77）。双方改动的文件不重叠。
- **本轮分支**：`lead/round24`。

## 1. 核对

- **B74**：重新生成后，15 个新宏的印出值与我在 kernel 里的预览逐一相同。
- **B75**：五张图的尺寸与字体按报告接受。我看过 fig_write：两栏的刻度已经分开。
- **B76**：
  - 表 3 的宽度问题（icml2027 中 `\footnotesize` 是 9 pt）已由他们修好；本轮表 3 按第 4 节重新设计。
  - submission_check 的修正接受。
- **B77**：R7 审稿意见逐条对照台账核过，全部成立。以下是重算结果。
  - **decoder-only 被预检移除的条件**：从 `predictions_all.json` 重算。
    - 7 个按自身格式运行的组合中共移除 6 个条件：Gemma 3 weekday 的 DO2 交替与 DO5，Gemma 3 month 的 DO1a 与 DO5，Mistral weekday 的 DO2 交替，Mistral month 的 DO5。
    - 照样解码后，其中 3 个不成立：Gemma 3 两格的 DO5（0.875 与 0.000），Mistral weekday 的 DO2 交替（0.8875）。
    - 锁定检验全部成立的组合有 5 个；连被移除的条件也全部成立的只有 3 个（Gemma 2 weekday、Qwen weekday、Qwen month）。
  - **"18 combinations"**：Mistral 的两个领域各跑了两次（v15 不带控制 token，v16 用自身格式），去重后是 16 个组合。
  - **"17 conditions"**：这是第十轮时的计数，台账现在是 24 条 demoted。
  - **"the last six rounds"**：应为七轮（v10–v16）。
  - **潜空间预测**：锁定时的统计是 BART 0.922 对 0.583、T5Gemma 0.959 对 0.639。正文与表 1 印的 0.931 和 0.630 是后来的合并统计。
  - **平面余弦**：0.45 只覆盖编码器–解码器模型；decoder-only 最高 0.80（Gemma 3 month）。
  - **数学审稿第 2 点**：秩 N−2 的最优拟合切开一个平面，这一点我推导核对过。
    - 保留的那条直线上，映射为 [[cos θ, −sin θ], [0, 1]]，收敛到 −y₀·cot(π/N)，离中心最远约 a₁N/π。
    - 审稿给出的推导正确。我写成附录 C 的附注 2，并用它解释平坦谱下的不单调现象。
  - **每维一步变化最小的平面**：在实测谱下，14 个组合全是基频（1/k 下 0 个）。基频的幅度在 13 个组合中最大。新增 3 个宏（CL77）。
- **新增参考文献**：用 citation-check 核对了 5 条，全部与登记一致，Crossref 记录中没有撤稿或更正：
  - Schmid 2010，JFM 656:5–28；
  - Chen、Tu、Rowley 2012，J Nonlinear Sci 22:887–915；
  - Venkatraman、Hebert、Bagnell 2015，AAAI 29；
  - Cohen 等 2024，TACL 12:283–298；
  - Makelov、Lange、Geiger、Nanda 2024，ICLR。arXiv 版只有三位作者，ICLR 版有四位，采用 ICLR 版。

## 2. 对 Claude Code 第 23 轮 6 个问题的决定

1. **表 3**：重新设计，见 B79。
   - 去掉两列常数：S-RRR 在 N−1 处全为 1.00，C1 的 R_2N 全为 0.00，这两点写进表注；
   - 新增"预检移除（解码后是否成立）"一列；
   - C3-U4 的阈值改为正文的 0.90，结果仍是 13/21；
   - 表注给出 DO 检验的说明。
2. **fig1 的 ✗ 用线画出**：接受。
3. **fig2full**：留在附录。这一轮的 R7 修改用掉了大部分余量，正文现在在第 8 页右栏结束，余约 13 行。
4. **R7 指出的正文问题**：已全部改完，见第 3 节。
5. **12 个带 round 但不再出现的宏**：保留。它们记录的事实仍然成立，又不影响编译；以后若删正文引用，也照此处理。
6. **页边行号**：icml2027.sty 在匿名审稿模式下会画出行号（`\AddToShipoutPicture` 的 vruler），这是官方行为，保留。

## 3. 负责人本轮的修改（按 R7 意见）

**摘要**：
- 指令写入者的链"跑过训练步数就断"，不再说"在第二步断"；
- "This holds for every … we trained from the identity"；
- 闭式步：在我们跑过的每条单向链上都保持十个周期；低于秩 N−1 就失败，N−1 是精确步可能的最小秩；
- 学到的 state 写入"只部分组合"；
- D 只标出"从恒等初始化、只用解码器目标训练"的编辑器；
- 锁定写法：每轮在解码其确认链之前锁定，两次重分析例外；
- "22 decided tests"。

**引言**：
- 写明链的每一步都作用在上一步产生的潜表示上，只为计分而解码；
- 秩阈值改为 16 个组合；
- 学到的 state 写入：单向 33/167（mixed，与预期相反），交替 63 个中只有 19 个保持到 4N；
- D 的说法收窄（同摘要）；
- 锁定写法改为提交到仓库，从第十轮起打 tag；
- 两次重分析指向附录 A。

**第 2 节**：
- egoside 给出状态（front、right、back、left）；
- 定义 base operator：RRR-16，T5Gemma hour 为 RRR-32；
- 链作用在潜表示上；
- 七轮复用世界；
- 24 条 demoted；
- 两次重分析。

**第 3 节**：
- 表 1 的 status 说明不再提假设名（假设一列交 B79 去掉）；
- 写入余弦标为锁定，随机对照标为 exploratory；"Why an instruction?" 的依据改为"锁定的测量"；
- CV 在 C1 的学习率下学不会（T5Gemma）；
- 闭包与求逆约束：不写状态，单向链都不组合；求逆下交替链常保持；
- 范数惩罚等标为 descriptive；
- **decoder-only 段**按第 1 节重写：5/7、6 个移除条件中 3 个不成立、全部成立 3/7、Gemma 3 的 C3-U4 为 1/3 与 0/3；
- warm start 段压缩并改准；
- 原表 2（解码器训练的编辑器）移到附录 G。正文篇幅需要，审稿也指出表中标签未定义。

**第 4 节**：
- **命题 1 推广到任意处于一般位置的 N 个码**（数学审稿第 5 点）：定义 P_S；Ω 不再说是旋转；证明改为"S 中被 Ω 固定的向量等于其在周期上的平均，即 0"；补一句"世界偏移在 S 外时一个映射适用于所有世界"（审稿问题 3）。
- **"为什么是 N−1"重写**：
  - 界本身是初等的（仿射维数，也是循环群正则表示去掉平凡部分），问题在于真实码上的编辑能否达到它；
  - 秩 N−2 的最小二乘拟合按每维一步变化保留平面，切开变化最小的那个平面，把状态拉离编码（附注 2）；
  - 代价取决于该平面占编码的份额：1/k 时是高次谐波；实测谱下 14/14 是基频，且基频在 13/14 中幅度最大；
  - 模拟结果照旧，删去无限定的末句。
- **命题 2 的用法**：限定为 slot 拟合；全 token 一段改为"在秩 N−1 时先放弃基频，与命题 2 在基频变化最小时的预测一致（锁定，5/5）"。
- **命题 3 的用法**：加上条件——基频占读出距离的大部分，锁定权重在半圈附近满足这一点。
- 平面余弦补上 decoder-only 的 0.80；s₁ 一句标出锁定与 exploratory 的个数，并注明 Gemma 3 month 除外。
- 闭式步不再称为"exact step"；"What the account claims" 压缩；minus 路径失败一句改为相关。

**第 5 节**：
- 标题改为"flags decoder-trained instruction writes"；
- D 漏掉的情况：probe 训练的编辑器只在 2/18 格被标出，热启动的 C1 通过检查但链会断；
- 92/157 与 250/349 标为 descriptive；
- 潜空间预测改印锁定时的统计，合并后的数值标为 descriptive；
- "held everywhere" 改为"nearly everywhere"，并给出第 8 个单元的值 0.89；图 5 图注同步；
- "What to check" 收窄为"只用解码器目标训练的编辑器"。

**第 6 节（相关工作）**：
- 补充：ripple effects（Cohen 2024）、子空间修补错觉（Makelov 2024）、DMD（Schmid 2010；去均值后等于 DFT，Chen 2012）、一步模型迭代漂移（Venkatraman 2015）；
- 写明我们问的是：在冻结模型的编码里，编辑要写在哪里才能被迭代。

**第 7 节与结论**：
- 自然文本的冻结检验"按锁定成立"，被移除的条件写明不成立（0.31）；
- 9B–9B 改为 6 项中 5 项成立；
- Remark 1 改为正文自足的一句；
- 两个补救"只部分有效"，并说明下一状态的编码器不存在时（如潜在推理的一步），目标从哪里来还没有测；
- 两个属性一句收窄；
- 种子数改为 7 或 8；
- 结论同摘要收窄。

**附录**：
- 附录 C：新增附注 2（切开的平面）；命题 2(c) 注明保留的直线任意、作用为投影；附注 1 写明误差模型。
- 附录 D：岭参数 λ > 0 时平面按 e_k·v_k/(v_k+λ) 排序。
- 附录 G 的 D.10：不单调现象由附注 2 解释，删去"we have not analysed this"。
- "preregistered" 全部改为 "locked"。

**台账**：
- 新增 `scripts/derived_r24.py`（15 个键，其中 do_locked_allheld 只作核对用），在 build_claims 中注册；
- `derived_r22` 的 C3-U4 阈值改为 0.90；
- claim_map 新增 14 个宏：CL37 1 个，CL56 1 个，CL74 8 个，CL76 1 个，CL77 3 个。

**篇幅**：本地 xelatex 编译，正文在第 8 页右栏结束，余 12.9 行；正文浮动体都在第 2–7 页。

## 4. Claude Code 第 24 轮任务（从 lead/round24 开 cc/round24；只用 CPU，defq，不加 `--gres`）

顺序：B78 → B79 → B80 → B81 → B82。

**B78：台账与生成表的文字**
1. 用 build_claims.py 重新生成，然后跑 check.py。逐一核对 14 个新宏的印出值：
   - CLthirtysevenDemotedAll 24；
   - CLfiftysixCosMaxDec 0.80；
   - CLseventyfourRemovedN 6、RemovedFail 3、AllCondHold 3、GthreeWdCthree 1、GthreeMoCthree 0、CthreeSeedsPer 3、AllCOneDLo 0.84、AllCOneDHi 1.00；
   - CLseventysixCombos 16；
   - CLseventysevenFundLeast 14、FundLeastInvK 0、FundLargest 13；
   - CLseventyfourAllCthreeCompose 仍为 13。
   不一致就报告，不要改 derived。
2. 重跑 bound_audit，违反须为 0。
3. **生成表格的可见文字**中：
   - "preregistered" 一律改为 "locked"（readout、thresholds、claims 等表，以及 appendix_tables.py、claim_table.py、locked_en.py、v10_tables.py 印出的文字）；
   - 内部路径与文件名改为中性说法，如 "paper/scripts/d_accept.py"、"composability_mechanisms_v4"、"lib5.planes"、"generated/….json"。
   - 然后在编译出的 PDF 文本中检索 `.py`、`.json`、`paper/`、`experiments/`、`composability_`、`lib5`、`results/`，参考文献以外命中须为 0。注释里的不用管。

**B79：表 1 与表 2（do_summary）**
1. **表 1（table1.tex）**：
   - 去掉 hypothesis 一列，表注由我改（已改）。
   - "Latent prediction" 一行改为锁定时的 v5 L1 统计（BART 0.922，T5Gemma 0.959），n 与按世界聚类的 bootstrap 区间用锁定时的记录重算，status 仍为 decided。
   - 若记录不足以重算区间，报告原因，先只印数值与 n。
2. **表 2（正文的 decoder-only 表，`do_summary.py`）**：
   - **列**：model（写全名与规模，放不下才缩写）、dom、ℓ、S-RRR N−2、C1 D（seed 中位数）、C3-U4（composes 的 seed 数，阈值 0.90）、readout（一致率/朴素基线）、locked（✓ 或失败的检验名）、removed（预检移除的条件，解码后不成立的加 ✗；DO2 的交替一半记为 DO2a）。
   - 去掉 S-RRR N−1 与 C1 R_2N 两列。数字保留前导零，宽度不超过 234.88 pt；放不下时先去掉 ℓ 一列，把层写进表注。
   - **表注**（英文，照用，可按宽度微调措辞）：
     > Decoder-only models in their own prompt format (wd/mo: weekday, N=7 / month, N=12; ℓ: edited layer). In every row the closed-form slot fit S-RRR composes at rank N−1 (R_2N = 1.00) and the decoder-target slot editor C1 has R_2N = 0.00. S-RRR N−2: one-way R_2N one rank below; C1 D: seed median of the step-1 disagreement; C3-U4: seeds of the state-supervised slot editor that compose; readout: agreement of the plane readout with the decoded state / naive baseline. Locked tests: DO1a S-RRR composes at N−1, DO1b it fails at N−3, DO2 freeze signature, DO3 s_1 smallest, DO4 C1 writes an instruction, DO5 C3-U4 composes (seed median R_2N ≥ 0.95), DO6 readout agrees; ✓ if all held, else the failed ones. Removed: conditions that the latent pre-check removed before the lock, ✗ if they fail when decoded (DO2a: the alternating half of DO2). *Descriptive (not locked).
   - 用论文自己的 preamble 实测宽度并报告。

**B80：两项只用 CPU 的补充分析**（回答审稿问题 5、6；结果都是描述性的）
1. **不依赖平面投票模型的 D**：用最近干净码读出（不用 vote model）重算第五轮锁定检验的 D：66 个解码器训练格子与 82 个 state-supervised 格子。报告两组的分离（前者最小 D、后者最大 D），以及与 vote model 不一致的格子数。
   - 需要缓存的第 1 步编辑后槽位向量。若没有缓存，报告补算需要的 GPU 时间，**不要跑 GPU**。
2. **C1 写入投影到张成 S 上**：对第十五轮 SL 的 C1-slot 编辑器，把第 1 步写入投影到 S（与 SS-P 相同的投影），只在潜空间用最近码读出，报告读为目标、读为源状态、读为其他的 world 比例，以及投影后写入的范数占原写入的比例。
   - 同样只用缓存；没有缓存就报告，不跑 GPU。
- 两项都写成 json 与一个附录小表（`\label{tab:readout-nearest}`、`\label{tab:c1-proj}`），由我接入正文或附录。

**B81：编译与提交检查**
- tectonic 编译，跑 submission_check。
- 报告：总页数；第 8 页 "(limits:" 所在栏与余量；正文每个浮动体所在页与栏；未定义引用；overfull 的变化；PDF 文本检索（B78 第 3 条）的结果。

**B82：R7b 复核**（两个冷启动子代理，规程同 R7，只读 B81 编译出的 PDF 与台账）
1. **论断复核**：逐条复核 R7 审计中标为 UNSUPPORTED、STATUS、SCOPE 的全部行，以及本轮改过的每一句（`git diff lead/round23..lead/round24 -- paper/sections paper/main.tex`），按同样的四类给出判定。
2. **数学复核**：
   - 第 4 节命题 1 的新证明（推广到一般位置的码）；
   - 附录 C 新增的附注 2（切开平面时的不动点、距离与读出权重的结论）；
   - 命题 2(c) 与附注 1 的改动；
   - 附录 D 中 λ > 0 时的排序公式。
- 结果写入 `paper/REVIEW_R7b.md`，审计表追加到 `paper/REVIEW_LOG.md`。报告里给出判定统计，并列出仍不成立的句子（附原文）。

**不变的约束**：
- 用 sbatch/srun，入口调用 `require_slurm()`；
- 登录节点不跑任何 Python；
- 本轮不用 GPU；
- 不删用户文件（`.git/objects/4e` 下的 0 字节 tmp_obj 仍等待用户决定）；
- 不改 sections/*.tex 与 main.tex；
- 提交信息末尾带署名行。
