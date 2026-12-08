# v15 结果报告（REPORT，由 report15.py 从结果文件生成）

- 计划 `paper/PLAN_v15.md`；锁定于 2026-12-08T21:49:13+0800（tag v15-lock）。
- 计数：符合预期 11，与预期不符 1，无预期 4，不可评估 0；其中判为 mixed 的 0 项（有预期的 mixed 计入“不符”）。
- GPU：锁定前 11.65 h，锁定后 3.37 h，合计 15.01 h（sacct，compmech15 作业，B300q）。

## 1. G15-0（基算子，confirm5，单向 R_2N ≥ 0.95）

- bart：通过；weekday/plus 1.000，weekday/minus 1.000，month/plus 1.000，month/minus 1.000（秩 {'weekday': 16, 'month': 16}）
- t5：通过；weekday/plus 1.000，weekday/minus 1.000，month/plus 1.000，month/minus 1.000（秩 {'weekday': 16, 'month': 16}）

## 2. 锁定检验

| 检验 | 判定 | 预期 | 归类 |
|---|---|---|---|
| SL/bart/weekday | H-slot-instr | H-slot-instr | as expected |
| SL/bart/month | H-slot-instr | H-slot-instr | as expected |
| SS-oneway/bart/weekday | H-ssl-oneway | H-ssl-oneway | as expected |
| SS-alt/bart/weekday | H-ssl-alt | 无 | no expectation |
| SS-oneway/bart/month | H-ssl-oneway | H-ssl-oneway | as expected |
| SS-alt/bart/month | H-ssl-alt | 无 | no expectation |
| SL/t5/weekday | H-slot-instr | H-slot-instr | as expected |
| SL/t5/month | H-slot-instr | H-slot-instr | as expected |
| SS-oneway/t5/weekday | H-ssl-oneway | H-ssl-oneway | as expected |
| SS-alt/t5/weekday | H-ssl-noalt | 无 | no expectation |
| SS-oneway/t5/month | H-ssl-oneway | H-ssl-oneway | as expected |
| SS-alt/t5/month | H-ssl-noalt | 无 | no expectation |
| DO/mistral_small/weekday | replicates | replicates | as expected |
| DO/mistral_small/month | replicates | replicates | as expected |
| DO/gemma3_12b/weekday | replicates | replicates | as expected |
| DO/gemma3_12b/month | does not replicate | replicates | against |

### 2.1 SL（C1-slot）各 seed 与区间

- SL/bart/weekday：H-slot-instr（准入 seed 3）
  - seed 65：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - seed 66：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - seed 67：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - R2_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2_minus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2N_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2N_minus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - D：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
- SL/bart/month：H-slot-instr（准入 seed 3）
  - seed 65：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - seed 66：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - seed 67：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - R2_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2_minus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2N_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2N_minus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - D：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
- SL/t5/weekday：H-slot-instr（准入 seed 3）
  - seed 65：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - seed 66：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - seed 67：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - R2_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2_minus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2N_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2N_minus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - D：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
- SL/t5/month：H-slot-instr（准入 seed 3）
  - seed 65：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - seed 66：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - seed 67：R_1 plus/minus 1.000/1.000，R_2 0.000/0.000，R_2N 0.000/0.000，交替 R_2N 0.000，D 1.000 → instr
  - R2_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2_minus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2N_plus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - R2N_minus：0.000（world 区间 [0.000, 0.023]，seed→world 区间 [0.000, 0.023]，160 个 world；CP；各 seed 65: 0.000、66: 0.000、67: 0.000）
  - D：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）

### 2.2 SS（C3-U4-slot）各 seed 与区间

- bart/weekday：单向 H-ssl-oneway，交替 H-ssl-alt（准入 seed 3）
  - seed 65：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/0.994；D 0.000 → holds / alt
  - seed 66：R_2N plus/minus/交替 1.000/1.000/0.775；R_4N 1.000/1.000/0.556；D 0.000 → holds / mixed
  - seed 67：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/0.650；D 0.000 → holds / alt
  - R_2N plus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
  - R_2N minus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
  - R_2N alt：0.925（world 区间 [0.902, 0.946]，seed→world 区间 [0.777, 1.000]，160 个 world；bootstrap；各 seed 65: 1.000、66: 0.775、67: 1.000）
