# 第 19 轮：回应两份外部审稿（负责人，2026-12-07 晚）

- **起点**：`lead/round18`（494df46）。
- **本轮**：只写计划与任务，不改正文。
- **实验计划**：`PLAN_v15.md`。

## 1. 两份审稿与现版本

**背景**：
- 审稿 A（2/5）与审稿 B（3/6，信心 4/5）都是 Weak Reject。
- 两份读的都是第九轮的预览版（11 轮、带占位符）；现版本是第 18 轮（14 轮）。

**现版本已经解决的**：
- 占位符：只剩 AI Disclosure 一处，等作者定稿；
- 标题与摘要的二分说法已改；
- 逐 seed 的范围已加。

**用新实验回答的**（v15，见 PLAN_v15）：

| 审稿意见 | 怎么回答 |
|---|---|
| C1 的失败是否只因改了全部 token（两份的第一优先） | SL：C1-slot、C1-ctx、C1-all |
| 正则或更多数据能否救 C1 | 更多数据：第六轮 M2 已有（B56）；正则：C1-all-norm、C1-all-noise |
| C3-U4 在 minus 与交替上不稳，没有正面方法 | SS：C3-U4-slot；另有 B57 诊断已有的失败 |
| decoder-only 只有一个模型、一个领域 | DO：新家族与 Gemma 3 12B，两领域 |

**只用 CPU 回答的**：
- seed 层的区间：B55；
- 理论在非理想编码下是否成立：B58；
- 图 1(b) 中 C3-U4 被 RRR-16 挡住：B59。

**改写轮处理的**：可读性、新意与意义、相关工作、预注册的措辞、理论的定位，见第 3 节。

## 2. Claude Code 本轮任务（从 lead/round19 开 cc/round19）

**顺序**：
1. B54；
2. B55–B59（只用 CPU，走 defq，不加 `--gres`）；
3. v15 锁定前（PLAN_v15 第 3 节）。满足那里的全部条件就自行锁定，并开始锁定后的运行；否则停下报告。

R7 审稿推迟到改写轮之后。

### B54：v14 进台账（不变）

- 照 LEAD_ROUND18 第 4 节第 1–8 项做，第 8 项的分支改为 cc/round19；第 9 项（R7）不做。
- 如果 cc/round18 上已有部分完成，把它并入 cc/round19 接着做，不要重做。
- 第 7 项的编译在 B55–B59 之后再做一次，报告两次的余量。

### B55：seed 层的区间

**范围**：
- 表 1 与表 2 的各行；
- v13 WS 与 v14 AU、WL2 的锁定单元。

**方法**：
- 按 seed 聚类的分层自助法：先在 seed 层有放回重抽，再在每个 seed 内按 world 重抽；2000 次，种子 3101，取 95% 分位区间。
- 某个量在每个 seed 上都恰为 0 或 1 时，改报不同 world 上的 CP 区间（规则 11），并注明"每个 seed 都是"。
- 某行只有逐 seed 的汇总值、没有逐 world 的记录时，只在 seed 层重抽，并标出。

**输出**：
- `generated/seed_ci.json`；
- `generated/tables/seed_ci.tex`：完整浮动体，`table` [H]，含 `\caption` 与 `\label{tab:seed-ci}`。
  - 每行列出：来源（表或轮次）、编辑器、骨干、领域、路径、seed 数、合并值、逐 seed 的值、按 world 聚类的区间、按 seed 聚类的区间。
  - 图注（英文照抄）：
    > Seed-level uncertainty of the trained-editor results. For each row: the pooled value over (seed, world) units, the value of each seed, the world-cluster interval used in the main text, and a two-level interval that resamples seeds and then worlds within each seed (2000 resamples). Where every seed is exactly 0 or 1 the interval is the exact Clopper--Pearson interval over the distinct worlds; $\dagger$: only per-seed values were recorded, so only seeds are resampled.

### B56：已有证据进台账

两组数据都来自 `experiments/composability_mechanisms_v5/results/predictions.json`，即第六轮。

