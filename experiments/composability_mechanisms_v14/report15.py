"""v15 REPORT.md (Chinese), generated from the result files only (CPU, after analyze15): results/predictions.json, protocol.json,
results/prelock15.json, results/precheck15.json, results/tokcheck15.json, DEVIATIONS.md (hand-written, included verbatim) and the GPU job
times from sacct (jobs named compmech15 on B300q since the round started; results/gpu15.json)."""
import subprocess
from lib15 import *

f3 = lambda v: '--' if v is None else f'{v:.3f}'
iv = lambda x: '--' if not x else f"{f3(x['pooled'])}（world 区间 [{f3(x['world_ci'][0])}, {f3(x['world_ci'][1])}]，seed→world 区间 [{f3(x['seed_ci'][0])}, {f3(x['seed_ci'][1])}]，{x['worlds']} 个 world；{'CP' if x['interval'].startswith('Clopper') else 'bootstrap'}；各 seed " + '、'.join(f'{s}: {f3(v)}' for s, v in x['per_seed'].items()) + '）'


def gpu_hours(since):
    q = subprocess.run(['sacct', '-u', os.environ.get('USER', ''), '-S', since, '-X', '-n', '-P', '-o', 'JobID,JobName,Partition,ElapsedRaw,State,Start'], capture_output=True, text=True).stdout
    jobs = [dict(zip(('id', 'name', 'part', 'sec', 'state', 'start'), l.split('|'))) for l in q.strip().split('\n') if l]
    jobs = [j for j in jobs if j['name'] == 'compmech15' and j['part'] == 'B300q']
    lock = read(ROOT / 'protocol.json')['locked_at'][:19]
    pre = sum(int(j['sec']) for j in jobs if j['start'] < lock) / 3600; post = sum(int(j['sec']) for j in jobs if j['start'] >= lock) / 3600
    out = dict(since=since, lock=lock, pre_lock=pre, post_lock=post, total=pre + post, jobs=jobs); dump(ROOT / 'results/gpu15.json', out); return out


