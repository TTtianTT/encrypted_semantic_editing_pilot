# 第 10 轮：v12 写入论文与第五轮对抗审稿（负责人，2026-12-07）

- **基线**：`lead/round9`（fd2c2ba）。合并了两样：
  - `cc/round10`（B34）；
  - `experiment/composability-mechanisms-v11`（v12 锁定在 tag `v12-lock`，结果在 59d3ead）。
- **本轮分支**：`lead/round10`。

---

## 1. v12 的核对（负责人，science kernel，只读结果文件）

- **锁定的完整性**：
  - `v12-lock`（2026-12-06 22:24 +08:00）早于结果提交（12-07 00:08）。
  - 锁定提交中的 results/ 只有锁定前允许的文件：训练日志、准入、预检、清点、总体，以及冒烟测试。
  - 没有任何确认解码，也没有 MP 的潜空间预测（`mp_screen_check.json` 只记检查点与缓存）。
- **WS**：
  - 我从 `ws_<bb>.json` 逐编辑器重算三条路径的 R_2N，按锁定规则判定，与 predictions.json 完全一致：
    - C1、C1U4、PC1、TFinv 两个骨干都是 H-ws-leave；
    - TFcyc 两个骨干都是 mixed。
  - **新事实**：所有 WS 编辑器的 R_1 = 1.00、D = 0.00。它们第一步写的是状态，第 1 步检查放过它们，链却在后面断掉。正文已据此修改 D 的论断，见第 2 节。
- **MP**：
  - 从 `mp_screen.json` 逐格子重算，与报告一致：锁定总体 97 个；不组合 12 个，抓住 10 个；组合 85 个，全部预测 ≥ 0.90。
  - 漏掉的两个：9B month C3-U4 s52（解码 0.00，预测 1.00），BART month C3-U4 s47（解码 0.89）。
- **DXP**：每个 seed 取两条路径平均再对 seed 平均，与文件中的格子值逐一相同。标出数：probe 0/18、equal 2/18、re 18/18。
- **CONS2**：读取器的数值逐格子核对过。BART 上 RRR-16 的 weekday 为 0.825–0.875，S-RRR 为 0.769–0.819。
- **新宏**：`scripts/derived_v12.py` 中共 46 个派生值，全部在 kernel 中求值，与报告一致。

---

## 2. 论文的改动（本分支，负责人）

- **`\vXII` 全部替换**，宏定义已删除。
- **摘要**：
  - 加上 WS 一句："started from a state-writing editor these objectives leave the state write"；
  - D 的论断限定为"从恒等映射训练"，并写明对着探针训练的编辑器、从状态写入出发的编辑器都能通过检查。
- **引言**：
  - minus 路径的计数：97 个 plus 组合的 seed-格子中，12 个在 minus 上失败，多在 month 与 hour；
  - WS 一句；
  - D 段同摘要；
  - 潜空间筛查抓住 12 个中的 10 个；
  - CONS 改为"每个属性 24 步之后仍解码正确"。
- **第 3 节**：
  - 复用旧 world 的清单加上 WS；
  - 加上第十二轮的计数：62 项中，32 项符合预期，11 项违背，19 项无预期。
- **第 4 节**：
  - 新段 "Started from a state write."（CL47）；
  - minus 一句换成全清点（CL48）；
  - CONS 段并入 CONS2（CL50）。
- **第 6 节**：
  - 从状态写入出发的编辑器也能通过 D；
  - DXP 并入 "Other readouts."（CL49）；
  - 筛查一段写入 MP 的锁定结果，外加 WS 筛查的一句（描述性，宏由 B37 定义）。
- **结论**：前两条结论随之修改。
- **附录**：
  - A 中加 v12 一条；
  - B 中加 v12 一段；
  - D 中新建 `\subsection{The twelfth round in full}\label{app:v12}`，含 WS、MP、DXP、CONS2 四段，表 `generated/tables/v12.tex` 由 B36 生成。
- **台账**：
  - `claim_map.yaml` 加 rounds 中的 v12、CL38 的 Twelve* 宏、新 claim CL47–CL50；
  - `build_claims.py` 引入 `DERIVED_V12`。
- **压缩**：为容纳 v12，压缩了以下文字：
  - 第 4 节 CONS 段与 "What composes" 中五个新 seed 的细节（数字仍在表 12）；
  - TFβ 的写入位置；
  - 第 6 节的探针对比；
  - 第 7 节的 seed 一句；
  - 结论末段。
- **版面**：本地 xelatex 预览（v12 的表用占位）下，结论之后第 8 页余 10.4 行。上一轮 tectonic 比 xelatex 少约 2 行，所以 tectonic 下约 8 行。

