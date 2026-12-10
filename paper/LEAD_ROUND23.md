# 第 23 轮：B69–B73 的核对；图表接入正文；为什么恰好是 N−1（负责人，2026-12-10）

- **起点**：`lead/rewrite1`（28f8568，第一遍改写）。
- **合并**：`cc/round22`（b421357，B69–B73）。两边改动的文件不重叠，合并无冲突。
- **本轮分支**：`lead/round23`。

## 1. 核对（负责人在 kernel 里从结果文件重算）

**B70**（`theory_sim.json`、`amp_profile.json`）：
- 与真实 r* 相同的格子数：1/k 为 4/14，平坦谱为 7/14，实测谱为 12/14，与报告一致。
- **报告中的一处计数需要更正**："1/k 设置下 10 格的 r* 低于 N−1"不对。
  - 1/k 下 r* 低于 N−1 的是 8 格（即 CL75 的 `\CLseventyfiveBelow`）。
  - 另 2 格是 Gemma 3，在任何秩都不组合。
  - 10 是"不相同"的格数，不是"更低"的格数。正文用 8。
- **实测谱，逐 seed**：
  - N−1：12 格的 5 个模拟 seed 都 ≥ 0.90，plus 与 minus 两条路径都如此；
  - N−2：所有格子、所有 seed 都 < 0.90。单 seed 最高 0.32（BART compass8），seed 均值最高 0.16；真实拟合最高 0.17。
- **1/k，N−2**：8 格的 5/5 个 seed ≥ 0.90。
- **平坦谱，N = 12**：5 格（除 Gemma 3 与 Mistral† month）的 r* 为 9，是测过的最低秩；这些格子在秩 10 都失败。也就是说，平坦谱在 N = 12 时对秩不单调。
- **幅度换算**：按 `theory_sim.py` 的编码模型核对了推导，换算正确：
  - k < N/2 时，‖F_k‖ = a_k·N/√2；
  - N 为偶数时 k = N/2 那一维，‖F_k‖ = a_k·N。

**B73（表 3）**：
- 不用 `do_summary.py`，直接从三轮 `predictions.json` 的 cells 独立重算，8 行全部一致：
  - S-RRR 在 N−1 处为 1.00，在 N−2 处 ≤ 0.14；
  - C1 的最大 R_2N 为 0；D 的 seed 中位数为 0.84–1.00；
  - C3-U4 的逐 seed 值、读出一致率与朴素基线、检验列。
- C3-U4 在七个锁定组合中合计 13/21 个 seed 的 R_2N ≥ 0.95。阈值取 0.90 时结果相同，因为没有 seed 落在 0.90–0.95 之间。

**B69**：
- 改写后正文变了，所以我在合并后的文本上重跑了 `bound_audit.py` 的逻辑，输出只写到临时目录。
- 合并后命中 47 处，违反 1 处（G:114）。按下文改完后：命中 50 处，违反 0 处，方向与 round 全部一致。
  - 新增的 3 个 CL77 界值宏是 `round: up`，等 claims.yaml 重新生成后才能判定。

**B71（三张图）**：逐张看过 PNG 预览。
- **fig_write**：内容正确。左右两栏的刻度 "1" 和 "0" 挨在一起，读起来像 "10"。
- **fig_rank**：内容正确。caption 草稿"在 N−1 处两种读出下都组合"对 Gemma 3 不成立：它的潜空间最近码读出在 N−1 处只有 0.84–0.86。图注已改正。
- **fig_lc2_main**：高 4.3 英寸，太高（见第 3 节的篇幅）。

**B72**：三份脚本里没有明文作者字符串；匿名包的扫描结果按报告接受。

## 2. 对 Claude Code 第 22 轮 7 个问题的决定

1. **表 3 的层 ℓ 从各轮锁定的 protocol.json 读**：接受。
2. **表 3 的检验列**：
   - † 标出被预检移除的 DO5；
   - exploratory 的检验不计；
   - N−2 列直接读 `SRRR{N−2}`。
   以上都接受，表注已经写明。
3. **小值在两位小数下损失精度**：不另设规则。
   - 定向舍入保证印出的界值为真；
   - 这些句子说的都是"接近 0"，论点不在精度；
   - 统一两位小数，规则简单，读者也容易核对。
