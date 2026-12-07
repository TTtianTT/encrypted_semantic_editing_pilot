# 第 15 轮：配额已满，B 线未提交（负责人，2026-12-07 晚）

- **基线**：`lead/round14`（38dd350）。`cc/round15` 只在集群本地开出，未推送，所以本轮没有可合并的分支。
- **本轮分支**：`lead/round15`（只改 sections 与负责人文档，不动 claim_map、scripts、generated）。
- **阻塞**：`/dataset1` 已顶到个人配额（64 KB 能写，256 KB 写不进）。B47–B50 的脚本与数值都在集群 scratchpad 的 `round15_wip/` 里，可能被清理。

---

## 1. 负责人的独立核对（容器内，读已提交的结果文件）

| 项目 | 报告 | 负责人重算 |
| --- | --- | --- |
| v1–v9 的锁定预测数 | 225 | predictions_all：7+20+35+19+30+17+21+28+48 = 225 ✓ |
| 两个比率 | 0.693、0.733 | confirmed 或 decided 156/225 = 0.693 ✓；165/225 = 0.733 ✓ |
| GPU 小时 | 两位小数 131.34 对 131.33 | 一位小数之和 131.4、合计 131.3；两位小数 131.34 对 131.33 ✓ |
| 表 12 的 239/240 | "一格" | **两格**：自然文本 S-RRR-16 在 BART 与 T5Gemma 上都是 239/240（st.json），都印成 1.00 [0.99, 1.00] |
| B50：v12 热启动 | 接受 72，其中不组合 60 | 72 个单位全部 D = 0，60 个 R_2N < 0.9 ✓ |
| B50：v13 热启动 | 接受 48，其中不组合 25 | 48 个单位全部 D = 0，25 个 R_2N < 0.9 ✓ |
| B50：平面的构造 | 读出用 Gram–Schmidt 后的平面 | `gram_planes` 按 k 递增对全部平面依次正交化 ✓。读出（vote model）、振幅、冻结平面用它；in-plane 份额（WL）用每个 world 干净码的张成，与正交化无关；第十轮秩分析的 ρ_k 用每个 world 的 DFT 分解，也不用它。 |

负责人在第十四轮的两处指示有误，Claude Code 的处理是对的：
- 表 12 那格不是 0 或 1，按惯例本就该用自助法区间；
- "第十轮网格"其实是第五轮的 L 格子（第十轮做了分析）。

## 2. 决定

- **D1 边界附近的比例（B47）**：凡是不恰为 0 或 1、两位小数却印成 0.00 或 1.00 的合并比例，值与自助法区间都印三位小数（三位仍印成 0.000 或 1.000 时用四位）。
  - 恰为 0 或 1 的仍用精确区间加 †。
  - 适用于全部生成的表：table1（含 table1_more）、v10_tables（instr、instr_more）、v11–v13 的表、appendix_tables。
  - 已知的格子：表 12 自然文本两格；tab:instr 中 TFinv BART 的 R_1 与 D；CV-best BART 的 R_1。
  - 正文宏不改格式，只列出清单（B51），由负责人改措辞。
- **D2 GPU 小时**：回到一位小数。负责人已在附录 D 的 Compute 段加 "(each value rounded separately)"。多给小数既显得精度虚高，也消不掉差额。
- **D3 tab:ws-all（B48）**：照现在的做法收录，加 α 列；图注由负责人给定（第 4 节 B48）。
- **D4 逐 seed 的范围（B49，改动）**：
  - tab:instr 已有 (seed, cell, path) 单位上的范围，比逐 seed 更细，不再加列。请确认凡是 seed 之间有差异的格子都印了范围。
  - 表 1 与 table1_more：不加列，只在 seed 之间有差异的格子里，把 "(n)" 改为 "(n; lo--hi)"，表头第二行改为 "value [95\% CI] ($n$; seed range)"。
  - 预计只有几格：表 1 中 C3-U4 minus 与 LoReFT 的 R_2（都在 BART 上），table1_more 中的 binding。
  - 宏照算好的进台账。
- **D5 B50 的两张表**：
  - 生成的文件只含 tabular，不含浮动体与图注；浮动体与图注已由负责人写在附录 G（`\IfFileExists` 包着）。
  - 文件名固定为 `generated/tables/d_accept.tex` 与 `generated/tables/plane_angles.tex`。
  - 新论断：CL55（D 作为接受规则，跨轮，描述性）、CL56（实测平面不正交，描述性）。宏名见第 4 节。
- **D6 平面的正文**：第 5 节先写定性的一句（理想码下正交、实测不正交、按 k 递增正交化）。数值只进附录表与附录 D；合并后若余量够，再在第 5 节补两个数。
- **D7 空间**：删什么由用户决定。负责人的建议写在给用户的回复里：
  - 首选：近期不用的 Hugging Face 基础模型（能重新下载，任何一个都超过 30 GB）。
  - 不动：本项目 v4 与 v9–v12 目录的编码缓存（v14 要用 confirm5 与各单元原来的确认集）、models/ckpts、其他在审项目。
  - 旧 worktree（约 146 GB）：论文台账只读主工作树的 `experiments/symmetry_composability_v1` 与 `composability_mechanisms_v1`–`v12`（都已进 git），不读这些 worktree；其中未进 git 的内容只能重跑得到，由用户判断。

## 3. 负责人本轮的改动（lead/round15）

