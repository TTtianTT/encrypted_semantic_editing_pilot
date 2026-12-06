# 第 9 轮：回应第四轮对抗审稿（负责人，2026-12-06）

- **基线**：`cc/round8b` 8d6f64b（B25a–c 与 R4 的审稿记录）。`lead/round8` 已快进到这里。
- **本轮分支**：`lead/round9`。正文、台账与推导由负责人改，B 线（Claude Code）在其上接着做。
- **第四轮的结论**：审稿 6/10（置信度 4/5）。审稿人写明：M1、M2 与 M5（warm start 对照）解决、CONS 的读取器进正文，就考虑给 7。数学核对没有发现错误的主命题，问题在括注与衔接的叙述。论断审计 171 条：SUPPORTED 143，SCOPE 15，STATUS 2，UNSUPPORTED 11。
- **分工**：
  - 正文与理论附录的改动：负责人，已在本分支完成，见第 2 节；
  - 表格、台账、生成脚本：B 线 B26–B33，见第 3 节；
  - 新实验：v12，见 `PLAN_v12.md`；
  - 作者决定的事项：第 5 节。

---

## 1. 逐条决定

### 1.1 审稿主要意见

| 意见 | 决定 | 落在哪里 |
| --- | --- | --- |
| M1：D 被只用标签训练的编辑器绕过，摘要、引言、第 6 节却说它标出全部 decoder-trained 编辑器 | 接受。第 3 节定义 decoder-trained = 只用解码器目标训练（可以带不用状态的约束）。摘要与引言改为"标出所有只用解码器目标训练、且走出那一步的编辑器"，并各加一句：对着槽位探针训练的编辑器能通过检查却不组合。第 6 节的范围限定为第五轮，补上 PC 的例外（18 个格子中只标出 2 个，宏 `CLthirtynineFlagged/Cells`）。 | 正文；PC 格子在其他读出下的 D 交 v12 DXP |
| M2：minus 路径没有进入论断；"一个完整周期"的建议会漏掉这些失败 | 接受。建议改为"至少两个周期（2N 步），两条单向路径与交替"。表 1 标明路径，并加一行 C3-U4 的 minus 路径（描述性）。新发现：第五轮原来的 C3-U4 seed 在 BART month 的 minus 路径上为 1.00 / 0.48 / 0.92（`CLfourCThreeMinusBart*`），T5Gemma month 两个 seed 都是 1.00。第 4 节改写，第 7 节、结论限定在 plus 路径。全部状态监督编辑器的 minus 清点与潜空间筛查交 v12 MP。 | 正文；B26；v12 MP |
| M3：唯一学习出来的下游组件部分反驳"状态写入可组合"，却放在附录 | 接受。读取器的结果进第 4 节：RRR-16 至少 0.98；S-RRR 与 C3-U4 的解码链全对，读取器读 weekday 低至 0.30，读 month 低至 0.64（新宏 `CLfortyReaderOtherWdMin/MoMin`；原来只写了 BART 的 C3-U4，漏了 T5Gemma 的 S-RRR 0.61 与 C3-U4 0.66–0.83）。摘要、引言、结论都加"when decoded"。每个属性 2N 步、minus 与混合方向交 v12 CONS2（可选）。 | 正文；v12 CONS2 |
| M4：第十一轮的预登记比第 3 节说的弱 | 接受。第 3 节写明：PC 与 TFβ 的 dev 链在锁定前解码过，确认判定全部与 dev 相同，所以是复现；DR 在锁定后才定操作细节，改为探索性，不计入表 4。PC 的单元判定按"违背预期"计（预期由 PC-U4 的聚合预期推出）。 | 正文；B28 |
| M5：目标函数与优化路径混在一起 | 接受，跑 warm start（v12 WS）。正文先改成"从恒等映射开始训练"的说法，WS 的结论待 v12（`\vXII`）。 | v12 WS |
| M6：CP 区间把 seed 合并，当成独立 | 接受。CP 区间一律以不同 world 的个数为 n。 | B27 |
| M7：残留的内部标识、Python 布尔值、计划行号、"the lead"、"proposition 4"、claim 顺序、CL7 | 接受。claim_map 中我能改的已改（CL7、CL16、CL17、CL26、CL35、CL38、CL46、THEORY；"the lead's" → "the authors'"；CL15 移到 CL14 之后）。预测表的渲染交 B29。AI Disclosure 的占位等作者（第 5 节）。 | 台账；B29 |

