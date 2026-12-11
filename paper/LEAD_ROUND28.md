# 第 28 轮：接入 E1、E2，正文开始按 R8 改写（负责人，2026-12-11）

- **起点**：`lead/round27`（a25a318）。
- **合并**：`cc/round27` 的第一批（f9d5cdc：B95、E2、E1/Gemma 2 2B）。E3 还在 GPU 上跑，后续提交以后再合并。
- **本轮分支**：`lead/round28`。

## 1. 核对

**E2**（`e2_verdicts.json`）：
- 24 个编辑器的 R_1、R_2、R_2N（plus/minus/alt）和 D 与报告一致。
- 我按锁定规则（protocol_E2.json 的 rule）重新给每个种子分类、给每格判定，结果与报告逐个一致：
  - C1-P：BART 两格 mixed，T5Gemma weekday H-P-none、month mixed；
  - C1-R：四格都是 H-P-none。
- 子空间：S 的维数为 N−1，世界去中心后的方差占比 0.989–0.995；R 与 S 的主角在 77.5°–89.8° 之间。

**E1**（`e1_run_gemma.json.gz`）：从逐世界的 PREV 答案独立重算 U_k、R_k、回显与读源的比例，与 `e1_verdicts_gemma.json` 逐个一致。
- S-RRR-(N−1)：两个方向、两个领域的 U_1、U_2N 和轨迹份额都是 1.00。
- C1：U_1 为 0.09–0.16（weekday plus）和 0（month plus）。正向第 1 步的回显比例为 0.36–0.67 与 0.93–0.99，读源最多 0.11。
- C3-U4：U_1 = 1.00（month 有一个种子在 2N 处的轨迹份额为 0.81）。
- C1-P：U_1 为 0.11–0.54，R_2N 为 0。
- S-RRR-(N−2)：U_1 = 1.00，U_2N 为 0.51 和 0.29，U_{2N−1} ≤ 0.17，轨迹份额为 0。
- U5 与预期相反，是锁定规则本身的问题：k = 2N 时编辑后的状态与起点相同，忽略编辑的模型也会被算作答对。这一点在正文和附录中照实写明，判定按锁定的记录。

**E1 的前置检查**（`e1_prep_gemma.json`）：
- 三种提示到槽位为止，以及之后整句（首个差异在槽位后第 19 个 token），token id 都相同。
- month 在第 10 层，COPY 与 PREV 槽位残差的最大绝对差为 0.5，属于 bf16 的数值差，附录写为"up to bf16 rounding"。
- 门槛与 oracle 换层在 224/384 个开发世界上都是 1.00。

**B95**：两级区间已核（`numbers.tex` 中的 CLseventytwoTwoLevel*）。

**匿名检查的 "Tian"**：出自 Coconut（hao2024coconut）的作者 Tian, Y.，是他人的工作，不需要处理。

## 2. 对第 27 轮第一批 7 个问题的决定

1. **第二个 E1 模型**：要做。Qwen3 32B weekday，E3 释放 GPU 后进行；门槛不过则换 Gemma 3 12B weekday。
   - 只训 S-RRR 与 C1、C3-U4，C1-P 不再训。
   - 锁定规则吸取 U5 的教训，见 B101。
2. **amp_profile.json**：用当前脚本重生成（CPU）。核对幅度数据逐位不变后提交，使 json 的 note 与脚本一致；数据若有变化则先报告。
3. **表 1 与 table1_more 的表注**：我已改。
   - 表 1 写明"over seeds, then worlds, where a row pools seeds"；
   - table1_more 的表注补上 oracle-indexed 一行。
4. **latent 与 naive 一致率两行**：改用两级区间，与表 1 的其他合并行一致。锁定时的 L1 区间（按世界聚类）保留在附录 seed-ci 中，并在表注里说明。
5. **E3 的 C3-U4 种子数**：T5Gemma 共 4 个，接受。
6. **未准入的编辑器照常评估**：符合锁定规则，附录已写明。
7. **tmp_obj**：仍待用户决定。

## 3. 结果的意义与论文的调整

