"""v12 WS latent screen (GPU; after the lock; post hoc, descriptive; LEAD_ROUND10 B37; DEVIATIONS 25). --run.
For every WS editor (30 with alpha = 1; 6 with alpha = 0.5, descriptive) and the untrained RRR-16 refit (reference), on confirm5 (month
template 0, 160 worlds): the one-way plus, one-way minus and alternating chains of 2N = 24 steps simulated in latent space from each
world's start (lib11.simulate_chain: the chain dynamics without decoding), read at every step with the backbone's locked month vote
readout (lib11.vote_model, lam 'full'; the readout of the MP screen); predicted R_2N = share of worlds whose readout equals the gold state
at every step 1..2N (as MP). The decoded R_2N per path comes from results/ws_<bb>.json (the locked WS chains).
Summary (derived in paper/scripts/derived_v12.py): among the alpha = 1 (editor, path) pairs of the one-way plus and minus paths on both
backbones, the number with decoded R_2N < 0.90 and, of these, the number with predicted R_2N >= 0.90. Output: results/ws_screen.json."""
import time
import types
from lib12 import *

PATHS12 = lambda N: {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}
SPLIT = 'confirm5'


def pred_R(bb, d, ops, ol, model):
    sim = simulate_chain(bb, d, ops, ol, model, split=SPLIT); A, G = sim['argmax']['full'], sim['states']
    return float(np.mean([all(a == g for a, g in zip(x, y)) for x, y in zip(A, G)])), len(A)


@torch.no_grad()
def main():
    require_slurm(); assert '--run' in sys.argv and lock_ok(), 'post-lock descriptive analysis'
    t0 = time.time(); d = WS_D; N = len(S.states(d)); out = dict(split=SPLIT, readout='locked month vote readout, lam full (lib11.vote_model)', post_hoc=True, backbones={})
    for bb in ('bart', 't5'):
        dim = int(cache5(bb, d, SPLIT, 0)['h'].shape[-1]); eng = types.SimpleNamespace(d=dim); model = vote_model(bb, d)
        dec = read(ROOT / f'results/ws_{bb}.json'); tr = read(ROOT / f'results/ws_train_{bb}.json'); fits, _ = rrr16_refit(bb); B = out['backbones'][bb] = {}
        cells = [('RRR16ref', None, {op: RRRop(fits[op]) for op in ('plus', 'minus')})]
        for key, r in tr.items():
            if '/' not in key: continue
            obj, s = key.split('/')[:2]; method = f"{obj}_{s}" + ('' if r['alpha'] == 1.0 else f"_a{r['alpha']:g}")
            ed = load_editor9(eng, ROOT / r['path']); cells.append((method, r['alpha'], {op: ed[op] for op in ('plus', 'minus')}))
        for method, alpha, ops in cells:
            dc = dec['rrr16']['chains'] if method == 'RRR16ref' else dec['editors'][method]['chains']; c = dict(alpha=alpha, paths={})
            for path, ol in PATHS12(N).items():
                p, n = pred_R(bb, d, ops, ol, model); c['paths'][path] = dict(R2N_predicted=p, R2N_decoded=dc[path]['R2N'], worlds=n)
            B[method] = c; print('ws screen', bb, method, {k: (round(v['R2N_decoded'], 3), round(v['R2N_predicted'], 3)) for k, v in c['paths'].items()}, flush=True)
    pairs = [(bb, m, p, v) for bb, B in out['backbones'].items() for m, c in B.items() if c['alpha'] == 1.0 for p, v in c['paths'].items() if p in ('plus', 'minus')]
    fail = [x for x in pairs if x[3]['R2N_decoded'] < .90]
    out['summary'] = dict(pairs_alpha1_oneway=len(pairs), decoded_fail=len(fail), fail_predicted_ok=sum(1 for x in fail if x[3]['R2N_predicted'] >= .90),
                          decoded_ok=len(pairs) - len(fail), ok_predicted_ok=sum(1 for x in pairs if x[3]['R2N_decoded'] >= .90 and x[3]['R2N_predicted'] >= .90))
    out['seconds'] = time.time() - t0; dump(ROOT / 'results/ws_screen.json', out); print('ws screen summary', out['summary'], flush=True)


if __name__ == '__main__':
    main()
