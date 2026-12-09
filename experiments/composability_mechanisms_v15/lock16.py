"""v16 lock (CPU; PLAN v16 section 3 items 5-6 and the self-lock conditions). Reads every pre-lock result, estimates the GPU use and writes
- results/prelock16.json and PRELOCK_REPORT.md (generated from it; Chinese);
- if every condition holds: protocol.json (locked: true; hypotheses, rules, expectations, seeds, S (hashes, variance shares), admissions,
  DO entry, layers, revisions and file hashes of the models, tokenizer check, pre-check, source and plan hashes) and protocol_lock.json.
  The git tag v16-lock is set on the commit that adds these files.
Self-lock conditions (all; PLAN v16 section 3): SS-P >= 2 admitted seeds in every cell; DO-M: both domains pass the gate and, in each
domain, DO4 and DO5 each have >= 2 admitted seeds (DO-Q: no condition); the estimated GPU use (pre-lock measured + post-lock estimate)
<= 16 h (after the section-5 cuts: first DO-Q, then the third DO-M seed); the tokenizer check passes (section 1); no unplanned choice.
Asserts: nothing decoded on a confirmation set in this directory (no chain shards; no ssp_ / do_run_ / g16_0_ results); seeds 71-73 are
not historical training seeds (registry 42-61; v14 62-64; v15 65-70). SS-P reuses 65-67 by design (paired with v15's SS).
Estimate (GPU hours): BART-base / T5Gemma - seconds per decoded (world, step) from the SS-P admission decodes; DO - seconds per generation
from the v16 gates, plus the measured model-load overhead per job; post-lock work: G16-0 (2 domains x 2 paths x 2N x 160 per backbone),
SS-P (3 paths x 4N x 160 per admitted editor), DO (every do_sim cell and path, 2N steps, the kept confirm7 worlds; latents re-used);
pre-lock: the measured elapsed time of every GPU job named compmech16 (sacct)."""
import hashlib
import subprocess
from lib16 import *

PLAN = ROOT / 'PLAN_v16.md'             # verbatim copy of paper/PLAN_v16.md on lead/round20
CAP = 16.0
SINCE = '2026-12-09T15:00'
HYP = {
    'G16-0': dict(rule='the base operator (lib11.base_ops, RRR-16) on confirm5 weekday and month, both backbones: one-way R_2N >= 0.95 (all eight)', stop='otherwise stop and report'),
    'SS-P-oneway': dict(unit='SS-P (C3-U4-slot with the slot update projected onto S), per cell (BART-base and T5Gemma 2B-2B x weekday and month, template 0), admitted seeds of 65-67, confirm5 (160 worlds)',
                        rules={'H-ssp-oneway': '>= 2 seeds with R_2N >= 0.90 on both one-way paths', 'H-ssp-oneway-fails': '>= 2 seeds with R_2N <= 0.50 on at least one one-way path',
                               'mixed': 'otherwise', 'not evaluable': 'fewer than 2 admitted seeds'}, expected='H-ssp-oneway (all four cells)'),
    'SS-P-alt': dict(unit='SS-P, per cell, admitted seeds', rules={'H-ssp-alt': '>= 2 seeds with alternating R_2N >= 0.90', 'H-ssp-noalt': '>= 2 seeds with alternating R_2N <= 0.50',
                                                                 'mixed': 'otherwise', 'not evaluable': 'fewer than 2 admitted seeds'},
                     expected='H-ssp-alt (all four cells; the two T5Gemma cells test the off-span explanation of v15)'),
    'DO-M': dict(unit='Mistral-Small 24B with the prompt tokenized by apply_chat_template(tokenize=True) (lib16.DEngine16), per domain (weekday, month), confirm7; round 9 rules copied (DO1a-DO6, analyze9.unit_do, with the dev pre-check rule); DO4 / DO5 seeds 71-73',
                 rules={'DO1a': '(primary) S-RRR-(r*_pred) one-way R_2N >= 0.95', 'DO1b': '(secondary) S-RRR-(r*_pred - 2) one-way R_2N <= 0.50',
                        'DO2': '(primary) frozen features with the dev pre-check: F{1} one-way <= 0.20; F{1} alternating >= F_empty alternating - 0.10; F_not1 <= 0.10',
                        'DO3': '(primary) spectrum: s_1 the smallest of all planes', 'DO4': '(primary) one-step CE slot editor (seeds 71-73): R_1 >= 0.90, R_2 <= 0.20, D >= 0.80 (seed medians)',
                        'DO5': '(primary) slot C3-U4 (seeds 71-73): one-way R_2N >= 0.95 (seed median)',
                        'DO6': '(primary) latent predictor: agreement >= 0.85, the lower CI bound of the gain over the naive rule > 0, category accuracy >= 0.80',
                        'pre-check': 'a condition the latent simulation on the first 32 dev worlds puts on the other side of its threshold is removed before the lock (round 9)',
                        'replicates': 'DO1a and DO2-DO6 all hold (round 9 rule)'}, expected='replicates (both domains)'),
    'DO-Q': dict(unit='Qwen3 32B, chat template with enable_thinking=False tokenized directly (lib16.DEngine16), per entered domain (gate: state word single token, dev repeat >= 0.99), confirm7; rules as DO-M; seeds 71-73',
                 rules='as DO-M', expected='replicates (every entered domain)'),
}
COUNT = 'as expected / against expectation / no expectation; a hypothesis with an expectation judged mixed counts as against; mixed listed separately'
INTERVALS = ('world-cluster bootstrap (2000, seed 3101) and the seed-then-world bootstrap (2000, seed 3101) for every quantity pooled over seeds, with every seed\'s value and '
             'the number of seeds meeting the threshold; Clopper-Pearson over distinct worlds at 0 or 1 (rule 11)')


