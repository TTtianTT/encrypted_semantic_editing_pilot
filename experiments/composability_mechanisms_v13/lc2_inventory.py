"""v14 LC2 population (CPU; PLAN v14 LC2 and section 3 step 1). Reads result files only: no decoding, no latent readout, nothing past the
stored lengths (alternating 2N, one-way 4N).
(a) ALT4N (locked): alternating chains, units with stored decoded alternating R_2N >= 0.90:
  - state-supervised seed-cells of v13 ALT (composability_mechanisms_v12/results/alt_<bb>.json; decoded or reused records, their split);
  - closed-form RRR-16: the Table-1 base operator (v5 F_empty) on weekday, month, hour, compass8, both backbones, alternating path of the
    fifth round's chains (composability_mechanisms_v4/results/chains.csv, confirm5, t = 2N);
  - closed-form S-RRR (N-1): the v10 RK slot unit RKslot<N-1>, alternating shards at step 2N (composability_mechanisms_v9/results/shards;
    confirm7 on weekday and month, confirm5 on hour and compass8), as v13 LC resolves it.
(b) 10N: S-RRR (N-1), all one-way units of v13 LC (locked); RRR-16, all one-way units of v13 LC; the Table-1 C3-U4 editors (BART-base
  C3U4v4 s42-44, T5Gemma C3U4n s42-43; month, confirm5; plus and minus) (descriptive).
GPU estimate: per backbone, the v13 LC decode cost per (world, step) (results/lc_<bb>.json of v13: seconds over sum of worlds x steps,
engine loading included in that job's seconds but not counted separately). (a): 4N steps per unit (1..2N re-decoded and checked per world).
(b): 10N steps per unit (1..4N re-decoded and checked per world against v13 LC where it exists); also the cost if steps 1..4N were taken
from the stored v13 LC records (not the plan).
Output: results/lc2_population.json."""
import csv
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
import sym5_semantics as S

ROOT = Path(__file__).resolve().parent
EXP = ROOT.parent
V13 = EXP / 'composability_mechanisms_v12'
V5 = EXP / 'composability_mechanisms_v4'
V10 = EXP / 'composability_mechanisms_v9'
DOM = ('weekday', 'month', 'hour', 'compass8')
BB = ('bart', 't5')


def rd(p): return json.loads(Path(p).read_text())


def lc_cost():
    out = {}
    for bb in BB:
        L = rd(V13 / f'results/lc_{bb}.json'); ws = sum(u['n'] * u['steps'] for u in L['units'].values())
        out[bb] = dict(seconds=L['seconds'], world_steps=ws, s_per_world_step=L['seconds'] / ws)
    return out


def rk_rate(bb, d, r, path, t):
    v = []
    for f in sorted((V10 / 'results/shards').glob(f'chain_{bb}_{d}_natural_RKslot{r}_{path}_from_start_*.jsonl')):
        for line in open(f):
            x = json.loads(line)
            if x['step'] == t: v.append(bool(x['trajectory_success']))
    return (sum(v) / len(v), len(v)) if v else (None, 0)


def part_a():
    units = []
    for bb in BB:
        for k, c in rd(V13 / f'results/alt_{bb}.json')['cells'].items():
            v = c['R2N_alt']
            units.append(dict(family='state-supervised', key=k, round=c['round'], editor=c['editor'], seed=c['seed'], backbone=bb, domain=c['domain'],
                              N=c['N'], split=c['split'], worlds=c['n'], stored_t=c['t'], stored_R2N=v, stored_source=c['source'],
                              include=v is not None and v >= .90 and c['t'] == 2 * c['N']))
    rows = list(csv.DictReader(open(V5 / 'results/chains.csv')))
    for bb in BB:
        for d in DOM:
            N = len(S.states(d))
            r = [x for x in rows if (x['backbone'], x['domain'], x['method'], x['path']) == (bb, d, 'F_empty', 'alt_from_start') and int(x['t']) == 2 * N]
            v = float(r[0]['R_t']) if r else None
            units.append(dict(family='closed-form RRR-16', key=f'{bb}/{d}/RRR16/alt', round='v5', editor='RRR16 (F_empty)', seed=None, backbone=bb, domain=d,
                              N=N, split='confirm5', worlds=int(r[0]['n']) if r else None, stored_t=2 * N if r else None, stored_R2N=v,
                              stored_source='composability_mechanisms_v4/results/chains.csv', include=v is not None and v >= .90))
            v, n = rk_rate(bb, d, N - 1, 'alt', 2 * N)
            units.append(dict(family='closed-form S-RRR (N-1)', key=f'{bb}/{d}/RKslot{N - 1}/alt', round='v10', editor=f'RKslot{N - 1}', seed=None, backbone=bb,
                              domain=d, N=N, split='confirm7' if d in ('weekday', 'month') else 'confirm5', worlds=n or None, stored_t=2 * N if n else None,
                              stored_R2N=v, stored_source='composability_mechanisms_v9/results/shards', include=v is not None and v >= .90))
    return units


