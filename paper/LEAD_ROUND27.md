# 第 27 轮：回应 R8——三项新实验与改写计划（负责人，2026-12-10）

- **起点**：`lead/round26`（206d18b）。
- **合并**：`cc/round26`（08cf12c，B88–B94），没有改 sections。
- **本轮分支**：`lead/round27`。

## 1. 核对

**B88**：
- 表 2 的 Gemma 2* mo 一行，locked 与 removed 两列都印 "--"。
- 岭回归表的表头与表注已改为 γ_min，λ = 10^rel · tr C/dim（1c991bf）。
- `make_figHP.py` 中有两处 q_k。

**B90**：`remark2_check` 的 27 个宏与我上一轮的独立模拟逐个一致：N = 3…12 的冻结与切开比例，以及圆内起点的比例（0.315、0.967、0.789，N ≥ 8 为 1）。

**R7d 的事实部分**：我从 `latent_replay.json` 重算，全部成立：
- vote 读出在秩 N−1：18 次运行的单向 R_2N（plus/minus 取小）都 ≥ 0.906，其中 Gemma 3 为 0.91–0.95。
- 秩 N−1 以下：只有 T5Gemma month 在 N−3 达到 0.53，其余都 ≤ 0.17。
- 附注 2 的瞬态越界：极限点的最大倍数为 (1+√2)/2 ≈ 1.2071，在 θ = 135° 取到，与 R7d 的 1.21 一致；对基频只在 N = 3 出现。
- 解码器专用模型被预检移除的 7 个条件（`predictions_all.json`）：解码后不成立 4 个，即表 2 的 3 个加上不带控制 token 的 Mistral weekday DO2。因此 p.3 的 24 = 17 + 7，CL37 的英文陈述据此改写。

**B92**：tectonic 余 18.8 行，与我的估计一致。

## 2. 对第 26 轮 7 个问题的决定

1. **p.98 的过时段落**：已改写为"那一轮没能测第二个家族；第十五、十六轮加入了 Gemma 3、Mistral-Small、Qwen3"。
   - **24 对 17**：表 11 改为列出全部 24 个条件（B95.1）；CL37 的英文陈述已改。
2. **表 9 的 sections 列**：调整源文件中的标记，不接受现状。
   - 已补 \claim 标记：CL8（引言）、CL24（第 4 节）、CL38（第 2 节）、CL42（第 3 节）、CL45（D.2）、CL80（D.10）、THEORY（附录 C 两处）；
   - CL28 从第 7 节移到附录 G 的 B6 一项（D.1 已有）。
   - 表 9 重新生成即可。
3. **数学措辞**：全部采纳，已改。
   - 第 4 节改为"draws that plane's coordinates toward a point up to a_k/sin(πk/N)"，说的是极限点；附注 2 补上 θ > π/2 时的瞬态越界，并说明对基频只在 N = 3 出现，最多 (1+√2)/2 倍；
   - 边界改为 "<"；
   - 共享映射加上"Given Ω / If Ω exists"；
   - (i) 补上"A_k、B_k 在 S 中，一般位置下构成 S 的基"；
   - 一般位置定义为仿射无关（dim S = N−1）；
   - 第 3 节的"rotates"改为引用附录 C，不再归于命题 1；
   - N = 3 单独说明（命题 2(a) 下每条线都是极小元）；
   - 附注 2 的数字全部改用 CLtheoryRtwo* 宏。
4. **R8 的意义问题**：投稿前加新实验，见第 3 节的 E1–E3，同时在写法上重新定位。
5. **附录 I**：已改为"匿名存档作为补充材料随投稿提供，camera-ready 时公开"。
6. **"give up"还是"cut"**：用 "cut"（第 4 节、D.10、附录 G），与附注 2 一致。真实拟合保留基频 0.55–0.80，正是"保留一条线"的情形。
7. **tmp_obj**：仍待用户决定。

## 3. R8 之后的计划

R8 三位审稿人都给 4 分（weak reject），AC 列出的拒稿理由依次是：
1. 意义：只有单 token 的复述任务，能组合的方法和检查都需要干净编码；
2. 呈现：读起来像台账；
3. 新颖性窄；
4. "learned state writes compose only in part" 的种子层面支持不足；
5. 锁定的证据分量被夸大。

AC 认为，三项中任何一项给出有说服力的结果，都能把论文推到 borderline 或 weak accept。我的安排如下。

