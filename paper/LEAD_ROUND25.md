# 第 25 轮：按 R7b 修改；B80 接入；篇幅（负责人，2026-12-10）

- **起点**：`lead/round24`（572593d）。
- **合并**：`cc/round24`（120334b，B78–B82）。双方改动的文件不重叠。
- **本轮分支**：`lead/round25`。

## 1. 核对

**B78**：新宏的印出值与 LEAD_ROUND24 一致；check.py 与 bound_audit 均通过。

**B79**：
- 表 1 的潜空间预测改印锁定时的 L1：BART 0.922 [0.919, 0.926]（38,880），T5Gemma 0.959 [0.956, 0.962]（32,160），与台账 CL8 一致。
- 表 2"移除"一列：表 2 各行对应 `predictions_all.json` 中 6 条 demoted 记录（另有 1 条属于不带控制 token 的 Mistral 运行，不在表 2 中），逐条核过。✗ 正好落在 `meets = False` 的 3 条上：Gemma 3 wd 的 DO5（种子 0.481/0.875/1.000）、Gemma 3 mo 的 DO5（0/0/0.456）、Mistral wd 的 DO2a（0.887 < 0.90）。

**B80**：从 `readout_nearest.json` 与 `c1_proj.json` 的逐格记录独立重算：
- **最近干净码读出下的 D**：
  - 66 个解码器训练格子的 D 全为 1.00，82 个 state-supervised 格子全为 0.00，即第五轮锁定检验的全部 148 格；
  - 与 vote model 判定不同的格子为 0；
  - 读出本身不同的 world-cell 只有 12 个，都不改变 D；
  - CPU 重算的第 1 步向量，用锁定的 vote model 读出，与链记录在每个 world 上一致（最小一致率 1.00）。
- **C1-slot 投影到干净码的张成**（SS-P 投影所用的张成）：
  - 投影后范数比的各格中位数为 0.091、0.096、0.040、0.054，即 0.04–0.10；
  - 投影写入为源–目标距离的 0.24–0.37，原写入为 3.2–7.1 倍；
  - 投影前后最近码都 100% 读为源状态。
  - 这些都是每个模型×领域格子的中位数，正文据此写"a median"。

**潜空间重放**（`latent_replay.json`，18 次运行，用于核对正文措辞）：
- 秩 N−2：潜空间与解码的单向 R_2N 都至多 0.17。
- 秩 N−1：解码全部为 1.00；潜空间除 Gemma 3 外也全部为 1.00。Gemma 3 用最近码读出为 0.84–0.89，用 vote 读出为 0.91–0.95。
- 第 4 节原句"compose at N−1 and fail one rank below …, also when replayed in latent space"暗示 N−1 在潜空间也处处组合，这是过度表述，已改（见第 3 节）。图 3 的图注本来就写对了。

**B82（R7b）**：仍不成立的句子与数学审稿的 12 条意见，我逐条核过，都已在第 3 节处理。

## 2. 对 Claude Code 第 24 轮 7 个问题的决定

1. **第 8 页余量**：
   - 本轮我压缩了结论、第 7 节"latent pipelines"一段，把"What the account claims"并成第 4 节的一句，并缩短了图 4、图 5 的图注；
   - 本地 xelatex 编译后，正文在第 8 页右栏结束，余 12.1 行；
   - 上一轮 tectonic 比本地 xelatex 少约 2 行，预计 tectonic 下约余 10 行（以 B86 实测为准）；
   - 再由 B84 缩短表 2 表注、把五张图压矮，目标是 tectonic 下余量 ≥ 15 行，给 R8 的修改留出空间。
   - 注意：第 8 页左栏底部，"What this means for latent pipelines" 一段的起点对前文长度很敏感。前文多出 2 行，这一段就会整段移到右栏，余量骤降约 7 行。B86 请报告这一段从哪一栏开始。
2. **B80 的向量用 CPU 补算**：接受。补算的向量在 148 格的每个 world 上都复现了链记录的读出，这比读缓存更可靠。
3. **附录续表的 naive 一行**：改用同一批锁定数据（BART 0.583 [0.576, 0.589]，T5Gemma 0.639 [0.624, 0.653]），见 B84。
4. **表 2 用短模型名、ℓ 写进表注**：接受。
5. **两条提交信息里的数字有误**：已知，不需要改提交。
6. **R7b 指出的正文问题**：已全部改完，见第 3 节。
7. **B80 两表**已接入附录：
   - `tab:readout-nearest` 放在附录 D "Further analyses" 小节新增的"step-1 check without the harmonic readout"段，在 tab:d-accept 之前；
   - `tab:c1-proj` 放在 D.6（第十五轮）的 SL 段之后。
   - 两表仍是 `table[t]`，当前在附录中位置正常。

