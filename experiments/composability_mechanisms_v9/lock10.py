"""v10 lock (CPU; PLAN v10 section 4). Run only after the lead has confirmed the prediction list, the thresholds, the TF betas, the ORD gate
and the cell counts (results/prelock_review.json). Writes protocol.json: predictions (verbatim, PLAN v10 section 3 with the operational
choices of DEVIATIONS 2-5 as confirmed), operational rules, seed registry, chosen betas, training admissions, ORD audit and gate, RK fit
hashes, the SHA256 of the per-world latent predictions (sim10 confirm), data and source hashes. Asserts: no confirmation decoded output
exists (no chain shard, no chains10 / analyze10 output); seed registry, smoke tests and the lead's confirmation recorded."""
import time
from symutil import *

PREDICTIONS = {
    'G10_0': '锁定后的健全性闸门：基算子 RRR-16（v4 拟合）在模板 0 的 weekday 与 month 上、两种骨干，单向 R_2N ≥ 0.95；不通过即停止排查。',
    'CV': ('每个（骨干，领域，放置方式 CVc1 / CVslot），3 个 seed 中至少 2 个满足才算。H-const-instr：R_1 ≥ 0.90、R_2 ≤ 0.20、D ≥ 0.80。'
           'H-const-weak：R_1 ≤ 0.50。其他记为 mixed。CVst 为描述性对照。负责人的预期：H-const-instr。'),
    'TF': ('每个（目标函数 TFcyc / TFinv / TFcycU，骨干，领域），以通过准入的 seed 中的多数（超过一半）为准。H-target-needed：单向 R_2N ≤ 0.20。'
           'H-closure-suffices：单向 R_2N ≥ 0.90 且 D ≤ 0.20。其他记为 mixed；没有 seed 通过准入记为"没学会目标"。'
           '负责人的预期：TFcyc 与 TFinv 为 H-target-needed；TFcycU 不登记预期（双侧）。'),
    'RK': ('只对 RK-full 的 r* > N−1 的格子判定（r* = 网格中单向 R_2N ≥ 0.95 的最小秩；没有则记为 > 最大秩）。在 r = N−1：'
           'H-neither：RK-world ≤ 0.50；否则 H-tokens：RK-slot ≥ 0.95 且 RK-full ≤ 0.50；否则 H-worlds：RK-slot ≤ 0.50 且 RK-world ≥ 0.95；其他 mixed。'),
    'RK_fund': '（确认性，见 DEVIATIONS 5）在判定的格子里，r = N−1 时 RK-full 的 ρ_1 在各平面中最小（加一与减一平均）；至少 2/3 的格子满足记为 H-fund-first-real，否则写出最小的是哪个平面。',
    'ORD_C1': '（确认性，闸门已通过）C1（seed 中位数）：R_1 ≥ 0.90、R_2 ≤ 0.20、D ≥ 0.80。含义：指令写入不依赖循环结构。',
    'ORD_state': '（确认性）RRR-16 与 C3-U4（seed 中位数）：加一与减一路径的 R_6 都 ≥ 0.90。RRR-11 为描述性。',
    'HP': '描述性：沿单向链的各平面偏差 d_k(t) 的中位数与 90% 分位数。',
    'PB': '预先登记的估计（confirm 早已解码，不是盲预测，不做方向性判定）：七种预测器在三个总体上的一致率、成功与失败方向的精确率与召回率、与主读出的配对差，附 world 簇 bootstrap 95% CI。',
    'DA': '描述性：D ≤ 0.20 ⇒ 可组合 的误放率；D ≥ 0.50 ⇒ 指令写入 的检出率。', 'DR': '描述性：17 条被移除或降级的条件表与两种确认率。', 'ST': '描述性：表 1 每行的 n、点值与 CI。',
}
OPERATIONAL = {
    'general': ('R_k = 解码后第 1..k 步都成功的 world 比例；路径从 world 起点开始（ORD 从 start_plus / start_minus）。单向 R_2N = 加一路径 2N 步。'
                'D = 第 1 步解码可解析的 world 中，锁定读出（循环领域为投票模型，ORD 为最近的干净槽位编码）与解码状态不同的比例。'
                'CV 与 ORD-C1 的 R_1、R_2、D 取加一与减一路径的平均；TF 与 RK 用加一路径（DEVIATIONS 4）。'
                'confirm 集：weekday、month 为 confirm7；hour、compass8 为 confirm5（RK，DEVIATIONS 3）；ORD 为本轮新建的 confirm。'),
    'design_rule_1': '区分力预检只记录 dev 模拟值；任何条件都不因 dev 模拟被移除或降级（PLAN v10 第 2 节）。',
    'admission': 'TFcyc / TFinv / ORD-C1：dev 第 1 步成功率 ≥ 0.90；TFcycU / ORD-C3U4：dev 第 1–4 步 R_4 ≥ 0.90；不过则两倍更新次数重训一次，仍不过记为"没学会目标"。CV 不设准入。',
    'beta': 'DEVIATIONS 2：每个（目标函数，骨干，领域）用 seed 50 在 β ∈ {0.1, 1, 10} 上训练，取 dev 第 1 步成功率 ≥ 0.90 的最大 β。',
}
LOCKED10 = ['symutil.py', 'sym5_semantics.py', 'sym5_evaluator.py', 'lib10.py', 'lcore.py', 'cells10.py', 'sim10.py', 'chains10.py', 'analyze10.py', 'pb_cells.py',
            'pb.py', 'pb_analyze.py', 'hp.py', 'prelock.py', 'seed_registry10.py', 'rk_fit.py', 'train10.py', 'prep_ord.py', 'ord_gate.py', 'job_gpu.slurm', 'job_cpu.slurm']