**新实验**（关键路径，交给 Claude Code，按优先级）：
- **E2：C1-P**。AC 认为这是最有信息量的单个实验。C1 的目标加上把更新投影到干净码张成（SS-P 的投影），另加一个随机子空间的对照 C1-R。
  - 结果无论哪种都有用：若 C1-P 组合，就得到一个不需要下一状态编码的补救；若不组合，"需要状态目标"的结论更强。
  - C1-R 用来区分"状态子空间"与"低维瓶颈"。
- **E1：用途迁移**（解码器专用模型的上下文状态使用）。
  - 在复述任务上训练的编辑，放到让模型"计算前一天/前一个月"的提示里使用，测试时不需要任何下一状态编码。
  - 回答 AC 的"edited latent feeds further computation"，也回答 r3 的"instruction 与模型接受的离流形输入有何区别"。
- **E3：稳健性扫描**。C1 的学习率扫描，C3-U4 的学习率/步数扫描加种子，回答 r1 与 W-D。

**改写**（我负责，第 28–29 轮，与实验并行）：
- 正文按三个发现组织，只用一个状态标记（描述性结果标 †，锁定为默认，约定在第 2 节写一次，表格保留状态列）；
- 第 2 节加记号框，编辑器用描述性名称；
- 每个论断固定一种计数单位（unit/cell/seed-cell）；
- 读出、冻结检验、命题 3 在使用前定义，或者移出正文；
- 写明正文 Mistral 数字来自哪次运行；
- 摘要和引言等 E1/E2 结果出来后重写：定位为"受控诊断研究"，主张 (a) 指令写入与状态写入的区分及其穷尽的消融，(b) 真实编码达到秩 N−1 阈值，(c) 长链脆弱性；D 作为机制诊断。

**本轮已改的框架性问题**：
- 摘要的"every … that we tested"；
- 计数从摘要和引言中移除，只留在第 2 节；
- 摘要与引言写明"能组合的构造与一步检查都用干净编码，这是受控诊断"；
- 引言写明各轮是自适应规划的。

**时间表**：
- 第 27 轮（Claude Code）：表与台账、E2 锁定并运行、E1 门槛与锁定、E3 锁定；结果分批报告。
- 第 28 轮（我）：接入 E2，改写第 2–3 节。
- 第 29 轮：接入 E1、E3，改写第 4–5 节，重写摘要与引言。
- 第 30 轮：R9 评审，给审稿人提供图的 PNG。
- 1 月上旬：定稿；1 月 14 日摘要，1 月 22 日全文。

## 4. 负责人本轮的修改

**正文**：
- **摘要**：
  - "that we tested and that learned the step"；
  - "flags"改为"diagnoses"；
  - 删去计数，换成"Every construction that composes, and the step-1 check, uses clean encodings of the candidate states … a controlled diagnosis, not a recipe"；
  - 锁定只写一句。
- **引言**：
  - "Protocol and scope"段改为：各轮自适应规划，锁定是自己的，附录列出全部判定与移除的条件，能组合的构造都用干净编码；
  - 补 \claim{CL8}。
- **第 2 节**：补 \claim{CL38}，计数保留在这里。
- **第 3 节**：
  - "rotates every harmonic plane"改为"in the coordinates of its Fourier pair (Section 4; Appendix C)"；
  - 补 \claim{CL42}。
- **第 4 节**：
  - μ 是均值；一般位置定义；"Given Ω"；
  - "draws … toward a point up to"；
  - "cut the fundamental, the plane whose one-step change they reproduce least in 32 of 32 fits"；
  - "8 of the 14 measured combinations"；
  - 补 \claim{CL24}。
- **第 7 节**：去掉 CL28 的标记。

**附录**：
- **附录 C**：
  - 命题 1 定义一般位置；
  - Two consequences (i) 补上 S 的基，(ii) 加"If Ω exists"；
  - 附注 2 补瞬态越界，数值改用宏，"<"，加 N = 3 的说明，并加 \claim{THEORY}；
  - "As a check" 前加 \claim{THEORY}。
- **D.10**：
  - "cut"；补 \claim{CL80}；
  - 新增 vote 读出一句：18 次运行在 N−1 全部组合（≥ 0.90；Gemma 3 为 0.91–0.95）；N−1 以下除 T5Gemma month 的 N−3（0.53）外都 ≤ 0.17。
- **其余附录**：
  - D.6 的"two external reviews"改为"three open questions"；
  - D.2 补 \claim{CL45}；
  - 附录 G 改"cut"，B6 补 \claim{CL28}；
  - 附录 I 写明匿名存档随投稿提供。

**台账**：
- 新增 `scripts/derived_r27.py`（6 个键：vote 读出），并已注册；
- CL76 新增 6 个宏，英文陈述改为两种读出分开说；
- 更新 CL35（nature 中的 q_k）、CL37（24 = 17 + 7，7 个中有 4 个解码后不成立）、CL38（about half / one in nine / the rest）、THEORY（加上附注 2 的检查）的英文陈述。