### 1.2 审稿次要意见

| # | 决定 |
| --- | --- |
| 1 | 长视界一句拆开："3 of 21 admitted（探索性）"与"锁定检验，只在 BART weekday 上判定"。正文只留"longer horizons do not help"，细节在附录。 |
| 2 | 加 "for the admitted editors"。 |
| 3 | 写出能量去了哪里："the rest in the slot off the planes or in the context"。 |
| 4 | 第 6 节写明总体：一致率是第五轮的格子（锁定）；探针对比是第十轮的总体（描述性）；6,601 / 2,656 是第五、六轮状态监督格子的事后分析。 |
| 5 | 加读出的成功精度 0.89–0.96（`CLthirtyfourPrecLo/Hi`）。 |
| 6 | 写明是单个格子的最小值，区间是该格子 world 上的精确区间；B27 把 CL9 的 Wilson 改成 CP。 |
| 7 | 采样下干净编码的恢复率在 ds_<bb>.json 里有：T5Gemma month 为 0.992，24 步都不出错的概率为 0.83，RRR-16 采样链为 0.84–0.85。附录加一段（事后），表 12 的 DS 面板补上恢复率（B31）。 |
| 8 | 第 5 节加一句：只在槽位上拟合的映射施加到全部 token，在 hour 上失败。 |
| 9 | 核实：FA 沿用 v10 RK 的 confirm 集，hour 与 compass8 是第五轮的，T5Gemma month 是第七轮的。第 3 节、附录 A、附录 B、附录 D 都写明。 |
| 10 | 摘要改为 "along its state code, harmonic for the cyclic attributes"。 |
| 11 | 图 3（fig2b）与图 4（fig5b）都移出正文，正文引附录的 (b) 面板。 |
| 12 | 旋转编辑给出 n（新宏 `CLtwentythreeRotTzeroN/NatN`，B30 定义）；自然文本的值改印三位（0.996）。 |
| 13 | CL17 的英文改为：冻结特征在 BART-base 上成立、在 T5Gemma 上按原阈值失败。 |
| 14 | CL46 的英文改为：BART-base 没学会；T5Gemma 上 plus 组合，minus 落在 C3-U4 自身 seed 的范围内。性质改为探索性。 |
| 15 | "the lead's expectation" → "the authors' expectation"（claim_map 已改；表 4 标题已改）。 |
| 16 | 加三篇探针引导的反事实干预：AlterRep、反事实嵌入、amnesic probing。已检索核实（refs_verification.md 第 9 轮一节）。第 2 节一句，附录 H 一段。 |
| 17 | 表 12 的 CP 列改为挂在各条目上（B27）。 |

### 1.3 数学核对

全部接受，已改 `C_theory.tex`：

1. 冻结平面的 ε 不总是 2：N/gcd(k,N) 为奇数时是 2cos(π gcd(k,N)/(2N))。符号改名为 η_k，避免与 e_k、ε_± 冲突；ρ_k、φ_k 取 Frobenius 范数下最近的缩放旋转。
2. 命题 2 的极小点：range Δ = U ⊆ S，所以垂直于 S 的分量被原样带下去，只有 S⊥ → U 的泄漏是自由的；训练 world 的仿射子空间上泄漏不起作用，留出的 world 上需要最小范数或岭回归（A = 0）这类额外假设。(a) 写成 Δ|_S = P_U(Ω−I)|_S 并给出 Δ 的一般形式。
3. Remark 1 的误差 B_± 不可能来自命题 2 的极小点，只针对在真实编码上拟合的算子；写明误差在步前的精确状态上计算、一阶近似在 t‖B_±‖ ≪ 1 时成立；漂移对命题 3 的读出不可见，只能通过解码器对 S⊥ 的敏感性或泄漏到 S 才影响解码。界改为 ‖B_+‖ Σ a_k / sin(πk/N)。
4. 锐性：等振幅、等权重时 N ≤ 8 全部失败（N = 6、8 只是平局），N ≡ 0 (mod 4) 时下界取等。我用数值核对过 N = 3–16。
5. 隐含假设写出：循环的后继（含 N−1 → 0）、所有 world 共享相位原点、链从精确编码出发。
6. 其余：δ_k 的 k ≥ 1；Σ_{k∈K}；"exactly when" 在平局下的措辞；(b) 的引用；冻结集合的推广（复活在 lcm 处）；minus 方向的拟合丢同一个平面；均匀起点无关紧要；数值检查是对实现的检查而不是对模型的证据。

