# v10 偏差与操作化记录（composability_mechanisms_v9）

都在锁定前记录。标"需负责人确认"的，锁定前会随预测清单一起交负责人确认。

1. **ORD 的模板（2026-12-03，锁定前）**
   - PLAN 举的例句（如 "There are {n} apples on the table."）在 n = one 时主谓不一致（"There are one apples"）。BART 复述时可能改正语法，这会把一致性问题和重建闸门混在一起。
   - 改用五个对所有数词都合语法的模板，统一为 "… {n} of the {noun} …" 的形式：
     - She counted {n} of the {noun} on the table.
     - He bought {n} of the {noun} yesterday.
     - We need {n} of the {noun} for the meeting.
     - They kept {n} of the {noun} in the garage.
     - The box holds {n} of the {noun}.
   - 名词共 64 个（复数形式），按名词划分 train 20 / dev 8 / confirm 36，对应 100 / 40 / 180 个 world。三个集合不共享 world，也不共享名词。
   - 每个 world 固定一个加一起点（1–6，即状态 0–5）和一个减一起点（7–12，即状态 6–11），两组起点按固定置换均衡分配。
   - 闸门结果：
     - 分词：两种分词器下，每个 world 的 12 个变体都只在槽位这一个 token 上不同，没有移除任何模板或名词（`results/ord_audit.json`）。
     - 重建：dev 上 BART 与 T5Gemma 都是 480/480，train 都是 1200/1200（`results/ord_gate_<bb>.json`）。

2. **TF 的 β 选择与目标函数细节（锁定前；需负责人确认）**
   - **β 的选择**：每个（目标函数，骨干，领域）组合单独选，只用 seed 50。对 β ∈ {0.1, 1, 10} 各训练一个编辑器，取 dev 第 1 步解码成功率（加一与减一合并）≥ 0.90 的最大 β。选择时不解码多步链。
     - seed 50 在选中 β 下训练出的编辑器就是它的正式编辑器；seed 51、52 在同一 β 下训练。
     - 没有任何 β 达到 0.90 时，取 β = 0.1，并报告该组合"没学会目标"。
   - **闭合项与逆项的归一化**：与 C3 的 L2 相同，用相邻状态规范编码之间的平均一步 token MSE（`l2_scales`）归一化。这只决定 β 的量纲。
   - **TFcyc**：每次更新交替使用加一或减一（与 C1 相同），损失为该操作的一步 CE 加上 β·closure(该操作)。
   - **TFinv**：每次更新交替计算一步 CE，逆项按 PLAN 的写法取两项之和：β·(‖T₋(T₊h) − h‖² + ‖T₊(T₋h) − h‖²)。
   - **TFcycU**：路径的抽样同 C1-U4。闭合项取加一、减一两项的平均。
   - **更新次数**：TFcyc 与 TFinv 为 600 次，TFcycU 为 1200 次。准入不过时，按 v9 B4 的规则用两倍更新次数重训一次。

3. **RK 的 confirm 集与 RK-world（锁定前；需负责人确认）**
   - **confirm 集**：模板 0 沿用已有的 confirm 集。weekday 与 month 用 confirm7（与 v9 相同）；hour 与 compass8 没有 v6、v7 的 confirm 集，用 v5 的 confirm5。
     - 因此 RK-full 在 hour、compass8 上与 v5 L 网格相同秩的结果，是在同一批 world 上重新拟合、重新解码的，不是新 world。
     - 新的检验对象是 RK-slot 与 RK-world。
   - **RK-world 的拟合**：在每个 confirm world 自己的 N 个干净槽位编码上拟合（这些编码只做过编码，从未解码）。
     - 用 fit.solve 的白化 RRR，相对岭参数固定为 1e-6，在该 world 中心化编码张成的子空间内求解。代数上等同于 fit.solve 的解。
     - 秩 ≥ N−1 时，过 N 个点的仿射映射已经精确，所以 RK-world 只拟合秩 N−3、N−2、N−1。
   - **RK-full 与 RK-slot**：在每个网格秩上都拟合，用 v4 的程序（内层划分选岭参数，然后在全部 train 上重拟合）。

4. **R_1、R_2、D 在哪条路径上计算（锁定前；需负责人确认）**
   - CV 与 ORD 的 C1：R_1、R_2、D 取加一路径与减一路径的平均。原因是 CV 的假设说的是"从每个状态"，不只是加一方向。
   - TF 与 RK：用单向加一路径（与 v9 相同）。
   - CV 与 ORD 都另外报告每条路径各自的值，CV 还报告按起点分开的 R_1。