def main():
    require_slurm(); P = read(ROOT / 'results/predictions.json'); pro = read(ROOT / 'protocol.json'); pre = read(ROOT / 'results/precheck15.json'); g = gpu_hours(sys.argv[sys.argv.index('--since') + 1])
    L = ['# v15 结果报告（REPORT，由 report15.py 从结果文件生成）', '', f"- 计划 `paper/PLAN_v15.md`；锁定于 {pro['locked_at']}（tag v15-lock）。",
         f"- 计数：符合预期 {P['counts']['as_expected']}，与预期不符 {P['counts']['against']}，无预期 {P['counts']['none']}，不可评估 {P['counts']['not_evaluable']}；其中判为 mixed 的 {P['counts']['mixed']} 项（有预期的 mixed 计入“不符”）。",
         f"- GPU：锁定前 {g['pre_lock']:.2f} h，锁定后 {g['post_lock']:.2f} h，合计 {g['total']:.2f} h（sacct，compmech15 作业，B300q）。", '', '## 1. G15-0（基算子，confirm5，单向 R_2N ≥ 0.95）', '']
    for bb, x in P['G15_0'].items(): L.append(f"- {bb}：{'通过' if x['holds'] else '未通过'}；" + '，'.join(f'{k} {f3(v)}' for k, v in x['R2N'].items()) + f"（秩 {x['rank']}）")
    L += ['', '## 2. 锁定检验', '', '| 检验 | 判定 | 预期 | 归类 |', '|---|---|---|---|']
    for k, t in P['tests'].items(): L.append(f"| {k} | {t['verdict']} | {t.get('expected') or '无'} | {t['cls']} |")
    L += ['', '### 2.1 SL（C1-slot）各 seed 与区间', '']
    for k, t in P['tests'].items():
        if not k.startswith('SL/'): continue
        L.append(f"- {k}：{t['verdict']}（准入 seed {t['admitted']}）")
        for s, x in t['seeds'].items(): L.append(f"  - seed {s}：R_1 plus/minus {f3(x['R1']['plus'])}/{f3(x['R1']['minus'])}，R_2 {f3(x['R2']['plus'])}/{f3(x['R2']['minus'])}，R_2N {f3(x['R2N']['plus'])}/{f3(x['R2N']['minus'])}，交替 R_2N {f3(x['alt_R2N'])}，D {f3(x['D'])} → {x['label']}")
        for q, x in t['intervals'].items(): L.append(f"  - {q}：{iv(x)}")
    L += ['', '### 2.2 SS（C3-U4-slot）各 seed 与区间', '']
    for k, t in P['tests'].items():
        if not k.startswith('SS-oneway/'): continue
        alt = P['tests'][k.replace('SS-oneway', 'SS-alt')]['verdict']; L.append(f"- {k[10:]}：单向 {t['verdict']}，交替 {alt}（准入 seed {t['admitted']}）")
        for s, x in t['seeds'].items(): L.append(f"  - seed {s}：R_2N plus/minus/交替 {f3(x['R2N']['plus'])}/{f3(x['R2N']['minus'])}/{f3(x['R2N']['alt'])}；R_4N {f3(x['R4N']['plus'])}/{f3(x['R4N']['minus'])}/{f3(x['R4N']['alt'])}；D {f3(x['D'])} → {x['oneway']} / {x['alt']}")
        for q, x in t['intervals'].items(): L.append(f"  - R_2N {q}：{iv(x)}")
    L += ['', '### 2.3 DO（confirm7；第 9 轮规则）', '']
    for k, t in list(P['tests'].items()) + [(k, v) for k, v in P['descriptive'].items() if k.startswith('DO/')]:
        if not k.startswith('DO/'): continue
        if t.get('skipped'): L.append(f"- {k}：跳过（{t['skipped']}）"); continue
        L.append(f"- {k}：{t['verdict']}（{'描述性' if t.get('expected') is None else '检验'}）")
        L.append(f"  - DO1a r*_pred={t['DO1a']['rstar_pred']} R_2N {f3(t['DO1a']['R2N'])} → {t['DO1a']['holds']}{'（探索性）' if t['DO1a']['exploratory'] else ''}；DO1b R_2N {f3(t['DO1b']['R2N'])} → {t['DO1b']['holds']}{'（探索性）' if t['DO1b']['exploratory'] else ''}")
        o = t['DO2']['observed']; L.append(f"  - DO2：F{{1}} plus {f3(o['F1_plus'])}，F{{1}} 交替 {f3(o['F1_alt'])}（F∅ 交替 {f3(o['Fempty_alt'])}），F¬1 plus {f3(o['Fnot1_plus'])}；条件 {t['DO2']['conditions']} → {t['DO2']['holds']}")
        s = t['DO3']['s']; L.append(f"  - DO3：s_1 = {f3(s.get('1', s.get(1)))}，最小平面 {min(s, key=s.get)} → {t['DO3']['holds']}")
        L.append(f"  - DO4（seed 中位数）：R_1 {f3(t['DO4']['R1'])}，R_2 {f3(t['DO4']['R2'])}，D {f3(t['DO4']['D'])} → {t['DO4']['holds']}；DO5 R_2N {f3(t['DO5']['R2N'])} → {t['DO5']['holds']}")
        L.append(f"  - DO6：一致率 {f3(t['DO6']['agreement'])}（朴素 {f3(t['DO6']['naive'])}，差值区间 [{f3(t['DO6']['ci'][0])}, {f3(t['DO6']['ci'][1])}]），类别准确率 {f3(t['DO6']['category_accuracy'])} → {t['DO6']['holds']}")
        L.append('  - 各单元 R_2N：' + '；'.join(f"{n} {f3(c['R2N'])}" for n, c in t['cells'].items()))
    L += ['', '## 3. 预检与结果对照（dev 前 32 个 world 的潜空间预判，只记录）', '']
    for k, v in pre['SL'].items(): L.append(f"- SL {k}：预判 {v['pre_verdict']}，实际 {P['tests'].get('SL/' + k, {}).get('verdict', '--')}")
    for k, v in pre['SS'].items(): L.append(f"- SS {k}：预判 单向 {v['pre_verdict_oneway']} / 交替 {v['pre_verdict_alt']}；实际 单向 {P['tests'].get('SS-oneway/' + k, {}).get('verdict', '--')} / 交替 {P['tests'].get('SS-alt/' + k, {}).get('verdict', '--')}")
    L += ['', '## 4. 描述性部分', '', '| 单元 | 编辑器 | 准入 | R_1（plus/minus） | R_2 | R_2N | 交替 R_2N | R_4N（plus/minus/交替） | D | 写入份额 slot 平面内 / slot 平面外 / 上下文 | 到 c(x+1) 的距离（chord，中位数） |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for u, es in P['descriptive'].items():
        if u.startswith('DO/'): continue
        for n, e in es.items():
            wl = e['wl'] if isinstance(e['wl'], dict) else {}; w = '/'.join(f3(wl.get(k)) for k in ('slot_in_plane', 'slot_off_plane', 'context')) if wl else '--'
            L.append(f"| {u} | {n} | {e['admitted']} | {f3(e['R1'].get('plus'))}/{f3(e['R1'].get('minus'))} | {f3(e['R2'].get('plus'))}/{f3(e['R2'].get('minus'))} | {f3(e['R2N'].get('plus'))}/{f3(e['R2N'].get('minus'))} | {f3(e['R2N'].get('alt'))} | "
                     f"{f3(e['R4N'].get('plus'))}/{f3(e['R4N'].get('minus'))}/{f3(e['R4N'].get('alt'))} | {f3(e['D'])} | {w} | {f3((e.get('dist') or {}).get('median'))} |")
    tc = ROOT / 'results/tokcheck15.json'
    if tc.exists():
        L += ['', '## 5. 分词检查（描述性；DO 管线的提示编码 与 apply_chat_template(tokenize=True)）', '']
        for m, x in read(tc).items(): L.append(f"- {m}（{x['tokenizer_class']}）：{'一致' if x['identical'] else '不一致'}；所用前 8 个 token {x['used_tokens'][:8]}；直接编码前 8 个 {x['direct_tokens'][:8]}")
    dv = ROOT / 'DEVIATIONS.md'
    if dv.exists(): L += ['', '## 6. 偏离与需要负责人决定的事项（DEVIATIONS.md）', ''] + dv.read_text().strip().split('\n')[1:]
    (ROOT / 'REPORT.md').write_text('\n'.join(L) + '\n'); print('report15 written', flush=True)


if __name__ == '__main__':
    main()
