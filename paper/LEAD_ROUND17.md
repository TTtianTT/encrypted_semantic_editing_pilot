# 第 17 轮：G14-0 的修正，B52 合并（负责人，2026-12-07 晚）

- **基线**：`lead/round16`（a2dcbb0）快进到 `cc/round16`（9f2a3aa，B52）。
- **本轮分支**：`lead/round17`。
- **v14**：已锁定（aa66596，tag `v14-lock`），在 G14-0 停下（0345f06）。负责人的决定写在 `PLAN_v14.md` 第 6 节。

---

## 1. 核对

- **B52**：
  - `instr_compact.tex` 的五行与原表一致；
  - `instr_full.tex` 先放五个编辑器，再接原附录表；
  - 两个自然文本宏都印为 0.996；
  - Claude Code 报告 check.py 通过、tectonic 21.0 行。负责人本轮修改后，xelatex 为 22.5 行。
- **锁定**：aa66596 只含 `protocol.json` 与一个日志。锁定文件原文收录了计划第 1、2、3、5 节，以及预期、预判和两项新增的描述性测量。
- **G14-0 的诊断**，负责人逐项核对：
  - 第四轮闸门 GB 选的基秩：两个骨干的 weekday、month、hour、compass8、season 都是 16，只有 T5Gemma hour 是 32（`composability_mechanisms_v3/protocol.json`）。
  - `lib11.base_fit` 与 v13 的 `lc.py` 都用这个基算子。所以 v13 LC 中标为 "RRR-16" 的 T5Gemma hour 单元，实际是秩 32；它在 2N 的已存结果与重解码结果都是 1.00。
  - G14-0 用的 `rrr16_refit` 在 T5Gemma hour 上与基算子的 Delta 相对差约 0.54。
- **论文里的错名**：
  - 第 6 节与附录 G 把 v13 LC 中 T5Gemma hour 的闭式单元称为 RRR-16，CL53 的文字也是。已改为 "base operator"，并在附录 D 定义：RRR-16，T5Gemma hour 上为第四轮选的秩 32。
  - 生成的 v13 表中，组名 "RRR-16 (closed form)" 也要改（B53）。

## 2. 正文（本分支）

- **附录 D**：定义 base operator，写明闸门与第 6 节的长链用它。
- **第 4 节**：第一次出现 "the base operator" 处加附录指引。
- **第 6 节**："RRR-16 on hour" 改为 "the base operator on hour"。
- **附录 G**：长链段的两处同样修改。
- **claim_map**：CL53 的中英文措辞同样修改，待重新生成（B53）。
- **去掉 `\IfFileExists`**：紧凑表 2、完整附录表、tab:d-accept、tab:plane-angles、tab:ws-all 的文件都已在仓库中，改为直接 `\input`。
- **余量**：xelatex 22.5 行。

## 3. Claude Code 本轮任务

### v14（实验分支）

1. 先在实验分支上 `git merge origin/lead/round17`。
2. 按 PLAN_v14 第 6 节第 1 条，只在 T5Gemma hour 上用基算子重测 G14-0。
   - DEVIATIONS 记第 9 条：原文写明是负责人计划的措辞错误。
   - 通过就按锁定的顺序继续，不通过就停下。
3. 偏离 7 照第 6 节第 2 条处理。
4. 报告与表中，闭式族称作 base operator（第 6 节第 3 条）。
5. 中文 `REPORT.md`：
   - 两次闸门结果；
   - 每个锁定检验的判定与数值，按 as expected / against / none 计数；
   - 描述性结果；
   - AU-train 与 SIM-vs-DEC 的对照；
   - GPU 用时。

### B53（只用 CPU，走 defq；从 lead/round17 开 cc/round17）

- `v13_tables.py`：组名 "RRR-16 (closed form)" 改为 "base operator (closed form; RRR-32 on T5Gemma hour)"。其他生成的表中，若有把 T5Gemma hour 的基算子称为 RRR-16 的，一并改，并报告是哪些表。
- 不再生成 `instr.tex` 与 `instr_more.tex`，并用 `git rm` 删除。正文已不用这两个文件。REPRODUCE 与 manifest 相应更新。
- 重新生成台账（CL53 的措辞改了），运行 check.py。
- 用 tectonic 编译，报告总页数、第 8 页 "(limits: Section 7)." 之后的余量、未定义引用。
- 提交并推送 `cc/round17`，不合并。

## 4. 登录节点上的 Python

- 这是第二次：第十四轮是子代理，本轮是 Claude Code 自己。命令开头带了 `python3 -`，都被系统拦下，没有执行。
- 规则不变：登录节点上不出现 `python`、`python3`、`.venv/bin/python`，包括查版本、heredoc 与管道。
- 任何要跑 Python 的事，都写成脚本，经 sbatch 提交，作业内用 srun。
- 发命令前先检查命令开头。

## 5. 等作者决定

1. **仓库维护**：
   - 待批准的项：删 `.git/gc.log` 与 `.git/objects/pack/tmp_pack_ag6KBu`，`git worktree prune`，删 `.lead8-preview/`。
   - inode 只用了 1%，所以配额不是按文件数卡的。
2. **标题**：已改为 "Decodable Is Not Composable: Which Edits of Encoder Representations Can Be Applied Again?"，请确认。
3. **AI Disclosure**：措辞须由作者确认，确认后删除占位。
4. **仓库**：审稿期间是否设为私有，是否准备匿名的补充材料。
