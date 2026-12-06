# DEVIATIONS（v12，composability_mechanisms_v11）

锁定前的草稿，交负责人确认。第 1–3 项需要负责人决定；第 4 项是违反规则 10 精神的一次误读，如实记录。

1. **2026-12-06，confirm12 无法按计划新建（计划"数据"：160 个 world，按文本去重，与所有既往渲染不重合）**
   - **问题**：month 模板 0 的文本只由（物体、颜色、状态、数量）决定，人名不进入文本。可能的组合共 8 × 5 × 3 × 9 = 1,080 种。既往各轮的 month world 文件（v1–v7 共 1,248 个 world：train 96、dev 32，以及 confirm、confirm2–confirm7 各 160）已经用掉 1,051 种。只剩 29 种从未渲染过。
   - **结果**：160 个不重合的 world 凑不出来。confirm12 没有生成，也没有编码。
   - **可选做法（请负责人定）**：
     - (a) 沿用 confirm5。表 1 的 RRR-16、C1、C1-U4、C3-U4 行都在这个集合上，WS 与这些行可以在同一批 world 上直接比较。文本不新，但对 WS 编辑器是首次评测（同 v9 DEVIATIONS 1 的写法）。
     - (b) 沿用 confirm7。v9 S、v10 TF、v11 PC 与 TFβ 用的都是它。
     - (c) 29 个新 world 加上一个旧 confirm 集的 131 个。这样混合了新旧文本，不推荐。
     - (d) 换新词表（新的物体或颜色）。需要在锁定后先做重建闸门。规则 10 不允许锁定前在新集上解码。
   - 选 (a) 或 (b) 时，G12-0 照旧在该集合上运行。
2. **2026-12-06，WS-C1U4 的准入（计划：plus 的 R_4 ≥ 0.90）与规则 10 冲突**
   - R_4 是第 1–4 步的轨迹成功率，要解码 dev 链的第 2–4 步。规则 10 不允许在锁定前这样做。
   - **做法**：只记录 dev 上 plus 第 1 步的成功率（`admitted_step1`），`admitted` 留空。
   - **请负责人定**：
     - 锁定后、确认链之前，在 dev 上补算 R_4 再准入；
     - 或改用第 1 步准入。
3. **2026-12-06，WS-C1U4 的训练配方（计划：除 WS-TFinv 外，plus 与 minus 编辑器各自训练）**
   - 沿用了 C1-U4 的原配方（lib11.train_unrolled，l2_weight = 0）：每次更新从 plus^S、minus^S、交替三种路径中均匀抽一种。交替路径同时用到两个编辑器，所以 plus 与 minus 是一起训练的。
   - 计划的意图是"与原轮次相同的超参数"，这里保留了原配方，没有拆开训练。
   - WS-C1、WS-PC1（C1 的循环，每次更新只用一个 op）与 WS-TFcyc 的两个编辑器在梯度上互不相关。WS-TFinv 按计划一起训练。
4. **2026-12-06，误读了一个既有的潜空间 minus 预测（规则 10 的精神）**
   - 清点 9B-9B 的格子结构时，打印过 v8 `predictions.json` 中 `G/cells/month/C3U4_s50/minus` 一条记录的全部字段。其中有既有的潜空间预测字段 `pred_slot = 1.0`、`pred_U = 0.4875`、`pred_rate = 1.0`，同时打印了解码值 `obs_rate = 0.575`。
   - 这些数值是 v8 锁定时已经算好的，不是本轮新算的。但 MP 的筛查对象包括这个格子。
   - 此后清点脚本 `mp_inventory.py` 只读白名单字段：chains.csv 按列号只取 R_t/R_k，shard 只取 `trajectory_success`，JSON 只取 `obs_rate`、`R2N_minus` 等。第五轮 chains.csv 的 `latent_readout_correct` 列一直没有读。
   - 其余格子的潜空间 minus 预测都没有看过。
5. **2026-12-06，GPU 分区**
   - 第一次提交的两个 WS 作业（77033、77034）落在 defq 的 Jupyter 节点（P100）上。77033 因 CUDA 内核不支持而失败，77034 随即取消。
   - 此后 `job_gpu.slurm` 固定 `--partition=B300q`，与以往各轮的 GPU 作业相同。
   - 两次失败的耗时不到 2 分钟 GPU。
6. **2026-12-06，MP 清点的口径**
   - v11 DS 用贪心解码重跑了第九轮 C3-U4 seed 45–49 与第五轮 T5Gemma C3-U4 的 minus 链。它们与第九轮 shard（以及第五轮 chains.csv）是同一批编辑器的第二次解码，清点表标为重复，不另算格子。
   - v3 的 daysago 链的路径名为 `minus_from_nine` 等（从固定起点出发），按 minus 计入。
7. **2026-12-06，DXP 的定义细节**
   - "同 v11 DX 的定义"：v11 DX 只用 plus 路径第 1 步。判定按 plus 路径，minus 路径同样计算，作为描述性结果。
   - v11 中 PC 的 D_vote 是两条路径的平均。若负责人要两条路径合并判定，请在锁定前说明。
   - 确认集：v11 PC 原来的 confirm7。
