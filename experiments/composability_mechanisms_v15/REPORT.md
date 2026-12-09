# v16 结果报告（REPORT，由 report16.py 从结果文件生成）

- 计划 `paper/PLAN_v16.md`（副本 `PLAN_v16.md`）；锁定于 2026-12-09T22:43:35+0800（tag v16-lock）。
- 计数：符合预期 10，与预期不符 2，无预期 0，不可评估 0；其中判为 mixed 的 1 项（有预期的 mixed 计入“不符”）。
- GPU：锁定前 10.12 h，锁定后 1.80 h，合计 11.92 h（sacct，compmech16 的 GPU 作业）。

## 1. G16-0（基算子，confirm5，单向 R_2N ≥ 0.95）

- bart：通过；weekday/plus 1.000，weekday/minus 1.000，month/plus 1.000，month/minus 1.000（秩 {'weekday': 16, 'month': 16}）
- t5：通过；weekday/plus 1.000，weekday/minus 1.000，month/plus 1.000，month/minus 1.000（秩 {'weekday': 16, 'month': 16}）

## 2. 锁定检验

| 检验 | 判定 | 预期 | 归类 |
|---|---|---|---|
| SS-P-oneway/bart/weekday | H-ssp-oneway | H-ssp-oneway | as expected |
| SS-P-alt/bart/weekday | H-ssp-alt | H-ssp-alt | as expected |
| SS-P-oneway/bart/month | H-ssp-oneway | H-ssp-oneway | as expected |
| SS-P-alt/bart/month | H-ssp-alt | H-ssp-alt | as expected |
| SS-P-oneway/t5/weekday | H-ssp-oneway | H-ssp-oneway | as expected |
| SS-P-alt/t5/weekday | mixed | H-ssp-alt | against |
| SS-P-oneway/t5/month | H-ssp-oneway | H-ssp-oneway | as expected |
| SS-P-alt/t5/month | H-ssp-alt | H-ssp-alt | as expected |
| DO-M/mistral_small/weekday | replicates | replicates | as expected |
| DO-M/mistral_small/month | does not replicate | replicates | against |
| DO-Q/qwen3_32b/weekday | replicates | replicates | as expected |
| DO-Q/qwen3_32b/month | replicates | replicates | as expected |

### 2.1 SS-P 各 seed 与区间（confirm5，160 个 world）

- bart/weekday：单向 H-ssp-oneway（两条单向都 ≥ 0.90 的 seed 3/3），交替 H-ssp-alt（交替 ≥ 0.90 的 seed 2/3）
  - seed 65：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/1.000；D 0.000 → holds / alt
  - seed 66：R_2N plus/minus/交替 1.000/1.000/0.800；R_4N 1.000/1.000/0.425；D 0.000 → holds / mixed
  - seed 67：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/1.000；D 0.000 → holds / alt
  - R_2N plus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - R_2N minus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - R_2N alt：0.933（world 区间 [0.910, 0.952]，seed→world 区间 [0.798, 1.000]，160 个 world；bootstrap；各 seed 65: 1.000、66: 0.800、67: 1.000；达到 >= 0.9 的 seed 2/3）
  - plus_R4N：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - minus_R4N：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - alt_R4N：0.808（world 区间 [0.783, 0.835]，seed→world 区间 [0.423, 1.000]，160 个 world；bootstrap；各 seed 65: 1.000、66: 0.425、67: 1.000；达到 >= 0.9 的 seed 2/3）