**篇幅**：本地 xelatex 余 13.1 行（预计 tectonic 约 11 行）。下两轮的改写会压缩正文，给 E1/E2 腾出位置。

## 5. Claude Code 第 27 轮任务（从 lead/round27 开 cc/round27）

顺序：B95 → B96 → B97 → B98 → B99。B96–B98 是实验，可以交错进行，但每项的锁定都必须先于解码其确认链。结果分批报告：E2 完成、E1 锁定后，就可以先交一次报告，不必等全部做完。GPU 同时最多两块，每个作业 `--gres=gpu:1`。

### B95 表、台账、编译（CPU）

1. **表 11**（removed.tex）：补列解码器专用潜空间预检移除的 7 个条件。分块列出：第十五轮 5 个（含不带控制 token 的 Mistral），第十六轮 2 个。每个条件给出规则、开发集预测值、解码值和是否满足，共 24 个，与 p.3 一致。
2. **表 1**：把 "Readout-indexed steering" 一行移到附录续表 table1_more，并标注 "oracle-indexed: the locked readout picks the vector at each step"。表 1 不再含这一行。
3. **区间**：表 1、表 2 和 table1_more 中跨种子合并的行，主区间改为先抽种子、再抽世界的两级 bootstrap。
   - 闭式行与 0/1 的 CP 行不变。
   - 列出哪些行变了、变了多少；
   - 列出正文中引用跨种子合并区间的学习型编辑器宏，并为每个宏提供两级版本的新宏（只加宏，不改 sections）。
4. **台账**：重新生成（derived_r27、CL76 新宏、CL35/37/38/THEORY 的新陈述、新的 \claim 标记），跑 check.py。
   - 核对 CL76 的 6 个新宏：VoteRuns 18、VoteMin 0.90、VoteGthreeLo 0.91、VoteGthreeHi 0.95、VoteBelowMax 0.53、VoteBelowOtherMax 0.17。
   - bound_audit 须违反 0、"not in claims.yaml" 0。
   - 表 9 按新标记重新生成，报告与上一轮相比 sections 列的变化。
5. **编译**：tectonic 编译，跑 submission_check，报告余量和 "What this means" 的位置。

### B96 E2：C1-P 与 C1-R（编码器–解码器；GPU，先做）

**单元**：
- {BART-base, T5Gemma 2B} × {weekday, month}，新种子 3 个（建议 81–83）。
- 与第十五轮的 C1-slot 相同：作用在槽位，秩 16，从恒等开始（更新初始为 0），每个运算（plus、minus）一个编辑器，AdamW 学习率 10⁻³，600 次更新，一步 CE 目标。
- **C1-P**：更新投影到 SS-P 的 P_S，即训练世界按世界去中心的干净槽位码的前 N−1 个主方向：h_slot ← h_slot + P_S(b + U V h_slot)。
- **C1-R**：同上，但投影到一个固定的随机 N−1 维子空间。每个组合用固定种子生成，与 P_S 同维；报告它与 P_S 的主角。

**测量**（确认世界，与第十五轮 SL 相同的读出与解码）：
- R_1、R_2、D；
- 单向 R_2N（plus、minus）、交替 R_2N；
- 第一步写入到目标码的距离（以弦长计），以及投影前后的读出。

**锁定假设**（每格按种子多数判定，即 3 个种子中 ≥ 2 个满足）：
- H-P-state：单向 R_2N ≥ 0.90（两个方向），且 D ≤ 0.20。
- H-P-instr：R_1 ≥ 0.90，D ≥ 0.50，且 R_2N ≤ 0.50。
- H-P-none：R_1 < 0.50。
- 其余为 mixed。

**预期**：
- C1-P 不设方向性预期。论文的论断"从恒等出发、只用解码目标、学会了这一步的编辑器写的都是指令"在此受检：任何一格出现 H-P-state，都说明这一论断对这种形式不成立，这本身就是一个补救。
- C1-R 预期为 H-P-instr 或 H-P-none，在每一格都不是 H-P-state。

要求：锁定文件（预测、阈值、规则、源码 SHA-256）先于解码确认链提交。

### B97 E1：用途迁移（解码器专用；GPU）

**模型**：
- 先做 Gemma 2 2B（与第九、十五轮相同的 it 模型），weekday 与 month 两个领域。
- 预算允许时再做第二个模型的 weekday：Qwen3 32B（关闭 thinking）；它通不过门槛则换 Gemma 3 12B。

