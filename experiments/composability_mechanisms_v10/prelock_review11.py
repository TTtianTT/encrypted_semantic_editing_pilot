"""v11 pre-lock review collation (CPU; PLAN v11 section 3 item 2). Reads the pre-lock outputs (no confirmation data) and writes
results/prelock_review11.json: admissions per (unit, branch or objective, combination, beta), the dev values of the discriminability
pre-check per locked test with the side of each hypothesis's threshold they fall on, and the GPU hours from sacct.
Design rule 1 (v10, kept in v11): these dev values are recorded only; no condition is removed or demoted on their basis."""
import subprocess
from collections import defaultdict
from symutil import *

BASE_UPD = dict(PC1=600, PCU4=1200, PConly=1200, TFcyc=600, TFinv=600, C1=600, C3U4=1200)


def side(x, hi=.90, lo=.20):
    return 'hi' if x >= hi else ('lo' if x <= lo else 'mid')


def admissions():
    out = {}
    for f in sorted((ROOT / 'results').glob('train11_*_*.json')):
        bb, part = f.stem.split('_')[1:3]; tr = read(f); g = defaultdict(list)
        for k, r in tr.items():
            if k.startswith('_'): continue
            v, d, *rest = k.split('/'); beta = rest[0] if len(rest) == 2 else '-'; s = rest[-1]
            g[f'{part}/{bb}/{v}/{d}/{beta}'].append(dict(seed=s, admitted=r['admitted'], dev=round(r['dev']['admit_measure']['rate'], 4),
                                                       retrained=r['updates'] > BASE_UPD[v], updates=r['updates']))
        for k, L in g.items(): out[k] = dict(admitted=sum(x['admitted'] is True for x in L), n=len(L), seeds=L)
    return out


def latent(pre):
    """PC / TFB: per (branch, combination, beta), the simulated one-way R_2N per path of every seed and the locked cell rule applied to the
    admitted seeds' simulated values (D is not available in latent space; the H-label-state / H-tf-state D condition is left to the lock)."""
    out = {}
    for bb, P in pre.items():
        for part in ('PC', 'TFB'):
            g = defaultdict(list)
            for k, r in P[part].items():
                v, d, beta, s = k.split('/'); g[f'{part}/{bb}/{v}/{d}/{beta}'].append((s, r))
            for k, L in g.items():
                rows = [dict(seed=s, admitted=r['admitted'], R2N_plus=r['sim']['plus']['R2N_sim'], R2N_minus=r['sim']['minus']['R2N_sim'],
                             step1_target_plus=r['sim']['plus']['step1_reads_target'], step1_source_plus=r['sim']['plus']['step1_reads_source']) for s, r in L]
                adm = [x for x in rows if x['admitted'] or k.split('/')[2] == 'PConly']
                hi = sum(min(x['R2N_plus'], x['R2N_minus']) >= .90 for x in adm); lo = sum(max(x['R2N_plus'], x['R2N_minus']) <= .20 for x in adm)
                dev_side = ('n_admitted<2' if len(adm) < 2 else 'state side (R_2N >= 0.90 on both paths in >= 2 seeds)' if hi >= 2
                            else 'instr side (R_2N <= 0.20 on both paths in >= 2 seeds)' if lo >= 2 else 'between')
                out[k] = dict(seeds=rows, n_admitted=len(adm), n_state=hi, n_low=lo, dev_side=dev_side)
    return out


def cons(pre):
    out = {}
    for bb, P in pre.items():
        cp = P.get(f'cons_prep_{bb}') or {}
        for fam in ('RRR16', 'SRRR'):
            ch = cp.get('dev_chains', {})
            if f'{fam}/alt24' in ch:
                a = ch[f'{fam}/alt24']['R']; out[f'{bb}/{fam}'] = dict(seeds={'closed form': dict(R_het2=a[1], R_het3=a[2], R_het24=a[-1], M24=ch[f'{fam}/M+24'][-1], W14=ch[f'{fam}/W+14'][-1])})
        for k, r in P['CONS'].items():
            v, s = k.split('/'); out.setdefault(f'{bb}/{v}', dict(seeds={}))['seeds'][s] = dict(R_het2=r['alt24'][1], R_het3=r['alt24'][2], R_het24=r['alt24'][-1],
                                                                                              M24=r['M24'][-1], W14=r['W14'][-1])
        out[f'{bb}/G_wm_dev'] = cp.get('G_wm_dev')
    for k, c in out.items():
        if not isinstance(c, dict) or 'seeds' not in c: continue
        S_ = list(c['seeds'].values()); need = 1 if 'closed form' in c['seeds'] else 2
        st = sum(x['R_het24'] >= .90 for x in S_); ins = sum(x['R_het3'] <= .20 for x in S_)
        c['dev_side'] = 'H-het-state side' if st >= need else ('H-het-instr side' if ins >= need else 'between')
    return out


