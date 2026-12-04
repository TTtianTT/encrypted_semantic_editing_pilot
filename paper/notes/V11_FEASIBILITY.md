# v11 候选单元的可行性（只读整理，没有运行任何计算）

- **日期**：2026-12-05。
- **范围**：外部 AI 审稿处理稿（分支 `lead/review-ai1`，`paper/REVIEW_AI_1.md` 第 2 节）列出的 DS、DX(a)、DX(b)、SC 四个单元，以及可选的 SP9。
- **数据位置**：
  - 检查点与编码都在主检出的 `experiments/<round>/local/`。这些文件没有纳入 git（大小 1.9–18 GB），所以 `.paper-worktree` 里没有。
  - 解码链的逐步文本在各轮的 `results/shards_*.tar.xz` 里。
- **计时依据**（第九轮 B6，`composability_mechanisms_v8/results/chains9_<bb>_complete.json`）：一个 batch 处理 160 个 world，贪心解码时每步约 0.13 s（BART）、0.91 s（T5Gemma 2B-2B）。
- **训练时间依据**（`composability_mechanisms_v8/results/train9_<bb>_S.json`）：C3-U4 训练 1200 次更新，BART 1–4 分钟，T5Gemma 23–29 分钟。

## 总表

| 单元 | 设备 | 需要的数据 | 是否齐全 | GPU 小时（估计） |
| --- | --- | --- | --- | --- |
| DS 解码策略 | GPU | 编辑器检查点、confirm 编码、各状态的干净编码 | 齐全；潜空间链没有存，需要重算（确定性的，很便宜） | 约 1–2 |
| DX(a) 换读出重算 D | CPU | DA 的 198 个格子的第 1 步探针读出与等权读出；第 1 步的解码状态 | **齐全**：PB 输入已有逐 world、逐步的 `probe` 与 `equal` | 0 |
| DX(b) 重编码距离 D_re | GPU（只做编码器前向） | 第 1 步编辑后的潜表示（重算）；第 1 步的解码文本（已存）；dev 上定阈值用的第 1 步解码 | 基本齐全；需要先定"重编码后槽位不对齐"怎么处理 | 约 0.2–0.5 |
| SC 自解码状态目标 | GPU（训练） | train 编码、训练代码；训练中每步要贪心解码并重新编码 | 数据齐全；训练循环要新写 | 约 6–12（不确定性最大） |
| SP9 9B month 的振幅（可选） | CPU | 9B 的 train 编码与平面 | 齐全 | 0 |

合计约 8–15 GPU 小时，其中 SC 占大头。同时最多用 2 张 GPU，墙钟约 5–8 小时。不做 SC 的话，GPU 不到 3 小时。

## DS：解码策略（beam 4 确认性，采样 T = 0.7 探索性）

- **编辑器与检查点**（都在）：
  - **C1**：
    - BART weekday、month：v1 的 `symmetry_composability_v1/local/e1_C1_<d>_s{42,43,44}_0600.pt`，以及 v9 S 的 `composability_mechanisms_v8/local/n9_bart_C1_<d>_s{45..49}_u600.pt`；
    - T5 month：v3 的 `composability_mechanisms_v2/local/t5_C1_month_s{42,43,44}.pt`，以及 v9 S 的 `n9_t5_C1_month_s{45..49}_u600.pt`。
  - **C3-U4**：
    - BART month：v4 的 `composability_mechanisms_v3/local/u_C3U4_month_s*_u*.pt`；
    - BART weekday、month：v9 S 的 `n9_bart_C3U4_<d>_s{45..49}_u1200.pt`；
    - T5 month：v5 的 `composability_mechanisms_v4/local/n_t5_C3U4n_month_s{42,43}_u1200.pt`，以及 v9 S 的 `n9_t5_C3U4_month_s{45..49}_u1200.pt`。
  - **RRR-16**：`composability_mechanisms_v3/local/<bb>_rrr_<d>_natural_base.pt`（BART 与 T5 的 weekday、month 都有）。
- **编码**（都在）：
  - confirm7（v7 的 split）：`composability_mechanisms_v6/local/{bart,t5}_{weekday,month}_confirm7_t0_s*.pt`。例外是 T5 weekday，它在 `composability_mechanisms_v8/local/`。
  - confirm5（表 1 的 v5 L 格子用的 split）：`composability_mechanisms_v4/local/*_confirm5_t0_s*.pt`。
- **链**：
  - 已存的是贪心解码的逐步文本（shards），潜空间的轨迹没有存。所以要在 GPU 上重放链（编辑器作用于编码），每步换成 beam 4 或采样解码。
  - 链本身与解码无关，可以直接复用 `lib9.run_chain` 的逻辑，只改解码函数。
- **参照**：用同一策略解码各状态的干净编码，判定"干净编码能否被该策略复原"。编码都在。
- **GPU 估计**：
  - **T5 month**：C1（8 个 seed，只需前 2–3 步，全失败即可停）加 C3-U4（7 个 seed）加 RRR-16，三条路径，2N = 24 步，约 700 个"batch 步"。按 0.91 s × beam 因子约 3 算，约 0.6 h；再加采样约 0.2 h。
  - **BART**：约 0.1–0.2 h。
  - **合计**：加上载入模型与干净参照，约 1–2 GPU h。
