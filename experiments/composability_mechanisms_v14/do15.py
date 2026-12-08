"""v15 DO before the lock (GPU; PLAN v15 DO and section 3 item 3). --model mistral_small|qwen3_32b|gemma3_12b|gemma --stage gate|prep.
gate (round 9's do_gate2.py, per (model, domain), weekday and month template 0; Gemma 2 2B: month only):
  - token check (round 9's prep_do.check): the state word is a single token, i.e. every train / dev / confirm7 world has exactly one
    differing token across its N state variants of the repeat prompt (dlib.slot_position); not_single_token = 0 on every split;
  - reconstruction: greedy repeat of the clean prompts of every dev world with a slot position, every state; rate >= 0.99.
  results/do15_gate_<model>.json.
Entry (only from the gates, no edit result; entered()): the first of Mistral-Small 24B, Qwen3 32B that passes both domains (both domains);
Gemma 3 12B on the domains it passes; Gemma 2 2B month if it passes, descriptive (the eighth round's pilot decoded its month chains on
confirm7). results/do15_entry.json.
prep (round 9's do_prep.main with the v15 models, domains and seeds; unchanged functions of do_prep.py): layer - Gemma 2 2B: 10; every
other model: do_prep's non-Gemma rule (even layers 2..L-2, S-RRR-16 fitted on the month train latents, dev single plus step, lower median
of the tied best layers); latents at the layer for train, dev and confirm7 (encoded only, never decoded); planes, amplitudes, r*_pred,
S-RRR fits; base dev single; DO4 (one-step CE slot editor, 600 updates) and DO5 (slot C3-U4, 1200 updates) at seeds 68-70 with round 9's
admission (DO4: dev single >= 0.90; DO5: dev plus R_4 >= 0.90; one retrain with twice the updates). results/do_prep_<model>.json,
data/do_worlds_<model>.json, local/do_<model>_*.pt (the file names round 9's do_sim.py / do_run.py read)."""
import random
from lib15 import *
import do_prep as DP


def gate(model):
    eng = DEngine15(model); t0 = time.time(); doms = ('month',) if model == 'gemma' else DO_DOMAINS
    res = dict(model=model, repo=DMODELS15[model]['repo'], revision=eng.revision, model_class=eng.model_class, layers_module=eng.layers_name, L=eng.L, d=eng.d,
               prompt_example=eng.prompt('<sentence>'), domains={})
    for d in doms:
        bad = {}
        for sp in ('train', 'dev', 'confirm7'): bad[sp] = sum(dlib.slot_position(eng, w, d) is None for w in worlds5(d, sp))
        ws = [w for w in worlds5(d, 'dev') if dlib.slot_position(eng, w, d) is not None]; ok = []; t1 = time.time()
        for s in S.states(d):
            for lo in range(0, len(ws), 64): ok += [dlib.success(o, w, s, d) for o, w in zip(eng.generate([DP.ren(w, s) for w in ws[lo:lo + 64]]), ws[lo:lo + 64])]
        rc = rate(ok); tok_ok = all(v == 0 for v in bad.values())
        res['domains'][d] = dict(token_check=dict(not_single_token=bad, passes=tok_ok), reconstruction=rc, dev_worlds=len(ws), passes=bool(tok_ok and rc['rate'] >= .99),
                                 seconds=time.time() - t1, seconds_per_generation=(time.time() - t1) / max(1, len(ok)))
        print('DO15 gate', model, d, json.dumps(res['domains'][d]['token_check']), rc['rate'], flush=True)
    res['resources'] = eng.resources(); res['seconds'] = time.time() - t0; dump(ROOT / f'results/do15_gate_{model}.json', res)


def entered():
    G = {m: read(ROOT / f'results/do15_gate_{m}.json') for m in DMODELS15 if (ROOT / f'results/do15_gate_{m}.json').exists()}
    out = {}; ng = None
    for m in NONGEMMA_ORDER:
        if m not in G: break                                  # the order needs the earlier candidates' gates
        if all(G[m]['domains'][d]['passes'] for d in DO_DOMAINS): ng = m; break
    if ng: out[ng] = dict(domains=list(DO_DOMAINS), role='test')
    if 'gemma3_12b' in G:
        ds = [d for d in DO_DOMAINS if G['gemma3_12b']['domains'][d]['passes']]
        if ds: out['gemma3_12b'] = dict(domains=ds, role='test')
    if 'gemma' in G and G['gemma']['domains']['month']['passes']:
        out['gemma'] = dict(domains=['month'], role='descriptive (the eighth-round pilot decoded Gemma 2 2B month chains on confirm7)')
    return dict(entered=out, gates={m: {d: g['passes'] for d, g in G[m]['domains'].items()} for m in G},
                rule='first non-Gemma model (Mistral-Small 24B, then Qwen3 32B) passing weekday and month; Gemma 3 12B on its passing domains; Gemma 2 2B month descriptive')


