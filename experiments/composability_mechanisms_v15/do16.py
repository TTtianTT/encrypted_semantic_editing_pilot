"""v16 DO-M (Mistral-Small 24B) and DO-Q (Qwen3 32B, enable_thinking=False) before the lock (GPU; PLAN v16 sections 1 and 3 item 3).
--model mistral_small|qwen3_32b --stage gate|prep. Everything as v15's do15.py (round 9's rules and do_prep functions, unchanged) except:
the engine is lib16.DEngine16 (the new prompt-encoding path, checked by tokcheck16.py), the DO4 / DO5 seeds are 71-73, and the outputs
are in this directory.
gate (per domain, weekday and month, template 0):
  - token check: every train / dev / confirm7 world has exactly one differing token across its N state variants of the repeat prompt
    (dlib.slot_position on the new path); not_single_token = 0 on every split;
  - reconstruction: greedy repeat of the clean prompts of every dev world, every state; rate >= 0.99.
  results/do16_gate_<model>.json.
Entry (gates only): DO-M - the domains Mistral passes (the self-lock condition needs both); DO-Q - the domains Qwen3 passes (if none: reported,
no model is substituted). results/do16_entry.json.
prep (v15's do15.prep with DEngine16 and seeds 71-73): layer - even layers 2..L-2, S-RRR-16 on the month train latents (weekday if month
did not enter), dev single plus step, lower median of the tied best layers; latents at the layer for train, dev and confirm7 (encoded
only, never decoded); planes, amplitudes, r*_pred, S-RRR fits; base dev single; DO4 (one-step CE slot editor, 600 updates) and DO5
(slot C3-U4, 1200 updates) at seeds 71-73 with round 9's admission (DO4 dev single >= 0.90; DO5 dev plus R_4 >= 0.90; one retrain with
twice the updates). results/do_prep_<model>.json, data/do_worlds_<model>.json, local/do_<model>_*.pt (the names do_sim / do_run read)."""
from lib16 import *
import do_prep as DP


def gate(model):
    eng = DEngine16(model); t0 = time.time()
    res = dict(model=model, unit=UNIT_OF[model], repo=DMODELS15[model]['repo'], revision=eng.revision, model_class=eng.model_class, layers_module=eng.layers_name, L=eng.L, d=eng.d,
               encoding=eng.encoding, template_kw=eng.kw, prompt_example=eng.prompt('<sentence>'), ids_example=eng.ids('Today is Monday.'), domains={})
    for d in DO_DOMAINS:
        bad = {}
        for sp in ('train', 'dev', 'confirm7'): bad[sp] = sum(dlib.slot_position(eng, w, d) is None for w in worlds5(d, sp))
        ws = [w for w in worlds5(d, 'dev') if dlib.slot_position(eng, w, d) is not None]; ok = []; t1 = time.time(); fails = []
        for s in S.states(d):
            for lo in range(0, len(ws), 64):
                outs = eng.generate([DP.ren(w, s) for w in ws[lo:lo + 64]])
                for o, w in zip(outs, ws[lo:lo + 64]):
                    k = dlib.success(o, w, s, d); ok.append(k)
                    if not k and len(fails) < 5: fails.append(dict(world=w['world_id'], state=s, output=o))
        rc = rate(ok); tok_ok = all(v == 0 for v in bad.values())
        res['domains'][d] = dict(token_check=dict(not_single_token=bad, passes=tok_ok), reconstruction=rc, dev_worlds=len(ws), passes=bool(tok_ok and rc['rate'] >= .99),
                                 failures_example=fails, seconds=time.time() - t1, seconds_per_generation=(time.time() - t1) / max(1, len(ok)))
        print('DO16 gate', model, d, json.dumps(res['domains'][d]['token_check']), rc['rate'], fails[:2], flush=True)
    res['resources'] = eng.resources(); res['seconds'] = time.time() - t0; dump(ROOT / f'results/do16_gate_{model}.json', res)


def entered():
    G = {m: read(ROOT / f'results/do16_gate_{m}.json') for m in DO_MODELS16 if (ROOT / f'results/do16_gate_{m}.json').exists()}
    out = {m: dict(unit=UNIT_OF[m], domains=[d for d in DO_DOMAINS if g['domains'][d]['passes']], role='test') for m, g in G.items()}
    return dict(entered={m: e for m, e in out.items() if e['domains']}, gates={m: {d: g['passes'] for d, g in G[m]['domains'].items()} for m in G},
                rule='DO-M: the domains Mistral-Small 24B passes (self-lock needs both); DO-Q: the domains Qwen3 32B passes; nothing substituted')


