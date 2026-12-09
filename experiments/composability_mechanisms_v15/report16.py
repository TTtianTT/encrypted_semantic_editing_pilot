"""v16 REPORT.md (Chinese), generated from the result files only (CPU, after analyze16): results/predictions.json, protocol.json,
results/prelock16.json, results/precheck16.json, results/tokcheck16.json, DEVIATIONS.md (hand-written, included verbatim if present) and
the GPU job times from sacct (GPU jobs named compmech16 since the round started; results/gpu16.json). Format as v15's report15.py, plus
DO-M against v15's Mistral item by item and SS-P against v15's SS per seed (PLAN v16 section 4)."""
import subprocess
from lib16 import *

f3 = lambda v: '--' if v is None else f'{v:.3f}'
ci = lambda c: '--' if not c else f'[{f3(c[0])}, {f3(c[1])}]'
def iv(x):
    if not x: return '--'
    s = f"{f3(x['pooled'])}（world 区间 {ci(x['world_ci'])}，seed→world 区间 {ci(x.get('seed_ci'))}，{x['worlds']} 个 world；{'CP' if x['interval'].startswith('Clopper') else 'bootstrap'}"
    if x.get('seeds', 0) > 1 or (x.get('per_seed') and list(x['per_seed']) != ['-']):
        s += '；各 seed ' + '、'.join(f'{k}: {f3(v)}' for k, v in x['per_seed'].items())
        if x.get('threshold'): s += f"；达到 {x['threshold']} 的 seed {x['seeds_meeting']}/{x['seeds']}"
    return s + '）'


def gpu_hours(since):
    q = subprocess.run(['sacct', '-u', os.environ.get('USER', ''), '-S', since, '-X', '-n', '-P', '-o', 'JobID,JobName,Partition,ElapsedRaw,State,Start,AllocTRES'], capture_output=True, text=True).stdout
    jobs = [dict(zip(('id', 'name', 'part', 'sec', 'state', 'start', 'tres'), l.split('|'))) for l in q.strip().split('\n') if l]
    jobs = [j for j in jobs if j['name'] == 'compmech16' and 'gpu' in j['tres']]
    lock = read(ROOT / 'protocol.json')['locked_at'][:19]
    pre = sum(int(j['sec']) for j in jobs if j['start'] < lock) / 3600; post = sum(int(j['sec']) for j in jobs if j['start'] >= lock) / 3600
    out = dict(since=since, lock=lock, pre_lock=pre, post_lock=post, total=pre + post, jobs=jobs); dump(ROOT / 'results/gpu16.json', out); return out


def do_block(L, k, t):
    L.append(f"- {k}：{t['verdict']}")
    I = t.get('intervals', {})
    L.append(f"  - DO1a r*_pred={t['DO1a']['rstar_pred']} R_2N {f3(t['DO1a']['R2N'])} → {t['DO1a']['holds']}{'（预检去掉，不计）' if t['DO1a']['exploratory'] else ''}；区间 {iv(I.get('DO1a'))}")
    L.append(f"  - DO1b（次要）R_2N {f3(t['DO1b']['R2N'])} → {t['DO1b']['holds']}{'（预检去掉，不计）' if t['DO1b']['exploratory'] else ''}；区间 {iv(I.get('DO1b'))}")
    o = t['DO2']['observed']; L.append(f"  - DO2：F{{1}} plus {f3(o['F1_plus'])}，F{{1}} 交替 {f3(o['F1_alt'])}（F∅ 交替 {f3(o['Fempty_alt'])}），F¬1 plus {f3(o['Fnot1_plus'])}；条件（None = 预检去掉）{t['DO2']['conditions']} → {t['DO2']['holds']}")
    for q in ('DO2_F1_plus', 'DO2_F1_alt', 'DO2_Fempty_alt', 'DO2_Fnot1_plus'): L.append(f"    - {q}：{iv(I.get(q))}")
    s = t['DO3']['s']; L.append(f"  - DO3：s_1 = {f3(s.get('1', s.get(1)))}，最小平面 {min(s, key=s.get)} → {t['DO3']['holds']}")
    L.append(f"  - DO4（seed 中位数）：R_1 {f3(t['DO4']['R1'])}，R_2 {f3(t['DO4']['R2'])}，D {f3(t['DO4']['D'])} → {t['DO4']['holds']}")
    for q in ('DO4_R1', 'DO4_R2', 'DO4_D'): L.append(f"    - {q}：{iv(I.get(q))}")
    L.append(f"  - DO5（seed 中位数）R_2N {f3(t['DO5']['R2N'])} → {t['DO5']['holds']}{'（预检去掉，不计）' if t['DO5']['holds'] is None else ''}；{iv(I.get('DO5_R2N'))}")
    L.append(f"  - DO6：一致率 {f3(t['DO6']['agreement'])}（朴素 {f3(t['DO6']['naive'])}，差值区间 {ci(t['DO6']['ci'])}），类别准确率 {f3(t['DO6']['category_accuracy'])} → {t['DO6']['holds']}")
    L.append('  - 各单元 R_2N：' + '；'.join(f"{n} {f3(c['R2N'])}" for n, c in t['cells'].items()))


