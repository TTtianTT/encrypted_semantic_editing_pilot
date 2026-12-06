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
8. **2026-12-06，DXP 冒烟测试的输出（规则 10 允许的冒烟测试）**
   - `results/dxp_smoke_bart.json` 是 BART weekday PC1 β = 1 seed 53 在 dev 前 8 个 world 上的 D_probe、D_equal、D_re（第 1 步在此解码）。
   - 它不在任何确认集上，也不进判定。lock12.py 的"没有计算过 DXP 的 D"断言应只检查确认集的输出文件（`results/dxp_<bb>.json`），并把这个冒烟文件列为已知例外。
9. **2026-12-06，MP 的区分力预检**
   - 计划第 3 节第 1 步要求区分力预检只用潜空间模拟。规则 10 又规定锁定前不得计算 MP 的潜空间 minus 预测。
   - 这里没有做任何 MP 的潜空间模拟（dev 上也没有），只用清点表判断两个假设能否区分：
     - 不组合的 seed-格子有 90 个（≥ 4，可评）；
     - H-screen-catch 要求其中至少 80% 的预测 < 0.90，H-screen-miss 要求至少一半 ≥ 0.90，两者不可能同时成立。
   - 若负责人允许在 dev 上模拟 minus 链，请在锁定前说明。
10. **2026-12-06，WS 准入的计数单位**
    - dev 第 1 步的准入率按（world，起点状态）对计算：32 个 world × 12 个起点 = 384 对，与 v11 的准入相同。
    - 准入只看点估计 ≥ 0.90。结果文件里的区间按 384 对计算，不是规则 11 的按 world 计数，不进论文。

## 锁定前修订（PLAN_v12 第 5 节；负责人 2026-12-06 晚，LEAD_ROUND9 第 7.2 节）

以下第 11–17 项对应第 5 节第 1–7 项，照负责人的决定执行，随 lock12.py 锁定。上面第 1–3、7、9 项的问题由这些决定答复。

11. **数据**（第 5 节第 1 项）：WS 的确认集改为 confirm5（计划原为新建 confirm12，只剩 29 种上下文，见第 1 项）。
    - G12-0 在 confirm5 上执行，作为流程检查。
    - WS 的编辑器从未在 confirm5 上解码，训练数据（train 划分）与它不相交。
    - 论文第 3 节的复用清单在 v12 写入时加上 WS。
12. **WS 的准入**（第 2 项）：五种目标统一为 dev 上 plus 与 minus 第 1 步 ≥ 0.90，WS-C1U4 也一样。
    - 按此规则，两个骨干 30/30 个锁定编辑器全部通过。
    - dev 的 R_4 在锁定后计算，只作描述。
13. **WS-C1U4**（第 3 项）：沿用 C1-U4 的原配方，plus 与 minus 一起训练（第 3 项）。写进附录。
14. **DXP 的判定量**（第 4 项）：与 v11 PC 的 D 相同。
    - 每个 seed 取单向 plus 与单向 minus 两条路径 D_x 的平均，每个格子再对 seed 取平均，≥ 0.5 记为标出。
    - 逐路径的值作描述。替代第 7 项原来"只按 plus"的做法。
15. **MP 锁定检验的总体**（第 5 项）：唯一的状态监督 seed-格子，同时满足：
    - (i) 解码过单向 minus 链；
    - (ii) 同一记录上解码的单向 plus R_2N ≥ 0.90；
    - (iii) 该（骨干，领域）有既往锁定检验用过的投票读出。

    其他约定：
    - 同一检查点的重复解码只计一次，取最早的锁定记录；
    - 不计 DR；
    - 不计 9B-9B month C3U4 seed 50；
    - 非循环领域与 wm 只进清点表；
    - 全部有读出的格子（不论 plus）另做一遍，只作描述；
    - 不在 dev 上模拟 minus 链。

    总体写在 `results/mp_population.json`（锁定前提交，lock12.py 记录其哈希）。
