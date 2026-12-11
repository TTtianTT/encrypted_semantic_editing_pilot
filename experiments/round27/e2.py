"""E2 (paper/LEAD_ROUND27.md section 5, B96): C1-P and C1-R on {BART-base, T5Gemma 2B} x {weekday, month}, seeds 81-83.
--part smoke --backbone bb   (before the lock) one C1-P editor with 20 updates on month: training runs, the projection holds, the step-1
                             write measures and three steps of each path on the first 8 dev worlds run; local/smoke only.
--part train --backbone bb   (before the lock) subspaces (S: lib16.subspace_S; R: lib27.rand_Q), their principal angles, the check that S
                             equals v16's S, and every editor (lib27.train_admit27). results/e2_subspaces_<bb>.json, results/train27/.
--part run --backbone bb     (after the lock: protocol_E2.json) for every editor of the backbone, on confirm5 (160 worlds): one-way plus,
                             one-way minus and alternating chains of 2N steps, greedy decode every step (ws13_chains.run_chain12); R_1, R_2,
                             R_2N, D (ws13_chains.cell_summary: D = mean over the plus and minus paths of the step-1 share whose locked vote
                             readout differs from the decoded state); write shares (ws13_chains.wl_shares); step-1 write measures
                             (lib27.step1_writes). results/e2_<bb>.json.
--part analyze (CPU)         per editor the seed class and per cell the verdict (lib27.seed_class / cell_verdict), against the locked
                             expectations. results/e2_verdicts.json."""
from lib27 import *
import ws13_chains as WC

PATHS = lambda N: {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}
LOCK = ROOT / 'protocol_E2.json'


def locked():
    return LOCK.exists() and read(LOCK).get('locked') is True


def part_train(eng, bb, doms=('weekday', 'month')):
    info = {}
    for d in ('weekday', 'month'):
        Qs = get_Q('C1-P', bb, d); Qr = get_Q('C1-R', bb, d); c = load(s_file(bb, d))
        v16 = REPO / f'experiments/composability_mechanisms_v15/local/ssp_S_{bb}_{d}.pt'; Q16 = load(v16)['Q'] if v16.exists() else None
        same = None if Q16 is None else float((Qs @ Qs.T - Q16 @ Q16.T).abs().max())
        info[d] = dict(S=c['info'] | dict(sha256=sha(s_file(bb, d)), max_abs_projector_diff_vs_v16=same), R=dict(seed=RAND_SEED[bb, d], sha256=sha(r_file(bb, d))),
                       principal_angles_deg_R_vs_S=principal_angles(Qr, Qs), N=len(S.states(d)))
        print('E2 subspaces', bb, d, 'v16 diff', same, 'angles', [round(x, 1) for x in info[d]['principal_angles_deg_R_vs_S']], flush=True)
    dump(ROOT / f'results/e2_subspaces_{bb}.json', dict(backbone=bb, domains=info))
    for d in doms:                                             # --domains: one job per domain (both use the subspace part above; idempotent)
        for kind in E2_KINDS:
            for s in E2_SEEDS: train_admit27(eng, kind, bb, d, s)


def part_smoke(eng, bb):
    import lib11 as L11
    d = 'month'; Q = get_Q('C1-P', bb, d); t0 = time.time()
    with proj_c1(Q): ed, hist = lib15.train_c1(eng, bb, d, 81, 'C1-slot', updates=20)
    w = step1_writes(bb, d, ed, 'dev'); off = off_Q(ed, bb, d, Q)
    L11.SHARDS = ROOT / 'local/smoke/shards'; L11.SHARDS.mkdir(parents=True, exist_ok=True); N = len(S.states(d)); ops = ops27(ed, bb, d, 'dev')
    for p, ol in PATHS(N).items(): WC.run_chain12(eng, bb, d, 'SMOKE27', ops, p, ol[:3], 'dev', limit=8)
    recs = {p: [x for f in files('chain', bb, d, 'natural', 'SMOKE27', p, 8) for x in rows(f)] for p in PATHS(N)}
    out = dict(train_terms=terms(hist, 5), outside=off, writes=w, paths={p: dict(records=len(v), R3=float(np.mean([x['trajectory_success'] for x in v if x['step'] == 3]))) for p, v in recs.items()},
               seconds=time.time() - t0)
    dump(ROOT / f'local/smoke/e2_smoke_{bb}.json', out); print('E2 smoke', bb, json.dumps(out)[:1500], flush=True)


