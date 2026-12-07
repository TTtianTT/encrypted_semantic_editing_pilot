"""v13 discriminability pre-check (GPU, latent simulation only; PLAN v13 section 3 step 1, rule 10). --backbone bart|t5 | --lc.
--backbone: every v13 warm-started editor (WSC, WSP, WSD; seeds 59-61; admitted or not) and the untrained RRR-16 refit of each domain are
  simulated in latent space on the dev worlds (no decoding): one-way plus, one-way minus and alternating chains of 2N steps from each
  world's start, read at every step with the locked vote model (lib11.simulate_chain, argmax 'full'); simulated R_2N per path. Per
  (objective, domain): the dev-level outcome implied by the WS rule over the admitted seeds (H-ws-stay: >= 2 seeds with all three
  simulated R_2N >= 0.90; H-ws-leave: >= 2 seeds with simulated plus R_2N <= 0.20). WSS: the simulated R_2N is the WSS prediction itself;
  the decoded outcome is not available before the lock, so the pre-check reports only how many one-way pairs the simulation puts below
  0.90 (an upper bound on what the screen can flag) and above. Nothing is removed or demoted on this basis (rule 1).
--lc (CPU, no forward pass): the margin of the LC population's stored R_2N (units in [0.90, 0.95), [0.95, 1), = 1), and, for H-2N-holds
  and H-2N-fails, how many units must stay >= 0.90 at 4N (>= 90% and < 70% of the units). Nothing past 2N is simulated or decoded.
Output: results/ws13_precheck_<bb>.json, results/lc_precheck.json."""
import time
from lib13 import *

PATHS = lambda N: {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}


@torch.no_grad()
def sim(bb, d, ops, model):
    N = len(S.states(d)); out = {}
    for path, ol in PATHS(N).items():
        s = simulate_chain(bb, d, ops, ol, model, split='dev'); A = s['argmax']['full']; G = s['states']
        out[path] = dict(R2N_sim=float(np.mean([all(a == g for a, g in zip(x, y)) for x, y in zip(A, G)])),
                         step1_reads_target=float(np.mean([x[0] == y[0] for x, y in zip(A, G)])), worlds=len(A))
    return out


def lc():
    P = read(ROOT / 'results/lc_population.json'); U = [u for u in P['units'] if u['include']]; n = len(U); r = [u['stored_R2N'] for u in U]
    by = lambda f: dict(Counter(f(u) for u in U if u['stored_R2N'] < .95))
    out = dict(units=n, stored_R2N_in_090_095=sum(1 for x in r if x < .95), in_095_1=sum(1 for x in r if .95 <= x < 1), equal_1=sum(1 for x in r if x == 1.0),
               min_stored=min(r), margin_units_by_family=by(lambda u: u['family']), margin_units_by_domain=by(lambda u: u['domain']),
               holds_needs=int(np.ceil(.9 * n)), fails_if_fewer_than=int(np.ceil(.7 * n)),
               note='descriptive; R_4N <= R_2N for every unit, so H-2N-holds needs at most %d units to drop below 0.90 at 4N, H-2N-fails at least %d' %
                    (n - int(np.ceil(.9 * n)), n - int(np.ceil(.7 * n)) + 1))
    dump(ROOT / 'results/lc_precheck.json', out); print('lc precheck', json.dumps(out), flush=True)


def main():
    require_slurm()
    if '--lc' in sys.argv: return lc()
    bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb); res = dict(rrr16={}, editors={})
    for d in ('month', 'weekday'):
        fits, _ = rrr16_refit(bb, d); res['rrr16'][d] = sim(bb, d, {op: RRRop(fits[op]) for op in ('plus', 'minus')}, vote_model(bb, d))
    for f in sorted((ROOT / 'results/ws13_train').glob(f'{bb}_*.json')):
        r = read(f); d = r['domain']; ed = load_editor9(eng, ROOT / r['path'])
        k = f"{r['objective']}_{d}_s{r['seed']}"; res['editors'][k] = dict(objective=r['objective'], domain=d, seed=r['seed'], admitted=r['admitted'],
                                                                            sim=sim(bb, d, {op: ed[op] for op in ('plus', 'minus')}, vote_model(bb, d)))
        print('ws13 precheck', bb, k, {p: round(v['R2N_sim'], 3) for p, v in res['editors'][k]['sim'].items()}, flush=True)
    summ = {}
    for u, obj, d in WS13:
        E = [e for e in res['editors'].values() if e['objective'] == obj and e['domain'] == d]; adm = [e for e in E if e['admitted']]
        stay = sum(1 for e in adm if all(e['sim'][p]['R2N_sim'] >= .90 for p in ('plus', 'minus', 'alt'))); leave = sum(1 for e in adm if e['sim']['plus']['R2N_sim'] <= .20)
        summ[f'{obj}/{d}'] = dict(unit=u, seeds=len(E), admitted=len(adm), sim_stay_seeds=stay, sim_leave_seeds=leave,
                                  implied_on_dev='not learned' if len(adm) < 2 else 'H-ws-stay' if stay >= 2 else 'H-ws-leave' if leave >= 2 else 'mixed')
    pairs = [e['sim'][p]['R2N_sim'] for e in res['editors'].values() if e['admitted'] for p in ('plus', 'minus')]
    res['summary'] = summ; res['wss_dev'] = dict(one_way_pairs=len(pairs), sim_below_090=sum(1 for x in pairs if x < .90), sim_at_least_090=sum(1 for x in pairs if x >= .90))
    res['seconds'] = time.time() - t0; res['resources'] = eng.resources(); dump(ROOT / f'results/ws13_precheck_{bb}.json', res)
    print('ws13 precheck summary', bb, json.dumps(summ), json.dumps(res['wss_dev']), flush=True)


if __name__ == '__main__':
    main()
