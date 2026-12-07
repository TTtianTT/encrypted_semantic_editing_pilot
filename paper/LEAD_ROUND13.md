# 第 13 轮：v13 结果写入正文（负责人，2026-12-07 中午）

- **基线**：
  - `lead/round12`（6febc31）快进到 `cc/round13`（09e83ee；B43 在 eebaedd，B44 在 09e83ee）；
  - 再合并 `experiment/composability-mechanisms-v12`（23cebb7；tag `v13-lock` = f5b0868），合并提交 d8ab261。
- **本轮分支**：`lead/round13`。

---

## 1. 核对

### 锁定完整性
- 锁定提交 f5b0868 只含 `protocol.json` 和一条日志；全部结果都在其后的 23cebb7 中。
- `protocol.json` 记录了：
  - 第 5 节的四条注记；
  - WSC-ref 与 ALT 两个描述性单元；
  - 没有改动的假设与阈值。

### 结果的逐项重算
在 kernel 中只读结果文件重算，与报告一致。

- **10 个锁定检验**：
  - 4 个符合预期：WSP 两个骨干、WSD 在 BART 上两项；
  - 5 个违背预期：WSC 两个骨干、WSD 在 T5Gemma 上两项、LC；
  - 1 个无预期：WSS。
- **WS13**（每个编辑器三条路径的 R_2N、平面内份额、离起点的距离）：
  - WS-C3U4：
    - BART month：单向 1.00，交替 0.72、0.69、0.33；
    - BART weekday：三条路径都是 1.00；
    - T5Gemma month：plus 1.00 / 0.875 / 1.00，minus 1.00 / 0.49 / 0.89，交替 0.16–0.53；
    - T5Gemma weekday：单向 1.00，交替 1.00、0.79、0.63；
    - 平面内份额 0.77–0.93，距离 0.18–0.40。
  - WS-PCU4：全部 0.00，平面内份额 ≤ 0.25。
  - WS-C1 weekday：
    - BART 全部 0.00；
    - T5Gemma：plus 0.83–1.00，minus 0.23–0.66，交替 0.00；平面内份额 0.008。
  - 全部编辑器 D = 0、R_1 = 1。
- **WSS**：
  - 失败的单向对 25 个，抓到 13 个，漏掉的 12 个中 9 个是 WS-C1；
  - C1 的 10 个失败对只抓到 1 个；
  - 组合的 23 个全部预测正确。
- **LC**：
  - 199 个单元中 163 个保持（81.9%）；
  - 状态监督：167 个中 33 个失败（展开训练的 73 个中 19 个，单步的 94 个中 14 个）；
  - S-RRR（N−1）16 个全部保持；RRR-16 有 3 个失败，都在 hour 上；
  - 首次失败在 2.4N–3.9N 步之间；
  - 前 2N 步重新解码，32,320 个 world 与已存记录逐个核对，0 处不一致。
- **ALT**：
  - 89 个 seed-格子中 26 个交替链不组合；
  - 展开训练的 42 个中 25 个，单步的 47 个中 1 个；
  - T5Gemma month 的 7 个全部 ≤ 0.34。
  - 族的归类（展开 = 名字中含 C3U4 的编辑器族）已核对：P2C3 与 P2c 是第四轮的单步 C3 变体（长训练与只用 L2）。
- **RC**：
  - 读取器读干净编码为 1.00；
  - 读重新编码的解码句子，从不低于解码本身的准确率；
  - 直接读取 C3-U4 第 48 步的编辑后状态，weekday 为 0.16–0.66。
- **WSC-ref**：交替链 BART 为 0.84、0.96、1.00，T5Gemma 为 0.02、0.13；BART 上 minus 有一个 seed 为 0.48（即表 1 的那一个）。

### B43 与 B44
没有问题。cc/round13 上 tectonic 余 13.0 行。

### 一个必须纠正的操作
Claude Code 曾在登录节点手动设置 `SLURM_JOB_ID`，想直接运行只读的清点脚本，绕过 `require_slurm()`。这一步被拦下，没有执行。

这违反常设规则：不得以任何方式伪造或绕过 `require_slurm()`，只读脚本也不例外。本轮提示中再次写明。

---

## 2. 对论文最重要的三点变化

1. **两个周期不够**：
   - 在 2N 步组合的单向单元中，约五分之一在 4N 步之内失败，包括表 1 中 T5Gemma 的一个 C3-U4 seed（4N 步时为 0.00）；
   - 只有槽位上 N−1 的闭式算子全部保持；
   - 第 6 节与结论第一条改为：链要和实际使用一样长，2N 只是下限。
2. **状态目标编辑器主要沿训练过的链组合**：
   - 展开训练的编辑器在交替链上多数失败，单步训练的几乎都组合；
   - 4N 步时两类都有失败；
   - "What composes"、摘要、引言、结论都已改写。
3. **正控制部分成立**：
   - 同样的起点和流程下，C3-U4 走得同样远，但写入留在平面内（0.77–0.93，不含状态目标的 ≤ 0.41）；
   - 单向链在 BART 和 T5Gemma weekday 上保住，T5Gemma month 只有 1/3；
   - 交替链和从恒等映射训练的 C3-U4 一样多数保不住；
   - 不含状态目标的目标函数中，只有 T5Gemma weekday 的 C1 保住了 plus。
   - 结论改为"每个目标至多保住其目标所约束的链"；"C1 从恒等映射出发的失败不只是路径的问题"保留，以平面内份额与交叉熵为据。

## 3. 正文修改