def part_run(eng, bb):
    assert locked(), 'E2: confirmation chains only after the lock (protocol_E2.json)'
    lk = read(LOCK); WC.lock_ok = locked                       # run_chain12 asserts the lock for confirmation splits: this unit's lock file
    of = ROOT / f'results/e2_{bb}.json'; out = read(of) if of.exists() else dict(split=SPLIT27, editors={})
    for f in sorted(TRAIN27.glob(f'*_{bb}_*.json')):
        r = read(f)
        if r['name'] in out['editors']: continue
        assert lk['editors'][r['name']]['sha256'] == sha(ROOT / r['path']), r['name']
        d = r['domain']; n = len(worlds5(d, SPLIT27)); N = len(S.states(d)); t1 = time.time()
        ed = load27(r['kind'], bb, d, ROOT / r['path'], eng.d); ops = ops27(ed, bb, d, SPLIT27)
        for p, ol in PATHS(N).items(): WC.run_chain12(eng, bb, d, r['name'], ops, p, ol, SPLIT27)
        ch = WC.cell_summary(bb, d, r['name'], n)
        c = dict(kind=r['kind'], domain=d, seed=r['seed'], updates=r['updates'], admitted=r['admitted'], chains=ch, wl=WC.wl_shares(bb, d, ops, SPLIT27),
                 step1_writes=step1_writes(bb, d, ed), seconds=time.time() - t1)
        out['editors'][r['name']] = c; dump(of, out)
        print('E2 run', r['name'], {p: (round(ch[p]['R1'], 3), round(ch[p]['R2N'], 3)) for p in PATHS(N)}, 'D', ch['D'], round(c['seconds']), flush=True)
    out['resources'] = eng.resources() if hasattr(eng, 'resources') else None; dump(of, out)


def part_analyze():
    assert locked(); lk = read(LOCK); out = dict(cells={}, editors={}, against_expectation=[])
    for bb in ('bart', 't5'):
        E = read(ROOT / f'results/e2_{bb}.json')['editors']
        for d in ('weekday', 'month'):
            for kind in E2_KINDS:
                names = [name27(kind, bb, d, s) for s in E2_SEEDS]; cl = {}
                for nm in names:
                    ch = E[nm]['chains']; cl[nm] = seed_class(ch)
                    out['editors'][nm] = dict(cls=cl[nm], admitted=E[nm]['admitted'], R1=dict(plus=ch['plus']['R1'], minus=ch['minus']['R1']), R2=dict(plus=ch['plus']['R2'], minus=ch['minus']['R2']),
                                              R2N=dict(plus=ch['plus']['R2N'], minus=ch['minus']['R2N'], alt=ch['alt']['R2N']), D=ch['D'])
                v = cell_verdict(list(cl.values())); key = f'{kind}/{bb}/{d}'; exp = lk['expectations'][kind]
                ok = None if exp is None else (v != 'H-P-state')
                out['cells'][key] = dict(verdict=v, seeds=cl, expectation=exp, as_expected=ok)
                if ok is False: out['against_expectation'].append(key)
    dump(ROOT / 'results/e2_verdicts.json', out); print('E2 verdicts', json.dumps({k: v['verdict'] for k, v in out['cells'].items()}), 'against', out['against_expectation'], flush=True)


def main():
    require_slurm(); part = sys.argv[sys.argv.index('--part') + 1]
    if part == 'analyze': return part_analyze()
    bb = sys.argv[sys.argv.index('--backbone') + 1]; eng = engine5(bb)
    if part == 'train' and '--domains' in sys.argv: return part_train(eng, bb, tuple(sys.argv[sys.argv.index('--domains') + 1].split('+')))
    {'smoke': part_smoke, 'train': part_train, 'run': part_run}[part](eng, bb)


if __name__ == '__main__':
    main()
