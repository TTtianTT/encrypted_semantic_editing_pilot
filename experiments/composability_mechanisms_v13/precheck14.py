"""v14 discriminability pre-check (GPU, latent simulation only; PLAN v14 section 3 step 1, rule 10). --backbone bart|t5.
Every v14 editor trained so far (AU, WL2-ws, WL2-id; admitted or not), the untrained RRR-16 refit of month (and of hour on BART-base for
AU), and, as reference for AU, the original C3-U4 editors of the same cells (fifth round, composability_mechanisms_v4 local: BART-base
hour C3U4n s42-44, T5Gemma month C3U4n s42-43), are simulated in latent space on the dev worlds (no decoding): one-way plus, one-way minus
and alternating chains of 2N steps from each world's start, read at every step with the locked vote model (lib11.simulate_chain, argmax
'full'); simulated R_2N per path (v13 ws13_precheck.sim, verbatim). Per cell: the dev-level outcome the locked rules would give if the
simulated R_2N were the decoded one, over the admitted seeds: AU (H-au-alt: >= 2 seeds alternating >= 0.90; H-au-noalt: >= 2 seeds
alternating <= 0.50), WL2-ws (the WS rule: H-ws-stay >= 2 seeds with all three >= 0.90; H-ws-leave >= 2 seeds with plus <= 0.20).
Nothing is removed or demoted on this basis (rule 1). LC2: no simulation (stored margins only, results/lc2_population.json).
Output: results/precheck14_<bb>.json."""
import time
from lib14 import *

PATHS = lambda N: {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}
REF_C3U4 = {('bart', 'hour'): [V5DIR / f'local/n_bart_C3U4n_hour_s{s}_u1200.pt' for s in (42, 43, 44)],
            ('t5', 'month'): [V5DIR / f'local/n_t5_C3U4n_month_s{s}_u1200.pt' for s in (42, 43)]}


@torch.no_grad()
def sim(bb, d, ops, model):
    N = len(S.states(d)); out = {}
    for path, ol in PATHS(N).items():
        s = simulate_chain(bb, d, ops, ol, model, split='dev'); A = s['argmax']['full']; G = s['states']
        out[path] = dict(R2N_sim=float(np.mean([all(a == g for a, g in zip(x, y)) for x, y in zip(A, G)])),
                         step1_reads_target=float(np.mean([x[0] == y[0] for x, y in zip(A, G)])), worlds=len(A))
    return out


def verdict(unit, adm):
    if len(adm) < 2: return 'not learned'
    if unit == 'AU':
        a = sum(1 for e in adm if e['sim']['alt']['R2N_sim'] >= .90); b = sum(1 for e in adm if e['sim']['alt']['R2N_sim'] <= .50)
        return 'H-au-alt' if a >= 2 else 'H-au-noalt' if b >= 2 else 'mixed'
    if unit == 'WL2-ws':
        stay = sum(1 for e in adm if all(e['sim'][p]['R2N_sim'] >= .90 for p in ('plus', 'minus', 'alt'))); leave = sum(1 for e in adm if e['sim']['plus']['R2N_sim'] <= .20)
        return 'H-ws-stay' if stay >= 2 else 'H-ws-leave' if leave >= 2 else 'mixed'
    return 'descriptive'


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb); res = dict(rrr16={}, reference_C3U4={}, editors={})
    doms = sorted({u['domain'] for u in UNITS14.values() if u['backbone'] == bb})
    for d in doms:
        fits, _ = rrr16_refit(bb, d); res['rrr16'][d] = sim(bb, d, {op: RRRop(fits[op]) for op in ('plus', 'minus')}, vote_model(bb, d))
    for (b_, d), fs in REF_C3U4.items():
        if b_ != bb: continue
        for f in fs:
            ed = lib11.load_editor9(eng, f); res['reference_C3U4'][f.stem] = dict(domain=d, sim=sim(bb, d, {op: ed[op] for op in ('plus', 'minus')}, vote_model(bb, d)))
            print('ref', bb, f.stem, {p: round(v['R2N_sim'], 3) for p, v in res['reference_C3U4'][f.stem]['sim'].items()}, flush=True)
    for name, u in UNITS14.items():
        if u['backbone'] != bb: continue
        for s in SEEDS14:
            rf = rec_path(name, s)
            if not rf.exists(): continue
            r = read(rf); ed = lib11.load_editor9(eng, ROOT / r['path']); d = u['domain']
            res['editors'][f'{name}/s{s}'] = dict(unit=u['unit'], name=name, seed=s, admitted=r['admitted'], sim=sim(bb, d, {op: ed[op] for op in ('plus', 'minus')}, vote_model(bb, d)))
            print('precheck14', bb, name, s, {p: round(v['R2N_sim'], 3) for p, v in res['editors'][f'{name}/s{s}']['sim'].items()}, flush=True)
    summ = {}
    for name, u in UNITS14.items():
        if u['backbone'] != bb: continue
        E = [e for e in res['editors'].values() if e['name'] == name]; adm = [e for e in E if e['admitted']]
        summ[name] = dict(seeds=len(E), admitted=len(adm), implied_on_dev=verdict(u['unit'], adm),
                          alt_R2N_sim=[round(e['sim']['alt']['R2N_sim'], 4) for e in E], plus_R2N_sim=[round(e['sim']['plus']['R2N_sim'], 4) for e in E])
    res['summary'] = summ; res['seconds'] = time.time() - t0; res['resources'] = eng.resources(); dump(ROOT / f'results/precheck14_{bb}.json', res)
    print('precheck14 summary', bb, json.dumps(summ), flush=True)


if __name__ == '__main__':
    main()