16. **CONS2**（第 6 项）：锁定前写代码、做冒烟测试，随其他单元一起锁定。运行条件不变：WS、MP、DXP 之后累计 ≤ 10 GPU 小时。
17. **预期不变**（第 7 项）：WS 的 dev 预检没有一个目标指向 H-ws-stay，与负责人对 TFcyc、TFinv 的预期相反。按规则 1 与规则 8，预期与假设都不改。
18. **2026-12-06 晚，MP 清点的补全（锁定前，只读解码结果）**
    - 构造总体时发现，锁定前报告中的清点漏了两轮：
      - **v1**（`symmetry_composability_v1/results/e1_chains.csv`）：一步 C3 在 weekday、month、compass、egoside、daysago 上的 seed 42–44，三条路径都解码过；
      - **v7**（`composability_mechanisms_v6/results/shards`）：新 seed 45–47 的 C3n300s7–C3n1200s7 梯子，以及 v5、v6 编辑器在 confirm7 上的重新解码。
    - 清点脚本原来的正则也漏了绑定领域上的状态监督编辑器（v5 Tok-U、Att1-U，v6 Att1-U8、Att2L-U4、Att2L-U8、OR-U4，v7 的新 seed 与 OR-U8），以及 v8 的 t5_bb、t5_ll（这两个骨干上没有状态监督编辑器）。
    - 现在按检查点去重：同一检查点在后续轮次的解码只计一次，取最早记录。依据：
      - v5、v6、v7 cells 文件中的路径；
      - v6 DEVIATIONS 11：v6 的 C3n600 与 month C3n300 seed 42 就是 v1 的 C3 检查点。
    - 修正后：316 个唯一格子，244 个解码过 minus（其中 104 个 < 0.90），72 个没有解码过。
    - 没解码过的 72 个包括：
      - 原来的 15 个（DO Gemma weekday 3 个；CONS wm 12 个）；
      - v7 绑定领域（bind3fix、name3）上的 57 个 seed-格子，包括 K8 的三种消融：只解码过 plus。
    - 这 57 个都在非循环领域，不进筛查，不影响锁定检验。按计划"没解码过的补解码"，它们排在 CONS2 之后、作为描述性补解码；预算或时间不够时，在清点表中标为未解码。
    - 与负责人第 7.3 节初读的差别：
      - 锁定总体比初读多出 v1 的 C3 与 v7 的新 seed 梯子；这些在两条路径上几乎都组合。
      - 第五轮 BART hour C3-U4 只有 seed 42、44 进总体，seed 43 的 plus 为 0.74。
    - 总体：97 个 seed-格子，其中 3 个（DO Gemma）的 minus 待补解码；已解码的 94 个中有 12 个不组合（≥ 4，可评）。描述性总体 144 个，其中 50 个不组合。
19. **2026-12-06 晚，锁定前的冒烟测试（规则 10：一个格子，≤ 8 个 dev world）**
    - **CONS2**（`cons2.py --smoke`）：BART 闭式 RRR-16，方向 pp，3 步。R = 1.0，读取器两个头都是 1.0。
    - **WS 确认链代码**（`ws_chains.py --smoke`）：BART WS-C1 seed 56，三条路径各 3 步。
      - R_3 分别为：plus 0.0、minus 1.0、交替 0.0。
      - 这是 dev 上 8 个 world 的冒烟值，按规则 10 允许，不是结果。如实记下，因为它解码了 dev 链的第 2、3 步。
    - **MP Gemma**（`mp_gemma.py --part smoke`）：seed 45，minus 链解码 3 步，R = 1.0。没有做任何 minus 链的潜空间模拟（第 5 节第 5 项）。
    - **DXP**：聚合改为第 5 节第 4 项后，用同一个冒烟格子（BART weekday PC1 β = 1 seed 53）重跑一次。D_probe = D_equal = 0，D_re = 1.00。
    - **MP 筛查**：只做了 `mp_screen.py --check`，不前向计算，没有任何预测。内容是逐格子解析检查点、确认集缓存、槽位与读出模型。141 个编码器–解码器格子全部解析成功。
20. **2026-12-06 晚，MP 筛查的实现细节（锁定前写定）**
    - **v1 的 C3**：确认集是 v1 的 `confirm`（缓存 `symmetry_composability_v1/local/e1_<d>_confirm_t0_s*.pt`）。槽位取模板 0 的常数位置：v4 的表；egoside 不在 v4 的表里，取 v3 审计的表。
    - **egoside 的投票模型**：lib11.vote_lams 没有 egoside 分支，改用 v3 锁定的 `composability_mechanisms_v2/protocol.json` calib/bart/egoside。它与 lib11 读 compass 时用的 `results/calib_bart.json` 数值相同（已核对 compass 与 egoside 的 lam 都相同）。
    - **各轮的确认集**：v3 confirm3，v4 confirm4，v5 confirm5，v6 confirm6，v7 confirm7，v8 的 9B 为 confirm7、month-nat 为 confirm8，v9 confirm7。依据是各轮的 CONFIRM 常量与 shard 的 world_id 前缀；只读 world_id，没读其他字段。
    - **Gemma decoder-only 的 3 个格子**：用 v9 自己的 DO 代码（do_sim、do_run，原样调用）。只加了单向 minus 路径（14 步），读出是 v9 锁定的 DO 读出。
    - **wm 与 sym5 的模板文件**：lib12 把 `S.WM_TEMPLATE_FILE` 路由到 v11 的 `data/wm/template.json`，把 `S.TEMPLATES_MT` 路由到 v6 的 `data/templates_mt.json`（v5–v7 三份副本的 sha256 相同）。
