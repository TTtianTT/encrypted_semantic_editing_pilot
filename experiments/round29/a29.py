"""Unit A (PLAN.md section 2): cross-task state reuse. --model gemma|qwen3_32b|gemma3_12b --domains weekday[+month] --part gate|run|analyze.
gate (GPU, before the lock): confirm29 worlds (made once), code-letter tokenizer check, slot positions and the seven-prompt token check on
  dev and confirm29, dev gate (unedited / oracle x -> x+1 / in-place refill; all seven tasks), the task rule of PLAN 2.4, confirm29 slot
  latents at the layer (encoded only, never decoded here). results/a29_gate_<model>.json, local/a29_<model>_<d>_confirm29.pt.
run (GPU, after protocol_A.json): controls and editor cells on confirm29 (PLAN 2.3), then analyze. results/a29_run_<model>.json.gz.
analyze: PLAN 2.5-2.7 -> results/a29_verdicts_<model>.json."""
import gzip
from lib29 import *

LOCK = R29 / 'protocol_A.json'
GATE = {'COPY': .95, 'joint': .90, 'oracle_COPY': .95, 'oracle_joint': .80}      # PLAN 2.4, fixed before the first dev evaluation


def locked(): return LOCK.exists() and read(LOCK).get('locked') is True


def e1prep(model): return read(R27 / f'results/e1_prep_{model}.json')


def l27(model, d, sp): return load(R27 / f'local/e1_{model}_{d}_{sp}.pt')


def lconf(model, d, var="A"): return R29 / (f"local/a29_{model}_{d}_{CONF}.pt" if var == "A" else f"local/a2_{model}_{d}_{CONF}.pt")


def joint(recs, tasks):
    return rate([all(recs[t][i]['ok'] for t in tasks) for i in range(len(recs[tasks[0]]))])


def eval_tasks(eng, d, ws, prompt_states, targets, x0s, pos=None, layer=None, V=None, tasks=TASKS):
    """decode tasks for prompts of prompt_states (optionally patched with V); parse against targets / sources. {task: [record]}."""
    out = {}
    for t in tasks:
        o = gen29(eng, d, t, ws, prompt_states, pos, layer, V)
        out[t] = [parse_out(t, oo, w, d, tg, x0) | dict(text=oo['text']) for oo, w, tg, x0 in zip(o, ws, targets, x0s)]
    return out


def summary(recs):
    s = {t: rate([r['ok'] for r in v]) for t, v in recs.items()}
    if all(t in recs for t in LK): s['joint_LK'] = joint(recs, LK)
    if all(t in recs for t in SHIFT): s['joint_P2M2'] = joint(recs, SHIFT)
    return s


