# 第 32 轮：核对第 29–31 轮，定稿前的文字修正（负责人，2026-12-14）

- **起点**：`lead/round28`（70e0a2e）。
- **合并**：`cc/round31`（f19ffca，含第 29–31 轮全部提交），用 `--no-ff` 合并。
- **本轮分支**：`lead/round32`。
- **本轮不做新实验**：用户已说明第 31 轮之后不再扩展实验。本轮只做核对、文字修正和打包前的检查。

## 1. 核对（在 Claude Science 内核中从原始记录独立重算）

所有数字都从 `experiments/round31/results/`、`experiments/round30/results/` 的解码文本重建，用的是我自己写的打分函数：
- COPY：`ended` 且空白归一后等于渲染句；
- 查表：去空白后整串等于该场景码本的字母（码本按 `cb29/{world_id}` 的规则重建）；
- PREV/NEXT：第一个日名。

没有调用 a31/b31/r31_audit 的分析代码。

**实验 A（锁定）**
- 场景文件 conf31 的 SHA-256 与 protocol.json 一致。每条链的状态序列都是从起点出发的 plus 路径。
- G 集合：Qwen3 为 130（干净槽位 14 步全对的有 162），Gemma 2 为 123。
- L/W：Qwen3 的 C3-U4 为 75/16/8 对 0/0/0；Gemma 2 为 10/18/32 对 0/5/0。S-RRR-6 的 L 为 0（Gemma 2 上 W = 2）。
- D 值：Qwen3 为 0.196，Gemma 2 为 0.109。
- 区间：按 21 个物品做聚类 bootstrap（5,000 次），我得到 [0.163, 0.230] 和 [0.079, 0.141]，与报告一致。
- 重复解码：在 21 个场景的子集上逐条比对。
  - Qwen3 有 21/5,880 条查表记录不同（单个编辑器、单种方式最多 10/588 = 1.7%），子集的 L/W 都没有变化。
  - Gemma 2 有 14/5,880 条不同，种子 85（单独解码与批量解码）和种子 86（批量解码）的子集 L/W 变了。
  - 所以按锁定的噪声规则：Qwen3 为证实，Gemma 2 只能陈述存在性。判定正确。
- 第 2 圈错误中属于码表内错码的比例：82%（Qwen3）和 100%（Gemma 2）。
- 来源日占比 94% 与 40%：是四个编辑器、全部场景和步合并计算的，与 diag31.json 一致。

**实验 B（受控复测）**
- J14：第 5 层 C3 为 0/2/0，C3-U4 为 168/111/25；第 10 层 C3 为 168/168/168，C3-U4 为 159/143/168。
- DiD = 0.667，按场景 bootstrap 的区间为 [0.625, 0.708]。三个种子的 DiD 都为正（1.05、0.80、0.15）。DEVIATIONS 6 的规则成立。

**事后部分（第 30 轮记录）**
- both-new 的 G：Qwen3 为 110，L = 72/13/3；Gemma 2 为 135，L = 18/23/37（W 最多 2）。S-RRR-6 的 L 最多为 1。
- 正文的区间 [0.62, 0.71]：DiD 下界 0.625 按 round-half-even 取 0.62（偏保守）。CHANGES_v3 中手写的 0.63 不影响论文。

**台账**：204 条判定中，106 条符合预期，23 条相反，75 条没有预期，与正文和表 3 一致。Gemma 2 的实验 A 被保守地记为"相反"。

## 2. 发现的问题与修正（我的范围，已改）

1. **"kept every one-way copy chain we ran correct" 按字面不成立**（摘要、引言、结论都有）。
   - conf31 的 Qwen3 上，S-RRR-6 的复述在 4/168 个场景里 14 步没有全对（tuba、jukebox、tambourine 三个物品，错在固定的几天；干净槽位在 168 个场景里全对）。
   - 第 30 轮 both-new 的 Gemma 2 上为 161/168：Gemma 2 用逗号改写了 7 个块，干净槽位在这些块上也错。
   - 按 R_2N ≥ 0.90 的定义，它在每个单向检验中仍然"组合"。所以三处统一改为 "composed in every one-way test we ran"。
