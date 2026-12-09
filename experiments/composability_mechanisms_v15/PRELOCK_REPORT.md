# v16 锁定前报告（PRELOCK_REPORT，由 lock16.py 从结果文件生成）

- 计划：`paper/PLAN_v16.md`（副本 `PLAN_v16.md`，SHA256 b3aeb9341dd170ee…）。
- 结论：全部条件满足，已写 protocol.json（locked: true）。

## 1. 自行锁定的条件

- ssp_admission：满足
- do_m：满足
- budget：满足
- tokenizer_check：满足
- precheck_done：满足
- no_unplanned_choice：满足

## 2. 分词检查（results/tokcheck16.json）

| 模型 | 分词器 | 模板参数 | 提示数 | 新路径 = apply_chat_template(tokenize=True) | 新路径 = v15 | 批（填充后）= v15 | 要求 | 通过 |
|---|---|---|---|---|---|---|---|---|
| mistral_small | MistralCommonBackend | 无 | 5472 | 5472 | 0 | -- | new == direct for every prompt | 是 |
| qwen3_32b | Qwen2Tokenizer | {'enable_thinking': False} | 5472 | 5472 | 0 | -- | new == direct for every prompt | 是 |
| gemma3_12b | GemmaTokenizer | 无 | 5472 | 5472 | 5472 | 87/87 | new == v15 for every prompt and batch | 是 |
| gemma | GemmaTokenizer | 无 | 5472 | 5472 | 5472 | 87/87 | new == v15 for every prompt and batch | 是 |

示例（新路径的 token）：

- mistral_small：`<s> [INST] Repeat  this  sentence  exactly :  The  ticket  event  is  scheduled  for  Monday .  Its  status  is  completed .  The  ticket  is  black .  There  are   3  copies . [/INST]`
- qwen3_32b：`<|im_start|> user Ċ Repeat Ġthis Ġsentence Ġexactly : ĠThe Ġticket Ġevent Ġis Ġscheduled Ġfor ĠMonday . ĠIts Ġstatus Ġis Ġcompleted . ĠThe Ġticket Ġis Ġblack . ĠThere Ġare Ġ 3 Ġcopies . <|im_end|> Ċ <|im_start|> assistant Ċ <think> ĊĊ </think> ĊĊ`
- gemma3_12b：`<bos> <start_of_turn> user 
 Repeat ▁this ▁sentence ▁exactly : ▁The ▁ticket ▁event ▁is ▁scheduled ▁for ▁Monday . ▁Its ▁status ▁is ▁completed . ▁The ▁ticket ▁is ▁black . ▁There ▁are ▁ 3 ▁copies . <end_of_turn> 
 <start_of_turn> model 
`
- gemma：`<bos> <start_of_turn> user 
 Repeat ▁this ▁sentence ▁exactly : ▁The ▁ticket ▁event ▁is ▁scheduled ▁for ▁Monday . ▁Its ▁status ▁is ▁completed . ▁The ▁ticket ▁is ▁black . ▁There ▁are ▁ 3 ▁copies . <end_of_turn> 
 <start_of_turn> model 
`

## 3. SS-P：子空间 S 与准入

| 骨干 | 领域 | N−1 | S 占 world 中心化方差 | S 占总方差 | 准入 / 训练 | seed：plus / minus（更新数；更新在 S 外的份额） |
|---|---|---|---|---|---|---|
| bart | weekday | 6 | 0.994 | 0.934 | 3 / 3 | 65: 1.000 / 1.000（1200；4.0e-07）；66: 1.000 / 1.000（1200；4.2e-07）；67: 1.000 / 1.000（1200；4.1e-07） |
| bart | month | 11 | 0.995 | 0.951 | 3 / 3 | 65: 1.000 / 1.000（1200；1.2e-07）；66: 1.000 / 1.000（1200；1.2e-07）；67: 1.000 / 1.000（1200；1.2e-07） |
| t5 | weekday | 6 | 0.989 | 0.921 | 3 / 3 | 65: 1.000 / 1.000（1200；1.9e-07）；66: 1.000 / 1.000（1200；1.9e-07）；67: 1.000 / 1.000（1200；1.9e-07） |
| t5 | month | 11 | 0.993 | 0.943 | 3 / 3 | 65: 1.000 / 1.000（1200；2.0e-07）；66: 1.000 / 1.000（1200；2.0e-07）；67: 1.000 / 1.000（1200；1.9e-07） |

