"""Round 30 preparation (PLAN sections 1, 2, 5), all before the lock. --part
  scenes   (tokenizers only; both models): build dev30 / conf30 / test30 scene files with the tokenizer check and reserve replacement,
           the renderer equivalence check on the training worlds, the novelty audit (item / family text in earlier files) and the prefix
           audit against the editors' training prefixes. results/prep30_scenes.json.
  gate     --model M (GPU): dev30 P0-A gates per condition (unedited, true target, refill, clean-slot transplant), the test30-style gate for
           P1-A (Gemma), editor hash checks. results/prep30_gate_<M>.json.
  encode   --model M (GPU): clean slot latents (all seven states) of conf30 (and test30 for Gemma) scenes; encoded only, never decoded."""
import argparse
from lib30 import *
import a29

GATE = dict(COPY=.95, joint=.90, tr_COPY=.95, tr_joint=.80)       # PLAN section 2, fixed before any dev result
MODELS = ('qwen3_32b', 'gemma')


def tok_engine(m): return A29Engine(m, load_model=False)


def train_worlds(): return worlds5(D, 'train')


def check_scene(engs, sc):
    for m, e in engs.items():
        p = slot_pos(e, sc)
        if p is None or not task_prefix_ok(e, sc, p): return False
    return True


def build(split, engs, items, fams, reserve_items, reserve_fams, log, exclude=()):
    items, fams = list(items), list(fams); ri, rf = list(reserve_items), list(reserve_fams)
    while True:
        scs = make_scenes(split, items, fams, exclude); bad = [s for s in scs if not check_scene(engs, s)]
        if not bad: return scs, items, fams
        s = bad[0]
        if s['cond'] == 'new_item' or (s['cond'] == 'both_new' and check_scene(engs, dict(s, family=ID_FAMILY))):
            j = items.index(s['item']); new = ri.pop(0); log.append(dict(split=split, replaced_item=s['item'], by=new)); items[j] = new
        elif s['cond'] in ('new_template', 'both_new'):
            j = fams.index(s['family']); new = rf.pop(0); log.append(dict(split=split, replaced_family=s['family'], by=new)); fams[j] = new
        else:
            raise SystemExit(f'ID scene fails the tokenizer check: {s["scene_id"]}')


def novelty_audit(items, fams):
    """new items never an object of an earlier world file; the text of new families (outside the item) in no earlier data / code file."""
    objs = set(); files = 0
    for f in sorted(EXP.glob('*/data/**/worlds*.jsonl')):
        files += 1
        for w in rows(f): objs.add(str(w.get('object', '')).lower())
    texts = []
    for pat in ('*/data/**/*.json', '*/data/**/*.jsonl', '*/*.py'):
        for f in sorted(EXP.glob(pat)):
            if 'round30' in str(f): continue
            try: texts.append(f.read_text(errors='ignore'))
            except OSError: pass
    blob = '\n'.join(texts)
    fam_hits = {}
    for fm in fams:
        parts = [p.strip() for p in fm.split('{item}') if len(p.strip()) >= 8]
        fam_hits[fm] = [p for p in parts if p in blob]
    return dict(world_files=files, item_in_history=sorted(i for i in items if i.lower() in objs), family_text_in_history=fam_hits,
                passes=not any(i.lower() in objs for i in items) and not any(fam_hits.values()))