21. **2026-12-06 晚，CONS2 的读取器与家族判定**
    - 读取器是 v11 cons_prep.Reader 的逐字副本，权重为 v11 的 `local/<bb>_wm_reader.pt`。
    - 闭式家族（RRR-16、S-RRR）只有一个格子，以该格子为判定。训练家族（C1、C3-U4）要 3 个 seed 中至少 2 个落在同一边，否则为 mixed。

## 锁定后（v12-lock 之后）

22. **2026-12-06，DXP 的判定位置**：锁定前已把 18 个锁定格子的判定从 `dxp.py` 移到 `analyze12.py`（两个骨干合在一起才有 18 个：BART 12、T5Gemma 6），这一改动在锁定的源码哈希里。判定规则不变。
23. **2026-12-06，锁定后新写的描述性代码（不影响任何锁定判定）**：
    - `report12.py`：生成报告附表 `results/report_tables.md`。比例的 95% 区间按规则 9/11 计算：0 或 1 用 Clopper-Pearson；其他值用 world 聚类 bootstrap（2000 次，seed 3101）。每个 world 只有一个指示量时，聚类 bootstrap 等于对 world 重抽样，即 Binomial(n, p)/n。
    - `dxp_auroc.py`：PLAN 中 DXP 的描述性 AUROC，即 18 个 PC 格子并入 v11 DX 的 198 个格子之后。
    - `mp_bind.py`：v7 绑定编辑器的单向 minus 补解码（DEVIATIONS 18 所说"预算允许时在 CONS2 之后、描述性"）。用的是 v7 的 k_cells7 与 ablated；解码循环是 v7 devchains.decode_chain 的逐步副本，只多记录每一步的 R_k。
24. **2026-12-06，MP Gemma 格子并入锁定检验**：3 个 Gemma 格子的解码 minus 来自 `mp_gemma_decode.json`，预测来自 `mp_gemma_screen.json`，由 `analyze12.py` 与 94 个编码器–解码器格子合并成锁定总体的 97 个。`mp_screen.json` 里的 verdict_locked 只含 94 个，仅供参考；判定以 `predictions.json` 为准。
25. **2026-12-07，WS 编辑器的潜空间筛查（锁定后，事后、描述性；LEAD_ROUND10 B37）**
    - **代码与对象**：`ws_screen.py`（作业 77254，0.01 GPU 小时）。覆盖 30 个 α = 1 的 WS 编辑器、6 个 α = 0.5 的编辑器（只作描述）与未训练的 RRR-16。
    - **做法**：在 confirm5 上沿潜空间模拟单向 plus、单向 minus 与交替三条链（24 步），每步用该骨干 month 的锁定投票读出（lam full，即 MP 筛查所用的读出）。预测 R_2N 的定义同 MP。解码 R_2N 取自锁定的 `ws_<bb>.json`。
    - **结果**（`results/ws_screen.json`）：α = 1、两个骨干、单向 plus 与 minus 共 60 对（编辑器，路径）。
      - 解码 R_2N < 0.90 的有 48 对，其中 10 对的预测 ≥ 0.90：BART WS-C1 的 minus × 3；T5Gemma WS-C1 的 plus 与 minus × 3 个 seed；T5Gemma WS-PC1 s56 的 minus。
      - 解码组合的 12 对（TFcyc）预测全部 ≥ 0.90。
      - RRR-16 参照：预测与解码都组合。
    - **性质**：这一分析不是锁定检验，不改变任何判定。
26. **2026-12-07，台账文件（LEAD_ROUND10 B35）**
    - `protocol_lock.json`：lock_commit 为 tag v12-lock 指向的提交，另记 protocol.json 的 sha256；protocol.json 自锁定以来没有改动。
    - `run_ledger.json`：sacct 中所有作业名以 c12 开头的作业，共 33 个，合计 6.00 GPU 小时。
      - 比 REPORT 的 5.95 小时多出的部分：两次落在 defq P100 节点上失败的 WS 训练作业（77033、77034，0.035 小时），以及 B37 的 ws_screen（0.012 小时）。
      - 格式同 v11 的 run_ledger.json。
