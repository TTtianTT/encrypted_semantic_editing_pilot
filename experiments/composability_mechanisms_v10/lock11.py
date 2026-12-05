"""v11 lock (CPU; PLAN v11 section 3 item 3). Run only after the lead has confirmed the pre-lock report (data/lead_confirmation.json with
confirmed: true). Writes protocol.json: every prediction, threshold, decision rule and the lead's expectation (verbatim from PLAN v11
section 2), the operational choices (DEVIATIONS as confirmed), the seed registry, the beta grids, the training admissions, the CONS gate,
the PC probes, the FA fits, the pre-check (latent, and the lead-requested dev decoding of PC and TFbeta,
DEVIATIONS 7), and the SHA-256 of data and sources. Asserts: no confirmation decoded output exists before the lock (no chain
shard, no DS / DX run output, no WL confirm output); new seeds disjoint from the historical ones; the lead's confirmation recorded."""
import time
from symutil import *

PREDICTIONS = {
    'G11_0': '锁定后的健全性闸门：模板 0 的 weekday 与 month 上（两种骨干），RRR-16 的单向 R_2N ≥ 0.95；不通过即停止。',
    'PC': ('每个（分支，组合，β），以通过准入的 seed 为准，至少 2 个 seed 通过才判；不足 2 个记为"没学会"。'
           'H-label-state：plus 与 minus 的单向 R_2N 都 ≥ 0.90，且 D ≤ 0.20。H-label-instr：PC1 是两条路径的 R_2 都 ≤ 0.20；PC-U4 是两条路径的单向 R_2N 都 ≤ 0.20。其他 mixed。'
           '单元判定：只要 PC1 或 PC-U4 在某个 β 上、3 个组合中至少 2 个满足 H-label-state，判为"只用标签的状态目标能产生状态写入"；任何（分支，组合，β）都没有 H-label-state，判为"不能"；其余 mixed。'
           'PC-only-U4 为描述性分支。负责人的预期：PC-U4 在 β ∈ {1, 10} 时 3 个组合中至少 2 个为 H-label-state；PC1 在 β = 10 时 BART weekday 为 H-label-state，其余组合无预期；β = 0.1 时两个分支都是 H-label-instr。'),
    'TFB': ('每个（目标函数 TFcyc / TFinv，组合 BART month / T5Gemma month），在整个 β 网格 {0.1, 1, 10, 100, 1000} 上判。'
            'H-tradeoff：没有任何 β 能让至少 2 个通过准入的 seed 在两条路径上都达到单向 R_2N ≥ 0.90。H-tf-state：存在某个 β，至少 2 个通过准入的 seed 在两条路径上都达到单向 R_2N ≥ 0.90，且 D ≤ 0.20。其他 mixed。'
            '没通过准入的编辑器照样解码、照样报告（描述性），不进锁定判定。负责人的预期：4 个（目标函数，组合）全部 H-tradeoff。'),
    'FA': ('每个组合（BART hour、compass8；T5Gemma month、hour、compass8），r = N−1，plus 与 minus 两条单向路径都要满足。'
           'H-fit：FA-as 的单向 R_2N ≤ 0.50，且 FA-ss ≥ 0.95。H-apply：FA-as ≥ 0.95，且 FA-aa ≤ 0.50。其他 mixed。单元判定：5 个组合中至少 3 个满足的那个假设。'
           'FA-w 与 ORD × T5Gemma 为描述性。负责人的预期：H-fit。'),
    'CONS': ('每个（骨干，编辑器族 RRR-16 / S-RRR / C1 / C3-U4）；训练的族以至少 2 个 seed 为准。交替链 I = (M+, W+)^12，共 24 步。'
             'H-het-state：R_het(24) ≥ 0.90。H-het-instr：R_het(3) ≤ 0.20。其他 mixed。闸门 G-wm：两种骨干上两个属性的单属性 RRR-16 单向 R_2N 都 ≥ 0.95，不满足的骨干记为不可评。'
             '负责人的预期：RRR-16、S-RRR、C3-U4 为 H-het-state；C1 为 H-het-instr；C1 的 R_het(2) 无预期，照实报告。冻结的下游读取器为描述性。'),
    'DS': ('beam 4（确认性）：H-ds-same：三个组合中 C1 的 R_2 都 ≤ 0.20；在贪心解码下 RRR-16 与 C3-U4 的单向 R_2N ≥ 0.90 的地方，beam 4 下也都 ≥ 0.90。否则记为"依赖解码策略"并写明哪里。'
           '采样 T = 0.7 为探索性。两者都以干净编码在同一策略下的复原率为参照。负责人的预期：H-ds-same。'),
    'DX': ('D_probe、D_equal、D_re 各自判：H-dx-robust：33 个解码器训练的格子中至少 90% 满足 D_x ≥ 0.5，而其余 165 个格子中至多 5% 满足 D_x ≥ 0.5；否则记为"依赖读出"。'
           'D_re：比值 > 0.5 的 world 为"被标出"；定位不到状态词的 world 剔除，一个格子剔除超过 10% 记为不可评。描述性：AUROC 与误放数。负责人的预期：三者都是 H-dx-robust。'),
    'WL': '描述性：第 1 步写入在槽位平面内、槽位平面外与非槽位 token 上的能量比例（world 中位数，seed 合并）。',
    'DR': '可选：只在其他单元用完、GPU 累计少于 28 小时时运行；H-dr-state：至少 2 个 seed 在两条路径上的单向 R_2N 都 ≥ 0.90；负责人的预期：H-dr-state。',
}
OPERATIONAL = {
    'rule_9': '每个比例都附 n；比例为 0 或 1 时给 Clopper–Pearson 95% 区间；其余用 world 聚类 bootstrap（2000 次，seed 3101）。不写 "at most 0.00" 一类。',
    'rule_8': '每个锁定检验的结果归为三类之一：符合预期、违背预期、无预期。',
    'design_rule_1': '区分力预检只记录 dev 上的值；任何条件都不因 dev 模拟被移除或降级；两个假设在 dev 上预测相同的检验标为"不可区分"，照样运行并报告。',
    'admission': 'PC1、TFβ、CONS C1：dev 第 1 步成功率 ≥ 0.90；PC-U4、CONS C3-U4：dev 上 plus 路径 R_4 ≥ 0.90；不通过的用两倍更新次数重训一次（TFβ 为 1200 次）。PC-only-U4 不设准入。',
    'confirm_sets': 'DEVIATIONS 3：模板 0 单槽位单元沿用各自原来的 confirm 集；CONS 为 confirm11。',
    'paths_and_D': ('R_k：路径上第 1..k 步每一步解码都成功的 world 比例（从 world 起点出发；ORD 从 start_plus / start_minus）。单向 R_2N：plus（或 minus）路径 2N 步。'
                    'D：第 1 步解码可解析的 world 中，锁定读出（投票模型 full）与解码状态不同的比例；PC 与 TFβ 取 plus 与 minus 两条路径 D 的平均（两条路径的 R_2N 都要判，口径同 v10 的 CV）。'
                    'G11-0 按 v10 的 G10-0 判 plus 路径，minus 路径照样报告。'),
    'seed_rules': ('PC：每个（分支，组合，β）以通过准入的 seed 为准（PC-only-U4 为全部 seed，描述性），不足 2 个记为"没学会"；至少 2 个 seed 满足 H-label-state（或 H-label-instr）才成立。'
                   'TFβ：在 β 网格上只用通过准入的 seed，一个 β 至少 2 个通过准入的 seed 才参与判定。CONS 训练的族：至少 2 个 seed。'),
    'DS_reference': 'DS 的"贪心解码下 R_2N ≥ 0.90 的地方"用 ds.py --run 在同一 world、同一代码路径上的贪心解码；C1 的 R_2 ≤ 0.20 要求每个 C1 seed、两条路径都满足。',
    'analysis_code': 'analyze11.py 的文档字符串与代码即操作化定义；cells11.py 事先列出全部格子（规则 6、7）。',
    'DEVIATIONS_7': 'PC 与 TFβ 的 dev 解码链是负责人看过潜空间预检后要求补跑的（results/devdec11.json）；除此之外没有任何改动，假设、阈值、β 网格、seed、准入结果与负责人的预期都不变。',
}
LOCKED11 = ['symutil.py', 'sym5_semantics.py', 'sym5_evaluator.py', 'lib11.py', 'train11.py', 'pc_probes.py', 'prep_wm.py', 'wm_gate.py', 'wm_finalize.py',
            'cons_prep.py', 'fa.py', 'ds.py', 'dx.py', 'wl.py', 'prelock11.py', 'prelock_review11.py', 'seed_registry11.py', 'cells11.py', 'chains11.py',
            'cons11.py', 'analyze11.py', 'tfb_resid11.py', 'lock11.py', 'job_gpu.slurm', 'job_cpu.slurm', 'ledger.sh']


