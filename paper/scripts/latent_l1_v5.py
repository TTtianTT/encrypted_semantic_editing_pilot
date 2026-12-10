"""Round 24 B79 (LEAD_ROUND24 section 4, item 1; CPU, locked records only): the 'Latent prediction' row of Table 1 as the fifth round's
locked L1 statistic (per-(world, cell) agreement of the locked latent prediction with the decoded outcome, main cells: state family,
not new), with its n and a world-cluster bootstrap interval recomputed from the locked records.

Inputs (main checkout, composability_mechanisms_v4, read only): protocol.json (verified with lib5.verify_protocol5: every locked source
and data file by SHA-256), the locked simulation files results/simulate_<bb>.json.gz and the post-lock chain shards results/shards.
The per-(world, cell) tables are rebuilt with the round's own functions (analyze.merged, lcore.world_table, lcore.cell_summary) and the
selection of analyze.l_unit; lcore.pooled gives records / latent / naive, which must equal the locked predictions.json L1 values exactly
(and its latent-minus-naive interval, same bootstrap call, must equal the locked one). The interval of the latent agreement alone is
lcore.cluster_boot with the round's settings (latent and naive columns resampled together) (2000 replicates, seed 3101, worlds resampled with replacement), 2.5% and 97.5% quantiles.
Writes generated/latent_l1_v5.json."""
import subprocess
import sys
from common import *

MAIN = Path(subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True,
                           check=True).stdout.strip()).parent
V4 = 'experiments/composability_mechanisms_v4'


def main():
    require_slurm()
    sys.path.insert(0, str(MAIN / V4))
    import numpy as np
    import lib5
    import lcore
    import analyze as A
    for f in ('lib5.py', 'lcore.py', 'analyze.py', 'results/predictions.json'):
        assert (MAIN / V4 / f).read_bytes() == (REPO / V4 / f).read_bytes(), f'{f} differs between the main checkout and this worktree'
    p = lib5.verify_protocol5(); bbs = ['bart', 't5']
    sims = A.load_sims(bbs, lib5.ROOT / 'results'); A.load_chains([lib5.SHARDS])
    locked = read(f'{V4}/results/predictions.json')['L']['per_backbone']
    out = dict(note=__doc__, per_backbone={})
    for bb in bbs:
        tabs, cells = {}, {}
        for key, c in p['simulate'][bb]['cells'].items():
            if c['unit'] != 'L': continue
            rs, mm = A.merged(bb, c['domain'], c['method'], c['path'], sims)
            if rs is None: continue
            tab = lcore.world_table(rs, min(2 * c['N'], A.steps_of(rs)), latent='argmax_locked')
            s = lcore.cell_summary(tab); s.update(family=c['family'], new=c['new']); cells[key] = s; tabs[key] = tab
        main_ = {k: t for k, t in tabs.items() if cells[k]['family'] == 'state' and not cells[k]['new']}
        pl = lcore.pooled(main_, boot=lcore.boot_diff_ci); L1 = locked[bb]['L1']
        for k in ('records', 'latent', 'naive', 'majority_reference'): assert pl[k] == L1[k], (bb, k, pl[k], L1[k])
        assert pl['latent_minus_naive'] == L1['latent_minus_naive'], (bb, pl['latent_minus_naive'], L1['latent_minus_naive'])
        wid, lat, nai = [], [], []
        for c, tab in main_.items():
            for w, x in tab.items(): wid.append(w); lat.append(x['pred'] == x['obs']); nai.append(x['naive'] == x['obs'])
        est, rm = lcore.cluster_boot(wid, np.stack([np.array(lat, float), np.array(nai, float)], 1))
        lo, hi = np.quantile(rm[:, 0], [.025, .975]).tolist(); nlo, nhi = np.quantile(rm[:, 1], [.025, .975]).tolist()
        assert abs(float(est[1]) - L1['naive']) < 1e-12
        assert abs(float(est[0]) - L1['latent']) < 1e-12
        out['per_backbone'][bb] = dict(records=pl['records'], cells=len(main_), worlds=len(set(wid)), latent=pl['latent'], naive=pl['naive'],
                                       latent_ci95=[lo, hi], naive_ci95=[nlo, nhi], latent_minus_naive=pl['latent_minus_naive'], locked_verdict=L1['verdict'],
                                       cells_list=sorted(main_))
        print(bb, 'records', pl['records'], 'cells', len(main_), 'worlds', len(set(wid)), 'latent', round(pl['latent'], 4), 'ci95',
              [round(lo, 4), round(hi, 4)], 'naive', round(pl['naive'], 4), [round(nlo, 4), round(nhi, 4)], flush=True)
    (PAPER / 'generated/latent_l1_v5.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
