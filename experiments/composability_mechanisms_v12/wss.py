"""v13 WSS: the latent screen of the warm-started editors, locked (GPU; after the lock; PLAN v13 WSS). --run | --smoke.
For every v13 warm-started editor admitted on dev (WSC, WSP, WSD; seeds 59-61), on confirm5 of its domain: the one-way plus, one-way minus
and alternating chains of 2N steps simulated in latent space from each world's start (lib11.simulate_chain: the chain dynamics without
decoding), read at every step with the locked vote readout of the (backbone, domain) (lib11.vote_model, lam 'full'); predicted R_2N =
share of worlds whose readout equals the gold state at every step 1..2N (as v12 B37). Decoded R_2N from results/ws13_<bb>.json.
Locked test, over the one-way (editor, path) pairs of both backbones whose decoded R_2N < 0.90:
  H-wss-catch: >= 80% have a prediction < 0.90; H-wss-miss: >= half have a prediction >= 0.90; otherwise mixed;
  fewer than 4 such pairs: not evaluable. Alternating chains: descriptive.
Descriptive: among the composing one-way pairs (decoded >= 0.90), the share predicted >= 0.90.
--smoke (rule 10): one editor of one backbone, latent simulation on the dev worlds only, 3 steps of each path (no confirmation latent).
Output: results/wss.json."""
import time
import types
from lib13 import *

PATHS = lambda N: {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}


def pred_R(bb, d, ops, ol, model, split):
    sim = simulate_chain(bb, d, ops, ol, model, split=split); A, G = sim['argmax']['full'], sim['states']
    return float(np.mean([all(a == g for a, g in zip(x, y)) for x, y in zip(A, G)])), len(A)


def verdict(pairs):
    fail = [p for p in pairs if p['R2N_decoded'] < .90]
    if len(fail) < 4: return dict(verdict='not evaluable', failing=len(fail))
    lo = sum(1 for p in fail if p['R2N_predicted'] < .90); hi = len(fail) - lo
    v = 'H-wss-catch' if lo >= .8 * len(fail) else 'H-wss-miss' if hi >= .5 * len(fail) else 'mixed'
    ok = [p for p in pairs if p['R2N_decoded'] >= .90]
    return dict(verdict=v, failing=len(fail), failing_predicted_fail=lo, failing_predicted_ok=hi, composing=len(ok),
                composing_predicted_ok=sum(1 for p in ok if p['R2N_predicted'] >= .90))


@torch.no_grad()
def main():
    require_slurm(); smoke = '--smoke' in sys.argv
    if not smoke: assert '--run' in sys.argv and lock_ok(), 'WSS predictions only after the lock'
    t0 = time.time(); out = dict(split='dev (smoke)' if smoke else WS13_SPLIT, readout='locked vote readout, lam full (lib11.vote_model)', backbones={})
    for bb in ('bart', 't5'):
        recs = {f"{r['objective']}_{r['domain']}_s{r['seed']}": r for r in (read(f) for f in sorted((ROOT / 'results/ws13_train').glob(f'{bb}_*.json')))}
        dec = None if smoke else read(ROOT / f'results/ws13_{bb}.json')['editors']; B = out['backbones'][bb] = {}
        for method, r in recs.items():
            if not r['admitted']: continue
            d = r['domain']; N = len(S.states(d)); split = 'dev' if smoke else WS13_SPLIT
            dim = int(cache5(bb, d, split, 0)['h'].shape[-1]); ed = load_editor9(types.SimpleNamespace(d=dim), ROOT / r['path']); ops = {op: ed[op] for op in ('plus', 'minus')}
            model = vote_model(bb, d); c = dict(domain=d, unit=r['unit'], objective=r['objective'], paths={})
            for path, ol in PATHS(N).items():
                p, n = pred_R(bb, d, ops, ol[:3] if smoke else ol, model, split)
                c['paths'][path] = dict(R2N_predicted=p, R2N_decoded=None if smoke else dec[method]['chains'][path]['R2N'], worlds=n)
            B[method] = c; print('wss', bb, method, {k: (v['R2N_decoded'], round(v['R2N_predicted'], 3)) for k, v in c['paths'].items()}, flush=True)
            if smoke: break
        if smoke: break
    if not smoke:
        pairs = [dict(backbone=bb, editor=m, path=p, **v) for bb, B in out['backbones'].items() for m, c in B.items() for p, v in c['paths'].items() if p in ('plus', 'minus')]
        out['test'] = verdict(pairs); out['pairs'] = pairs
    out['seconds'] = time.time() - t0; dump(ROOT / ('local/smoke/wss_smoke.json' if smoke else 'results/wss.json'), out); print('wss', out.get('test'), flush=True)


if __name__ == '__main__':
    main()