def part_gate(model, doms):
    eng = A29Engine(model); t0 = time.time(); of = R29 / f'results/a29_gate_{model}.json'; prep = e1prep(model)
    res = read(of) if of.exists() else dict(model=model, revision=eng.revision, codes=code_check(eng.tok), thresholds=GATE, domains={},
                                            prompt_examples={t: content29(t, worlds5('weekday', 'dev')[0], 0, 'weekday') for t in TASKS})
    for d in doms:
        if res['domains'].get(d, {}).get('done'): continue
        r = res['domains'][d] = dict(); layer = prep['domains'][d]['layer']; N = len(S.states(d)); make_worlds(d)
        Ld = l27(model, d, 'dev'); wmap = {w['world_id']: w for w in worlds5(d, 'dev')}; wd = [wmap[i] for i in Ld['world_ids']]; pd = Ld['pos']; Xd = Ld['latents']
        wc = worlds29(d, CONF); pc = lib27d.positions(eng, d, wc); r['excluded_confirm29'] = [w['world_id'] for w, p in zip(wc, pc) if p is None]
        wc = [w for w, p in zip(wc, pc) if p is not None]; pc = [p for p in pc if p is not None]
        r['token_check'] = dict(dev=token_check29(eng, d, wd, pd), confirm29=token_check29(eng, d, wc, pc)); print('A29 token check', model, d, json.dumps(r['token_check'])[:400], flush=True)
        pairs = [(i, x) for x in range(N) for i in range(len(wd))]; W = [wd[i] for i, _ in pairs]; X = [x for _, x in pairs]; P = [pd[i] for i, _ in pairs]
        Xp = [(x + 1) % N for x in X]
        recs = dict(unedited=eval_tasks(eng, d, W, X, X, X),
                    oracle=eval_tasks(eng, d, W, X, Xp, X, P, layer, torch.stack([Xd[i, (x + 1) % N] for i, x in pairs])),
                    refill=eval_tasks(eng, d, W, X, X, X, P, layer, torch.stack([Xd[i, x] for i, x in pairs])))
        r['gate'] = {k: summary(v) for k, v in recs.items()}
        r['examples'] = {k: {t: [x['text'] for x in v[t][:4]] for t in TASKS} for k, v in recs.items()}
        r['classes'] = {k: {t: dict(__import__('collections').Counter(x['cls'] for x in v[t])) for t in TASKS} for k, v in recs.items()}
        g = r['gate']; pas = lambda j: (g['unedited']['COPY']['rate'] >= GATE['COPY'] and g['unedited'][j]['rate'] >= GATE['joint'] and
                                        g['oracle']['COPY']['rate'] >= GATE['oracle_COPY'] and g['oracle'][j]['rate'] >= GATE['oracle_joint'])
        r['passes'] = dict(LK=pas('joint_LK'), P2M2=pas('joint_P2M2'),
                           base_LK=g['unedited']['COPY']['rate'] >= GATE['COPY'] and g['unedited']['joint_LK']['rate'] >= GATE['joint'])
        r['task'] = 'LK' if r['passes']['LK'] else 'P2M2' if r['passes']['P2M2'] else None
        r['task_rule'] = 'PLAN 2.4: LK if G-base and G-oracle pass; else P2/M2 with the same thresholds; else not evaluable (descriptive)'
        if r['passes']['base_LK'] and not r['passes']['LK']: r['note'] = 'G-base passes, G-oracle fails: single-slot application boundary (PLAN 2.4)'
        print('A29 gate', model, d, json.dumps({k: {t: round(v[t]['rate'], 3) for t in v} for k, v in g.items()}), r['passes'], r['task'], flush=True)
        Xc = lib27d.latents_at(eng, 'COPY', d, wc, pc, [layer])[layer]
        save(lconf(model, d), dict(latents=Xc, pos=pc, world_ids=[w['world_id'] for w in wc], layer=layer))
        r |= dict(layer=layer, confirm29_latents_sha256=sha(lconf(model, d)), worlds_sha256=sha(wfile29(d)), done=True); dump(of, res)
    res['resources'] = eng.resources(); res['seconds'] = res.get('seconds', 0) + time.time() - t0; dump(of, res)


# ---------------------------------------------------------------- Amendment 1 (PLAN 7): dev layer sweep, A' prep
SWEEP = {'gemma': list(range(1, 13)) + [14, 16, 18], 'qwen3_32b': list(range(2, 29, 2)), 'gemma3_12b': list(range(2, 19, 2))}


