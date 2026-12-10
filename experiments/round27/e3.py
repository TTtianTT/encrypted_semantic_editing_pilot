"""E3 (paper/LEAD_ROUND27.md section 5, B98): robustness sweeps on BART-base and T5Gemma, month (template 0), seeds 87-89.
- C1-LR: Table 1's C1 (full token: lib11.train_editor group C1, the backend rank-16 editor on every non-pad token, one-step CE, plus /
  minus alternating, 600 updates, batch 8, AdamW without weight decay, clip 1) with the learning rate x {0.1, 0.3, 3, 10} of 1e-3.
- C3-U4: Table 1's C3-U4 (full token: lib11.train_unrolled with l2_weight 1, path kind uniform over plus^S / minus^S / alternating,
  S uniform in 1..4, 1200 updates, lr 1e-3) with lr x {0.3, 3} and with the updates x 3 (3600); and the default setting at two further
  seeds (87, 88; 'seeds 4 and 5').
No admission and no retrain (the sweep is defined on these settings); dev step 1 (plus, minus) is recorded.
--part train --backbone bb  (before the lock) results/train27/e3/<name>.json, local/<name>.pt
--part run --backbone bb    (after the lock: protocol_E3.json) on confirm5: C1-LR one-way plus and minus chains of 2N; C3-U4 one-way plus,
                            minus and alternating chains of 4N (R_2N at 2N, R_4N); ws13_chains.cell_summary (R_1, R_2, R_2N, D).
                            results/e3_<bb>.json
--part analyze (CPU)        locked C1-LR rule per setting; C3-U4 table per seed. results/e3_verdicts.json"""
import lib11
from lib27 import *
import ws13_chains as WC

E3_SEEDS = (87, 88, 89)
LR_X = (0.1, 0.3, 3, 10)
D3 = 'month'
LOCK = ROOT / 'protocol_E3.json'
TR3 = ROOT / 'results/train27/e3'


def locked(): return LOCK.exists() and read(LOCK).get('locked') is True


def settings():
    out = [('C1-LR', f'lr{x:g}', x, 600, s) for x in LR_X for s in E3_SEEDS]
    out += [('C3U4-sweep', f'lr{x:g}', x, 1200, s) for x in (0.3, 3) for s in E3_SEEDS]
    out += [('C3U4-sweep', 'upd3', 1, 3600, s) for s in E3_SEEDS]
    out += [('C3U4-sweep', 'default', 1, 1200, s) for s in (87, 88)]
    return out


def nm(group, tag, bb, s): return f"{'C1' if group == 'C1-LR' else 'C3U4'}-{tag}_{bb}_{D3}_s{s}"


def part_train(eng, bb):
    for group, tag, x, upd, s in settings():
        name = nm(group, tag, bb, s); rf = TR3 / f'{name}.json'
        if rf.exists(): continue
        t0 = time.time()
        if group == 'C1-LR': ed, hist, _ = lib11.train_editor(eng, bb, D3, 'natural', 'C1', s, updates=upd, lr=1e-3 * x)
        else: ed, hist, _ = lib11.train_unrolled(eng, bb, D3, s, [1, 2, 3, 4], updates=upd, l2_weight=1.0, lr=1e-3 * x)
        tsec = time.time() - t0; ops = {op: ed[op] for op in ('plus', 'minus')}
        dv = {op: dev_single(eng, bb, D3, 'natural', ops, 'dev', op_only=op)['rate'] for op in ('plus', 'minus')}
        path = ROOT / f'local/{name}.pt'; save(path, dict(editor={k: v.cpu() for k, v in ed.state_dict().items()}, seed=s, group=group, tag=tag, lr=1e-3 * x, updates=upd))
        write(f'results/train27/e3/hist/{name}.jsonl', hist)
        dump(rf, dict(name=name, group=group, tag=tag, backbone=bb, domain=D3, seed=s, lr=1e-3 * x, updates=upd, path=str(path.relative_to(ROOT)), sha256=sha(path),
                      dev_step1=dv, train_seconds=tsec, train_terms=terms(hist)))
        print('E3 train', name, 'dev', dv, round(tsec), flush=True)