def prep(model):
    E = entered(); dump(ROOT / 'results/do15_entry.json', E); assert model in E['entered'], (model, E)
    doms = E['entered'][model]['domains']; t0 = time.time(); eng = DEngine15(model); g = read(ROOT / f'results/do15_gate_{model}.json')
    res = dict(model=model, revision=eng.revision, role=E['entered'][model]['role'], domains={}); W, P, keep = {}, {}, {}
    for d in doms:
        for sp in ('train', 'dev', 'confirm7'):
            ws = worlds5(d, sp); ps = [dlib.slot_position(eng, w, d) for w in ws]
            keep[f'{d}/{sp}'] = dict(kept=[w['world_id'] for w, p in zip(ws, ps) if p is not None], excluded=[w['world_id'] for w, p in zip(ws, ps) if p is None])
            W[d, sp] = [w for w, p in zip(ws, ps) if p is not None]; P[d, sp] = [p for p in ps if p is not None]
        res['domains'][d] = dict(gate=g['domains'][d]['reconstruction'], gate_v15=g['domains'][d])
    dump(ROOT / f'data/do_worlds_{model}.json', keep)
    if model == 'gemma': layer = 10; res['layer_rule'] = 'Gemma 2 2B: layer 10 (PLAN v15; the eighth-round rule)'
    else:
        dl = 'month' if 'month' in doms else doms[0]; cands = list(range(2, eng.L - 1, 2))
        Lt = DP.latents(eng, dl, W[dl, 'train'], P[dl, 'train'], cands); Ld = DP.latents(eng, dl, W[dl, 'dev'], P[dl, 'dev'], cands); sel = {}
        for l in cands:
            f, _ = fit_srrr_X(Lt[l], {op: next_idx(dl, op) for op in ('plus', 'minus')}, [16])
            sel[l] = DP.single(eng, dl, W[dl, 'dev'], P[dl, 'dev'], Ld[l], l, DP.lin(f['plus', 16]), ops=('plus',))['rate']; print('DO15 layer', model, l, sel[l], flush=True)
        best = max(sel.values()); tied = sorted(l for l, r in sel.items() if r == best); layer = tied[(len(tied) - 1) // 2]
        res['layer_rule'] = dict(profile=sel, tied=tied, domain=dl, rule='median of the tied best layers (lower median)')
        del Lt, Ld
    res['layer'] = layer; dump(ROOT / f'results/do_prep_{model}.json', res)
    for d in doms:
        r = res['domains'][d]
        X = {sp: DP.latents(eng, d, W[d, sp], P[d, sp], [layer])[layer] for sp in ('train', 'dev', 'confirm7')}
        for sp, x in X.items(): save(ROOT / f'local/do_{model}_{d}_{sp}.pt', dict(latents=x, pos=P[d, sp], world_ids=[w['world_id'] for w in W[d, sp]], layer=layer))
        N = len(S.states(d)); Pl = gram_planes(cbar_of(X['train'])); cb = cbar_of(X['train']); nxt = next_idx(d, 'plus')
        amp = {k: dict(dim=B.shape[1], a=float(((cb @ B).square().sum(1).mean()).sqrt()), s=float(((X['train'][:, nxt] - X['train']) @ B).norm(dim=-1).mean())) for k, B in Pl}
        rp = rstar_pred(amp); ranks = sorted(set(range(N - 4, N + 1)) | {16, rp, rp - 2})
        fits, info = fit_srrr_X(X['train'], {op: next_idx(d, op) for op in ('plus', 'minus')}, ranks); save(ROOT / f'local/do_{model}_{d}_srrr.pt', dict(fits=fits, planes=Pl, ranks=ranks))
        t1 = time.time()
        r |= dict(amplitudes=amp, rstar_pred=rp, ranks=ranks, latents_sha256={sp: sha(ROOT / f'local/do_{model}_{d}_{sp}.pt') for sp in X},
                  base_dev_single=DP.single(eng, d, W[d, 'dev'], P[d, 'dev'], X['dev'], layer, DP.lin(fits['plus', 16]), ops=('plus',)))
        r['dev_single_seconds'] = time.time() - t1; r['editors'] = {}
        for v, unr, upd in (('C1', False, 600), ('C3U4', True, 1200)):
            for s in DO_SEEDS:
                def run(u):
                    t2 = time.time(); ed, hist = DP.train_editor(eng, d, W[d, 'train'], P[d, 'train'], X['train'], layer, s, unr, u); tr = time.time() - t2
                    edc = {op: m.cpu().double() for op, m in ed.items()}
                    step = lambda op, x: x + edc[op].b + edc[op].u(edc[op].v(x))
                    dv = DP.single(eng, d, W[d, 'dev'], P[d, 'dev'], X['dev'], layer, step) if not unr else DP.chain_rate(eng, d, W[d, 'dev'], P[d, 'dev'], X['dev'], layer, step, ['plus'] * 4)
                    f = ROOT / f'local/do_{model}_{v}_{d}_s{s}.pt'; save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, seed=s, layer=layer, variant=v, updates=u, dev=dv))
                    write(f'results/train15/do/do_{model}_{v}_{d}_s{s}_u{u}.jsonl', hist); return dv, f, tr
                dv, f, tr = run(upd); rec = dict(updates=upd, dev=dv, admitted=dv['rate'] >= .90, train_seconds=tr)
                if not rec['admitted']:
                    dv2, f, tr2 = run(2 * upd); rec = dict(updates=2 * upd, dev=dv2, first=dv, admitted=dv2['rate'] >= .90, train_seconds=tr2, note=None if dv2['rate'] >= .90 else 'cannot learn')
                rec['sha256'] = sha(f); r['editors'][f'{v}/s{s}'] = rec; print('DO15 editor', model, d, v, s, rec['updates'], rec['dev']['rate'], rec['admitted'], round(rec['train_seconds']), flush=True)
                dump(ROOT / f'results/do_prep_{model}.json', res)
    res['resources'] = eng.resources(); res['seconds'] = time.time() - t0; dump(ROOT / f'results/do_prep_{model}.json', res)


def main():
    require_slurm(); model = sys.argv[sys.argv.index('--model') + 1]; stage = sys.argv[sys.argv.index('--stage') + 1]
    if stage == 'gate': gate(model)
    elif stage == 'prep': prep(model)
    elif stage == 'entry': E = entered(); dump(ROOT / 'results/do15_entry.json', E); print(json.dumps(E), flush=True)
    else: raise KeyError(stage)


if __name__ == '__main__':
    main()