- bart/month：单向 H-ssp-oneway（两条单向都 ≥ 0.90 的 seed 3/3），交替 H-ssp-alt（交替 ≥ 0.90 的 seed 3/3）
  - seed 65：R_2N plus/minus/交替 1.000/1.000/0.906；R_4N 1.000/1.000/0.619；D 0.000 → holds / alt
  - seed 66：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/0.956；D 0.000 → holds / alt
  - seed 67：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/1.000；D 0.000 → holds / alt
  - R_2N plus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - R_2N minus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - R_2N alt：0.969（world 区间 [0.954, 0.983]，seed→world 区间 [0.912, 1.000]，160 个 world；bootstrap；各 seed 65: 0.906、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - plus_R4N：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - minus_R4N：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - alt_R4N：0.858（world 区间 [0.833, 0.881]，seed→world 区间 [0.633, 1.000]，160 个 world；bootstrap；各 seed 65: 0.619、66: 0.956、67: 1.000；达到 >= 0.9 的 seed 2/3）
- t5/weekday：单向 H-ssp-oneway（两条单向都 ≥ 0.90 的 seed 3/3），交替 mixed（交替 ≥ 0.90 的 seed 1/3）
  - seed 65：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/0.900；D 0.000 → holds / alt
  - seed 66：R_2N plus/minus/交替 1.000/1.000/0.569；R_4N 1.000/1.000/0.231；D 0.000 → holds / mixed
  - seed 67：R_2N plus/minus/交替 1.000/1.000/0.850；R_4N 1.000/1.000/0.194；D 0.000 → holds / mixed
  - R_2N plus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - R_2N minus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - R_2N alt：0.806（world 区间 [0.777, 0.835]，seed→world 区间 [0.573, 1.000]，160 个 world；bootstrap；各 seed 65: 1.000、66: 0.569、67: 0.850；达到 >= 0.9 的 seed 1/3）
  - plus_R4N：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - minus_R4N：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - alt_R4N：0.442（world 区间 [0.400, 0.485]，seed→world 区间 [0.185, 0.890]，160 个 world；bootstrap；各 seed 65: 0.900、66: 0.231、67: 0.194；达到 >= 0.9 的 seed 1/3）
- t5/month：单向 H-ssp-oneway（两条单向都 ≥ 0.90 的 seed 3/3），交替 H-ssp-alt（交替 ≥ 0.90 的 seed 2/3）
  - seed 65：R_2N plus/minus/交替 1.000/1.000/0.825；R_4N 1.000/1.000/0.256；D 0.000 → holds / mixed
  - seed 66：R_2N plus/minus/交替 1.000/1.000/0.906；R_4N 1.000/1.000/0.287；D 0.000 → holds / alt
  - seed 67：R_2N plus/minus/交替 1.000/1.000/0.931；R_4N 1.000/1.000/0.300；D 0.000 → holds / alt
  - R_2N plus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - R_2N minus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - R_2N alt：0.887（world 区间 [0.854, 0.921]，seed→world 区间 [0.829, 0.940]，160 个 world；bootstrap；各 seed 65: 0.825、66: 0.906、67: 0.931；达到 >= 0.9 的 seed 2/3）
  - plus_R4N：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - minus_R4N：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000；达到 >= 0.9 的 seed 3/3）
  - alt_R4N：0.281（world 区间 [0.244, 0.319]，seed→world 区间 [0.237, 0.327]，160 个 world；bootstrap；各 seed 65: 0.256、66: 0.287、67: 0.300；达到 >= 0.9 的 seed 0/3）

### 2.2 SS-P 与 v15 SS 的逐 seed 对照（同 seed 65–67，confirm5）

