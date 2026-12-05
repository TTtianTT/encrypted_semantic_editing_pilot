"""v11 PC probes (CPU; before the lock; PLAN v11 PC). For each PC combination (BART weekday, BART month, T5Gemma 2B-2B month):
P_fit = the v9 A.5 / v10 PB probe recipe on the clean train slot codes (frozen; used only in the PC loss); P_eval = the same recipe on the
clean dev slot codes (used only to read edited slots at evaluation). The splits share no world. Reported: chosen C, 5-fold CV accuracy,
accuracy on the other split, and the agreement of the two probes on clean dev and train slot codes.
Output: local/pc_probe_<bb>_<d>_{fit,eval}.pt, results/pc_probes.json."""
import time
from lib11 import *


def main():
    require_slurm(); t0 = time.time(); out = {}
    for bb, d in PC_DOMAINS:
        Pf = probe_params(bb, d, 'train', 'dev'); Pe = probe_params(bb, d, 'dev', 'train'); save(probe_file(bb, d, 'fit'), Pf); save(probe_file(bb, d, 'eval'), Pe)
        hf, he = ProbeHead(probe_file(bb, d, 'fit')), ProbeHead(probe_file(bb, d, 'eval')); agree = {}
        for sp in ('train', 'dev'):
            X = slot_matrix(bb, d, sp).float().reshape(-1, Pf['mu'].shape[0]).to(DEV); agree[sp] = float((hf.argmax(X) == he.argmax(X)).float().mean())
        out[f'{bb}/{d}'] = {k: {kk: v for kk, v in P.items() if kk not in ('mu', 'sd', 'W', 'b')} for k, P in (('P_fit', Pf), ('P_eval', Pe))} | dict(agreement=agree)
        print('pc_probes', bb, d, json.dumps(out[f'{bb}/{d}']), flush=True)
    dump(ROOT / 'results/pc_probes.json', dict(probes=out, seconds=time.time() - t0))


if __name__ == '__main__':
    main()