def main():
    require_slurm(); t0 = time.time(); lc = ROOT / 'data/lead_confirmation.json'
    assert lc.exists() and read(lc).get('confirmed') is True, 'the lead has not confirmed the pre-lock report (data/lead_confirmation.json)'
    for d in ('results/shards', 'results/cons_shards', 'results/ds_shards'): sh = ROOT / d; assert not sh.exists() or not any(sh.iterdir()), f'confirm decoded output exists before the lock: {d}'
    for pat in ('chains11_*.json', 'g11_0.json', 'cons_bart.json', 'cons_t5.json', 'ds_bart.json', 'ds_t5.json', 'dx_a.json', 'dx_b_*.json', 'wl_*_confirm*.json', 'tfb_resid_*_confirm.json', 'predictions.json'):
        assert not list((ROOT / 'results').glob(pat)), pat
    reg = read(ROOT / 'seed_registry.json'); assert reg['pass_'] and set(reg['v11_seeds']) <= {53, 54, 55}
    tr = {f.stem: read(f) for f in sorted((ROOT / 'results').glob('train11_*.json'))}
    sec = dict(seed_registry=reg, wm_gate=read(ROOT / 'results/wm_gate.json'), pc_probes=read(ROOT / 'results/pc_probes.json'), tfb_timing=read(ROOT / 'results/tfb_timing_t5.json'),
               train11=tr, betas=dict(PC=[0.1, 1, 10], TFB=[0.1, 1, 10, 100, 1000]), lead_confirmation=read(lc),
               prelock={f.stem: sha(f) for f in sorted((ROOT / 'results').glob('prelock*.json'))}, devdec11_sha256=sha(ROOT / 'results/devdec11.json'),
               devdec11_verdicts=dict(PC={k: c['verdict'] for k, c in read(ROOT / 'results/devdec11.json')['PC']['cells'].items()},
                                      TFB={k: c['verdict'] for k, c in read(ROOT / 'results/devdec11.json')['TFB'].items()}))
    data = {str(f.relative_to(REPO)): sha(f) for f in sorted((ROOT / 'data').rglob('*')) if f.is_file()}
    for f in sorted((ROOT / 'local').glob('*.pt')): data[str(f.relative_to(REPO))] = sha(f)
    p = dict(experiment='composability_mechanisms_v10 (v11)', plan='PLAN.md', plan_sha256=sha(ROOT / 'PLAN.md'), deviations_sha256=sha(ROOT / 'DEVIATIONS.md'),
             predictions=PREDICTIONS, operational=OPERATIONAL, **sec, sources={f: sha(ROOT / f) for f in LOCKED11}, data=data, locked=True,
             locked_at=time.strftime('%Y-%m-%dT%H:%M:%S'))
    dump('protocol.json', p); print('locked; protocol sha256', sha(ROOT / 'protocol.json'), round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
