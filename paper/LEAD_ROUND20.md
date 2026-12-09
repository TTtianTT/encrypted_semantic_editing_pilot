# 第 20 轮：并入 v15 与 B55–B59（负责人，2026-12-09）

- **起点**：`lead/round19`（d2e1bb0）。
- **合并**：
  - `cc/round19`（e7961df，快进）；
  - `experiment/composability-mechanisms-v14`（d8e432f）。
- **本轮分支**：`lead/round20`。

## 1. 核对（负责人在 kernel 里从结果文件重算）

**v15 的判定**：
- SL、SS 的 12 个判定由 `sl_*.json`、`ss_*.json` 按 PLAN_v15 的规则逐 seed 重算，全部与 `predictions.json` 一致；
- 计数为 11 / 1 / 4，mixed 0。

**DO**：
- `predictions.json` 的各子检验与 REPORT 一致；
- Gemma 3 12B 的 DO5（两个领域）、weekday 的 DO2 交替一半、month 的 DO1a 都是第九轮的预检规则在锁定前去掉的，`do_sim_gemma3_12b_summary.json` 中的 `keep: false` 可查；
- Gemma 3 month 的 DO3：s_6 = 307.8 < s_1 = 330.3。

**报告里需要更正的一处**：报告说"DO5 被放弃，但 weekday 实际得到 0.875"。
- 0.875 是三个 seed 的中位数（0.481、0.875、1.000）；
- 按阈值 0.95，6 个 seed-领域中只有 1 个组合；
- Mistral 的 DO5 也不是每个 seed 都组合：weekday s70 为 0.76，6 个中 5 个组合。

**B55–B59**：
- B57：最佳区分量是潜空间链的 R_2N，AUC 0.89；
- B58：理想编码下 r* 落在测过的最低秩；平面余弦 0.45 时 r* = N−1；
- B55：24 个非边界行里 16 行的 seed 区间至少宽一倍，中位比 3.8。

## 2. 负责人的决定

1. **Mistral 的提示缺陷**：
   - v15 的 Mistral 判定照锁定计入，附录注明"提示缺少该模型的控制 token"；
   - v16 用正确的提示重做（DO-M），以它为论文的主结果。
2. **Qwen3**：v16 用非思考模式重过门禁（DO-Q），以求第三个家族。
3. **T5Gemma 上只改槽位的交替失败**：v16 用 SS-P（写入投影到张成里）检验"写在张成外"这一解释，预期组合。
4. **B57 的偏离**（各编辑器用其已解码记录所在的 split）：接受，已在附录写明。
5. **B58 最后一行的标签**：原标签 "close to measured" 不准，改为 "all factors at moderate levels"（B63）。论文已注明这一行未按实测校准。
6. **LC2(a) 的逐步曲线**：要算（B61）。
7. **图 1(a) 的字号**：改到 ≥ 8 pt（B62）。
8. **0.625 印成 0.62**：保持四舍六入五成双，全台账一致。

## 3. 负责人本轮改的正文与台账

**台账**：
- 新增 `scripts/derived_v15.py`，在 `build_claims.py` 中注册；
- claim_map：
  - rounds 加 v15；
  - CL38 加第十五轮计数；
  - meta 加 `CLmetaGpuVfifteen`；
  - 新 claim CL66–CL72。

**正文**：
- **摘要**：指令写入在写入位置与三个 decoder-only 模型上都成立；只改槽位时在一个骨干上保住交替链。
- **引言**：上述两点，以及证据范围的说法。
- **第 3 节**：区间那句改为说明按 seed 的区间（B55）；复用 world 的单元加上写入位置。
- **第 4 节**：
  - 新段 "Writing at the slot does not change this"（SL、对照、第六轮 M2）；
  - "What composes" 加 SS 一句；
  - 压缩了 "Longer horizons"、"A label-only state target"、"Two editors in alternation"、"Started from a state write" 四段，细节见附录。
- **第 5 节**：B58 一句。
- **第 6 节**：B57 一句。
- **第 7 节**：decoder-only 段重写为三个模型。

**附录**：
- A：v1–v15，v15 条目与计数；
- B：v15 的偏离；
- D：新编辑器的行、decoder-only 的层、GPU；
- G：
  - "The fifteenth round in full"（`app:v15`，表 `generated/tables/v15.tex` 由 B60 生成）；
  - seed 区间（`app:seed-ci`）、minus 诊断（`app:minus-diag`，含图）、理论模拟（`app:theory-sim`）。

**参考文献**：Gemma 3、Mistral Small 3、Qwen3，均已核对。

