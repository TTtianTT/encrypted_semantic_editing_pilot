"""Round 27 B95.3 (LEAD_ROUND27 section 5): two-level intervals for the rows of Table 1 and table1_more that pool a trained editor over
seeds. The main interval of such a row becomes the two-level bootstrap of seed_ci.py (resample seeds with replacement, then worlds with
replacement within each drawn seed; pooled mean over the drawn records; 2000 resamples, numpy default_rng(3101), 95% quantiles), the same
function and records as seed_ci.py (whose values for the Table 1 rows it must reproduce exactly). Rows whose pooled value is 0 or 1 keep
the Clopper-Pearson interval over the distinct worlds, and closed-form rows (one operator, no seed) keep the world-cluster interval.
Rows (records as experiments/composability_mechanisms_v9/st.py): Table 1 - C3-U4 one-way minus R_2N (BART; T5Gemma is 1.00, CP) and
LoReFT-C1 R_2 (BART; T5Gemma 0.00, CP); table1_more - binding bind3 Att2L-U8 R_100 and R_30 (BART, 8 seeds).
Descriptive (not applied; a question for the lead): the latent-prediction and naive-prediction agreement rows pool (world, cell) records over
cells whose operators include trained seeds; their two-level interval with the cell's operator as the unit is computed from the records of
latent_l1_v5.py (generated/latent_l1_v5.json, field two_level) and copied here.
Writes generated/two_level.json (rows keyed by the table1.py key and backbone; the world-cluster interval printed before; the two-level
interval; per-seed values)."""
from collections import defaultdict
import numpy as np
from common import *
import seed_ci as SC

ST = SC.ST


def main():
    require_slurm(); stj = read(SC.STJ); rows = {}
    spec = {'C3U4_minus_R2N': [('v5', 'month', f'C3U4v4_s{s}', 'minus', 24) for s in ST.S3],
            'LoReFTC1_R2': [('v9', 'month', f'LoReFTC1_s{s}', 'plus', 2) for s in (45, 46, 47)],
            'bind_R100': [('v7', 'bind3', f'Att2LU8_s{s}', 'plus', 100) for s in range(42, 50)],
            'bind_R30': [('v7', 'bind3', f'Att2LU8_s{s}', 'plus', 30) for s in range(42, 50)]}
    c3 = read('paper/generated/c3u4_minus_v5.json')['rows']; sci = {(r['backbone'], r['editor'], r['path']): r for r in read('paper/generated/seed_ci.json')['rows'] if r['source'] == 'Table 1'}
    for key, cells in spec.items():
        recs = []
        for r, d, m, p, k in cells:
            for w, v in ST.per_world(ST.recs(r, 'bart', d, m, p), k).items(): recs.append((m, w, v))
        x = SC.summarise(recs)
        old = c3['bart']['ci95'] if key == 'C3U4_minus_R2N' else stj['bart'][key]['ci95']
        if key != 'C3U4_minus_R2N': assert abs(stj['bart'][key]['value'] - x['pooled']) < 1e-12 and stj['bart'][key]['n'] == x['n_records'], key
        else: assert abs(c3['bart']['value'] - x['pooled']) < 1e-12 and c3['bart']['n'] == x['n_records']
        ref = {'C3U4_minus_R2N': ('C3-U4', 'minus $\\Rk{2N}$'), 'LoReFTC1_R2': ('LoReFT-C1', '$\\Rk{2}$')}.get(key)
        if ref: assert sci[('bart',) + ref]['seed_ci'] == x['seed_ci'], (key, sci[('bart',) + ref]['seed_ci'], x['seed_ci'])
        assert not x['every_seed_boundary']
        rows[f'bart/{key}'] = dict(table='table1' if key in ('C3U4_minus_R2N', 'LoReFTC1_R2') else 'table1_more', value=x['pooled'], n=x['n_records'], worlds=x['worlds'],
                                   seeds=x['seeds'], seed_values=x['seed_values'], world_ci=old, two_level_ci=x['seed_ci'])
        print(key, round(x['pooled'], 4), 'world', [round(v, 4) for v in old], 'two-level', [round(v, 4) for v in x['seed_ci']], flush=True)
    l1 = read('paper/generated/latent_l1_v5.json')['per_backbone']
    desc = {bb: {k: l1[bb]['two_level'][k] for k in ('latent', 'naive')} | dict(units=l1[bb]['two_level']['units']) for bb in ('bart', 't5')}
    (PAPER / 'generated/two_level.json').write_text(json.dumps(dict(note=__doc__, reps=SC.REPS, seed=SC.SEED, rows=rows, descriptive_latent_rows=desc), indent=1) + '\n')


if __name__ == '__main__':
    main()
