"""E1 (paper/LEAD_ROUND27.md section 5, B97; second model: LEAD_ROUND28.md B101, seeds 87-89, no C1-P, rules in protocol_E1b.json): use transfer. --model gemma|qwen3_32b|gemma3_12b --domains weekday[+month] --part prep|run.
--part prep (GPU, before the lock; dev and train worlds are decoded, confirmation worlds are only encoded):
  1. worlds with a single-token slot (COPY prompt; dlib.slot_position) on train, dev and confirm7; token check of the three prompts
     (lib27d.token_check: same slot position, same ids up to and including the slot) on every world of the three splits.
  2. gate (dev, unedited, every state): COPY exact match >= 0.95 and PREV accuracy >= 0.90 (NEXT descriptive). A domain that fails stops.
  3. layer: candidates l_v, l_v - 4, l_v - 8 (lib27d.LV); oracle patch on dev (slot after l := clean latent of x+1, same world): COPY
     outputs S(x+1) >= 0.95 and PREV answers x >= 0.90; the deepest candidate passing both; none -> the domain stops (recorded).
     Also: the slot latents of the COPY and PREV prompts at the candidates (identical prefixes; max abs difference recorded).
  4. latents at l (COPY) for train, dev, confirm7; planes (lib11.gram_planes of the train latents) and the plane readout (do_sim.readout_fn);
     S-RRR fits for ranks N-1 and N-2 (lib11.fit_srrr_X, train); S_l for C1-P (lib27d.subspace).
  5. editors, seeds 84-86 (lib27d docstring): C1, C3-U4, C1-P; admission as do_prep (one retrain with twice the updates).
  results/e1_prep_<model>.json, local/e1_<model>_<d>_<split>.pt, local/e1_<model>_<d>_fits.pt, local/e1_<model>_<v>_<d>_s<seed>_u<upd>.pt.
--part run (GPU, after the lock: protocol_E1.json) for every cell (SRRR<N-1>, SRRR<N-2>, C1_s*, C3U4_s*, C1P_s*) and path (one-way plus and
  one-way minus, 2N steps) on confirm7: latent composition from the world's start (h_k = T^k(h_0)); at every step the slot after l of the
  start prompt is replaced by h_k and COPY, PREV and NEXT are decoded (greedy). Per world and step: COPY success, PREV / NEXT answer, COPY
  decoded state (dlib parser), plane readout of h_k. results/e1_run_<model>.json.gz and results/e1_run_<model>_complete.json."""
import gzip
from lib27d import *

LOCKS = {'gemma': ROOT / 'protocol_E1.json', 'qwen3_32b': ROOT / 'protocol_E1b.json', 'gemma3_12b': ROOT / 'protocol_E1b.json'}   # E1b: the second model, locked separately


def locked(model): return LOCKS[model].exists() and read(LOCKS[model]).get('locked') is True


def lfile(model, d, sp): return ROOT / f'local/e1_{model}_{d}_{sp}.pt'


