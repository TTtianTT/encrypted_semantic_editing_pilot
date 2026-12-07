# v13（composability_mechanisms_v12）偏离与说明

1. **目录与代码来源**：
   - lib11.py、lib12.py、symutil.py、sym5_*.py、gpu_guard.sh 从 composability_mechanisms_v11 原样复制；
   - lib13.py 只加本轮的常量与函数；
   - 复用 v12 的 run_chain12、cell_summary、wl_shares、ws_verdict（ws13_chains.py）与 mp_screen.resolve（lc.py）。复用时只把 month 的 24 步换成该领域的 2N。
2. **LC 的第 1–2N 步**：选择重新解码，并与原轮次的逐 world 记录核对（PLAN 允许两种做法）。不一致的 world 在 lc_<bb>.json 中列出。
3. **LC 的 --check 需要 GPU**：
   - v1、v3–v9 的编辑器读取函数在 CUDA 上构造模块，在 defq 上有 130 个单元无法载入；
   - 因此 --check 改在 GPU 作业中运行，只载入、不做前向计算。
4. **LC 单元名**：闭式 RRR-16 的单元名写作 RRR16，原 editor 字段为 "RRR16 (F_empty, base operator)"，含空格。
5. **多步 GPU 作业**：新增 job_seq.slurm，在同一个 gpu:1 的分配内依次 srun 多个入口（冒烟测试与预检）。单步失败只记 "=== FAILED"，不中断后续步骤。
6. **T5Gemma 的训练时间**：
   - unrolled 编辑器（WS-C3U4、WS-PCU4，1200 次更新）每个 21–27 分钟；
   - 锁定前 GPU 合计 4.73 小时（训练约 4.6 小时），高于 PLAN 第 3 节估计的 2–3 小时。
   - T5Gemma WS-C3U4 weekday s61 另开一个作业（77311）并行训练；77305 到 s61 时因记录已存在而跳过。
   - 详见 PRELOCK_REPORT.md 的预算部分。
7. **LC 中 v1 单元的已存逐 world 记录**：
   - symmetry_composability_v1 的 shard 命名为 `chain_<d>_C3_s<seed>_<path>_from_start_*.jsonl`，不带骨干与文本标记；lc.py 的 stored_records 已按此读取。
   - 18 个 v1 单元都有 160 个 world 的逐步记录；world_id 与 confirm 一致，第 2N 步的比率与已存 R_2N 相同。
8. **冒烟测试的输出**：
   - 在 local/smoke/ 下，不入库；lock13.py 记录其哈希。
   - LC 冒烟用 bart_month_n9_C3U4_s46_minus：前 8 个 confirm7 world，24 步（= 2N），与已存记录逐 world 一致，0 处不一致。这 8 个 world 的结果此前已知。
9. **区分力预检与第 1 节的澄清**（PLAN v13 第 5 节第 4 项）：
   - 锁定前的区分力预检（ws13_precheck.py）在 32 个 dev world 上，对全部 24 个新编辑器做了潜空间模拟（第 3 节第 1 步允许）；
   - WSS 在确认集 confirm5 上的预测没有计算；
   - 因此第 1 节"锁定前不得计算新编辑器的潜空间预测"只指确认集。
10. **新增描述性单元 WSC-ref 与 ALT**（PLAN v13 第 5 节第 3、7 项；不是锁定检验）：
    - 代码在 desc13.py。按第 5 节第 8 项，锁定后在 WSS 之后跑 WSC-ref，在 RC 之后跑 ALT。
    - **WSC-ref**：
      - 对象是表 1 C3-U4 行所用的第五轮编辑器（BART-base C3U4v4 s42–44、T5Gemma C3U4n s42–43，month）。第五轮没有同配方的 weekday C3-U4 编辑器。
      - 第五轮的 confirm5 month world 文件就是 v13 读的 confirm5，160 个 world 都有三条路径的逐 world 记录，所以全部重用，不解码。
      - 锁定前核对重用条件时，我读过这些记录第 24 步的值，交替链为：
        - BART 0.838、0.963、1.00；
        - T5Gemma 0.019、0.131。
      - 这些都是第五轮的已有结果，与负责人在第 5 节第 3 项列出的数值属于同一类。
    - **ALT**：
      - 对象是 LC 状态监督单元的编辑器，每个（骨干，领域，轮次，编辑器，seed，确认集）一个。
      - 有覆盖全部 world 与第 1–2N 步的交替链逐 world 记录就重用，没有就按 LC 的链在原确认集上解码。
      - 锁定前只清点记录覆盖（results/alt_inventory.json），不读数值。
    - 清点结果：89 个 seed-格子，80 个重用，9 个解码。
      - 需要解码的 9 个是 v1 的 C3（compass、egoside、weekday 各 3 个 seed）。
      - v1 存的交替链从状态 0 出发（`alternating_from_0`），不是从各 world 的起点出发，不是同一条链，所以不重用。
      - 解码估计约 0.01 GPU 小时。
    - 重用前另核对已存交替链第 1 步是 plus、第 2 步是 minus（记录中有 operation 字段时）。

## 锁定后

11. **运行顺序与两张卡的并行**：
    - 第 5 节第 8 项规定的顺序，按"预算不够时从后往前删"的优先级执行。
    - 实际调度用两张卡：
      - G13-0 两个骨干并行；
      - WS 链两个骨干并行；
      - BART 的 WS 链比 T5Gemma 早完成约 25 分钟，这段时间 BART 的卡先开始 LC BART。
    - WSS 要等两个骨干的 WS 结果，WSC-ref 只读第五轮的记录（defq），两者都在 LC 结束之前完成。
    - 没有任何单元因此改变定义或数据。
12. **LC BART 在 -mt 领域中断一次（作业 77364）**：
    - 原因：sym5_evaluator 的多模板打分读取与它同目录的 data/templates_mt.json，本轮目录没有这个文件。
      - LC 的 --check 不打分，冒烟测试用的是 month，所以锁定前没有暴露。
    - 处理：
      - 把第五轮的 data/templates_mt.json 原样复制到本轮 data/。composability_mechanisms_v4、v5、v6 的三份 sha256 相同，都是 d94524dd…；
      - 评估代码不改；
      - 重新提交 LC BART。已完成的 67 个单元的结果已逐单元写入 lc_bart.json，不重跑；中断的单元从头重跑。
