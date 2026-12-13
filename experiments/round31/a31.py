"""Experiment A (PLAN section 2): two laps of the same weekday on new scenes. --part run|repeat|lk64 --model M [--smoke] | analyze
run (GPU): conf31 (after protocol.json) or dev31 (--smoke, before), controls at step 1, clean slot and the four frozen editors over 14 steps;
  COPY / LKA / LKB with full records; every editor vector V_k saved (local, SHA-256 in the shard). results/a31[_smoke]/<model>/<cell>.json.gz.
repeat (GPU): the repeat subset (lib31.in_repeat): chain recomputation, batch-size-1 decoding, subset-batch decoding. results/a31/<model>/repeat_<cell>.json.gz.
lk64 (GPU): pre-specified truncation sensitivity (PLAN section 2), only if analyze set the trigger for the model: lookups at 64 tokens.
analyze (CPU): results/a31_verdicts.json (flags rebuilt from texts)."""
import argparse
import gzip
import os
from lib31 import *
import prep31 as P

LOCK = R31 / 'protocol.json'
SMOKE = '--smoke' in sys.argv
TAG = 'a31_smoke' if SMOKE else 'a31'
MODELS = ('qwen3_32b', 'gemma')


def shard(model, cell): return R31 / f'results/{TAG}/{model}/{cell}.json.gz'


def vfile(model, cell): return R31 / f'local/{TAG}_V_{model}_{cell}.pt'


def put(f, v):
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(f.suffix + '.tmp')
    with gzip.open(tmp, 'wt') as g: json.dump(v, g)
    os.replace(tmp, f)


def getz(f):
    with gzip.open(f, 'rt') as g: return json.load(g)


def editor_names(model): return ['SRRR6'] + [f'C3U4_s{s}' for s in ((87, 88, 89) if model == 'qwen3_32b' else (84, 85, 86))]


def setup(model):
    name = 'dev31' if SMOKE else 'conf31'
    if not SMOKE:
        assert LOCK.exists() and read(LOCK).get('locked') is True, 'confirmation decodes only after protocol.json'; lk = read(LOCK)
        assert sha(scene_file(name)) == lk['data']['conf31'] and sha(P.lat_file(model, name)) == lk['data'][f'{model}_conf31_codes']
        for f, h in lk['code'].items(): assert sha(R31.parent.parent / f) == h, f
    scs = scenes31(name); L = load(P.lat_file(model, name)); assert L['scene_ids'] == [s['scene_id'] for s in scs]
    eds, hashes = P.editors31(model)
    if not SMOKE: assert hashes == read(LOCK)['editors'][model], model
    return scs, L['codes'].double(), list(L['pos']), eds, hashes


GEN = dict(greedy=True, num_beams=1, do_sample=False, max_new=MAXNEW31, batch_size=48, dtype='model default (bf16)', chat='thinking off (Qwen3)')


