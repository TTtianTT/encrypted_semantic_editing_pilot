# 第 26 轮：R7c 修改、B85 接入、R8 前的收尾（负责人，2026-12-10）

- **起点**：`lead/round25`（4c73853）。
- **合并**：`cc/round25`（70e06ca，B83–B87）。Claude Code 没有改 sections，与我这一侧不冲突。
- **本轮分支**：`lead/round26`。

## 1. 核对

**B83**：
- CL78、CL79 共 16 个宏的印出值与 LEAD_ROUND25 逐个一致。
- table1_more 的 naive 一行与 `latent_l1_v5.json` 一致：BART 0.5829 [0.5764, 0.5892]，n = 38,880。

**B85**：从 `srrr_ridge.json` 中各拟合的 v_k、e_k、d_k、λ 独立重算，结果与报告一致：
- 64 个拟合中，按 e_k v_k/(v_k+λ) 与按 e_k 排序都是先放弃基频（64/64）；
- λ/v₁ 在 9·10⁻⁸ 到 2.8·10⁻⁴ 之间；
- 保留平面的最小 γ_k = v_k/(v_k+λ) 为 0.99887，出现在 Gemma 3 month；
- 让另一平面排到基频之前所需的最小 λ/v₁ 为 0.183，出现在 Mistral weekday；与实际 λ 的最小倍数约 4,000，出现在 Gemma 2 month；
- 秩 N−2 的 32 个真实拟合中，输出张成保留最少的平面都是基频：ρ₁ 为 0.55–0.80，其余平面都 ≥ 0.91。
- 我核对了 `fit_srrr_X`：它对更新量 X_next − X 做岭回归，算子为 h + h·L·R + b，所以保留平面的每步作用是 (1−γ)I + γΩ。附录 G 的滞后与收缩公式按这个形式推导，见第 3 节。

**R7c 的事实部分逐条核对**：
- **潜空间重放**（`latent_replay.json`）：
  - 用最近码读出时，N−2 与 N−3 处处失败（≤ 0.17）；N−1 除 Gemma 3 外都是 1.00。
  - 用 vote 读出时，Gemma 3 在 N−1 为 0.91–0.95；在 N−3 最高为 0.53–0.58。
  - 结论：R7c 第 1 条成立，正文须写明读出方式。
- **CL11**：nature 为 confirmed（v2 A1–A3、v4 S1），所以打乱状态词的 10/10 应标 locked。R7c 第 5 条成立。
- **表 1 的 C3-U4 单元**（`lc2b_*.json`）：
  - 10 个单元到 10N 全部失败，最好的为 0.881，其余 9 个为 0；
  - 首次低于 0.95 的时刻在 1.6 到 7.9 个周期之间。
  - 台账已有 CLsixtyCThreeFail = 10、CLsixtyCThreeMax = 0.88，图 5 图注改用这两个宏。
- **幅度**（`amp_profile.json`）：例外是 T5Gemma compass8（Nyquist 0.654 > 基频 0.508）；并列的是 Gemma 3 month（0.527 对 0.526）。
- **DO3 与"每维均方"的区别**（`analyze15.py`、`lib11.py`）：
  - 锁定的 DO3 在跨世界共享、按 k 依次正交化的平面基上，计算每个平面一步变化的范数均值（按平面，不按维）；
  - 第 4 节"14 of 14"用的是每个世界自己的 Fourier 平面、按维的均方根；
  - 按 B85 的同口径统计，Gemma 3 month 的基频无论按平面还是按维都最小（按维 e₁ = 30,259，e₆ = 102,930）。差异来自平面的构造方式。这一点只作描述，不下因果结论。
- **附注 2**：我用理想码另写了一个模拟（全谐波、等幅、最近码读出、180 条线、每个起点、20N 步），结果与 R7c 完全一致：

  | N | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
  |---|---|---|---|---|---|---|---|---|---|---|
  | 冻结时组合的起点比例 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
  | 切开时组合的（线, 起点）比例 | 0 | 0 | .128 | .328 | .226 | .250 | .294 | .350 | .338 | .361 |

  - N ≥ 8 时，凡 |y₀| ≤ a₁ sin(θ₁/2) 的起点都组合；N = 5–7 时不全组合。

**B86**：本地 xelatex 编译 cc/round25 的状态，余 28.9 行；Claude Code 用 tectonic 测得 26.8 行，两者差约 2 行，与以往一致。

## 2. 对第 25 轮 6 个问题的决定

1. **表 2 的 Gemma 2 month 行**：locked 一列改为 "--"。描述性的行没有锁定检验（B88）。
2. **表 9 的 sections 列**：改为印出的章节号，从 main.aux 自动映射，不手写对照表（B88）。
3. **续表 table1_more 的表注**：我已改，现在列出"the one-step gate of the closed-form base operator"。
4. **tab:srrr-ridge**：已接入附录 G（closed-form operators 段之后）。正文第 4 节与 D.10 也引用了它（CL80）。
5. **submission_check.py 的余量计算**：要修，按 "(limits:" 定位，不依赖 "7)." 的字形（B88）。
6. **fig_write 的图例**：我看了 PDF，一行加面板内的折中清楚，可以接受。