5. **RK 的基频预测：ρ 在锁定前就已算出（需负责人确认）**
   - ρ_k(r) 由 train 上的拟合直接算出，不需要解码，所以 `rk_fit.py` 在锁定前就已写入 `results/rk_stats_<bb>.json`。我没有看过 ρ 的数值。
   - 锁定后才确定的，只有"哪些格子要判定"（RK-full 的 r* > N−1）。
   - 两种做法，请负责人选：
     - 保持确认性，判定格子由锁定后的 RK-full 结果决定；
     - 把这条预测降为描述性。

6. **seed 50–52 的复用（锁定前；只是知会）**
   - v8 的自然文本与 9B 编辑器也用过 seed 50–52，但它们属于不同的目标函数、骨干和领域。
   - seed 登记按数据顺序哈希断言没有冲突（`seed_registry.json`）。PLAN 第 2 节写的"不与 42–49 重合"同样成立。

7. **lib10 的导入修正（锁定前）**
   - 从 lib9 复制过来的 `files()` 与 `chain_records()` 仍写着 `import lib9`。已改为 `import lib10`。
   - 修改发生在任何 v10 链解码之前。当时正在运行的训练作业不写分片，不受影响。

8. **PB 的总体与 dev 链（锁定前）**
   - **P_main**：v5 L 的全部非 CE 格子，CE 格子单独列出。按 v5 的 `l_cells` 重建，使用当时的拟合与编辑器。
   - **自然文本**：v8 N 的格子（confirm8）。dev 链用 month-nat 的 dev，共 120 个 world。
   - **9B**：v8 G 的格子（confirm7）。
   - **dev 链基线**：每格用该领域全部 dev world，模板 0 的领域为 32 个，自然文本为 120 个。
   - **线性探针**：在 train world 的干净槽位编码上训练，使用 v9 A.5 的 `probe`。
   - **全序列最近邻**：在全部有效 token 上与同一 world 的干净编码比较，取距离最小的状态。

9. **pb.py 的 dev 链速率（锁定前）**
   - `lib10.dev_chain` 每步返回 `rate()` 的字典（n、k、rate、ci95），pb.py 原来把它当作数值用，冒烟测试（作业 75320）因此失败。
   - 已改为只取 `rate`。修改在任何 PB 正式输出之前，冒烟测试重跑通过（作业 75346）。

10. **没通过准入的 TF seed 不进入 confirm 链（锁定前；需负责人确认）**
    - 按 PLAN 的准入规则，没通过准入的 seed 记为"没学会目标"，`cells10` 只把通过准入的 seed 放进 confirm 链。
    - 涉及的 seed：
      - BART 的 TFcycU：weekday 与 month 各 0/3 通过；
      - T5 的 TFcycU month：1/3 通过，s51、s52 没通过。
    - 它们的 dev 值都记在 `results/train10_*_TF.json` 和 `results/prelock_review.json`，并按设计规则 6 写入报告。
    - 另一种做法：把这 8 个编辑器也跑 confirm 链，只作描述性报告。代价约为 BART 6 格、T5 2 格。请负责人选。

11. **dev 模拟里 CV、TF、ORD-C1 的潜空间成功率为 0（只记录）**
    - sim10 的 R_k 用锁定读出（投票模型，或最近的干净槽位编码）判断成功。对写入指令而不写入目标状态的编辑器，读出与解码后的状态本来就会不同，所以潜空间成功率为 0 是预期内的，相当于 D 接近 1。
    - 基算子 RRR-16、RK、ORD-C3U4 的潜空间成功率都在 0.9 到 1.0，说明模拟本身没有问题。
    - T5 的 ORD RRR-16 和 RRR-11 在 dev 模拟里 R_6 = 0。按修订后的设计规则 1，这些值只记录，任何条件都不因此移除或降级。

