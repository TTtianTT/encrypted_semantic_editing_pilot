"""v10 ST addition after the lock (INTEGRATION_v10 section 3; DEVIATIONS 17; CPU; existing data only; descriptive).
st.py covers the rows of Table 1 (month). The paper also cites numbers of other claims; this script adds n and 95% world-cluster
bootstrap CIs (2000 replicates, seed 3101, as st.py) for those that rest on per-world chain records:
- v5_C1_R2 (CL1): v5 L, month, CE editor C1 (BART C1v1, T5Gemma C1v3, seeds 42-44), plus path, step 2;
- nat_C1_R1 (CL17): v8 N3, month-nat, C1nat seeds 50-52, plus, step 1;
- g9b/<d>/... (CL18): v8 G, T5Gemma 9B-9B, weekday and month: C1 R_1 and R_2 (all C1 seeds), C3-U4 R_2N (all seeds), F_empty (closed-form
  slot operator) R_2N, plus path;
- S/<bb>/<d>/... (CL24): v9 S, the five new seeds 45-49, C1 R_2 and C3-U4 R_2N, plus path, per combination;
- do/weekday/... (CL25): v9 DO, Gemma 2 2B weekday, from do_run_gemma (per-world trajectory success): SRRR16 R_2N, C1 R_1 / R_2,
  C3-U4 R_2N (seeds 45-47), plus path;
- L3 (CL9): v5 L3, the step-1 disagreement D is stored per cell only (D_n = 160 worlds); the smallest D over CE cells and the largest D
  over state-editor cells, each with a Wilson interval over its 160 worlds (not a bootstrap; labelled).
Not covered (no per-world record exists): CL2 write cosines and probe accuracies (v2 stored medians only).
Output: results/st2.json."""
import gzip
import lcore
from symutil import *
from st import recs, summarise, V


def do_row(cells, k):
    wid, val = [], []
    for c in cells:
        for w, ok in zip(c['world_ids'], c['ok']): wid.append(w); val.append(float(ok[k - 1]))
    est, rm = lcore.cluster_boot(wid, np.array(val)[:, None]); ci = np.quantile(rm[:, 0], [.025, .975]).tolist()
    return dict(n=len(val), worlds=len(set(wid)), seeds=len(cells), value=float(est[0]), ci95=ci)


def seeds_of(rnd, bb, d, stem):
    fs = sorted((V[rnd] / 'results/shards').glob(f'chain_{bb}_{d}_natural_{stem}_s*_plus_from_start_*.jsonl'))
    return sorted({f.name.split(f'_{stem}_')[1].split('_')[0] for f in fs})


def main():
    require_slurm(); out = {}
    for bb, c1 in (('bart', 'C1v1'), ('t5', 'C1v3')):
        out[f'v5_C1_R2/{bb}'] = summarise([recs('v5', bb, 'month', f'{c1}_s{s}', 'plus') for s in (42, 43, 44)], 2)
        out[f'nat_C1_R1/{bb}'] = summarise([recs('v8', bb, 'month-nat', f'C1nat_s{s}', 'plus') for s in (50, 51, 52)], 1)
    for d, N in (('weekday', 7), ('month', 12)):
        s1 = seeds_of('v8', 't5_9b', d, 'C1'); s3 = seeds_of('v8', 't5_9b', d, 'C3U4')
        out[f'g9b/{d}/C1_R1'] = summarise([recs('v8', 't5_9b', d, f'C1_{s}', 'plus') for s in s1], 1)
        out[f'g9b/{d}/C1_R2'] = summarise([recs('v8', 't5_9b', d, f'C1_{s}', 'plus') for s in s1], 2)
        out[f'g9b/{d}/C3U4_R2N'] = summarise([recs('v8', 't5_9b', d, f'C3U4_{s}', 'plus') for s in s3], 2 * N)
        out[f'g9b/{d}/Fempty_R2N'] = summarise([recs('v8', 't5_9b', d, 'F_empty', 'plus')], 2 * N)
    for bb, d, N in (('bart', 'weekday', 7), ('bart', 'month', 12), ('t5', 'month', 12)):
        out[f'S/{bb}/{d}/C1_R2'] = summarise([recs('v9', bb, d, f'C1_s{s}', 'plus') for s in range(45, 50)], 2)
        out[f'S/{bb}/{d}/C3U4_R2N'] = summarise([recs('v9', bb, d, f'C3U4_s{s}', 'plus') for s in range(45, 50)], 2 * N)
    with gzip.open(V['v9'] / 'results/do_run_gemma.json.gz', 'rt') as f: g = json.load(f)
    c = lambda m: [g[f'confirm7/weekday/{m}/plus']] if m == 'SRRR16' else [g[f'confirm7/weekday/{m}_s{s}/plus'] for s in (45, 46, 47)]
    out['do/weekday/SRRR16_R2N'] = do_row(c('SRRR16'), 14); out['do/weekday/C1_R1'] = do_row(c('C1'), 1)
    out['do/weekday/C1_R2'] = do_row(c('C1'), 2); out['do/weekday/C3U4_R2N'] = do_row(c('C3U4'), 14)
    L3 = read(V['v5'] / 'results/predictions.json')['L']['L3']['cells']
    for fam, fn, name in (('CE', min, 'L3/CE_D_min'), ('state', max, 'L3/state_D_max')):
        cs = {k: v for k, v in L3.items() if v['family'] == fam and v['D'] is not None}; k = fn(cs, key=lambda x: cs[x]['D']); x = cs[k]
        out[name] = dict(cell=k, n=x['D_n'], value=x['D'], ci95=wilson(int(round(x['D'] * x['D_n'])), x['D_n']), cells=len(cs), note='cell-level; Wilson over the worlds of the extreme cell')
    for k, v in out.items(): print('st2', k, v and (round(v['value'], 3), v['n'], [round(x, 3) for x in v['ci95']]), flush=True)
    dump(ROOT / 'results/st2.json', out)


if __name__ == '__main__':
    main()
