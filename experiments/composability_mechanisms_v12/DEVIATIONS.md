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
