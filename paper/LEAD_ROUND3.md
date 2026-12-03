# 负责人第 3 轮写作（分支 `lead/round3`）

- **日期**：2026-12-02
- **基线**：`paper/composability` def4d05。本分支只多一个提交。
- **用途**：回应 v9 报告"需要你处理"的 4 项（标题、引言里的 steering、ReFT 引用；命题证明、相关工作、讨论与结论），并补上摘要。
- **改动已在本分支做好**，Claude Code 不需要再手动替换文件。
- **负责人已做的检查**：
  - 编译无错误，无未定义的引用或文献，共 36 页（原 29 页）。新写的节没有 overfull 盒子；原有的 9 个在 03、08、A、D、F 节。
  - 按 check.py 的规则 1、2、4 自查通过。check.py 本身需要 slurm，负责人这边跑不了。

## 1. 改了什么

| 文件 | 改动 |
| --- | --- |
| `sections/01_intro.tex` | 引言第 3 版：加入 steering（CL20）、目标函数而非参数化或容量（CL21）、长视野（CL22）、8 个 seed（CL24）、旋转（CL23，句内标明是描述性结果）、Gemma weekday（CL25） |
| `sections/02_related.tex` | 相关工作，6 段 |
| `sections/09_conclusion.tex` | 讨论与结论。节名改为 "Discussion and conclusion"，标签为 `sec:conclusion` |
| `sections/C_theory.tex` | 引理 1，命题 1–3 的完整证明；原命题 4 降为 Remark 1 |
| `main.tex` | 标题去掉 "Must"；摘要（只写已确认或已判定的结果，不写 decoder-only） |
| `refs.bib` | 更新 `wu2024reft`；新增 `gemmateam2024gemma2`、`geiger2024das`、`todd2024function`、`ilharco2023task`；`meng2023memit` 的作者写法改为 "Sen Sharma" |
| `refs_verification.md` | 记录以上条目的核实情况 |
| `sections/08_scope.tex` | 第 35 行 "Proposition~4" 改为 "Remark~1"；"Other limits" 里的 seed 一句改为反映 v9 的 8 个 seed（CL24） |
| `DECISIONS.md` | 第 3 轮写作的决定 |

## 2. Claude Code 要做的

### 2.1 核对（CPU 任务，用 srun）

1. `srun` 运行 `paper/check.py`，必须通过。
2. 用 `latexmk` 编译，确认三件事：
   - 无未定义的引用或文献；
   - 新写的节没有 overfull 盒子；
   - 页数约 36。
3. 逐句对照。发现冲突就停下来报告，不要自行改负责人的措辞。
   - **引言**：每个数字与 `numbers.tex` 一致，每个论断在第 5–8 节都有对应。重点核对三句：
     - "four models from other decoder-only families failed our tokenization or exact-repetition gates"（对应第 8 节的 Qwen2.5、OLMo-2、Phi-3.5、SmolLM2）；
     - "on month, not every operator below the predicted rank of 11 fails (RRR-9 …)"（对应第 8 节 G2 的下侧）；
     - "even when the horizon spans a full cycle"（对应第 5 节的 compass，以及 B4 中 BART weekday 的 U8）。
   - **结论**："with one exception that we report (LoReFT with the state target on T5Gemma month)" 要与第 5 节 CL21 段一致。
   - **相关工作**：Engels et al. 一句（"intervene once on a low-dimensional circular subspace"）。如能查到原文，核对其干预实验是否作用于低维子空间。

### 2.2 合并

核对通过后，把 `lead/round3` 合并进 `paper/composability`（应能快进），然后推送。

### 2.3 第二轮对抗式审稿

1. **审稿**：开一个新的子代理，它没有看过写作过程，只拿到编译好的 PDF 和第一轮的审稿要求（见 `REVIEW_LOG.md`）。让它独立打分，列出主要问题和次要问题。
2. **数学核对**：另开一个子代理，只给附录 C，逐行检查引理 1、命题 1–3 的证明，以及 Remark 1。
   - 负责人已做过数值核对：在随机理想编码上，命题 2 保留的平面与 e_k 排序在 704/704 个有间隔的情形中一致；命题 3(a) 的判据与暴力读出在 5972/5972 个情形中一致。
   - 证明的逻辑仍需独立检查。
3. **论断审计**：再开一个子代理，对摘要、引言、结论中每个带数字或带比较的句子，追到 `claims.yaml` 与预测表，标出任何超出证据的说法。
4. **记录**：三份结果按原格式写进 `REVIEW_LOG.md`（第二轮）。不要据此修改正文；由负责人逐条决定如何回应。之后再做复现审计、发布包与会议模板。

## 3. 暂不处理

- **篇幅**：引言约 1390 词，相关工作约 790 词，结论约 760 词。会议还没定，先不压缩。定了会议以后（例如正文 8 页），引言要压到约 900 词，优先删两处：
  - Scope 段的细节，移到第 8 节；
  - 各段里重复的数字。
- **原有的 overfull 盒子**：改会议模板时一并处理。

## 4. 追加修改（2026-12-03，回应 Claude Code 在合并前的核对）

Claude Code 在 2.1 节核对中报告了一处冲突：结论说状态目标或闭式拟合"只有一个例外"，但第 5、7、8 节还报告了其他情形。负责人在本分支上追加了一个提交：

1. **结论**：
   - "What this means" 段的第二点改为：能组合的编辑器都用了状态的编码（闭式构造或状态目标），这是必要的但不够。接着逐项列出 L-L month 的秩（探索性）、单步训练的收敛（探索性）、LoReFT 在 T5Gemma month（锁定前已移除）、binding 四种情形，各自指向对应的节。
   - Summary 段改为同样的必要方向，并注明"在理想编码上"。
2. **同类问题一并修正**：
   - 摘要：把"写状态的编辑器能组合"改成"能组合的编辑器写的是下一个状态"。
   - 引言：
     - RRR 一句限定为"两个主骨干上的每个单模板领域"，因为 L-L month 是反例；
     - 状态目标一句限定为"展开训练的仿射编辑器（C3-U4）"，因为 LoReFT 在 T5Gemma month 上是反例；
     - 贡献第 2 条把"先丢掉基频"放进"为理想编码证明"的范围。
   - 相关工作："先丢掉基频"加上"在理想编码上"。
3. **两处小问题**：
   - 删掉第 8 节末尾已过时的 `\TODO{lead: discussion …}`，讨论现在是第 9 节；
   - 相关工作第 2 行的注释改为指向 `refs_verification.md`。

Claude Code 要做的：重新对本分支最新的提交做 2.1 节的核对，重点看上面改过的句子。通过后照 2.2、2.3 节继续。

