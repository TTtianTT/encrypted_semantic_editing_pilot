"""v10 editors (GPU, before the lock; train worlds only; dev only for selection and admission; PLAN v10 sections 2-4). --backbone bart|t5
--part CV|TF|ORD. Idempotent (an editor already saved is not retrained). Seeds 50-52.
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
Output: local/n10_<bb>_<v>_<d>_s<s>_u<upd>[_b<beta>].pt, results/train10_<bb>_<part>.json, results/train_new/*.jsonl."""
import time
from lib10 import *

ONE_STEP = {'CVc1': ('bias', 'C1'), 'CVslot': ('biasslot', 'C1'), 'CVst': ('bias', 'C3'), 'TFcyc': None, 'TFinv': None, 'ORDC1': ('rank16', 'C1')}


def path10(bb, v, d, s, upd, beta=None):
    return ROOT / ('local/' + f'n10_{bb}_{v}_{d}_s{s}_u{upd}' + ('' if beta is None else f'_b{beta:g}') + '.pt')


def save_ed(f, ed, hist, **meta):
    save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, **meta)); write(f'results/train_new/{f.stem}.jsonl', hist)


def ops_of(ed):
    return {op: ed[op] for op in ('plus', 'minus')}


def train_one(eng, bb, v, d, s, upd, beta=None):
    """Train (or load) one editor; returns its record with the dev measure used for admission."""
    f = path10(bb, v, d, s, upd, beta)
    if f.exists(): return load(f)['rec']
    if v in TF_OBJ:
        ed, hist, scale = train_tf(eng, bb, d, s, v, beta, upd); kind = 'rank16'
    elif v == 'ORDC3U4':
        ed, hist, scale = train_unrolled_legal(eng, bb, d, s, (1, 2, 3, 4), updates=upd, l2_weight=1.0); kind = 'rank16'
    else:
        kind, group = ONE_STEP[v]; kind = f'biasslot{const_slot(bb, d)}' if kind == 'biasslot' else kind
        ed, hist, scale = train_editor(eng, bb, d, 'natural', group, s, updates=upd, l2_weight=1.0, kind=kind)
    rec = dict(single=dev_single(eng, bb, d, 'natural', ops_of(ed)))
    if v == 'TFcycU': rec['R4'] = dev_chain(eng, bb, d, 'natural', ops_of(ed), ['plus'] * 4)[-1]
    if v == 'ORDC3U4': rec['R4'] = dev_chain(eng, bb, d, 'natural', ops_of(ed), ['plus'] * 4, start='start_plus')[-1]
    rec['admit_measure'] = rec['R4'] if 'R4' in rec else rec['single']
    save_ed(f, ed, hist, seed=s, kind=kind, variant=v, beta=beta, updates=upd, l2_scale=scale, rec=rec); return rec


def admitted(eng, bb, v, d, s, upd, beta=None, admission=True):
    t1 = time.time(); r = train_one(eng, bb, v, d, s, upd, beta); out = dict(updates=upd, beta=beta, dev=r, admitted=r['admit_measure']['rate'] >= .90)
    if admission and not out['admitted']:
        r2 = train_one(eng, bb, v, d, s, 2 * upd, beta)
        out = dict(updates=2 * upd, beta=beta, dev=r2, first=r, admitted=r2['admit_measure']['rate'] >= .90, note=None if r2['admit_measure']['rate'] >= .90 else 'cannot learn')
    out['path'] = str(path10(bb, v, d, s, out['updates'], beta).relative_to(ROOT)); out['seconds'] = time.time() - t1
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
    elif part == 'ORD':
        for v, upd in (('ORDC1', 600), ('ORDC3U4', 1200)):
            for s in (50, 51, 52):
                key = f'{v}/{S.ORD}/s{s}'
                if key not in res: res[key] = admitted(eng, bb, v, S.ORD, s, upd); dump(out, res); log(key, res[key])
    res['_resources'] = eng.resources(); res['_seconds'] = res.get('_seconds', 0) + time.time() - t0; dump(out, res)


if __name__ == '__main__':
    main()