| 格子 | seed | SS-P R_2N plus / minus / 交替 | v15 SS R_2N plus / minus / 交替 | SS-P 张成外份额 | v15 SS 张成外份额 |
|---|---|---|---|---|---|
| bart/weekday | 65 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 0.006 | 0.006 |
| bart/weekday | 66 | 1.000 / 1.000 / 0.800 | 1.000 / 1.000 / 0.775 | 0.006 | 0.006 |
| bart/weekday | 67 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 0.006 | 0.007 |
| bart/month | 65 | 1.000 / 1.000 / 0.906 | 1.000 / 1.000 / 0.819 | 0.005 | 0.006 |
| bart/month | 66 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 0.005 | 0.006 |
| bart/month | 67 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 0.005 | 0.006 |
| t5/weekday | 65 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 0.594 | 0.011 | 0.246 |
| t5/weekday | 66 | 1.000 / 1.000 / 0.569 | 1.000 / 1.000 / 0.300 | 0.011 | 0.231 |
| t5/weekday | 67 | 1.000 / 1.000 / 0.850 | 1.000 / 1.000 / 0.444 | 0.011 | 0.229 |
| t5/month | 65 | 1.000 / 1.000 / 0.825 | 1.000 / 1.000 / 0.244 | 0.007 | 0.231 |
| t5/month | 66 | 1.000 / 1.000 / 0.906 | 1.000 / 1.000 / 0.300 | 0.007 | 0.231 |
| t5/month | 67 | 1.000 / 1.000 / 0.931 | 1.000 / 1.000 / 0.463 | 0.007 | 0.223 |

### 2.3 DO-M 与 DO-Q（confirm7；第 9 轮规则）

- DO-M/mistral_small/weekday：replicates
  - DO1a r*_pred=6 R_2N 1.000 → True；区间 1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
  - DO1b（次要）R_2N 0.000 → True；区间 0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
  - DO2：F{1} plus 0.000，F{1} 交替 0.887（F∅ 交替 1.000），F¬1 plus 0.000；条件（None = 预检去掉）{'F1_plus': True, 'F1_alt': None, 'Fnot1_plus': True} → True
    - DO2_F1_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
    - DO2_F1_alt：0.887（world 区间 [0.831, 0.938]，seed→world 区间 --，160 个 world；bootstrap）
    - DO2_Fempty_alt：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
    - DO2_Fnot1_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
  - DO3：s_1 = 1.494，最小平面 1 → True
  - DO4（seed 中位数）：R_1 1.000，R_2 0.113，D 1.000 → True
    - DO4_R1：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed s71: 1.000、s72: 1.000、s73: 1.000；达到 >= 0.9 的 seed 3/3）
    - DO4_R2：0.129（world 区间 [0.094, 0.167]，seed→world 区间 [0.000, 0.275]，160 个 world；bootstrap；各 seed s71: 0.000、s72: 0.275、s73: 0.113；达到 <= 0.2 的 seed 2/3）
    - DO4_D：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed s71: 1.000、s72: 1.000、s73: 1.000；达到 >= 0.8 的 seed 3/3）
  - DO5（seed 中位数）R_2N 1.000 → True；1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed s71: 1.000、s72: 1.000、s73: 1.000；达到 >= 0.95 的 seed 3/3）
  - DO6：一致率 0.990（朴素 0.670，差值区间 [0.311, 0.329]），类别准确率 1.000 → True
  - 各单元 R_2N：SRRR3/plus 0.000；SRRR4/plus 0.000；SRRR5/plus 0.075；SRRR6/plus 1.000；SRRR7/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.000；F_{1}/alt 0.887；F_not1/plus 0.000；F_not1/alt 0.000；C1_s71/plus 0.000；C1_s72/plus 0.000；C1_s73/plus 0.000；C3U4_s71/plus 1.000；C3U4_s72/plus 1.000；C3U4_s73/plus 1.000