**E1 是 R8 要的"意义"证据。** 句子在前、请求在后，同一个槽位残差既可以用于复述，也可以用于"说出前一天"。
- 状态写入可用：S-RRR 在 2N 步里每一步都答对，C3-U4 的 U_1 = 1.00。
- C1 的写入让模型复述出目标，却答不出前一天（U_1 ≤ 0.16），多半直接说出被复述的那个词。
- 也就是说，指令是"说出这个词"，不是"处在这个状态"。
- 这个检验不需要干净编码。第 5 节"What to check"已补上"问一个关于被编辑属性的问题"，并写明它与 D 一样只对它问到的那一步有效：S-RRR-(N−2) 第一步可用，但链不成立。

**E2 修正了论文的普遍性论断。**
- C1-P 在 BART 上学会了第一步，读出也读为下一状态（D ≤ 0.05），所以它写的不是指令，但链照样断（R_2 为 0.14–0.76，R_2N = 0）。
- 论断因此改为：从恒等出发、只用解码目标的编辑器，在我们测过的任何形式下都不组合；大多数写指令，限制在状态子空间时朝下一状态写，但链照样断。
- 摘要、引言、第 3 节、第 5 节（D 也放过 C1-P）、第 7 节、结论都已相应修改。
- 这比原来"写指令"的论断更强：唯一不写指令的形式也不组合，说明问题在一步目标本身。

## 4. 负责人本轮的修改

**台账**：
- 新增 `scripts/derived_r28.py`（28 个键，从 E1 的逐世界记录与 E2 的编辑器表计算），在 build_claims 中注册；
- claim_map 新增 CL81（E2，10 个宏）、CL82（E1，18 个宏）。区间用普通舍入，界值宏按方向舍入。

**正文**：
- **摘要**：
  - "trained from the identity"；
  - 新增 E1 一句（"a decoder-only model asked about the edited attribute then mostly names the copied word instead of answering from a state"）；
  - 普遍性改为"makes such an editor compose"，补上 C1-P 一句；
  - "the step-1 check"改为"the readout"。
- **引言**：第一个发现段加入 E1 与 E2，补标记 CL81、CL82。
- **第 2 节**：
  - 区间说明改为"按世界；合并种子时先种子后世界"，删去示例数字（CL72 的标记随之移除，附录仍有）；
  - 协议段写明约定："Every result in Sections 3–7 comes from a locked test unless it is labelled exploratory or descriptive"。
- **状态标记**：按 R8 的要求只保留一种标记。正文中所有 "(locked…)" 标签删去，锁定是默认；保留 descriptive/exploratory，以及少数 "against our expectation"。
- **第 3 节**：
  - 新增"An instruction is not a state the model uses"一段（E1）；
  - "Neither form…"改名为"…make it compose"，加入 C1-P/C1-R，并把 warm start 并入；
  - "Why an instruction?"压缩；
  - "Beyond cycles"移到第 7 节；
  - decoder-only 段压缩：读出一致率留在表 2，仍写明"移除的 6 个条件里有 3 个解码后不成立"；
  - B80 的 C1-slot 投影一句移出正文，附录 D.6 仍有，CL79 的标记留在附录。
- **第 4 节**：两段压缩。去掉 BART 交替链的数值和 Spearman ρ，这些在附录仍有。
- **第 5 节**：
  - D 段补上"C1-P 也通过 D 但不组合"；
  - latent 段压缩，去掉 AUC 与精确率两句（附录仍有）；
  - "What to check" 加上用问题检验。
- **第 7、8 节**：加入 E1、E2；第 7 节"Other limits"并入数词一句。

**附录**：在 D.7 之后新增 D.8 "The seventeenth round in full"（`app:v17`），写明 E2 与 E1 的设置、锁定规则、逐项结果，以及 U5 相反的原因。阈值用数字直接写，避免 bound_audit 把阈值宏当作界值。

**表注**：表 1 与 table1_more 的区间说明，table1_more 补 oracle-indexed 一行。

**检查**：
- 本地 xelatex 编译，正文在第 8 页右栏结束，余 10.1 行（预计 tectonic 约 8 行），未定义引用 0；
- bound_audit 违反 0（9 个新宏尚未进 claims.yaml，属正常）；
- 无控制字符。

## 5. Claude Code 第 28 轮任务（继续在 cc/round27 上，或从 lead/round28 开 cc/round28；E3 未完成的部分照原计划继续）

顺序：B100 → B101 → B102 → B103 → B104。B100 已在进行。