def part_prep(model, doms):
    eng = E1Engine(model); t0 = time.time(); of = ROOT / f'results/e1_prep_{model}.json'
    res = read(of) if of.exists() else dict(model=model, repo=DMODELS15[model]['repo'], revision=eng.revision, L=eng.L, d=eng.d, encoding=eng.encoding,
                                            prompt_examples={k: eng.set(k, 'weekday').prompt('<S>') for k in PROMPTS}, domains={})
    for d in doms:
        if d in res['domains'] and res['domains'][d].get('done'): continue
        r = res['domains'][d] = dict(); W, P = {}, {}
        for sp in ('train', 'dev', CONF1):
            ws = worlds5(d, sp); ps = positions(eng, d, ws); W[sp] = [w for w, p in zip(ws, ps) if p is not None]; P[sp] = [p for p in ps if p is not None]
            r.setdefault('excluded', {})[sp] = [w['world_id'] for w, p in zip(ws, ps) if p is None]
            r.setdefault('token_check', {})[sp] = token_check(eng, d, W[sp])
        print('E1 token check', model, d, json.dumps(r['token_check']), flush=True)
        r['gate'] = gate(eng, d, W['dev'], P['dev']); print('E1 gate', model, d, r['gate']['COPY']['rate'], r['gate']['PREV']['rate'], r['gate']['NEXT']['rate'], json.dumps(r['gate']['examples'])[:600], flush=True)
        dump(of, res)
        if not (r['gate']['passes'] and all(t['passes'] for t in r['token_check'].values())):
            r['stopped'] = 'gate or token check'; r['done'] = True; dump(of, res); continue
        cands = [LV[model], LV[model] - 4, LV[model] - 8]
        Xc = latents_at(eng, 'COPY', d, W['dev'], P['dev'], cands); Xp = latents_at(eng, 'PREV', d, W['dev'], P['dev'], cands)
        r['copy_prev_latent_maxabs'] = {l: float((Xc[l] - Xp[l]).abs().max()) for l in cands}
        r['oracle'] = {}
        for l in cands:
            r['oracle'][l] = oracle(eng, d, W['dev'], P['dev'], Xc[l], l); print('E1 oracle', model, d, l, r['oracle'][l]['COPY']['rate'], r['oracle'][l]['PREV']['rate'], flush=True)
        ok = [l for l in cands if r['oracle'][l]['passes']]
        if not ok:
            r['stopped'] = 'no candidate layer passes the oracle patch'; r['done'] = True; dump(of, res); continue
        layer = max(ok); r['layer'] = layer; r['layer_rule'] = 'deepest of l_v, l_v-4, l_v-8 passing both oracle checks'
        X = {sp: latents_at(eng, 'COPY', d, W[sp], P[sp], [layer])[layer] for sp in ('train', 'dev', CONF1)}
        for sp, x in X.items(): save(lfile(model, d, sp), dict(latents=x, pos=P[sp], world_ids=[w['world_id'] for w in W[sp]], layer=layer))
        N = len(S.states(d)); Pl = gram_planes(cbar_of(X['train'])); Q, qi = subspace(X['train'])
        fits, info = fit_srrr_X(X['train'], {op: next_idx(d, op) for op in ('plus', 'minus')}, [N - 1, N - 2])
        save(lfile(model, d, 'fits'), dict(fits=fits, planes=Pl, Q=Q, ranks=[N - 1, N - 2])); r['S_l'] = qi
        r['latents_sha256'] = {sp: sha(lfile(model, d, sp)) for sp in X}; r['fits_sha256'] = sha(lfile(model, d, 'fits'))
        r['srrr_dev_single_plus'] = {N - k: DP.single(eng, d, W['dev'], P['dev'], X['dev'], layer, DP.lin(fits['plus', N - k]), ops=('plus',))['rate'] for k in (1, 2)}
        r['editors'] = {}; dump(of, res)
        for v, upd in VARIANTS[model]:
            for s in SEEDS[model]:
                def run(u):
                    if v == 'C1P': ed, hist = train_editor_p(eng, d, W['train'], P['train'], X['train'], layer, s, u, Q); step = step_of(ed, Q)
                    else: ed, hist = DP.train_editor(eng, d, W['train'], P['train'], X['train'], layer, s, v == 'C3U4', u); step = step_of(ed)
                    dv = DP.chain_rate(eng, d, W['dev'], P['dev'], X['dev'], layer, step, ['plus'] * 4) if v == 'C3U4' else DP.single(eng, d, W['dev'], P['dev'], X['dev'], layer, step)
                    f = ROOT / f'local/e1_{model}_{v}_{d}_s{s}_u{u}.pt'; save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, seed=s, layer=layer, variant=v, updates=u, dev=dv))
                    write(f'results/train27/e1/{model}_{v}_{d}_s{s}_u{u}.jsonl', hist); return dv, f
                t1 = time.time(); dv, f = run(upd); rec = dict(updates=upd, dev=dv, admitted=dv['rate'] >= .90)
                if not rec['admitted']: dv2, f = run(2 * upd); rec = dict(updates=2 * upd, dev=dv2, first=dv, admitted=dv2['rate'] >= .90, note=None if dv2['rate'] >= .90 else 'cannot learn')
                rec |= dict(path=str(f.relative_to(ROOT)), sha256=sha(f), seconds=time.time() - t1); r['editors'][f'{v}/s{s}'] = rec
                print('E1 editor', model, d, v, s, rec['updates'], round(rec['dev']['rate'], 3), rec['admitted'], round(rec['seconds']), flush=True); dump(of, res)
        r['done'] = True; dump(of, res)
    res['resources'] = eng.resources(); res['seconds'] = res.get('seconds', 0) + time.time() - t0; dump(of, res)