4. **"less than / up to / within"**：
   - 并入界值词表（B74）：
     - 上界：less than、fewer than、up to、within；
     - 下界：more than、over、exceeds，但只在其后是非整数时算。
   - G:116 改写为不再引用该宏（"less often than RRR-16 does anywhere"）。
   - 06 节的 "comes within Lo–Hi" 改为 "falls short of it by only Lo–Hi"，这是区间，不是界值。
   - 区间（lo–hi）一律就近舍入，与表格一致。
5. **B70 的幅度换算**：推导正确（见第 1 节），接受。
6. **离线可读性**：
   - 图 3 的横向错开已写进图注；
   - 图 4 读图得到的数值不进正文。
7. **接入正文**：
   - 表 3 接入第 3 节；
   - `amp_profile` 表接入附录 G 的 app:theory-sim；
   - 三张主图都已接入；
   - theory_sim 表注现在可以引用 `tab:amp-profile`（B74）。

## 3. 负责人本轮的改动

**为什么恰好是 N−1（CL77，B70）**：
- **第 4 节 "Rank N−1" 段**：
  - 命题 1 只给出精确一步所需的秩下界。秩 N−2 的拟合只是让 S 的一个方向不动；这个方向若只承载编码的一小部分，链仍能存活。
  - 按 1/k 衰减时，模拟在 8/14 个组合中秩低于 N−1 就能组合。
  - 实测幅度衰减得慢得多（α 为 0.04–0.60），用它的模拟在 12 个组合中把阈值精确放在 N−1，只有 Gemma 3 例外（任何秩都不组合）。
  - 这一段标为描述性，并写明是在第一次模拟失配之后才测的。
- **附录 G**：新增一段，给出逐 seed 结果、平坦谱的结果和不单调现象，并接入 `tab:amp-profile`。

**台账**：
- 新增 `scripts/derived_r22.py`（b70_*；另有 do_all_c3_compose/do_all_c3_n），已在 `build_claims.py` 中注册；
- 新增 CL77（13 个宏）；CL74 加 2 个宏（13/21）。
- 数值已在 kernel 里用 `common.fmt_num` 预览：α 0.04–0.60；12、7、5、2；0.32、0.16、0.17；8。

**图表与措辞**：
- 第 3 节 decoder-only 段新增一句：C3-U4 在 13/21 个 seed 中保住单向链。
- 引言把 "whether decoded or replayed" 改为只修饰"低一秩失败"，因为 Gemma 3 在 N−1 处的潜空间读出 < 0.90。
- 第 4 节 SS-P 一句：图 2 的引用移到"四分之一写在张成外"之后，"4N 衰减"改为引附录 D.7。图 2 只画到 2N。
- G:114 换成 `\CLfortyReaderRRRMinBd`。

**篇幅**：
- 冻结检验图（fig2full，figure*）在正文时，图 5（长链）会浮到第 9 页、正文之后，等于超页。
- 因此把 fig2full 移回附录 C。第 4 节仍给出数值，并引用附录中的该图。
- 现在正文在第 8 页左栏结束，左栏余 3 行。右栏是两份声明与参考文献，声明不计页数，所以正文实际还有约一栏的空间。
- B75 把 fig_lc2_main、fig5、fig1 压矮之后，再试 fig2full 能否回到正文。条件是图 5 仍在第 8 页之内，且余量 ≥ 15 行。

## 4. Claude Code 第 23 轮任务（从 lead/round23 开 cc/round23；只用 CPU，defq，不加 `--gres`）

顺序：B74 → B75 → B76 → B77。

**B74：台账重新生成与界值词表**
1. 用 `build_claims.py` 重新生成 numbers.tex、claims.yaml、FACTS.md、predictions_all.json，然后跑 check.py。新增内容：
   - `derived_r22.py` 与 CL77；
   - CL74 的 `CLseventyfourAllCthreeCompose` 与 `CLseventyfourAllCthreeN`。
   核对新宏的印出值与 LEAD_ROUND23 第 3 节一致：
   - CLseventysevenAlphaLo/Hi 0.04/0.60；
   - MeasMatch 12，FlatMatch 7，FlatBelow 5，MeasNoRank 2，MeasNoneAllSeeds 12，MeasNtwoAnySeed 0；
   - MeasNtwoSeedMax 0.32，MeasNtwoMax 0.16，RealNtwoMax 0.17；
   - InvKNtwoAllSeeds 8；
   - 13/21。
