# v14 偏离与实现说明（锁定前）

1. **AU BART-base hour 更新数加倍为 2400（计划允许的一次加倍）。**
   - 计划第 2 节 AU："若锁定前发现长 S 下不收敛，可把更新数加倍一次，在锁定前报告中写明。"
   - 1200 次更新时（作业 77438），3 个 seed 都未通过准入：dev 第 1 步 plus 0.995 / 1.0 / 1.0，minus 0.539 / 0.667 / 0.560。
   - 训练项仍在下降：每 100 次更新的 L2 均值由约 1.2 降到 0.60，CE 由 0.23 降到 0.014，最后一个窗口相对前一个仍明显下降（见 `results/prelock14_summary.json` 的 `_s6X` 记录）。
   - 因此 BART hour 改训 2400 次更新（`lib14.UPD_UNIT`；作业 77449），3 个 seed 都通过准入（plus 与 minus 都是 1.0）。
   - 1200 次的编辑器与记录保留不删（`local/AU_bart_hour_s6X_u1200.pt`、`results/train14/AU_bart_hour_s6X.json`），只作说明；锁定的对象是 2400 次的编辑器（`results/train14/AU_bart_hour_s6X_u2400.json`）。
   - T5Gemma month 仍是 1200 次（是否收敛见锁定前报告）。
2. **WL2 的 CE 只作监测。**
   - 目标里没有 CE；每 25 次更新在 no_grad 下算一次链上的 CE（`lib14.CE_EVERY`），不进梯度。
   - 训练项起点 / 终点改为按更新步计（`train14.term_ends_steps`：前 50 次与后 50 次更新内记录值的均值）。原来按记录条数取前后 50 条，CE 只有 48 条记录，前后重合。
   - BART 的 WL2 记录写于修正之前，`summary14.py` 从逐次历史（`results/train_new/*.jsonl`）按步重算，报告用重算值。
3. **时间估计偏高。**
   - `--time` 的单次更新计时包含每次调用的准备开销（缓存、编辑器构造），按 1200 次线性外推时被放大。
   - 实际：BART AU 1200 次 391–571 s（估计 954 s），BART WL2-ws 10–12 s（估计 118 s）。
   - GPU 预算用实际用时（sacct）计。
4. **LC2 的成本模型。**
   - 用 v13 LC 的实际用时除以解码的 world-步数：BART 0.000719 s，T5Gemma 0.005925 s 每 world-步。
   - (a) 按把交替链从 0 跑到 4N 计（前 2N 步要与已存记录逐 world 核对，所以重跑）；(b) 按 10N 计，另列只算超出 4N 部分的数。
5. **AU 的参照与预检。**
   - 预检对 BART hour 只模拟 2400 次的编辑器（锁定对象）。
   - 原 C3-U4 参照：BART hour 用第五轮 C3U4n s42–44，T5Gemma month 用 s42–43（与 ALT 的记录同一批；ALT 中 BART hour 只有 s42、s44 的交替记录）。
6. **运行代码（锁定前写定，锁定文件记哈希）。**
   - `run14.py` 实现 G14-0、WL2、AU、AU-train、LC2(a)(b)(c)。v13 的 `ws13_chains.py` 与 `lc.py` 原样复制到本目录，作为库导入。
   - DRE、SM 用锁定前已冒烟测试过的 `dre14.py --run`、`sm14.py --run`。
   - SIM-vs-DEC 的潜空间模拟不另跑一遍：解码链每一步都记录链上潜变量的锁定投票读出（argmax_full），与 `lib11.simulate_chain` 的动力学和读出相同，从这些记录算模拟的 R_2N 与逐 world 一致率。
   - 锁定前只跑了 `run14.py --resolve`（CPU，不前向、不解码）：解析 LC2 各单元的算子、缓存、槽位与已存逐 world 记录，以及 AU-train 的训练集缓存。
   - 66 个状态监督编辑器在 CPU 作业中因需要 CUDA 未能载入；这些编辑器都在 v13 ALT / LC 中载入并运行过。
7. **AU-train：训练集只有 96 个 world。**
   - PLAN 第 5 节第 4 条写"160 个训练 world"，但 hour 与 month 的训练集都只有 96 个 world。
   - 改为从训练池（96 个 world × N 个起点状态，与 `train_unrolled` 抽起点的池相同）中不放回抽 160 个（world, 起点）对，种子 3141，写进锁定文件。
   - 每条链从所抽的起点出发，交替 2N 步；同一 world 可出现不止一次，报告中注明不同 world 的个数。

## 锁定后

