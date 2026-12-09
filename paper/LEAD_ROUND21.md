# 第 21 轮：并入 v16 与 B60–B64（负责人，2026-12-10）

- **起点**：`lead/round20`（23bb4c8）。
- **合并**：
  - `cc/round20`（4e1e88a）；
  - `experiment/composability-mechanisms-v15`（41c5240）。
- **本轮分支**：`lead/round21`。

## 1. 核对（负责人在 kernel 里从结果文件重算）

**SS-P**：8 个判定由 `ssp_*.json` 逐 seed 重算，与 `predictions.json` 一致。
- T5Gemma weekday 交替为 1.000 / 0.569 / 0.850：只有 1 个 seed ≥ 0.90，没有 seed ≤ 0.50，所以判为 mixed，计为 against。

**DO-M、DO-Q**：各子检验由 cells 按第九轮阈值重算，与报告一致。另外两点：
- **Mistral weekday 的 DO2 交替一半**：被预检去掉，解码值 0.8875。条件要求 ≥ F∅ 交替 − 0.10 = 0.90，所以它若留着会以小差距失败。v15 也是这样（0.8875）。这一点附录已写明。
- **秩 N−2 的 S-RRR**：七个 decoder-only 组合中最大为 0.1375（第九轮 Gemma 2 weekday）。

**计数**：10 项符合预期，2 项与预期不符（其中 1 项 mixed）。

**B63**：校准模拟的 r* 在 14 个格子中只有 4 个等于真实值，8 个偏低，Gemma 3 的 2 个在 N−1 处也失败。张成内偏移：Gemma 3 为 0.26、0.44 弦长，其余格子都 ≤ 0.071。

## 2. 负责人的决定

1. **DO-M month 不复现**：如实写为与预期相反。
   - 正文写明：在七个按模型自身格式运行的组合中，五个复现全部锁定检验；两处失败都是更细的预测（Gemma 3 month 的谱次序、Mistral month 的冻结特征）；秩阈值、指令写入、读出一致在七个组合里都成立。
   - v15 的 Mistral 结果留在附录，作为"缺控制 token 的提示"下的结果。
2. **v15 预检去掉的条件数**：从四改为五，附录 A 已改。
3. **`code_stats.tex`**：放进附录的理论模拟一节。
4. **B63 的措辞**：
   - 正文第 5 节改为诚实的说法：按实测偏离校准的模拟只在 4/14 个组合复现阈值，多数偏低，所以这些偏离解释不了阈值；
   - 附录给出一种未经检验的解读：解码器需要每个平面都复现，而模拟用的最近状态读出能容忍最弱的平面。
   - 这个解读交给 B66 检验。
5. **"≤ 最大值 / ≥ 最小值"这类界**：两位小数的四舍五入可能把界说反（例如 0.075 印成 0.07 再写"≤ 0.07"）。
   - 本轮新加的这类宏改为三位小数；
   - 已有宏交给 B67 全面检查。
6. **实验到此为止**：v16 之后不再加锁定实验，除非 B66 的结果要求补做。下一步是改写正文。

## 3. 负责人本轮改的正文与台账

**台账**：
- 新增 `scripts/derived_v16.py`，在 `build_claims.py` 中注册；
- claim_map：
  - rounds 加 v16；
  - CL38 加第十六轮计数；
  - meta 加 `CLmetaGpuVsixteen`；
  - 新 claim CL73（SS-P）、CL74（DO-M、DO-Q 以及七个 decoder-only 组合）、CL75（B63）；
  - 9 个界值宏改为三位小数。

**正文**：
- **摘要、引言**：四个 decoder-only 模型；投影后在 2N 上四格中三格保住交替链，4N 上不行。
- **第 4 节**：加 SS-P 一句。
- **第 5 节**：改为上面第 2 节第 4 条的说法。
- **第 7 节**：decoder-only 段改为四个模型、七个组合。

**附录**：
- A：v1–v16，v16 条目与计数，v15 的"五个条件"；
- B：v16 的偏离；
- D：SS-P 一行，DO-M、DO-Q 的层与 seed，GPU；
- G：
  - LC2 存活图（`fig:lc2`）；
  - "The sixteenth round in full"（`app:v16`，表 `generated/tables/v16.tex` 由 B65 生成）；
  - 理论模拟一节加入校准结果与 `code_stats` 表。

**本地编译**（xelatex，v16 的宏用本地预览值）：
- 103 页，未定义引用 0；
- 第 8 页 "(limits: Section 7)." 之后余 11.4 行，tectonic 约 10 行。

## 4. Claude Code 本轮任务（从 lead/round21 开 cc/round21；只用 CPU）