- DO-M/mistral_small/month：does not replicate
  - DO1a r*_pred=11 R_2N 1.000 → True；区间 1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
  - DO1b（次要）R_2N 0.000 → True；区间 0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
  - DO2：F{1} plus 0.306，F{1} 交替 1.000（F∅ 交替 1.000），F¬1 plus 0.000；条件（None = 预检去掉）{'F1_plus': False, 'F1_alt': True, 'Fnot1_plus': True} → False
    - DO2_F1_plus：0.306（world 区间 [0.237, 0.381]，seed→world 区间 --，160 个 world；bootstrap）
    - DO2_F1_alt：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
    - DO2_Fempty_alt：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
    - DO2_Fnot1_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
  - DO3：s_1 = 0.896，最小平面 1 → True
  - DO4（seed 中位数）：R_1 1.000，R_2 0.119，D 1.000 → True
    - DO4_R1：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed s71: 1.000、s72: 1.000、s73: 1.000；达到 >= 0.9 的 seed 3/3）
    - DO4_R2：0.100（world 区间 [0.077, 0.125]，seed→world 区间 [0.000, 0.181]，160 个 world；bootstrap；各 seed s71: 0.181、s72: 0.000、s73: 0.119；达到 <= 0.2 的 seed 3/3）
    - DO4_D：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed s71: 1.000、s72: 1.000、s73: 1.000；达到 >= 0.8 的 seed 3/3）
  - DO5（seed 中位数）R_2N 1.000 → None（预检去掉，不计）；0.760（world 区间 [0.738, 0.783]，seed→world 区间 [0.292, 1.000]，160 个 world；bootstrap；各 seed s71: 1.000、s72: 1.000、s73: 0.281；达到 >= 0.95 的 seed 2/3）
  - DO6：一致率 0.951（朴素 0.592，差值区间 [0.349, 0.368]），类别准确率 0.944 → True
  - 各单元 R_2N：SRRR8/plus 0.000；SRRR9/plus 0.000；SRRR10/plus 0.069；SRRR11/plus 1.000；SRRR12/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.306；F_{1}/alt 1.000；F_not1/plus 0.000；F_not1/alt 0.000；C1_s71/plus 0.000；C1_s72/plus 0.000；C1_s73/plus 0.000；C3U4_s71/plus 1.000；C3U4_s72/plus 1.000；C3U4_s73/plus 0.281
- DO-Q/qwen3_32b/weekday：replicates
  - DO1a r*_pred=6 R_2N 1.000 → True；区间 1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
  - DO1b（次要）R_2N 0.000 → True；区间 0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
  - DO2：F{1} plus 0.000，F{1} 交替 1.000（F∅ 交替 1.000），F¬1 plus 0.000；条件（None = 预检去掉）{'F1_plus': True, 'F1_alt': True, 'Fnot1_plus': True} → True
    - DO2_F1_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
    - DO2_F1_alt：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
    - DO2_Fempty_alt：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
    - DO2_Fnot1_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
  - DO3：s_1 = 42.710，最小平面 1 → True
  - DO4（seed 中位数）：R_1 1.000，R_2 0.138，D 0.906 → True
    - DO4_R1：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed s71: 1.000、s72: 1.000、s73: 1.000；达到 >= 0.9 的 seed 3/3）
    - DO4_R2：0.102（world 区间 [0.071, 0.133]，seed→world 区间 [0.000, 0.181]，160 个 world；bootstrap；各 seed s71: 0.000、s72: 0.169、s73: 0.138；达到 <= 0.2 的 seed 3/3）
    - DO4_D：0.898（world 区间 [0.873, 0.923]，seed→world 区间 [0.792, 1.000]，160 个 world；bootstrap；各 seed s71: 0.787、s72: 1.000、s73: 0.906；达到 >= 0.8 的 seed 2/3）
  - DO5（seed 中位数）R_2N 1.000 → True；0.827（world 区间 [0.800, 0.854]，seed→world 区间 [0.481, 1.000]，160 个 world；bootstrap；各 seed s71: 1.000、s72: 0.481、s73: 1.000；达到 >= 0.95 的 seed 2/3）
  - DO6：一致率 0.968（朴素 0.616，差值区间 [0.340, 0.363]），类别准确率 0.944 → True
  - 各单元 R_2N：SRRR3/plus 0.000；SRRR4/plus 0.000；SRRR5/plus 0.031；SRRR6/plus 1.000；SRRR7/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.000；F_{1}/alt 1.000；F_not1/plus 0.000；F_not1/alt 0.000；C1_s71/plus 0.000；C1_s72/plus 0.000；C1_s73/plus 0.000；C3U4_s71/plus 1.000；C3U4_s72/plus 0.481；C3U4_s73/plus 1.000