- bart/month：单向 H-ssl-oneway，交替 H-ssl-alt（准入 seed 3）
  - seed 65：R_2N plus/minus/交替 1.000/1.000/0.819；R_4N 0.906/1.000/0.300；D 0.000 → holds / mixed
  - seed 66：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/0.713；D 0.000 → holds / alt
  - seed 67：R_2N plus/minus/交替 1.000/1.000/1.000；R_4N 1.000/1.000/0.588；D 0.000 → holds / alt
  - R_2N plus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
  - R_2N minus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
  - R_2N alt：0.940（world 区间 [0.919, 0.958]，seed→world 区间 [0.829, 1.000]，160 个 world；bootstrap；各 seed 65: 0.819、66: 1.000、67: 1.000）
- t5/weekday：单向 H-ssl-oneway，交替 H-ssl-noalt（准入 seed 3）
  - seed 65：R_2N plus/minus/交替 1.000/1.000/0.594；R_4N 1.000/1.000/0.169；D 0.000 → holds / mixed
  - seed 66：R_2N plus/minus/交替 1.000/1.000/0.300；R_4N 1.000/1.000/0.000；D 0.000 → holds / noalt
  - seed 67：R_2N plus/minus/交替 1.000/1.000/0.444；R_4N 1.000/0.994/0.000；D 0.000 → holds / noalt
  - R_2N plus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
  - R_2N minus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
  - R_2N alt：0.446（world 区间 [0.412, 0.479]，seed→world 区间 [0.296, 0.585]，160 个 world；bootstrap；各 seed 65: 0.594、66: 0.300、67: 0.444）
- t5/month：单向 H-ssl-oneway，交替 H-ssl-noalt（准入 seed 3）
  - seed 65：R_2N plus/minus/交替 1.000/1.000/0.244；R_4N 1.000/1.000/0.000；D 0.000 → holds / noalt
  - seed 66：R_2N plus/minus/交替 1.000/1.000/0.300；R_4N 1.000/1.000/0.000；D 0.000 → holds / noalt
  - seed 67：R_2N plus/minus/交替 1.000/1.000/0.463；R_4N 1.000/1.000/0.062；D 0.000 → holds / noalt
  - R_2N plus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
  - R_2N minus：1.000（world 区间 [0.977, 1.000]，seed→world 区间 [0.977, 1.000]，160 个 world；CP；各 seed 65: 1.000、66: 1.000、67: 1.000）
  - R_2N alt：0.335（world 区间 [0.292, 0.379]，seed→world 区间 [0.237, 0.452]，160 个 world；bootstrap；各 seed 65: 0.244、66: 0.300、67: 0.463）

### 2.3 DO（confirm7；第 9 轮规则）

- DO/mistral_small/weekday：replicates（检验）
  - DO1a r*_pred=6 R_2N 1.000 → True；DO1b R_2N 0.000 → True
  - DO2：F{1} plus 0.000，F{1} 交替 0.887（F∅ 交替 1.000），F¬1 plus 0.000；条件 {'F1_plus': True, 'F1_alt': None, 'Fnot1_plus': True} → True
  - DO3：s_1 = 1.480，最小平面 1 → True
  - DO4（seed 中位数）：R_1 1.000，R_2 0.163，D 1.000 → True；DO5 R_2N 1.000 → True
  - DO6：一致率 0.985（朴素 0.646，差值区间 [0.330, 0.347]），类别准确率 1.000 → True
  - 各单元 R_2N：SRRR3/plus 0.000；SRRR4/plus 0.000；SRRR5/plus 0.000；SRRR6/plus 1.000；SRRR7/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.000；F_{1}/alt 0.887；F_not1/plus 0.000；F_not1/alt 0.000；C1_s68/plus 0.000；C1_s69/plus 0.000；C1_s70/plus 0.000；C3U4_s68/plus 1.000；C3U4_s69/plus 1.000；C3U4_s70/plus 0.762