### 1.4 论断审计

| # | 决定 |
| --- | --- |
| (c)1 "Only the tenth round…" | 删除。核对 predictions_all.json：只有第一轮每条都有预期（第十轮 37 条中 9 条无预期）。表 4 标题改为这个事实。 |
| (c)2 D 的范围 | 同 M1。CV 在 C1 设定下，走出那一步的 (seed, 格子, 路径) 单元 D 全为 1.00（我在第十轮的 predictions.json 上核对过 48 个单元），所以"走出那一步"的限定对 CV 成立。 |
| (c)3 D_re 的状态 | 改为"locked test decided, against our expectation, that this version depends on the readout"；小标题改为 "Other readouts."；事后的比值观察移到附录 D 的新段。 |
| (c)4 RRR-16 在 T5Gemma 数词上失败 | 第 4 节补上（R_6 = 0.00，违背锁定预测），并写出只在槽位上拟合的算子在那里组合。 |
| (c)5 表 2 的标题与台账 | 标题改为"两个格子 = weekday 与 month，一个格子 = month"；表 2 的数值进台账（B30）。 |
| (c)6 PC 的状态标签 | 写明一步与展开的编辑器是锁定的，只用探针项的是描述性；H-label-instr 这个锁定的名字只记录链失败。 |
| (c)7 循环只对闭合约束成立 | 引言已改。 |
| (c)8 状态目标的例外 | 第 4 节："Trained from the identity, …"，列出 LoReFT、一步 C3、minus 路径、DR；结论改为只在 plus 路径上每个 seed 都组合。 |
| (c)9 协议的描述 | 去重从第三轮起；FA/RK 复用旧 world；DR 探索性；未锁定的数字补标签（零基线、PC 能量、CL34）。 |
| (c)10 秩/上下文与 CONS 的限定 | 加 "mostly"、"when decoded"；C1 在 CONS 中"by the time an attribute is edited again"。 |
| (c)11 第 7 节两个计数 | 文字保留（附录 D 列了两个模型、表 13 有 weekday 行），台账补齐（B30）。 |
| (c)12 阈值与区间类型 | 台账补阈值（B30）；CL9 改 CP（B27）。 |
| (c)13 其余 | "10 (objective, backbone, domain) cells"；N ≥ 9 引附录 C；三个被移除条件的理由按表 removed 已写明，台账补（B30）。 |

---

## 2. 本轮已完成的改动（`lead/round9`）

**正文**
- 摘要、引言、第 3–8 节按第 1 节逐条修改；新增 `\vXII{…}` 占位（`main.tex` 定义，蓝色），v12 之后替换，投稿时不得残留。
- 第 7 节压缩：自然文本、规模与未见模板合成一段；decoder-only、binding 各缩短。
- 第 5 节：FF-r 的细节与"what the account claims"压缩，图 3（fig2b）移出。
- 第 6 节：图 4（fig5b）移出，D_re 的事后观察移到附录。
- 版面：按 B26 的拆表在本地 xelatex 预览，结论结束后第 8 页还余约 20.5 行。tectonic 约少 4 行，v12 的文字约再占 5 行。**B32 之后 tectonic 下余量须 ≥ 12 行**，不够就报告，不要自行删正文。