2. **bound_audit**：把第 2 节第 4 条的词并入判定。
   - over、more than 只在宏为非整数时判定；
   - 对应的宏加上 round，例如 CLfiftysixCosMax、CLthirtyfiveLoReFTBartHigh、CLsixtySRRRDistMax 加 up。
   - 重新审查，违反数须为 0；若有一宏多用，仍按 Bd 规则报告。
3. **theory_sim 表**：表注里说明 (c) 面板的 measured 来自 Table~\ref{tab:amp-profile}。
4. 不改 sections。

**B75：图的修改**（所有新图都用 `figs/_style.py`：STIX，8 pt，Okabe–Ito；只提交 PDF）
1. **fig_lc2_main**：高度 ≤ 3.0 英寸。
   - 两栏面板压矮，去掉面板标题，改为面板内左下角的标签（"one-way, to 10N"、"alternating, to 4N"）；
   - 图例只保留一处；
   - 上栏的 S-RRR 虚线不能被基础算子的中位线盖住：先画基础算子，再画 S-RRR，或换成可区分的线型。
2. **fig_write**：拉开两栏之间的距离，使左栏的 "1" 与右栏的 "0" 不再挨着。
3. **fig5**（正文的 figure*，`make_fig5.py`）：
   - 改用 `_style.py` 的样式；
   - 全宽 6.75 英寸，高 ≤ 2.2 英寸；
   - 内容不变。
4. **fig1**（`make_fig1.py`）：
   - 同样改用 `_style.py` 的样式，全宽，高 ≤ 2.3 英寸；
   - 内容和文字都不变；
   - 示意部分的 "Mar / Apr / May" 等标签字号 ≥ 8 pt。
5. **fig2**（附录，`make_fig2.py`）：
   - 同样改用 `_style.py` 的样式，全宽，高 ≤ 2.0 英寸；
   - 这是为了让它有可能回到正文。
6. **报告**：
   - 每张图的尺寸（从 PDF 读）和 `pdffonts` 结果；
   - 正文所有图是否只用 Times 类字体。

**B76：编译与提交检查**
- 用 tectonic 编译，跑 `submission_check.py`。
- 报告：
  - 总页数；
  - 第 8 页 "(limits:" 所在栏与 yMax；
  - 正文每个浮动体（图 1–5、表 1–3）落在哪一页、哪一栏；
  - 有没有任何正文浮动体落在 "(limits:" 之后；
  - 未定义引用；
  - overfull 的变化。

**B77：第七轮内部审稿（R7）**
- **做法**同 R5/R6：三个冷启动子代理，只读 B76 编译出的 PDF；核对时可以读台账（claims.yaml、numbers.tex、predictions_all.json），不读计划、报告和 LEAD_ROUND*。子代理不得安装软件包，不得修改论文。
- **审稿子代理**：按 ICML 审稿表写。
  - 内容：摘要、优点、缺点、问题，评分 1–10 与把握度 1–5。
  - 另外回答：
    1. 三个论断是否都由正文的证据支撑（不读附录能否看懂）；
    2. "为什么恰好是 N−1" 一段是否如实标为事后的描述性结果，有没有说过头；
    3. 与等变表示、群同态、Koopman、顺序编辑等相关工作相比，新意是否清楚；
    4. decoder-only 的证据（表 3）是否足以支持正文的说法；
    5. 篇幅与匿名是否合规，两份声明是否齐全。
- **数学子代理**：核对第 4 节命题 1 的证明，以及附录 C 的命题 1–3 与附注 1。
- **论断审计子代理**：正文中每个带数字或论断的句子，按 SUPPORTED / SCOPE / STATUS / UNSUPPORTED 归类，并给出所依据的台账条目。
- **输出**：
  - 写入 `paper/REVIEW_R7.md`；
  - 审计表追加到 `paper/REVIEW_LOG.md`；
  - 报告里给出评分、主要意见（每条附原文）和审计统计。

**不变的约束**：sbatch/srun 与 `require_slurm()`，登录节点不跑任何 Python，同时最多两张卡（本轮不用 GPU），不删用户文件（`.git/objects/4e` 下的 0 字节 tmp_obj 仍等待用户决定），提交信息末尾带署名行。
