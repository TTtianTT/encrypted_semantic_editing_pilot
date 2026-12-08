"""v15 lock (CPU; PLAN v15 section 3 items 5-6 and the self-lock conditions). Reads every pre-lock result, estimates the post-lock GPU use,
checks the four conditions and writes:
- results/prelock15.json (everything below) and PRELOCK_REPORT.md (generated from it; Chinese);
- if every condition holds: protocol.json (locked: true; hypotheses, rules, expectations, seeds, admissions, lambda, noise sigma, DO entry,
  layers, revisions and file hashes of the models, pre-check predictions, source and plan hashes) and protocol_lock.json (its SHA256).
  The git tag v15-lock is set by hand on the commit that adds these files.
Asserts before writing a lock: no confirmation chain has been decoded in this directory (no chain shards, no sl / ss / ctrl / do_run
results, no G15-0 result); the v15 seeds 65-70 are not among the historical training seeds.
Estimate (GPU hours; measured costs): BART-base / T5Gemma - seconds per decoded (world, step) from the admission decodes (each editor's
dev step 1, plus and minus, every state); DO - seconds per generation from the gates (dev reconstruction, batch 64); plus a fixed model-load
overhead per job (the measured gate job seconds minus its generation seconds). Post-lock work: G15-0 (2 domains x 2 paths x 2N x 160 per
backbone), SL (3 paths x 2N x 160 per editor), SS (3 x 4N x 160), controls (2 x 2N x 160), DO (every do_sim cell and path, 2N steps, the
kept confirm7 worlds). Cuts if above 30 h (section 5): controls, Gemma 2 2B month, Gemma 3 12B, the third DO4 / DO5 seed."""
import hashlib
from lib15 import *

PLAN = REPO / 'paper/PLAN_v15.md'
CAP = 30.0
HYP = {
    'SL': dict(unit='C1-slot, per cell (BART-base and T5Gemma 2B-2B x weekday and month, template 0), admitted seeds of 65-67, confirm5 (160 worlds)',
               rules={'H-slot-instr': '>= 2 seeds with R_2 <= 0.10 on both one-way paths and D >= 0.5',
                      'H-slot-state': '>= 2 seeds with R_2N >= 0.90 on both one-way paths and D <= 0.2', 'mixed': 'otherwise',
                      'not evaluable': 'fewer than 2 admitted seeds'}, expected='H-slot-instr (all four cells; section 0, DO4)'),
    'SS-oneway': dict(unit='C3-U4-slot, per cell, admitted seeds', rules={'H-ssl-oneway': '>= 2 seeds with R_2N >= 0.90 on both one-way paths',
                      'H-ssl-oneway-fails': '>= 2 seeds with R_2N <= 0.50 on at least one one-way path', 'mixed': 'otherwise'}, expected='H-ssl-oneway (all four cells; section 0, M5 and DO5)'),
    'SS-alt': dict(unit='C3-U4-slot, per cell, admitted seeds', rules={'H-ssl-alt': '>= 2 seeds with alternating R_2N >= 0.90', 'H-ssl-noalt': '>= 2 seeds with alternating R_2N <= 0.50',
                   'mixed': 'otherwise'}, expected='none'),
    'DO': dict(unit='per entered (model, domain), confirm7; round 9 rules copied (composability_mechanisms_v8 protocol.json predictions DO1a-DO6, analyze9.unit_do), DO4 / DO5 seeds 68-70',
               rules={'DO1a': '(primary) S-RRR-(r*_pred) one-way R_2N >= 0.95', 'DO1b': '(secondary) S-RRR-(r*_pred - 2) one-way R_2N <= 0.50',
                      'DO2': '(primary) frozen features with the dev pre-check: F{1} one-way <= 0.20; F{1} alternating >= F_empty alternating - 0.10; F_not1 <= 0.10',
                      'DO3': '(primary) spectrum: s_1 the smallest of all planes', 'DO4': '(primary) one-step CE slot editor (seeds 68-70): R_1 >= 0.90, R_2 <= 0.20, D >= 0.80 (seed medians)',
                      'DO5': '(primary) slot C3-U4 (seeds 68-70): one-way R_2N >= 0.95 (seed median)',
                      'DO6': '(primary) latent predictor: agreement >= 0.85, the lower CI bound of the gain over the naive rule > 0, category accuracy >= 0.80',
                      'replicates': 'DO1a and DO2-DO6 all hold (round 9 rule)'}, expected='replicates (every entered (model, domain))'),
    'G15-0': dict(rule='the base operator (lib11.base_ops, RRR-16) on confirm5 weekday and month, both backbones: one-way R_2N >= 0.95 (all eight)', stop='otherwise stop and report'),
}
COUNT = 'as expected / against expectation / no expectation; a hypothesis with an expectation judged mixed counts as against; mixed listed separately'
INTERVALS = 'world-cluster bootstrap (2000, seed 3101); for the locked tests also the seed-then-world bootstrap (2000, seed 3101) and every seed\'s value; Clopper-Pearson over distinct worlds at 0 or 1 (rule 11)'