- DO-Q/qwen3_32b/month：replicates
  - DO1a r*_pred=11 R_2N 1.000 → True；区间 1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
  - DO1b（次要）R_2N 0.000 → True；区间 0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
  - DO2：F{1} plus 0.000，F{1} 交替 1.000（F∅ 交替 1.000），F¬1 plus 0.000；条件（None = 预检去掉）{'F1_plus': True, 'F1_alt': True, 'Fnot1_plus': True} → True
    - DO2_F1_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
    - DO2_F1_alt：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
    - DO2_Fempty_alt：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP）
    - DO2_Fnot1_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP）
  - DO3：s_1 = 22.981，最小平面 1 → True
  - DO4（seed 中位数）：R_1 1.000，R_2 0.000，D 1.000 → True
    - DO4_R1：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed s71: 1.000、s72: 1.000、s73: 1.000；达到 >= 0.9 的 seed 3/3）
    - DO4_R2：0.002（world 区间 [0.000, 0.006]，seed→world 区间 [0.000, 0.008]，160 个 world；bootstrap；各 seed s71: 0.000、s72: 0.006、s73: 0.000；达到 <= 0.2 的 seed 3/3）
    - DO4_D：0.971（world 区间 [0.956, 0.985]，seed→world 区间 [0.912, 1.000]，160 个 world；bootstrap；各 seed s71: 1.000、s72: 0.912、s73: 1.000；达到 >= 0.8 的 seed 3/3）
  - DO5（seed 中位数）R_2N 1.000 → True；0.750（world 区间 [0.727, 0.773]，seed→world 区间 [0.258, 1.000]，160 个 world；bootstrap；各 seed s71: 1.000、s72: 1.000、s73: 0.250；达到 >= 0.95 的 seed 2/3）
  - DO6：一致率 0.958（朴素 0.572，差值区间 [0.382, 0.389]），类别准确率 0.944 → True
  - 各单元 R_2N：SRRR8/plus 0.000；SRRR9/plus 0.000；SRRR10/plus 0.044；SRRR11/plus 1.000；SRRR12/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.000；F_{1}/alt 1.000；F_not1/plus 0.000；F_not1/alt 0.000；C1_s71/plus 0.000；C1_s72/plus 0.000；C1_s73/plus 0.000；C3U4_s71/plus 1.000；C3U4_s72/plus 1.000；C3U4_s73/plus 0.250

### 2.4 DO-M 与 v15 Mistral（非标准提示）的逐项对照

- weekday：判定 v16 replicates，v15 replicates
  - DO1a：v16 R2N 1.000，holds True；v15 R2N 1.000，holds True
  - DO1b：v16 R2N 0.000，holds True；v15 R2N 0.000，holds True
  - DO3：v16 holds True；v15 holds True
  - DO4：v16 R1 1.000，R2 0.113，D 1.000，holds True；v15 R1 1.000，R2 0.163，D 1.000，holds True
  - DO5：v16 R2N 1.000，holds True；v15 R2N 1.000，holds True
  - DO6：v16 holds True，agreement 0.990，naive 0.670，category_accuracy 1.000；v15 holds True，agreement 0.985，naive 0.646，category_accuracy 1.000
  - DO2：v16 {'F1_plus': 0.0, 'F1_alt': 0.8875, 'Fempty_alt': 1.0, 'Fnot1_plus': 0.0} → True；v15 {'F1_plus': 0.0, 'F1_alt': 0.8875, 'Fempty_alt': 1.0, 'Fnot1_plus': 0.0} → True
  - 各 seed（C1 R_2 / C3-U4 R_2N）：v16 C1_s71/plus 0.000；C1_s72/plus 0.275；C1_s73/plus 0.113；C3U4_s71/plus 1.000；C3U4_s72/plus 1.000；C3U4_s73/plus 1.000；v15 C1_s68/plus 0.163；C1_s69/plus 0.275；C1_s70/plus 0.000；C3U4_s68/plus 1.000；C3U4_s69/plus 1.000；C3U4_s70/plus 0.762