**顺序**：B65 → B66 → B67 → B68。全部走 defq，不加 `--gres`。不运行任何 GPU 作业。

### B65：v16 进台账（同 B60 的做法）

1. **predictions**：
   - 让 `predictions_all.json` 能读到 claim_map 中 CL73、CL74 引用的 v16 检验 ID（`v16/SS-P-oneway/bart/weekday`、`v16/SS-P-alt/t5/weekday`、`v16/DO-M/mistral_small/month` 等）；
   - 预检去掉的 DO 条件按第九轮的写法记为去掉，并保留解码值。
2. **GPU**：
   - `run_ledger.json` 统计 v16 的 GPU 小时，口径同 v14、v15；
   - 改由 `CLmetaGpuVsixteen` 引用它；
   - `CLmetaGpuTotal` 计入 v16。
3. **表格**：
   - 生成 expectations、hypotheses、thresholds、rounds、timeline、table2 的 v16 部分；
   - 附录表 `generated/tables/v16.tex`：完整浮动体，带 `\label{tab:v16}`，需要时再拆出 `tab:v16-do`。内容为：(a) 锁定判定与归类；(b) SS-P 逐 seed 的单向、交替 R_2N 与 R_4N，以及同 seed 的 v15 SS；(c) DO-M、DO-Q 各子检验（含被去掉条件的解码值），以及 DO-M 与 v15 Mistral 的逐项对照。
4. **重新生成并检查**：重新生成 claims.yaml、numbers.tex、FACTS.md、REPRODUCE.md；跑 check.py；用 tectonic 编译。

### B66：在潜空间重放真实的 S-RRR，检验"阈值来自解码器"这一解读

1. **格子**：凡有缓存干净槽位编码、且已解码过 S-RRR 秩扫描的格子都做：
   - BART-base、T5Gemma 的 weekday、month、hour、compass8；
   - decoder-only 中缓存了第 ℓ 层潜表示的组合。
   - 没有缓存的格子不补算，列出跳过的格子。
2. **拟合**：S-RRR 的秩取 N−3 到 N+1，用与解码运行相同的训练 world 和正则。
3. **重放**：在确认 world 的干净编码上做 2N 步的 plus、minus、交替链，每一步用两种读出：
   - (i) 该 world 自己 N 个干净编码中最近的状态；
   - (ii) 论文的 vote 读出。
4. **报告**：
   - 每个格子、每个秩的潜空间 R_2N（两种读出）与解码 R_2N 的对照；
   - 重点是 N−2 处：潜空间组合而解码失败的格子数。
5. **输出**：`generated/latent_replay.json`、`generated/tables/latent_replay.tex`（完整浮动体，带 `\label{tab:latent-replay}`）。
6. **判断标准**：若 N−2 处潜空间普遍组合、解码失败，就支持"解码器需要每个平面"；若潜空间也失败，就否定它。两种结果都如实报告。

### B67：界值宏的审查

1. 找出正文与附录中，所有紧跟在下列符号或词语之后的数值宏：≤、≥、<、>、`\le`、`\ge`、at most、at least、under、below、above、no more than、as few as。
2. 对每个宏，用 derived 的精确值检查格式化后的值会不会把界说反：
   - 上界（≤、at most 等）要求格式化值 ≥ 精确值；
   - 下界（≥、at least 等）要求格式化值 ≤ 精确值。
3. 把违反的宏改为三位小数（只改 claim_map 的 fmt，不改正文）。
4. 报告改了哪些宏，以及每个的精确值与新旧印出值。

### B68：投稿检查脚本

写 `paper/scripts/submission_check.py`，用 sbatch 在 defq 上运行，检查以下几项，并输出 `generated/submission_check.md`：
1. **正文页数**：
   - 正文必须在第 8 页结束："(limits: Section 7)." 所在的页 ≤ 8；
   - 报告第 8 页的剩余行数。
2. **匿名**：PDF 全文与 `\input` 的所有 tex 中，不得出现以下字样（不区分大小写）：
   - 作者姓名、`TTtianTT`、`github.com`、`zailong`、`Nanyang`、`NTU`；
   - 本机路径（`/dataset1`、`/home/`）。
3. **字体与大小**：用 pypdf 列出 PDF 字体，确认全部嵌入；报告文件大小。
4. **必需的声明**：Impact Statement 与 AI Disclosure Statement 都在；报告它们所在的页，以及在参考文献之前还是之后。
5. **补充材料**：用 `supplement_anon.py` 生成匿名补充材料包，报告包内文件数与大小；包内同样做第 2 项的匿名检查。
