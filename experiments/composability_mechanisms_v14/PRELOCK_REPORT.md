# v15 锁定前报告（PRELOCK_REPORT，由 lock15.py 从结果文件生成）

- 计划：`paper/PLAN_v15.md`（SHA256 cccc6ae892cbe837…）。
- 结论：全部条件满足，已写 protocol.json（locked: true）。

## 1. 自行锁定的条件

- sl_ss_admission：满足
- do_new_model：满足
- budget：满足
- no_unplanned_choice：满足

## 2. SL 与 SS 的准入（dev 第 1 步，plus / minus）

| 编辑器 | 骨干 | 领域 | 准入 / 训练 | seed：plus / minus（更新数） |
|---|---|---|---|---|
| C1-slot | bart | weekday | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-slot | bart | month | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-slot | t5 | weekday | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-slot | t5 | month | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-ctx | bart | weekday | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-ctx | bart | month | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-ctx | t5 | weekday | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-ctx | t5 | month | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-all | bart | weekday | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-all | bart | month | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-all | t5 | weekday | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| C1-all | t5 | month | 3 / 3 | 65: 1.000 / 1.000（600）；66: 1.000 / 1.000（600）；67: 1.000 / 1.000（600） |
| SS | bart | weekday | 3 / 3 | 65: 1.000 / 1.000（1200）；66: 1.000 / 1.000（1200）；67: 1.000 / 1.000（1200） |
| SS | bart | month | 3 / 3 | 65: 1.000 / 1.000（1200）；66: 1.000 / 1.000（1200）；67: 1.000 / 1.000（1200） |
| SS | t5 | weekday | 3 / 3 | 65: 1.000 / 1.000（1200）；66: 1.000 / 1.000（1200）；67: 1.000 / 1.000（1200） |
| SS | t5 | month | 3 / 3 | 65: 1.000 / 1.000（1200）；66: 1.000 / 1.000（1200）；67: 1.000 / 1.000（1200） |

## 3. 描述性对照

- bart：λ 网格（seed 65）0.1: 1.000 / 1.000；1.0: 1.000 / 1.000；10.0: 1.000 / 1.000；100.0: 0.000 / 0.299；选定 λ = 10.0
  - C1-all-noise_bart_month_s65：准入 True（600 次更新）
  - C1-all-noise_bart_month_s66：准入 True（600 次更新）
  - C1-all-noise_bart_month_s67：准入 True（600 次更新）
  - C1-all-norm_bart_month_s65_lam0.1：准入 True（600 次更新）
  - C1-all-norm_bart_month_s65_lam1：准入 True（600 次更新）
  - C1-all-norm_bart_month_s65_lam10：准入 True（600 次更新）
  - C1-all-norm_bart_month_s65_lam100：准入 False（600 次更新）
  - C1-all-norm_bart_month_s66_lam10：准入 True（600 次更新）
  - C1-all-norm_bart_month_s67_lam10：准入 True（600 次更新）
- t5：λ 网格（seed 65）0.1: 1.000 / 1.000；1.0: 1.000 / 1.000；10.0: 1.000 / 1.000；100.0: 0.982 / 0.982；选定 λ = 100.0
  - C1-all-noise_t5_month_s65：准入 True（600 次更新）
  - C1-all-noise_t5_month_s66：准入 True（600 次更新）
  - C1-all-noise_t5_month_s67：准入 True（600 次更新）
  - C1-all-norm_t5_month_s65_lam0.1：准入 True（600 次更新）
  - C1-all-norm_t5_month_s65_lam1：准入 True（600 次更新）
  - C1-all-norm_t5_month_s65_lam10：准入 True（600 次更新）
  - C1-all-norm_t5_month_s65_lam100：准入 True（600 次更新）
  - C1-all-norm_t5_month_s66_lam100：准入 True（600 次更新）
  - C1-all-norm_t5_month_s67_lam100：准入 True（600 次更新）

## 4. DO

门禁（token 检查与 dev 复述率）：

- mistral_small（revision 9527884be6e5）weekday：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过
- mistral_small（revision 9527884be6e5）month：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过
- qwen3_32b（revision 9216db5781bf）weekday：复述率 0.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，未通过
- qwen3_32b（revision 9216db5781bf）month：复述率 0.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，未通过
- gemma3_12b（revision 96b6f1eccf38）weekday：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过
- gemma3_12b（revision 96b6f1eccf38）month：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过
- gemma（revision 299a8560bedf）month：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过

进入检验：{"mistral_small": {"domains": ["weekday", "month"], "role": "test"}, "gemma3_12b": {"domains": ["weekday", "month"], "role": "test"}, "gemma": {"domains": ["month"], "role": "descriptive (the eighth-round pilot decoded Gemma 2 2B month chains on confirm7)"}}