def recs():
    return [read(f) for f in sorted(TRAIN.glob('*.json'))]


def model_files(model):
    p = Path(DMODELS15[model]['path']); out = {}
    for f in sorted(p.rglob('*')):
        if f.is_file() and '.cache' not in f.parts:
            h = hashlib.sha256()
            with open(f, 'rb') as fh:
                for b in iter(lambda: fh.read(1 << 24), b''): h.update(b)
            out[str(f.relative_to(p))] = dict(sha256=h.hexdigest(), bytes=f.stat().st_size)
    return out


def estimate(R, E, gates, preps):
    per = {}
    for bb in ('bart', 't5'):
        xs = [r['decode_seconds'] / (2 * len(S.states(r['domain'])) * len(worlds5(r['domain'], 'dev'))) for r in R if r['backbone'] == bb and 'decode_seconds' in r]
        per[bb] = float(np.median(xs)) if xs else None
    W = 160; job_s = 300.0
    def bb_cost(bb, steps): return steps * W * per[bb] / 3600
    items = {}
    for bb in ('bart', 't5'):
        items[f'G15-0/{bb}'] = bb_cost(bb, sum(2 * 2 * len(S.states(d)) for d in ('weekday', 'month'))) + job_s / 3600
        for unit, kinds, k, paths in (('SL', ('C1-slot', 'C1-ctx', 'C1-all'), 2, 3), ('SS', ('SS',), 4, 3), ('controls', ('C1-all-norm', 'C1-all-noise'), 2, 2)):
            rs = [r for r in R if r['backbone'] == bb and r['kind'] in kinds]
            if unit == 'controls':
                lam = (read(ROOT / f'results/lam15_{bb}.json') if (ROOT / f'results/lam15_{bb}.json').exists() else {}).get('chosen')
                rs = [r for r in rs if r['kind'] == 'C1-all-noise' or r.get('lam') == lam]
            items[f'{unit}/{bb}'] = sum(bb_cost(bb, paths * k * len(S.states(r['domain']))) for r in rs) + job_s / 3600
    for m, e in E.items():
        g = gates[m]; spg = float(np.median([v['seconds_per_generation'] for v in g['domains'].values()])); load_s = max(0.0, g['seconds'] - sum(v['seconds'] for v in g['domains'].values()))
        tot = 0.0; p = preps.get(m)
        for d in e['domains']:
            if not p or d not in p['domains'] or 'ranks' not in p['domains'][d]: continue
            r = p['domains'][d]; N = len(S.states(d)); nw = len(read(ROOT / f'data/do_worlds_{m}.json')[f'{d}/confirm7']['kept'])
            cells = len(r['ranks']) + 3 * 2 + sum(1 for x in r['editors'].values() if x['admitted'])
            tot += cells * 2 * N * nw * spg
        items[f'DO/{m}'] = (tot + load_s) / 3600
    return dict(seconds_per_world_step=per, items=items, total=sum(items.values()))