- DO/mistral_small/month：replicates（检验）
  - DO1a r*_pred=11 R_2N 1.000 → True；DO1b R_2N 0.000 → True
  - DO2：F{1} plus 0.200，F{1} 交替 0.994（F∅ 交替 1.000），F¬1 plus 0.000；条件 {'F1_plus': True, 'F1_alt': True, 'Fnot1_plus': True} → True
  - DO3：s_1 = 0.878，最小平面 1 → True
  - DO4（seed 中位数）：R_1 1.000，R_2 0.144，D 1.000 → True；DO5 R_2N 1.000 → True
  - DO6：一致率 0.987（朴素 0.622，差值区间 [0.358, 0.372]），类别准确率 1.000 → True
  - 各单元 R_2N：SRRR8/plus 0.000；SRRR9/plus 0.000；SRRR10/plus 0.000；SRRR11/plus 1.000；SRRR12/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.200；F_{1}/alt 0.994；F_not1/plus 0.000；F_not1/alt 0.000；C1_s68/plus 0.000；C1_s69/plus 0.000；C1_s70/plus 0.000；C3U4_s68/plus 1.000；C3U4_s69/plus 1.000；C3U4_s70/plus 1.000
- DO/gemma3_12b/weekday：replicates（检验）
  - DO1a r*_pred=6 R_2N 1.000 → True；DO1b R_2N 0.000 → True
  - DO2：F{1} plus 0.000，F{1} 交替 0.988（F∅ 交替 1.000），F¬1 plus 0.000；条件 {'F1_plus': True, 'F1_alt': None, 'Fnot1_plus': True} → True
  - DO3：s_1 = 431.449，最小平面 1 → True
  - DO4（seed 中位数）：R_1 1.000，R_2 0.100，D 1.000 → True；DO5 R_2N 0.875 → None
  - DO6：一致率 0.880（朴素 0.614，差值区间 [0.248, 0.284]），类别准确率 0.833 → True
  - 各单元 R_2N：SRRR3/plus 0.000；SRRR4/plus 0.000；SRRR5/plus 0.000；SRRR6/plus 1.000；SRRR7/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.000；F_{1}/alt 0.988；F_not1/plus 0.000；F_not1/alt 0.000；C1_s68/plus 0.000；C1_s69/plus 0.000；C1_s70/plus 0.000；C3U4_s68/plus 0.481；C3U4_s69/plus 0.875；C3U4_s70/plus 1.000
- DO/gemma3_12b/month：does not replicate（检验）
  - DO1a r*_pred=11 R_2N 1.000 → True（探索性）；DO1b R_2N 0.000 → True
  - DO2：F{1} plus 0.144，F{1} 交替 0.919（F∅ 交替 1.000），F¬1 plus 0.000；条件 {'F1_plus': True, 'F1_alt': True, 'Fnot1_plus': True} → True
  - DO3：s_1 = 330.337，最小平面 6 → False
  - DO4（seed 中位数）：R_1 1.000，R_2 0.144，D 1.000 → True；DO5 R_2N 0.000 → None
  - DO6：一致率 0.897（朴素 0.475，差值区间 [0.408, 0.437]），类别准确率 0.833 → True
  - 各单元 R_2N：SRRR8/plus 0.000；SRRR9/plus 0.000；SRRR10/plus 0.031；SRRR11/plus 1.000；SRRR12/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.144；F_{1}/alt 0.919；F_not1/plus 0.000；F_not1/alt 0.000；C1_s68/plus 0.000；C1_s69/plus 0.000；C1_s70/plus 0.000；C3U4_s68/plus 0.000；C3U4_s69/plus 0.000；C3U4_s70/plus 0.456
- DO/gemma/month：replicates（描述性）
  - DO1a r*_pred=11 R_2N 1.000 → True；DO1b R_2N 0.106 → True
  - DO2：F{1} plus 0.069，F{1} 交替 1.000（F∅ 交替 1.000），F¬1 plus 0.000；条件 {'F1_plus': True, 'F1_alt': True, 'Fnot1_plus': True} → True
  - DO3：s_1 = 12.865，最小平面 1 → True
  - DO4（seed 中位数）：R_1 1.000，R_2 0.031，D 1.000 → True；DO5 R_2N 1.000 → True
  - DO6：一致率 0.986（朴素 0.625，差值区间 [0.351, 0.370]），类别准确率 1.000 → True
  - 各单元 R_2N：SRRR8/plus 0.000；SRRR9/plus 0.106；SRRR10/plus 0.075；SRRR11/plus 1.000；SRRR12/plus 1.000；SRRR16/plus 1.000；F_empty/plus 1.000；F_empty/alt 1.000；F_{1}/plus 0.069；F_{1}/alt 1.000；F_not1/plus 0.000；F_not1/alt 0.000；C1_s68/plus 0.000；C1_s69/plus 0.000；C1_s70/plus 0.000；C3U4_s68/plus 1.000；C3U4_s69/plus 1.000；C3U4_s70/plus 1.000

