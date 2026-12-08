# v15 偏离记录（DEVIATIONS）

1. 训练作业的 `--parts` 被截断（锁定前）。sbatch 的 `--export` 以逗号分隔变量，`ARGS="--backbone bart --parts sl,ss,lam,noise"` 只传入了 `sl`（作业 77615、77616）。train15.py 改为也接受 `+` 作分隔符，SS、λ 网格与噪声对照另交作业（77631、77632）补训。训练内容与计划相同，只是分成了两段。
2. precheck15.py 第 54 行括号笔误，首次提交（77735）启动即报 SyntaxError；修正后重交（78149），lock15 随后运行（78150）。锁定所记录的源文件哈希是修正后的版本。
3. Qwen3 32B 门禁复述率 0.0（两个领域）。所用提示是该模型默认聊天模板（未加空的 `<think>` 块，即思考模式），与第 9 轮“用默认模板”的做法一致；分词检查（results/tokcheck15.json）显示其编码与 `apply_chat_template(tokenize=True)` 一致，失败原因不是分词。按进入规则 Mistral-Small 24B 先通过，Qwen3 不进入，不影响检验。生成内容未逐条检查。
4. **Mistral-Small 24B 的提示未按其聊天格式编码（锁定后发现，需负责人决定）。** DO 管线沿用第 9 轮的 dlib：先把聊天模板渲染成文本，再以 `add_special_tokens=False` 编码。对 Mistral 的 MistralCommonBackend 分词器，文本中的 `<s>[INST]` 被切成普通字符（`<`、`s`、`>[`、`IN`、`ST`、`]`），没有真正的 BOS 与 `[INST]` / `[/INST]` 控制 token（transformers 在日志中对此给出了 198,088 次警告，见 logs/77624.out）。门禁、层扫描、潜表示、DO4 / DO5 编辑器都基于这一提示；门禁 dev 复述率仍为 1.0。Gemma 3 12B、Gemma 2 2B、Qwen3 32B 的两种编码一致。处理：按锁定协议运行 Mistral 的 DO 单元，不改提示、不重做锁定前工作；Mistral 的 DO 判定应读作“在非标准提示下”的结果。是否计入、是否以正确格式另做一轮，由负责人决定。
5. 未进入检验的 Qwen3 prep 作业（77634）已取消（它会在加载模型前因未进入而断言失败）。
6. 锁定前已训练、未准入的编辑器：只有 BART 的 C1-all-norm λ=100（seed 65，λ 网格中的一点，按规则不选）。
