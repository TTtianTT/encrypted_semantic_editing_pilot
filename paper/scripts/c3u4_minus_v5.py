"""Table 1, row 7 (LEAD_ROUND9 B26; descriptive): one-way minus R_2N of the same C3-U4 editors as row 6 (fifth round, month, confirm5;
BART C3U4v4 seeds 42-44, T5Gemma C3U4n seeds 42-43; t = 24), from the fifth round's per-world chain shards (gitignored, in the main
checkout: experiments/composability_mechanisms_v4/results/shards). Only trajectory_success at step 24 is read from each record (no
latent-readout field). Pooled value over (seed, world) records, seed values, and the 95% interval: world-cluster percentile bootstrap
(worlds resampled with all their seeds' records; 2000 resamples, seed 3101) when the value is strictly between 0 and 1, otherwise the
exact Clopper-Pearson interval over the distinct worlds (rule 11). Output: generated/c3u4_minus_v5.json."""
import subprocess
import numpy as np
from scipy.stats import beta as _beta
from common import *

MAIN = Path(subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()).parent
SH = MAIN / 'experiments/composability_mechanisms_v4/results/shards'
ED = {'bart': ('C3U4v4', (42, 43, 44)), 't5': ('C3U4n', (42, 43))}
T = 24


def cp(k, n):
    return (0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k)))


def seed_map(bb, m, s):
    out = {}
    for f in sorted(SH.glob(f'chain_{bb}_month_natural_{m}_s{s}_minus_from_start_*.jsonl')):
        for line in open(f):
            r = json.loads(line)
            if r['step'] == T: out[r['world_id']] = float(r['trajectory_success'])
    return out


def main():
    require_slurm(); res = {}
    for bb, (m, seeds) in ED.items():
        maps = [seed_map(bb, m, s) for s in seeds]; ws = sorted(set().union(*maps)); assert all(len(x) == len(ws) for x in maps), [len(x) for x in maps]
        V = np.array([[x[w] for x in maps] for w in ws]); val = float(V.mean()); n = int(V.size); W = len(ws)
        o = dict(editors=[f'{m}_s{s}' for s in seeds], t=T, n=n, worlds=W, seeds=len(seeds), value=val, seed_values=[float(x) for x in V.mean(0)])
        if 0 < val < 1:
            I = np.random.default_rng(3101).integers(0, W, size=(2000, W)); bs = V[I].mean((1, 2)); o['ci95'] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
            o['interval'] = 'world-cluster bootstrap'
        else:
            k = round(val * W); o['ci95'] = list(cp(k, W)); o['interval'] = 'Clopper-Pearson over the distinct worlds'
        res[bb] = o; print(bb, json.dumps(o), flush=True)
    (PAPER / 'generated/c3u4_minus_v5.json').write_text(json.dumps(dict(source='fifth-round per-world shards (trajectory_success at step 24 only)', rows=res), indent=1) + '\n')


if __name__ == '__main__':
    main()
