"""v10 HP (GPU job for the editors; latent only, no decoding; descriptive; PLAN v10 section 3, HP; audit item 7). --backbone bart|t5.
Along one-way plus chains (2N steps from the world start, confirm7, template 0 weekday and month), per world, step t and harmonic plane k:
d_k(t) = ||P_k (h_t - c_w(gold_t))|| / a_k on the slot (P_k: the train planes of lib10.planes; a_k: the train amplitude of plane k,
lib10.amplitudes; c_w: the world's clean slot code). Reported per (backbone, domain, object): median and 90% quantile over worlds (seeds
pooled) for every t and k. Objects: RRR-16 (base), FF-(N-1) where the rank grid has it, C3-U4 (v9 S, seeds 45-49, admitted),
LoReFT-C3U4 (v9 B2, admitted), every admitted v10 TF editor (the paper uses the ones that compose), and C1 (v9 S) as the reference.
Output: results/hp_<bb>.json."""
import time
from cells10 import *


@torch.no_grad()
def devs(bb, d, ops, split='confirm7'):
    ws = worlds5(d, split); C = {s: cache5(bb, d, split, s) for s in S.states(d)}; state = [w['start_state'] for w in ws]; N = len(S.states(d))
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV)
    P = [(k, B.double().to(DEV)) for k, B in planes(bb, d)]; amp = amplitudes(bb, d); out = []
    for _ in range(2 * N):
        prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, 'plus') for s in state]; h = apply_op(ops['plus'], h, m, prev)
        e = h[ar, pos].double() - Cw[ar, torch.tensor(state, device=DEV)]
        out.append({k: ((e @ B).norm(dim=-1) / amp[k]['a']).tolist() for k, B in P})
    return out                                                              # [t][k] -> per-world list


def v9_admitted(bb, part):
    f = V9DIR / f'results/train9_{bb}_{part}.json'
    return {k: V9DIR / v['path'] for k, v in (read(f).items() if f.exists() else []) if not k.startswith('_') and isinstance(v, dict) and v.get('admitted')}


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = SimpleNamespace(d=cache5(bb, 'month', 'dev', 0)['h'].shape[-1]); res = {}
    s9 = v9_admitted(bb, 'S'); b2 = v9_admitted(bb, 'B2'); tf = trained(bb, 'TF', True)
    for d in ('weekday', 'month'):
        N = len(S.states(d)); objs = {'RRR16': [base_ops(bb, d)]}
        try: objs[f'FF{N - 1}'] = [grid_ops(bb, d, 'FF', N - 1)]
        except (KeyError, FileNotFoundError): pass
        for name, src, v in (('C3U4', s9, 'C3U4'), ('C1', s9, 'C1'), ('LoReFTC3U4', b2, 'LoReFTC3U4')):
            ps = [p for k, p in src.items() if k.split('/')[0] == v and k.split('/')[1] == d]
            if ps: objs[name] = [ed_ops(eng, p) for p in ps]
        for key, st in tf.items():
            v, dd, s = key.split('/')
            if dd == d: objs.setdefault(v, []).append(ed_ops(eng, ROOT / st['path']))
        for name, opss in objs.items():
            runs = [devs(bb, d, ops) for ops in opss]; T = len(runs[0]); ks = list(runs[0][0])
            res[f'{d}/{name}'] = dict(n_editors=len(runs), median={str(k): [float(np.median(sum((r[t][k] for r in runs), []))) for t in range(T)] for k in ks},
                                      q90={str(k): [float(np.quantile(sum((r[t][k] for r in runs), []), .9)) for t in range(T)] for k in ks})
            print('hp', bb, d, name, len(runs), flush=True)
    res['seconds'] = time.time() - t0; dump(ROOT / f'results/hp_{bb}.json', res)


if __name__ == '__main__':
    from types import SimpleNamespace
    main()
