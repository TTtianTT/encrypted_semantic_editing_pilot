# 第 8 轮：v11 结果写入正文（负责人）

日期：2026-12-06。分支 `lead/round8`，基于 `lead/round7`（1fd8acb），已并入：

- `cc/round7b`（4596f3f，B14–B17，快进）；
- `experiment/composability-mechanisms-v10`（2ea25fd，v11 的锁定结果，合并提交 89d8214）。

## 1. 对 v11 报告的核对

### 1.1 重算结果

我用锁定结果文件独立重算了各单元的判定，没有用 analyze11 的判定字段。依据是 `results/predictions.json` 里每个 seed 的数值，以及 dr、dx_b、tfb_resid 三类文件。规则取自 `protocol.json` 的 predictions 与 operational。

| 单元 | 重算结果 | 与报告是否一致 |
| --- | --- | --- |
| PC | 18 个格子：12 个 H-label-instr，6 个 mixed；单元判定"不能"；63 个编辑器在 plus、minus、交替三条路径上的 R_2N 最大值都是 0 | 一致 |
| TFβ | 4/4 H-tradeoff；参与判定的 β 与报告相同 | 一致 |
| FA | 4 个 H-fit，T5Gemma month 为 mixed；单元判定 H-fit | 一致 |
| CONS | 8/8 | 一致 |
| DS | 唯一的违例是 T5Gemma month C3-U4 v9 s46 的 minus 路径：贪心 0.906，beam 4 为 0.887 | 一致 |
| DX | 33/33；其余格子 3、2、20 个（共 165 个） | 一致 |
| G11-0 | 4 个组合都通过 | 一致 |
| DR | BART 没学会；T5Gemma 非 H-dr-state | 一致 |
| 归类 | 24 / 7 / 12（class_counts） | 一致 |

dev 判定与 confirm 判定：PC 的 18 个格子与 TFβ 的 4 个检验逐个相同。两个聚合检验与单元判定由格子推出，在 dev 上同样为"0 个 state"，所以也相同。合计 25 个，与报告一致。

### 1.2 PC 单元判定的归类

报告把 PC 的单元判定归为"无预期"，这与 PLAN 的字面一致：我只对格子和聚合写了预期。但我写的预期是"PC-U4 在 β = 1 与 β = 10 时，3 个组合中至少 2 个为 H-label-state"，按单元规则，这意味着单元判定为"能"。

决定如下：

- 锁定的归类不改，仍是 24 / 7 / 12；
- 正文第 3 节与附录 A 写明：这个单元判定没有单独写预期，但我们的预期隐含了"能"；
- 在表 4 的编码里，单元判定照 analyze11 记为"无预期"。

### 1.3 新发现：v9 S 的 C3-U4 在 minus 路径上并非都组合

这是 DS 单元附带暴露的。v9 S 单元（seed 45–49，CL24）原先只跑了 plus 路径，例如 T5Gemma month s48 的 plus 为 0.981，与 DS 中贪心 plus 的 0.981 相同。

DS 第一次跑了 minus 路径。贪心 R_2N ≥ 0.90 的 seed 数（共 5 个）：

| 组合 | 组合成功的 seed 数 | 各 seed 的值 |
| --- | --- | --- |
| BART weekday | 5 | — |
| BART month | 2 | 0.775、0.931、0.894、0.912、0.481 |
| T5Gemma month | 3 | 1.00、0.906、0.188、0.075、0.938 |

v5 的 C3-U4 在两条路径上都是 1.00（T5Gemma s42、s43）。

处理如下：

- 第 4 节 "What composes" 中，"at least 0.98 per seed on five further seeds" 改为限定在 plus 路径，并补一句 minus 路径的 5 / 2 / 3（描述性，宏为 CL43）；
- CL4 与 CL24 的 nature 写明 plus 路径；
- DR 在 T5Gemma minus 路径上的波动（0.49–0.93），正落在这一范围内。

### 1.4 PC 的定性：不是"指令写入"