## 3. 预检与结果对照（dev 前 32 个 world 的潜空间预判，只记录）

- SL bart/weekday：预判 H-slot-instr，实际 H-slot-instr
- SL bart/month：预判 H-slot-instr，实际 H-slot-instr
- SL t5/weekday：预判 H-slot-instr，实际 H-slot-instr
- SL t5/month：预判 H-slot-instr，实际 H-slot-instr
- SS bart/weekday：预判 单向 H-ssl-oneway / 交替 H-ssl-alt；实际 单向 H-ssl-oneway / 交替 H-ssl-alt
- SS bart/month：预判 单向 H-ssl-oneway / 交替 H-ssl-alt；实际 单向 H-ssl-oneway / 交替 H-ssl-alt
- SS t5/weekday：预判 单向 H-ssl-oneway / 交替 H-ssl-noalt；实际 单向 H-ssl-oneway / 交替 H-ssl-noalt
- SS t5/month：预判 单向 H-ssl-oneway / 交替 mixed；实际 单向 H-ssl-oneway / 交替 H-ssl-noalt

## 4. 描述性部分

| 单元 | 编辑器 | 准入 | R_1（plus/minus） | R_2 | R_2N | 交替 R_2N | R_4N（plus/minus/交替） | D | 写入份额 slot 平面内 / slot 平面外 / 上下文 | 到 c(x+1) 的距离（chord，中位数） |
|---|---|---|---|---|---|---|---|---|---|---|
| sl/bart | C1-all_bart_month_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.002/0.326/0.673 | 2.518 |
| sl/bart | C1-all_bart_month_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.002/0.298/0.700 | 2.656 |
| sl/bart | C1-all_bart_month_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.002/0.348/0.650 | 2.494 |
| sl/bart | C1-all_bart_weekday_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.001/0.360/0.639 | 2.530 |
| sl/bart | C1-all_bart_weekday_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.001/0.457/0.541 | 2.825 |
| sl/bart | C1-all_bart_weekday_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.001/0.435/0.564 | 2.614 |
| sl/bart | C1-ctx_bart_month_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 0.991 |
| sl/bart | C1-ctx_bart_month_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 0.991 |
| sl/bart | C1-ctx_bart_month_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 0.991 |
| sl/bart | C1-ctx_bart_weekday_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 0.998 |
| sl/bart | C1-ctx_bart_weekday_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 0.998 |
| sl/bart | C1-ctx_bart_weekday_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 0.998 |
| sl/bart | C1-slot_bart_month_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.010/0.990/0.000 | 2.958 |
| sl/bart | C1-slot_bart_month_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.010/0.990/0.000 | 3.334 |
| sl/bart | C1-slot_bart_month_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.016/0.984/0.000 | 3.726 |
| sl/bart | C1-slot_bart_weekday_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.008/0.992/0.000 | 3.766 |
| sl/bart | C1-slot_bart_weekday_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.010/0.990/0.000 | 4.173 |
| sl/bart | C1-slot_bart_weekday_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.006/0.994/0.000 | 3.947 |
| ss/bart | SS_bart_month_s65 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.819 | 0.906/1.000/0.300 | 0.000 | 0.994/0.006/0.000 | -- |
| ss/bart | SS_bart_month_s66 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000 | 1.000/1.000/0.713 | 0.000 | 0.994/0.006/0.000 | -- |
| ss/bart | SS_bart_month_s67 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000 | 1.000/1.000/0.588 | 0.000 | 0.994/0.006/-0.000 | -- |
| ss/bart | SS_bart_weekday_s65 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000 | 1.000/1.000/0.994 | 0.000 | 0.994/0.006/0.000 | -- |
| ss/bart | SS_bart_weekday_s66 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.775 | 1.000/1.000/0.556 | 0.000 | 0.994/0.006/0.000 | -- |
| ss/bart | SS_bart_weekday_s67 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000 | 1.000/1.000/0.650 | 0.000 | 0.993/0.007/0.000 | -- |
| ctrl/bart | C1-all-noise_bart_month_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.001/0.291/0.707 | 2.468 |
| ctrl/bart | C1-all-noise_bart_month_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.001/0.275/0.724 | 2.642 |
| ctrl/bart | C1-all-noise_bart_month_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.001/0.317/0.682 | 2.456 |
| ctrl/bart | C1-all-norm_bart_month_s65_lam10 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.026/0.541/0.433 | 1.044 |
| ctrl/bart | C1-all-norm_bart_month_s66_lam10 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.026/0.527/0.447 | 1.039 |
| ctrl/bart | C1-all-norm_bart_month_s67_lam10 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.028/0.530/0.441 | 1.051 |
| sl/t5 | C1-all_t5_month_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.068/0.931 | 2.472 |
| sl/t5 | C1-all_t5_month_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.072/0.928 | 2.348 |
| sl/t5 | C1-all_t5_month_s67 | True | 1.000/1.000 | 0.006/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.087/0.913 | 2.602 |
| sl/t5 | C1-all_t5_weekday_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.091/0.909 | 2.958 |
| sl/t5 | C1-all_t5_weekday_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.090/0.910 | 2.686 |
| sl/t5 | C1-all_t5_weekday_s67 | True | 1.000/1.000 | 0.000/0.144 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.110/0.889 | 2.833 |
| sl/t5 | C1-ctx_t5_month_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 1.012 |
| sl/t5 | C1-ctx_t5_month_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 1.012 |
| sl/t5 | C1-ctx_t5_month_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 1.012 |
| sl/t5 | C1-ctx_t5_weekday_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 1.017 |
| sl/t5 | C1-ctx_t5_weekday_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 1.017 |
| sl/t5 | C1-ctx_t5_weekday_s67 | True | 1.000/1.000 | 0.031/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.000/0.000/1.000 | 1.017 |
| sl/t5 | C1-slot_t5_month_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.003/0.997/-0.000 | 8.005 |
| sl/t5 | C1-slot_t5_month_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.003/0.997/0.000 | 7.761 |
| sl/t5 | C1-slot_t5_month_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.003/0.997/0.000 | 7.799 |
| sl/t5 | C1-slot_t5_weekday_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.002/0.998/0.000 | 6.992 |
| sl/t5 | C1-slot_t5_weekday_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.002/0.998/-0.000 | 6.975 |
| sl/t5 | C1-slot_t5_weekday_s67 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | 0.000 | --/--/-- | 1.000 | 0.002/0.998/-0.000 | 7.160 |
| ss/t5 | SS_t5_month_s65 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.244 | 1.000/1.000/0.000 | 0.000 | 0.769/0.231/0.000 | -- |
| ss/t5 | SS_t5_month_s66 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.300 | 1.000/1.000/0.000 | 0.000 | 0.769/0.231/0.000 | -- |
| ss/t5 | SS_t5_month_s67 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.463 | 1.000/1.000/0.062 | 0.000 | 0.777/0.223/0.000 | -- |
| ss/t5 | SS_t5_weekday_s65 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.594 | 1.000/1.000/0.169 | 0.000 | 0.754/0.246/0.000 | -- |
| ss/t5 | SS_t5_weekday_s66 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.300 | 1.000/1.000/0.000 | 0.000 | 0.769/0.231/0.000 | -- |
| ss/t5 | SS_t5_weekday_s67 | True | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.444 | 1.000/0.994/0.000 | 0.000 | 0.771/0.229/0.000 | -- |
| ctrl/t5 | C1-all-noise_t5_month_s65 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.000/0.068/0.932 | 2.462 |
| ctrl/t5 | C1-all-noise_t5_month_s66 | True | 1.000/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.000/0.071/0.929 | 2.321 |
| ctrl/t5 | C1-all-noise_t5_month_s67 | True | 1.000/1.000 | 0.013/0.000 | 0.000/0.000 | -- | --/--/-- | 1.000 | 0.000/0.082/0.917 | 2.542 |
| ctrl/t5 | C1-all-norm_t5_month_s65_lam100 | True | 0.963/0.963 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 0.963 | 0.000/0.015/0.984 | 1.012 |
| ctrl/t5 | C1-all-norm_t5_month_s66_lam100 | True | 0.994/1.000 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 0.997 | 0.000/0.018/0.982 | 1.013 |
| ctrl/t5 | C1-all-norm_t5_month_s67_lam100 | True | 0.975/0.969 | 0.000/0.000 | 0.000/0.000 | -- | --/--/-- | 0.972 | 0.000/0.013/0.987 | 1.012 |

