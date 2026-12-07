# 第 18 轮：v14 结果并入（负责人，2026-12-07 晚）

- **基线**：`lead/round17`（74b8480）。
- **合并**：`cc/round17`（2e755b4，B53）与 `experiment/composability-mechanisms-v13`（5d1aca6，v14 结果）。
- **本轮分支**：`lead/round18`。

---

## 1. 核对（容器内，读已提交的结果文件独立重算）

- **锁定的完整性**：
  - aa66596 之后，`protocol.json` 与 `lock14.py` 都没有改动。
  - 锁定后的代码改动只有三处，都记了偏离：
    - `run14.gate_ok`：偏离 9；
    - `run14.b_unit`：偏离 10；
    - `analyze14.py`：新写，判定规则与 `protocol.json` 的门槛逐条一致。
- **六个锁定判定**（按锁定规则从结果文件重算）：

  | 检验 | 关键数值 | 判定 |
  | --- | --- | --- |
  | WL2-ws BART | 交替 0.825 / 0.65 / 0.80，没有 seed 三条路径都 ≥ 0.90 | mixed |
  | WL2-ws T5Gemma | 只有 s64 三条路径都 ≥ 0.90 | mixed |
  | AU BART hour | 交替 0.094 / 0.0375 / 0.05 | H-au-noalt |
  | AU T5Gemma month | 交替 0.0875 / 0.075 / 0.119 | H-au-noalt |
  | LC2(a) | 79 个单元中 29 个保持 | H-alt4N-fails |
  | LC2(b) S-RRR | 16 个单元 R_10N 全是 1.00 | H-exact-holds |

  - 计数 1 / 3 / 2 ✓。
  - 闸门重测 1.00 / 1.00 ✓。
- **描述性结果**，逐项一致：
  - AU-train：80 个不同的训练 world；AU 编辑器 0.04–0.12，BART 上原编辑器 0.26–0.46。
  - WL2-id：BART 0.89–0.98，T5Gemma 0.29–0.46；起点基算子的交替为 1.00 与 0.92。
  - LC2(a) 按族：S-RRR 7/8（第八个是 T5Gemma compass8，0.894）；基算子 3/8；状态监督 19/63，都在 BART 上。
  - LC2(b)：
    - 基算子在 8 个组合中的 4 个失败；
    - 表 1 的 C3-U4 10 个单元全部失败，最好的 0.881；
    - 首次失败时的中位距离 0.38–0.69 弦长；
    - S-RRR 到 10N 时的距离 ≤ 0.18 弦长；
    - 全部 42 个单元与已存记录逐 world 核对，0 处不符。
  - DRE：
    - 120 个单向单元的 D 全是 0。
    - D_re ≥ 0.5 标出 85 个失败单元中的 65 个；35 个组合单元中误标 2 个（T5Gemma WS-C1 weekday 的 plus，0.74）。
    - TFinv 的 12 个失败单元一个也没标出。
  - SM：
    - 上下文份额 T5Gemma 0.98–0.99，BART 0.62–0.92。
    - 两个骨干上读出全程都是金标准；而 BART 上三条 plus 链全部失败（R_2N = 0），筛查完全漏看。
- **报告里没写、负责人补上的**：
  - AU 的 6 个 seed 中有 3 个在 minus 路径上也失败（BART s62 0.00；T5Gemma s63 0.05、s64 0.74），plus 路径全部保持。
  - LC2(a) 中，基算子在 BART month 与 hour 上解码已失败（0.00、0.175），潜空间筛查却读 0.925：失败不在槽位读出的视野里。
- **报告中一处不准确**："链能走完的编辑器，D_re 都是 0"。实际是 35 个组合单元中 33 个为 0，另外 2 个是 0.74。
- **计数规则**：确认沿用至今的规则——有预期而判为 mixed 的计 against，mixed 另列。附录 A 与表 4 本来就这样写。

## 2. 正文（本分支）

- **摘要**：
  - 展开训练的编辑器 "mostly fail on alternating ones, even when trained on chains as long as the test"；
  - 槽位上的精确一步 "held on every one-way chain over ten cycles"（原为 "over four cycles in every case we ran"）。
