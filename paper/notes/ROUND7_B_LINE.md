# 第 7 轮 B 线：给负责人的事实与规格（B12、B13）

- **日期**：2026-12-05。分支 `cc/round7`。
- 本文只陈述事实与规格，不改正文。

## B12 事实

### 1. 附录 C 中的三个数

- **"300 random configurations"**（`\CLtheoryPthreeTrials`）
  - **出处**：第七轮 `experiments/composability_mechanisms_v6/t_theory.py` 的 `t1_3`（第 121–154 行），随机种子为 5，结果在 `results/theory/t_theory.json` 的 `T1_3`。
  - **抽样**：
    - N 在 {7, 8, 12} 中均匀抽取；
    - 每个 k = 1…⌊N/2⌋ 的振幅 a_k 在 [0.3, 2] 上均匀抽取，所以每个谐波都在，N 为偶数时 Nyquist 也在；
    - 读出权重 λ_k 在 [0, 3] 上均匀抽取；
    - 理想编码只有 1 个 world，其构造用的随机种子另外抽取；
    - 起点 x₀ 均匀抽取。
  - **结果**：
    - 300 个构型中，闭式得分与向量读出一致、revival、交替规则、F¬1 规则、F{1} 的两条规则全部成立；
    - "小位移正确、半圈错误"的模式出现在 131 个构型中（`\CLtheoryPthreePattern`）。
  - c7bd5ee 里负责人写的抽样描述与代码一致。
- **"9 of 9 settings"**（`\CLtheoryPoneHolds` / `\CLtheoryPoneCases`）
  - **出处**：`t_theory.py` 的 `t1_1`（第 70–82 行）。
  - **9 个设定**：(N, 振幅剖面) 为
    - 等幅：(7)、(12)、(8)、(4)；
    - N = 12：振幅 1/k；缺第 5 平面；缺第 2、4 平面；
    - (7)：缺第 3 平面；
    - (8)：缺第 4 平面。
  - **判据**：精确秩等于 dim S。9 个全部成立。
- **"44 of 52 points"**（`\CLtheoryTtwoBAgree` / `\CLtheoryTtwoBN`）
  - **出处**：`t_theory.py` 的 `t2`（第 190–227 行），`T2/b`。
  - **点的定义**：一个点是（骨干，领域，位移 m）。比较的两边是：
    - 用实测振幅与锁定权重预测的成败；
    - 第四、五轮冻结基频链的实测 A_m ≥ 0.5。
  - **10 个组合**（一致 / 总数）：

    | 骨干 | compass | compass8 | hour | month | season | weekday |
    | --- | --- | --- | --- | --- | --- | --- |
    | BART | 2/3 | 5/5 | 5/7 | 7/7 | 2/3 | 4/4 |
    | T5Gemma | — | 4/5 | 5/7 | 6/7 | — | 4/4 |

    合计 44/52。

### 2. 为什么没有试 Llama 与 Mistral

出处是第九轮的 `experiments/composability_mechanisms_v8/DEVIATIONS.md` 第 2–6 条（第 9–40 行）。

- **Llama-3.2-1B-Instruct**：是计划里的备选（PLAN 第 145 行），但它是受限仓库，下载失败（GatedRepoError）。
- **Mistral-7B**：下载因磁盘配额中止，部分下载已删除，从未评测。
- **实际试过的第二家族**，没有一个通过闸门：
  - Qwen2.5-1.5B 复述时会改写，重建 weekday 0.24、month 0.31，门槛 0.99；
  - OLMo-2-1B 与 Phi-3.5-mini 的状态词不是单 token；
  - SmolLM2-1.7B 只在 weekday 的 dev 筛查上过了（0.991），完整闸门为 0.950，没过。

### 3. 正文（c7bd5ee）里边界值的写法

扫描了 c7bd5ee 的全部节，找出宏取值恰为 0.00 或 1.00 且前面是 "=, ≤, ≥, at most, at least, minimum" 的地方。

- 有 n 宏的，表中附上。
- 写 "--" 的，是格子或 seed 上的最值，没有单独的 n。需要 n 的话，由 B 线按格子补 n 宏。

