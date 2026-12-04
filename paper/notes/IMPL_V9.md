# 第九轮基线（v9，composability_mechanisms_v8）的实现细节

- **用途**：附录 D 现在没有写第九轮的基线。本文是给负责人写附录 D 用的事实表，只读整理，没有跑任何计算。
- **日期**：2026-12-05。
- **出处写法**：路径相对仓库根目录，后接行号。
  - `PLAN` 指 `experiments/composability_mechanisms_v8/PLAN.md`，与 `paper/PLAN_v9.md` 内容相同。
  - `lib9`、`cells9`、`train9`、`chains9` 指同目录下的 `.py` 文件。
  - `backend.py` 指 `.four-domain-worktree/experiments/four_domain_state_coverage_v1/backend.py`。它是另一个工作树里的文件，由 `symutil.py:15` 的 `SOURCE` 引入。

## 0. 所有基线共同的设置

| 项目 | 内容 | 出处 |
| --- | --- | --- |
| 作用对象 | 冻结骨干的编码器输出（缓存的 `h`，形状 L × d）；编辑后由冻结解码器贪心解码 | `lib9:115-117`（`cache5`）、`lib9:63-64`（`dec`） |
| 作用位置 | 只作用于 mask 为 1 的位置：`delta * m[..., None]`。B5 例外，只作用于槽位 | `backend.py:13-15`、`lib9:1583-1585`、`cells9:36-37`、`cells9:65-72` |
| 骨干与域 | BART-base 与 T5Gemma 2B-2B；weekday 与 month，模板 0。B4 只做 BART 的 weekday、month 和 T5Gemma 的 month。B5 另含自然文本 month | `PLAN:69-72`、`cells9:1-10` |
| 训练 world | `worlds5(d, 'train')` | `lib9:95-96`、`lib9:530`、`lib9:604` |
| 准入 world | dev | `train9:1-3`、`lib9:375-399` |
| 确认 world | 模板 0 用 confirm7，即 v7（composability_mechanisms_v6）的 confirm 集；自然文本用 v8 的 confirm8。文本沿用，但对新编辑器是首次评测 | `lib9:41-42`、`cells9:95`、DEVIATIONS 1（`DEVIATIONS.md:3-7`） |
| 链 | plus、minus 与交替，从 world 的起始状态出发：单向 2N 步，B4 为 4N 步；每步都解码，只用于打分 | `cells9:13-14`、`chains9:1-5`、`chains9:38-41` |
| 锁定前的预检 | 只在 dev 上做潜空间模拟，读出只看槽位；被模拟判到另一侧的条件剔除。CE 编辑器的 R_1 与 D 不做预检 | DEVIATIONS 3（`DEVIATIONS.md:14-22`）、`sim9.py:1-8` |
| 优化器 | AdamW，lr 1e-3，weight decay 0，梯度裁剪 1.0；batch 8（micro-batch 2） | `lib9:527`、`lib9:541`、`lib9:555`、`lib9:600`、`lib9:610`、`lib9:622` |
| 一步训练 | 按更新次数的奇偶交替训练 plus 与 minus 编辑器；loss 为目标句的 CE（C1），或 CE + λ·归一化 L2（C3） | `lib9:543-553` |
| 展开训练 | 每次更新均匀抽取路径类型（plus^S、minus^S、交替）和 S ∈ Sset；loss = (1/S)Σ CE [+ λ(1/S)Σ L2]；梯度贯穿整条链；plus 与 minus 一起训练 | `lib9:590-597`、`lib9:600-626` |
| L2 的归一化 | 除以 train 上 ‖E(x±1) − E(x)‖² 的 token 均值（每个 op 一个） | `lib9:515-524` |
| 准入规则 | 一步编辑器：dev 单步成功率 ≥ 0.90。展开编辑器：dev 上视野内 plus 的 R_{S_max} ≥ 0.90。不过就用两倍更新重训一次，仍不过记为 "cannot learn" | `train9:2-3`、`train9:62-64` |
| seed | B2、B3、B4 为 45–47；B1、B5、B6 是闭式或解析的，没有 seed | `train9:43-51`、`PLAN:89`、`PLAN:95`、`PLAN:105` |

## 1. 逐个基线