def main():
    require_slurm(); P = read(ROOT / 'results/predictions.json'); pro = read(ROOT / 'protocol.json'); pre = read(ROOT / 'results/precheck16.json'); g = gpu_hours(sys.argv[sys.argv.index('--since') + 1])
    c = P['counts']
    L = ['# v16 结果报告（REPORT，由 report16.py 从结果文件生成）', '', f"- 计划 `paper/PLAN_v16.md`（副本 `PLAN_v16.md`）；锁定于 {pro['locked_at']}（tag v16-lock）。",
         f"- 计数：符合预期 {c['as_expected']}，与预期不符 {c['against']}，无预期 {c['none']}，不可评估 {c['not_evaluable']}；其中判为 mixed 的 {c['mixed']} 项（有预期的 mixed 计入“不符”）。",
         f"- GPU：锁定前 {g['pre_lock']:.2f} h，锁定后 {g['post_lock']:.2f} h，合计 {g['total']:.2f} h（sacct，compmech16 的 GPU 作业）。", '', '## 1. G16-0（基算子，confirm5，单向 R_2N ≥ 0.95）', '']
    for bb, x in P['G16_0'].items(): L.append(f"- {bb}：{'通过' if x['holds'] else '未通过'}；" + '，'.join(f'{k} {f3(v)}' for k, v in x['R2N'].items()) + f"（秩 {x['rank']}）")
    L += ['', '## 2. 锁定检验', '', '| 检验 | 判定 | 预期 | 归类 |', '|---|---|---|---|']
    for k, t in P['tests'].items(): L.append(f"| {k} | {t['verdict']} | {t.get('expected') or '无'} | {t['cls']} |")
    L += ['', '### 2.1 SS-P 各 seed 与区间（confirm5，160 个 world）', '']
    for k, t in P['tests'].items():
        if not k.startswith('SS-P-oneway/'): continue
        alt = P['tests'][k.replace('SS-P-oneway', 'SS-P-alt')]
        L.append(f"- {k[12:]}：单向 {t['verdict']}（两条单向都 ≥ 0.90 的 seed {t['oneway']['seeds_holding']}/{t['admitted']}），交替 {alt['verdict']}（交替 ≥ 0.90 的 seed {alt['seeds_alt']}/{t['admitted']}）")
        for s, x in t['seeds'].items(): L.append(f"  - seed {s}：R_2N plus/minus/交替 {f3(x['R2N']['plus'])}/{f3(x['R2N']['minus'])}/{f3(x['R2N']['alt'])}；R_4N {f3(x['R4N']['plus'])}/{f3(x['R4N']['minus'])}/{f3(x['R4N']['alt'])}；D {f3(x['D'])} → {x['oneway']} / {x['alt']}")
        for q, x in t['intervals'].items(): L.append(f"  - {'R_2N ' + q if not q.endswith('R4N') else q}：{iv(x)}")
    L += ['', '### 2.2 SS-P 与 v15 SS 的逐 seed 对照（同 seed 65–67，confirm5）', '', '| 格子 | seed | SS-P R_2N plus / minus / 交替 | v15 SS R_2N plus / minus / 交替 | SS-P 张成外份额 | v15 SS 张成外份额 |', '|---|---|---|---|---|---|']
    for k, t in P['tests'].items():
        if not k.startswith('SS-P-oneway/'): continue
        for s, x in t['vs_v15_SS'].items():
            a = x['SSP']; b = x['SS_v15'] or {}
            L.append(f"| {k[12:]} | {s} | {f3(a['plus'])} / {f3(a['minus'])} / {f3(a['alt'])} | {f3(b.get('plus'))} / {f3(b.get('minus'))} / {f3(b.get('alt'))} | {f3(x['off_span_SSP'])} | {f3(x['off_span_SS_v15'])} |")
    L += ['', '### 2.3 DO-M 与 DO-Q（confirm7；第 9 轮规则）', '']
    for k, t in P['tests'].items():
        if k.startswith(('DO-M/', 'DO-Q/')): do_block(L, k, t)
    L += ['', '### 2.4 DO-M 与 v15 Mistral（非标准提示）的逐项对照', '']
    for k, v in P['descriptive'].items():
        if not k.startswith('DO-M_vs_v15/'): continue
        L.append(f"- {k[len('DO-M_vs_v15/'):]}：判定 v16 {'replicates' if v['verdict']['v16'] else 'does not replicate'}，v15 {v['verdict']['v15']}")
        for q in ('DO1a', 'DO1b', 'DO3', 'DO4', 'DO5', 'DO6'):
            a, b = v[q]['v16'], v[q]['v15']; fm = lambda z: '，'.join(f"{kk} {f3(vv) if isinstance(vv, float) else vv}" for kk, vv in z.items() if kk != 's')
            L.append(f"  - {q}：v16 {fm(a)}；v15 {fm(b)}")
        L.append(f"  - DO2：v16 {v['DO2']['v16']['observed']} → {v['DO2']['v16']['holds']}；v15 {v['DO2']['v15']['observed']} → {v['DO2']['v15']['holds']}")
        L.append('  - 各 seed（C1 R_2 / C3-U4 R_2N）：v16 ' + '；'.join(f"{n} {f3(c['R2'] if n.startswith('C1_') else c['R2N'])}" for n, c in v['per_seed']['v16'].items()) +
                 '；v15 ' + '；'.join(f"{n} {f3(c['R2'] if n.startswith('C1_') else c['R2N'])}" for n, c in v['per_seed']['v15'].items()))
    L += ['', '## 3. 预检与结果对照（dev 前 32 个 world 的潜空间预判，只记录）', '']
    for k, v in pre['SSP'].items(): L.append(f"- SS-P {k}：预判 单向 {v['pre_verdict_oneway']} / 交替 {v['pre_verdict_alt']}；实际 单向 {P['tests'].get('SS-P-oneway/' + k, {}).get('verdict', '--')} / 交替 {P['tests'].get('SS-P-alt/' + k, {}).get('verdict', '--')}")
    for m, ds in pre.get('DO', {}).items():
        for d, pc in ds.items(): L.append(f"- {UNIT_OF[m]} {m} {d}：去掉的条件 " + ('、'.join(f"{q}（dev 预测 {f3(x.get('pred'))}）" for q, x in pc.items() if not x['keep']) or '无'))
    L += ['', '## 4. 描述性部分（SS-P：写入份额、逐平面增益与角度误差）', '', '| 编辑器 | 准入 | R_1（plus/minus/交替） | R_4N（plus/minus/交替） | D | 写入份额 slot 张成内 / 张成外 / 上下文 | k=1 增益 plus / minus | k=1 角度误差 plus / minus |', '|---|---|---|---|---|---|---|---|']
    for u, es in P['descriptive'].items():
        if not u.startswith('ssp/'): continue
        for n, e in es.items():
            wl = e['wl']; w = '/'.join(f3(wl.get(k)) for k in ('slot_in_plane', 'slot_off_plane', 'context')); pl = e['planes']
            L.append(f"| {n} | {e['admitted']} | {f3(e['R1']['plus'])}/{f3(e['R1']['minus'])}/{f3(e['R1']['alt'])} | {f3(e['R4N']['plus'])}/{f3(e['R4N']['minus'])}/{f3(e['R4N']['alt'])} | {f3(e['D'])} | {w} | "
                     f"{f3(pl['plus']['1']['gain']['median'])} / {f3(pl['minus']['1']['gain']['median'])} | {f3(pl['plus']['1']['angle']['median'])} / {f3(pl['minus']['1']['angle']['median'])} |")
    L += ['', '## 5. 分词检查（锁定文件；results/tokcheck16.json）', '']
    for m, x in pro['tokcheck']['models'].items(): L.append(f"- {m}（{x['tokenizer_class']}，{x['template_kw'] or '无模板参数'}）：{x['prompts']} 个提示，新路径 = 直接编码 {x['new_equals_direct']}，新路径 = v15 {x['new_equals_v15']}；要求：{x['requirement']} → {'通过' if x['passes'] else '未通过'}")
    L += ['', '## 6. S 的方差份额（训练 world）', '']
    for k, v in pro['ssp']['admission'].items(): L.append(f"- {k}：N−1 = {v['S']['k']}，占 world 中心化方差 {f3(v['S']['share_world_centred'])}，占总方差 {f3(v['S']['share_of_total_variance'])}")
    dv = ROOT / 'DEVIATIONS.md'
    if dv.exists(): L += ['', '## 7. 偏离与需要负责人决定的事项（DEVIATIONS.md）', ''] + dv.read_text().strip().split('\n')[1:]
    (ROOT / 'REPORT.md').write_text('\n'.join(L) + '\n'); print('report16 written', flush=True)


if __name__ == '__main__':
    main()