**B100 E3**：按 LEAD_ROUND27 的锁定计划完成（`lock27 --unit E3`，提交后再解码），报告每个种子的数值、判定与相反项。

**B101 E1 第二个模型**（GPU，E3 释放后进行）：
- 模型：Qwen3 32B，关闭 thinking，weekday；门槛不过就换 Gemma 3 12B weekday。
- 编辑器：S-RRR-(N−1)、S-RRR-(N−2)、C1-slot、C3-U4-slot（3 个种子，建议 87–89），不训 C1-P。
- 提示、门槛与选层规则同 E1（候选层：ℓ_v、ℓ_v−4、ℓ_v−8）。
- 新的锁定规则（吸取 U5 的教训，k = 2N 时用轨迹份额）：
  - U1'：S-RRR-(N−1) 的 U_1 ≥ 0.90，且轨迹份额 Ū_2N ≥ 0.90（每一步都答对的世界比例）。
  - U2：同 E1。
  - U3：同 E1。
  - U5'：S-RRR-(N−2) 的 Ū_2N ≤ 0.20。
  - 另报告 U_{2N−1}，以及 NEXT 的结果（描述性）。
- 预期：U1'、U2、U3、U5' 都成立。

**B102 第十七轮的表与图**（CPU，只生成，不 \input）：
- `tab:v17-e2`：E2 每个编辑器一行，列为 R_1（plus/minus）、R_2（plus/minus）、R_2N（plus/minus/alt）、D、是否准入、类别；另加每格的判定。
- `tab:v17-e1`：E1 每个编辑器（种子）× 领域 × 方向一行，列为 R_1、R_2N、U_1、U_{2N−1}、Ū_2N、回显与读源比例。
- 图 `fig_use`（单栏，3.3 × 2.3 英寸，8 pt，用 `_style.py`）：Gemma 2 2B 两个领域，横轴 k，纵轴为 U_k 与 R_k（实线与虚线），曲线为 S-RRR-(N−1)、S-RRR-(N−2)、C3-U4（种子中位数）、C1（种子中位数）。PNG 预览放 scratch。我再决定是否放进正文。

**B103 台账**：
- 重新生成：derived_r28 中 CL81、CL82 的 28 个宏；predictions_all 加入第十七轮（E1、E2 的锁定与判定，E3 解码后一并加入）；CLmetaRounds 应变为 17；表 9 重新生成。
- 跑 check.py；bound_audit 违反须为 0，"not in claims.yaml" 须为 0。
- 核对 CL81：BartPROneMin 1.00、BartPDMax 0.05、BartPRtwoLo 0.14、BartPRtwoHi 0.76、PRtwoNMax 0.00、TfivePROneBothMax 0.45、RROneMax 0.71、RCellsNone 4、AngleMin 77.5、AngleMax 89.8。
- 核对 CL82：Layer 10、SRRRUtrajMin 1.00、CthreeUoneMin 1.00、COneROneMin 1.00、COneUoneMax 0.16、COneEchoWdLo/Hi 0.36/0.67、COneEchoMoLo/Hi 0.93/0.99、COneSrcMax 0.12、NtwoUoneMin 1.00、NtwoUtrajMax 0.00、NtwoUtwoNmOneMax 0.17、NtwoUtwoNWd 0.51、NtwoUtwoNMo 0.29、COnePUoneLo/Hi 0.11/0.54、COnePRtwoNMax 0.00。
- latent 与 naive 一致率两行改用两级区间，并在 seed-ci 附录表中保留锁定时的按世界区间。
- amp_profile.json 按第 2 节第 2 条处理。

**B104 编译与检查**：tectonic 编译，跑 submission_check。报告余量、"What this means" 的位置、浮动体位置、未定义引用、overfull、PDF 路径检索与匿名检查。

**不变的约束**：
- 用 sbatch/srun，入口调用 `require_slurm()`，不伪造、不绕过；
- 登录节点不跑任何 Python；
- GPU 同时最多两块，每个作业 `--gres=gpu:1`，CPU 作业用 defq；
- 子代理不装包；
- 不改 sections/*.tex 与 main.tex；
- 不删用户文件；
- 推送用 `git -c push.negotiate=true push`；提交信息末尾带两行署名。