def part_run(model):
    eng = A29Engine(model); layer = LAYER[model]; t0 = time.time(); scs, X, pos, eds, hashes = setup(model)
    n = len(scs); ar = torch.arange(n); x0 = [s['start_state'] for s in scs]; x1 = [(x + 1) % N for x in x0]
    meta = dict(model=model, layer=layer, scene_ids=[s['scene_id'] for s in scs], generation=GEN,
                prompt_sha={t: [prompt_sha(t, s) for s in scs] for t in TASKS3})
    f = shard(model, 'controls')
    if not f.exists():
        raw = dict(unedited=eval31(eng, scs, x0), true_target=eval31(eng, scs, x1), refill=eval31(eng, scs, x0, pos, layer, X[ar, torch.tensor(x0)]))
        put(f, dict(meta, recs=raw, targets=dict(unedited=x0, true_target=x1, refill=x0))); print('A31 controls', model, round(time.time() - t0), flush=True)
    f = shard(model, 'clean')
    if not f.exists():
        steps = []
        for k in range(1, 2 * N + 1):
            tg = [(x + k) % N for x in x0]; steps.append(dict(states=tg, recs=eval31(eng, scs, tg, pos, layer, X[ar, torch.tensor(tg)])))
        put(f, dict(meta, steps=steps)); print('A31 clean', model, round(time.time() - t0), flush=True)
    for name, (fp, _) in eds.items():
        f = shard(model, name)
        if f.exists(): continue
        V = X[ar, torch.tensor(x0)]; Vs = []; steps = []
        for k in range(1, 2 * N + 1):
            V = fp('plus', V); Vs.append(V.float().clone()); tg = [(x + k) % N for x in x0]
            steps.append(dict(states=tg, recs=eval31(eng, scs, tg, pos, layer, V)))
        vf = vfile(model, name); save(vf, dict(V=torch.stack(Vs), scene_ids=meta['scene_ids']))
        put(f, dict(meta, steps=steps, editor_sha256=hashes[name], V_path=str(vf.relative_to(R31)), V_sha256=sha(vf)))
        print('A31', model, name, 'lap1 joint', int(sum(r['text'].strip() == books(s)['LKA']['code'][x] for r, s, x in zip(steps[0]['recs']['LKA'], scs, steps[0]['states']))),
              round(time.time() - t0), flush=True)
    dump(R31 / f'results/{TAG}_{model}_complete.json', dict(resources=eng.resources(), seconds=time.time() - t0))


def part_repeat(model):
    eng = A29Engine(model); layer = LAYER[model]; t0 = time.time(); scs, X, pos, eds, hashes = setup(model)
    idx = [i for i, s in enumerate(scs) if in_repeat(s)]; sub = [scs[i] for i in idx]; ps = [pos[i] for i in idx]; ti = torch.tensor(idx)
    x0 = [s['start_state'] for s in scs]
    for name in ['clean'] + list(eds):
        f = shard(model, f'repeat_{name}')
        if f.exists(): continue
        main = getz(shard(model, name)); out = dict(idx=idx, steps=[])
        if name != 'clean':
            Vs = load(R31 / main['V_path'])['V']; assert sha(R31 / main['V_path']) == main['V_sha256']
            V = X[ti, torch.tensor([x0[i] for i in idx])]; dmax = []
            for k in range(2 * N): V = eds[name][0]('plus', V); dmax.append(float((V.float() - Vs[k][ti]).abs().max()))
            out['chain_recompute_maxabs'] = dmax
        for k in range(2 * N):
            tg = [(x0[i] + k + 1) % N for i in idx]
            Vk = X[ti, torch.tensor(tg)] if name == 'clean' else Vs[k][ti].double()
            alone = eval31(eng, sub, tg, ps, layer, Vk, bs=1); batch = eval31(eng, sub, tg, ps, layer, Vk, bs=len(idx))
            out['steps'].append(dict(states=tg, alone=alone, batch=batch))
        put(f, out); print('A31 repeat', model, name, round(time.time() - t0), flush=True)


def part_lk64(model):
    v = read(R31 / 'results/a31_verdicts.json'); assert v['models'][model]['truncation_trigger']['triggered'], 'not triggered'
    eng = A29Engine(model); layer = LAYER[model]; scs, X, pos, eds, hashes = setup(model); ar = torch.arange(len(scs)); x0 = [s['start_state'] for s in scs]
    for name in ['clean'] + list(eds):
        f = shard(model, f'lk64_{name}')
        if f.exists(): continue
        if name != 'clean': m = getz(shard(model, name)); Vs = load(R31 / m['V_path'])['V']; assert sha(R31 / m['V_path']) == m['V_sha256']
        steps = []
        for k in range(2 * N):
            tg = [(x + k + 1) % N for x in x0]; Vk = X[ar, torch.tensor(tg)] if name == 'clean' else Vs[k].double()
            steps.append(dict(states=tg, recs=eval31(eng, scs, tg, pos, layer, Vk, tasks=('LKA', 'LKB'), maxnew={'LKA': 64, 'LKB': 64})))
        put(f, dict(steps=steps)); print('A31 lk64', model, name, flush=True)