def fa(pre):
    out = {}
    for bb, P in pre.items():
        f = P.get(f'fa_prelock_{bb}') or {}
        for d, c in f.get('combos', {}).items():
            r = c['N'] - 1; v = {x: c['sim'][f'{x}/{r}'] for x in ('FAaa', 'FAas', 'FAsa', 'FAss', 'FAw')}
            fit = all(v['FAas'][p] <= .50 and v['FAss'][p] >= .95 for p in ('plus', 'minus')); app = all(v['FAas'][p] >= .95 and v['FAaa'][p] <= .50 for p in ('plus', 'minus'))
            out[f'{bb}/{d}'] = dict(r=r, sim=v, dev_decoded_FAas_plus=c['dev_decoded_FAas_N-1_plus'], dev_side='H-fit side' if fit else ('H-apply side' if app else 'between'))
        if 'ord' in f: out[f'{bb}/ORD'] = f['ord']
    return out


def ds(pre):
    out = {}
    for bb, P in pre.items():
        for d, E in (P.get(f'ds_smoke_{bb}') or {}).items():
            if d in ('resources', 'seconds'): continue
            for e, v in E.items(): out[f'{bb}/{d}/{e}'] = dict(R1=v['R'][0], R2=v['R'][1], R_last=v['R'][-1], steps=len(v['R'])) if 'R' in v else v   # 'clean/...': clean-code reference
    return out


def gpu_hours():
    q = subprocess.run(['sacct', '-u', os.environ.get('USER', ''), '-S', '2026-12-05', '-X', '-n', '-P', '-o', 'JobID,JobName,Partition,State,ElapsedRaw,AllocTRES'],
                       capture_output=True, text=True).stdout
    jobs = []; tot = 0.0
    for line in q.splitlines():
        j, name, part, state, el, tres = line.split('|')
        if not name.startswith('cm10') or 'gres/gpu' not in tres: continue
        n = int(tres.split('gres/gpu=')[1].split(',')[0]); h = int(el) * n / 3600; tot += h; jobs.append(dict(job=j, name=name, state=state, gpu_h=round(h, 3)))
    return dict(total=round(tot, 2), cap=40, report_line=30, jobs=jobs)


def main():
    require_slurm(); pre = {bb: read(ROOT / f'results/prelock11_{bb}.json') for bb in ('bart', 't5')}
    out = dict(wm_gate=read(ROOT / 'results/wm_gate.json'), pc_probes=read(ROOT / 'results/pc_probes.json'),
               tfb_timing={bb: read(ROOT / f'results/tfb_timing_{bb}.json') for bb in ('bart', 't5')}, admissions=admissions(),
               precheck=dict(PC_TFB=latent(pre), CONS=cons(pre), FA=fa(pre), DS=ds(pre), DX={bb: (pre[bb].get(f'dx_smoke_{bb}') or {}).get('cells') for bb in pre},
                             DX_selftest=read(ROOT / 'results/dx_selftest.json')['verdicts'], WL={bb: read(ROOT / f'results/wl_{bb}_dev.json')['families'] for bb in pre}),
               gpu=gpu_hours())
    dump(ROOT / 'results/prelock_review11.json', out)
    for k, v in out['precheck']['PC_TFB'].items(): print(k, v['n_admitted'], v['n_state'], v['n_low'], v['dev_side'], flush=True)
    for k, v in out['precheck']['CONS'].items(): print('CONS', k, v if not isinstance(v, dict) or 'seeds' not in v else (v['dev_side'], v['seeds']), flush=True)
    for k, v in out['precheck']['FA'].items(): print('FA', k, v.get('dev_side'), flush=True)
    print('gpu', out['gpu']['total'], flush=True)


if __name__ == '__main__':
    main()