---

## 3. B 线任务（Claude Code，只用 CPU、走 defq，B37 除外；推到 `cc/round11`，不合并）

**B35 v12 进台账**
- `build_claims.py` 的 LOCK 与 ROUND_DIRS 加上 v12（composability_mechanisms_v11）；锁定文件用 `protocol.json`，若格式不同就做适配。
- `predictions_all.json`：v12 的条目 ID = `v12/` + predictions.json 中 tests 的键，例如 `v12/WS/WS-C1/bart`、`v12/MP/screen`、`v12/DXP/re`、`v12/CONS2/bart/RRR16/pp/read`。CL47–CL50 已按这个格式引用。
- `expectations.json`：按 predictions.json 中的 `cls` 归类。
- 表 4 加 v12 一行；表 5 加 v12 的条目；表 7 加新假设：H-ws-stay/leave、H-screen-catch/miss、H-dxp-flag/miss、H-cons2-state/fail、H-read-ok/drift。
- META 加 v12 的 GPU 小时（5.95）。若没有 run_ledger.json，就从 REPORT 的 sacct 汇总写一个，与往轮格式相同。`CLmetaRounds` 应为 12。
- 报告 CL38 各宏的新旧值。

**B36 `generated/tables/v12.tex`**
- 附录，单栏。第一张表带 `\label{tab:v12-all}`，可以拆成几张。
- 内容：
  - **WS**：每个（目标，骨干，seed）的 R_1、R_2，plus / minus / 交替的 R_2N，D，离初始化的距离，槽位平面内份额；另列 α = 0.5 与未训练的 RRR-16。
  - **MP**：
    - 锁定总体的汇总；
    - 12 个不组合格子逐个列出：解码值与预测值；
    - 清点按（编辑器族，骨干，领域）汇总：seed 数、plus 组合数、其中 minus 失败数。
  - **DXP**：逐格子的 D_probe、D_equal、D_re。
  - **CONS2**：每个（骨干，族，方向）的 R_48，以及第 48 步读取器的 weekday / month 准确率。
- 区间按论文约定：0 或 1 用按 world 计的 CP，其余用 world 聚类 bootstrap。

**B37 WS 的潜空间筛查（描述性、事后；需要一张 GPU，预计 < 0.3 GPU h）**
- 在 `experiment/composability-mechanisms-v11` 上新开一个提交，DEVIATIONS 记为锁定后的描述性分析（第 25 项）。
- 做法：对 30 个 α = 1 的 WS 编辑器（另含 α = 0.5 的 6 个，只作描述），在 confirm5 上沿潜空间的单向 plus、单向 minus 与交替链（24 步）跑 MP 所用的、该骨干 month 的锁定投票读出。预测的 R_2N 定义同 MP。
- 输出 `results/ws_screen.json`，并入 lead 分支。
- 在 `derived_v12.py` 中加两个派生值：
  - `v12_ws_screen_fail`：α = 1、两个骨干、单向 plus 与 minus 中，解码 R_2N < 0.90 的（编辑器，路径）个数；
  - `v12_ws_screen_predok`：其中预测 R_2N ≥ 0.90 的个数。
- 在 claim_map 的 CL47 中加宏 `CLfortysevenScreenFail` 与 `CLfortysevenScreenPredOk`，note 写 "post hoc, descriptive"。正文第 6 节已经在用这两个名字。

**B38 重新生成与检查**
- 运行 build_claims、claim_table、facts、predictions_table、各表脚本，以及 check.py。
- 用 tectonic 编译，报告：
  - 总页数，第 8 页余量（须 ≥ 8 行；不够就报告，不要自行删正文）；
  - 未定义引用；
  - `\vXII` 为 0；
  - 检索 lead、LEAD_、DEVIATIONS、AMENDMENT、True、False、" l. "。
- 只有 `\vXI`（AI Disclosure）可以保留。

**B39 第五轮对抗审稿（R5）**
- 做法同第四轮（LEAD_ROUND8 第 8 节）：三个冷启动子代理，分别做审稿、数学核对、论断审计，读 B38 编译出的 PDF 与仓库。
- 审稿子代理另回答一个问题：warm start 是否回答了"目标还是路径"的问题；WS 编辑器第一步 D = 0 而链断掉，这一点是否已在正文中如实限定。
- 结果追加到 `paper/REVIEW_LOG.md`：评分、主要意见、数学问题、审计统计，每条附原文。
- 子代理不得安装软件包，不得修改论文。

交回：B35–B39 的报告，包括审稿分数与主要意见。