β = 10 时，PC1 与 PC-U4 的 D ≤ 0.02：读出与解码一致，所以按 D 的定义不是指令写入。但这些写入落在槽位平面内的能量至多占 0.30，链也不组合；PC-U4 的 R_4 ≥ 0.95，R_7 = 0。

正文因此不说 PC "写指令"，只说"不组合"，并写明上面这些事实。

摘要与结论的写法："adding the target state's label, read by a frozen probe, does not make chains compose either"。第 6 节把 PC 补作 D 的又一类误放：D 很小，但链在训练长度之外崩掉。第 6 节 "Using the two checks" 与结论第一条都加上"链要长于训练长度"。

### 1.5 D_re

按锁定规则，D_re 判为"依赖读出"，正文照写。两组格子的比值中位数并不重叠（0.50–0.73 对 1.19–3.62），这一点只作为事后观察写一句。

附录 A 的"设计缺陷"补入 v11 的四条：

- PC 的预期只写在聚合层面；
- DS 的不变性检验没有容差；
- D_re 的阈值没有在 dev 上校准；
- DR 的操作化定义写于锁定之后。

## 2. 本轮正文改动（全部 `\vXI` 已替换；09_statements 的 AI 声明除外，那里等作者定稿）

| 位置 | 改动 |
| --- | --- |
| 摘要 | PC 一句；CONS 并入"可组合的编辑器"一句；FA 的结论（"spend rank on the context"）；D 换读出仍然成立；"the expectations that failed" |
| 引言 | 第一段补 PC 与 CONS；第二段补 FA 的原因；第三段补 D 换读出；第四段补"预期落空的比例" |
| 第 3 节 | 协议一段：v11 的 24 / 7（3 个为 mixed）/ 12；PC 单元判定隐含的预期；可选单元 DR 另有 2 项违背预期 |
| 第 4 节 | TFβ 与 WL 两句；新段 "A label-only state target"（PC）；新段 "Two editors in alternation"（CONS）；"What composes" 补 minus 路径与总括句 |
| 第 5 节 | Rank 一段补 FA：锁定的 H-fit 4/5；FA-w 在 r = N − 1 时 5/5 组合（描述性）；T5Gemma month 为 mixed |
| 第 6 节 | D 段补 PC 的误放；新段 "The check does not depend on the readout"（DX）；"Using the two checks" 补训练长度 |
| 第 7 节 | Other limits 补 DS；decoder-only 两个跑不了的模型移到附录 D |
| 第 8 节 | 第一段补 PC 与 CONS；第一、二条后果按 PC 改写；末句改为"every expectation that failed" |
| 附录 A | 轮次改为 v1–v11，闸门到 G11-0；设计缺陷补 v11 四条；表 4 标题补一句 |
| 附录 B | 新增 v11 段 |
| 附录 D（G_analyses） | Number words 补 ORD × T5Gemma 的槽位拟合；新段：Fit and apply、Label-only state targets、Two editors 的下游读取器、DR；decoder-only 一段接收移来的说明 |
| 附录 G（D_implementation） | 第 11 轮四段实现说明；表 tab:impl 加 3 行、TF 行加 seed 53–55；Compute 一段加第 11 轮 |
| 篇幅 | 本地编译（宏用本地值预览），正文在第 8 页右栏结束，Impact Statement 从第 8 页右栏下部开始，约余 6 行。为此压缩了表 2、图 2 的标题与几句正文，图 3、图 4 缩到 0.95 栏宽 |

### 宏与台账

- 新增 claim CL39–CL46，CL38 加 6 个 v11 宏，META 加 `CLmetaGpuVeleven`；
- 派生量在新文件 `scripts/derived_v11.py`，build_claims.py 已 import；
- build_claims.py 的 LOCK 加 v11，ROUND_DIRS 加 composability_mechanisms_v10；
- claim_map 的 rounds 加 v11。

本地预览的宏值（Claude Code 重新生成后应一致）：