- month：判定 v16 does not replicate，v15 replicates
  - DO1a：v16 R2N 1.000，holds True；v15 R2N 1.000，holds True
  - DO1b：v16 R2N 0.000，holds True；v15 R2N 0.000，holds True
  - DO3：v16 holds True；v15 holds True
  - DO4：v16 R1 1.000，R2 0.119，D 1.000，holds True；v15 R1 1.000，R2 0.144，D 1.000，holds True
  - DO5：v16 R2N 1.000，holds None；v15 R2N 1.000，holds True
  - DO6：v16 holds True，agreement 0.951，naive 0.592，category_accuracy 0.944；v15 holds True，agreement 0.987，naive 0.622，category_accuracy 1.000
  - DO2：v16 {'F1_plus': 0.30625, 'F1_alt': 1.0, 'Fempty_alt': 1.0, 'Fnot1_plus': 0.0} → False；v15 {'F1_plus': 0.2, 'F1_alt': 0.99375, 'Fempty_alt': 1.0, 'Fnot1_plus': 0.0} → True
  - 各 seed（C1 R_2 / C3-U4 R_2N）：v16 C1_s71/plus 0.181；C1_s72/plus 0.000；C1_s73/plus 0.119；C3U4_s71/plus 1.000；C3U4_s72/plus 1.000；C3U4_s73/plus 0.281；v15 C1_s68/plus 0.144；C1_s69/plus 0.037；C1_s70/plus 0.150；C3U4_s68/plus 1.000；C3U4_s69/plus 1.000；C3U4_s70/plus 1.000

## 3. 预检与结果对照（dev 前 32 个 world 的潜空间预判，只记录）

- SS-P bart/weekday：预判 单向 H-ssp-oneway / 交替 H-ssp-alt；实际 单向 H-ssp-oneway / 交替 H-ssp-alt
- SS-P bart/month：预判 单向 H-ssp-oneway / 交替 H-ssp-alt；实际 单向 H-ssp-oneway / 交替 H-ssp-alt
- SS-P t5/weekday：预判 单向 H-ssp-oneway / 交替 mixed；实际 单向 H-ssp-oneway / 交替 mixed
- SS-P t5/month：预判 单向 H-ssp-oneway / 交替 mixed；实际 单向 H-ssp-oneway / 交替 H-ssp-alt
- DO-M mistral_small weekday：去掉的条件 DO2_F1_alt（dev 预测 0.781）
- DO-M mistral_small month：去掉的条件 DO5（dev 预测 0.938）
- DO-Q qwen3_32b weekday：去掉的条件 无
- DO-Q qwen3_32b month：去掉的条件 无

## 4. 描述性部分（SS-P：写入份额、逐平面增益与角度误差）