**附录**
- C（理论）：第 1.3 节各项。
- A：PC 单元计为违背预期；DR 不计入表 4；RK/FA 复用旧 world；表 4 标题。
- B：去掉 "the lead"；PC/TFβ 的 dev 解码；DR 探索性；FA 的 world 来源。
- D：两张新表 `tab:table1-more`、`tab:instr-more`（由 B26 生成内容）；长视界、FA、CONS 读取器、minus 路径、采样、无读出的 D_re、再编码、binding 各段的修改。
- H：探针引导的反事实干预一段。

**台账与推导**
- `derived_v11.py`：
  - PC 单元判定计为违背预期：`v11_against` 8，`v11_none` 11；
  - `v11_pc_cells` 18，`v11_pc_flagged` 2；
  - `r9_readout_prec_lo/hi` 0.89 / 0.96；
  - CONS 读取器 `v11_cons_reader_other_wd_min/mo_min` 0.30 / 0.64；
  - minus 路径的分类 `v11_ds_c3_minus_between/failed` 3 / 2；
  - 采样 `v11_ds_sample_rrr_t5_lo/hi` 0.84 / 0.85，`v11_ds_clean_sample_t5` 0.992，`v11_ds_clean_sample_t5_chain` 0.83；
  - 第五轮原 seed 的 minus 路径 `r9_v5_c3_minus_*`（BART 0.48–1.00，3 个中 1 个低于 0.90；T5Gemma 1.00）。

  以上全部在 science kernel 中按 build_claims 的逻辑求值核对过；本地 833 个宏，与仓库现有的 813 个相比只有预期的改动。
- `claim_map.yaml`：上述新宏；CL4、CL7、CL16、CL17、CL26、CL35、CL38、CL46、THEORY 的文字；CL15 的顺序；CL23 的 RotNat 改印三位。
- `refs.bib`、`refs_verification.md`：三篇新文献。

---

## 3. B 线任务（Claude Code，只用 CPU，走 defq；推到 `cc/round9`，不合并）

**B26 拆表（版面的关键）**
- 表 1（`table1.py`）留 13 行，顺序：
  1. RRR-16 的 R_1；
  2. RRR-16 单向 plus R_2N；
  3. C1 的 R_1；
  4. C1 单向 plus R_2N；
  5. C1-U4 单向 plus R_2N；
  6. C3-U4 单向 plus R_2N；
  7. **新**：C3-U4 单向 minus R_2N，与第 6 行同样的 seed（BART C3U4v4_s42–44，T5Gemma C3U4n_s42–43，month，t = 24），状态写 "descriptive"；
  8. F{1} 单向 plus；
  9. F{1} 交替；
  10. 潜空间预测的一致率；
  11. 常向量的 R_1；
  12. 按读出选择向量的单向 plus R_2N；
  13. LoReFT 的 R_2。

  凡是单向的行，标签写 "one-way plus" 或 "one-way minus"。
- 第 7 行需要逐 world 的记录才能给区间：先找第五轮的 shard。没有的话，写合并值并注明 "seed range, no interval"，不要编区间。
- 其余 6 行（naive step-1、未见模板、自然文本两行、解码再重编码、binding 两行，R_100 放在 R_30 前）写进新文件 `generated/tables/table1_more.tex`，格式同表 1。
- 表 2（`v10_tables.py` 的 instr）留 C1、CV-best、LoReFT-C1、TFcyc、TFinv；CV（C1 设定）、full-rank、MLP、TFcycU、ORD-C1 写进 `generated/tables/instr_more.tex`。
- 两张新表的环境与标题已在 `sections/G_analyses.tex` 开头写好，只生成 `\input` 的内容。
- 我本地按这个拆法预览，第 8 页余约 20.5 行（xelatex）。