2. **"two passes over identical inputs" 有歧义**：两圈之间提示、码本和目标日相同，但编辑后的向量不同。摘要和引言改为 "two passes through the same day"。
3. **第 4 节**："raised $J_{2N}$ by … -0.07" 改为 "changed $J_{2N}$ by +0.60 … and by −0.07"（数学负号）。附录 D.15 的 −0.07 也改为数学负号。
4. **表 47 的表注**："P1-B (pre-registered)" 改为 "(locked)"。`scripts/v19_tables.py` 与 `generated/tables/v19.tex` 都改了。全文不再出现 pre-registered。
5. **附录 A 补上 v18 与 v20 两条**：
   - 原因：D.15 写"实验 B 的通过规则在锁定后写下（Appendix A）"，正文第 2 节也指向附录 A 中的修正案，但附录 A 的清单只写到 v16。
   - v18：两个修正案（第 10 层查表门槛失败后改到第 5 层；C 单元改用第 7 轮的世界）。
   - v20：实验 B 是在已看过数据上的受控复测，通过规则在锁定后、产出前写下；另有一项解盲后加的描述性统计。
6. **AI Disclosure**："Claude Code (Anthropic)" 改为 "Claude (Anthropic), used through Claude Code and the Claude app"。
   - 原因：计划、决策和大部分论文文字出自 Claude app 中的负责人，不只是 Claude Code。
   - 这是作者声明，用户如要保留原句可以改回。

**构建**：本地 xelatex 共 132 页，未定义引用为 0，第 8 页右栏余量 2.08 行，与 v3 在同一环境下的 2.08 行相同（tectonic 下 v3 为 0.0 行）。改动对正文长度是中性的。bound_audit 本地复本：0 个违例。

## 3. 投稿准备情况

**已满足**
- 8 页正文（tectonic 下余量为 0，之后任何正文改动都必须先在集群上用 tectonic 复核）。
- Impact Statement 与 AI Disclosure 在第 9 页、参考文献之前。
- 匿名检查只命中参考文献作者 Tian, Y.（Coconut），不是作者本人。
- 匿名补充材料：635 个文件中 0 处命中。它只含代码与协议文件；结果记录中 b31 的 `editor` 字段带有集群绝对路径，但这些记录不在补充材料里。
- 字体全部嵌入，文件 1.01 MiB。

**建议作者在投稿前通读正文**：声明写的是"主要靠构造而非逐行阅读来验证"。这句话是诚实的，但人类作者仍应完整读一遍第 1–8 页。

**仍需用户决定**
- 是否把 `lead/round32` 合并进 `main`（`main` 仍停在 e1ec57b）。
- tmp_obj 的处理。
- AI Disclosure 的措辞。

## 4. 给 Claude Code 的任务（第 32 轮，只做 CPU 检查与打包，不跑实验）

1. 从 `lead/round32` 开出 `cc/round32`，用 sbatch 在 defq 上（不加 `--gres`）完成以下工作：
   - 重新生成表格与数字（确认 `generated/tables/v19.tex` 与脚本生成的完全一致）；
   - 用 tectonic 重新构建；
   - 跑 check.py、bound_audit.py、submission_check.py、reproduce_md.py；
   - 跑 `supplement_anon.py --write` 到临时目录，并做匿名检查。
2. 汇报以下结果：
   - 页数；
   - 第 8 页余量（tectonic），必须 ≥ 0 行；
   - 未定义引用数；
   - check.py 与 bound_audit 的结果；
   - 匿名命中；
   - 补充材料的大小。
   - 如果余量为负或检查失败，只报告，不改 `sections/*.tex` 或 `main.tex`。
3. 核对 "composed in every one-way test we ran"：
   - 从台账与结果文件列出所有轮次中 S-RRR-(N−1)（只拟合槽位，秩 N−1）在单向解码链上的每个单元，给出 R_2N 以及 4N、10N（如有），确认全部 ≥ 0.90；
   - 列出逐世界没有全对的单元及世界数；
   - 只报告，不改正文。
4. 产出放在 `experiments/round32/`：`paper_v3_1.pdf`、构建日志、`submission_check_v3_1.md`、`CHANGES_v3_1.md`（列出本轮负责人的 6 项修改）。不覆盖 v3。