- CL38：v11 的 Tests 43、AsExpected 24、Against 7、AgainstMixed 3、None 12、Optional 2；
- CL39：Editors 63、RtwoNMax 0.00、PevalMin 1.00、UfourRfourMin 0.95、UfourRsevenMax 0.00、DTenMax 0.02、PConly 0.71–0.99；
- CL40：StateMin 1.00、COneThreeMax 0.00、COneTwo Bart 0.11–0.21、Tfive 0.88–1.00、Worlds 160、Reader RRR 0.98、C3 BART weekday 0.30–0.62；
- CL41：Combos 5、Hfit 4、AsMax 0.10、SsMin 1.00、WMin 1.00、T5 month 0.59/0.67、Sa hour 0.00、Sa T5 0.68–0.81、Ord 1.00/0.00；
- CL42：Tradeoff 4、ROneMin 0.97、RtwoMax 0.00、DMin 0.97、Unadmitted 0.55、Resid 0.02–0.21；
- CL43：Greedy 0.906、Beam 0.887、Worlds 3、N 160、COneBeamMax 0.006、Seeds 5、Minus 5/2/3；
- CL44：CE 33、Other 165、Probe 3、Equal 2、OtherMax 3、Re 20、ProbeAuroc 1.00、ReAuroc 0.97、比值 0.50–0.73 与 1.19–3.62；
- CL45：State 0.86–0.97、Instr 0.00、PC 0.30、TF 0.01；
- CL46：Seeds 3、BartAdmitted 0、BartUpdates 2,400、BartRtwoPlus 0.00、BartDevROne 0.16、TfiveAdmitted 3、TfivePlusMin 1.00、MinusOK 1、Minus 0.49–0.93、Yne 0.83/0.15；
- META：GpuVeleven 30.7。

CL38 的总数要等 v11 进了预测表才会变化。按第 3 节的编码，预计为：

- decided 101：as expected 43、against 9、no expectation 49；
- CLmetaRounds 11（需要 v11 的锁定记录）。

## 3. B 线任务（Claude Code，只用 CPU，走 defq）

**B18 v11 锁定记录**

- 在实验分支上新增 `experiments/composability_mechanisms_v10/protocol_lock.json`，格式同 v10：
  - `{"lock_commit": "8758530e3e63cb9c41551c8eca50d61f2175d0a9", "protocol_sha256": "47e193dfb02bb198d3aea47b1cbac70b886bbd4cdb7a6ee77aafe917cd3f260d"}`；
  - 我核对过 protocol.json 从锁定到 HEAD 没有变化。
- 然后并入 `lead/round8`。

**B19 预测表加入 v11（predictions_table.py 的 `v11_rows`）**

ID 方案（claim_map 按这些 ID 引用，check.py 的 resolve 会用到）：

| 检验 | 结果 | 预期 |
| --- | --- | --- |
| `G11_0 (post-lock gate)` | confirmed | prediction |
| `PC/<bb>/<dom>/<PC1\|PCU4>/b<0.1\|1\|10>`（18 行） | H-label-* → decided，按预期分三类；mixed → mixed | β = 0.1 的 6 个格子为 H-label-instr；BART weekday PC1 β = 10 为 H-label-state；其余为 none |
| `PC/PCU4/b1/2of3`、`PC/PCU4/b10/2of3` | decided，against expectation | ≥ 2 of 3 state |
| `PC/unit` | decided（cannot） | none（照 analyze11 的归类） |
| `TFB/<bb>/month/<TFcyc\|TFinv>` | decided，as expected | — |
| `FA/<bb>/<dom>`、`FA/unit` | decided，as expected；T5Gemma month 为 mixed | — |
| `CONS/<bb>/<RRR16\|SRRR\|C1\|C3U4>` | decided，as expected | — |
| `DS` | decided，against expectation | — |
| `DX/D_probe`、`DX/D_equal` | decided，as expected | — |
| `DX/D_re` | decided，against expectation | — |
| `DR/bart/month` | not evaluable（没学会） | H-dr-state |
| `DR/t5/month` | failed | H-dr-state |