def model_files(model):
    p = Path(DMODELS15[model]['path']); out = {}
    for f in sorted(p.rglob('*')):
        if f.is_file() and '.cache' not in f.parts:
            h = hashlib.sha256()
            with open(f, 'rb') as fh:
                for b in iter(lambda: fh.read(1 << 24), b''): h.update(b)
            out[str(f.relative_to(p))] = dict(sha256=h.hexdigest(), bytes=f.stat().st_size)
    return out


def gpu_used():
    """measured elapsed hours of every GPU job named compmech16 since SINCE (sacct; running jobs count up to now)."""
    r = subprocess.run(['sacct', '-u', os.environ.get('USER', ''), '-S', SINCE, '-X', '-n', '-P', '-o', 'JobID,JobName,Partition,ElapsedRaw,State,AllocTRES'], capture_output=True, text=True, check=True).stdout
    jobs = []
    for line in r.strip().splitlines():
        jid, name, part, el, st, tres = line.split('|')
        if name == 'compmech16' and 'gpu' in tres: jobs.append(dict(id=jid, part=part, sec=int(el or 0), state=st))
    return dict(jobs=jobs, hours=sum(j['sec'] for j in jobs) / 3600)


def ssp_recs():
    return [read(f) for f in sorted(TRAIN16.glob('*.json'))]


