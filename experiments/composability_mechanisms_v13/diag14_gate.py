"""v14 G14-0 diagnosis (CPU; after G14-0 failed on T5Gemma hour; no decoding, no readout). Per backbone and domain (month, hour): the
rank of the Table-1 base operator (lib11.base_fit: the v4 GB rank; T5Gemma hour 32), and the RRR-16 refit G14-0 used (lib12.rrr16_refit,
rank 16) against the rank-16 fit stored in the same Table-1 fit file (relative Frobenius differences of Delta = left right and of the
bias; lib12.fit_diff where available). Output: results/g14_0_diag.json."""
from lib14 import *


def rel(a, b): return float((a - b).norm() / b.norm().clamp_min(1e-30))


def main():
    require_slurm(); out = {}
    for bb in ('bart', 't5'):
        for d in ('month', 'hour'):
            f, r = base_fit(bb, d); new, info = rrr16_refit(bb, d); o = dict(table1_base_rank=r, refit_rank=16)
            for op in ('plus', 'minus'):
                old = f[op, 16]
                o[op] = dict(delta_rel_vs_file_rank16=rel(delta_of(new[op]), delta_of(old)), bias_rel_vs_file_rank16=rel(new[op]['bias'].double(), old['bias'].double()))
                if r != 16: o[op]['delta_rel_rank16_vs_rank_used'] = rel(delta_of(old), delta_of(f[op, r]))
            out[f'{bb}/{d}'] = o; print(bb, d, json.dumps(o), flush=True)
    dump(ROOT / 'results/g14_0_diag.json', out)


if __name__ == '__main__':
    main()