def part_sweep(model, doms):
    """dev oracle patch (slot <- clean latent of x+1) at every sweep layer; COPY PREV NEXT LKA LKB; l' by PLAN 7.3."""
    of = R29 / f'results/a29_gate_{model}.json'; res = read(of); eng = A29Engine(model); t0 = time.time()
    for d in doms:
        r = res['domains'][d]
        if 'sweep' in r and r['sweep'].get('done'): continue
        if r['passes']['LK'] or not r['passes']['base_LK']: continue
        N = len(S.states(d)); Ld = l27(model, d, 'dev'); wmap = {w['world_id']: w for w in worlds5(d, 'dev')}; wd = [wmap[i] for i in Ld['world_ids']]; pd = Ld['pos']
        lays = SWEEP[model]; Xs = lib27d.latents_at(eng, 'COPY', d, wd, pd, lays)
        pairs = [(i, x) for x in range(N) for i in range(len(wd))]; W = [wd[i] for i, _ in pairs]; X = [x for _, x in pairs]; P = [pd[i] for i, _ in pairs]; Xp = [(x + 1) % N for x in X]
        sw = r['sweep'] = dict(layers=lays, by_layer={})
        for l in lays:
            rec = eval_tasks(eng, d, W, X, Xp, X, P, l, torch.stack([Xs[l][i, (x + 1) % N] for i, x in pairs]), tasks=TASKS[:5])
            s = summary(rec); cls = {t: dict(__import__('collections').Counter(x['cls'] for x in rec[t])) for t in LK}
            sw['by_layer'][l] = dict(rates={t: v['rate'] for t, v in s.items()}, classes=cls,
                                     passes=s['COPY']['rate'] >= GATE['oracle_COPY'] and s['joint_LK']['rate'] >= GATE['oracle_joint'] and s['PREV']['rate'] >= .90)
            print('A29 sweep', model, d, l, json.dumps({t: round(v['rate'], 3) for t, v in s.items()}), json.dumps(cls), flush=True); dump(of, res)
        ok = [l for l in lays if l < r['layer'] and sw['by_layer'][l]['passes']]
        r['l_prime'] = max(ok) if ok else None; sw['rule'] = "PLAN 7.3: deepest sweep layer < l_v with oracle COPY >= .95, joint LK >= .80, PREV >= .90"; sw['done'] = True
        print('A29 l_prime', model, d, r['l_prime'], flush=True); dump(of, res)
    res['seconds_sweep'] = res.get('seconds_sweep', 0) + time.time() - t0; dump(of, res)


def lfile2(model, d, sp): return R29 / f'local/a2_{model}_{d}_{sp}.pt'


def part_prep2(model, doms):
    """A' (PLAN 7.3) at l': train / dev / confirm29 latents, S-RRR refits, C1 and C3-U4 retrained (round-27 recipe, COPY prompts only)."""
    gate = read(R29 / f'results/a29_gate_{model}.json'); eng = A29Engine(model); eng.set('COPY', 'weekday'); t0 = time.time(); of = R29 / f'results/a2_prep_{model}.json'
    res = read(of) if of.exists() else dict(model=model, domains={})
    for d in doms:
        lp = gate['domains'][d].get('l_prime')
        if lp is None or res['domains'].get(d, {}).get('done'): continue
        r = res['domains'][d] = dict(layer=lp); N = len(S.states(d)); W, P, X = {}, {}, {}; eng.set('COPY', d)
        for sp in ('train', 'dev'):
            L = l27(model, d, sp); wmap = {w['world_id']: w for w in worlds5(d, sp)}; W[sp] = [wmap[i] for i in L['world_ids']]; P[sp] = L['pos']
        Lc = load(lconf(model, d)); wmap = {w['world_id']: w for w in worlds29(d, CONF)}; W[CONF] = [wmap[i] for i in Lc['world_ids']]; P[CONF] = Lc['pos']
        for sp in ('train', 'dev', CONF):
            X[sp] = lib27d.latents_at(eng, 'COPY', d, W[sp], P[sp], [lp])[lp]
            save(lfile2(model, d, sp), dict(latents=X[sp], pos=P[sp], world_ids=[w['world_id'] for w in W[sp]], layer=lp))
        r['latents_sha256'] = {sp: sha(lfile2(model, d, sp)) for sp in X}
        fits, info = fit_srrr_X(X['train'], {op: next_idx(d, op) for op in ('plus', 'minus')}, [N - 1, N - 2])
        save(lfile2(model, d, 'fits'), dict(fits=fits, ranks=[N - 1, N - 2], layer=lp)); r['fits_sha256'] = sha(lfile2(model, d, 'fits'))
        r['srrr_dev_single'] = {N - k: DP.single(eng, d, W['dev'], P['dev'], X['dev'], lp, DP.lin(fits['plus', N - k]), ops=('plus',))['rate'] for k in (1, 2)}
        r['editors'] = {}; dump(of, res)
        for v, upd in (('C1', 600), ('C3U4', 1200)):
            for s in lib27d.SEEDS[model]:
                def run(u):
                    ed, hist = DP.train_editor(eng, d, W['train'], P['train'], X['train'], lp, s, v == 'C3U4', u); step = lib27d.step_of(ed)
                    dv = DP.chain_rate(eng, d, W['dev'], P['dev'], X['dev'], lp, step, ['plus'] * 4) if v == 'C3U4' else DP.single(eng, d, W['dev'], P['dev'], X['dev'], lp, step)
                    f = R29 / f'local/a2_{model}_{v}_{d}_s{s}_u{u}.pt'; save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, seed=s, layer=lp, variant=v, updates=u, dev=dv))
                    write(R29 / f'results/train29/a2_{model}_{v}_{d}_s{s}_u{u}.jsonl', hist); return dv, f
                t1 = time.time(); dv, f = run(upd); rec = dict(updates=upd, dev=dv, admitted=dv['rate'] >= .90)
                if not rec['admitted']: dv2, f = run(2 * upd); rec = dict(updates=2 * upd, dev=dv2, first=dv, admitted=dv2['rate'] >= .90, note=None if dv2['rate'] >= .90 else 'cannot learn')
                rec |= dict(path=str(f.relative_to(R29)), sha256=sha(f), seconds=time.time() - t1); r['editors'][f'{v}/s{s}'] = rec
                print('A2 editor', model, d, v, s, rec['updates'], round(rec['dev']['rate'], 3), rec['admitted'], round(rec['seconds']), flush=True); dump(of, res)
        r['done'] = True; dump(of, res)
    res['resources'] = eng.resources(); res['seconds'] = res.get('seconds', 0) + time.time() - t0; dump(of, res)