def estimate(R, gates, preps, E):
    per = {}
    for bb in ('bart', 't5'):
        xs = [r['decode_seconds'] / (2 * len(S.states(r['domain'])) * len(worlds5(r['domain'], 'dev'))) for r in R if r['backbone'] == bb]
        per[bb] = float(np.median(xs)) if xs else None
    W = 160; job_s = 300.0; items = {}
    for bb in ('bart', 't5'):
        if per[bb] is None: items[f'G16-0/{bb}'] = items[f'SS-P/{bb}'] = None; continue
        items[f'G16-0/{bb}'] = sum(2 * 2 * len(S.states(d)) for d in ('weekday', 'month')) * W * per[bb] / 3600 + job_s / 3600
        items[f'SS-P/{bb}'] = sum(3 * 4 * len(S.states(r['domain'])) * W * per[bb] for r in R if r['backbone'] == bb and r['admitted']) / 3600 + job_s / 3600
    third = {}
    for m, e in E.items():
        g = gates[m]; spg = float(np.median([v['seconds_per_generation'] for v in g['domains'].values()])); load_s = max(0.0, g['seconds'] - sum(v['seconds'] for v in g['domains'].values()))
        tot = 0.0; t3 = 0.0; p = preps.get(m)
        for d in e['domains']:
            if not p or d not in p['domains'] or 'ranks' not in p['domains'][d]: continue
            r = p['domains'][d]; N = len(S.states(d)); nw = len(read(ROOT / f'data/do_worlds_{m}.json')[f'{d}/confirm7']['kept'])
            cells = len(r['ranks']) + 3 * 2 + sum(1 for x in r['editors'].values() if x['admitted'])
            tot += cells * 2 * N * nw * spg; t3 += sum(1 for k, x in r['editors'].items() if x['admitted'] and k.endswith(f's{DO_SEEDS16[-1]}')) * 2 * N * nw * spg
        items[f'DO/{m}'] = (tot + load_s) / 3600; third[m] = t3 / 3600
    post = sum(v for v in items.values() if v is not None)
    return dict(seconds_per_world_step=per, items=items, post_lock=post, third_seed_DO_M=third.get('mistral_small', 0.0))


