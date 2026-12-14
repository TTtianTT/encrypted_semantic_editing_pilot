"""Round 31 preparation (PLAN sections 2-4). --part scenes | gate --model M | encode --model M | bcheck
scenes (GPU; tokenizers only): conf31 / dev31 with the novelty audit, tokenizer checks on both models, reserve replacement, slot positions,
  unseen prefixes. data/{conf31,dev31}.jsonl, results/prep31_scenes.json.
gate (GPU): dev31 controls at step 1 (unedited, true target, refill, clean slot; COPY LKA LKB) with full records, the round-30 thresholds;
  editors' step 1 on dev (descriptive); editor hashes against round 30's protocol.json; decoder equality (record-keeping decoder versus
  the round-30 decoder on 24 dev scenes, every task). results/prep31_gate_<model>.json.
encode (GPU): clean codes of conf31 (and dev31). local/<model>_<split>_codes.pt.
bcheck (GPU, Gemma): Experiment B pre-checks and the layer-10 clean codes of test30. results/prep31_bcheck.json, local/gemma_test30_L10_codes.pt."""
import argparse
from lib31 import *
import a29                    # noqa: E402  (round 29, read only)

L30 = read(R30 / 'protocol.json')


def eng_both():
    return {m: prep30.tok_engine(m) for m in ('qwen3_32b', 'gemma')}


def novelty(items, fams):
    """items: never an object of an earlier world file (main checkout and worktree, every round) nor in round-30 lists; family texts (parts
    of at least 8 characters outside the item): in no earlier data or code file."""
    objs = set(); roots = (EXP, R31.parent); nfiles = 0
    for root in roots:
        for f in sorted(root.glob('*/data/**/worlds*.jsonl')):
            if 'round31' in str(f): continue
            nfiles += 1
            for w in rows(f): objs.add(str(w.get('object', '')).lower())
    for v in (lib30.OLD_ITEMS, lib30.NEW_DEV, lib30.NEW_CONF, lib30.RESERVE_ITEMS): objs |= set(v)
    texts = []
    for root in roots:
        for pat in ('*/data/**/*.json', '*/data/**/*.jsonl', '*/*.py'):
            for f in sorted(root.glob(pat)):
                if 'round31' in str(f): continue
                try: texts.append(f.read_text(errors='ignore'))
                except OSError: pass
    blob = '\n'.join(texts)
    bad_items = [i for i in items if i.lower() in objs]
    bad_fams = [fm for fm in fams if any(p in blob for p in [p.strip() for p in fm.split('{item}') if len(p.strip()) >= 8])]
    return dict(world_files=nfiles, bad_items=bad_items, bad_fams=bad_fams)


def tok_ok(engs, sc):
    for e in engs.values():
        p = slot_pos(e, sc)
        if p is None or not task_prefix_ok(e, sc, p): return False
    return True


def build(split, items, fams, engs, res_items, res_fams, log):
    items, fams = list(items), list(fams); res_items, res_fams = list(res_items), list(res_fams)
    for _ in range(20):
        nv = novelty(items, fams); scs = design(split, items, fams)
        bad_i = set(nv['bad_items']); bad_f = set(nv['bad_fams'])
        fails = [(s['item'], s['family']) for s in scs if not tok_ok(engs, s)]
        ci = {i: sum(a == i for a, _ in fails) for i in items}; cf = {f: sum(b == f for _, b in fails) for f in fams}
        for i, f in fails:                       # blame the side with more failing scenes (an item meets every family once)
            (bad_i.add(i) if ci[i] >= cf[f] else bad_f.add(f))
        if not bad_i and not bad_f: return scs, items, fams, nv
        for i in sorted(bad_i):
            new = res_items.pop(0); items[items.index(i)] = new; log.append(dict(split=split, item=i, replaced_by=new, novelty=i in nv['bad_items']))
        for f in sorted(bad_f):
            new = res_fams.pop(0); fams[fams.index(f)] = new; log.append(dict(split=split, family=f, replaced_by=new, novelty=f in nv['bad_fams']))
    raise SystemExit('reserves exhausted')