## 3. 负责人本轮的修改

**状态标注**：
- 秩阈值与潜空间重放（引言、第 4 节、图 3 图注）都标为 descriptive；
- 正文"16 个组合"与附录"18 次运行"的关系在 D.10 写明。D.10 中 N−2 一句原把 18 次运行称作"combinations"，已改为"runs"。

**限定**：
- 摘要改为"that learned the step from the identity"；
- 引言改为"for editors that learn the step from the identity"；
- 一步检查在摘要、引言和第 5 节（第一段与"What to check"）中统一为"flags/rejects the instruction writes of editors trained from the identity on the decoder objective alone"；
- 第 5 节最近码一句补上"of the fifth round"；
- 常向量两半都写明：BART 只学会 minus，T5Gemma 都没学会；
- "measurements above are locked, except the random-direction null"；
- warm start 改为"most of the chains break"，热启动 C1 同样改为"most of its chains break"；
- 两个属性的结果改为"mostly still decode correctly"；
- 摘要的"fails below"改为"does not compose below"；
- 合并统计改为"over all non-CE cells of the fifth round"；
- decoder-only 一段的附录引用改为 D.6 和 D.7。

**协议**：
- 删去没有来源的"(from the tenth round on as a tagged commit)"；
- 复用世界的检验清单补上 decoder-only。

**数学**：
- **第 4 节**：
  - 命题 1 的表述改为：Ω 只推进原始（未正交化的）DFT 平面；证明补上"周期平均消去每个 c̃(x)"；"offsets lie outside S"改为"世界共享 c̃、偏移之差与 S 正交"。
  - 阈值一句改为：解码时 N−1 组合、N−2 失败；潜空间中 N−2 处处失败，N−1 除 Gemma 3 外都组合。
  - "为什么是 N−1"一段：机制限定为理想码上的最小二乘拟合；写出拉离距离 a_k/sin(πk/N)；写明 14 个组合是哪些（编码器–解码器、Gemma 2/3、不带控制 token 的 Mistral），以及"最大幅度 13 个，其中一个是并列"；模拟部分统一标为 descriptive。
- **附录 C**：
  - 命题 1 改为对任意码成立，用不动向量证明，理想码作为特例；
  - 命题 2(c) 写出作用 I + P_ℓ(Ω₁ − I)；
  - 附注 2 的距离改为 |y₀|/sin(π/N)，只在 |y₀| > a₁ sin(π/N) 时才在圆外；写明 N = 12 等幅时冻结优于切开，N ≤ 8 时可能反过来；限定为"严格最小"的平面；
  - 附注 1 重写误差模型。
- **附录 G（实现）**：岭回归的排序只对理想 slot 码成立；补上保留平面被收缩 v_k/(v_k+λ)，以及由此每步约 (1 − s_k) sin θ_k 的相位滞后；全 token 拟合两条都不适用。
- **附录 D.10**：
  - 改为"Remark 2 suggests why, though we have not tested it beyond ideal codes"；
  - 注明谱的排序用的是 RMS；Gemma 3 month 的锁定检验 DO3 结果相反；岭回归下被切开的平面可能不同；
  - "offsets outside the span"改为"orthogonal to the span"。

**B80**：
- **第 3 节**加一句：C1 写入投影到干净码的张成后，中位数只剩 0.04–0.10 的范数，读出仍是源状态（CL79）。
- **第 5 节**加一句：最近干净码读出在第五轮全部 148 格上给出相同的 D（CL78）。
- **附录**：
  - D.6 写出投影的三个中位数与读出，结论措辞为"the part of the write that lies in the span does not move the slot to the next state"；
  - D 的"Further analyses"新增 CL78 一段，并写明向量是 CPU 补算的。

**台账**：新增 `scripts/derived_r25.py`（16 个键），在 build_claims 中注册；claim_map 新增 CL78（7 个宏）与 CL79（9 个宏）。

**篇幅**：
- 结论第二段压缩；
- 第 7 节"latent pipelines"一段压缩；
- "What the account claims"并成第 4 节的一句；
- 图 4 图注压到两行；
- 图 5 图注删去与正文重复的一句。

## 4. Claude Code 第 25 轮任务（从 lead/round25 开 cc/round25；只用 CPU，defq，不加 `--gres`）

顺序：B83 → B84 → B85 → B86 → B87。

**B83：台账**
1. 重新生成并跑 check.py。核对 16 个新宏：
   - CL78：Cells 148、CE 66、State 82、CEDMin 1.00、StateDMax 0.00、Differ 0、RecomputeMin 1.00；
   - CL79：Editors 12、Source 1.00、Target 0.00、NormLo 0.04、NormHi 0.10、StepLo 0.24、StepHi 0.37、WriteLo 3.2、WriteHi 7.1。
   不一致就报告，不要改 derived。