# ---------------------------------------------------------------- analysis
def flags_of(x, scs, tasks=TASKS3):
    out = []
    for st in x['steps']:
        R = st['recs']; tg = st['states']; f = {}
        if 'COPY' in tasks: f['COPY'] = np.array([copy_ok31(r, s, t) for r, s, t in zip(R['COPY'], scs, tg)])
        for t in ('LKA', 'LKB'): f[t] = np.array([lk_ok31(r, s, t, x_) for r, s, x_ in zip(R[t], scs, tg)])
        out.append(f)
    return out


def lap(F, k0, k1, keys): return np.logical_and.reduce([F[k][t] for k in range(k0, k1) for t in keys])


def cells4(A, B, m): return {'11': int((A & B & m).sum()), '10': int((A & ~B & m).sum()), '01': int((~A & B & m).sum()), '00': int((~A & ~B & m).sum())}


def boot_items(dL, item, reps, seed):
    """dL: (seeds, scenes) of L - W indicators; resample items (all scenes of an item together); D = mean over seeds of sum / n."""
    rng = np.random.default_rng(seed); its = np.unique(item); pos = {i: np.flatnonzero(item == i) for i in its}; out = []
    for _ in range(reps):
        sel = np.concatenate([pos[i] for i in rng.choice(its, len(its))]); out.append(float(dL[:, sel].sum(1).mean() / len(sel)))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def boot_twoway(dL, item, fam, reps, seed):
    rng = np.random.default_rng(seed); I = np.unique(item); Fm = np.unique(fam); out = []
    for _ in range(reps):
        ci = np.bincount(np.searchsorted(I, rng.choice(I, len(I))), minlength=len(I)); cf = np.bincount(np.searchsorted(Fm, rng.choice(Fm, len(Fm))), minlength=len(Fm))
        w = ci[np.searchsorted(I, item)] * cf[np.searchsorted(Fm, fam)]
        if w.sum() == 0: continue
        out.append(float((dL * w).sum(1).mean() / w.sum()))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def gate_conf(ctrl, clean, scs):
    def r(recs, tg):
        c = np.array([copy_ok31(a, s, t) for a, s, t in zip(recs['COPY'], scs, tg)])
        j = np.array([lk_ok31(a, s, 'LKA', t) and lk_ok31(b, s, 'LKB', t) for a, b, s, t in zip(recs['LKA'], recs['LKB'], scs, tg)])
        return dict(COPY=float(c.mean()), joint=float(j.mean()))
    out = {k: r(ctrl['recs'][k], ctrl['targets'][k]) for k in ('unedited', 'true_target', 'refill')}; out['clean_step1'] = r(clean['steps'][0]['recs'], clean['steps'][0]['states'])
    g = GATE31; out['passes'] = bool(out['unedited']['COPY'] >= g['COPY'] and out['unedited']['joint'] >= g['joint'] and out['true_target']['COPY'] >= g['COPY']
                                     and out['true_target']['joint'] >= g['joint'] and out['clean_step1']['COPY'] >= g['tr_COPY'] and out['clean_step1']['joint'] >= g['tr_joint'])
    return out