12. **负责人对 PRELOCK_REVIEW 第 5 节的决定（2026-12-04；原文见 `data/lead_confirmation.json`）**
    - **β（DEVIATIONS 2）**：同意现有规则与选出的 β。补充闭合残差（`tf_resid.py`）：
      - 锁定前在 dev 上为每个 TF 编辑器计算两种残差（TFinv 为逆残差）：
        - 损失单位：即 `train_tf` 中归一化的闭合项；
        - 相对残差：‖残差‖ / ‖T(h) − h‖ 的中位数，加一与减一合并。
      - 结果写入锁定记录。格子级取通过准入的编辑器的中位数之中位数，> 0.5 的格子判定照常，但标注"闭合没有达到"。
      - 锁定后在 confirm 上再报告一次。
      - 只有 1 个 seed 通过准入的格子标为"单 seed"。
    - **RK 的 confirm 划分（DEVIATIONS 3）**：同意。报告中写明：hour 和 compass8 上 RK-full 的结果是在 v5 同一批 world 上重新拟合、重新解码的。
    - **RK_fund（DEVIATIONS 5）**：选 (a)，保持确认性。
      - `rk_stats_<bb>.json` 的 SHA256 写入锁定记录。
      - 锁定后的分析之前不读取 ρ 的数值。
    - **没通过准入的 TF seed（DEVIATIONS 10）**：选 (b)。8 个编辑器也跑 confirm 链，只作描述性报告，不进入判定。
      - `cells10` 的 TF 单元改为包含全部训练过的编辑器（重训过的取重训后的那个）。
      - `analyze10` 只用通过准入的 seed 判定。
    - **路径（DEVIATIONS 4）**：改为两条路径分别判定。
      - CV、CV-best 与 ORD-C1：一个 seed 要在加一和减一两条路径上都满足条件，才算满足 H-const-instr、H-const-weak 或 ORD_C1；两条路径不一致，该 seed 记为 mixed。
      - 平均值与各条路径的值都照常报告。TF 与 RK 维持只用加一路径。
      - **ORD_C1 的格子级规则**：原规则是看 seed 中位数。按路径判定后，改为 3 个 seed 中至少 2 个满足即成立。这是中位数规则的逐 seed 形式：3 个 seed 的中位数达到阈值，当且仅当至少 2 个 seed 达到。
      - 原来按平均值判定的结果也照常报告（`median_rule_pooled`）。
    - **G10_0 的执行方式**：base 链先跑；`analyze10.py --gate` 写 `results/g10_0.json`；闸门不通过，`chains10.py` 就拒绝运行其他单元。

13. **新增条件 CV-best（负责人 2026-12-04）**
    - 只做 CVc1，两种骨干 × 两个领域。
    - 配置网格：学习率取 C1（1e-3）的 10 倍或 100 倍，更新次数取 C1（600）的 1 倍或 4 倍，共 4 种。
    - 用 seed 50 训练全部 4 种配置。选两条路径 dev 第 1 步解码成功率中较低者最大的那一种，不解码多步链。
    - 并列时取更新次数少的，再取学习率低的。这条并列规则是我补的，负责人的决定里没有写。
    - 在选中的配置上再训练 seed 51、52。没有准入。
    - 假设与判定规则与 CV 完全相同，原 CV 照常保留、照常报告。选出的配置写入锁定记录。
    - **seed 登记**：CV-best 与 CVc1 同 seed 时数据顺序相同，因为只有学习率和更新次数不同，这正是这个对照要比的。登记的过程字符串里含学习率，所以两者不算冲突。

14. **预算（负责人 2026-12-04）**
    - GPU 上限从 32 小时提到 34 小时（`run_ledger.json`）。
    - 到 24 小时时在日志里记一笔，不停下等确认。预计会超过 34 小时时，再停下报告。

15. **锁定后执行中的提交错误（锁定后；不影响任何结果）**
    - 锁定后提交单元链时，参数通过 `sbatch --export=ALL,PHASE=...,ARGS="--units RK,CV,CVbest,TF,ORD"` 传入。sbatch 的 `--export` 以逗号分隔变量，所以 ARGS 在第一个逗号处被截断：
      - 作业 76123（BART）只跑了 RK；
      - 作业 76126（T5）只跑了 CV。
    - 已跑完的链完整有效，因为每个格子的分片相互独立。
    - 缺的单元已补跑，这次把 ARGS 放在环境变量里，用 `--export=ALL` 传入：
      - 作业 76137：BART 的 CV、CV-best、TF、ORD；
      - 作业 76138：T5 的 CV-best、TF、ORD。
    - 因此实际的运行顺序是：
      - BART：base → RK → CV → CV-best → TF → ORD，与锁定的顺序一致；
      - T5：base → RK 与 CV 同时 → CV-best → TF → ORD。
    - 闸门 G10_0 先于所有单元。