def main():
    require_slurm(); R = recs(); out = dict(plan_sha256=sha(PLAN))
    # admissions
    adm = {}
    for kind in ('C1-slot', 'C1-ctx', 'C1-all', 'SS'):
        for bb, d in CELLS:
            rs = [r for r in R if r['kind'] == kind and r['backbone'] == bb and r['domain'] == d]
            adm[f'{kind}/{bb}/{d}'] = dict(trained=len(rs), admitted=sum(r['admitted'] for r in rs), seeds={r['seed']: dict(admitted=r['admitted'], updates=r['updates'],
                                           dev_plus=r['dev_step1']['plus']['rate'], dev_minus=r['dev_step1']['minus']['rate'], sha256=r['sha256']) for r in rs})
    ctrl = {}
    for bb in ('bart', 't5'):
        lf = ROOT / f'results/lam15_{bb}.json'; ctrl[bb] = dict(lam=read(lf) if lf.exists() else None,
                                                               editors={r['name']: dict(admitted=r['admitted'], updates=r['updates'], lam=r.get('lam'), sigma=r.get('sigma')) for r in R if r['backbone'] == bb and r['kind'].startswith('C1-all-')})
    out |= dict(admission=adm, controls=ctrl)
    # DO
    gates = {m: read(ROOT / f'results/do15_gate_{m}.json') for m in DMODELS15 if (ROOT / f'results/do15_gate_{m}.json').exists()}
    E = read(ROOT / 'results/do15_entry.json')['entered'] if (ROOT / 'results/do15_entry.json').exists() else {}
    preps = {m: read(ROOT / f'results/do_prep_{m}.json') for m in E if (ROOT / f'results/do_prep_{m}.json').exists()}
    sims = {m: read(ROOT / f'results/do_sim_{m}_summary.json') for m in E if (ROOT / f'results/do_sim_{m}_summary.json').exists()}
    do = {}
    for m, e in E.items():
        p = preps.get(m, {}); do[m] = dict(role=e['role'], domains=e['domains'], layer=p.get('layer'), layer_rule=p.get('layer_rule'), revision=gates[m]['revision'], repo=DMODELS15[m]['repo'],
                                          model_class=gates[m]['model_class'], layers_module=gates[m]['layers_module'],
                                          per_domain={d: dict(rstar_pred=r.get('rstar_pred'), ranks=r.get('ranks'), base_dev_single=(r.get('base_dev_single') or {}).get('rate'),
                                                              editors={k: dict(admitted=x['admitted'], updates=x['updates'], dev=x['dev']['rate'], sha256=x['sha256']) for k, x in r.get('editors', {}).items()},
                                                              latents_sha256=r.get('latents_sha256'), precheck=sims.get(m, {}).get('precheck', {}).get(d)) for d, r in p.get('domains', {}).items()})
    out |= dict(do_gates={m: dict(revision=g['revision'], domains={d: dict(passes=v['passes'], reconstruction=v['reconstruction']['rate'], token_check=v['token_check']) for d, v in g['domains'].items()}) for m, g in gates.items()},
                do_entry=E, do=do)
    out['precheck'] = read(ROOT / 'results/precheck15.json') if (ROOT / 'results/precheck15.json').exists() else None
    est = estimate(R, E, gates, preps); cuts = []
    order = [('controls', lambda k: k.startswith('controls/')), ('Gemma 2 2B month', lambda k: k == 'DO/gemma'), ('Gemma 3 12B', lambda k: k == 'DO/gemma3_12b')]
    tot = est['total']
    for name, sel in order:
        if tot <= CAP: break
        cut = sum(v for k, v in est['items'].items() if sel(k)); tot -= cut; cuts.append(dict(cut=name, saves=cut))
    est |= dict(cuts=cuts, after_cuts=tot, cap=CAP); out['estimate'] = est
    # conditions
    newm = [m for m, e in E.items() if m != 'gemma' and e['role'] == 'test']
    def do_ok(m):
        p = preps.get(m)
        if not p: return False
        return any(sum(x['admitted'] for k, x in r.get('editors', {}).items() if k.startswith(v + '/')) >= 2 for d, r in p['domains'].items() for v in ('C1',)) and \
               any(all(sum(x['admitted'] for k, x in r.get('editors', {}).items() if k.startswith(v + '/')) >= 2 for v in ('C1', 'C3U4')) for d, r in p['domains'].items())
    choices = []
    for bb in ('bart', 't5'):
        if ctrl[bb]['lam'] is not None and ctrl[bb]['lam']['chosen'] is None: choices.append(f'C1-all-norm {bb}: no lambda meets the selection rule')
    if 'qwen3_32b' in E: choices.append('Qwen3 32B entered: its chat template default (thinking mode) was used as round 9 used the default template; to confirm')
    cond = dict(sl_ss_admission=all(adm[f'{k}/{bb}/{d}']['admitted'] >= 2 for k in ('C1-slot', 'SS') for bb, d in CELLS),
                do_new_model=any(do_ok(m) for m in newm), budget=tot <= CAP, no_unplanned_choice=not choices)
    out |= dict(conditions=cond, unplanned_choices=choices, lockable=all(cond.values()))
    # no confirmation decode yet; seeds
    decoded = [str(f.relative_to(ROOT)) for f in (ROOT / 'results/shards').rglob('*') if f.is_file()] if (ROOT / 'results/shards').exists() else []
    decoded += [f.name for f in (ROOT / 'results').glob('*') if f.name.startswith(('sl_', 'ss_', 'ctrl_', 'do_run_', 'g15_0_'))]
    hist = set(read(EXP / 'composability_mechanisms_v13/seed_registry.json')['historical_training_seeds']) | {62, 63, 64}
    out['checks'] = dict(confirm_decoded=decoded, v15_seeds_clash=sorted(set(SEEDS15 + DO_SEEDS) & hist))
    assert not decoded and not out['checks']['v15_seeds_clash'], out['checks']
    out['sources'] = {f.name: sha(f) for f in sorted(ROOT.glob('*.py'))} | {f.name: sha(f) for f in sorted(ROOT.glob('*.slurm'))}
    dump(ROOT / 'results/prelock15.json', out)
    if out['lockable']:
        out['model_files'] = {m: model_files(m) for m in E}
        P = dict(experiment='composability_mechanisms_v14', plan='paper/PLAN_v15.md', plan_sha256=out['plan_sha256'], locked=True, locked_at=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                 hypotheses=HYP, counting=COUNT, intervals=INTERVALS, seeds=dict(SL_SS_controls=list(SEEDS15), DO4_DO5=list(DO_SEEDS)), split=dict(SL_SS_controls=SPLIT, DO='confirm7'),
                 admission=adm, controls=ctrl, do_entry=E, do=do, do_gates=out['do_gates'], model_files=out['model_files'], precheck=out['precheck'], estimate=est,
                 rule10='nothing decoded on a confirmation set before this lock', sources=out['sources'], prelock_sha256=sha(ROOT / 'results/prelock15.json'))
        dump(ROOT / 'protocol.json', P); dump(ROOT / 'protocol_lock.json', dict(protocol_sha256=sha(ROOT / 'protocol.json'), plan_sha256=out['plan_sha256']))
    report(out)
    print('lock15 lockable', out['lockable'], json.dumps(cond), 'estimate', round(est['total'], 2), 'after cuts', round(tot, 2), flush=True)