**B27 精确区间以 world 为单位**
- 所有 Clopper–Pearson 区间改用不同 world 的个数作 n：表 1、表 2 及两张新表、表 12 与各个宏。例如 0/480（3 个 seed × 160 world）改按 160 个 world 算。n 列仍写 world–seed 记录数。
- CL9 的 D 区间从 Wilson 改为 CP，以该格子的 world 为 n。
- 表 12 的 CP 列：区间挂到各条目上，或并入数值单元格；不再写通用的 "0: […], 1: […]"。
- 正文与表的标题已改为 "exact Clopper–Pearson interval over the distinct worlds"。如果哪个地方做不到，报告，不要改标题。

**B28 预期的计数**
- PC 的单元判定（`v11/PC/unit`）在表 4、表 5、`expectations.json` 与 CL38 的宏中都计为违背预期。正文已用 `CLthirtyeightElevenAgainst` = 8、`None` = 11，必须一致。
- DR 的两条（`DR/bart/month (optional)`、`DR/t5/month (optional)`）：
  - 留在表 5，结果一栏写 "exploratory (operational choices written after the lock)"；
  - 不计入表 4 与 CL38 的总数，表 4 的 v11 行与合计相应改变；
  - CL38 的宏若因此变化（Total、Decided、比率等），在报告中列出新旧值。
- K2（v6）：在表 5、表 7 中加注 "superseded: not replicated in v7 (K5/K7)"，计数不变。

**B29 预测表与 claim 表的渲染**
- `predictions_table.py`：
  - 判定写成文字，不出现 Python 的 True/False（例如 "v2 G2_0 True"）；
  - 去掉计划的行号（"v11 plan l. 108"），改写为轮次与单元名，例如 "eleventh-round plan, unit PC"；
  - 内部标识换成轮次或单元名：LEAD_ROUNDn、INTEGRATION_v10、DEVIATIONS n、AMENDMENT_0n、P9a 等；
  - "the lead" / "lead decision" 改为 "the authors" / "decided at the lock"。
- 重新生成之后，在 PDF 的文字（pdftotext 或 pypdf）中检索以下词，报告残留：lead、LEAD\_、DEVIATIONS、AMENDMENT、INTEGRATION、True、False、" l. "、proposition 4。

**B30 台账补齐**
1. 表 2 的数值进台账（CL24 / CL29，读 st3.json）：五个新 seed 的 C1 R_1 与 D；CV（C1 设定）合并的 R_1 与 D。
2. CL25：两个不能运行的模型都记下（Llama 1B 是 gated repository，Mistral 7B 超出磁盘配额）。
3. CL18：表 13 中 ladder 的 weekday 条目。
4. META 记阈值，各给来源（协议文件）：组合 0.90、失败 0.20、D 的 0.5 与 0.2、r\* 的 0.95。
5. CL5 / CL37：三个被移除条件的理由，照表 removed 写。
6. CL23：新宏 `CLtwentythreeRotTzeroN` 与 `CLtwentythreeRotNatN`，即第九轮旋转编辑每个格子的 world 数，从 shard 或 sim 文件读。正文已经在用这两个名字。

**B31 表 12 补两样**
- DS 面板：干净编码在三种解码策略下的恢复率，按 split 列出。数据在 `ds_<bb>.json` 的 `clean/<strategy>/<split>`。
- TFβ 面板：相对残差之外，并列绝对残差，回应 M5 中"相对残差对没学会的编辑器退化为 ≈ N"一点。

**B32 重新生成与检查**
- 依次运行：
  1. build_claims；
  2. claim_table；
  3. facts；
  4. predictions_table；
  5. v10_tables；
  6. table1；
  7. v11 的表；
  8. check.py。
- 用 tectonic 编译，报告：
  - 总页数；
  - 结论最后一行在第 8 页的位置，以及之后余多少行（标准见第 2 节）；
  - 未定义的引用；
  - `\vXII` 的个数；
  - B29 的检索结果。
- 本地 `paper/` 下不要留下预览目录。

**B33 附录图**
- 正文现在引用 `fig:fig2full` (b) 与 `fig:fig5full` (b)，标题我已改成不依赖正文的写法。
- 核对这两个面板单独看是否可读（字号、图例），必要时只调附录图。
- `figs/fig2b.pdf`、`figs/fig5b.pdf` 不再被引用。从构建中去掉，生成它们的脚本保留。