def cells_of(model, d, r):
    N = len(S.states(d)); F = load(lfile(model, d, 'fits')); out = {}
    for rk in (N - 1, N - 2): out[f'SRRR{rk}'] = DP.lin(F['fits']['plus', rk]), DP.lin(F['fits']['minus', rk])
    for key, e in r['editors'].items():
        v, s = key.split('/'); st = load_step(ROOT / e['path'], F['Q'] if v == 'C1P' else None); out[f'{v}_{s}'] = st, st
    return out


@torch.no_grad()
def run_path(eng, d, ws, pos, X, layer, stepfns, op, n_steps, rd, bs=48):
    st0 = [w['start_state'] for w in ws]; st = list(st0); V = torch.stack([X[i, s] for i, s in enumerate(st)]).double(); fn = stepfns[0 if op == 'plus' else 1]
    rec = dict(world_ids=[w['world_id'] for w in ws], start=st0, states=[], copy_ok=[], copy_state=[], prev=[], next=[], readout=[])
    for k in range(n_steps):
        st = [S.advance(d, s, op) for s in st]; V = fn(op, V)
        oc = gen(eng, 'COPY', d, ws, st0, pos, layer, V, bs); op_ = gen(eng, 'PREV', d, ws, st0, pos, layer, V, bs); on = gen(eng, 'NEXT', d, ws, st0, pos, layer, V, bs)
        rec['states'].append(list(st)); rec['copy_ok'].append([bool(dlib.success(o, w, s, d)) for o, w, s in zip(oc, ws, st)])
        rec['copy_state'].append([Ev.parse_state(o['text'], d)[0] for o in oc]); rec['prev'].append([answer(o['text'], d) for o in op_]); rec['next'].append([answer(o['text'], d) for o in on])
        rec['readout'].append(rd(V))
        if k == 0: rec['examples_step1'] = dict(COPY=[o['text'] for o in oc[:3]], PREV=[o['text'] for o in op_[:3]], NEXT=[o['text'] for o in on[:3]])
    return rec


def part_run(model, doms):
    assert locked(model), f'E1: confirmation chains only after the lock ({LOCKS[model].name})'; lk = read(LOCKS[model])
    prep = read(ROOT / f'results/e1_prep_{model}.json'); eng = E1Engine(model); t0 = time.time(); f = ROOT / f'results/e1_run_{model}.json.gz'
    out = json.load(gzip.open(f, 'rt')) if f.exists() else {}
    for d in doms:
        r = prep['domains'][d]
        if r.get('stopped'): continue
        layer = r['layer']; L = load(lfile(model, d, CONF1)); X = L['latents']; pos = L['pos']; wmap = {w['world_id']: w for w in worlds5(d, CONF1)}; ws = [wmap[i] for i in L['world_ids']]
        assert sha(lfile(model, d, CONF1)) == lk['models'][model][d]['latents_sha256'][CONF1]
        Xtr = load(lfile(model, d, 'train'))['latents']; F = load(lfile(model, d, 'fits')); rd, _ = readout_fn(Xtr, X, F['planes'], d); N = len(S.states(d))
        for name, fns in cells_of(model, d, r).items():
            for op in ('plus', 'minus'):
                key = f'{d}/{name}/{op}'
                if key in out: continue
                t1 = time.time(); out[key] = run_path(eng, d, ws, pos, X, layer, fns, op, 2 * N, rd)
                ok = out[key]['copy_ok']; tr = [all(ok[j][i] for j in range(len(ok))) for i in range(len(ws))]
                u1 = np.mean([a == pred_of(d, s) for a, s in zip(out[key]['prev'][0], out[key]['states'][0])])
                print('E1 run', model, key, 'R_2N', round(float(np.mean(tr)), 3), 'U_1', round(float(u1), 3), round(time.time() - t1), flush=True)
                with gzip.open(f, 'wt') as g: json.dump(out, g)
    dump(ROOT / f'results/e1_run_{model}_complete.json', dict(model=model, cells=sorted(out), sha256=sha(f), resources=eng.resources(), seconds=time.time() - t0))


