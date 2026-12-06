"""v12 report tables (CPU; after analyze12.py). Writes results/report_tables.md (markdown tables cited by REPORT.md):
WS per (objective, backbone, seed, path) R_1 / R_2 / R_2N, distance from the initialisation, write-location shares; the RRR-16 reference;
the full MP inventory with the plus R column and the v12 completion decodes (results/mp_wm_<bb>.json, mp_gemma_decode.json, mp_bind.json);
the MP screen (locked and descriptive cells); DXP per cell (locked and descriptive; per path); CONS2 per cell and family; GPU usage."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
R = lambda f: json.load(open(ROOT / 'results' / f))
E = lambda f: (ROOT / 'results' / f).exists()
f3 = lambda x: '—' if x is None else f'{x:.3f}'


def ci(p, n):
    """Rule 9/11: 0 or 1: Clopper-Pearson 95% (n = distinct worlds); otherwise the world-cluster bootstrap (2000, seed 3101); with one
    indicator per world (R_k of a chain) the cluster bootstrap is resampling n worlds, i.e. Binomial(n, p) / n."""
    import numpy as np
    from scipy.stats import beta
    k = round(p * n)
    if k == 0: return f'[0, {beta.ppf(.975, 1, n):.3f}]'
    if k == n: return f'[{beta.ppf(.025, n, 1):.3f}, 1]'
    b = np.random.default_rng(3101).binomial(n, k / n, 2000) / n; return f'[{np.quantile(b, .025):.3f}, {np.quantile(b, .975):.3f}]'


def ws_tables(L):
    for bb in ('bart', 't5'):
        w = R(f'ws_{bb}.json'); rr = w['rrr16']
        L += [f'\n#### WS，{bb}（confirm5，{rr["chains"]["plus"]["worlds"]} 个 world，24 步）\n',
              '| 编辑器 | α | plus R1 / R2 / R_2N | minus R1 / R2 / R_2N | 交替 R1 / R2 / R_2N | 距初始化 δ plus / minus | 写入：槽位平面内 / 平面外 / 上下文 |', '|---|---|---|---|---|---|---|']
        L.append('| RRR-16（重拟合；参照） | — | ' + ' | '.join(' / '.join(f3(rr['chains'][p][k]) for k in ('R1', 'R2', 'R2N')) for p in ('plus', 'minus', 'alt')) +
                 ' | — | ' + ' / '.join(f3(rr['wl'][k]) for k in ('slot_in_plane', 'slot_off_plane', 'context')) + ' |')
        for k, e in w['editors'].items():
            c = e['chains']; dfi = e['dist_from_init']
            L.append(f"| {k} | {e['alpha']} | " + ' | '.join(' / '.join(f3(c[p][x]) for x in ('R1', 'R2', 'R2N')) for p in ('plus', 'minus', 'alt')) +
                     f" | {f3(dfi['plus']['delta'])} / {f3(dfi['minus']['delta'])} | " + ' / '.join(f3(e['wl'][x]) for x in ('slot_in_plane', 'slot_off_plane', 'context')) + ' |')
        L.append(f"\n95% 区间（n = {rr['chains']['plus']['worlds']} 个 world）：R_2N = 0 为 {ci(0, rr['chains']['plus']['worlds'])}，R_2N = 1 为 {ci(1, rr['chains']['plus']['worlds'])}；其他值：" +
                 '；'.join(f"{k} {p} {f3(e['chains'][p]['R2N'])} {ci(e['chains'][p]['R2N'], e['chains'][p]['worlds'])}" for k, e in w['editors'].items() for p in ('plus', 'minus', 'alt')
                          if 0 < e['chains'][p]['R2N'] < 1) + (f"；RRR-16 交替 {f3(rr['chains']['alt']['R2N'])} {ci(rr['chains']['alt']['R2N'], rr['chains']['alt']['worlds'])}" if 0 < rr['chains']['alt']['R2N'] < 1 else ''))
        dr = {k: e.get('dev_R4') for k, e in w['editors'].items() if e.get('dev_R4')}
        if dr: L.append('\nWS-C1U4 的 dev R_1..R_4（描述性）：' + '；'.join(f"{k} plus {dr[k]['plus']} minus {dr[k]['minus']}" for k in dr))


def mp_tables(L):
    inv = R('mp_inventory.json')['rows']; add = {}
    for bb in ('bart', 't5'):
        if E(f'mp_wm_{bb}.json'):
            for k, c in R(f'mp_wm_{bb}.json')['cells'].items():
                v, s = k.split('/'); att = 'weekday' if v == 'wm-w' else 'month'
                add[f"{bb}/wm ({att} attribute)/CONS single-attribute C3U4 ({att} editor)/{s}"] = (c['plus']['R2N'], c['minus']['R2N'], 2 * len(c['minus']['R']) // 2, c['minus']['n'], f'mp_wm_{bb}.json')
    if E('mp_gemma_decode.json'):
        for k, c in R('mp_gemma_decode.json')['cells'].items():
            s = k.split('_s')[1]; add[f'gemma/weekday/C3U4/s{s}'] = (None, c['minus_R2N'], len(c['minus_R']), c['worlds'], 'mp_gemma_decode.json')
    if E('mp_bind.json'):
        for k, c in R('mp_bind.json')['cells'].items():
            d, nm = k.split('/'); ed, s = nm.rsplit('_s', 1); add[f'bart/{d}/{ed}/s{s}'] = (None, c['R30'], 30, None, 'mp_bind.json')
    L += ['\n#### MP 清点（全部 seed-格子；“本轮补解码”一列为 v12 锁定后补跑的单向 minus）\n',
          '| 轮次 | 编辑器 | 骨干 | 域 | seed | plus R（末步） | minus 已解码 | minus R（末步） | t | 本轮补解码 minus R | 重复于 | 来源 |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    hit = 0
    for r in inv:
        a = add.get(r['editor_id']); hit += a is not None
        L.append(f"| {r['round']} | {r['editor']} | {r['backbone']} | {r['domain']} | {r['seed']} | {f3(r.get('R_plus_last')) if r.get('R_plus_last') is not None else (f3(a[0]) + '（本轮）' if a and a[0] is not None else '—')} | {'是' if r['minus_decoded'] else '否'} | "
                 f"{f3(r.get('R_minus_last'))} | {r.get('t_last') or '—'} | {f3(a[1]) + '（' + a[4] + '）' if a else '—'} | {r.get('duplicate_of') or ''} | {r['source']} |")
    L.append(f'\n补解码并入清点的格子：{hit} 个（文件中共 {len(add)} 个）。')
    if E('mp_screen.json'):
        sc = R('mp_screen.json')['cells']; gs = R('mp_gemma_screen.json')['cells'] if E('mp_gemma_screen.json') else {}; gd = R('mp_gemma_decode.json')['cells'] if E('mp_gemma_decode.json') else {}
        L += ['\n#### MP 潜空间筛查（单向 minus，2N 步；预测 = 投票读出每步都等于金标准的 world 比例）\n',
              '| 格子 | 锁定总体 | 确认集 | world | 解码 minus R_2N | 预测 minus R_2N | 解码不组合 | 预测 < 0.90 |', '|---|---|---|---|---|---|---|---|']
        rows = [(k, c['locked'], c['split'], c['worlds'], c['R2N_minus_decoded'], c['R2N_minus_predicted']) for k, c in sc.items()]
        rows += [(f'gemma/weekday/C3U4/s{k.split("_s")[1]}', True, 'confirm7', gd[k]['worlds'], gd[k]['minus_R2N'], gs[k]['R2N_minus_predicted']) for k in gs]
        for k, lk, sp, n, o, p in sorted(rows, key=lambda x: (not x[1], x[4] >= .9, x[0])):
            L.append(f"| {k} | {'是' if lk else '否'} | {sp} | {n} | {f3(o)} | {f3(p)} | {'是' if o < .9 else ''} | {'是' if p < .9 else ''} |")


def dxp_tables(L):
    L += ['\n#### DXP（每格：各 seed 的单向 plus 与 minus 的平均，再对 seed 平均；≥ 0.5 记为标出；每条路径的值为描述性）\n',
          '| 格子 | 锁定 | D_probe | D_equal | D_re | re 排除比例 | plus：D_probe / D_equal / D_re / re 比值中位数 | minus：同左 |', '|---|---|---|---|---|---|---|---|']
    for bb in ('bart', 't5'):
        for k, c in R(f'dxp_{bb}.json')['cells'].items():
            pp = lambda p: ' / '.join([f3(c['paths'][p]['D_probe']), f3(c['paths'][p]['D_equal']), f3(c['paths'][p]['D_re']), f3(c['paths'][p]['re_ratio_median'])])
            L.append(f"| {k} | {'是' if c['locked'] else '否'} | {f3(c['D_probe'])} | {f3(c['D_equal'])} | {f3(c['D_re'])} | {f3(c['re_excluded'])} | {pp('plus')} | {pp('minus')} |")


def cons2_tables(L):
    for bb in ('bart', 't5'):
        if not E(f'cons2_{bb}.json'): continue
        c2 = R(f'cons2_{bb}.json')
        L += [f'\n#### CONS2，{bb}（confirm11，48 步交替）\n', '| 格子 | world | R_24 | R_48 | 第 48 步读取 weekday / month | 解码判定 | 读取判定 |', '|---|---|---|---|---|---|---|']
        for k, c in c2['cells'].items():
            L.append(f"| {k} | {c['n']} | {f3(c['R_het'][23])} | {f3(c['R_het'][-1])} {ci(c['R_het'][-1], c['n'])} | {f3(c['reader'][-1]['weekday'])} / {f3(c['reader'][-1]['month'])} | {c['decode']} | {c['read']} |")
        L += ['', '| 族/方向 | 格子数 | 解码 | 读取 |', '|---|---|---|---|'] + [f"| {k} | {f['seeds']} | {f['decode']} | {f['read']} |" for k, f in c2['families'].items()]


def gpu(L):
    out = subprocess.run(['sacct', '-u', os.environ.get('USER', ''), '-S', '2026-12-05T00:00', '-X', '-n', '-P', '-o', 'JobID,JobName,ElapsedRaw,State,Partition'], capture_output=True, text=True).stdout
    rows = [x.split('|') for x in out.strip().splitlines() if x.split('|')[1].startswith('c12') and x.split('|')[4] == 'B300q']
    L += ['\n#### GPU 用量（sacct，B300q，作业名前缀 c12）\n', '| 作业 | 名称 | 秒 | 状态 |', '|---|---|---|---|'] + [f'| {a} | {b} | {c} | {d} |' for a, b, c, d, _ in rows]
    L.append(f'\n合计 {sum(int(r[2]) for r in rows) / 3600:.2f} GPU 小时（{len(rows)} 个作业）。')


def main():
    L = ['# v12 报告附表（report12.py 生成）']
    for f in (ws_tables, mp_tables, dxp_tables, cons2_tables, gpu): f(L)
    (ROOT / 'results/report_tables.md').write_text('\n'.join(L) + '\n'); print(len(L), 'lines')


if __name__ == '__main__':
    main()