另外：
- 登录节点误带 `python3 -c 1` 的那次已被拦截，记录在案；以后提交前请先自查命令。
- fig6 与仓库版本不一致，需要查清（B91）。

## 3. 负责人本轮的修改

**R7c 论断复核 8 条**：
1. **第 4 节潜空间重放一句**：写明"read by the nearest clean code"，并注明 vote 读出见 D.10。
2. **"14 of 14"**：
   - 写明是"per dimension on each world's own planes, unlike the locked test above"；
   - 最大幅度写明例外是 T5Gemma compass8；
   - 新增一句"The real fits agree: their ridge is negligible (λ ≤ 0.03% of v₁), and at rank N−2 they give up the fundamental in 32 of 32 fits"（CL80）。
   - D.10 写明两种统计的构造差异，岭回归的保留意见改为 B85 的结论。
3. **引言**：一步检查的适用范围改为"every editor that learned the step from the identity on the decoder objective alone"。
4. **第 5 节**：同上。
5. **打乱状态词的 10/10**：改标 locked。
6. **图 5 图注**：改为"All 10 one-way C3-U4 units of Table 1 fail by 10N, the best ending at 0.88 (descriptive)"。
7. **表 2 的 Gemma 2 month 行**：交给 B88。
8. **表 1 表注**的状态说明加上 descriptive。

**审计在两个集合之外的发现**：
- 第 5 节的"non-CE cells"改为"all fifth-round cells but the decoder-trained ones"；
- 表 9 交给 B88。

**R7c 数学复核**：
1. **命题 1**：写明 μ 是 N 个码的均值，所以 Σc̃ = 0。
2. **附注 2**：
   - 公式改写为 cot(θ₁/2)、sin(θ₁/2)，这样把 θ₁ 换成 θ_k 是逐字成立的；
   - 补上收敛比为负或一步到达（N = 4）的说明；"outside … exactly when"；读出项写成 μ_w、c_w；
   - 结论改为：取决于 N、幅度与权重。在全谐波、等幅、等权（最近码）下：冻结时 N ≥ 9 从每个起点都组合、N ≤ 8 从任何起点都不组合（命题 3）；切开时只从部分（线, 起点）组合，N = 5–12 都有，N ≥ 8 时包括极限点在圆内的全部起点，N = 3、4 时一个也没有。
   - 所以 N ≥ 9 时切开的拟合作为算子失败，而冻结的组合；5 ≤ N ≤ 8 时切开反而代价更小。
   - 数值检查暂不引用具体比例，由 B90 进入台账后再补。
3. **附录 G 的岭回归段**：
   - 保留平面的每步作用写成 (1−γ_k)I + γ_k Ω_k；
   - 一阶滞后 (1−γ_k) sin θ_k，半径因子 1 − (1−γ_k)(1−cos θ_k)，在 Nyquist 线上是精确的；
   - 接入 B85 的数字：λ ≤ 0.03% v₁、1−γ ≤ 0.12%、64/64 先放弃基频、λ ≥ 0.18 v₁ 才会改变、秩 N−2 的 ρ₁ 为 0.55–0.80 对其余 ≥ 0.91，32/32；
   - 收缩系数记号由 s 改为 γ，因为 κ 已有他用。
4. **第 4 节**：
   - "共享一个精确映射"改为充要条件（偏移之差张成的空间与 S 只交于 0，正交只是最简单的情形），引用改为附录 C；
   - 附录 C 在命题 1 之后新增"Two consequences"段：(i) 对任意处于一般位置的码，Ω 在每个平面的 Fourier 对坐标下就是旋转 2πk/N，用系数比较给出证明；(ii) 多世界共享映射的充要条件及证明。
5. **第 4 节没有岭回归的保留意见**：同论断第 2 条。
6. **其他**：
   - 正文证明概要改为"若 Ωv = v，则 v = (1/N)Σ Ω^t v，这个平均把每个 c̃(x) 送到 0，故 v = 0，Ω − I 在 S 上单射，rank Δ ≥ dim S"；
   - "advances each plane by 2πk/N"改为"in the coordinates of each harmonic plane's Fourier pair … is the rotation by 2πk/N (Appendix C)"；
   - 距源状态距离的记号 s_k(t) 改为 q_k(t)（C_figures、D_implementation、B_deviations），图 HP 的轴标题交给 B88；
   - "13 of them"写明例外。

**台账**：
- 新增 `scripts/derived_r26.py`（11 个键），在 build_claims 中注册；
- claim_map 新增 CL80（描述性，11 个宏，界值宏按方向舍入）。

**篇幅**：
- 本轮新增约 16 行。
- 我通过以下方式收回了约 8 行：缩短第 4 节新句；在段末只剩一两个词的四处各删几个词；表 1 表注删去刚加的括注（表 1 是通栏表，两栏各省一行）。
- 本地 xelatex 余 20.9 行，预计 tectonic 约 18.8 行。
- "What this means" 一段仍从第 8 页左栏开始。

## 4. Claude Code 第 26 轮任务（从 lead/round26 开 cc/round26；只用 CPU，defq，不加 `--gres`）