- mistral_small：层 16（MistralForCausalLM，model.layers）；角色：test
  - weekday：r*_pred = 6，基算子 dev 单步 1.000；编辑器 C1/s68 1.000（600）准入；C1/s69 1.000（600）准入；C1/s70 1.000（600）准入；C3U4/s68 1.000（1200）准入；C3U4/s69 1.000（1200）准入；C3U4/s70 1.000（1200）准入
    - dev 预检（保留 / 放弃）：DO1a 1.000 → 保留；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 0.781 → 放弃；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 1.000 → 保留
  - month：r*_pred = 11，基算子 dev 单步 1.000；编辑器 C1/s68 1.000（600）准入；C1/s69 1.000（600）准入；C1/s70 1.000（600）准入；C3U4/s68 1.000（1200）准入；C3U4/s69 1.000（1200）准入；C3U4/s70 1.000（1200）准入
    - dev 预检（保留 / 放弃）：DO1a 1.000 → 保留；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 0.938 → 保留；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 1.000 → 保留
- gemma3_12b：层 18（Gemma3ForConditionalGeneration，model.language_model.layers）；角色：test
  - weekday：r*_pred = 6，基算子 dev 单步 1.000；编辑器 C1/s68 1.000（600）准入；C1/s69 1.000（600）准入；C1/s70 1.000（600）准入；C3U4/s68 1.000（1200）准入；C3U4/s69 1.000（1200）准入；C3U4/s70 1.000（1200）准入
    - dev 预检（保留 / 放弃）：DO1a 1.000 → 保留；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 0.500 → 放弃；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 0.094 → 放弃
  - month：r*_pred = 11，基算子 dev 单步 1.000；编辑器 C1/s68 1.000（600）准入；C1/s69 1.000（600）准入；C1/s70 1.000（600）准入；C3U4/s68 1.000（1200）准入；C3U4/s69 1.000（1200）准入；C3U4/s70 1.000（2400）准入
    - dev 预检（保留 / 放弃）：DO1a 0.938 → 放弃；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 0.500 → 保留；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 0.000 → 放弃
- gemma：层 10（Gemma2ForCausalLM，model.layers）；角色：descriptive (the eighth-round pilot decoded Gemma 2 2B month chains on confirm7)
  - month：r*_pred = 11，基算子 dev 单步 1.000；编辑器 C1/s68 1.000（600）准入；C1/s69 1.000（600）准入；C1/s70 1.000（600）准入；C3U4/s68 1.000（1200）准入；C3U4/s69 1.000（1200）准入；C3U4/s70 1.000（1200）准入
    - dev 预检（保留 / 放弃）：DO1a 1.000 → 保留；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 1.000 → 保留；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 1.000 → 保留

## 5. 预检（dev 前 32 个 world，潜空间模拟，只记录）

- SL bart/weekday：预判 H-slot-instr（预期 H-slot-instr）；s65: instr；s66: instr；s67: instr
- SL bart/month：预判 H-slot-instr（预期 H-slot-instr）；s65: instr；s66: instr；s67: instr
- SL t5/weekday：预判 H-slot-instr（预期 H-slot-instr）；s65: instr；s66: instr；s67: instr
- SL t5/month：预判 H-slot-instr（预期 H-slot-instr）；s65: instr；s66: instr；s67: instr
- SS bart/weekday：单向预判 H-ssl-oneway（预期 H-ssl-oneway），交替预判 H-ssl-alt（无预期）；s65: holds / alt；s66: holds / mixed；s67: holds / alt
- SS bart/month：单向预判 H-ssl-oneway（预期 H-ssl-oneway），交替预判 H-ssl-alt（无预期）；s65: holds / alt；s66: holds / alt；s67: holds / alt
- SS t5/weekday：单向预判 H-ssl-oneway（预期 H-ssl-oneway），交替预判 H-ssl-noalt（无预期）；s65: holds / mixed；s66: holds / noalt；s67: holds / noalt
- SS t5/month：单向预判 H-ssl-oneway（预期 H-ssl-oneway），交替预判 mixed（无预期）；s65: holds / noalt；s66: holds / mixed；s67: holds / mixed

## 6. 锁定后用量估计（GPU 小时）

- G15-0/bart：0.09
- SL/bart：0.20
- SS/bart：0.16
- controls/bart：0.12
- G15-0/t5：0.17
- SL/t5：1.25
- SS/t5：0.86
- controls/t5：0.41
- DO/mistral_small：0.54
- DO/gemma3_12b：0.84
- DO/gemma：0.30
- 合计 4.93；削减 无；削减后 4.93（上限 30）

