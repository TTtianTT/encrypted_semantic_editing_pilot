"""v13 LC population (CPU; PLAN v13 LC and section 3 step 1). Reads result files only: no decoding, no latent readout, nothing past 2N.
Units = (editor, seed, backbone, domain, path), path in {one-way plus, one-way minus}, whose stored decoded one-way R_2N >= 0.90:
- state-supervised seed-cells of the v12 MP locked population (composability_mechanisms_v11/results/mp_population.json) on BART-base and
  T5Gemma 2B-2B only (not 9B-9B, not Gemma); decoded plus and minus R_2N, split, worlds, checkpoint and loader from v12's
  results/mp_screen.json (the same resolution v12 locked); the MP population already keeps one record per checkpoint (the earliest);
- closed-form RRR-16: the Table-1 operator (v4 base operator = v5 F_empty) on weekday, month, hour, compass8, both backbones, its earliest
  locked record with both one-way paths decoded to 2N (v5 results/chains.csv, method F_empty, confirm5); on T5Gemma hour the base rank is 32;
- closed-form S-RRR at rank N-1: the v10 RK unit (RKslot<N-1>), weekday and month on confirm7, hour and compass8 on confirm5 (v10
  results/shards, trajectory_success at step 2N).
GPU estimate: every unit decoded again over 4N steps (steps 1..2N re-decoded and checked per world against the stored records where
those exist), at the v12 per-(world, step) decode cost (v12 run ledger, WS chains: 37 chains x 3 paths x 24 steps x 160 worlds per backbone).
Output: results/lc_population.json."""
import csv
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
import sym5_semantics as S

ROOT = Path(__file__).resolve().parent
EXP = ROOT.parent
V12 = EXP / 'composability_mechanisms_v11'
V5 = EXP / 'composability_mechanisms_v4'
V10 = EXP / 'composability_mechanisms_v9'
DOM = ('weekday', 'month', 'hour', 'compass8')


def ws_steps_cost():
    L = json.loads((V12 / 'run_ledger.json').read_text())['jobs']; ws = {j['name']: j['elapsed_s'] for j in L if j['unit'] == 'ws'}
    n = 37 * 3 * 24 * 160
    return {'bart': ws['c12ws_bart'] / n, 't5': ws['c12ws_t5'] / n}


def rk_rate(bb, d, r, path, t):
    v = []
    for f in sorted((V10 / 'results/shards').glob(f'chain_{bb}_{d}_natural_RKslot{r}_{path}_from_start_*.jsonl')):
        for line in open(f):
            x = json.loads(line)
            if x['step'] == t: v.append(bool(x['trajectory_success']))
    return (sum(v) / len(v), len(v)) if v else (None, 0)


def main():
    assert os.environ.get('SLURM_JOB_ID'), 'run via srun'
    pop = json.loads((V12 / 'results/mp_population.json').read_text()); scr = json.loads((V12 / 'results/mp_screen.json').read_text())['cells']
    units = []
    for c in pop['locked_population']:
        if c['backbone'] not in ('bart', 't5'): continue
        s = scr[c['editor_id']]; N = len(S.states(c['domain']))
        for path, key in (('plus', 'R2N_plus_decoded'), ('minus', 'R2N_minus_decoded')):
            v = s[key]; t = c['t_' + path]
            units.append(dict(family='state-supervised', round=c['round'], editor=c['editor'], editor_id=c['editor_id'], backbone=c['backbone'],
                              domain=c['domain'], seed=c['seed'], path=path, N=N, stored_t=t, stored_R2N=v, split=s['split'], worlds=s['worlds'],
                              checkpoint=s['checkpoint'], loader=s['loader'], source=c['source'], include=v is not None and v >= .90 and t == 2 * N))
    rows = list(csv.DictReader(open(V5 / 'results/chains.csv')))
    for bb in ('bart', 't5'):
        for d in DOM:
            N = len(S.states(d))
            for path in ('plus', 'minus'):
                r = [x for x in rows if (x['backbone'], x['domain'], x['method'], x['path']) == (bb, d, 'F_empty', f'{path}_from_start') and int(x['t']) == 2 * N]
                v = float(r[0]['R_t']) if r else None
                units.append(dict(family='closed-form RRR-16', round='v5', editor='RRR16 (F_empty, base operator)', editor_id=f'{bb}/{d}/RRR16', backbone=bb,
                                  domain=d, seed=None, path=path, N=N, stored_t=2 * N if r else None, stored_R2N=v, split='confirm5',
                                  worlds=int(r[0]['n']) if r else None, checkpoint=f'composability_mechanisms_v3/local/{bb}_rrr_{d}_natural_base.pt', loader='base_ops',
                                  source='composability_mechanisms_v4/results/chains.csv', include=v is not None and v >= .90,
                                  note='base rank 32 (T5Gemma hour)' if (bb, d) == ('t5', 'hour') else None))
                v, n = rk_rate(bb, d, N - 1, path, 2 * N)
                units.append(dict(family='closed-form S-RRR (N-1)', round='v10', editor=f'RKslot{N - 1}', editor_id=f'{bb}/{d}/RKslot{N - 1}', backbone=bb,
                                  domain=d, seed=None, path=path, N=N, stored_t=2 * N if n else None, stored_R2N=v,
                                  split='confirm7' if d in ('weekday', 'month') else 'confirm5', worlds=n or None,
                                  checkpoint=f'composability_mechanisms_v9 RK fit (rank {N - 1}, slot)', loader='v10 RK slot operator',
                                  source='composability_mechanisms_v9/results/shards', include=v is not None and v >= .90))
    cost = ws_steps_cost(); inc = [u for u in units if u['include']]
    for u in inc: u['world_steps_4N'] = u['worlds'] * 4 * u['N']; u['gpu_seconds_est'] = u['world_steps_4N'] * cost[u['backbone']]
    by = defaultdict(lambda: dict(units=0, gpu_h=0.0))
    for u in inc:
        k = f"{u['family']} | {u['domain']} | {u['path']} | {u['backbone']}"; by[k]['units'] += 1; by[k]['gpu_h'] += u['gpu_seconds_est'] / 3600
    tot = sum(u['gpu_seconds_est'] for u in inc) / 3600
    month_hour = sum(u['gpu_seconds_est'] for u in inc if u['domain'] in ('month', 'hour')) / 3600
    out = dict(rule='PLAN v13 LC; result files only', cost_s_per_world_step=cost, units=units, n_candidates=len(units), n_units=len(inc),
               excluded=[dict(editor_id=u['editor_id'], path=u['path'], stored_R2N=u['stored_R2N'], stored_t=u['stored_t'], N=u['N']) for u in units if not u['include']],
               by_family_domain_path_backbone=dict(sorted(by.items())),
               counts=dict(family=Counter(u['family'] for u in inc), domain=Counter(u['domain'] for u in inc), path=Counter(u['path'] for u in inc),
                           backbone=Counter(u['backbone'] for u in inc)),
               gpu_hours_est=dict(total=tot, bart=sum(u['gpu_seconds_est'] for u in inc if u['backbone'] == 'bart') / 3600,
                                  t5=sum(u['gpu_seconds_est'] for u in inc if u['backbone'] == 't5') / 3600, month_and_hour_only=month_hour,
                                  note='4N steps decoded per unit at the v12 WS per-(world, step) cost; engine loading and checkpoint loading not included'))
    (ROOT / 'results/lc_population.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: out[k] for k in ('n_candidates', 'n_units', 'counts', 'gpu_hours_est')}, indent=1)); print(len(out['excluded']), 'excluded')


if __name__ == '__main__':
    main()
