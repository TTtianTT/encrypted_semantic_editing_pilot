# v14 报告（停在闸门 G14-0）

锁定：提交 aa66596，tag `v14-lock`（已推送）。锁定后只跑了闸门 G14-0，未过，按 PLAN v14 第 3 节第 4 条停下。偏离见 `DEVIATIONS.md` 第 8 条。

## 1. G14-0（RRR-16 在 confirm5 上的单向 R_2N，160 个 world，须全部 ≥ 0.95）

| 骨干 | month plus | month minus | hour plus | hour minus | 通过 |
| --- | --- | --- | --- | --- | --- |
| BART-base | 1.0 | 1.0 | 1.0 | 1.0 | 是 |
| T5Gemma | 1.0 | 1.0 | **0.5875** | **0.29375** | **否** |

（`results/g14_0_bart.json`、`results/g14_0_t5.json`；逐 world 记录在 `results/shards/chain_*_RRR16ref_*`。）

## 2. 诊断：T5Gemma hour 上测的不是表 1 的算子

- G14-0 的代码沿用 v13 G13-0：用 `lib12.rrr16_refit` 重拟合，秩固定为 16。
- 重拟合与表 1 拟合文件中的秩 16 拟合逐项相同（相对差 0.0，四格都是）。
- 但表 1 的基算子按 v4 GB 选秩：T5Gemma hour 选的是 **秩 32**，其余三格是秩 16（`results/g14_0_diag.json`）。
  - 秩 16 与秩 32 的 Delta 相对差：plus 0.54，minus 0.55。
  - 表 1、v13 LC 与 v14 LC2 的 T5Gemma hour "RRR-16" 单元用的都是秩 32 的基算子；它在 confirm5 上的已存单向 R_2N 是 1.0。
- 所以失败的是一个本轮其他地方都不用的算子（T5Gemma hour 的秩 16 拟合），不是表 1 的算子。v14 的 AU、WL2 也不用 T5Gemma hour。
- 这是我锁定前的疏漏：hour 是 v14 新加进闸门的领域，锁定前只在 month 上做过 refit_check。

## 3. 没有跑的

- WL2、AU、AU-train、SIM-vs-DEC、LC2 (a)(b)(c)、DRE、SM：全部未跑。
- 77504、77505 两个排队作业在 WL2 写出结果之前被取消，没有产生输出。
- 锁定的检验：as expected 0，against 0，none 0（都没有判定）。

## 4. GPU 用时

- 锁定前 4.18 小时；锁定后：G14-0 0.12 小时（作业 77499、77500），取消的两个作业共 42 秒。
- 合计 **4.32 小时**（上限 9 小时）。剩余工作估计约 1.6–2.0 小时（含 AU-train 与 SIM-vs-DEC）。

## 5. 请负责人决定

1. G14-0 在 T5Gemma hour 上是否改用表 1 的基算子（秩 32）重测。这要改锁定后的闸门代码，记作偏离。
   - 另一种做法：承认闸门按锁定的写法未过，本轮停止。
2. 若继续：其余运行按原顺序进行，代码已就绪（`run14.py`），不需再改。