**提示**（模型自己的对话模板，用户消息如下，加生成提示；句子 S 在前，所以到槽位 token 为止的前缀在三种提示中完全相同。须用 token id 逐个核对，并报告）：
- COPY："{S}\n\nRepeat the sentence above exactly." 期望输出 S。
- PREV："{S}\n\nWhich {day of the week | month} comes right before the one in the sentence above? Answer with one word." 期望输出 pred(x)。答案取输出中的第一个状态词。
- NEXT（描述性）：同上，换成 "right after"。

**门槛**（开发世界，未编辑）：COPY 完全匹配 ≥ 0.95，PREV 准确率 ≥ 0.90。

**层的选择**（开发世界，先于锁定）：
- 候选层：该模型原来的层 ℓ_v，以及 ℓ_v − 4、ℓ_v − 8。
- 在槽位把第 ℓ 层的残差换成同一世界中 x+1 的干净槽位码（oracle patch）。
- 要求 COPY 输出 x+1 的句子 ≥ 0.95，且 PREV 回答 pred(x+1) = x ≥ 0.90。
- 取通过两项检查的最深一层；都不通过就报告并停下。

**编辑器**：在 COPY 的第 ℓ 层槽位、训练世界上拟合或训练，plus 与 minus 各一个，超参与第十五、十六轮的解码器专用编辑器相同。
- S-RRR-(N−1) 与 S-RRR-(N−2)：闭式。
- C3-U4-slot：状态目标，3 个种子。
- C1-slot：COPY 上的一步解码目标，从恒等开始，3 个种子。
- C1-P：同 B96，3 个种子。

**评估**（确认世界）：
- 对 k = 1…2N（plus；S-RRR 加 minus），把槽位第 ℓ 层换成 h_k = T^k(h_0)，分别解码 COPY 与 PREV。
- 记录：
  - R_k；
  - U_k：PREV 回答 pred(x₀+k) 的比例；
  - 回答 pred(x₀) 的比例（读源）；
  - 回答 x₀+k 的比例（回显被复述的目标）；
  - 其他。
- 另报告逐世界的 U_k 与 R_k 一致率，以及 D。

**锁定假设**（每个模型–领域格；训练型编辑器按种子多数判定）：
- U1（S-RRR-(N−1)）：U_1 ≥ 0.90，且 U_2N ≥ 0.90。预期成立。
- U2（C1-slot，只计 R_1 ≥ 0.90 的种子）：U_1 ≤ 0.20。预期成立。占多数的错误答案是读源还是回显，作描述性报告。
- U3（C3-U4-slot）：U_1 ≥ 0.90。预期成立。U_k 与 R_k 随 k 的关系作描述性报告。
- U4（C1-P）：判定同 B96，另加 U_1。不设方向性预期。
- U5（S-RRR-(N−2)）：U_2N ≤ 0.20。预期成立。

**说明**：PREV 能把三种情形分开。状态写入给 pred(x₀+1) = x₀；回显给 x₀+1；读源给 x₀−1。NEXT 会把回显与读源混在一起，所以只作描述性报告。

### B98 E3：稳健性扫描（GPU，排在 E2、E1 之后）

- **C1-LR**：
  - 表 1 的 C1（全 token），学习率 ×{0.1, 0.3, 3, 10}；BART-base 与 T5Gemma 的 month；3 个种子。
  - 锁定假设：凡学会第一步（R_1 ≥ 0.90）的种子，D ≥ 0.50 且 R_2 ≤ 0.10。预期成立。
- **C3-U4 扫描**：
  - 学习率 ×{0.3, 3}，以及更新步数 ×3；BART-base 与 T5Gemma 的 month；3 个种子。另在默认设置下加种子 4、5。
  - 报告每个种子的单向（plus、minus）R_2N、交替 R_2N 与交替 R_4N。
  - 不设方向性预期。若某个设置在所有种子、所有路径上都组合，正文"compose only in part"须收窄。
- 锁定同样先于解码确认链。

### B99 报告

每批结果给出：锁定提交、门槛与层的选择结果、每格每种子的数值、按锁定规则得到的判定，以及与预期相反的判定。图的预览 PNG 放 scratch。

**不变的约束**：
- 用 sbatch/srun，入口调用 `require_slurm()`，不伪造、不绕过；
- 登录节点不跑任何 Python，提交命令前先自查；
- GPU 同时最多两块；
- 子代理不装包；
- 不改 sections/*.tex 与 main.tex；
- 不删用户文件；
- 推送用 `git -c push.negotiate=true push`；提交信息末尾带两行署名。