- **引言**：
  - 加两处：交替链长度覆盖测试长度也无济于事（锁定）；N−1 闭式算子在单向链上保持到十个周期（锁定）。
  - 为腾出版面，引言删去 24 步双属性那一句（第 4 节仍有），D 段与潜空间筛查段的计数删去（第 6 节仍有）。
- **第 3 节**："the last five rounds"，并加上 unrolling。
- **第 4 节**：
  - "What composes" 段加 AU 一句（CL57）；原来指向第 6 节的那半句删去。
  - "Started from a state write" 段：
    - 加 WL2 一句（CL58）；
    - 计数改为 v12–v14 热启动的全部锁定判定：20 个中 10 个与预期相反，其中 8 个 mixed；
    - 距离一句改为指向 tab:ws-all；
    - C1 在 T5Gemma weekday 上的一句加 SM 的解释（CL62）。
- **第 6 节**：
  - D 段加 DRE 一句（CL61）；
  - "Using the two checks"：
    - 删去 "first between…" 与 "we ran alternating chains only to 2N…"；
    - 加 10N（CL60）与交替 4N（CL59）；
    - 筛查句删去 C1 的计数。
- **第 7 节**：seed 一句压缩，原文完整移到附录 D。
- **第 8 节**：
  - 精确一步 "on every one-way chain after ten cycles"；
  - 学到的状态写入 "even when trained on chains as long as the test"；
  - 第一条后果加 "on alternating paths more often"。
- **附录**：
  - A：v1–v14、G2-0 到 G14-0、第十四轮条目、计数。
  - B：v14 段，偏离 1、7、8–11 的要点。
  - D：tab:impl 加 AU 与 WL2 两行，Compute 加 v14 的 GPU，seed 说明。
  - G：新小节 "The fourteenth round in full"（app:v14），含 AU、WL2、LC2、DRE、SM、SIM-vs-DEC 各段；v14 表用 `\IfFileExists` 引入。
- **余量**：xelatex 12.4 行（tectonic 估计约 11 行）。
  - 第一稿超出第 8 页约 14 行，压缩后才有现在的余量。

## 3. 台账（本分支）

- 新增 `scripts/derived_v14.py`，已在 `build_claims.py` 中导入。
- `claim_map.yaml`：
  - rounds 加 v14（`composability_mechanisms_v13`）；
  - CL38 加第十四轮的计数宏；
  - meta 加 `CLmetaGpuVfourteen`；
  - 新论断 CL57–CL63：
    - CL57 AU：decided，引用 `v14/AU/bart/hour`、`v14/AU/t5/month`；
    - CL58 WL2：partial，反向引用两条 WL2-ws；
    - CL59 LC2(a)：decided，引用 `v14/LC2a`；
    - CL60 LC2(b)：decided，引用 `v14/LC2b/S-RRR`，并含闸门的三个数；
    - CL61 DRE、CL62 SM、CL63 SIM-vs-DEC：均为 descriptive。
- 负责人在容器内用 `derived_v14` 算出全部新宏，本地预览用的就是这些值。`check_local` 的第 1、2、4 条通过。

## 4. Claude Code 本轮任务（B54，只用 CPU，走 defq；从 lead/round18 开 cc/round18）

1. **`experiments/composability_mechanisms_v13/results/predictions.json`**：
   - 格式与 v13 的相同（`tests`、`gate`、`descriptive`、`counts`、`n_tests`）。
   - `tests` 的键必须是：`AU/bart/hour`、`AU/t5/month`、`WL2-ws/bart/month`、`WL2-ws/t5/month`、`LC2a`、`LC2b/S-RRR`。
   - 每条写明 `verdict`、`detail`、`expected`、`cls`（as expected / against expectation / no expectation）、`expected_source`（计划的行号），以及逐 seed 或逐单元的值。
   - `gate` 写 G14-0：原闸门与重测都记，注明偏离 9。
   - 数值只从结果文件读，不手抄。