def part_scenes():
    engs = {m: tok_engine(m) for m in MODELS}; log = []; res = dict(models=list(MODELS))
    # renderer equivalence: an ID scene renders as the round-27 template 0
    tw = train_worlds(); bad = 0
    for w in tw:
        sc = dict(w, item=w['object'], family=ID_FAMILY)
        for x in range(N): bad += render(sc, x) != lib27d.ren(w, x)
    res['renderer_equivalence'] = dict(train_worlds=len(tw), mismatches=bad); assert bad == 0
    dev, di, dfam = build('dev30', engs, NEW_DEV, FAM_DEV, [], [], log)
    conf, ci, cfam = build("conf30", engs, NEW_CONF, FAM_CONF, RESERVE_ITEMS, RESERVE_FAM, log, exclude={(s["item"], s["color"], s["quantity"], s["status"]) for s in dev if s["cond"] == "ID"})
    assert not set(di) & set(ci) and not set(dfam) & set(cfam)
    test = make_test_worlds(exclude={(s['item'], s['color'], s['quantity'], s['status']) for s in conf + dev if s['cond'] == 'ID'})
    bad_t = [s['scene_id'] for s in test if not check_scene(engs, s)]; assert not bad_t, bad_t
    for name, v in (('dev30', dev), ('conf30', conf), ('test30', test)):
        f = scene_file(name); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(''.join(json.dumps(s) + '\n' for s in v))
    res['replacements'] = log; res['items'] = dict(dev=di, conf=ci); res['families'] = dict(dev=dfam, conf=cfam)
    res['novelty'] = novelty_audit(di + ci, dfam + cfam)
    hist, _ = history_contexts(); key = lambda s: (s['item'], s['color'], int(s['quantity']), s['status'])   # Amendment 0: descriptive overlap
    res['context_overlap_any_earlier_file'] = {n: sum(key(s) in hist for s in v if s['cond'] == 'ID') for n, v in (('dev30', dev), ('conf30', conf), ('test30', test))}
    # prefix audit (each model): pre-slot prefixes of the editors' training worlds vs the scenes
    res['prefix'] = {}
    for m, e in engs.items():
        trp = set()
        for w in tw:
            sc = dict(w, item=w['object'], family=ID_FAMILY); p = slot_pos(e, sc); trp.add(pre_slot(e, sc, p))
        out = dict(train_prefixes=len(trp))
        for name, v in (('dev30', dev), ('conf30', conf), ('test30', test)):
            by = {}
            for s in v:
                p = slot_pos(e, s); k = by.setdefault(s['cond'], dict(scenes=0, prefixes=set(), seen=set(), pos=set()))
                pre = pre_slot(e, s, p); k['scenes'] += 1; k['prefixes'].add(pre); k['pos'].add(p)
                if pre in trp: k['seen'].add(pre)
            out[name] = {c: dict(scenes=k['scenes'], prefixes=len(k['prefixes']), seen_in_train=len(k['seen']), slot_positions=sorted(k['pos'])) for c, k in by.items()}
        res['prefix'][m] = out
        for name in ('conf30', 'dev30'):
            o = out[name]; assert o['ID']['seen_in_train'] == o['ID']['prefixes'], (m, name)
            for c in ('new_item', 'new_template', 'both_new'): assert o[c]['seen_in_train'] == 0, (m, name, c)
    res['sha256'] = {n: sha(scene_file(n)) for n in ('dev30', 'conf30', 'test30')}; res['counts'] = dict(dev30=len(dev), conf30=len(conf), test30=len(test))
    res['examples'] = {c: render(next(s for s in conf if s['cond'] == c), 0) for c in CONDS}
    dump(R30 / 'results/prep30_scenes.json', res); print('scenes', json.dumps(dict(counts=res['counts'], repl=log, novelty=res['novelty']['passes']))[:600], flush=True)


# ---------------------------------------------------------------- editors (frozen) and their hashes
def editor_records(model):
    if model == 'qwen3_32b':
        p = a29.e1prep(model)['domains'][D]; fits = R27 / f'local/e1_{model}_{D}_fits.pt'; base = R27
    else:
        p = read(R29 / f'results/a2_prep_{model}.json')['domains'][D]; fits = R29 / f'local/a2_{model}_{D}_fits.pt'; base = R29
    assert p['layer'] == LAYER[model], (model, p['layer'])
    recs = {'fits': dict(path=str(fits.relative_to(REPO)), sha256=sha(fits), recorded=p['fits_sha256'])}
    for k, e in p['editors'].items():
        if k.startswith('C1P'): continue
        f = base / e['path']; recs[k] = dict(path=str(f.relative_to(REPO)), sha256=sha(f), recorded=e['sha256'], updates=e['updates'], admitted=e['admitted'])
    for k, r in recs.items(): assert r['sha256'] == r['recorded'], (model, k)
    return recs


def editors(model):
    """{name: (plus_fn, minus_fn)}: S-RRR-6, S-RRR-5, C1_s*, C3U4_s* (frozen)."""
    return a29.cells(model, D, 'A' if model == 'qwen3_32b' else 'A2')


