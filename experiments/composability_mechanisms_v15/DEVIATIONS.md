# v16 偏离记录（DEVIATIONS）

1. 分词检查首次提交（作业 78375）在描述性的 CE 目标检查处报错退出：mistral_common 不接受以 assistant 回合结尾的对话（InvalidMessageStructureException）。改为出错时以 `continue_final_message=True` 编码（不含结束 token）并记下原因，重交为 78376，全部通过。锁定所记录的 tokcheck16.py 哈希是修正后的版本；要求检查（新路径与直接编码、与 v15 逐 token 比较）的代码未改。
2. 预检跑了两次：78439 在 DO-Q 的准备完成之前提交，用来提前验证 precheck16 的代码（只含 SS-P 与 DO-M）；DO-Q 准备完成后重跑为 78474，覆盖了同名输出。两次的 SS-P 与 DO-M 预检数值逐项相同；锁定（78475）读的是 78474 的输出。两次都只在 dev 前 32 个 world 上做潜空间模拟，没有解码。