| 位置 | 写法 | 宏 = 值 | 论断 | n |
| --- | --- | --- | --- | --- |
| 01_intro.tex:21 | = | `\CLoneCOneRtwoBartVal = 0.00` | CL1 | \CLoneCOneRtwoBartN = 480 |
| 04_instructions.tex:14 | = | `\CLoneCOneRtwoBartVal = 0.00` | CL1 | \CLoneCOneRtwoBartN = 480 |
| 04_instructions.tex:16 | minimum | `\CLoneVfiveBaseMin = 1.00` | CL1 | -- |
| 04_instructions.tex:17 | = | `\CLtwentyfourSCOneRtwoMax = 0.00` | CL24 | -- |
| 04_instructions.tex:40 | \le | `\CLtwentyBoneaMax = 0.00` | CL20 | -- |
| 04_instructions.tex:43 | = | `\CLtwentynineBestRTwoMax = 0.00` | CL29 | -- |
| 04_instructions.tex:43 | = | `\CLtwentynineBestDMin = 1.00` | CL29 | -- |
| 04_instructions.tex:46 | \ge | `\CLtwentyBonecMin = 1.00` | CL20 | -- |
| 04_instructions.tex:50 | = | `\CLthreeCOneUfourBartVal = 0.00` | CL3 | \CLthreeCOneUfourBartN = 480 |
| 04_instructions.tex:55 | = | `\CLthirtyRtwoNMax = 0.00` | CL30 | -- |
| 04_instructions.tex:72 | = | `\CLthirtythreeCOneRTwo = 0.00` | CL33 | -- |
| 04_instructions.tex:72 | = | `\CLthirtythreeCOneD = 1.00` | CL33 | -- |
| 07_scope.tex:7 | = | `\CLseventeenCOneRtwoBartVal = 0.00` | CL17 | \CLseventeenCOneRtwoBartN = 720 |
| 07_scope.tex:13 | = | `\CLeighteenNineBCOneRtwoMax = 0.00` | CL18 | -- |
| G_analyses.tex:10 | = | `\CLtwentynineDefMinusMin = 1.00` | CL29 | -- |
| G_analyses.tex:22 | = | `\CLthirtyCycUTfiveRTwo = 1.00` | CL30 | -- |
| G_analyses.tex:32 | = | `\CLthirtythreeRRRTfive = 0.00` | CL33 | -- |
| G_analyses.tex:33 | = | `\CLthirtythreeRRRTfiveROne = 1.00` | CL33 | -- |
| G_analyses.tex:33 | = | `\CLthirtythreeRRRTfiveD = 0.00` | CL33 | -- |
| G_analyses.tex:72 | = | `\CLtwentyeightReencodeBartVal = 1.00` | CL28 | \CLtwentyeightReencodeBartN = 160 |
| G_analyses.tex:97 | at least | `\CLtwobRelTfiveMin = 1.00` | CL2b | -- |
| G_analyses.tex:120 | = | `\CLfifteenWeekdaySixHundred = 1.00` | CL15 | -- |
| G_analyses.tex:150 | = | `\CLsixteenInvMax = 0.00` | CL16 | -- |

## B13 匿名补充材料包的规格（1 月做）

### 内容

| 部分 | 内容 | 体积（未压缩） |
| --- | --- | --- |
| `code/` | 各轮实验代码（`experiments/<round>/*.py`）、论文构建脚本（`paper/scripts`、`paper/figs/*.py`、`check.py`） | 约 3.2 MB |
| `rounds/<round>/` | 各轮的 `protocol.json` 与 `protocol_lock.json`；SHA-256 清单见 `generated/supplement/protocol_sha256.md` | 约 3.8 MB |
| `rounds/<round>/summary_en.md` | 各轮 REPORT 的英文摘要（新写）：预测、判定、偏离；原中文计划与报告约 0.9 MB，不放或作为附件 | 新写，约 0.2 MB |
| `data/` | world 文件与模板（`experiments/*/data`） | 约 58 MB |
| `results/` | 锁定后的结果 JSON（已纳入 git 的部分） | 约 85 MB |
| `shards/` | 逐 world 的解码链（`results/*.tar.xz`） | 约 120 MB（已压缩） |
| `REPRODUCE.md` | 由 `reproduce_md.py` 生成的复现指南 | 小 |

- **合计**：约 270 MB；去掉分片约 150 MB，压缩后可能更小。
- **体积上限**：ICML 补充材料的上限要以 2027 年征稿说明为准，估计在 100 MB 左右。
- **建议分两层**：
  - 核心包放代码、protocol 与 lock、英文摘要、数据和压缩后的结果，目标在上限以内；
  - 分片放在匿名的只读链接，前提是征稿说明允许。

### 去掉作者信息

- **不带 git 对象**：不带 `.git`，不带提交信息与作者字段。
- **lock 文件里的提交哈希**：
  - `protocol_lock.json` 里有 `lock_commit`。
  - 仓库在审稿期间设为私有时，可以保留。否则要删去这个字段，但删去会改变文件的 SHA-256，见下一条。
- **路径与用户名**：20 个已跟踪的代码或 protocol 文件含本机绝对路径（`/dataset1/…`、`/export/…`），其中包括 v6、v8、v9 三轮的 `protocol.json`（分别 63、7、4 处）。
  - 统一替换为 `<ROOT>`，并附一份替换记录。
  - protocol 文件一旦替换，哈希就会变。建议同时列出原文件的 SHA-256（在服务器上算）与替换后文件的 SHA-256，并说明唯一的差别是路径前缀。是否这样做请负责人定。
- **其他要删的**：
  - 提交信息中的会话链接（`Claude-Session` 行）；
  - GitHub 远端地址与账号名；
  - 邮箱；
  - `model_manifest` 中指向个人目录的路径。
- **检查**：打包后用 `grep -ri` 搜用户名、邮箱、远端地址、主机名，结果为零才提交。

## B1 样本（表 8 的 10 行）

见报告正文。