def main():
    require_slurm(); t0 = time.time(); rv = read(ROOT / 'results/prelock_review.json'); lc = ROOT / 'data/lead_confirmation.json'
    assert lc.exists() and read(lc).get('confirmed') is True, 'the lead has not confirmed the pre-lock review (data/lead_confirmation.json)'
    sh = ROOT / 'results/shards'; assert not sh.exists() or not any(sh.glob('chain_*')), 'confirm decoded output exists before the lock'
    for pat in ('chains10_*_complete.json', 'predictions.json', 'pb_analysis.json'): assert not list((ROOT / 'results').glob(pat)), pat
    sec = dict(seed_registry=read(ROOT / 'seed_registry.json'), ord_audit=read(ROOT / 'results/ord_audit.json'),
               ord_gate={bb: read(ROOT / f'results/ord_gate_{bb}.json')['dev']['rate'] for bb in ('bart', 't5')},
               train10={f'{bb}_{p}': read(ROOT / f'results/train10_{bb}_{p}.json') for bb in ('bart', 't5') for p in ('CV', 'TF', 'ORD')},
               sim10={bb: read(ROOT / f'results/sim10_{bb}_summary.json')['sha256'] for bb in ('bart', 't5')},
               smoke={f.stem: read(f)['pass_'] for f in sorted((ROOT / 'local/smoke').glob('*_complete.json'))} | {f.stem: read(f)['pass_'] for f in sorted((ROOT / 'local/smoke').glob('pb_*_summary.json'))},
               prelock_review=dict(sha256=sha(ROOT / 'results/prelock_review.json')), lead_confirmation=read(lc))
    assert sec['seed_registry']['pass_'] and all(sec['smoke'].values()) and sec['smoke'], sec['smoke']
    data = {str(f.relative_to(REPO)): sha(f) for f in sorted((ROOT / 'data').rglob('*')) if f.is_file()}
    for f in sorted((ROOT / 'results').glob('sim10_*.json.gz')) + sorted((ROOT / 'results').glob('pb_*.json.gz')) + sorted((ROOT / 'local').glob('*.pt')): data[str(f.relative_to(REPO))] = sha(f)
    p = dict(experiment='composability_mechanisms_v9 (v10)', plan='PLAN.md', plan_sha256=sha(ROOT / 'PLAN.md'), deviations_sha256=sha(ROOT / 'DEVIATIONS.md'),
             predictions=PREDICTIONS, operational=OPERATIONAL, **sec, sources={f: sha(ROOT / f) for f in LOCKED10}, data=data, locked=True,
             locked_at=time.strftime('%Y-%m-%dT%H:%M:%S'))
    dump('protocol.json', p); print('locked; protocol sha256', sha(ROOT / 'protocol.json'), flush=True)


if __name__ == '__main__':
    main()