def path_metrics(rec, d, op):
    """per step k: R_k (COPY trajectory), U_k (PREV = pred(x0 +- k)), source / echo / other shares, U trajectory, NEXT accuracy, readout
    agreement with the COPY-decoded state; D at step 1; per-world agreement of U_k with R_k."""
    W = len(rec['world_ids']); T = len(rec['copy_ok']); x0 = rec['start']; out = []; traj = [True] * W; utraj = [True] * W
    for k in range(T):
        st = rec['states'][k]; traj = [a and b for a, b in zip(traj, rec['copy_ok'][k])]; pv = rec['prev'][k]
        u = [a == pred_of(d, s) for a, s in zip(pv, st)]; utraj = [a and b for a, b in zip(utraj, u)]
        src = [a == pred_of(d, s0) for a, s0 in zip(pv, x0)]; echo = [a == s for a, s in zip(pv, st)]
        oth = [not (a or b or c) for a, b, c in zip(u, src, echo)]
        nx = [a == S.advance(d, s, 'plus') for a, s in zip(rec['next'][k], st)]
        out.append(dict(k=k + 1, R=float(np.mean(traj)), U=float(np.mean(u)), U_traj=float(np.mean(utraj)), source=float(np.mean(src)), echo=float(np.mean(echo)),
                        other=float(np.mean(oth)), none=float(np.mean([a is None for a in pv])), next_acc=float(np.mean(nx)), copy_step=float(np.mean(rec['copy_ok'][k])),
                        agree_U_R=float(np.mean([a == b for a, b in zip(u, traj)])), state_is_source=bool(all(pred_of(d, s) == pred_of(d, s0) for s, s0 in zip(st, x0)))))
    p1 = [(c, r) for c, r in zip(rec['copy_state'][0], rec['readout'][0]) if c is not None]
    D = float(np.mean([c != r for c, r in p1])) if p1 else None
    return dict(steps=out, D=D, step1_parsable=len(p1), R1=out[0]['R'], R2=out[1]['R'], R2N=out[-1]['R'], U1=out[0]['U'], U2N=out[-1]['U'], U2Nm1=out[-2]['U'], U2N_traj=out[-1]['U_traj'])


def part_analyze(model, doms):
    run = json.load(gzip.open(ROOT / f'results/e1_run_{model}.json.gz', 'rt')); lk = read(LOCKS[model]); res = dict(model=model, cells={}, verdicts={}, against_expectation=[])
    for d in doms:
        N = len(S.states(d)); M = {}
        for key, rec in run.items():
            dd, name, op = key.split('/')
            if dd == d: M[f'{name}/{op}'] = path_metrics(rec, d, op)
        res['cells'][d] = M; V = {}
        a = M[f'SRRR{N - 1}/plus']; V['U1'] = dict(holds=a['U1'] >= .90 and a['U2N'] >= .90, U1=a['U1'], U2N=a['U2N'])
        b = M[f'SRRR{N - 2}/plus']; V['U5'] = dict(holds=b['U2N'] <= .20, U2N=b['U2N'], U2Nm1=b['U2Nm1'], U2N_traj=b['U2N_traj'])
        c1 = {s: M[f'C1_s{s}/plus'] for s in E1_SEEDS}; cnt = {s: v for s, v in c1.items() if v['R1'] >= .90}; ok = sum(v['U1'] <= .20 for v in cnt.values())
        V['U2'] = dict(holds=(ok > len(cnt) / 2) if cnt else None, counted=len(cnt), satisfying=ok, U1={s: v['U1'] for s, v in c1.items()}, R1={s: v['R1'] for s, v in c1.items()},
                       wrong_step1={s: dict(source=v['steps'][0]['source'], echo=v['steps'][0]['echo'], other=v['steps'][0]['other']) for s, v in c1.items()})
        c3 = {s: M[f'C3U4_s{s}/plus'] for s in E1_SEEDS}; V['U3'] = dict(holds=sum(v['U1'] >= .90 for v in c3.values()) >= 2, U1={s: v['U1'] for s, v in c3.items()})
        cls = {s: seed_class(dict(plus=dict(R1=M[f'C1P_s{s}/plus']['R1'], R2N=M[f'C1P_s{s}/plus']['R2N']), minus=dict(R1=M[f'C1P_s{s}/minus']['R1'], R2N=M[f'C1P_s{s}/minus']['R2N']),
                                  D=float(np.mean([M[f'C1P_s{s}/{p}']['D'] for p in ('plus', 'minus') if M[f'C1P_s{s}/{p}']['D'] is not None])))) for s in E1_SEEDS}
        from collections import Counter
        cc = Counter(cls.values()); v4 = next((k for k in ('H-P-state', 'H-P-instr', 'H-P-none') if cc[k] >= 2), 'mixed')
        V['U4'] = dict(verdict=v4, seeds=cls, U1={s: M[f'C1P_s{s}/plus']['U1'] for s in E1_SEEDS})
        res['verdicts'][d] = V
        for h in ('U1', 'U2', 'U3', 'U5'):
            if V[h]['holds'] is False: res['against_expectation'].append(f'{d}/{h}')
        print('E1 verdicts', model, d, json.dumps({h: (V[h].get('holds'), V[h].get('verdict')) for h in V}), flush=True)
    dump(ROOT / f'results/e1_verdicts_{model}.json', res)