def report(o):
    f2 = lambda v: '--' if v is None else f'{v:.3f}'
    L = ['# v15 锁定前报告（PRELOCK_REPORT，由 lock15.py 从结果文件生成）', '', f"- 计划：`paper/PLAN_v15.md`（SHA256 {o['plan_sha256'][:16]}…）。",
         f"- 结论：{'全部条件满足，已写 protocol.json（locked: true）' if o['lockable'] else '条件未全部满足，未锁定'}。", '', '## 1. 自行锁定的条件', '']
    for k, v in o['conditions'].items(): L.append(f"- {k}：{'满足' if v else '不满足'}")
    if o['unplanned_choices']: L += ['', '计划外的选择：'] + [f'- {c}' for c in o['unplanned_choices']]
    L += ['', '## 2. SL 与 SS 的准入（dev 第 1 步，plus / minus）', '', '| 编辑器 | 骨干 | 领域 | 准入 / 训练 | seed：plus / minus（更新数） |', '|---|---|---|---|---|']
    for k, v in o['admission'].items():
        kind, bb, d = k.split('/'); L.append(f"| {kind} | {bb} | {d} | {v['admitted']} / {v['trained']} | " + '；'.join(f"{s}: {f2(x['dev_plus'])} / {f2(x['dev_minus'])}（{x['updates']}）{'' if x['admitted'] else ' 未准入'}" for s, x in v['seeds'].items()) + ' |')
    L += ['', '## 3. 描述性对照', '']
    for bb, c in o['controls'].items():
        lam = c['lam']; L.append(f"- {bb}：λ 网格（seed 65）" + ('；'.join(f"{k}: {f2(v['plus'])} / {f2(v['minus'])}" for k, v in lam['grid'].items()) + f"；选定 λ = {lam['chosen']}" if lam else '：未训练'))
        for n, e in c['editors'].items(): L.append(f"  - {n}：准入 {e['admitted']}（{e['updates']} 次更新）")
    L += ['', '## 4. DO', '', '门禁（token 检查与 dev 复述率）：', '']
    for m, g in o['do_gates'].items():
        for d, v in g['domains'].items(): L.append(f"- {m}（revision {g['revision'][:12]}）{d}：复述率 {f2(v['reconstruction'])}，非单 token 的 world {v['token_check']['not_single_token']}，{'通过' if v['passes'] else '未通过'}")
    L += ['', f"进入检验：{json.dumps(o['do_entry'], ensure_ascii=False)}", '']
    for m, x in o['do'].items():
        L.append(f"- {m}：层 {x['layer']}（{x['model_class']}，{x['layers_module']}）；角色：{x['role']}")
        for d, r in x['per_domain'].items():
            L.append(f"  - {d}：r*_pred = {r['rstar_pred']}，基算子 dev 单步 {f2(r['base_dev_single'])}；编辑器 " + '；'.join(f"{k} {f2(e['dev'])}（{e['updates']}）{'准入' if e['admitted'] else '未准入'}" for k, e in r['editors'].items()))
            if r['precheck']: L.append('    - dev 预检（保留 / 放弃）：' + '；'.join(f"{k} {f2(v.get('pred'))} → {'保留' if v['keep'] else '放弃'}" for k, v in r['precheck'].items()))
    p = o['precheck']
    if p:
        L += ['', '## 5. 预检（dev 前 32 个 world，潜空间模拟，只记录）', '']
        for k, v in p['SL'].items(): L.append(f"- SL {k}：预判 {v['pre_verdict']}（预期 {v['expected']}）；" + '；'.join(f"s{s}: {x.get('pre', '未准入')}" for s, x in v['seeds'].items()))
        for k, v in p['SS'].items(): L.append(f"- SS {k}：单向预判 {v['pre_verdict_oneway']}（预期 {v['expected_oneway']}），交替预判 {v['pre_verdict_alt']}（无预期）；" + '；'.join(f"s{s}: {x.get('pre_oneway', '未准入')} / {x.get('pre_alt', '')}" for s, x in v['seeds'].items()))
    e = o['estimate']; L += ['', '## 6. 锁定后用量估计（GPU 小时）', '']
    for k, v in e['items'].items(): L.append(f'- {k}：{v:.2f}')
    L += [f"- 合计 {e['total']:.2f}；削减 {e['cuts'] or '无'}；削减后 {e['after_cuts']:.2f}（上限 {e['cap']:.0f}）", '']
    (ROOT / 'PRELOCK_REPORT.md').write_text('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