def analyze_model(model, reps):
    scs = scenes31('dev31' if SMOKE else 'conf31'); n = len(scs); eds = editor_names(model); c3 = eds[1:]
    raw = {c: getz(shard(model, c)) for c in ['clean'] + eds}; ctrl = getz(shard(model, 'controls'))
    for c in raw: assert raw[c]['scene_ids'] == [s['scene_id'] for s in scs]
    F = {c: flags_of(raw[c], scs) for c in raw}; res = dict(n=n, gate=gate_conf(ctrl, raw['clean'], scs))
    clean = lap(F['clean'], 0, 14, TASKS3); G = clean & np.logical_and.reduce([lap(F[e], 0, 14, ('COPY',)) for e in eds])
    res['G'] = int(G.sum()); res['clean_all14'] = int(clean.sum())
    item = np.array([s['item_index'] for s in scs]); fam = np.array([s['family_index'] for s in scs])
    AB = {e: (lap(F[e], 0, 7, ('LKA', 'LKB')), lap(F[e], 7, 14, ('LKA', 'LKB'))) for e in eds + ['clean']}
    per = {}
    for e in eds:
        A, B = AB[e]; c = cells4(A, B, G); per[e] = dict(cells=c, L=c['10'], W=c['01'], LW_over_n=(c['10'] - c['01']) / n, LW_over_G=(c['10'] - c['01']) / G.sum() if G.sum() else None,
                                                        cond_rate_L=c['10'] / (c['11'] + c['10']) if (c['11'] + c['10']) else None)
    res['editors'] = per
    dL = np.array([((AB[e][0] & ~AB[e][1] & G).astype(int) - (~AB[e][0] & AB[e][1] & G).astype(int)) for e in c3])
    dS = ((AB['SRRR6'][0] & ~AB['SRRR6'][1] & G).astype(int) - (~AB['SRRR6'][0] & AB['SRRR6'][1] & G).astype(int))
    if G.sum() == 0: res['D'] = None; res['verdict'] = 'not evaluable (G empty)'; return res, F, raw, scs
    D = float(dL.sum(1).mean() / n); ci = boot_items(dL, item, reps, BOOT_A)
    res['D'] = dict(value=D, ci95_item=ci, ci95_twoway=boot_twoway(dL, item, fam, reps, BOOT_A + 1), reps=reps,
                    leave_one_family_out={int(f): float(dL[:, fam != f].sum(1).mean() / (fam != f).sum()) for f in np.unique(fam)},
                    per_seed={e: float(x.sum() / n) for e, x in zip(c3, dL)}, seeds_L_gt_W=int(sum(per[e]['L'] > per[e]['W'] for e in c3)))
    dd = dL - dS[None, :]
    res['D_minus_SRRR6'] = dict(value=float(dd.sum(1).mean() / n), ci95_item=boot_items(dd, item, reps, BOOT_A + 2), SRRR6=float(dS.sum() / n))
    conf = bool(res['gate']['passes'] and ci[0] > 0 and res['D']['seeds_L_gt_W'] >= 2)
    res['confirmed_model'] = conf
    # reported alongside
    res['all168'] = {e: dict(three_task=cells4(lap(F[e], 0, 7, TASKS3), lap(F[e], 7, 14, TASKS3), np.ones(n, bool)), lookups=cells4(*AB[e], np.ones(n, bool))) for e in eds + ['clean']}
    res['per_editor_filter'] = {}
    for e in eds:
        m = clean & lap(F[e], 0, 14, ('COPY',)); c = cells4(*AB[e], m); res['per_editor_filter'][e] = dict(n=int(m.sum()), cells=c)
    intab = np.ones(n, bool)
    for e in eds:
        for k in range(14):
            for t in ('LKA', 'LKB'): intab &= np.array([r['text'].strip() in books(s)[t]['code'] for r, s in zip(raw[e]['steps'][k]['recs'][t], scs)])
    H = G & intab; res['in_table_subset'] = dict(n=int(H.sum()), cells={e: cells4(*AB[e], H) for e in eds})
    res['k_to_k7'] = {e: [cells4(F[e][k]['LKA'] & F[e][k]['LKB'], F[e][k + 7]['LKA'] & F[e][k + 7]['LKB'], G) for k in range(7)] for e in eds + ['clean']}
    # lookup errors by class: all errors in G, and the lap-2 errors of the L scenes
    res['lookup_errors_G'] = {}; trunc_L = 0; all_L = 0
    for e in eds:
        cls = {}; clsL = {}; Ls = AB[e][0] & ~AB[e][1] & G
        for k in range(14):
            for t in ('LKA', 'LKB'):
                for i in np.flatnonzero(G):
                    r = raw[e]['steps'][k]['recs'][t][i]; c_ = lk_class31(r, scs[i], t, raw[e]['steps'][k]['states'][i])
                    if c_ == 'right': continue
                    cls[c_] = cls.get(c_, 0) + 1
                    if Ls[i] and k >= 7:
                        clsL[c_] = clsL.get(c_, 0) + 1
                        if e in c3: all_L += 1; trunc_L += c_ == 'truncated'
        res['lookup_errors_G'][e] = dict(all=cls, lap2_of_L_scenes=clsL)
    res['truncation_trigger'] = dict(lap2_errors_of_L_scenes=all_L, truncated=trunc_L, triggered=bool(all_L and trunc_L > all_L / 2))
    # clean slot: k versus k+7 (identical vector and prompt)
    res['clean_k_k7_identical'] = {t: int(sum(raw['clean']['steps'][k]['recs'][t][i]['text'] == raw['clean']['steps'][k + 7]['recs'][t][i]['text'] for k in range(7) for i in range(n)))
                                   for t in TASKS3}; res['clean_k_k7_pairs'] = 7 * n
    res['truncated_records'] = {c: {t: int(sum(not r['ended'] for st in raw[c]['steps'] for r in st['recs'][t])) for t in TASKS3} for c in raw}
    res['slot_positions'] = None
    return res, F, raw, scs