**新建 `scripts/derived_r19.py`**：
- 在 `build_claims.py` 中注册，位置在 DERIVED_V14 之后，写法相同。
- 键如下：
  - `v6_m2_combos`、`v6_m2_r2_max`、`v6_m2_d_min`、`v6_m2_d_max`、`v6_m2_r1_bart_min`、`v6_m2_r1_bart_max`；
  - `v6_m5_sc_units`、`v6_m5_sc_oneway_min`、`v6_m5_sc_d_max`；
  - `v6_m5_sc_alt_{weekday,month,hour}_{min,max}`（来自 `M/exploratory/SC3U4`）。

**claim_map 加两条**，状态都是 descriptive：
- **CL64**（更多数据）：
  - 宏：`CLsixtyfourCombos`、`CLsixtyfourRtwoMax`、`CLsixtyfourDMin`、`CLsixtyfourDMax`、`CLsixtyfourROneBartLo`、`CLsixtyfourROneBartHi`；
  - 注明"v6 M2, locked, verdict neither (BART R1 < 0.90)"。
- **CL65**（只改槽位的 state target）：
  - 宏：`CLsixtyfiveUnits`、`CLsixtyfiveOneWayMin`、`CLsixtyfiveDMax`、`CLsixtyfiveAlt{Weekday,Month,Hour}{Lo,Hi}`；
  - 注明"v6 M5 (D side locked), alternating exploratory"。

**格式**：小数用 `{:.2f}`，计数用 `{:d}`。

**之后**：重新生成并运行 check.py，报告这些宏的值。

### B57：C3-U4 在 minus 路径上的诊断（描述性，只用 CPU）

**编辑器**：凡有逐 seed 解码 minus R_2N 记录的 C3-U4 类编辑器都算，包括：
- 表 1 第 6–7 行（第五轮 month：BART C3U4v4 s42–44，T5Gemma C3U4n s42–43）；
- v13 ALT 的 C3-U4 单元；
- v14 AU 与 LC2 的 C3-U4 单元。

先列出清单。

**测量**：对每个（编辑器，plus / minus），在 confirm5 缓存的干净编码上，从每个（world，状态）走一步：
- **逐谐波平面 k 的增益与角度误差**：
  - 平面为 `lib11.gram_planes`，取自训练集槽位编码；
  - 增益 g_k = |z_k(T c(x))| / |z_k(c(x±1))|；
  - 角度误差 = arg z_k(T c(x)) − arg z_k(c(x±1))，折到 (−π, π]；
  - 每个 k 报中位数与四分位距。
- **第 1 步的写入份额**：槽位平面内、槽位平面外、上下文（同 WL）。
- **潜空间链**：在编辑器下走 2N 步，用 vote 读出，记录：
  - 第一次读错的步数；
  - 第 1、N、2N 步时偏离张成空间的分量范数，以弦长为单位。
- **训练记录**：若有逐次更新的路径类型，按类型报告最后 100 次更新的 CE 与 L2 均值。

**分析**：
- 跨编辑器，算每个量（minus 一侧的值，以及 minus 与 plus 之差）与解码 minus R_2N 的 Spearman 相关。
- 全部量都列出，不挑选。
- 说明哪一个量最能分开组合与不组合的 minus 编辑器，并给出 n。

**输出**：
- `generated/minus_diag.json`；
- `generated/tables/minus_diag.tex`；
- `generated/figs/minus_diag.pdf`：至多四栏，字号不小于 8 pt，配色对色盲友好。

先报告，由负责人决定放不放进论文。

### B58：理论在非理想编码下的模拟（描述性，只用 CPU）

**脚本**：`scripts/theory_sim.py`，输出到 `generated/`。

**理想编码**：
- c_w(x) = μ + Σ_k a_k [cos(2πkx/N) u_k + sin(2πkx/N) v_k]；
- d = 64；N ∈ {7, 12}；k = 1, …, ⌊N/2⌋（N 为偶数时 k = N/2 只有一条线），所以 dim S = N−1；
- a_k = 1/k；
- 训练 world 96 个，测试 world 160 个；模拟种子 5 个。