## 4. DO-M 与 DO-Q

门禁（状态词单 token 与 dev 复述率）：

- DO-M mistral_small（revision 9527884be6e5，编码 template-ids）weekday：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过
- DO-M mistral_small（revision 9527884be6e5，编码 template-ids）month：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过
- DO-Q qwen3_32b（revision 9216db5781bf，编码 template-ids）weekday：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过
- DO-Q qwen3_32b（revision 9216db5781bf，编码 template-ids）month：复述率 1.000，非单 token 的 world {'train': 0, 'dev': 0, 'confirm7': 0}，通过

进入检验：{"mistral_small": {"unit": "DO-M", "domains": ["weekday", "month"], "role": "test"}, "qwen3_32b": {"unit": "DO-Q", "domains": ["weekday", "month"], "role": "test"}}

- DO-M mistral_small：层 16（MistralForCausalLM，model.layers；并列最优层 [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32]，选层领域 month）
  - 选层曲线（dev 单步 plus）：2: 1.000，4: 1.000，6: 1.000，8: 1.000，10: 1.000，12: 1.000，14: 1.000，16: 1.000，18: 1.000，20: 1.000，22: 1.000，24: 1.000，26: 1.000，28: 1.000，30: 1.000，32: 1.000，34: 0.229，36: 0.000，38: 0.000
  - weekday：r*_pred = 6，基算子 dev 单步 1.000；编辑器 C1/s71 1.000（600）准入；C1/s72 1.000（600）准入；C1/s73 1.000（600）准入；C3U4/s71 1.000（1200）准入；C3U4/s72 1.000（1200）准入；C3U4/s73 1.000（1200）准入
    - dev 预检（前 32 个 world；保留 / 去掉）：DO1a 1.000 → 保留；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 0.781 → 去掉；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 1.000 → 保留
    - DO4_R2 逐 seed 预测：s71: 0.000，s72: 0.000，s73: 0.000
    - DO5 逐 seed 预测：s71: 1.000，s72: 1.000，s73: 1.000
  - month：r*_pred = 11，基算子 dev 单步 1.000；编辑器 C1/s71 1.000（600）准入；C1/s72 1.000（600）准入；C1/s73 1.000（600）准入；C3U4/s71 1.000（1200）准入；C3U4/s72 1.000（1200）准入；C3U4/s73 1.000（1200）准入
    - dev 预检（前 32 个 world；保留 / 去掉）：DO1a 1.000 → 保留；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 0.969 → 保留；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 0.938 → 去掉
    - DO4_R2 逐 seed 预测：s71: 0.000，s72: 0.000，s73: 0.000
    - DO5 逐 seed 预测：s71: 1.000，s72: 0.938，s73: 0.719
- DO-Q qwen3_32b：层 28（Qwen3ForCausalLM，model.layers；并列最优层 [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54]，选层领域 month）
  - 选层曲线（dev 单步 plus）：2: 1.000，4: 1.000，6: 1.000，8: 1.000，10: 1.000，12: 1.000，14: 1.000，16: 1.000，18: 1.000，20: 1.000，22: 1.000，24: 1.000，26: 1.000，28: 1.000，30: 1.000，32: 1.000，34: 1.000，36: 1.000，38: 1.000，40: 1.000，42: 1.000，44: 1.000，46: 1.000，48: 1.000，50: 1.000，52: 1.000，54: 1.000，56: 0.503，58: 0.398，60: 0.000，62: 0.000
  - weekday：r*_pred = 6，基算子 dev 单步 1.000；编辑器 C1/s71 1.000（600）准入；C1/s72 1.000（600）准入；C1/s73 1.000（600）准入；C3U4/s71 1.000（1200）准入；C3U4/s72 1.000（1200）准入；C3U4/s73 1.000（1200）准入
    - dev 预检（前 32 个 world；保留 / 去掉）：DO1a 1.000 → 保留；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 0.906 → 保留；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 1.000 → 保留
    - DO4_R2 逐 seed 预测：s71: 0.000，s72: 0.000，s73: 0.000
    - DO5 逐 seed 预测：s71: 1.000，s72: 0.406，s73: 1.000
  - month：r*_pred = 11，基算子 dev 单步 1.000；编辑器 C1/s71 1.000（600）准入；C1/s72 1.000（600）准入；C1/s73 1.000（600）准入；C3U4/s71 1.000（1200）准入；C3U4/s72 1.000（1200）准入；C3U4/s73 1.000（1200）准入
    - dev 预检（前 32 个 world；保留 / 去掉）：DO1a 1.000 → 保留；DO1b 0.000 → 保留；DO2_F1_plus 0.000 → 保留；DO2_F1_alt 1.000 → 保留；DO2_Fnot1_plus 0.000 → 保留；DO4_R2 0.000 → 保留；DO5 1.000 → 保留
    - DO4_R2 逐 seed 预测：s71: 0.000，s72: 0.000，s73: 0.000
    - DO5 逐 seed 预测：s71: 1.000，s72: 1.000，s73: 0.969

