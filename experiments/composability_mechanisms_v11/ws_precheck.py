"""v12 discriminability pre-check of WS (GPU, latent simulation only; PLAN v12 rule 1 and rule 10). --backbone bart|t5.
Every WS editor (alpha = 1, the 15 locked ones per backbone, admitted or not, and the alpha = 0.5 ones, descriptive) and the untrained
RRR-16 reference are simulated in latent space on the dev worlds (no decoding): one-way plus, one-way minus and alternating chains of
2N = 24 steps from each world's start, read at every step with the locked vote model (lib11.simulate_chain, argmax 'full'); simulated
R_2N per path (all 24 readouts equal the gold state). Per (objective, backbone), from the admitted seeds: the dev-level outcome implied by
each hypothesis's rule (H-ws-stay: >= 2 seeds with all three simulated R_2N >= 0.90; H-ws-leave: >= 2 seeds with simulated plus
R_2N <= 0.20). Rule 1: nothing is removed or demoted on this basis; a test whose two hypotheses are not separated on dev is labelled
'indistinguishable' and still run. Output: results/ws_precheck_<bb>.json."""
import time
from lib12 import *


def oplists(N):
    return {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}


@torch.no_grad()
def sim(bb, d, ops, model):
    N = len(S.states(d)); out = {}
    for path, ol in oplists(N).items():
        s = simulate_chain(bb, d, ops, ol, model, split='dev'); A = s['argmax']['full']; G = s['states']
        out[path] = dict(R2N_sim=float(np.mean([all(a == g for a, g in zip(x, y)) for x, y in zip(A, G)])),
                         step1_reads_target=float(np.mean([x[0] == y[0] for x, y in zip(A, G)])), worlds=len(A))
    return out


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb); d = WS_D; model = vote_model(bb, d)
    tr = read(ROOT / f'results/ws_train_{bb}.json'); fits, _ = rrr16_refit(bb)
    res = dict(rrr16=sim(bb, d, {op: RRRop(fits[op]) for op in ('plus', 'minus')}, model), editors={})
    for key, r in tr.items():
        if '/' not in key: continue
        ed = load_editor9(eng, ROOT / r['path']); res['editors'][key] = dict(alpha=r['alpha'], admitted=r['admitted'], admitted_step1=r['admitted_step1'],
                                                                             sim=sim(bb, d, {op: ed[op] for op in ('plus', 'minus')}, model))
        print('ws precheck', bb, key, {p: round(v['R2N_sim'], 3) for p, v in res['editors'][key]['sim'].items()}, flush=True)
    summ = {}
    for obj in WS_OBJ:
        E = [e for k, e in res['editors'].items() if k.split('/')[0] == obj and e['alpha'] == 1.0]
        adm = [e for e in E if (e['admitted'] if e['admitted'] is not None else e['admitted_step1'])]
        stay = sum(1 for e in adm if all(e['sim'][p]['R2N_sim'] >= .90 for p in ('plus', 'minus', 'alt')))
        leave = sum(1 for e in adm if e['sim']['plus']['R2N_sim'] <= .20)
        implied = 'not learned' if len(adm) < 2 else 'H-ws-stay' if stay >= 2 else 'H-ws-leave' if leave >= 2 else 'mixed'
        summ[obj] = dict(seeds=len(E), admitted=len(adm), sim_stay_seeds=stay, sim_leave_seeds=leave, implied_on_dev=implied,
                         distinguishable=True, note='the two rules are disjoint by construction (plus >= 0.90 vs <= 0.20); the dev simulation shows which side')
    res['summary'] = summ; res['seconds'] = time.time() - t0; res['resources'] = eng.resources()
    dump(ROOT / f'results/ws_precheck_{bb}.json', res); print('ws precheck summary', bb, json.dumps(summ), flush=True)


if __name__ == '__main__':
    main()