16. **HP 补算：到源状态编码的距离与 CV-best（锁定后；负责人 2026-12-04，INTEGRATION_v10 第 8 节；描述性）**
    - 新脚本 `hp_src.py`（GPU，作业 76291、76292，各约 1 分钟），输出 `results/hp_src_<bb>.json`。`hp.py` 与 `results/hp_<bb>.json` 不变。
    - 链与 hp.py 相同：confirm7、模板 0、weekday 与 month、从 world 起点出发的单向加一链，2N 步。
    - 新的量 s_k(t) = ‖P_k(h_t − c_w(x0))‖ / a_k，x0 为 world 的起始状态。d_k(t) 的定义同 hp.py。
    - 对象：C1（v9 S，通过准入）、v10 通过准入的 TF 编辑器（TFcyc、TFcycU、TFinv）、CV-best（seed 50–52，无准入，全部使用）。CV-best 原来不在 HP 里，这次 d_k 与 s_k 都算。
    - 参照值：槽位停在源状态时与金标编码的弦长 2|sin(πkt/N)|（单位半径平面），在同样的 N、k、t 上取中位数。
    - 这是锁定后新增的描述性量，不进入任何判定。

17. **ST 补充（锁定后；INTEGRATION_v10 第 3 节；描述性）**
    - `st.py` 只覆盖表 1 的行（month）。新脚本 `st2.py`（CPU，defq）为论文引用的其他数字补 n 与 world 簇 bootstrap 95% CI（2000 次，seed 3101，与 st.py 相同），输出 `results/st2.json`。
    - 覆盖：v5 C1 的 R_2（month）；自然文本 C1 的 R_1；9B-9B 的 C1 R_1、R_2、C3-U4 与 F_empty 的 R_2N（两个领域）；v9 S 新 seed 45–49 的 C1 R_2 与 C3-U4 R_2N（3 个组合）；Gemma 2 2B weekday 的 SRRR16、C1、C3-U4。
    - v5 L3 的 D 只按格子存了比例（每格 160 个 world），所以 CE 格子 D 的最小值与状态编辑器格子 D 的最大值给 Wilson 区间，并注明不是 bootstrap。
    - 不覆盖：CL2 的写入余弦与探针准确率，v2 只存了中位数，没有逐 world 记录。

18. **DA 训练编辑器子集的过滤错误（锁定后；2026-12-05；负责人 LEAD_ROUND6 第 8.2 节；描述性）**
    - **原因**：`da.py` 第 21 行按方法名前缀排除闭式算子与手术时，把 `P2` 也排除了。但 P2a（C3，6000 次更新）、P2b（L2，600 次）与 P2c（L2，6000 次）是状态监督编辑器：composability_mechanisms_v5/PLAN.md 第 215 行把它们列为状态监督编辑器，数据里的 family 也是 state。
    - **修正**：过滤改为只排除 F、RRR、FF 开头的方法。在 defq 上用 srun 重跑 DA（CPU），得到新的 `results/da.json`。
    - **影响**：
      - 只有 `accept_trained_state` 变化：从 32 格变为 41 格，D ≤ 0.20 的从 32 格变为 41 格，不组合的从 10 格变为 13 格（新增的 3 格都是 P2b），误放率从 0.312 变为 0.317。`examples` 只列前 12 个。
      - 其余字段与源文件哈希都不变。
      - 这是描述性结果，不涉及任何锁定判定。

19. **表 2 的合并值与区间（锁定后；2026-12-05；负责人 LEAD_ROUND7 B7 与 1.5 第 1–2 条；描述性）**
    - **原因**：论文表 2 原来只给各 seed 值的范围。负责人要求每行给合并值、n 与区间，逐 seed 的范围放在括号里。
    - **做法**：新脚本 `st3.py`（CPU，defq，只用已有数据）。
      - 对表 2 的每一行，把全部（world，seed，格子，路径）记录合并，给出合并值与 n。
      - 合并值恰为 0 或 1 时给 Clopper–Pearson 95% 区间（记录按独立处理，并注明）；其余用 world 簇 bootstrap（2000 次，seed 3101，与 st.py 相同）。
      - 同时保留逐（seed，格子，路径）比率的最小值、最大值与中位数。
      - 第九轮的编辑器只用加一路径；第十轮的用加一与减一两条路径；TFcycU 只用通过准入的 seed。
    - **输出**：`results/st3.json`。逐 world 的分片没有纳入 git，脚本在主检出上运行，结果文件提交到论文分支 `cc/round7`。
    - **影响**：描述性，不涉及任何锁定判定。
