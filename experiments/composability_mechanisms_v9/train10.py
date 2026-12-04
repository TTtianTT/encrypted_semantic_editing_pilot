"""v10 editors (GPU, before the lock; train worlds only; dev only for selection and admission; PLAN v10 sections 2-4). --backbone bart|t5
--part CV|TF|ORD|CVbest. Idempotent (an editor already saved is not retrained). Seeds 50-52.
CV  (M5): bias-only editors trained with C1's one-step CE (data, optimiser, 600 updates as C1): CVc1 (b at every non-pad token, C1's write
    positions), CVslot (b at the slot only); control CVst (CVc1 placement, C3's one-step objective CE + normalised L2, descriptive).
    Weekday and month, template 0. No admission (the hypotheses are about R_1); dev single-step success is recorded.
TF  (M1): rank-16 editors without canonical targets (lib10.train_tf): TFcyc, TFinv (600 updates), TFcycU (1200 updates).
    beta from {0.1, 1, 10} on dev only, per (objective, backbone, domain), with seed 50: the largest beta whose seed-50 editor has dev
    single-step success >= 0.90 (no multi-step decoding for the choice; DEVIATIONS 2). If no beta qualifies, beta = 0.1 and the combination
    is reported as not learned. Seeds 51-52 are trained at the chosen beta. Admission (as v9 B4): TFcyc / TFinv dev single >= 0.90;
    TFcycU dev in-horizon R_4 (plus path) >= 0.90; otherwise one retrain with twice the updates; otherwise 'cannot learn'.
ORD: C1 (rank 16, one-step CE, 600 updates) and C3-U4 (CE + L2, lambda 1, S in 1..4, paths within the range, 1200 updates).
    Admission: C1 dev single >= 0.90; C3-U4 dev R_4 from the plus start >= 0.90; otherwise one retrain with twice the updates.
CVbest (lead decision 2026-12-04, DEVIATIONS 13): CVc1 (bias at every non-pad token, C1's one-step CE) with a configuration grid of
    learning rate {10x, 100x} C1's (1e-3) x updates {1x, 4x} C1's (600): seed 50 is trained at all four; the configuration with the largest
    min(dev single-step success on the plus path, on the minus path) is chosen (no multi-step decoding; ties: fewer updates, then the lower
    learning rate); seeds 51-52 are trained at the chosen configuration. No admission (as CV).
Output: local/n10_<bb>_<v>_<d>_s<s>_u<upd>[_b<beta>][_lr<lr>].pt, results/train10_<bb>_<part>.json, results/train_new/*.jsonl."""
import time
from lib10 import *

ONE_STEP = {'CVc1': ('bias', 'C1'), 'CVslot': ('biasslot', 'C1'), 'CVst': ('bias', 'C3'), 'TFcyc': None, 'TFinv': None, 'ORDC1': ('rank16', 'C1')}


def path10(bb, v, d, s, upd, beta=None, lr=None):
    return ROOT / ('local/' + f'n10_{bb}_{v}_{d}_s{s}_u{upd}' + ('' if beta is None else f'_b{beta:g}') + ('' if lr is None else f'_lr{lr:g}') + '.pt')


CVBEST_GRID = [(10e-3, 600), (100e-3, 600), (10e-3, 2400), (100e-3, 2400)]      # (learning rate, updates); C1: 1e-3, 600


def merge_rates(a, b):
    k, n = a['k'] + b['k'], a['n'] + b['n']; return dict(n=n, k=k, rate=k / n if n else None, ci95=wilson(k, n))


def save_ed(f, ed, hist, **meta):
    save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, **meta)); write(f'results/train_new/{f.stem}.jsonl', hist)


def ops_of(ed):
    return {op: ed[op] for op in ('plus', 'minus')}


def train_one(eng, bb, v, d, s, upd, beta=None, lr=None):
    """Train (or load) one editor; returns its record with the dev measure used for admission."""
    f = path10(bb, v, d, s, upd, beta, lr)
    if f.exists(): return load(f)['rec']
    if v in TF_OBJ:
        ed, hist, scale = train_tf(eng, bb, d, s, v, beta, upd); kind = 'rank16'
    elif v == 'ORDC3U4':
        ed, hist, scale = train_unrolled_legal(eng, bb, d, s, (1, 2, 3, 4), updates=upd, l2_weight=1.0); kind = 'rank16'
    elif v == 'CVbest':
        kind = 'bias'; ed, hist, scale = train_editor(eng, bb, d, 'natural', 'C1', s, updates=upd, l2_weight=1.0, kind=kind, lr=lr)
    else:
        kind, group = ONE_STEP[v]; kind = f'biasslot{const_slot(bb, d)}' if kind == 'biasslot' else kind
        ed, hist, scale = train_editor(eng, bb, d, 'natural', group, s, updates=upd, l2_weight=1.0, kind=kind)
    if v == 'CVbest':
        pp = {op: dev_single(eng, bb, d, 'natural', ops_of(ed), op_only=op) for op in ('plus', 'minus')}
        rec = dict(single=merge_rates(pp['plus'], pp['minus']), single_plus=pp['plus'], single_minus=pp['minus'], select_measure=min(pp['plus']['rate'], pp['minus']['rate']))
    else: rec = dict(single=dev_single(eng, bb, d, 'natural', ops_of(ed)))
    if v == 'TFcycU': rec['R4'] = dev_chain(eng, bb, d, 'natural', ops_of(ed), ['plus'] * 4)[-1]
    if v == 'ORDC3U4': rec['R4'] = dev_chain(eng, bb, d, 'natural', ops_of(ed), ['plus'] * 4, start='start_plus')[-1]
    rec['admit_measure'] = rec['R4'] if 'R4' in rec else rec['single']
    save_ed(f, ed, hist, seed=s, kind=kind, variant=v, beta=beta, lr=lr, updates=upd, l2_scale=scale, rec=rec); return rec