8. **G14-0 在 T5Gemma hour 上未过，按停止规则停下（作业 77499、77500）。**
   - 结果：BART month / hour 的 plus、minus 都是 1.0；T5Gemma month 两条都是 1.0，T5Gemma hour plus 0.5875、minus 0.29375（160 个 world）。
   - 已排队的运行（77504、77505）在 WL2 写出任何结果之前取消；之后没有解码任何单元。
   - 诊断（`diag14_gate.py`，CPU，不解码；`results/g14_0_diag.json`）：
     - G14-0 用的是 `lib12.rrr16_refit`（秩固定为 16，与 v13 的 G13-0 相同）。它与表 1 拟合文件中的秩 16 拟合完全一致（相对差 0.0）。
     - 但表 1 在 T5Gemma hour 上的基算子是秩 32（`lib11.base_fit`：v4 GB 选出的秩，"T5Gemma hour 32"），秩 16 与秩 32 的 Delta 相对差 0.54（plus）/ 0.55（minus）。
     - 其他三格（BART month、BART hour、T5Gemma month）表 1 的基算子都是秩 16，就是 G14-0 测的算子。
     - 因此 T5Gemma hour 上 G14-0 测的不是表 1 / LC2 用的算子（LC2 的 RRR-16 单元用 `base_ops`，即秩 32）。这是我实现闸门时的疏漏：v13 的 G13-0 只在 month 与 weekday 上，秩都是 16，锁定前没有对 hour 做 refit_check。
   - 未改动闸门，也没有用秩 32 重跑：是否改闸门的算子、是否继续，由负责人决定。
9. **G14-0 在 T5Gemma hour 上改用基算子（RRR-32）重测（PLAN v14 第 6 节第 1 条，负责人的决定）。**
   - 原因是负责人计划的措辞错误：计划第 3 节第 4 条把闸门的算子写成 "RRR-16"，负责人以为各处的基秩都是 16。实际上第四轮的闸门在 T5Gemma hour 上选的是秩 32（`composability_mechanisms_v3/protocol.json`，GB；其余组合都是 16）。我照字面用了秩 16 的重拟合。
   - 重测：`gate14b.py`，用 `base_ops('t5', 'hour')`（秩 32，与 v13 LC 相同），同样的 160 个 confirm5 world，单向 plus 与 minus，2N = 24 步；门槛不变（两条都 ≥ 0.95）。输出 `results/g14_0b_t5.json`。
   - 秩 16 的原结果（plus 0.5875，minus 0.29375）保留在 `results/g14_0_t5.json`，作描述。
   - 锁定后的代码改动只有一处：`run14.gate_ok()` 在 T5Gemma hour 上改读重测结果，其余格子照锁定的写法。`run14.py` 的哈希因此与锁定文件不同。
   - 名称：LC2 与 v14 的报告和表中，闭式 "RRR-16" 族称作 base operator（T5Gemma hour 上为 RRR-32），单元不变（第 6 节第 3 条）。
10. **LC2(b) 中 BART 的 6 个表 1 C3-U4 单元重跑（描述性单元，不涉及锁定判定）。**
    - 问题一（分割）：`run14.b_unit` 先找 v13 LC 中同一编辑器、同一路径的单元并直接复用。BART 的 v13 LC 单元在 confirm4 上，而锁定的总体（`results/lc2_population.json` 的 b.units_list）与 `run14.py` 的说明都写的是 confirm5。因此 s42 plus/minus、s43 plus、s44 plus/minus 这 5 个单元跑在了 confirm4 上（与 v13 LC 已存记录逐 world 核对，0 处不符）。
    - 问题二（算子）：s43 minus 在 v13 LC 中没有（v13 总体里 include=false），`b_unit` 自建单元时把族写成 "Table-1 C3-U4"，`LC.unit_ops` 对不认识的族落到 S-RRR（N−1）分支，于是这个单元实际跑的是 S-RRR 算子：R_10N = 1.0，与第五轮 confirm5 记录逐 world 核对有 290 处不符，槽位距离曲线与 S-RRR month 相同。
    - 修正（锁定后的代码改动）：`b_unit` 只在分割与总体相同时才复用 v13 LC 单元，否则按状态监督的 seed-格子自建（由 `LC.resolve` 载入编辑器本身），核对改用第五轮 confirm5 记录（1..2N 步）。T5Gemma 的 4 个单元本来就在 confirm5 上、复用的是 v13 LC 单元，不受影响，不重跑。
    - 原来 6 个单元的结果移到 `results/lc2b_bart_superseded_dev10.json`，分片改名为 `*.superseded_dev10.jsonl.gz`，不删除；报告只用重跑的结果（作业见 REPORT）。
11. **`analyze14.py` 的一处错误。**
    - 判定字典已有 `verdict` 键，又以关键字参数传入 `verdict`，第一次运行（作业 77548）报 TypeError，没有写出结果。改为合并字典后重跑。只改了这一处，不影响任何数值。
    - 计数规则：判定与负责人的预期相同记 as expected；有预期而判定不同（包括 mixed）记 against；没有预期记 none。