| 基线 | 参数化 | 位置 | 秩 | 目标 | lr / 更新次数 | seed | 准入 | 所用 world | 出处 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **B1a 全局均值差** | h ← h ± Δ̄，其中 Δ̄ᵢ = mean_{w,x}[E_w(x+1)ᵢ − E_w(x)ᵢ]，按位置对齐（模板 0 同一 world 的各状态 token 相同）；minus 取 −Δ̄；序列长度不同时截断或补零 | 全部 mask 位置 | 常数向量，相当于每个位置一个 d 维向量 | 不训练（闭式） | — | — | — | Δ 用 train 的全部 world 与全部状态；确认用 confirm7 | `PLAN:74-82`、`PLAN:221-224`、`cells9:18-37`、`cells9:101-102` |
| **B1b 单对均值差** | 同 B1a，但只用 x₀ → x₀+1 的均值差，x₀ = `S.states(d)[0]`（状态 0） | 同上 | 同上 | 不训练 | — | — | — | 同上 | `PLAN:77`、`PLAN:223`、`cells9:101-103` |
| **B1c 按读出索引的均值差** | 每步用锁定读出得到 ŷ：plus 加 Δ(ŷ)；minus 加 −Δ(ŷ−1)，即终点为 ŷ−1 的那一步的均值差 | 全部 mask 位置 | 每个状态一个常数向量（读出决定用哪一个），不是仿射映射 | 不训练 | — | — | — | Δ 用 train；读出用确认 split 中该 world 的干净槽位码（`slot_matrix`）与锁定的 vote model | `PLAN:78`、`PLAN:224`、`cells9:40-48`、`cells9:104`、`lib9:136`、`lib9:880`、`lib9:1019` |
| **B2 LoReFT-C1** | h ← h + Rᵀ(Wh + b − Rh)；R ∈ ℝ^{16×d} 用 torch 的 `orthogonal` 参数化保持行正交；W 初始化为 R，b = 0，所以初始为恒等 | 全部 mask 位置（编码器输出层；不是原 ReFT 的中间层或选定位置） | 16 | 一步 CE（同 C1） | 1e-3 / 600（全部一次准入） | 45–47 | 单步 ≥ 0.90 | train 训练，dev 准入，confirm7 确认 | `PLAN:84-92`、`PLAN:226-227`、`lib9:1576-1586`、`train9:45`、`results/train9_<bb>_B2.json` |
| **B2 LoReFT-C3U4** | 同上 | 同上 | 16 | 展开 CE + L2（λ = 1，S ∈ {1..4}，同 C3-U4） | 1e-3 / 1200（全部一次准入；T5 month s46 的 dev 为 0.938） | 45–47 | 视野内 R_4 ≥ 0.90 | 同上 | `train9:45`、`lib9:600-626`、`results/train9_t5_B2.json` |
| **B3 满秩线性** | h ← h + Ah + b，A 为 d × d，A 与 b 零初始化 | 全部 mask 位置 | 满秩 d | 一步 CE（同 C1） | 1e-3 / 600（全部一次准入） | 45–47 | 单步 ≥ 0.90 | 同 B2 | `PLAN:94-98`、`lib9:1589-1595`、`train9:47` |
| **B3 MLP** | h ← h + W₂·GELU(W₁h + b₁) + b₂，隐藏维 = d；W₂ 与 b₂ 零初始化，W₁ 与 b₁ 用 PyTorch 默认初始化 | 全部 mask 位置 | — | 一步 CE | 1e-3 / 600 | 45–47 | 单步 ≥ 0.90 | 同 B2 | `PLAN:95`、`lib9:1598-1604`、`train9:47` |
| **B4 U8 / U16 / Urand** | rank-16 后端编辑器 h ← h + b + UVh；V 初始化为 N(0, 0.01²)，U = 0，b = 0（与 C1 相同） | 全部 mask 位置 | 16 | 只用展开 CE，不加 L2（λ = 0）。U8：S ∈ {1..8}；U16：S ∈ {1..16}；Urand：S 在 {1..2N} 中均匀抽取 | 计划 1200（`PLAN:230`："与 U16 相同"）；**实际全部重训到 2400**，因为第一次都没有准入 | 45–47 | dev 视野内 R_{S_max} ≥ 0.90（Urand 为 R_{2N}）。准入的只有 BART weekday 的 U8 s46、s47 和 Urand s47；其余 18 个都是 cannot learn | train / dev / confirm7（4N 步） | `PLAN:100-110`、`PLAN:229-230`、`train9:8-9`、`train9:48-51`、`backend.py:9-19`、`results/train9_<bb>_B4.json`、DEVIATIONS 5（`DEVIATIONS.md:28-31`） |
| **B5 解析旋转** | 槽位上，在每个 train 谐波平面 k 中：取 world 干净坐标的二维协方差 Σ_k 做白化，旋转 ±2πk/N（方向按该 world 自己的朝向定），再反白化；平面外的分量不变；一维（Nyquist）平面取 z → −z | 只作用于槽位 | 不适用（不拟合） | 无（解析） | — | — | — | 平面取自 train（`planes(bb, d)`）；中心与 Σ_k 取自**确认 split 中该 world 的干净码**（`manifold(bb, d, sp(d))`）。只作诊断用 | `PLAN:112-121`、`PLAN:232-235`、`cells9:51-72`、`cells9:109-111`、`lib9:192`、`lib9:1364` |
| **B6 解码再重编码** | 基础算子 RRR-16 每步之后解码，再重新编码（pad 到同一长度） | 全序列 | 16（RRR-16） | — | — | — | — | confirm7，模板 0，plus 路径，2N 步 | `PLAN:123-127`、`chains9:12-29`、`chains9:44` |