def main():
    require_slurm(); out = dict(plan=str(PLAN.relative_to(ROOT)), plan_sha256=sha(PLAN)); R = ssp_recs(); choices = []
    tk = read(ROOT / 'results/tokcheck16.json'); out['tokcheck'] = dict(passes=tk['passes'], models={m: {k: r[k] for k in ('tokenizer_class', 'template_kw', 'prompts', 'new_equals_direct', 'new_equals_v15', 'requirement', 'passes')} |
                                                                                    dict(batches_equal_v15=r.get('batches_equal_v15'), batches=r.get('batches'), example_tokens=r['example']['tokens'],
                                                                                         ce_target_tail_equal=r['ce_target']['tail_equal'], ce_note=r['ce_target'].get('note')) for m, r in tk['models'].items()},
                                                    sha256=sha(ROOT / 'results/tokcheck16.json'))
    # SS-P: S and admission
    S_ = {bb: read(ROOT / f'results/ssp_S_{bb}.json') if (ROOT / f'results/ssp_S_{bb}.json').exists() else None for bb in ('bart', 't5')}
    adm = {}
    for bb, d in CELLS:
        rs = [r for r in R if r['backbone'] == bb and r['domain'] == d]
        adm[f'{bb}/{d}'] = dict(trained=len(rs), admitted=sum(r['admitted'] for r in rs), S=(S_[bb] or {}).get('domains', {}).get(d),
                                seeds={r['seed']: dict(admitted=r['admitted'], updates=r['updates'], dev_plus=r['dev_step1']['plus']['rate'], dev_minus=r['dev_step1']['minus']['rate'],
                                                       sha256=r['sha256'], update_outside_S=r.get('update_outside_S'), first_attempt=r.get('first_attempt')) for r in rs})
    out['ssp'] = dict(S=S_, admission=adm)
    # DO
    gates = {m: read(ROOT / f'results/do16_gate_{m}.json') for m in DO_MODELS16 if (ROOT / f'results/do16_gate_{m}.json').exists()}
    E = read(ROOT / 'results/do16_entry.json')['entered'] if (ROOT / 'results/do16_entry.json').exists() else {}
    preps = {m: read(ROOT / f'results/do_prep_{m}.json') for m in E if (ROOT / f'results/do_prep_{m}.json').exists()}
    pc = read(ROOT / 'results/precheck16.json') if (ROOT / 'results/precheck16.json').exists() else None
    do = {}
    for m, e in E.items():
        p = preps.get(m, {}); do[m] = dict(unit=UNIT_OF[m], domains=e['domains'], layer=p.get('layer'), layer_rule=p.get('layer_rule'), revision=gates[m]['revision'], repo=DMODELS15[m]['repo'],
                                          model_class=gates[m]['model_class'], layers_module=gates[m]['layers_module'], encoding=gates[m]['encoding'], template_kw=gates[m]['template_kw'],
                                          per_domain={d: dict(rstar_pred=r.get('rstar_pred'), ranks=r.get('ranks'), base_dev_single=(r.get('base_dev_single') or {}).get('rate'),
                                                              editors={k: dict(admitted=x['admitted'], updates=x['updates'], dev=x['dev']['rate'], sha256=x['sha256'], first=(x.get('first') or {}).get('rate')) for k, x in r.get('editors', {}).items()},
                                                              latents_sha256=r.get('latents_sha256'), precheck=((pc or {}).get('DO', {}).get(m) or {}).get(d)) for d, r in p.get('domains', {}).items()})
    out |= dict(do_gates={m: dict(unit=UNIT_OF[m], revision=g['revision'], encoding=g['encoding'], domains={d: dict(passes=v['passes'], reconstruction=v['reconstruction']['rate'], token_check=v['token_check'],
                                                                                                          failures_example=v.get('failures_example')) for d, v in g['domains'].items()}) for m, g in gates.items()},
                do_entry=E, do=do, precheck=pc)
    # estimate
    used = gpu_used(); est = estimate(R, gates, preps, E); est['pre_lock_measured'] = used['hours']; est['pre_lock_jobs'] = used['jobs']
    tot = used['hours'] + est['post_lock']; cuts = []
    if tot > CAP and 'DO/qwen3_32b' in est['items']: tot -= est['items']['DO/qwen3_32b']; cuts.append(dict(cut='DO-Q', saves=est['items']['DO/qwen3_32b']))
    if tot > CAP: tot -= est['third_seed_DO_M']; cuts.append(dict(cut='DO-M third seed', saves=est['third_seed_DO_M']))
    est |= dict(total=used['hours'] + est['post_lock'], cuts=cuts, after_cuts=tot, cap=CAP); out['estimate'] = est
    # conditions
    gm = gates.get('mistral_small'); pm = preps.get('mistral_small')
    def do_m_ok():
        if not gm or not all(gm['domains'][d]['passes'] for d in DO_DOMAINS) or not pm: return False
        return all(sum(x['admitted'] for k, x in pm['domains'].get(d, {}).get('editors', {}).items() if k.startswith(v + '/')) >= 2 for d in DO_DOMAINS for v in ('C1', 'C3U4'))
    if 'qwen3_32b' not in gates: choices.append('DO-Q gate not run')
    cond = dict(ssp_admission=all(adm[f'{bb}/{d}']['admitted'] >= 2 for bb, d in CELLS), do_m=do_m_ok(), budget=tot <= CAP, tokenizer_check=bool(tk['passes']),
                precheck_done=pc is not None and 'mistral_small' in pc.get('DO', {}), no_unplanned_choice=not choices)
    out |= dict(conditions=cond, unplanned_choices=choices, lockable=all(cond.values()))
    # checks
    decoded = [str(f.relative_to(ROOT)) for f in (ROOT / 'results/shards').rglob('*') if f.is_file()] if (ROOT / 'results/shards').exists() else []
    decoded += [f.name for f in (ROOT / 'results').glob('*') if f.name.startswith(('ssp_bart', 'ssp_t5', 'do_run_', 'g16_0_', 'do_sim_'))]
    hist = set(read(EXP / 'composability_mechanisms_v13/seed_registry.json')['historical_training_seeds']) | set(range(62, 71))
    out['checks'] = dict(confirm_decoded=decoded, do_seeds_clash=sorted(set(DO_SEEDS16) & hist), ssp_seeds=list(SEEDS15), ssp_seeds_note='65-67 reused by design (PLAN v16: paired with v15 SS)')
    assert not decoded and not out['checks']['do_seeds_clash'], out['checks']
    out['sources'] = {f.name: sha(f) for f in sorted(ROOT.glob('*.py'))} | {f.name: sha(f) for f in sorted(ROOT.glob('*.slurm'))} | {'gpu_guard.sh': sha(ROOT / 'gpu_guard.sh'), PLAN.name: sha(PLAN)}
    out['S_files'] = {f'{bb}/{d}': sha(s_file(bb, d)) for bb, d in CELLS if s_file(bb, d).exists()}
    dump(ROOT / 'results/prelock16.json', out)
    if out['lockable']:
        mf = {m: model_files(m) for m in E}
        P = dict(experiment='composability_mechanisms_v15', round='v16', plan='paper/PLAN_v16.md (lead/round20; verbatim copy PLAN_v16.md here)', plan_sha256=out['plan_sha256'], locked=True,
                 locked_at=time.strftime('%Y-%m-%dT%H:%M:%S%z'), hypotheses=HYP, counting=COUNT, intervals=INTERVALS,
                 seeds=dict(SSP=list(SEEDS15), DO=list(DO_SEEDS16)), split=dict(G16_0='confirm5', SSP='confirm5 (re-used; the paper says so)', DO='confirm7'),
                 tokcheck=out['tokcheck'], ssp=out['ssp'], S_files=out['S_files'], do_entry=E, do=do, do_gates=out['do_gates'], model_files=mf, precheck=pc, estimate=est,
                 rule10='nothing decoded on a confirmation set before this lock; latent simulation only on the first 32 dev worlds; the confirm7 latent predictions are computed after the lock and before any confirm7 decode',
                 sources=out['sources'], prelock_sha256=sha(ROOT / 'results/prelock16.json'))
        dump(ROOT / 'protocol.json', P); dump(ROOT / 'protocol_lock.json', dict(protocol_sha256=sha(ROOT / 'protocol.json'), plan_sha256=out['plan_sha256']))
    report(out)
    print('lock16 lockable', out['lockable'], json.dumps(cond), 'pre-lock', round(used['hours'], 2), 'post-lock est', round(est['post_lock'], 2), 'after cuts', round(tot, 2), flush=True)


