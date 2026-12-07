# 第 16 轮：B47–B51 合并，v14 锁定的决定（负责人，2026-12-07 晚）

- **基线**：`lead/round15`（138a14b）快进到 `cc/round15`（e9de446）。
- **本轮分支**：`lead/round16`。
- **v14**：锁定前报告在 `experiment/composability-mechanisms-v13`（7c3b67f）。负责人的决定写在 `PLAN_v14.md` 第 5 节。

---

## 1. 核对（容器内，读已提交的文件独立重算）

- **B47**：改动的格子与 diff 一致。
  - 自然文本两格 239/240；CV-best BART 的 R_1；TFcyc T5Gemma 的 R_1 与 D；TFinv BART 的 R_1 与 D；FullC1 T5Gemma 的 R_2；v11 中 TFinv β=1。
  - GPU 宏回到一位小数；225 与两个比率不变。
- **B48**：α 列已加，图注逐字照用。
- **B49**：表 1 中 C3-U4 minus BART 为 0.48–1.00，LoReFT R_2 BART 为 0.00–0.12；table1_more 中 binding 的 R_30 为 0.08–1.00，R_100 为 0.00–0.06。
  - LoReFT 的最大 seed 值恰为 0.125（20/160），`{:.2f}` 取偶印成 0.12。可以接受，不改。
- **B50（CL55）**：五个来源逐一重算，全部一致。

  | 来源 | 单元 | 接受 | 其中不组合 |
  | --- | --- | --- | --- |
  | 第五轮 | 396 | 314 | 186 |
  | 第十轮 | 184 | 69 | 56 |
  | 第十一轮 | 108 | 86 | 86 |
  | 第十二轮 | 72 | 72 | 60 |
  | 第十三轮 | 48 | 48 | 25 |

  - 第五轮各组：C1 族 66/0/0，C3 族 82/82/29，RRR/FF 128/124/90，冻结平面 120/108/67。
  - 第十轮：CV 72/49/49，CV-best 24/0/0，TF 56/0/0，ORD 24/12/1，闭式 ORD 8/8/6。
  - 只算训练出的编辑器：552/349/250 ✓。
- **B50（CL56）**：要用集群上的编码缓存，负责人无法重算。
  - 结果文件内部一致：全局最大 0.448，BART 0.328，正交化后 2.5e-16。
  - 脚本记录了 lib5 的哈希，并断言重算的平面与存档相同。
- **B51**：13 个宏，正文用到 4 个。
  - `CLseventeenSRRRBartVal`、`CLseventeenSRRRTfiveVal`（07_scope；239/240 印成 1.00）：claim_map 中格式改为 `{:.3f}`，待重新生成（B52）。
  - `CLthirteenLayerOneHi`：注意力权重 0.9999，在 "0.89–1.00" 这个范围里印成 1.00，不改。
  - `CLeoneCtlPHi`：增益 1.0036，不是比例，"close to one" 的说法成立，不改。
- **负责人另查出两处 "≤ 0.00"，真值恰为 0**，已改为 "="：
  - 第 4 节 `CLfiftyoneNoStateRMax`；
  - 附录 G `CLfortysevenHalfMax`。
- **v14 锁定前报告**：预检与准入的数值（`precheck14_*.json`）与报告一致。
  - AU 交替：BART 0.06 / 0.09 / 0.06，T5Gemma 0.16 / 0.03 / 0.06；
  - WL2-ws 交替：BART 0.88 / 0.75 / 0.94，T5Gemma 0.84 / 0.69 / 0.94。

## 2. 正文（本分支）

- **第 5 节**：平面 "measured, cosines up to \CLfiftysixCosMax"（CL56）。
- **第 6 节**：D 段加一句——五轮中，训练出的编辑器通过检查的 349 个单位里有 250 个不组合（CL55）。
- **附录 G**：
  - CL55 段写出各轮数字，以及规则排除了什么、放过了什么；表注补上 ordinal 链用 R_6；
  - CL56 句写出数字。
- **表 2 改版（决定 D8）**：见第 3 节。
- **余量**（xelatex，结论之后）：
  - cc/round15 原样为 15.4 行；Claude Code 测的 tectonic 是 14.0，所以 tectonic ≈ xelatex − 1.4。
  - 本分支旧版表 2 下为 13.4 行；换成紧凑表 2 的原型为 22.5 行。

## 3. 表 2 改版（D8）