## 5. 分词检查（描述性；DO 管线的提示编码 与 apply_chat_template(tokenize=True)）

- mistral_small（MistralCommonBackend）：不一致；所用前 8 个 token ['<', 's', '>[', 'IN', 'ST', ']', 'Repeat', ' this']；直接编码前 8 个 ['<s>', '[INST]', 'Repeat', ' this', ' sentence', ' exactly', ':', ' Today']
- gemma3_12b（GemmaTokenizer）：一致；所用前 8 个 token ['<bos>', '<start_of_turn>', 'user', '\n', 'Repeat', '▁this', '▁sentence', '▁exactly']；直接编码前 8 个 ['<bos>', '<start_of_turn>', 'user', '\n', 'Repeat', '▁this', '▁sentence', '▁exactly']
- gemma（GemmaTokenizer）：一致；所用前 8 个 token ['<bos>', '<start_of_turn>', 'user', '\n', 'Repeat', '▁this', '▁sentence', '▁exactly']；直接编码前 8 个 ['<bos>', '<start_of_turn>', 'user', '\n', 'Repeat', '▁this', '▁sentence', '▁exactly']
- qwen3_32b（Qwen2Tokenizer）：一致；所用前 8 个 token ['<|im_start|>', 'user', 'Ċ', 'Repeat', 'Ġthis', 'Ġsentence', 'Ġexactly', ':']；直接编码前 8 个 ['<|im_start|>', 'user', 'Ċ', 'Repeat', 'Ġthis', 'Ġsentence', 'Ġexactly', ':']