def report(o):
    f2 = lambda v: '--' if v is None else f'{v:.3f}'
    L = ['# v16 锁定前报告（PRELOCK_REPORT，由 lock16.py 从结果文件生成）', '', f"- 计划：`paper/PLAN_v16.md`（副本 `PLAN_v16.md`，SHA256 {o['plan_sha256'][:16]}…）。",
         f"- 结论：{'全部条件满足，已写 protocol.json（locked: true）' if o['lockable'] else '条件未全部满足，未锁定'}。", '', '## 1. 自行锁定的条件', '']
    for k, v in o['conditions'].items(): L.append(f"- {k}：{'满足' if v else '不满足'}")
    if o['unplanned_choices']: L += ['', '计划外的选择：'] + [f'- {c}' for c in o['unplanned_choices']]
    L += ['', '## 2. 分词检查（results/tokcheck16.json）', '', '| 模型 | 分词器 | 模板参数 | 提示数 | 新路径 = apply_chat_template(tokenize=True) | 新路径 = v15 | 批（填充后）= v15 | 要求 | 通过 |', '|---|---|---|---|---|---|---|---|---|']
    for m, r in o['tokcheck']['models'].items():
        L.append(f"| {m} | {r['tokenizer_class']} | {r['template_kw'] or '无'} | {r['prompts']} | {r['new_equals_direct']} | {r['new_equals_v15']} | {r['batches_equal_v15'] if r['batches'] else '--'}{'/' + str(r['batches']) if r['batches'] else ''} | {r['requirement']} | {'是' if r['passes'] else '否'} |")
    L += ['', '示例（新路径的 token）：', '']
    for m, r in o['tokcheck']['models'].items(): L.append(f"- {m}：`{' '.join(r['example_tokens'])}`")
    L += ['', '## 3. SS-P：子空间 S 与准入', '', '| 骨干 | 领域 | N−1 | S 占 world 中心化方差 | S 占总方差 | 准入 / 训练 | seed：plus / minus（更新数；更新在 S 外的份额） |', '|---|---|---|---|---|---|---|']
    for k, v in o['ssp']['admission'].items():
        bb, d = k.split('/'); s = v['S'] or {}
        L.append(f"| {bb} | {d} | {s.get('k')} | {f2(s.get('share_world_centred'))} | {f2(s.get('share_of_total_variance'))} | {v['admitted']} / {v['trained']} | " +
                 '；'.join(f"{sd}: {f2(x['dev_plus'])} / {f2(x['dev_minus'])}（{x['updates']}；{max((x['update_outside_S'] or {0: 0}).values()):.1e}）{'' if x['admitted'] else ' 未准入'}" for sd, x in v['seeds'].items()) + ' |')
    L += ['', '## 4. DO-M 与 DO-Q', '', '门禁（状态词单 token 与 dev 复述率）：', '']
    for m, g in o['do_gates'].items():
        for d, v in g['domains'].items(): L.append(f"- {g['unit']} {m}（revision {g['revision'][:12]}，编码 {g['encoding']}）{d}：复述率 {f2(v['reconstruction'])}，非单 token 的 world {v['token_check']['not_single_token']}，{'通过' if v['passes'] else '未通过'}")
    L += ['', f"进入检验：{json.dumps(o['do_entry'], ensure_ascii=False)}", '']
    for m, x in o['do'].items():
        lr = x['layer_rule'] or {}; L.append(f"- {x['unit']} {m}：层 {x['layer']}（{x['model_class']}，{x['layers_module']}；并列最优层 {lr.get('tied')}，选层领域 {lr.get('domain')}）")
        if lr.get('profile'): L.append('  - 选层曲线（dev 单步 plus）：' + '，'.join(f"{l}: {v:.3f}" for l, v in lr['profile'].items()))
        for d, r in x['per_domain'].items():
            L.append(f"  - {d}：r*_pred = {r['rstar_pred']}，基算子 dev 单步 {f2(r['base_dev_single'])}；编辑器 " + '；'.join(f"{k} {f2(e['dev'])}（{e['updates']}）{'准入' if e['admitted'] else '未准入'}" for k, e in r['editors'].items()))
            if r['precheck']:
                L.append('    - dev 预检（前 32 个 world；保留 / 去掉）：' + '；'.join(f"{k} {f2(v.get('pred'))} → {'保留' if v['keep'] else '去掉'}" for k, v in r['precheck'].items()))
                for k in ('DO4_R2', 'DO5'):
                    ps = r['precheck'][k].get('per_seed') or {}
                    if ps: L.append(f"    - {k} 逐 seed 预测：" + '，'.join(f"{s}: {f2(v)}" for s, v in ps.items()))
    p = o['precheck']
    if p:
        L += ['', '## 5. SS-P 预检（dev 前 32 个 world，潜空间模拟，只记录）', '']
        for k, v in p['SSP'].items():
            L.append(f"- {k}：单向预判 {v['pre_verdict_oneway']}（预期 {v['expected_oneway']}），交替预判 {v['pre_verdict_alt']}（预期 {v['expected_alt']}）")
            for s, x in v['seeds'].items():
                if x.get('admitted'): L.append(f"  - s{s}：R_2N plus / minus / alt = {f2(x['latent']['plus']['R2N'])} / {f2(x['latent']['minus']['R2N'])} / {f2(x['latent']['alt']['R2N'])}；v15 SS 同 seed：" +
                                               (' / '.join(f2(y) for y in v['v15_SS_latent_R2N'].get(str(s), v['v15_SS_latent_R2N'].get(s, {})).values()) or '--'))
    e = o['estimate']; L += ['', '## 6. 用量（GPU 小时）', '', f"- 锁定前已用（sacct，compmech16 的 GPU 作业）：{e['pre_lock_measured']:.2f}"]
    for k, v in e['items'].items(): L.append(f'- 锁定后估计 {k}：' + ('--' if v is None else f'{v:.2f}'))
    L += [f"- 合计 {e['total']:.2f}；削减 {e['cuts'] or '无'}；削减后 {e['after_cuts']:.2f}（上限 {e['cap']:.0f}）", '']
    (ROOT / 'PRELOCK_REPORT.md').write_text('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