def cells_a2(model, d):
    N = len(S.states(d)); F = load(lfile2(model, d, 'fits')); out = {}
    for rk in (N - 1, N - 2): out[f'SRRR{rk}'] = (DP.lin(F['fits']['plus', rk]), DP.lin(F['fits']['minus', rk]))
    for key, e in read(R29 / f'results/a2_prep_{model}.json')['domains'][d]['editors'].items():
        v, s = key.split('/'); st = lib27d.load_step(R29 / e['path']); out[f'{v}_{s}'] = (st, st)
    return out


# ---------------------------------------------------------------- run (after the lock)
def cells(model, d, var="A"):
    """S-RRR-(N-1), S-RRR-(N-2) and the trained C1 / C3-U4 editors (round 27), as step functions (op, V) -> V. var A2: the layer-l' refits / retrained editors (results/a2_prep_<model>.json)."""
    if var == "A2": return cells_a2(model, d)
    N = len(S.states(d)); F = load(R27 / f"local/e1_{model}_{d}_fits.pt"); out = {}
    for rk in (N - 1, N - 2): fp, fm = DP.lin(F['fits']['plus', rk]), DP.lin(F['fits']['minus', rk]); out[f'SRRR{rk}'] = (fp, fm)
    for key, e in e1prep(model)['domains'][d]['editors'].items():
        v, s = key.split('/')
        if v == 'C1P': continue
        st = lib27d.load_step(R27 / e['path']); out[f'{v}_{s}'] = (st, st)
    return out


def chain(eng, d, ws, pos, X, layer, fns, op, n_steps, tasks_all, tasks_first):
    x0 = [w['start_state'] for w in ws]; st = list(x0); V = torch.stack([X[i, s] for i, s in enumerate(x0)]).double(); fn = fns[0 if op == 'plus' else 1]; steps = []
    for k in range(n_steps):
        st = [S.advance(d, s, op) for s in st]; V = fn(op, V)
        steps.append(dict(states=list(st), recs=eval_tasks(eng, d, ws, x0, st, x0, pos, layer, V, tasks_first if k == 0 else tasks_all)))
    return steps


def strip(steps):
    return steps          # every per-world record is kept, with its decoded text (raw results)