- 预期的出处写锁定的 PLAN.md 的行号，格式同 "v10 plan l. 110"；STRICT 加 v11 的各条。
- 重新生成 table2.tex、predictions_all.tex/.json 与 expectations.json。
- 核对 v11 那一行：confirmed 1、as expected 24、against 4、no expectation 8、failed 1、mixed 7、not evaluable 1、demoted 0，共 46。

**B20 其余附录表加 v11**

- rounds.tex：锁定日期 2026-12-06；单元为 G11-0、PC、TFβ、FA、CONS、DS、DX、WL、DR(可选)；
- thresholds.tex：锁定规则用 locked_en.py 译成英文，原文是中文；
- hypotheses.tex：H-label-state/instr、H-tradeoff/H-tf-state、H-fit/H-apply、H-het-state/instr、H-ds-same、H-dx-robust、H-dr-state；
- timeline.tex：v11 的日期。

**B21 新表：v11 的全部格子（规则 6）**

- 新脚本 `scripts/v11_tables.py`，生成 `generated/tables/v11.tex`。
- 内容（longtable，单栏附录）：
  - PC 的 21 个（分支，组合，β），每格给 seed 范围的 R_1、R_2(+/−)、R_2N(+/−/alt)、R_4（U4）、D、P_eval 第 1 步，以及判定；
  - TFβ 的 4 × 5 网格：准入数、R_1、R_2、D、相对残差，以及判定；
  - FA 的 5 个组合 × 全部秩 × 5 个变体（plus/minus），加上 ORD 一行；
  - CONS 的 8 个（骨干，族）：R_het(2)、R_het(3)、R_het(24)、读取器第 24 步的两头；
  - DS：每个编辑器、每条路径的贪心、beam 4 与采样；
  - DX 三种读出；
  - WL 的各族；
  - DR 的 6 个 seed。
- 区间按规则 9：比例为 0 或 1 时给 Clopper–Pearson 区间，用 `fmt_ci`。
- 放在 G_analyses 的 Label-only state targets 一段之前，加小节 `\subsection{The eleventh round in full}\label{app:v11}`。
- 标题："Every cell of the eleventh round (locked results; descriptive columns marked)." 再在第 3 节或附录 A 的 "All predictions" 一段加一句指向它。

**B22 补充材料**

- supplement_anon.py 与 protocol_sha256.md 加入 v11 的文件，三套哈希，处理方式同 B17；
- lock_commit 是否删去，仍等作者决定。

**B23 重新生成与检查**

- 在 lead/round8 上运行 build_claims.py、claim_table.py、facts.py、check.py；
- 用 tectonic 编译，报告正文页数（按 ICML 模板：第 8 页上，正文最后一行的位置，以及 Impact Statement 从哪里开始）；
- 宏值与第 2 节列出的不一致时，逐个报告，不要改正文；
- FACTS.md 若需要加 v11 的条目，按惯例补上。

**B24 结果推到 `cc/round8`，不合并。**

## 4. A 线（可选，只用 CPU，描述性）

对 v9 S 的 C3-U4 minus 编辑器（seed 45–49，BART month 与 T5Gemma month），列出：

- 训练记录：更新次数、最终损失；
- 有准入的话，准入的度量；
- 若 ds_<bb>.json 存有逐步曲线，minus 链第一次低于 0.90 的步。

不解码，不跑 GPU。结果写进 `notes/V9S_MINUS.md`，供我判断第 4 节那句要不要加解释。没有现成记录就写"无"。

## 5. 待作者决定

1. 审稿期间仓库是否设为私有（影响 lock_commit，见 B22）；
2. AI Disclosure Statement 的措辞（09_statements.tex，当前仍是草稿，带 `\vXI`）；
3. 是否在 OSF 登记（可选）；
4. 互审人选。

## 6. 下一步

1. Claude Code 交回 B18–B24 后，我核对：
   - 表 4、表 5 中的 v11 行；
   - 宏值；
   - 页数。
   然后合并 cc/round8。
2. 交第四轮对抗性审稿：用合并后的 PDF，由新的、没看过稿件写作过程的审稿代理来审。
3. 第四轮之后：
   - 复现审计；
   - 匿名补充材料；
   - 匿名性检查。