## 2. B6 的计时（论文第 7 节 "Other limits" 引用）

| 骨干 | 重编码（s/步） | 只用潜空间（s/步，含打分用的解码） | 出处 |
| --- | --- | --- | --- |
| BART-base | 0.224 | 0.131 | `results/chains9_bart_complete.json` → `B6` |
| T5Gemma 2B-2B | 1.325–1.328 | 0.910–0.914 | `results/chains9_t5_complete.json` → `B6` |

- **计时口径**：`chains9:19-26` 在**一个 batch 里处理确认 split 的全部 world**（每个域 160 个），每步计时一次，再对各步取平均。所以这是"整批 160 个 world 每一步"的墙钟时间，不是每个句子的时间。论文写的是 "s per step"，没有说明 batch。
- **硬件**：单张 NVIDIA B300 SXM6 AC（`resources.gpu`）。
- **同步**：计时前后都调用 `torch.cuda.synchronize()`（`chains9:22`、`chains9:26`）。
- 潜空间路径的计时里含有只用于打分的解码。论文已注明这一点。

## 3. 找不到出处或有出入的细节

1. **B4 的更新次数**：计划写 1200（`PLAN:230`、`train9:8`）。但 21 个 B4 编辑器第一次都没过准入，全部按两倍规则重训到 2400 次（`results/train9_*_B4.json`）。附录 D 应写 2400，或写"1200，未准入的重训到 2400"。
2. **LoReFT 的初始化与作用层**：计划 A.2 没有写初始化（W = R、b = 0），这只出现在代码里（`lib9:1578`、`lib9:1581-1582`）。作用层是编码器输出、全部 token，与 Wu et al. 的 ReFT 默认设置不同（中间层、选定位置）。计划里只写了"作用于全部 token"（`PLAN:85`），没有说明为什么偏离原设置。
3. **MLP 的 W₁ 初始化**：代码用 PyTorch 默认初始化（`lib9:1601`），计划和报告都没有写。
4. **B1b 的 x₀**：计划写"x₀ 为状态 0"（`PLAN:223`）。代码取 `S.states(d)[0]`（`cells9:101`），具体是哪个词由 `sym5_semantics.py` 的状态表决定，计划里没有写明是哪个工作日或月份。
5. **B1c 的 minus 方向**：计划 A.1 只写了 plus 方向的 Δ(ŷ)。代码在 minus 上加的是 −Δ(ŷ−1)（`cells9:41-47`），这个细节只在代码里。
6. **B5 用了确认 world 的干净码**：计划说"用到 world 的干净编码，与预测器的读出相同"（`PLAN:117`）。代码里白化所用的协方差 Σ_k 与中心 μ_w 都取自确认 split 中该 world 的 N 个干净码（`cells9:56`、`cells9:111`）。没有找到说明这样做与留出评测是否冲突的文字；报告只把 B5 标为诊断。
7. **confirm7 的来历**：DEVIATIONS 1 写的是"模板 0 沿用 v6/v7 的 confirm 集（confirm7 = confirm6）"。但 `lib9:41-42` 与 `lib9:26` 显示 confirm7 是 v7（composability_mechanisms_v6）的 split，与 v6 的 confirm6 不是同一个文件。两处说法不一致，以代码为准。
8. **B6 的计时单位**：见第 2 节，是整批 160 个 world 的每步时间，计划与报告都没有写明 batch。
9. **B2–B4 的 batch 与 micro-batch**：只能从函数默认参数得知（`lib9:527`、`lib9:600`），计划里没有写。
10. **准入阈值的来历**：`train9:2` 写的是"v6 B4 rule, kept by v8 C1 and v9 section 1"，但 PLAN v9 第 1 节没有逐字给出 0.90 这个数，只是引用了前几轮的规则。