def analyze_repeat(model, F, raw, scs, G_mask=None):
    out = {}; eds = editor_names(model)
    for name in ['clean'] + eds:
        f = shard(model, f'repeat_{name}')
        if not f.exists(): out[name] = 'missing'; continue
        x = getz(f); idx = x['idx']; diff = {m: {t: 0 for t in TASKS3} for m in ('alone', 'batch')}; tot = 0
        for k, st in enumerate(x['steps']):
            for m in ('alone', 'batch'):
                for t in TASKS3:
                    diff[m][t] += sum(a['text'] != raw[name]['steps'][k]['recs'][t][i]['text'] for a, i in zip(st[m][t], idx))
            tot += len(idx)
        out[name] = dict(records_per_task=tot, differ=diff, chain_recompute_maxabs=max(x.get('chain_recompute_maxabs', [0.0])))
    # L / W on the subset with the repeated decodes (batch and alone) in place of the main ones
    try:
        sub = [scs[i] for i in getz(shard(model, 'repeat_clean'))['idx']]; idx = getz(shard(model, 'repeat_clean'))['idx']
        lw = {}
        for m in ('main', 'alone', 'batch'):
            Fm = {}
            for name in ['clean'] + eds:
                if m == 'main': Fm[name] = [{t: F[name][k][t][idx] for t in TASKS3} for k in range(14)]
                else: Fm[name] = flags_of(dict(steps=[dict(states=st['states'], recs=st[m]) for st in getz(shard(model, f'repeat_{name}'))['steps']]), sub)
            G = lap(Fm['clean'], 0, 14, TASKS3) & np.logical_and.reduce([lap(Fm[e], 0, 14, ('COPY',)) for e in eds])
            lw[m] = {e: cells4(lap(Fm[e], 0, 7, ('LKA', 'LKB')), lap(Fm[e], 7, 14, ('LKA', 'LKB')), G) for e in eds}; lw[m]['G'] = int(G.sum())
        out['subset_cells'] = lw
        lkdiff = sum(out[nm]['differ'][m][t] for nm in ['clean'] + eds for m in ('alone', 'batch') for t in ('LKA', 'LKB'))
        lktot = sum(2 * 2 * out[nm]['records_per_task'] for nm in ['clean'] + eds)
        lw_changed = any(lw[m][e]['10'] != lw['main'][e]['10'] or lw[m][e]['01'] != lw['main'][e]['01'] for m in ('alone', 'batch') for e in eds)
        out['material'] = dict(lookup_differ=lkdiff, lookup_total=lktot, LW_changed=lw_changed, material=bool(lkdiff > .02 * lktot or lw_changed))
    except FileNotFoundError:
        out['material'] = 'missing'
    return out