def part_analyze_b(model, doms):
    """B101 rules (protocol_E1b.json): U1' (S-RRR-(N-1) U_1 >= .90 and Ubar_2N >= .90), U2, U3, U5' (S-RRR-(N-2) Ubar_2N <= .20); plus path."""
    run = json.load(gzip.open(ROOT / f'results/e1_run_{model}.json.gz', 'rt')); res = dict(model=model, cells={}, verdicts={}, against_expectation=[]); sd = SEEDS[model]
    for d in doms:
        N = len(S.states(d)); M = {}
        for key, rec in run.items():
            dd, name, op = key.split('/')
            if dd == d: M[f'{name}/{op}'] = path_metrics(rec, d, op)
        if not M: continue
        res['cells'][d] = M; V = {}
        a = M[f'SRRR{N - 1}/plus']; V["U1'"] = dict(holds=a['U1'] >= .90 and a['U2N_traj'] >= .90, U1=a['U1'], Ubar2N=a['U2N_traj'], U2Nm1=a['U2Nm1'])
        b = M[f'SRRR{N - 2}/plus']; V["U5'"] = dict(holds=b['U2N_traj'] <= .20, Ubar2N=b['U2N_traj'], U2Nm1=b['U2Nm1'], U2N=b['U2N'], U1=b['U1'])
        c1 = {s: M[f'C1_s{s}/plus'] for s in sd}; cnt = {s: v for s, v in c1.items() if v['R1'] >= .90}; ok = sum(v['U1'] <= .20 for v in cnt.values())
        V['U2'] = dict(holds=(ok > len(cnt) / 2) if cnt else None, counted=len(cnt), satisfying=ok, U1={s: v['U1'] for s, v in c1.items()}, R1={s: v['R1'] for s, v in c1.items()},
                       wrong_step1={s: dict(source=v['steps'][0]['source'], echo=v['steps'][0]['echo'], other=v['steps'][0]['other']) for s, v in c1.items()})
        c3 = {s: M[f'C3U4_s{s}/plus'] for s in sd}; V['U3'] = dict(holds=sum(v['U1'] >= .90 for v in c3.values()) >= 2, U1={s: v['U1'] for s, v in c3.items()})
        V['descriptive'] = {k: dict(U2Nm1=v['U2Nm1'], next_step1=v['steps'][0]['next_acc'], next_2N=v['steps'][-1]['next_acc']) for k, v in M.items()}
        res['verdicts'][d] = V
        for h in ("U1'", 'U2', 'U3', "U5'"):
            if V[h]['holds'] is False: res['against_expectation'].append(f'{d}/{h}')
        print('E1b verdicts', model, d, json.dumps({h: V[h]['holds'] for h in ("U1'", 'U2', 'U3', "U5'")}), flush=True)
    dump(ROOT / f'results/e1_verdicts_{model}.json', res)


def main():
    require_slurm(); part = sys.argv[sys.argv.index('--part') + 1]; model = sys.argv[sys.argv.index('--model') + 1]
    doms = sys.argv[sys.argv.index('--domains') + 1].split('+')
    {'prep': part_prep, 'run': part_run, 'analyze': part_analyze if model == 'gemma' else part_analyze_b}[part](model, doms)


if __name__ == '__main__':
    main()