**扰动**：每个因素单独变化，其余保持理想；最后另做一个"接近实测"的组合：
- (a) 平面不正交：两两余弦 c ∈ {0, 0.2, 0.45}（实测最大 0.45）；
- (b) 各 world 的相位 φ_{w,k} ~ N(0, σ_φ²)，σ_φ ∈ {0, 0.3, 1.0}；
- (c) 各 world 的幅度 a_k(1+ε)，ε ~ N(0, σ_a²)，σ_a ∈ {0, 0.1, 0.3}；
- (d) 各 world 的偏移 μ_w 落在 S 内，σ_μ ∈ {0, 0.1, 0.3}，以弦长为单位；
- (e) 同 (d)，但偏移落在 S 外；
- (f) 各 world 的平面朝向：每个平面的基向 S 外转一个随机角，σ_R ∈ {0, 0.1, 0.3}；
- (g) 编码噪声 σ_n ∈ {0, 0.05, 0.1}，以弦长为单位。

**算子**：
- 闭式仿射降秩回归，秩 r ∈ {N−3, …, N+3, 16}；
- 在训练 world 的 (c(x), c(x±1)) 对上拟合，作用于测试 world；
- 链长 2N，三条路径；
- 读出为测试 world 自己 N 个干净编码中最近的状态；
- R_2N 为整条链每一步都对的比例。

**报告**：
- 每个因素水平下的最小组合秩 r*（两条单向链的 R_2N 都 ≥ 0.90），以及 r = N−1 时的 R_2N；
- 与理论的对照：
  - (a)–(c) 下，秩 N−1 的精确映射仍然存在（这是负责人的推断，由模拟检验）；
  - (d)–(g) 使精确性失效的程度如何。

**输出**：`generated/theory_sim.json`、`generated/tables/theory_sim.tex`、`generated/figs/theory_sim.pdf`。

### B59：图 1(b)

- **问题**：在 `figs/make_fig1.py` 中，RRR-16 与 C3-U4 都在 1.00，C3-U4 被挡住。
- **改法**：
  - RRR-16 画成较粗、较浅的线，放在下层；
  - C3-U4 用虚线加空心标记，放在上层；
  - 曲线末端直接标名，并注明两者重合；
  - 不改数据。
- **要求**：字号按最终宽度不小于 8 pt，配色对色盲友好。
- **交付**：重新生成 `figs/fig1.pdf`，并报告 PNG 预览。

### v15

照 PLAN_v15 第 2–5 节。

## 3. 负责人的改写轮（v15 结果之后）

1. **主线**：正文按三个论断重组，各配一张主图。
   - 三个论断在 v15 结果出来后定稿。
   - 附录压到投稿需要的范围，完整台账作为补充材料。
2. **预注册的措辞**：
   - 改成"在解码前用 git tag 锁定"，不再用"preregistered"，因为没有外部登记；
   - 保留与预期相反的计数。
3. **干净目标**：写明干净的目标编码只在训练时需要；测试时的链不解码中间状态。
4. **第 5 节放低调子**：
   - N−1 首先是 N 个一般位置点的仿射张成的维数；
   - 谐波平面是对它的一种解读，并与 B58 的模拟对照。
5. **相关工作**（每一篇都先做引文核对）：
   - 等变与同态表示学习、群作用；
   - Koopman 算子；
   - 顺序模型编辑与激活转向；
   - 关系的线性解码；
   - 模型之间的潜变量与 KV cache 通信。
6. **定稿项**：图 1、SL / SS 图、DO 段，以及 Impact Statement。
7. **之后做 R7**：新的审稿子代理只读 PDF 与源文件。

## 4. 时间表

| 时间 | 事项 |
|---|---|
| 12 月 7–9 日 | B54–B59；v15 锁定前与锁定 |
| 12 月 9–14 日 | v15 运行与报告 |
| 12 月 14–16 日 | 负责人并入 v15 |
| 12 月 16 日–1 月 4 日 | 改写轮 |
| 1 月 5–8 日 | R7 与修改 |
| 1 月 14 日 AoE | 摘要截止 |
| 1 月 22 日 AoE | 全文截止 |

## 5. 作者的决定（2026-12-07 21:09）

1. **标题**：由负责人选定，改为 *Decodable Is Not Composable: When Can Latent Edits Be Chained?*。
2. **AI Disclosure**：已定稿，占位符已去掉。
3. **仓库**：审稿期间保持公开；论文与补充材料不放链接，代码用 `supplement_anon.py` 生成的匿名副本。
4. `.git/objects/4e/` 下 0 字节的 `tmp_obj`：可随时删除，仍待批准。