def prep(model):
    E = entered(); dump(ROOT / 'results/do16_entry.json', E); assert model in E['entered'], (model, E)
    doms = E['entered'][model]['domains']; t0 = time.time(); eng = DEngine16(model); g = read(ROOT / f'results/do16_gate_{model}.json')
    res = dict(model=model, unit=UNIT_OF[model], revision=eng.revision, encoding=eng.encoding, template_kw=eng.kw, role=E['entered'][model]['role'], domains={}); W, P, keep = {}, {}, {}
    for d in doms:
        for sp in ('train', 'dev', 'confirm7'):
            ws = worlds5(d, sp); ps = [dlib.slot_position(eng, w, d) for w in ws]
            keep[f'{d}/{sp}'] = dict(kept=[w['world_id'] for w, p in zip(ws, ps) if p is not None], excluded=[w['world_id'] for w, p in zip(ws, ps) if p is None])
            W[d, sp] = [w for w, p in zip(ws, ps) if p is not None]; P[d, sp] = [p for p in ps if p is not None]
        res['domains'][d] = dict(gate=g['domains'][d]['reconstruction'], gate_v16=g['domains'][d])
    dump(ROOT / f'data/do_worlds_{model}.json', keep)
    dl = 'month' if 'month' in doms else doms[0]; cands = list(range(2, eng.L - 1, 2))
    Lt = DP.latents(eng, dl, W[dl, 'train'], P[dl, 'train'], cands); Ld = DP.latents(eng, dl, W[dl, 'dev'], P[dl, 'dev'], cands); sel = {}
    for l in cands:
        f, _ = fit_srrr_X(Lt[l], {op: next_idx(dl, op) for op in ('plus', 'minus')}, [16])
        sel[l] = DP.single(eng, dl, W[dl, 'dev'], P[dl, 'dev'], Ld[l], l, DP.lin(f['plus', 16]), ops=('plus',))['rate']; print('DO16 layer', model, l, sel[l], flush=True)
    best = max(sel.values()); tied = sorted(l for l, r in sel.items() if r == best); layer = tied[(len(tied) - 1) // 2]
    res['layer_rule'] = dict(profile=sel, tied=tied, domain=dl, rule='median of the tied best layers (lower median)', seconds=time.time() - t0)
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
        r['dev_single_seconds'] = time.time() - t1; r['editors'] = {}; dump(ROOT / f'results/do_prep_{model}.json', res)
        for v, unr, upd in (('C1', False, 600), ('C3U4', True, 1200)):
            for s in DO_SEEDS16:
                def run(u):
                    t2 = time.time(); ed, hist = DP.train_editor(eng, d, W[d, 'train'], P[d, 'train'], X['train'], layer, s, unr, u); tr = time.time() - t2
                    edc = {op: m.cpu().double() for op, m in ed.items()}
                    step = lambda op, x: x + edc[op].b + edc[op].u(edc[op].v(x))
                    t3 = time.time()
                    dv = DP.single(eng, d, W[d, 'dev'], P[d, 'dev'], X['dev'], layer, step) if not unr else DP.chain_rate(eng, d, W[d, 'dev'], P[d, 'dev'], X['dev'], layer, step, ['plus'] * 4)
                    f = ROOT / f'local/do_{model}_{v}_{d}_s{s}.pt'; save(f, dict(editor={k: x.cpu() for k, x in ed.state_dict().items()}, seed=s, layer=layer, variant=v, updates=u, dev=dv))
                    write(f'results/train16/do/do_{model}_{v}_{d}_s{s}_u{u}.jsonl', hist); return dv, f, tr, time.time() - t3
                dv, f, tr, ds = run(upd); rec = dict(updates=upd, dev=dv, admitted=dv['rate'] >= .90, train_seconds=tr, dev_seconds=ds)
                if not rec['admitted']:
                    dv2, f, tr2, ds2 = run(2 * upd); rec = dict(updates=2 * upd, dev=dv2, first=dv, admitted=dv2['rate'] >= .90, train_seconds=tr2, dev_seconds=ds2, note=None if dv2['rate'] >= .90 else 'cannot learn')
                rec['sha256'] = sha(f); r['editors'][f'{v}/s{s}'] = rec; print('DO16 editor', model, d, v, s, rec['updates'], rec['dev']['rate'], rec['admitted'], round(rec['train_seconds']), flush=True)
                dump(ROOT / f'results/do_prep_{model}.json', res)
    res['resources'] = eng.resources(); res['seconds'] = time.time() - t0; dump(ROOT / f'results/do_prep_{model}.json', res)


def main():
    require_slurm(); model = sys.argv[sys.argv.index('--model') + 1]; stage = sys.argv[sys.argv.index('--stage') + 1]; assert model in DO_MODELS16
    if stage == 'gate': gate(model)
    elif stage == 'prep': prep(model)
    elif stage == 'gateprep':
        gate(model); E = entered(); dump(ROOT / 'results/do16_entry.json', E)
        if model in E['entered']: prep(model)
        else: print('DO16', model, 'entered no domain; no prep', flush=True)
    else: raise KeyError(stage)


if __name__ == '__main__':
    main()