def part_run(model, doms, editors_fn=None, tag=None, lock=None, minus_full=False, var="A"):
    lock = lock or LOCK; assert lock.exists() and read(lock).get('locked') is True, f'confirmation decodes only after {lock.name}'; lk = read(lock)
    gate = read(R29 / f'results/a29_gate_{model}.json'); eng = A29Engine(model); t0 = time.time(); tag = tag or model
    f = R29 / f'results/a29_run_{tag}.json.gz'; out = json.load(gzip.open(f, 'rt')) if f.exists() else {}
    for d in doms:
        g = gate["domains"][d]; layer = g["layer"] if var == "A" else g["l_prime"]; N = len(S.states(d)); L = load(lconf(model, d, var)); X = L['latents']; pos = L['pos']
        assert sha(lconf(model, d, var)) == lk['data'][model][d]['confirm29_latents_sha256'] and sha(wfile29(d)) == lk['data'][model][d]['worlds_sha256']
        wmap = {w['world_id']: w for w in worlds29(d, CONF)}; ws = [wmap[i] for i in L['world_ids']]; x0 = [w['start_state'] for w in ws]
        def save_():
            with gzip.open(f, "wt") as g: json.dump(out, g)
        if editors_fn is None:
            ctl = {'unedited': (x0, x0, None), 'refill': (x0, x0, X[torch.arange(len(ws)), torch.tensor(x0)]),
                   'true_plus': ([(s + 1) % N for s in x0], [(s + 1) % N for s in x0], None), 'true_minus': ([(s - 1) % N for s in x0], [(s - 1) % N for s in x0], None),
                   'oracle_minus1': (x0, [(s - 1) % N for s in x0], X[torch.arange(len(ws)), torch.tensor([(s - 1) % N for s in x0])])}
            for name, (ps, tg, V) in ctl.items():
                key = f'{d}/control/{name}'
                if key in out: continue
                out[key] = dict(states=tg, recs=eval_tasks(eng, d, ws, ps, tg, x0, pos if V is not None else None, layer if V is not None else None, V))
                save_(); print('A29 control', model, key, json.dumps({t: round(v['rate'], 3) for t, v in summary(out[key]['recs']).items()}), flush=True)
            key = f'{d}/oracle/plus'
            if key not in out:
                steps = []
                for k in range(1, 2 * N + 1):
                    tg = [(s + k) % N for s in x0]; V = X[torch.arange(len(ws)), torch.tensor(tg)]
                    steps.append(dict(states=tg, recs=eval_tasks(eng, d, ws, x0, tg, x0, pos, layer, V, TASKS if k == 1 else TASKS[:5])))
                out[key] = dict(world_ids=L['world_ids'], start=x0, steps=strip(steps)); save_(); print('A29 oracle plus done', model, d, flush=True)
        fns_all = editors_fn(d) if editors_fn is not None else cells(model, d, var)
        for name, fns in fns_all.items():
            for op, n in (('plus', 2 * N), ('minus', 2 * N if minus_full else 1)):
                key = f'{d}/{name}/{op}'
                if key in out: continue
                t1 = time.time(); steps = chain(eng, d, ws, pos, X, layer, fns, op, n, TASKS[:5], TASKS)
                out[key] = dict(world_ids=L['world_ids'], start=x0, steps=strip(steps)); save_()
                s1 = summary(steps[0]['recs']); print('A29 run', model, key, json.dumps({t: round(v['rate'], 3) for t, v in s1.items()}), round(time.time() - t1), flush=True)
    dump(R29 / f'results/a29_run_{tag}_complete.json', dict(model=model, cells=sorted(out), sha256=sha(f), resources=eng.resources(), seconds=time.time() - t0))


# ---------------------------------------------------------------- analysis (PLAN 2.5-2.7)
def okv(recs, t): return np.array([r['ok'] for r in recs[t]], dtype=bool)


def m1(recs): return okv(recs, 'COPY') & okv(recs, 'LKA') & okv(recs, 'LKB')


def m1_task(recs, task):
    """M1 with the gate-chosen usability task (LK: LKA and LKB; P2M2: P2 and M2 -- only at step 1 where they were decoded)."""
    if task == 'P2M2': return okv(recs, 'COPY') & okv(recs, 'P2') & okv(recs, 'M2')
    return m1(recs)