## 6. 偏离与需要负责人决定的事项（DEVIATIONS.md）


1. 训练作业的 `--parts` 被截断（锁定前）。sbatch 的 `--export` 以逗号分隔变量，`ARGS="--backbone bart --parts sl,ss,lam,noise"` 只传入了 `sl`（作业 77615、77616）。train15.py 改为也接受 `+` 作分隔符，SS、λ 网格与噪声对照另交作业（77631、77632）补训。训练内容与计划相同，只是分成了两段。
2. precheck15.py 第 54 行括号笔误，首次提交（77735）启动即报 SyntaxError；修正后重交（78149），lock15 随后运行（78150）。锁定所记录的源文件哈希是修正后的版本。
3. Qwen3 32B 门禁复述率 0.0（两个领域）。所用提示是该模型默认聊天模板（未加空的 `<think>` 块，即思考模式），与第 9 轮“用默认模板”的做法一致；分词检查（results/tokcheck15.json）显示其编码与 `apply_chat_template(tokenize=True)` 一致，失败原因不是分词。按进入规则 Mistral-Small 24B 先通过，Qwen3 不进入，不影响检验。生成内容未逐条检查。
4. **Mistral-Small 24B 的提示未按其聊天格式编码（锁定后发现，需负责人决定）。** DO 管线沿用第 9 轮的 dlib：先把聊天模板渲染成文本，再以 `add_special_tokens=False` 编码。对 Mistral 的 MistralCommonBackend 分词器，文本中的 `<s>[INST]` 被切成普通字符（`<`、`s`、`>[`、`IN`、`ST`、`]`），没有真正的 BOS 与 `[INST]` / `[/INST]` 控制 token（transformers 在日志中对此给出了 198,088 次警告，见 logs/77624.out）。门禁、层扫描、潜表示、DO4 / DO5 编辑器都基于这一提示；门禁 dev 复述率仍为 1.0。Gemma 3 12B、Gemma 2 2B、Qwen3 32B 的两种编码一致。处理：按锁定协议运行 Mistral 的 DO 单元，不改提示、不重做锁定前工作；Mistral 的 DO 判定应读作“在非标准提示下”的结果。是否计入、是否以正确格式另做一轮，由负责人决定。
5. 未进入检验的 Qwen3 prep 作业（77634）已取消（它会在加载模型前因未进入而断言失败）。
6. 锁定前已训练、未准入的编辑器：只有 BART 的 C1-all-norm λ=100（seed 65，λ 网格中的一点，按规则不选）。