2. 重跑 bound_audit，违反须为 0。

**B84：表与图的篇幅**（目标：tectonic 下第 8 页余量 ≥ 15 行）
1. **表 2 表注**换成下面这段（英文原文照用，可按宽度微调措辞，但不得删去任何阈值或定义）：
   > Decoder-only models in their own prompt format (edited layer ℓ: Gemma 2 2B 10, Gemma 3 12B 18, Mistral-Small 24B 16, Qwen3 32B 28; wd/mo: weekday, N = 7 / month, N = 12). In every row S-RRR composes at rank N−1 and C1 has R_2N = 0.00. Columns: one-way R_2N of S-RRR at N−2; seed-median D of C1; C3-U4 seeds with R_2N ≥ 0.90; agreement of the plane readout with the decoded state / naive baseline. Locked tests (✓: all held, else the failed ones): DO1a/b S-RRR composes at N−1 / fails at N−3; DO2 freeze signature (DO2a: its alternating half); DO3 s_1 smallest; DO4 C1 writes an instruction; DO5 C3-U4 composes (seed median R_2N ≥ 0.95); DO6 readout agrees. Removed: conditions dropped by the latent pre-check before the lock (✗: fails when decoded). *Descriptive (not locked).
2. **五张图压矮**：宽度不变，只降低高度，内容、文字与 8 pt 字号都不变，仍用 `_style.py`。
   - 图 1 `fig1.pdf`：2.3 → 2.0 英寸；
   - 图 4 `fig5.pdf`：2.2 → 1.9 英寸；
   - 图 3 `fig_rank.pdf`：2.6 → 2.3 英寸，图例可排成两行或放进图内空白处；
   - 图 2 `fig_write.pdf`：2.9 → 2.6 英寸，图例排成一行；
   - 图 5 `fig_lc2_main.pdf`：3.0 → 2.7 英寸。
   - 如果某张图的现高与上面不符，按同样减 0.3 英寸处理并报告。
   - 报告每张图的实际尺寸，附 PNG 预览（放 scratch，不进 paper/）。
3. **表 1**：
   - "Closed-form RRR-16, one-step R_1"（gate）一行移到附录续表 table1_more，R_2N 一行保留；
   - table1_more 的 "Naive step-1 prediction" 一行改用同一批锁定数据：BART 0.583 [0.576, 0.589]，T5Gemma 0.639 [0.624, 0.653]，n 同 L1。

**B85：S-RRR 的岭参数**（回答 R7b 数学第 3 条；CPU，描述性）
- 对 16 个按自身格式运行的组合，S-RRR 在秩 N−1 与 N−2 的拟合，报告以下各项：
  - 所选 λ，以及 λ/v₁（v₁ 为基频每维输入方差）；
  - 岭排序 e_k v_k/(v_k+λ) 是否仍把基频列为最先放弃的平面；
  - 保留平面的收缩系数 s_k = v_k/(v_k+λ) 的最小值。
- λ 若未存，就在内层划分上按原规则重选：只用 CPU 和缓存的干净编码，不解码。
- 输出 json 与附录小表（`\label{tab:srrr-ridge}`）。

**B86：编译与提交检查**
- tectonic 编译，跑 submission_check。
- 报告：
  - 总页数；
  - 第 8 页 "(limits:" 所在栏与余量；
  - "What this means for latent pipelines" 一段从哪一页哪一栏开始；
  - 正文浮动体所在的页与栏；
  - 未定义引用；
  - overfull 的变化；
  - PDF 内部路径检索。

**B87：R7c 复核**（两个冷启动子代理，规程同 R7b，只读 B86 编译出的 PDF 与台账）
1. **论断复核**：R7b 中所有非 SUPPORTED 的句子，加上本轮改过的每一句（`git diff lead/round24..lead/round25 -- paper/sections paper/main.tex`）。
2. **数学复核**：
   - 附录 C 的命题 1（任意码）与证明；
   - 命题 2(c)、附注 1、附注 2 的新措辞；
   - 附录 G 的岭回归一段；
   - 第 4 节的命题 1 与"为什么是 N−1"一段。
- 结果写入 `paper/REVIEW_R7c.md`，审计表追加到 `paper/REVIEW_LOG.md`。报告里给出统计，并列出仍不成立的句子（附原文）。

**不变的约束**：
- 用 sbatch/srun，入口调用 `require_slurm()`；
- 登录节点不跑任何 Python；
- 本轮不用 GPU；
- 不删用户文件（`.git/objects/4e` 下的 0 字节 tmp_obj 仍等待用户决定）；
- 不改 sections/*.tex 与 main.tex；
- 提交信息末尾带署名行。