**A 线（v12）**：见 `PLAN_v12.md`。B 线与 v12 的锁定前工作可以并行；GPU 只给 v12 用。

---

## 4. 不做的事（写进局限或不写）

- 多 token 属性、第二个 decoder-only 家族：时间不够，局限里已有。
- 带流形项的标签目标（PC 加到最近干净编码的距离）、非线性探针：不跑。v12 DXP 给出 PC 在其他读出下的 D，已足以说明"检查会被探针目标绕过"。
- SAE 方向的 steering 基线：不跑。

---

## 5. 待作者决定

1. **AI Disclosure Statement 的定稿**（`09_statements.tex`，仍带 `\vXI`）。投稿前必须去掉占位。
2. **审稿期间仓库是否设为私有**，以及是否提交匿名的补充材料（PLAN、锁定记录、predictions_all）。审稿人 M7 指出锁定记录在审稿时无法核对。
3. **仓库根目录的 `.lead8-preview/`**：上次删除被安全检查拦下，需要作者手动删除。

---

## 6. 下一步

1. Claude Code 交回 B26–B33（`cc/round9`）与 v12 的锁定前报告。
2. 负责人核对后锁定 v12。
3. v12 结果写进正文，替换全部 `\vXII`。
4. 第五轮对抗审稿：做法同第四轮，另加一项"warm start 是否回答了目标与路径的问题"。

---

## 7. 对第九轮报告的答复（2026-12-06 晚）

### 7.1 B 线（cc/round9）：核对通过，已快进并入 lead/round9

- 正文文件没有改动，与约定一致。
- 生成的表：
  - 表 1 的 13 行与 table1_more 的 7 行与计划一致。LEAD 写的"6 行"是我数错了。
  - minus 一行：BART 0.80 [0.77, 0.83]，各 seed 为 1.00 / 0.48 / 0.92；T5Gemma 1.00。与我从 chains.csv 算的一致。
  - 表 2 的五个编辑器与 CP（按 world）区间无误。
- 宏的核对：
  - CL38：305 / 101 / 43 / 10 / 48，加起来对得上；第十一轮为 24 / 8 / 11。
  - B30：RotTzeroN = 160，RotNatN = 240；META 的阈值与出处；三个移除理由 0.592 / 0.750 / 0.000。
- 版面：
  - 我用 xelatex 编译合并后的版本：65 页，第 8 页余 20.5 行，本地检查（规则 1、2、4）通过。
  - tectonic 余 18.4 行，满足 ≥ 12。
- 附录 A、B 中残留的 AMENDMENT / ERRATUM：负责人改为普通措辞（"an amendment"、"three amendments: …"）。全文已无残留。
- 图 5(b) 的图例写 "CE family"，与正文的 "decoder-trained" 不一致。交 B34。
- 另：引言、第 4 节与结论中"plus 路径上每个 seed 都组合"的说法，与第 6 节自己的数字（第十轮网格中 13 个 D ≤ 0.2 的训练格子不组合）矛盾，也与下文 7.3 的清点矛盾。负责人已改为"在主要组合上"或"并非每条路径、每个领域、每个 seed"。

### 7.2 v12 锁定前的六个问题

1. **确认集**：选 (a) confirm5。
   - 表 1 中 RRR-16、C1、C3-U4 的行都在 confirm5 上，WS 的结果可以直接对照；
   - WS 的编辑器从未在 confirm5 上解码，训练数据与它不相交。
   - 复用写进 DEVIATIONS，论文第 3 节的复用清单在 v12 写入时加上 WS。
   - G12-0 照跑，作为流程检查。
2. **WS-C1U4 的准入**：改为与其他目标相同，dev 上 plus 与 minus 第 1 步 ≥ 0.90。
   - 理由：R_4 准入会恰好排除那些在四步之内离开状态写入的 seed，使判定偏向 H-ws-stay。
   - dev 的 R_4 在锁定后计算，只作描述。