def part_run(eng, bb):
    assert locked(), 'E3: confirmation chains only after the lock (protocol_E3.json)'; lk = read(LOCK); WC.lock_ok = locked
    of = ROOT / f'results/e3_{bb}.json'; out = read(of) if of.exists() else dict(split=SPLIT27, editors={})
    n = len(worlds5(D3, SPLIT27)); N = len(S.states(D3))
    for f in sorted(TR3.glob(f'*_{bb}_*.json')):
        r = read(f)
        if r['name'] in out['editors']: continue
        assert lk['editors'][r['name']]['sha256'] == sha(ROOT / r['path']); t1 = time.time()
        ed = lib11.load_editor(eng, ROOT / r['path']); ops = {op: ed[op] for op in ('plus', 'minus')}
        k = 2 if r['group'] == 'C1-LR' else 4; paths = ('plus', 'minus') if r['group'] == 'C1-LR' else ('plus', 'minus', 'alt')
        P = {'plus': ['plus'] * (k * N), 'minus': ['minus'] * (k * N), 'alt': [('plus', 'minus')[i % 2] for i in range(k * N)]}
        for p in paths: WC.run_chain12(eng, bb, D3, r['name'], ops, p, P[p], SPLIT27)
        ch = WC.cell_summary(bb, D3, r['name'], n, paths)
        if k == 4:
            for p in paths: ch[p]['R4N'] = float(np.mean([x['trajectory_success'] for fl in files('chain', bb, D3, 'natural', r['name'], p, n) for x in rows(fl) if x['step'] == 4 * N]))
        out['editors'][r['name']] = dict(group=r['group'], tag=r['tag'], seed=r['seed'], lr=r['lr'], updates=r['updates'], chains=ch, seconds=time.time() - t1); dump(of, out)
        print('E3 run', r['name'], {p: (round(ch[p]['R1'], 3), round(ch[p]['R2'], 3), round(ch[p]['R2N'], 3)) for p in paths}, 'D', ch['D'], round(time.time() - t1), flush=True)
    out['resources'] = eng.resources() if hasattr(eng, 'resources') else None; dump(of, out)


def part_analyze():
    assert locked(); out = dict(c1lr={}, c3u4={})
    for bb in ('bart', 't5'):
        E = read(ROOT / f'results/e3_{bb}.json')['editors']
        for x in LR_X:
            tag = f'lr{x:g}'; seeds = {}
            for s in E3_SEEDS:
                c = E[nm('C1-LR', tag, bb, s)]['chains']; learned = c['plus']['R1'] >= .90
                seeds[s] = dict(R1=c['plus']['R1'], R2=c['plus']['R2'], D=c['D'], learned=learned, ok=(c['D'] is not None and c['D'] >= .50 and c['plus']['R2'] <= .10) if learned else None)
            ls = [v for v in seeds.values() if v['learned']]
            out['c1lr'][f'{bb}/{tag}'] = dict(seeds=seeds, learned=len(ls), holds=(all(v['ok'] for v in ls) if ls else None))
        for name, e in E.items():
            if e['group'] != 'C3U4-sweep': continue
            c = e['chains']; out['c3u4'][name] = dict(tag=e['tag'], seed=e['seed'], plus_R2N=c['plus']['R2N'], minus_R2N=c['minus']['R2N'], alt_R2N=c['alt']['R2N'], alt_R4N=c['alt']['R4N'],
                                                     plus_R4N=c['plus']['R4N'], minus_R4N=c['minus']['R4N'], R1=c['plus']['R1'], D=c['D'])
    out['against_expectation'] = [k for k, v in out['c1lr'].items() if v['holds'] is False]
    dump(ROOT / 'results/e3_verdicts.json', out); print('E3', json.dumps({k: (v['learned'], v['holds']) for k, v in out['c1lr'].items()}), 'against', out['against_expectation'], flush=True)


def main():
    require_slurm(); part = sys.argv[sys.argv.index('--part') + 1]
    if part == 'analyze': return part_analyze()
    bb = sys.argv[sys.argv.index('--backbone') + 1]; eng = engine5(bb)
    {'train': part_train, 'run': part_run}[part](eng, bb)


if __name__ == '__main__':
    main()