def part_b():
    lc = rd(V13 / 'results/lc_population.json')['units']; res = {bb: rd(V13 / f'results/lc_{bb}.json')['units'] for bb in BB}; units = []
    for u in lc:
        if not u['family'].startswith('closed-form') or not u['include']: continue
        fam = u['family']; hit = [v for v in res[u['backbone']].values() if v.get('family') == fam and v['domain'] == u['domain'] and v['path'] == u['path']]
        units.append(dict(family=fam, locked=fam == 'closed-form S-RRR (N-1)', key=f"{u['editor_id']}/{u['path']}", backbone=u['backbone'], domain=u['domain'],
                          path=u['path'], N=u['N'], split=u['split'], worlds=u['worlds'], stored_R2N=u['stored_R2N'],
                          v13_R4N=hit[0]['R_T'] if len(hit) == 1 else None, v13_steps=hit[0]['steps'] if len(hit) == 1 else None))
    c3 = {'bart': [f'C3U4v4_s{s}' for s in (42, 43, 44)], 't5': [f'C3U4n_s{s}' for s in (42, 43)]}
    for bb, eds in c3.items():
        for e in eds:
            for p in ('plus', 'minus'):
                units.append(dict(family='Table-1 C3-U4', locked=False, key=f'{bb}/month/{e}/{p}', backbone=bb, domain='month', path=p, N=12, split='confirm5',
                                  worlds=160, stored_R2N=None, v13_R4N=None, v13_steps=None,
                                  note='Table 1 row (paper/generated/c3u4_minus_v5.json editors; st.json C3U4_R2N): stored to 2N'))
    return units


def main():
    assert os.environ.get('SLURM_JOB_ID'), 'run via srun'
    cost = lc_cost(); A = part_a(); B = part_b(); ia = [u for u in A if u['include']]
    for u in ia: u['world_steps'] = u['worlds'] * 4 * u['N']; u['gpu_s_est'] = u['world_steps'] * cost[u['backbone']]['s_per_world_step']
    for u in B:
        u['world_steps'] = u['worlds'] * 10 * u['N']; u['gpu_s_est'] = u['world_steps'] * cost[u['backbone']]['s_per_world_step']
        u['gpu_s_est_beyond_4N'] = u['worlds'] * 6 * u['N'] * cost[u['backbone']]['s_per_world_step']
    cnt = lambda U, f: dict(sorted(Counter(f(u) for u in U).items()))
    hours = lambda U, k='gpu_s_est': {bb: sum(u[k] for u in U if u['backbone'] == bb) / 3600 for bb in BB}
    out = dict(rule='PLAN v14 LC2; result files only', cost=cost,
               a=dict(candidates=len(A), units=len(ia), excluded=[dict(key=u['key'], stored_R2N=u['stored_R2N']) for u in A if not u['include']],
                      by_family=cnt(ia, lambda u: u['family']), by_family_domain_backbone=cnt(ia, lambda u: f"{u['family']} | {u['domain']} | {u['backbone']}"),
                      by_backbone=cnt(ia, lambda u: u['backbone']), stored_margin=cnt(ia, lambda u: '= 1' if u['stored_R2N'] == 1 else '[0.95, 1)' if u['stored_R2N'] >= .95 else '[0.90, 0.95)'),
                      need_for_holds=-(-9 * len(ia) // 10), fewer_than_for_fails=-(-7 * len(ia) // 10), gpu_hours_est=hours(ia), units_list=A),
               b=dict(units=len(B), by_family=cnt(B, lambda u: u['family']), by_family_backbone_path=cnt(B, lambda u: f"{u['family']} | {u['backbone']} | {u['path']}"),
                      gpu_hours_est=hours(B), gpu_hours_est_beyond_4N_only=hours(B, 'gpu_s_est_beyond_4N'), units_list=B))
    (ROOT / 'results/lc2_population.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({'cost': cost, 'a': {k: v for k, v in out['a'].items() if k not in ('units_list', 'excluded')}, 'a_excluded': len(out['a']['excluded']),
                      'b': {k: v for k, v in out['b'].items() if k != 'units_list'}}, indent=1))


if __name__ == '__main__':
    main()