顺序：B88 → B89 → B90 → B91 → B92 → B93 → B94。

**B88：生成物的修正**
1. `do_summary.py`：表 2 中描述性的行（Gemma 2* mo）locked 一列印 "--"。
2. `srrr_ridge.py`：表中 s_min 改为 γ_min（表注同改，"smallest (rounded down) v_k/(v_k+λ)"不变）。
3. `make_figHP.py`：第 3–4 行的轴标题 s_k(t) 改为 q_k(t)，与图注和附录 G 一致。其余不变。
4. **表 9（claim 表）的 sections 列**改为印出的章节号：编译后读 main.aux，用各源文件中的 \label 映射到印出的节号或附录号（如 05_state_code → 4，G_analyses → D）。不要手写对照表。各 claim 的状态不变。
5. `submission_check.py`：余量按 "(limits:" 所在行定位，不依赖 "7)." 的字形；并报告 "What this means for latent pipelines." 从哪页哪栏开始。

**B89：台账**
- 重新生成，跑 check.py。核对 CL80 的 11 个新宏：Combos 16、Fits 64、LamPctMax 0.03、GammaPctMax 0.12、FundFirst 64、CritMin 0.18、NtwoFits 32、NtwoDropFund 32、RhoOneLo 0.55、RhoOneHi 0.80、RhoOtherMin 0.91。不一致只报告，不改 derived。
- 重跑 bound_audit，违反须为 0，"macro not in claims.yaml" 也须为 0。

**B90：附注 2 的数值检查进台账**（CPU，理论检查）
- 在现有理论检查脚本中，或新建一个，复现以下检查：
  - 理想码，全谐波，等幅；
  - 读出为最近干净码（等权）；
  - N = 3 … 12；基频上 180 条线 ℓ（角度 0 到 π 等分）；每个起点；plus 方向 20N 步；平局算错。
- 对每个 N 报告：
  - 冻结基频时组合的起点比例；
  - 切开基频（作用 I + P_ℓ(Ω₁ − I)）时组合的（ℓ, 起点）比例；
  - 满足 |y₀| ≤ a₁ sin(π/N) 的起点中组合的比例。
- 我的参考值：
  - 冻结：N ≤ 8 为 0，N ≥ 9 为 1；
  - 切开：N = 3…12 依次为 0、0、.128、.328、.226、.250、.294、.350、.338、.361；
  - 圆内起点：N ≥ 8 时全部组合。
- 输出 json、derived 键与宏（建议前缀 CLtheoryRtwo）。只报告，不改 sections，下一轮由我接入附注 2。

**B91：fig6 的可复现性**
- 仓库中的 fig6.pdf（11 月 24 日）与现在脚本的输出不同。把两者都渲染成 PNG（放 scratch），逐项说明差别。
  - 只是样式差别：用当前脚本重新生成并提交，PDF 的日期差异除外。
  - 数据不同：先报告，不提交。
- 同时检查其他所有 figs/*.pdf：是否都能由当前脚本复现，只允许创建日期不同。

**B92：编译与提交检查**
- tectonic 编译，跑修正后的 submission_check。
- 报告：
  - 总页数；
  - "(limits:" 所在栏与余量；
  - "What this means for latent pipelines" 的起点；
  - 正文浮动体所在页与栏；
  - 未定义引用；
  - overfull 的变化；
  - PDF 内部路径检索；
  - 匿名检查。

**B93：R7d 复核**（两个冷启动子代理，规程同 R7c，只读 B92 的 PDF 与台账）
1. **论断**：本轮改过的每一句（`git diff lead/round25..lead/round26 -- paper/sections paper/main.tex`），以及 R7c 中仍不成立的 8 条。
2. **数学**：附录 C 的命题 1 与新增的"Two consequences"、附注 2、附录 G 的岭回归段、第 4 节命题 1 的证明概要。
- 结果写入 `paper/REVIEW_R7d.md`，审计表追加到 `paper/REVIEW_LOG.md`。

**B94：R8 全文评审**
- 三个冷启动子代理，各自独立扮演 ICML 2027 审稿人，互不可见，只读 B92 的 PDF：正文 8 页加审稿人通常会查看的附录。
- 每份评审按 ICML 表格写：summary、strengths、weaknesses、questions for authors、limitations、soundness/presentation/contribution（1–4）、overall（1–10）、confidence（1–5）。
- 第四个子代理读三份评审，写 AC 的 meta-review：共识、分歧、最可能导致拒稿的问题。
- 结果写入 `paper/REVIEW_R8.md`。报告里给出三份分数与 meta-review 的要点。

**不变的约束**：
- 用 sbatch/srun，入口调用 `require_slurm()`，不伪造、不绕过；
- 登录节点不跑任何 Python（包括 `python3 -c`、版本检查、heredoc、管道），提交命令前先自查；
- 本轮不用 GPU；
- 子代理不装包；
- 不改 sections/*.tex 与 main.tex；
- 不删用户文件（`.git/objects/4e` 下的 0 字节 tmp_obj 仍待用户决定）；
- 推送用 `git -c push.negotiate=true push`；提交信息末尾带两行署名。