def path_measures(rec):
    """per step: rates of every decoded task, M1, Mbar (M1 at every step), J (COPY, PREV, NEXT at every step), class shares; per-world vectors."""
    steps = rec['steps']; W = len(rec['start']); mbar = np.ones(W, bool); jt = np.ones(W, bool); rt = np.ones(W, bool); out = []; vec = {}
    for k, s in enumerate(steps, 1):
        R = s['recs']; M = m1(R); mbar &= M; j3 = okv(R, 'COPY') & okv(R, 'PREV') & okv(R, 'NEXT'); jt &= j3; rt &= okv(R, 'COPY')
        e = dict(k=k, M1=float(M.mean()), Mbar=float(mbar.mean()), J=float(jt.mean()), R=float(rt.mean()), joint_LK=float((okv(R, 'LKA') & okv(R, 'LKB')).mean()))
        for t in R: e[t] = float(okv(R, t).mean()); e[f'{t}_cls'] = {c: float(np.mean([r['cls'] == c for r in R[t]])) for c in sorted({r['cls'] for r in R[t]})}
        out.append(e)
        if k == 1: vec.update(M1=M, COPY=okv(R, 'COPY'), LK=okv(R, 'LKA') & okv(R, 'LKB'), PREV=okv(R, 'PREV'), NEXT=okv(R, 'NEXT'))
    vec.update(Mbar_end=mbar.copy(), J_end=jt.copy(), R_end=rt.copy())
    return out, vec


def analyze_domain(run, d, seeds, task):
    N = len(S.states(d)); M = {}; V = {}
    for key, rec in run.items():
        dd, name, op = key.split('/')
        if dd != d or name == 'control': continue
        M[f'{name}/{op}'], V[f'{name}/{op}'] = path_measures(rec)
    ctl = {k.split('/')[2]: summary(v['recs']) | dict(M1=rate(m1(v['recs'])), counts={t: dict(__import__('collections').Counter(r['cls'] for r in v['recs'][t])) for t in v['recs']})
           for k, v in run.items() if k.startswith(f'{d}/control/')}
    a, b = f'SRRR{N - 1}/plus', f'SRRR{N - 2}/plus'; c1 = [f'C1_s{s}/plus' for s in seeds]; c3 = [f'C3U4_s{s}/plus' for s in seeds]
    m1s = lambda c: V[c]['M1'] if task != 'P2M2' else m1_task(run[f'{d}/{c}']['steps'][0]['recs'], task)
    deltas = [m1s(a).astype(float) - m1s(c).astype(float) for c in c1]; dl = [float(x.mean()) for x in deltas]; bt = boot2(deltas)
    H = {}
    H['A1'] = dict(delta_per_seed=dict(zip(seeds, dl)), boot=bt, n_ge50=sum(x >= .50 for x in dl), n_le20=sum(x <= .20 for x in dl))
    H['A1']['verdict'] = 'holds' if H['A1']['n_ge50'] >= 2 and bt['ci95'][0] > 0 else 'fails' if H['A1']['n_le20'] >= 2 else 'intermediate'
    cnt = [s for s, c in zip(seeds, c1) if V[c]['COPY'].mean() >= .90]; ok = [s for s, c in zip(seeds, c1) if s in cnt and V[c]['LK'].mean() <= .20]
    H['A2'] = dict(counted=cnt, satisfying=ok, joint_LK={s: float(V[c]['LK'].mean()) for s, c in zip(seeds, c1)}, COPY={s: float(V[c]['COPY'].mean()) for s, c in zip(seeds, c1)},
                   verdict=None if not cnt else 'holds' if len(ok) > len(cnt) / 2 else 'fails')
    H['A3'] = dict(M1_1=M[a][0]['M1'], Mbar_2N=M[a][-1]['Mbar']); H['A3']['verdict'] = 'holds' if H['A3']['M1_1'] >= .90 and H['A3']['Mbar_2N'] >= .90 else 'fails'
    H['A4'] = dict(M1_1={s: M[c][0]['M1'] for s, c in zip(seeds, c3)}); H['A4']['verdict'] = 'holds' if sum(v >= .90 for v in H['A4']['M1_1'].values()) >= 2 else 'fails'
    H['A5'] = dict(M1_1=M[b][0]['M1'], Mbar_2N=M[b][-1]['Mbar']); H['A5']['verdict'] = 'holds' if H['A5']['M1_1'] >= .90 and H['A5']['Mbar_2N'] <= .20 else 'fails'
    cf = lambda name: (V[f'{name}/plus']['LK'] & V[f'{name}/minus']['LK'])
    H['A6'] = dict(CF=float(cf(f'SRRR{N - 1}').mean())); H['A6']['verdict'] = 'holds' if H['A6']['CF'] >= .90 else 'fails'
    desc = dict(CF={n: boot1(cf(n)) for n in ['SRRR%d' % (N - 1), 'SRRR%d' % (N - 2)] + [f'C1_s{s}' for s in seeds] + [f'C3U4_s{s}' for s in seeds]})
    # auxiliary subsets (PLAN 2.5): paired COPY-correct subset and oracle-solvable subset
    orc = run[f'{d}/oracle/plus']['steps'][0]['recs']; osolv = okv(orc, 'LKA') & okv(orc, 'LKB')
    sub = {}
    for s, c in zip(seeds, c1):
        both = V[a]['COPY'] & V[c]['COPY']
        sub[f'C1_s{s}'] = dict(paired_copy_subset=int(both.sum()), M1_SRRR=float(V[a]['M1'][both].mean()) if both.any() else None, M1_C1=float(V[c]['M1'][both].mean()) if both.any() else None,
                               LK_SRRR=float(V[a]['LK'][both].mean()) if both.any() else None, LK_C1=float(V[c]['LK'][both].mean()) if both.any() else None,
                               oracle_subset=int(osolv.sum()), M1_C1_oracle_subset=float(V[c]['M1'][osolv].mean()) if osolv.any() else None)
    sub['SRRR_oracle_subset'] = float(V[a]['M1'][osolv].mean()) if osolv.any() else None
    seedagg = {name: boot2([V[f'{name}_s{s}/plus'][m].astype(float) for s in seeds]) for name in ('C1', 'C3U4') for m in ('M1',)}
    return dict(task=task, cells=M, controls=ctl, hypotheses=H, descriptive=desc, subsets=sub, seed_aggregate=seedagg)