def part_scenes():
    engs = eng_both(); log = []
    dev, di, df, nvd = build('dev31', ITEMS_DEV, FAM_DEV, engs, ITEMS_RESERVE[3:], FAM_RESERVE[1:], log)
    conf, ci, cf, nvc = build('conf31', ITEMS_CONF, FAM_CONF, engs, ITEMS_RESERVE[:3], FAM_RESERVE[:1], log)
    assert not set(di) & set(ci) and not set(df) & set(cf)
    for name, v in (('dev31', dev), ('conf31', conf)): write(scene_file(name), v)
    res = dict(items=dict(dev31=di, conf31=ci), families=dict(dev31=df, conf31=cf), novelty=dict(dev31=nvd, conf31=nvc), replacements=log,
               sha256={n: sha(scene_file(n)) for n in ('dev31', 'conf31')}, counts=dict(dev31=len(dev), conf31=len(conf)))
    # balance: each family x start day 3 times, each day 24
    from collections import Counter
    res['balance'] = dict(day=dict(Counter(s['start_state'] for s in conf)), family_day_min=min(Counter((s['family'], s['start_state']) for s in conf).values()),
                          family_day_max=max(Counter((s['family'], s['start_state']) for s in conf).values()))
    tw = worlds5(D, 'train'); res['positions'] = {}; res['prefix'] = {}
    for m, e in engs.items():
        trp = set()
        for w in tw:
            sc = dict(w, item=w['object'], family=lib30.ID_FAMILY); trp.add(pre_slot(e, sc, slot_pos(e, sc)))
        old = {c: sorted({slot_pos(e, s) for s in lib30.scenes('conf30') if s['cond'] == c}) for c in ('ID', 'both_new')}
        res['positions'][m] = dict(conf31=dict(Counter(slot_pos(e, s) for s in conf)), dev31=dict(Counter(slot_pos(e, s) for s in dev)), round30=old)
        res['prefix'][m] = {n: sum(pre_slot(e, s, slot_pos(e, s)) in trp for s in v) for n, v in (('dev31', dev), ('conf31', conf))}
        assert all(v == 0 for v in res['prefix'][m].values()), (m, res['prefix'][m])
    res['examples'] = [render(conf[i], conf[i]['start_state']) for i in (0, 1, 2)]
    dump(R31 / 'results/prep31_scenes.json', res); print('scenes', json.dumps(dict(counts=res['counts'], positions=res['positions'], repl=log, novelty=res['novelty']))[:1500], flush=True)


# ---------------------------------------------------------------- editors (frozen; round-30 hashes)
def editors31(model):
    recs = prep30.editor_records(model); lk = L30['editors'][model]
    assert recs['fits']['sha256'] == lk['fits'], model
    seeds = (87, 88, 89) if model == 'qwen3_32b' else (84, 85, 86)
    for s in seeds: assert recs[f'C3U4/s{s}']['sha256'] == lk[f'C3U4/s{s}'], (model, s)
    cells = prep30.editors(model); names = ['SRRR6'] + [f'C3U4_s{s}' for s in seeds]
    return {n: cells[n] for n in names}, {n: (recs['fits']['sha256'] if n == 'SRRR6' else recs[f"C3U4/s{n.split('_s')[1]}"]['sha256']) for n in names}


def rates31(recs, scs, targets):
    out = {}
    if 'COPY' in recs: out['COPY'] = float(np.mean([copy_ok31(r, s, x) for r, s, x in zip(recs['COPY'], scs, targets)]))
    lk = {t: np.array([lk_ok31(r, s, t, x) for r, s, x in zip(recs[t], scs, targets)]) for t in ('LKA', 'LKB') if t in recs}
    for t, v in lk.items(): out[t] = float(v.mean())
    if len(lk) == 2: out['joint'] = float((lk['LKA'] & lk['LKB']).mean())
    return out