def admitted(eng, bb, v, d, s, upd, beta=None, admission=True, lr=None):
    t1 = time.time(); r = train_one(eng, bb, v, d, s, upd, beta, lr); out = dict(updates=upd, beta=beta, lr=lr, dev=r, admitted=r['admit_measure']['rate'] >= .90)
    if admission and not out['admitted']:
        r2 = train_one(eng, bb, v, d, s, 2 * upd, beta)
        out = dict(updates=2 * upd, beta=beta, dev=r2, first=r, admitted=r2['admit_measure']['rate'] >= .90, note=None if r2['admit_measure']['rate'] >= .90 else 'cannot learn')
    out['path'] = str(path10(bb, v, d, s, out['updates'], beta, lr).relative_to(ROOT)); out['seconds'] = time.time() - t1
    return out


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; part = sys.argv[sys.argv.index('--part') + 1]; t0 = time.time(); eng = engine8(bb)
    out = ROOT / f'results/train10_{bb}_{part}.json'; res = read(out) if out.exists() else {}
    log = lambda key, rec: print('train10', bb, part, key, rec['updates'], rec.get('beta'), round(rec['dev']['admit_measure']['rate'], 4), rec['admitted'], round(rec['seconds']), flush=True)
    if part == 'CV':
        for d in ('weekday', 'month'):
            for v in ('CVc1', 'CVslot', 'CVst'):
                for s in (50, 51, 52):
                    key = f'{v}/{d}/s{s}'
                    if key not in res: res[key] = admitted(eng, bb, v, d, s, 600, admission=False); dump(out, res); log(key, res[key])
    elif part == 'TF':
        for d in ('weekday', 'month'):
            for v in TF_OBJ:
                upd = 1200 if v == 'TFcycU' else 600; sk = f'select/{v}/{d}'
                if sk not in res:
                    sel = {f'{b:g}': train_one(eng, bb, v, d, 50, upd, b)['single'] for b in TF_BETAS}
                    ok = [b for b in TF_BETAS if sel[f'{b:g}']['rate'] >= .90]
                    res[sk] = dict(dev_single_seed50=sel, beta=max(ok) if ok else min(TF_BETAS), any_qualifies=bool(ok)); dump(out, res)
                    print('train10 select', bb, v, d, {k: round(x['rate'], 4) for k, x in sel.items()}, res[sk]['beta'], flush=True)
                beta = res[sk]['beta']
                for s in (50, 51, 52):
                    key = f'{v}/{d}/s{s}'
                    if key not in res: res[key] = admitted(eng, bb, v, d, s, upd, beta); dump(out, res); log(key, res[key])
    elif part == 'CVbest':
        for d in ('weekday', 'month'):
            sk = f'select/CVbest/{d}'
            if sk not in res:
                grid = {f'lr{lr:g}_u{u}': train_one(eng, bb, 'CVbest', d, 50, u, lr=lr) for lr, u in CVBEST_GRID}
                best = max(CVBEST_GRID, key=lambda c: (grid[f'lr{c[0]:g}_u{c[1]}']['select_measure'], -c[1], -c[0]))
                res[sk] = dict(grid={k: dict(min_path=r['select_measure'], plus=r['single_plus']['rate'], minus=r['single_minus']['rate']) for k, r in grid.items()},
                               lr=best[0], updates=best[1], rule='max min(plus, minus) dev single; ties: fewer updates, then lower lr'); dump(out, res)
                print('train10 select', bb, 'CVbest', d, {k: (round(x['min_path'], 4), round(x['plus'], 4), round(x['minus'], 4)) for k, x in res[sk]['grid'].items()}, best, flush=True)
            lr, u = res[sk]['lr'], res[sk]['updates']
            for s in (50, 51, 52):
                key = f'CVbest/{d}/s{s}'
                if key not in res: res[key] = admitted(eng, bb, 'CVbest', d, s, u, admission=False, lr=lr); dump(out, res); log(key, res[key])
    elif part == 'ORD':
        for v, upd in (('ORDC1', 600), ('ORDC3U4', 1200)):
            for s in (50, 51, 52):
                key = f'{v}/{S.ORD}/s{s}'
                if key not in res: res[key] = admitted(eng, bb, v, S.ORD, s, upd); dump(out, res); log(key, res[key])
    res['_resources'] = eng.resources(); res['_seconds'] = res.get('_seconds', 0) + time.time() - t0; dump(out, res)


if __name__ == '__main__':
    main()