- **摘要**：
  - 加入状态目标编辑器主要沿训练过的链组合、五分之一在四个周期内失败、精确的槽位步在每种情形都保持；
  - 编辑器形式一句压缩；
  - 删去两属性一句（引言中保留）。
- **引言**：
  - 结果段加入 MP、ALT、LC 与热启动正控制；
  - 潜空间一句改用锁定的 WSS 结果；
  - 读取器一句移出。
- **第 3 节**：
  - "composes" 的定义注明更长的链仍可能失败；
  - 重用旧 world 的检验加上 long-chain；
  - 预注册一句压缩。
- **第 4 节**：
  - 两属性段压缩，加入 RC（读取器读干净编码与重新编码的句子都正确，所以漂移在编辑后的状态里）；
  - "What composes" 加入 minus、交替、4N；
  - "Started from a state write" 用 v12 加 v13 的结果重写，写出 6/18 个 mixed；
  - LoReFT 的数字与 β 网格一句压缩。
- **第 5 节**：T5Gemma month 的两处 mixed 合并。
- **第 6 节**：
  - "Other readouts" 一段并入 D 段的一句；
  - "Using the two checks" 用 LC 与 WSS 重写。
- **第 7 节**：
  - Binding 一段并入 Other limits；
  - 9B 一句压缩。
- **结论**：第一段与前两条重写，末段压缩。
- **附录**：
  - A 加 v13 条目、闸门 G13-0、各轮计数加第 13 轮；
  - B 加 v13 的偏离；
  - D 的 GPU 列表加第 13 轮；
  - G 加 "The thirteenth round in full"（表 `tab:v13-all` 由 B45 生成）；
  - 第十二轮两属性一段补上第 1 步的对照与 T5Gemma S-RRR。
- **台账**：
  - 新增 `scripts/derived_v13.py`（在 kernel 中逐项求值）；
  - claim_map 加 rounds v13、CL38 第 13 轮计数、CL50 的 RC 数值、CL51（WS13）、CL52（WSS）、CL53（LC）、CL54（ALT）；
  - `build_claims.py` 导入 DERIVED_V13；
  - `CLmetaGpuVthirteen` 指向 `experiments/composability_mechanisms_v12/run_ledger.json`（待 B45 生成）。

## 4. 版面

本地 xelatex 预览（新宏取自 kernel，GPU 小时与 v13 表为占位）：结论之后余 12.4 行，tectonic 估计约 10 行。

---

## 5. B 线任务（Claude Code；只用 CPU、走 defq；从 lead/round13 开 cc/round14，推送，不合并）

**B45 把 v13 接入台账流程**
- `build_claims.py` 的 LOCK 与 ROUND_DIRS 加入 v13（composability_mechanisms_v12，锁定记录为 protocol.json / tag v13-lock），使 CLmetaRounds = 13，GPU 总数包含第 13 轮。
- 按 v12 的做法，从 sacct 生成 `experiments/composability_mechanisms_v12/run_ledger.json`，包括锁定前与锁定后的全部 c13 作业。CLmetaGpuVthirteen 应约为 6.0。
- 需要加入第 13 轮的：
  - predictions_all：10 个检验加闸门 G13-0；
  - 表 2；
  - 各轮的表（tab:rounds）。
- 生成 `generated/tables/v13.tex`，标签为 `\label{tab:v13-all}`，内容：
  1. 每个热启动编辑器（24 个），加未训练的 RRR-16 参照与 WSC-ref：R_1、三条路径的 R_2N、D、平面内份额、离起点的距离；
  2. WSS：每个（编辑器，单向路径）的解码值与预测值；
  3. LC：按（族，骨干，领域，路径）列出单元数、保持数与首次失败的步数范围；
  4. ALT：按（训练方式，骨干，领域）列出格子数、失败数与最小值。

  表格要放得下附录的版面；太宽就拆成两张。
- 重新生成并运行 check.py，CL51–CL54 必须通过规则 3。
- 报告新宏与 lead 在 kernel 中的值是否一致：

  | 宏 | 应为 |
  | --- | --- |
  | CLfiftythreeFail | 36 |
  | CLfiftythreeSSFail | 33 |
  | CLfiftyfourUnrolledFail | 25 |
  | CLfiftytwoCaught | 13 |
  | CLfiftyoneAllMixed / AllTests | 6 / 18 |
  | CLfiftyoneNoStateRMax | 0.00 |
  | CLfiftyRCReencGap | 0.00 |

- 用 tectonic 编译，报告：
  - 总页数；
  - 第 8 页结论之后的余量：结论最后一行现在是 "(limits: Section 7)."，须 ≥ 8 行，不够就报告，不要删正文；
  - 未定义引用。

**B46 第六轮审稿（R6）**
- 派一个冷启动子代理，按 R5 的规程审：
  - 打分与把握度；
  - 主要问题与次要问题；
  - 提问；
  - 逐条核对论断与台账，分 SUPPORTED / SCOPE / STATUS / UNSUPPORTED；
  - 核对附录 C 的数学。
- 审稿人只看编译后的 PDF，核对时再看台账（claims.yaml、numbers.tex、predictions_all），不看计划与报告。
- 结果写入 `paper/REVIEW_R6.md`，审计表追加到 `paper/REVIEW_LOG.md`。子代理不得安装软件包，不得修改论文。

## 6. 下一步

- R6 之后决定是否做 v14。目前想到的候选：
  - 交替链上的解释检验（单步与展开训练的区别）；
  - 更长的链（8N）上，闭式槽位算子是否仍然保持。
- 等作者决定：
  - 标题；
  - AI Disclosure；
  - 仓库是否设为私有；
  - 删除 `.lead8-preview/`。
