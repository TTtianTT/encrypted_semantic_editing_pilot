"""v10 ST (CPU; existing data only; PLAN v10 section 3, ST; review M9). For every row of the paper's Table 1 (paper/scripts/table1.py, month,
both backbones): n (worlds x seeds), the pooled value (mean over worlds and seeds), the seed median, and the 95% world-cluster bootstrap CI of
the pooled value (2000 replicates, seed 3101; a world's value is its mean over seeds), from the original per-world chain records:
- R_k rows: trajectory success at step k on the stated path (v5 L, v6 M1, v8 N1 / N3, v9 B1 / B2, v7 K);
- agreement rows (v5 L1): per-(world, cell) agreement of the locked readout (argmax_full) and of the naive step-1 rule with the decoded
  outcome at 2N, over all non-CE L cells of the backbone (lcore.world_table), worlds clustered across cells;
- B6 (decode and re-encode): only the aggregate R was stored; n = 160 and a Wilson interval.
Output: results/st.json (the paper's build step turns it into ...Val / ...N / ...Lo / ...Hi macros)."""
from collections import defaultdict
import lcore
from symutil import *

V = {r: EXP / d for r, d in (('v5', 'composability_mechanisms_v4'), ('v6', 'composability_mechanisms_v5'), ('v7', 'composability_mechanisms_v6'),
                            ('v8', 'composability_mechanisms_v7'), ('v9', 'composability_mechanisms_v8'))}
S3 = (42, 43, 44)


def recs(rnd, bb, d, method, path):
    out = []
    for f in sorted((V[rnd] / 'results/shards').glob(f'chain_{bb}_{d}_natural_{method}_{path}_from_start_*.jsonl')): out += rows(f)
    return out


def per_world(rs, k):
    return {r['world_id']: float(r['trajectory_success']) for r in rs if r['step'] == k}


def summarise(cells, k):
    """cells: list of record lists (one per seed / editor); value per (world, seed) at step k."""
    tabs = [per_world(rs, k) for rs in cells if rs]
    if not tabs: return None
    wid, val = [], []
    for t in tabs:
        for w, v in t.items(): wid.append(w); val.append(v)
    est, rm = lcore.cluster_boot(wid, np.array(val)[:, None]); ci = np.quantile(rm[:, 0], [.025, .975]).tolist()
    return dict(n=len(val), worlds=len(set(wid)), seeds=len(tabs), value=float(est[0]), seed_median=float(np.median([np.mean(list(t.values())) for t in tabs])),
                seed_values=[float(np.mean(list(t.values()))) for t in tabs], ci95=ci)


def agreement(bb):
    cells = read(V['v5'] / 'results/predictions.json')['L']['cells']; wid, lat, nai = [], [], []
    for key, c in cells.items():
        if c['family'] == 'CE' or not key.startswith(f'L/{bb}/'): continue
        _, _, d, method, path = key.split('/'); rs = recs('v5', bb, d, method, path)
        if not rs or 'argmax_full' not in rs[0]: continue
        import sym5_semantics as S
        tab = lcore.world_table(rs, 2 * len(S.states(d)))
        for w, x in tab.items(): wid.append(w); lat.append(float(x['pred'] == x['obs'])); nai.append(float(x['naive'] == x['obs']))
    if not wid: return None, None
    est, rm = lcore.cluster_boot(wid, np.stack([lat, nai], 1)); q = lambda j: np.quantile(rm[:, j], [.025, .975]).tolist()
    return dict(n=len(wid), worlds=len(set(wid)), value=float(est[0]), ci95=q(0)), dict(n=len(wid), worlds=len(set(wid)), value=float(est[1]), ci95=q(1))


def main():
    require_slurm(); out = {}
    for bb in ('bart', 't5'):
        c1 = 'C1v1' if bb == 'bart' else 'C1v3'; u1 = 'C1U4v4' if bb == 'bart' else 'C1U4n'; u3 = 'C3U4v4' if bb == 'bart' else 'C3U4n'
        sd = lambda m: [f'{m}_s{s}' for s in (S3 if not m.endswith('n') or bb == 'bart' else (42, 43))]
        rows_ = {'RRR16_R1': ('v5', 'month', ['F_empty'], 'plus', 1), 'RRR16_R2N': ('v5', 'month', ['F_empty'], 'plus', 24),
                 'C1_R1': ('v5', 'month', sd(c1), 'plus', 1), 'C1_R2N': ('v5', 'month', sd(c1), 'plus', 24), 'C1U4_R2N': ('v5', 'month', sd(u1), 'plus', 24),
                 'C3U4_R2N': ('v5', 'month', sd(u3), 'plus', 24), 'F1_plus_R2N': ('v5', 'month', ['F_{1}'], 'plus', 24), 'F1_alt_R2N': ('v5', 'month', ['F_{1}'], 'alt', 24),
                 'unseen_SRRR16_R2N': ('v6', 'month-mt', ['F_empty'], 'plus', 24), 'nat_SRRR_R2N': ('v8', 'month-nat', ['nat_F_empty'], 'plus', 24),
                 'nat_C1_R2': ('v8', 'month-nat', [f'C1nat_s{s}' for s in (50, 51, 52)], 'plus', 2), 'B1a_R1': ('v9', 'month', ['B1a'], 'plus', 1),
                 'B1c_R2N': ('v9', 'month', ['B1c'], 'plus', 24), 'LoReFTC1_R2': ('v9', 'month', [f'LoReFTC1_s{s}' for s in (45, 46, 47)], 'plus', 2)}
        o = {k: summarise([recs(r, bb, d, m, p) for m in ms], kk) for k, (r, d, ms, p, kk) in rows_.items()}
        o['latent_agreement'], o['naive_agreement'] = agreement(bb)
        b6 = read(V['v9'] / 'results/predictions.json')['B6'][bb]['month']['reencode']['R2N']; k6 = int(round(b6 * 160))
        o['reencode_R2N'] = dict(n=160, value=b6, ci95=wilson(k6, 160), note='aggregate only (Wilson)')
        if bb == 'bart':
            K = [recs('v7', bb, 'bind3', f'Att2LU8_s{s}', 'plus') for s in range(42, 50)]
            o['bind_R30'] = summarise(K, 30); o['bind_R100'] = summarise(K, 100)
        out[bb] = o; print('st', bb, {k: (v and round(v['value'], 3), v and v['n']) for k, v in o.items()}, flush=True)
    dump(ROOT / 'results/st.json', out)


if __name__ == '__main__':
    main()