def part_analyze(model, doms, tag=None):
    tag = tag or model; run = json.load(gzip.open(R29 / f'results/a29_run_{tag}.json.gz', 'rt')); gate = read(R29 / f'results/a29_gate_{model}.json')
    seeds = list(lib27d.SEEDS[model]); res = dict(model=model, domains={}, against_expectation=[])
    for d in doms:
        task = gate["domains"][d]["task"] if not tag.endswith("_A2") else ("LK" if gate["domains"][d].get("l_prime") is not None else None)
        if tag.endswith("_A2") and task is None: continue
        r = analyze_domain(run, d, seeds, task or 'LK'); r['evaluable'] = task is not None; res['domains'][d] = r
        for h, v in r['hypotheses'].items():
            if v['verdict'] == 'fails': res['against_expectation'].append(f'{d}/{h}')
        print('A29 verdicts', model, d, json.dumps({h: v['verdict'] for h, v in r['hypotheses'].items()}), json.dumps(r['hypotheses']['A1']['delta_per_seed']), flush=True)
    dump(R29 / f'results/a29_verdicts_{tag}.json', res)


def main():
    require_slurm(); part = sys.argv[sys.argv.index('--part') + 1]; model = sys.argv[sys.argv.index('--model') + 1]; doms = sys.argv[sys.argv.index('--domains') + 1].split('+')
    var = sys.argv[sys.argv.index('--variant') + 1] if '--variant' in sys.argv else 'A'
    tag = model if var == 'A' else f'{model}_A2'; lock = LOCK if var == 'A' else R29 / 'protocol_A2.json'
    if part == 'gate': part_gate(model, doms); part_sweep(model, doms)
    elif part == 'sweep': part_sweep(model, doms)
    elif part == 'prep2': part_prep2(model, doms)
    elif part == 'run': part_run(model, doms, tag=tag, lock=lock, var=var); part_analyze(model, doms, tag=tag)
    elif part == 'analyze': part_analyze(model, doms, tag=tag)


if __name__ == '__main__':
    main()