2. **`experiments/composability_mechanisms_v13/run_ledger.json`**：照 v13 的做法，用 sacct 汇总 v14 的全部作业（含锁定前与取消的），写 `total_gpu_hours`。
3. **重新生成全部台账**，运行 check.py。第 3 条（confirmed / decided 的论断须有 decided 的支持预测）必须通过；CLmetaRounds 应为 14。
4. **`generated/tables/v14.tex`**：完整浮动体（`table` [H]，含 `\caption` 与 `\label{tab:v14}`），三块：
   - (a) 六个锁定判定：检验、总体、规则、判定、锁定时的预期、计数类别；
   - (b) AU 与 WL2 逐 seed：编辑器、骨干、seed、更新数、R_1、plus / minus / 交替 R_2N、D，AU 另加训练 world 上的交替 R_2N；
   - (c) LC2：(a) 按族的单元数与 R_4N ≥ 0.90 的个数；(b) 按族的单元数、R_10N ≥ 0.90 的个数、R_10N 的最小与最大值。
   - 图注用下面这段（英文照抄）：
     > The fourteenth round. (a) Locked verdicts, with the expectation the plan named at the lock and how each counted. (b) AU and WL2 editors per seed on confirm5; for AU also the alternating $\Rk{2N}$ on 160 (world, start) pairs of its training worlds. (c) Long chains: units that hold at $4N$ on alternating chains (LC2 a) and at $10N$ on one-way chains (LC2 b), by family; the base operator is RRR-16, RRR-32 on T5Gemma hour.
5. **tab:ws-all**：
   - 加入第十四轮的 WL2-ws 行，另加 WL2-id 行作对照，起点一列写 identity。
   - WL2 没有 CE 项，CE 那一列写 "monitored"。
   - 图注改为下面这段（英文照抄）：
     > All warm-started editors of the twelfth to fourteenth rounds and, for comparison, the fourteenth round's WL2 editors trained from the identity (WL2-id), one row per editor and seed. $\alpha$: the starting update is $\alpha$ times that of RRR-16. (a) Relative distance from the start on the plus and minus editors, share of the step-1 write in the slot's planes, $R_1$, one-way and alternating $\Rk{2N}$, and $D$. (b) Training loss per term, mean over the first and the last 50 updates; n.r.: not recorded (the twelfth round logged only the cross-entropy term); WL2 trains on $L_2$ alone and only monitors the cross-entropy.
6. **LC2 的生存曲线**（`generated/figs/lc2_survival.pdf`）：
   - 一张图两栏：
     - 左栏：单向 10N，S-RRR、基算子、表 1 的 C3-U4 三族；
     - 右栏：交替 4N，S-RRR、基算子、状态监督三族。
   - 横轴为步数除以 N，纵轴为 R_k；每个单元一条细线，同族同色，并画出每族的中位曲线。
   - 只用结果文件里的 `curves`。字号不小于 8 pt，配色对色盲友好。
   - 先报告图的样子，由负责人决定放不放、放在哪里。
7. **编译**：用 tectonic 编译，报告总页数、第 8 页 "(limits: Section 7)." 之后的余量（须 ≥ 8 行）、未定义引用。
8. **提交并推送 `cc/round18`**，不合并。
9. **R7 审稿**（在第 1–7 项完成、编译通过之后）：
   - 做法同 R6：
     - 一个新的审稿子代理，只读编译出的 PDF（用 .venv 的 pypdf 取文字）和 `paper/` 的源文件，不读任何 PLAN、LEAD、DECISIONS、REVIEW 文件；
     - 按 ICML 审稿表写 `REVIEW_R7.md`：总结、优点、主要与次要问题、问题清单、1–10 分、信心。
   - 另起两个子代理：
     - 核对附录 C 的数学；
     - 抽查正文中至少 200 个数，与 FACTS.md / numbers.tex 及其来源文件对照。
   - 子代理同样不得在登录节点上运行 Python，不得安装软件包。

## 5. 等作者决定

1. 标题、AI Disclosure 的措辞、审稿期间仓库是否设为私有。
2. `.git/objects/4e/` 下一个 0 字节的 `tmp_obj`：git 中断留下的空文件，无害，可随时删除。