def controls31(eng, scs, pos, X, layer):
    x0 = [s['start_state'] for s in scs]; x1 = [(x + 1) % N for x in x0]; ar = torch.arange(len(scs))
    raw = dict(unedited=eval31(eng, scs, x0), true_target=eval31(eng, scs, x1), refill=eval31(eng, scs, x0, pos, layer, X[ar, torch.tensor(x0)]),
               transplant=eval31(eng, scs, x1, pos, layer, X[ar, torch.tensor(x1)]))
    tg = dict(unedited=x0, true_target=x1, refill=x0, transplant=x1)
    return raw, {k: rates31(v, scs, tg[k]) for k, v in raw.items()}


def gate31(r):
    G_ = GATE31; u, t, tr = r['unedited'], r['true_target'], r['transplant']
    return bool(u['COPY'] >= G_['COPY'] and u['joint'] >= G_['joint'] and t['COPY'] >= G_['COPY'] and t['joint'] >= G_['joint']
                and tr['COPY'] >= G_['tr_COPY'] and tr['joint'] >= G_['tr_joint'])


def part_gate(model):
    eng = A29Engine(model); layer = LAYER[model]; t0 = time.time(); scs = scenes31('dev31'); pos = [slot_pos(eng, s) for s in scs]
    X = clean_codes(eng, scs, pos, layer); raw, r = controls31(eng, scs, pos, X, layer); eds, hashes = editors31(model)
    x0 = [s['start_state'] for s in scs]; x1 = [(x + 1) % N for x in x0]; ed = {}
    for n, (fp, _) in eds.items(): ed[n] = rates31(eval31(eng, scs, x1, pos, layer, fp('plus', X[torch.arange(len(scs)), torch.tensor(x0)])), scs, x1)
    # decoder equality: round-30 decoder (text, ended) versus the record-keeping decoder, 24 dev scenes, every task, clean slot patch
    sub = scs[:24]; ar = torch.arange(24); V = X[:24][ar, torch.tensor(x1[:24])]; eq = {}
    for t in TASKS5:
        a = gen(eng, t, sub, x0[:24], pos[:24], layer, V); b = gen_texts(eng, [content(t, s, x) for s, x in zip(sub, x0[:24])], pos[:24], layer, V, max_new=MAXNEW30[t])
        eq[t] = sum(p['text'] == q['text'] and p['ended'] == q['ended'] for p, q in zip(a, b))
    # train smoke: 24 training worlds of the editors, ID family, step 1 (clean slot and editors), descriptive
    tw = worlds5(D, 'train')[:24]; ts = [dict(w, item=w['object'], family=lib30.ID_FAMILY) for w in tw]; tp = [slot_pos(eng, s) for s in ts]
    keep = [i for i, p in enumerate(tp) if p is not None]; ts = [ts[i] for i in keep]; tp = [tp[i] for i in keep]
    TX = clean_codes(eng, ts, tp, layer); t0s = [s['start_state'] for s in ts]; t1s = [(x + 1) % N for x in t0s]; tar = torch.arange(len(ts))
    train = dict(n=len(ts), clean=rates31(eval31(eng, ts, t1s, tp, layer, TX[tar, torch.tensor(t1s)]), ts, t1s))
    for n_, (fp, _) in eds.items(): train[n_] = rates31(eval31(eng, ts, t1s, tp, layer, fp('plus', TX[tar, torch.tensor(t0s)])), ts, t1s)
    res = dict(model=model, layer=layer, thresholds=GATE31, n=len(scs), controls=r, passes=gate31(r), editors_step1=ed, editor_sha256=hashes, train_smoke=train,
               decoder_equality=dict(n=24, equal=eq), scenes_sha256=sha(scene_file('dev31')), seconds=time.time() - t0, resources=eng.resources(),
               truncated_lookups={k: sum(not x['ended'] for t in ('LKA', 'LKB') for x in v[t]) for k, v in raw.items()})
    dump(R31 / f'results/prep31_gate_{model}.json', res)
    print('gate', model, json.dumps({k: {t: round(v, 3) for t, v in x.items()} for k, x in r.items()}), res['passes'], json.dumps(eq), json.dumps({k: v.get('joint') for k, v in ed.items()}), flush=True)