## 5. SS-P 预检（dev 前 32 个 world，潜空间模拟，只记录）

- bart/weekday：单向预判 H-ssp-oneway（预期 H-ssp-oneway），交替预判 H-ssp-alt（预期 H-ssp-alt）
  - s65：R_2N plus / minus / alt = 1.000 / 1.000 / 1.000；v15 SS 同 seed：1.000 / 1.000 / 1.000
  - s66：R_2N plus / minus / alt = 1.000 / 1.000 / 0.812；v15 SS 同 seed：1.000 / 1.000 / 0.781
  - s67：R_2N plus / minus / alt = 1.000 / 1.000 / 1.000；v15 SS 同 seed：1.000 / 1.000 / 1.000
- bart/month：单向预判 H-ssp-oneway（预期 H-ssp-oneway），交替预判 H-ssp-alt（预期 H-ssp-alt）
  - s65：R_2N plus / minus / alt = 1.000 / 1.000 / 0.875；v15 SS 同 seed：1.000 / 1.000 / 0.906
  - s66：R_2N plus / minus / alt = 1.000 / 1.000 / 1.000；v15 SS 同 seed：1.000 / 1.000 / 1.000
  - s67：R_2N plus / minus / alt = 1.000 / 1.000 / 1.000；v15 SS 同 seed：1.000 / 1.000 / 0.938
- t5/weekday：单向预判 H-ssp-oneway（预期 H-ssp-oneway），交替预判 mixed（预期 H-ssp-alt）
  - s65：R_2N plus / minus / alt = 1.000 / 1.000 / 1.000；v15 SS 同 seed：1.000 / 1.000 / 0.875
  - s66：R_2N plus / minus / alt = 1.000 / 1.000 / 0.438；v15 SS 同 seed：1.000 / 1.000 / 0.406
  - s67：R_2N plus / minus / alt = 1.000 / 1.000 / 0.719；v15 SS 同 seed：1.000 / 1.000 / 0.281
- t5/month：单向预判 H-ssp-oneway（预期 H-ssp-oneway），交替预判 mixed（预期 H-ssp-alt）
  - s65：R_2N plus / minus / alt = 1.000 / 1.000 / 0.656；v15 SS 同 seed：1.000 / 1.000 / 0.469
  - s66：R_2N plus / minus / alt = 1.000 / 1.000 / 0.844；v15 SS 同 seed：1.000 / 1.000 / 0.531
  - s67：R_2N plus / minus / alt = 1.000 / 1.000 / 0.969；v15 SS 同 seed：1.000 / 1.000 / 0.812

## 6. 用量（GPU 小时）

- 锁定前已用（sacct，compmech16 的 GPU 作业）：10.12
- 锁定后估计 G16-0/bart：0.10
- 锁定后估计 SS-P/bart：0.20
- 锁定后估计 G16-0/t5：0.14
- 锁定后估计 SS-P/t5：0.56
- 锁定后估计 DO/mistral_small：0.55
- 锁定后估计 DO/qwen3_32b：1.30
- 合计 12.97；削减 无；削减后 12.97（上限 16）