def part_analyze(reps=5000):
    res = dict(note='Experiment A; flags rebuilt from texts; primary = 8-token lookups', models={})
    for model in MODELS:
        r, F, raw, scs = analyze_model(model, reps); r['repeat'] = analyze_repeat(model, F, raw, scs)
        if r['truncation_trigger']['triggered'] and shard(model, 'lk64_clean').exists():
            eds = editor_names(model); c3 = eds[1:]; n = len(scs)
            F64 = {c: flags_of(getz(shard(model, f'lk64_{c}')), scs, tasks=('LKA', 'LKB')) for c in ['clean'] + eds}
            for c in F64:
                for k in range(14): F64[c][k]['COPY'] = F[c][k]['COPY']
            G = lap(F64['clean'], 0, 14, TASKS3) & np.logical_and.reduce([lap(F[e], 0, 14, ('COPY',)) for e in eds])
            dL = np.array([((lap(F64[e], 0, 7, ('LKA', 'LKB')) & ~lap(F64[e], 7, 14, ('LKA', 'LKB')) & G).astype(int) - (~lap(F64[e], 0, 7, ('LKA', 'LKB')) & lap(F64[e], 7, 14, ('LKA', 'LKB')) & G).astype(int)) for e in c3])
            r['lk64_sensitivity'] = dict(G=int(G.sum()), D=float(dL.sum(1).mean() / n), ci95_item=boot_items(dL, np.array([s['item_index'] for s in scs]), reps, BOOT_A + 3))
        mat = r['repeat'].get('material')
        r['verdict'] = ('confirmed' if r['confirmed_model'] else 'existence only' if any(r['editors'][e]['L'] > 0 for e in editor_names(model)[1:]) else 'not confirmed') \
            if r.get('D') else r.get('verdict', 'not evaluable')
        if isinstance(mat, dict) and mat['material'] and r['verdict'] == 'confirmed': r['verdict'] = 'existence only (decoding noise material)'
        res['models'][model] = r
        print('A31', model, 'gate', r['gate']['passes'], 'G', r['G'], 'L', [r['editors'][e]['L'] for e in r['editors']], 'W', [r['editors'][e]['W'] for e in r['editors']],
              'D', r.get('D') and (round(r['D']['value'], 4), [round(v, 4) for v in r['D']['ci95_item']]), r['verdict'], 'trig', r['truncation_trigger'], flush=True)
    vs = [res['models'][m]['verdict'] for m in MODELS]
    res['claim'] = ('directional loss between laps confirmed on both models' if all(v == 'confirmed' for v in vs)
                    else 'existence only' if any(v.startswith('existence') or v == 'confirmed' for v in vs) else 'not confirmed')
    dump(R31 / f"results/{'a31_smoke' if SMOKE else 'a31'}_verdicts.json", res); print('A31 claim', res['claim'], flush=True)


def main():
    require_slurm(); ap = argparse.ArgumentParser(); ap.add_argument('--part', required=True); ap.add_argument('--model'); ap.add_argument('--smoke', action='store_true')
    ap.add_argument('--reps', type=int, default=5000); a = ap.parse_args()
    if a.part == 'run': part_run(a.model)
    elif a.part == 'repeat': part_repeat(a.model)
    elif a.part == 'lk64': part_lk64(a.model)
    elif a.part == 'analyze': part_analyze(a.reps)


if __name__ == '__main__':
    main()