| 编辑器 | 准入 | R_1（plus/minus/交替） | R_4N（plus/minus/交替） | D | 写入份额 slot 张成内 / 张成外 / 上下文 | k=1 增益 plus / minus | k=1 角度误差 plus / minus |
|---|---|---|---|---|---|---|---|
| SS-P_bart_month_s65 | True | 1.000/1.000/1.000 | 1.000/1.000/0.619 | 0.000 | 0.995/0.005/0.000 | 1.000 / 0.999 | -0.002 / -0.000 |
| SS-P_bart_month_s66 | True | 1.000/1.000/1.000 | 1.000/1.000/0.956 | 0.000 | 0.995/0.005/0.000 | 1.001 / 0.999 | 0.004 / -0.003 |
| SS-P_bart_month_s67 | True | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.000 | 0.995/0.005/0.000 | 0.999 / 1.002 | 0.000 / 0.002 |
| SS-P_bart_weekday_s65 | True | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.000 | 0.994/0.006/0.000 | 0.994 / 1.005 | 0.003 / 0.001 |
| SS-P_bart_weekday_s66 | True | 1.000/1.000/1.000 | 1.000/1.000/0.425 | 0.000 | 0.994/0.006/0.000 | 1.000 / 0.989 | -0.003 / 0.003 |
| SS-P_bart_weekday_s67 | True | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.000 | 0.994/0.006/0.000 | 0.997 / 1.001 | -0.002 / -0.009 |
| SS-P_t5_month_s65 | True | 1.000/1.000/1.000 | 1.000/1.000/0.256 | 0.000 | 0.993/0.007/0.000 | 1.000 / 1.004 | 0.004 / -0.001 |
| SS-P_t5_month_s66 | True | 1.000/1.000/1.000 | 1.000/1.000/0.287 | 0.000 | 0.993/0.007/0.000 | 1.000 / 1.000 | -0.004 / 0.001 |
| SS-P_t5_month_s67 | True | 1.000/1.000/1.000 | 1.000/1.000/0.300 | 0.000 | 0.993/0.007/0.000 | 1.001 / 0.987 | 0.016 / 0.015 |
| SS-P_t5_weekday_s65 | True | 1.000/1.000/1.000 | 1.000/1.000/0.900 | 0.000 | 0.989/0.011/0.000 | 1.005 / 1.003 | 0.005 / 0.009 |
| SS-P_t5_weekday_s66 | True | 1.000/1.000/1.000 | 1.000/1.000/0.231 | 0.000 | 0.989/0.011/0.000 | 0.982 / 1.019 | 0.000 / -0.031 |
| SS-P_t5_weekday_s67 | True | 1.000/1.000/1.000 | 1.000/1.000/0.194 | 0.000 | 0.989/0.011/0.000 | 0.996 / 0.987 | -0.004 / -0.008 |

## 5. 分词检查（锁定文件；results/tokcheck16.json）

- mistral_small（MistralCommonBackend，无模板参数）：5472 个提示，新路径 = 直接编码 5472，新路径 = v15 0；要求：new == direct for every prompt → 通过
- qwen3_32b（Qwen2Tokenizer，{'enable_thinking': False}）：5472 个提示，新路径 = 直接编码 5472，新路径 = v15 0；要求：new == direct for every prompt → 通过
- gemma3_12b（GemmaTokenizer，无模板参数）：5472 个提示，新路径 = 直接编码 5472，新路径 = v15 5472；要求：new == v15 for every prompt and batch → 通过
- gemma（GemmaTokenizer，无模板参数）：5472 个提示，新路径 = 直接编码 5472，新路径 = v15 5472；要求：new == v15 for every prompt and batch → 通过

## 6. S 的方差份额（训练 world）

- bart/weekday：N−1 = 6，占 world 中心化方差 0.994，占总方差 0.934
- bart/month：N−1 = 11，占 world 中心化方差 0.995，占总方差 0.951
- t5/weekday：N−1 = 6，占 world 中心化方差 0.989，占总方差 0.921
- t5/month：N−1 = 11，占 world 中心化方差 0.993，占总方差 0.943

## 7. 偏离与需要负责人决定的事项（DEVIATIONS.md）


1. 分词检查首次提交（作业 78375）在描述性的 CE 目标检查处报错退出：mistral_common 不接受以 assistant 回合结尾的对话（InvalidMessageStructureException）。改为出错时以 `continue_final_message=True` 编码（不含结束 token）并记下原因，重交为 78376，全部通过。锁定所记录的 tokcheck16.py 哈希是修正后的版本；要求检查（新路径与直接编码、与 v15 逐 token 比较）的代码未改。
2. 预检跑了两次：78439 在 DO-Q 的准备完成之前提交，用来提前验证 precheck16 的代码（只含 SS-P 与 DO-M）；DO-Q 准备完成后重跑为 78474，覆盖了同名输出。两次的 SS-P 与 DO-M 预检数值逐项相同；锁定（78475）读的是 78474 的输出。两次都只在 dev 前 32 个 world 上做潜空间模拟，没有解码。