- **问题**：现在的表 2（tab:instr）是 `\scriptsize` 的 table*，再整体缩放，正文中实际字号约 6 pt，看不清。
  - 只删列、缩短编辑器名而不改结构，原型能放大到约 8 pt，但要多花 7 行。
- **决定**：正文的表 2 改为单栏紧凑表。
  - 列：editor | R_1 | R_2 | D；每格是 "BART / T5Gemma" 两个值，不带区间。
  - 五个编辑器的单向 R_2N 全是 0，删去这一列，在图注中说明。
  - 带区间、范围、n、格子数与 seed 数的完整版移到附录：五个编辑器放在 tab:instr-more 的前面，标签不变。
  - 原型：`\small` 字号清楚，余量多出约 9 行，为 v14 的结果留出位置。
- **过渡**：正文与附录都用 `\IfFileExists` 包着。
  - B52 生成 `instr_compact.tex` 与 `instr_full.tex` 之后，自动换成新版；之前仍是旧版。
  - 下一轮负责人删掉旧版的分支，Claude Code 再删掉不用的 `instr.tex` 与 `instr_more.tex`。

## 4. Claude Code 本轮任务

### 第 0 步：仓库维护（须用户批准）

- 用户若批准，删除 `.git/gc.log` 和 `.git/objects/pack/tmp_pack_ag6KBu`，再运行 `git worktree prune`（清掉两个已删 worktree 的记录）。
- 然后手动运行一次 `git gc`：
  - 成功就报告 `.git` 的大小；
  - 若再报配额错误，只报告 `df -h`、`df -i` 与当时正在写的作业，停下，不删任何东西。
- 与用户批准无关：报告 `df -i /dataset1`。配额也可能是按文件数（inode）算的。

### v14：锁定并运行（PLAN_v14 第 5 节）

1. `lock14.py`：
   - 写入全部预测、阈值、"负责人的预期"与预检的预判（第 5 节第 2 条）、新增的两项描述性测量（第 4 条）、seed 登记、数据与源码哈希；
   - 声明锁定前没有解码任何确认集链（dev 第 1 步与冒烟测试除外）。
   - 锁定提交只含锁定文件与日志；建 tag `v14-lock` 并推送。
2. 闸门 G14-0，然后按第 5 节第 5 条的顺序运行。7 小时时若未完成，先报告。
3. 中文 `REPORT.md`：
   - 每个锁定检验的判定与数值，按预期计 as expected / against / none；
   - 描述性结果；
   - AU-train 与 SIM-vs-DEC 的对照；
   - GPU 用时与偏离。

### B52（只用 CPU，走 defq；从 lead/round16 开 cc/round16）

- 重新生成台账（claim_map 中两个宏改了格式）。
- 表 2 改版（D8）：
  - `v10_tables.py` 另外生成两个**新**文件：
    - `generated/tables/instr_compact.tex`：只含 tabular，列为 editor | $R_1$ | $R_2$ | $D$，`\begin{tabular}{lccc}`。
      - 行依次为 C1、CV-best、LoReFT-C1、TFcyc、TFinv。
      - 每格为 "BART 值 / T5Gemma 值"，用 `common.pnum` 的边界规则，不带区间、范围与 †。
      - 断言这五个编辑器两骨干的单向 R_2N 都恰为 0，否则停下报告。
    - `generated/tables/instr_full.tex`：格式同现在的 `instr_more.tex`（含 resizebox）。
      - 先放现在 `instr.tex` 的五个编辑器（标签原样），`\addlinespace` 之后接 `instr_more.tex` 的各行。
  - `instr.tex` 与 `instr_more.tex` 本轮保留不动。
- 运行 check.py。
- 用 tectonic 编译，报告：
  - 总页数；
  - 第 8 页 "(limits: Section 7)." 之后的余量；
  - 表 2 出现在第几页、哪一栏；
  - 未定义引用。
- 提交并推送 `cc/round16`，不合并。

## 5. 等作者决定

1. **仓库维护**：是否批准第 4 节第 0 步（删 git 自动维护留下的两个文件，并清理已删 worktree 的记录）；`.lead8-preview/` 可一并删除。
2. **标题**：已改为 "Decodable Is Not Composable: Which Edits of Encoder Representations Can Be Applied Again?"，请确认。
3. **AI Disclosure**：措辞须由作者确认，确认后删除占位。
4. **仓库**：审稿期间是否设为私有，是否准备匿名的补充材料。
