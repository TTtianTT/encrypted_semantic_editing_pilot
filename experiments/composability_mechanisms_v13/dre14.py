"""v14 DRE (GPU, encoder forward only; descriptive; PLAN v14 DRE). --backbone bart|t5 and --smoke | --run.
Editors: every warm-started editor of the twelfth round (composability_mechanisms_v11 results/ws_<bb>.json: WS-C1 (alpha 1 and 0.5),
WS-C1U4, WS-TFcyc, WS-TFinv, WS-PC1; seeds 56-58) and of the thirteenth round (composability_mechanisms_v12 results/ws13_<bb>.json:
WS-C3U4 and WS-PCU4 on month, WS-C1 and WS-C3U4 on weekday; seeds 59-61); both one-way paths (plus, minus).
Measure (the eleventh round's DX(b) definition, composability_mechanisms_v10/dx.py, applied to each one-way path): per world, the ratio
||h'_s - E(y)_s'|| / ||c_w(x') - c_w(x)||, with x the world's start state, x' = advance(x, op), h' the step-1 edit, c_w the clean slot
encoding of the world, y the decoded step-1 text of that path and s' the position of the state word in the re-encoded y (the single token
whose text is one of the domain's state words; a world where no single such token exists is excluded). D_re = share of the included worlds
whose ratio exceeds 1/2 (the locked threshold of the eleventh round); a (editor, path) with more than 10% of its worlds excluded is not
evaluable. Reported beside D (the path's step-1 readout disagreement) and the path's decoded R_2N, both from the stored round results.
--run (after the lock): confirm5 of each editor's domain, y from the stored step-1 records of the editor's one-way chain shards (no new
decoding). --smoke (rule 10, before the lock): one editor, the first 8 dev worlds, y decoded here (greedy, step 1 only); local/smoke.
Output: results/dre_<bb>.json (results/dre_smoke_<bb>.json)."""
import time
from lib14 import *

V12W = lib13.V12DIR


def editors(bb):
    """[(round, method name in the shards, objective, domain, alpha, seed, checkpoint, stored chains record)]."""
    out = []
    for k, e in read(V12W / f'results/ws_{bb}.json')['editors'].items():
        s = int(str(e['seed']).lstrip('s')); a = e['alpha']
        f = V12W / (f"local/ws_{bb}_{e['objective']}_month_s{s}_u{WS_UPDATES[e['objective']]}" + ('' if a == 1.0 else f'_a{a:g}') + '.pt')
        out.append(('twelfth', k, e['objective'], 'month', a, s, f, e['chains']))
    for k, e in read(V13DIR / f'results/ws13_{bb}.json')['editors'].items():
        s = int(e['seed']); f = V13DIR / f"local/ws13_{bb}_{e['objective']}_{e['domain']}_s{s}_u{UPD13[e['objective']]}.pt"
        out.append(('thirteenth', k, e['objective'], e['domain'], 1.0, s, f, e['chains']))
    return out


def step1_texts(bb, d, method, path, ws):
    """{world_id: text} of step 1 of the stored one-way chain (the round's results/shards)."""
    rnd = V12W if method.startswith('WS-') and '_month_s' not in method and '_weekday_s' not in method else V13DIR
    out = {}
    for f in sorted((rnd / 'results/shards').glob(f'chain_{bb}_{d}_natural_{method}_{path}_[0-9]*.jsonl')):
        for r in rows(f):
            if r['step'] == 1: out[r['world_id']] = r['text']
    return [out[w['world_id']] for w in ws]


@torch.no_grad()
def d_re_path(eng, bb, d, ed, op, split, texts, limit=None):
    """Per world: the ratio, or None when the state word cannot be located in the re-encoded text (dx.d_re with op in place of plus)."""
    ws = worlds5(d, split)[:limit]; n = len(ws); pos = slots(bb, d, split)[:n]; C = {s: cache5(bb, d, split, s) for s in S.states(d)}
    words = {S.word(d, s).lower() for s in S.states(d)}; starts = [w['start_state'] for w in ws]
    h = torch.stack([C[starts[j]]['h'][j] for j in range(n)]).cuda(); m = torch.stack([C[starts[j]]['m'][j] for j in range(n)]).cuda()
    h1 = ed[op](h, m).float(); he, me = eng.encode(texts); out = []
    for j in range(n):
        ids = eng.tok(eng.wrap(texts[j]), add_special_tokens=not eng.chat)['input_ids']; hit = [q for q, t in enumerate(ids) if eng.tok.decode([t]).strip().lower() in words]
        if len(hit) != 1: out.append(None); continue
        x = starts[j]; y = S.advance(d, x, op); den = (C[y]['h'][j, pos[j]] - C[x]['h'][j, pos[j]]).float().norm()
        out.append(float((h1[j, int(pos[j])] - he[j, hit[0]].float()).norm().cpu() / den))
    return out


def summarise(r):
    ok = [x for x in r if x is not None]; exc = 1 - len(ok) / len(r)
    return dict(worlds=len(r), excluded=exc, evaluable=exc <= .10, D_re=float(np.mean([x > .5 for x in ok])) if ok else None,
                ratio_median=float(np.median(ok)) if ok else None, ratio_q90=float(np.quantile(ok, .9)) if ok else None)


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv; t0 = time.time(); eng = engine8(bb)
    if not smoke: assert lock_ok(), 'DRE --run only after the lock'
    E = editors(bb)[:1] if smoke else editors(bb); out = {}
    for rnd, method, obj, d, a, s, f, chains in E:
        ed = lib11.load_editor9(eng, f); r = {}
        for op in ('plus', 'minus'):
            if smoke:
                split, lim = 'dev', 8; ws = worlds5(d, split)[:lim]; C = {x: cache5(bb, d, split, x) for x in S.states(d)}; st = [w['start_state'] for w in ws]
                h = torch.stack([C[x]['h'][i] for i, x in enumerate(st)]).cuda(); m = torch.stack([C[x]['m'][i] for i, x in enumerate(st)]).cuda()
                texts = [o['text'] for o in dec(eng, ed[op](h, m), m)]
            else:
                split, lim = 'confirm5', None; texts = step1_texts(bb, d, method, op, worlds5(d, split))
            r[op] = dict(**summarise(d_re_path(eng, bb, d, ed, op, split, texts, lim)), split=split,
                         D_path=chains[op].get('D'), R2N_path=chains[op]['R2N'])
        out[method] = dict(round=rnd, objective=obj, domain=d, alpha=a, seed=s, checkpoint=str(f.relative_to(EXP)), D=chains.get('D'), paths=r)
        print('dre', bb, method, json.dumps(r), flush=True)
    dump(ROOT / (f'results/dre_smoke_{bb}.json' if smoke else f'results/dre_{bb}.json'), dict(editors=out, resources=eng.resources(), seconds=time.time() - t0))


if __name__ == '__main__':
    main()