3. **WS-C1U4 的 plus 与 minus 一起训练**：接受。这是 C1-U4 的原配方，可以与表 1 中从恒等映射训练的 C1-U4 直接对照。写进 DEVIATIONS 与附录。
4. **DXP 的路径**：与论文中"18 个格子只标出 2 个"用同一个定义。
   - 我核对过 v11 的 predictions.json：PC 每个 seed 记录中的 D，等于 plus 与 minus 两条路径 D 的平均（全部记录都如此）。
   - 所以：每个 seed 取两条单向路径的平均，每个格子再对 seed 取平均，≥ 0.5 记为标出。
   - 逐路径的值作描述。
5. **MP**：
   - 不在 dev 上模拟 minus 链。区分力已由条件本身保证。
   - 非循环领域与 wm 不进筛查：没有投票读出。照样进清点表。
   - **锁定检验的总体改定**（在任何预测算出之前）：唯一的状态监督 seed-格子，同时满足：
     - (i) 解码过单向 minus 链；
     - (ii) 解码后的单向 plus R_2N ≥ 0.90；
     - (iii) 该（骨干，领域）有一个在既往锁定检验中用过的投票读出。

     其他约定：
     - 同一编辑器的重复解码只计一次，取最早的锁定记录；
     - DR 不计；
     - 9B month C3U4 seed 50 不计，因为它的预测已被看到（DEVIATIONS 4）。
   - 理由：要问的是，筛查能不能抓住那些"plus 路径看上去没问题"的编辑器在 minus 路径上的失败。两条路径都失败的格子（训练不足的一步 C3 等）对这个问题没有信息量，放进来只会抬高"抓住"的比例。
   - 阈值与两个假设的定义不变。全部有读出的格子（不论 plus）也做一遍，只作描述。
   - 锁定前在补充报告里列出这个总体：每个 seed-格子的 plus 与 minus R_2N，以及不组合的个数（须 ≥ 4）。
   - 补解码的 15 个格子照计划做。Gemma decoder-only 的 3 个若 plus 组合且有读出，自动进入总体。
6. **CONS2**：运行。
   - 锁定前写代码、做冒烟测试，与其他单元一起锁定；
   - 运行条件不变：WS、MP、DXP 跑完后累计 ≤ 10 GPU 小时。

**WS 的预检**
- dev 模拟上没有一个目标指向 H-ws-stay，与我对 TFcyc、TFinv 的预期相反。
- 按规则 1 与规则 8，预期与假设都不改。结果若如此，就按"违背预期"报告。
- 论文会逐路径描述结果：单向保持而交替失败的情形，会写成"目标只保持它约束的那部分"，而不是笼统地写 mixed。

### 7.3 清点的初步读法（只用解码结果，没看任何潜空间预测）

我把清点表与各轮 chains.csv 中的 plus 结果对上，plus 组合而 minus 不组合的唯一编辑器有：
- BART month C3-U4：原 seed 43，另外 5 个 seed 中的 45、47、49；
- T5Gemma month C3-U4：47、48；
- 9B-9B month C3-U4：seed 50 为 0.58，seed 52 为 0.00，seed 51 为 1.00；
- BART hour C3-U4：plus 为 0.94 / 0.74 / 0.99，minus 为 0.18 / 0.00 / 0.01；
- LoReFT-C3U4：BART month 0.61–0.74；T5Gemma weekday seed 47 为 0.00。这两组的 plus 要由 MP 核对。

weekday（N = 7）上几乎都组合；失败集中在 month 与 hour（N = 12，2N = 24 步）。

另有两条与 WS 相关的旧结果：第三轮与第五、六轮的 C3 从 RRR 初始化（C3_rrrinit）出发，两条路径都组合。它们带状态目标，所以不能代替 WS，但 v12 写入时应在附录提一句。

### 7.4 B34（随 v12 一起交）

- 图 5(b)：图例 "CE family (66 cells)" 改为 "decoder-trained (66 cells)"，标注改为 "all 66 decoder-trained cells"。重新生成 fig5.pdf，其余不动。