- **第 5 节**：平面 "orthogonal for an ideal (circulant) code but not in general, and we orthonormalize the measured ones in order of k"。
- **附录 D**：
  - 平面段写明按 k 递增做 Gram–Schmidt（共享的方向计入较低的谐波），读出、振幅、冻结平面用它；in-plane 份额不受影响；
  - Compute 段加舍入说明。
- **附录 G**：
  - 新段 "The step-1 check across rounds"，以及 tab:d-accept 的浮动体与图注；
  - "Shape of the planes" 段末加一句，以及 tab:plane-angles 的浮动体与图注；
  - 两张表在 B50 的文件生成之前不出现，引用暂时未定义（与 tab:ws-all 相同）。
- **余量**：xelatex 下结论之后余 12.4 行（第十四轮 13.4；第 5 节多一行），tectonic 估计约 10 行。

## 4. B 线任务（Claude Code；只用 CPU、走 defq）

**第 0 步：保住 WIP**
- 空间一可写，立刻把 `round15_wip` 的改动提交到 `cc/round15` 并推送，再做别的。
- 然后 `git merge origin/lead/round15`。lead/round15 只改了 sections 与负责人文档，不应有冲突。

**B47 收尾（按 D1、D2）**
- 225 与两个比率照现在的改法。
- 按 D1 改全部表的生成脚本，报告改了哪些格子（表、行、列、旧值、新值）。
- GPU 宏回到 `{:.1f}`。

**B48 tab:ws-all**
- 加 α 列。
- longtable 的图注用下面这段（英文照抄）：
  > All warm-started editors of the twelfth and thirteenth rounds, one row per editor and seed. $\alpha$: the starting update is $\alpha$ times that of RRR-16. (a) Relative distance from the start on the plus and minus editors, share of the step-1 write in the slot's planes, $R_1$, one-way and alternating $\Rk{2N}$, and $D$. (b) Training loss per term, mean over the first and the last 50 updates; n.r.: not recorded (the twelfth round logged only the cross-entropy term).
- 若表中的列与这段描述不符，改图注里对应的词，并在报告中说明。

**B49 逐 seed 的范围（按 D4）**
- 报告哪些格子加了范围、各是多少。

**B50 两张表（按 D5）**
- `d_accept.tex`：
  - 列：轮次、编辑器组、单位数、接受数（D ≤ 0.2）、其中不组合数；最后一行合计。
  - 编辑器组要把"按构造就不组合"的闭式格子（秩不足、冻结平面）与训练出的编辑器分开。
  - 第五轮 plus 路径 = 157/92 的断言保留。
  - CL55 的宏：`CLfiftyfiveUnits`、`CLfiftyfiveAccepted`、`CLfiftyfiveFail`；各轮 `CLfiftyfiveAccepted{Five,Ten,Eleven,Twelve,Thirteen}` 与 `CLfiftyfiveFail{Five,Ten,Eleven,Twelve,Thirteen}`；训练出的编辑器合计 `CLfiftyfiveTrainedAccepted`、`CLfiftyfiveTrainedFail`。
- `plane_angles.tex`：
  - 列：骨干、领域、N、平面数、原始 DFT 平面之间主角余弦的最大值、出现在哪两个平面 (j, k)。
  - 两个主骨干的全部领域。
  - CL56 的宏：`CLfiftysixCosMax`（全局）、`CLfiftysixCosMaxBart`、`CLfiftysixCosMaxTfive`、`CLfiftysixCells`（骨干–领域组合数）。
- CL55、CL56 都是 descriptive；正文的 `\claim` 标签由负责人在合并后加。

**B51 正文宏的边界值清单（只报告，不改）**
- 列出印成 0.00 或 1.00（或 0.000、1.000）但值不恰为 0 或 1 的宏：宏名、真实值、用在哪些 sections 文件。

**最后**
- 重新生成全部台账与表，运行 check.py。
- 用 tectonic 编译，报告：总页数；第 8 页 "(limits: Section 7)." 之后的余量；未定义引用（应已没有）。
- 提交并推送 `cc/round15`，不合并。

## 5. 空间

- 只删用户在消息中写明批准的路径。删前 `du -sh` 记录大小，删后报告释放量，并做一次写入测试。
- 用户若批准，空间清出后删除 `.git/worktrees/-paper-worktree/gc.log`（git 自动维护失败留下的日志）。

## 6. v14

- 空间清出至少 30 GB 后，只做 PLAN_v14 第 3 节第 1 步的锁定前工作，交锁定前报告后停下。

## 7. 合并后负责人要做的正文修改（备忘）

- 第 6 节 D 段：加跨轮的一句（CL55）。若余量不够，同时压缩该段 "Most of these are closed-form..." 一句。
- 表 1 图注：说明 seed range。
- 附录 G 两段：加 `\claim{CL55}`、`\claim{CL56}` 与数值。
- 第 5 节：余量够时补实测余弦。
- 按 B51 的清单改措辞。

## 8. 等作者决定

1. **空间**：批准删除哪些路径（建议见回复）。
2. **标题**：已改为 "Decodable Is Not Composable: Which Edits of Encoder Representations Can Be Applied Again?"，请确认。
3. **AI Disclosure**：措辞须由作者确认，确认后删除占位。
4. **仓库**：审稿期间是否设为私有，是否准备匿名的补充材料。
5. **`.lead8-preview/`**：可随空间清理一并删除。