# ---------------------------------------------------------------- dev gates (PLAN section 2)
def controls(eng, scs, pos, X, layer, tasks=TASKS5):
    x0 = [s['start_state'] for s in scs]; x1 = [(x + 1) % N for x in x0]; ar = torch.arange(len(scs))
    return dict(unedited=eval_tasks(eng, scs, x0, x0, x0, tasks=tasks),
                true_target=eval_tasks(eng, scs, x1, x1, x0, tasks=tasks),
                refill=eval_tasks(eng, scs, x0, x0, x0, pos, layer, X[ar, torch.tensor(x0)], tasks=tasks),
                transplant=eval_tasks(eng, scs, x0, x1, x0, pos, layer, X[ar, torch.tensor(x1)], tasks=tasks))


def rates(recs):
    out = {t: float(okv(recs, t).mean()) for t in recs}
    if 'LKA' in recs: out['joint'] = float((okv(recs, 'LKA') & okv(recs, 'LKB')).mean()); out['M'] = float(m_of(recs).mean())
    return out


def gate_pass(r):
    u, t, tr = r['unedited'], r['true_target'], r['transplant']
    return bool(u['COPY'] >= GATE['COPY'] and u['joint'] >= GATE['joint'] and t['COPY'] >= GATE['COPY'] and t['joint'] >= GATE['joint']
                and tr['COPY'] >= GATE['tr_COPY'] and tr['joint'] >= GATE['tr_joint'])


def part_gate(model):
    eng = A29Engine(model); layer = LAYER[model]; t0 = time.time(); res = dict(model=model, layer=layer, thresholds=GATE, editors=editor_records(model), conds={})
    dev = scenes('dev30'); res['scenes_sha256'] = sha(scene_file('dev30'))
    for c in CONDS:
        scs = [s for s in dev if s['cond'] == c]; pos = [slot_pos(eng, s) for s in scs]; X = clean_codes(eng, scs, pos, layer)
        r = {k: rates(v) for k, v in controls(eng, scs, pos, X, layer).items()}
        # editors at step 1 on dev (descriptive; nothing is chosen from it)
        ed = {}
        for name, (fp, _) in editors(model).items():
            x0 = [s['start_state'] for s in scs]; V = fp('plus', X[torch.arange(len(scs)), torch.tensor(x0)])
            ed[name] = rates(eval_tasks(eng, scs, x0, [(x + 1) % N for x in x0], x0, pos, layer, V))
        res['conds'][c] = dict(n=len(scs), controls=r, passes=gate_pass(r), editors_step1=ed)
        print('gate', model, c, json.dumps({k: {t: round(v, 3) for t, v in x.items()} for k, x in r.items()}), gate_pass(r), flush=True)
        dump(R30 / f'results/prep30_gate_{model}.json', res)
    res['resources'] = eng.resources(); res['seconds'] = time.time() - t0; dump(R30 / f'results/prep30_gate_{model}.json', res)


def lat_file(model, name): return R30 / f'local/{model}_{name}_codes.pt'


def part_encode(model):
    eng = A29Engine(model); layer = LAYER[model]; out = {}
    for name in (('conf30', 'test30') if model == 'gemma' else ('conf30',)):
        scs = scenes(name); pos = [slot_pos(eng, s) for s in scs]; assert all(p is not None for p in pos)
        X = clean_codes(eng, scs, pos, layer); f = lat_file(model, name); f.parent.mkdir(parents=True, exist_ok=True)
        save(f, dict(codes=X.float(), pos=pos, scene_ids=[s['scene_id'] for s in scs], layer=layer, scenes_sha256=sha(scene_file(name))))
        out[name] = dict(path=str(f.relative_to(R30)), sha256=sha(f), n=len(scs))
    dump(R30 / f'results/prep30_encode_{model}.json', out); print('encode', model, json.dumps(out), flush=True)


def main():
    require_slurm(); ap = argparse.ArgumentParser(); ap.add_argument('--part', required=True); ap.add_argument('--model'); a = ap.parse_args()
    if a.part == 'scenes': part_scenes()
    elif a.part == 'gate': part_gate(a.model)
    elif a.part == 'encode': part_encode(a.model)
    else: raise SystemExit(a.part)


if __name__ == '__main__':
    main()