def lat_file(model, name, layer=None): return R31 / f"local/{model}_{name}{'_L' + str(layer) if layer else ''}_codes.pt"


def part_encode(model):
    eng = A29Engine(model); layer = LAYER[model]; out = {}
    for name in ('conf31', 'dev31'):
        scs = scenes31(name); pos = [slot_pos(eng, s) for s in scs]; assert all(p is not None for p in pos)
        X = clean_codes(eng, scs, pos, layer); f = lat_file(model, name)
        save(f, dict(codes=X.float(), pos=pos, scene_ids=[s['scene_id'] for s in scs], layer=layer, scenes_sha256=sha(scene_file(name))))
        out[name] = dict(path=str(f.relative_to(R31)), sha256=sha(f), n=len(scs))
    dump(R31 / f'results/prep31_encode_{model}.json', out); print('encode', model, json.dumps(out), flush=True)


def part_bcheck():
    """Experiment B pre-checks (PLAN section 3) and the layer-10 clean codes of test30."""
    res = {}
    tr5 = load(R29 / 'local/a2_gemma_weekday_train.pt'); tr10 = a29.l27('gemma', D, 'train')
    res['train_worlds_equal'] = list(tr5['world_ids']) == list(tr10['world_ids']); res['train_pos_equal'] = list(tr5['pos']) == list(tr10['pos'])
    res['train_layers'] = dict(L5=int(tr5.get('layer', -1)) if isinstance(tr5, dict) and 'layer' in tr5 else None)
    pB = read(R29 / 'protocol_B.json')['editors']; res['b29_files'] = {}
    for arm in ('C3', 'C3U4'):
        for s in (90, 91, 92):
            f = R29 / f'local/b29_{arm}_s{s}_u1200.pt'
            if not f.exists(): res['b29_files'][f'{arm}/s{s}'] = 'missing'; continue
            c = load(f); res['b29_files'][f'{arm}/s{s}'] = dict(sha_ok=sha(f) == pB[f'{arm}/s{s}']['1200']['sha256'], layer=int(c['layer']), updates=int(c['updates']))
    p1 = read(R30 / 'results/p1a_train.json')['editors']; lk = L30['p1a_editors']; res['p1a_files'] = {}
    for arm in ('C3', 'C3U4'):
        for s in (90, 91, 92):
            f = R30 / p1[f'{arm}/s{s}']['checkpoints']['1200']['path']; c = load(f)
            res['p1a_files'][f'{arm}/s{s}'] = dict(sha_ok=sha(f) == lk[f'{arm}/s{s}']['1200'], layer=int(c['layer']), updates=int(c['updates']))
    eng = A29Engine('gemma'); sc = lib30.scenes('test30'); pos = [slot_pos(eng, s) for s in sc]
    res['render_equal_round27'] = all(render(s, x) == lib27d.ren(dict(s), x) for s in sc[:40] for x in range(N))
    L5 = load(R30 / 'local/gemma_test30_codes.pt'); res['pos_equal_round30'] = list(L5['pos']) == pos
    X = clean_codes(eng, sc, pos, 10); f = lat_file('gemma', 'test30', 10)
    save(f, dict(codes=X.float(), pos=pos, scene_ids=[s['scene_id'] for s in sc], layer=10, scenes_sha256=sha(lib30.scene_file('test30'))))
    res['L10_codes'] = dict(path=str(f.relative_to(R31)), sha256=sha(f)); res['dtype'] = str(next(eng.model.parameters()).dtype)
    res['model_path'] = str(getattr(eng.model.config, '_name_or_path', '')); res['resources'] = eng.resources()
    dump(R31 / 'results/prep31_bcheck.json', res); print('bcheck', json.dumps(res)[:1500], flush=True)


def main():
    require_slurm(); ap = argparse.ArgumentParser(); ap.add_argument('--part', required=True); ap.add_argument('--model'); a = ap.parse_args()
    {'scenes': lambda: part_scenes(), 'gate': lambda: part_gate(a.model), 'encode': lambda: part_encode(a.model), 'bcheck': lambda: part_bcheck()}[a.part]()


if __name__ == '__main__':
    main()