- **要先定的事**：
  - 用 v5 L 的 confirm5，还是 v9 S 的 confirm7，或两者都用？表 1 用的是 confirm5，S 的 seed 用的是 confirm7。
  - T5Gemma 的 beam search 是否沿用同一个对话模板与结束判定。

## DX(a)：用等权读出与线性探针重算 D（CPU）

- **已有的输入**：
  - `composability_mechanisms_v9/results/pb_main_{bart,t5}.json.gz`。v10 PB 在锁定前生成，对每个格子、路径、world 与步存了 `probe`（v9 A.5 的探针）、`equal`（等权谐波读出）和 `nn_full`。
  - DA 的 198 个格子（`composability_mechanisms_v4/results/predictions.json` 中的 `L/cells`、plus 路径、带 D）在 PB 里**全部都有**（已核对，198/198）。
- **还要的**：第 1 步的解码状态。v5 L 的 shards（`composability_mechanisms_v4/results/shards_L_<bb>_<d>.tar.xz`）逐 world 存了 `decoded_state`，解压即可。
- **计算**：D_probe 与 D_equal = 第 1 步读出 ≠ 解码状态的 world 比例。再用 da.py 同样的规则统计检出、误报与误放。
- **代价**：CPU，几分钟。不需要 GPU。

## DX(b)：重编码距离 D_re（不用读出、不用状态集合）

- **定义**（草案）：D_re = ‖h′_slot − E(dec(h′))_slot‖ / 相邻状态在槽位上的间距。
- **需要**：
  - **第 1 步编辑后的 h′**：用编辑器检查点（同 DS；DA 格子的检查点都列在 `lib9.existing_editors` 与 `NEW_EDITORS` 中，文件都在）作用于 confirm5 编码，重算即可。闭式算子 RRR-r、FF-r 与手术 F_S 的网格没有存成文件：基础 RRR 有 `*_rrr_<d>_natural_base.pt`，网格可用 `lib5.fit_rrr4` 与 `solve_ff` 从 train 编码确定性地重拟合，CPU 即可。
  - **dec(h′)**：第 1 步的解码文本在 v5 L 的 shards 里（`text` 字段），不需要重新解码。
  - **E(dec(h′))**：每个 world 做一次编码器前向。
  - **阈值**：要在 dev 上定，所以需要 dev 上第 1 步的解码（每格约 32 个 world，很少）。
- **要先定的事**：解码文本与目标句的分词长度不同时，槽位位置会错开。可以选：
  - 按状态词所在的 token 重新定位；
  - 只用与源句等长的 world，并报告剔除比例。

  锁定前必须写死其中一种。
- **GPU 估计**：198 个格子 × 160 个 world，约 3.2 万次编码器前向，外加 dev。BART 几分钟；T5 编码器约 2B 参数，也不到半小时。约 0.2–0.5 GPU h。

## SC：用编辑器自己的解码作状态目标（sg(E(ŷ))）

- **需要**：train 编码（都在），以及新的训练循环：每个展开步先贪心解码 ŷ，再编码 E(ŷ)，停梯度后作 L2 目标。现有的 `lib9.train_unrolled` 只支持金标准编码作目标，要改写。
- **规模**（处理稿）：3 个组合（BART weekday、BART month、T5 month）× 3 个 seed，外加确认链。
- **GPU 估计**：
  - 现有 C3-U4 的训练时间是 BART 1–4 分钟、T5 23–29 分钟。SC 在每次更新里还要对每个展开步做一次贪心解码和一次编码，平均约 2.5 步 × 4 个 micro-batch。
  - BART 每个编辑器估计 0.3–0.5 h，T5 每个 1.5–3 h。9 个编辑器共约 5–10 h，加上可能的重训与确认链（约 0.5 h），总计约 6–12 GPU h。
  - 建议先用 50 次更新试跑计时，再定预算。
- **风险**：训练初期 ŷ 多半就是目标句（C1 式写入第 1 步就能解码对），这时 E(ŷ) 等于金标准编码，SC 与 C3-U4 难以区分；分歧只出现在解码出错的步上。锁定前应在 dev 上报告 ŷ ≠ 金标准的比例。

## SP9：9B month 各平面的振幅（可选，探索性）

- **数据**：`composability_mechanisms_v7/local/t5_9b_month_{train,dev,confirm7}_t0_s{0..11}.pt` 与 `planes_t5_9b_month.pt`，都在。
- **代价**：CPU，几分钟。

## 结论

- DX(a) 与 SP9 现在就能在 CPU 上做，不需要新数据。
- DS 与 DX(b) 所需的检查点与编码都在，只是潜空间链要重放；GPU 合计约 2 小时以内。
- SC 是唯一需要新训练的单元，代价与不确定性都最大（6–12 GPU h），而且有"目标与金标准几乎相同"的风险，建议先在 dev 上试跑再决定。