**本地编译**（xelatex，v15 的宏用本地预览值）：
- 97 页，未定义引用 0；
- 第 8 页 "(limits: Section 7)." 之后余 17.8 行，tectonic 约 16.4 行；
- 第 8 页左栏有被拉伸的空白，所以实际余量更多。

## 4. Claude Code 本轮任务（从 lead/round20 开 cc/round20）

**顺序**：B60 → B61–B64（只用 CPU，走 defq，不加 `--gres`）→ v16 锁定前（PLAN_v16 第 3 节）。满足自锁条件就锁定并运行，否则停下报告。

### B60：v15 进台账（同 B54 的做法）

1. **`experiments/composability_mechanisms_v14/results/predictions.json`**：确认它能被 `predictions_table.py` 逐项读出，ID 为 `v15/SL/bart/weekday` 等。
   - 不能读出时，写 `ledger15.py`，产出台账格式（同 `ledger14.py`）；
   - 原文件不改。
   - claim_map 里 CL66–CL68 引用的 ID 必须都能在 `predictions_all.json` 中找到。
2. **DO 的子检验**：被预检去掉的条件按第九轮的写法记为去掉（removed before the lock），保留预检的预测值与解码值。
3. **`run_ledger.json`**：v15 的 GPU 小时用 sacct 统计，口径同 v14（含取消的作业）。
   - 统计后把 `CLmetaGpuVfifteen` 改为引用它；
   - `CLmetaGpuTotal` 也要计入 v15。
4. **表格**：生成 expectations、hypotheses、thresholds、rounds、timeline、table2 的 v15 部分，以及附录表 `generated/tables/v15.tex`。
   - v15.tex 为完整浮动体，带 `\label{tab:v15}`；
   - 内容为：(a) 锁定判定与预期、归类；(b) SL、SS 逐 seed 的值；(c) DO 各子检验。
   - 图注参照 v14.tex 的写法。
5. **重新生成**：claims.yaml、numbers.tex、FACTS.md、REPRODUCE.md，然后运行 check.py（规则 3 检查 CL66–CL68）。
6. **编译**（tectonic）：报告总页数、第 8 页余量、未定义引用。

### B61：LC2(a) 的逐步曲线（只用 CPU）

- 从已有 shards 算 LC2(a) 每个单元交替链 1 到 4N 步的 R_k，重画 `generated/figs/lc2_survival.pdf` 的右栏；
- 左栏不变；
- 曲线按家族着色（同左栏），对色盲友好，字号 ≥ 8 pt。

### B62：图 1(a)

- `figs/make_fig1.py` 的 (a) 栏所有文字按最终宽度 ≥ 8 pt；
- 不改 (b) 栏与数据。

### B63：用实测编码校准 B58（只用 CPU）

1. **测量**：在缓存的训练 world 干净槽位编码上，按（骨干，领域）逐格测量，口径与 `theory_sim.py` 的因素一一对应。格子为 BART-base 与 T5Gemma 的 weekday、month、hour、compass8，以及 decoder-only 已有缓存的格子。测量项：
   - (a) 平面两两余弦；
   - (b) 各平面相位在 world 间的圆标准差；
   - (c) 各平面幅度在 world 间的变异系数；
   - (d) world 均值在 S 内的偏移，以弦长为单位，取中位数与 90 分位；
   - (e) world 均值在 S 外的偏移，口径同 (d)；
   - (f) world 平面与全局平面的主角；
   - (g) 谐波拟合后的残差，以弦长为单位。
2. **重跑模拟**：把模拟最后一行换成每个格子的实测水平，重跑 `theory_sim.py`。
3. **对照**：把模拟给出的 r* 和 N−1、N−2 处的 R_2N，与真实 S-RRR 的结果逐格比较。
4. **输出**：`generated/code_stats.json`、`generated/tables/code_stats.tex`，以及更新后的 theory_sim 表和图。
5. **标签**：把旧的 "close to measured" 行改名为 "all factors at moderate levels"。

### B64：小修

- `generated/tables/seed_ci.tex` 改成 `longtable`，或拆成两张表，使它能跨页且不出现溢出警告；
- 内容不变。

### v16

照 PLAN_v16。

## 5. 时间表

| 时间 | 事项 |
|---|---|
| 12 月 9–11 日 | B60–B64；v16 锁定前与锁定 |
| 12 月 11–13 日 | v16 运行与报告 |
| 12 月 10–20 日 | 负责人的改写轮（第一部分）：三个论断各配一张主图；正文压缩；附录精简到投稿所需 |
| 12 月 20 日–1 月 3 日 | 并入 v16，改写第二部分，相关工作，Impact Statement |
| 1 月 4–8 日 | R7 内部审稿与修改 |
| 1 月 14 日 AoE | 摘要截止 |
| 1 月 22 日 AoE | 全文截止 |
