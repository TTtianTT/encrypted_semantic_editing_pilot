"""v10 HP addition after the lock (lead decision 2026-12-04, INTEGRATION_v10 section 8; DEVIATIONS 16; descriptive, GPU job for the editors,
latent only, no decoding). --backbone bart|t5.
Same chains as hp.py (one-way plus chains of 2N steps from the world start, confirm7, template 0, weekday and month), per world, step t and
harmonic plane k:
- d_k(t) = ||P_k (h_t - c_w(gold_t))|| / a_k        (as hp.py; distance to the gold code);
- s_k(t) = ||P_k (h_t - c_w(x0))|| / a_k            (new; distance to the code of the source state x0 = the world's start state);
- chord reference: 2 |sin(pi k t / N)|, the normalised chord between the source code and the gold code on a unit-radius plane, i.e. s_k(t)
  of a slot that stays at the source state.
Objects: C1 (v9 S, admitted), every admitted v10 TF editor (TFcyc, TFcycU, TFinv) and CV-best (v10, seeds 50-52; no admission, all used).
CV-best is new to HP: both d_k and s_k. Reported per (domain, object): median and 90% quantile over worlds (seeds pooled) for every t, k.
Output: results/hp_src_<bb>.json."""
import math
import time
from types import SimpleNamespace
from cells10 import *


@torch.no_grad()
def devs(bb, d, ops, split='confirm7'):
    ws = worlds5(d, split); C = {s: cache5(bb, d, split, s) for s in S.states(d)}; state = [w['start_state'] for w in ws]
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV)
    src = Cw[ar, torch.tensor(state, device=DEV)]; N = len(S.states(d))
    P = [(k, B.double().to(DEV)) for k, B in planes(bb, d)]; amp = amplitudes(bb, d); dd = []; ss = []
    for _ in range(2 * N):
        prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, 'plus') for s in state]; h = apply_op(ops['plus'], h, m, prev)
        x = h[ar, pos].double(); e = x - Cw[ar, torch.tensor(state, device=DEV)]; f = x - src
        dd.append({k: ((e @ B).norm(dim=-1) / amp[k]['a']).tolist() for k, B in P})
        ss.append({k: ((f @ B).norm(dim=-1) / amp[k]['a']).tolist() for k, B in P})
    return dd, ss


def v9_admitted(bb, part):
    f = V9DIR / f'results/train9_{bb}_{part}.json'
    return {k: V9DIR / v['path'] for k, v in (read(f).items() if f.exists() else []) if not k.startswith('_') and isinstance(v, dict) and v.get('admitted')}


def summ(runs, T, ks, q):
    return {str(k): [float(np.quantile(sum((r[t][k] for r in runs), []), q)) for t in range(T)] for k in ks}


def main():
    require_slurm(); assert lock_ok(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time()
    eng = SimpleNamespace(d=cache5(bb, 'month', 'dev', 0)['h'].shape[-1]); res = {}
    s9 = v9_admitted(bb, 'S'); tf = trained(bb, 'TF', True); cvb = trained(bb, 'CVbest', False)
    for d in ('weekday', 'month'):
        N = len(S.states(d)); objs = {}
        ps = [p for k, p in s9.items() if k.split('/')[0] == 'C1' and k.split('/')[1] == d]
        if ps: objs['C1'] = [ed_ops(eng, p) for p in ps]
        for src in (tf, cvb):
            for key, st in src.items():
                v, dd, s = key.split('/')
                if dd == d: objs.setdefault(v, []).append(ed_ops(eng, ROOT / st['path']))
        ks = [k for k, _ in planes(bb, d)]
        chord = {str(k): [2 * abs(math.sin(math.pi * k * t / N)) for t in range(1, 2 * N + 1)] for k in ks}
        for name, opss in objs.items():
            runs = [devs(bb, d, ops) for ops in opss]; D = [r[0] for r in runs]; Sr = [r[1] for r in runs]; T = 2 * N
            res[f'{d}/{name}'] = dict(n_editors=len(runs), N=N, t=list(range(1, T + 1)), d_median=summ(D, T, ks, .5), d_q90=summ(D, T, ks, .9),
                                      s_median=summ(Sr, T, ks, .5), s_q90=summ(Sr, T, ks, .9), chord=chord)
            print('hp_src', bb, d, name, len(runs), flush=True)
    res['seconds'] = time.time() - t0; dump(ROOT / f'results/hp_src_{bb}.json', res)


if __name__ == '__main__':
    main()
