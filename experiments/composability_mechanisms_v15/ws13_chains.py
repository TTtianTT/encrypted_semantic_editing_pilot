"""v13 WS confirmation chains and G13-0 (GPU; after the lock; PLAN v13 WSC, WSP, WSD and section 3 item 5). --backbone bart|t5
--part gate|ws | --smoke.
--part gate (G13-0): the RRR-16 refit's one-way plus and one-way minus chains (2N steps) on confirm5 month and confirm5 weekday (template
  0, 160 worlds each); holds iff all four R_2N >= 0.95; results/g13_0_<bb>.json. Both backbones must hold before --part ws runs.
--part ws: on confirm5 of each editor's domain, for the untrained RRR-16 refit (reference; alternating path, plus the gate's one-way
  chains) and every v13 warm-started editor (WSC: WS-C3U4 month; WSP: WS-PCU4 month; WSD: WS-C1 and WS-C3U4 weekday; seeds 59-61):
  one-way plus, one-way minus and alternating chains of 2N steps from each world's start, decoded at every step (greedy; v12 run_chain12),
  shards results/shards/chain_<bb>_<d>_natural_<method>_<path>_from_start_*.jsonl. Per editor (v12 definitions): R_1, R_2 and R_2N per
  path; D = mean over the plus and minus paths of the step-1 share (among worlds with a parsable step-1 decode) whose locked vote readout
  (argmax_full) differs from the decoded state; WL shares of the step-1 write (slot in-plane / slot off-plane / context, median over
  worlds); distance from the initialisation and the training terms (from results/ws13_train/).
  Verdict per (objective, domain, backbone) over the admitted seeds (dev step 1 plus and minus >= 0.90), >= 2 admitted seeds needed:
  H-ws-stay if >= 2 seeds have all three R_2N >= 0.90; H-ws-leave if >= 2 seeds have plus R_2N <= 0.20; otherwise mixed.
  Descriptive comparison: WS-C3U4 against WS-C1 from the same start (month: v12's WS-C1 seeds 56-58, composability_mechanisms_v11
  results/ws_<bb>.json; weekday: this round's WS-C1): plus R_2N, in-plane share, distance from the initialisation.
--smoke (rule 10, before the lock): one editor, the first 8 dev worlds, 3 steps of each path; shards under local/smoke.
Output: results/ws13_<bb>.json."""
import time
from lib13 import *

PATHS = lambda N: {'plus': ['plus'] * (2 * N), 'minus': ['minus'] * (2 * N), 'alt': [('plus', 'minus')[i % 2] for i in range(2 * N)]}
SPLIT = WS13_SPLIT


# ---- v12 ws_chains.py (composability_mechanisms_v11), with the step 2N of the domain in place of month's 24
@torch.no_grad()
def run_chain12(eng, bb, d, method, ops, name, oplist, split, limit=None):
    if split.startswith('confirm'): assert lock_ok(), 'v13: confirmation chains only after the lock'
    ws = worlds5(d, split)[:limit]; n = len(ws); fs = files('chain', bb, d, 'natural', method, name, n)
    if all(f.exists() for f in fs): return
    C = {s: cache5(bb, d, split, s) for s in S.states(d)}; t = tmpl(d)
    state = [w['start_state'] for w in ws]; s0 = list(state)
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).cuda(); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).cuda()
    ok = [True] * n; recs = []; pos = slots(bb, d, split)[:n].cuda(); Cw = slot_matrix(bb, d, split)[:n].cuda(); model = vote_model(bb, d)
    for step, op in enumerate(oplist, 1):
        prev = torch.tensor(state, device='cuda'); state = [S.advance(d, s, op, 'natural') for s in state]; h = apply_op(ops[op], h, m, prev)
        out = dec(eng, h, m); am = {f'argmax_{k}': v for k, v in readout(h, m, pos, Cw, model).items()}
        for j, w in enumerate(ws):
            sc = Ev.score(out[j]['text'], S.gold(w, state[j], t), w, out[j]['ended']); ok[j] = ok[j] and sc['success']
            ps, pw = Ev.parse_state(out[j]['text'], d, None, gold=S.gold(w, state[j], t))
            recs.append(dict(index=j, backbone=bb, domain=d, method=method, path=name, world_id=w['world_id'], step=step, operation=op, start=s0[j], state=state[j],
                             success=sc['success'], target=sc['target'], preserved=sc['preserved'], trajectory_success=ok[j], decoded_state=ps, decoded_word=pw,
                             text=out[j]['text'], **{k: v[j] for k, v in am.items()}))
    write_shards(fs, recs)


def cell_summary(bb, d, method, n, paths=('plus', 'minus', 'alt')):
    out = {}; T = 2 * len(S.states(d))
    for path in paths:
        recs = [r for f in files('chain', bb, d, 'natural', method, path, n) for r in rows(f)]
        R = lambda k: float(np.mean([r['trajectory_success'] for r in recs if r['step'] == k]))
        s1 = [r for r in recs if r['step'] == 1 and r['decoded_state'] is not None]
        out[path] = dict(R1=R(1), R2=R(2), R2N=R(T), worlds=len({r['world_id'] for r in recs}), D=float(np.mean([r['argmax_full'] != r['decoded_state'] for r in s1])) if s1 else None,
                         step1_parsable=len(s1), first_fail=sorted(min((r['step'] for r in recs if r['world_id'] == w and not r['trajectory_success']), default=0)
                                                                    for w in {r['world_id'] for r in recs}))
        out[path]['first_fail'] = dict(Counter(x for x in out[path]['first_fail'] if x))
    Ds = [out[p]['D'] for p in ('plus', 'minus') if p in out and out[p]['D'] is not None]
    out['D'] = float(np.mean(Ds)) if Ds else None
    return out


@torch.no_grad()
def wl_shares(bb, d, ops, split):
    ws = worlds5(d, split); pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV); Q = []
    for w in range(len(ws)):
        X = Cw[w] - Cw[w].mean(0); U, sv, _ = torch.linalg.svd(X.T, full_matrices=False); Q.append(U[:, sv > 1e-6 * sv.max()].float())
    E = torch.zeros(len(ws), 3, device=DEV, dtype=torch.float64)
    for s in S.states(d):
        c = cache5(bb, d, split, s); h, m = c['h'].to(DEV), c['m'].to(DEV)
        for op in ('plus', 'minus'):
            dl = (ops[op](h, m).float() - h.float()) * m[..., None]; ds = dl[ar, pos]
            for w in range(len(ws)):
                pin = (ds[w] @ Q[w]).square().sum(); tot_s = ds[w].square().sum(); E[w, 0] += pin; E[w, 1] += tot_s - pin
            E[:, 2] += dl.square().sum((1, 2)).double() - ds.square().sum(1).double()
    Sh = (E / E.sum(1, keepdim=True).clamp_min(1e-30)).cpu().numpy()
    return dict(zip(('slot_in_plane', 'slot_off_plane', 'context'), np.median(Sh, 0).tolist()))


def ws_verdict(cells):
    adm = [c for c in cells if c['admitted']]
    if len(adm) < 2: return dict(verdict='not learned', admitted=len(adm))
    stay = sum(1 for c in adm if all(c['chains'][p]['R2N'] >= .90 for p in ('plus', 'minus', 'alt'))); leave = sum(1 for c in adm if c['chains']['plus']['R2N'] <= .20)
    return dict(verdict='H-ws-stay' if stay >= 2 else 'H-ws-leave' if leave >= 2 else 'mixed', admitted=len(adm), stay_seeds=stay, leave_seeds=leave)
# ---- end of the v12 part


def trained(bb):
    out = {}
    for u, obj, d in WS13:
        for s in SEEDS13:
            f = ws13_rec(bb, obj, d, s)
            if f.exists(): out[f'{obj}_{d}_s{s}'] = read(f)
    return out


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]
    if '--smoke' in sys.argv: return smoke(bb)
    part = sys.argv[sys.argv.index('--part') + 1]; assert lock_ok()
    t0 = time.time(); eng = engine8(bb)
    if part == 'gate':
        R = {}
        for d in ('month', 'weekday'):
            n = len(worlds5(d, SPLIT)); N = len(S.states(d)); fits, _ = rrr16_refit(bb, d); rrr = {op: RRRop(fits[op]) for op in ('plus', 'minus')}
            for path in ('plus', 'minus'):
                run_chain12(eng, bb, d, 'RRR16ref', rrr, path, PATHS(N)[path], SPLIT); R[f'{d}/{path}'] = cell_summary(bb, d, 'RRR16ref', n, (path,))[path]['R2N']
        g = dict(backbone=bb, split=SPLIT, R2N=R, holds=all(v >= .95 for v in R.values()), seconds=time.time() - t0)
        dump(ROOT / f'results/g13_0_{bb}.json', g); print('G13-0', bb, g, flush=True); return
    for b in ('bart', 't5'):
        f = ROOT / f'results/g13_0_{b}.json'; assert f.exists() and read(f)['holds'], f'G13-0 has not passed on {b} (stop rule)'
    out = dict(split=SPLIT, rrr16={}, editors={}, verdicts={}, comparison={})
    for d in ('month', 'weekday'):
        n = len(worlds5(d, SPLIT)); N = len(S.states(d)); fits, _ = rrr16_refit(bb, d); rrr = {op: RRRop(fits[op]) for op in ('plus', 'minus')}
        run_chain12(eng, bb, d, 'RRR16ref', rrr, 'alt', PATHS(N)['alt'], SPLIT)
        out['rrr16'][d] = dict(chains=cell_summary(bb, d, 'RRR16ref', n), wl=wl_shares(bb, d, rrr, SPLIT))
    for method, r in trained(bb).items():
        d = r['domain']; n = len(worlds5(d, SPLIT)); N = len(S.states(d)); ed = load_editor9(eng, ROOT / r['path']); ops = {op: ed[op] for op in ('plus', 'minus')}; t1 = time.time()
        for path, ol in PATHS(N).items(): run_chain12(eng, bb, d, method, ops, path, ol, SPLIT)
        c = dict(unit=r['unit'], objective=r['objective'], domain=d, seed=r['seed'], admitted=bool(r['admitted']), chains=cell_summary(bb, d, method, n),
                 wl=wl_shares(bb, d, ops, SPLIT), dist_from_init=r['dist_from_init'], train_terms=r['train_terms'], dev_step1=r['dev_step1'])
        out['editors'][method] = c
        print('ws13', bb, method, {p: round(c['chains'][p]['R2N'], 3) for p in ('plus', 'minus', 'alt')}, 'D', c['chains']['D'], round(time.time() - t1), flush=True)
    for u, obj, d in WS13:
        out['verdicts'][f'{obj}/{d}'] = dict(unit=u, **ws_verdict([c for c in out['editors'].values() if c['objective'] == obj and c['domain'] == d]))
    v12 = read(V12DIR / f'results/ws_{bb}.json')['editors']
    for d in ('month', 'weekday'):
        row = lambda c: dict(plus_R2N=c['chains']['plus']['R2N'], in_plane=c['wl']['slot_in_plane'], dist_plus=c['dist_from_init']['plus']['delta'])
        c1 = {k: row(c) for k, c in v12.items() if k.startswith('WS-C1_s') and '_a' not in k} if d == 'month' else \
             {k: row(c) for k, c in out['editors'].items() if c['objective'] == 'WS-C1' and c['domain'] == d}
        c3 = {k: row(c) for k, c in out['editors'].items() if c['objective'] == 'WS-C3U4' and c['domain'] == d}
        out['comparison'][d] = {'WS-C3U4': c3, 'WS-C1': c1, 'WS-C1_source': 'v12 WS (seeds 56-58)' if d == 'month' else 'this round (seeds 59-61)'}
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0; dump(ROOT / f'results/ws13_{bb}.json', out); print('ws13 verdicts', bb, out['verdicts'], flush=True)


def smoke(bb):
    """Rule 10 smoke test (before the lock): one editor (the first trained one of this backbone), the first 8 dev worlds, 3 steps of each path."""
    lib11.SHARDS = ROOT / 'local/smoke/shards'; lib11.SHARDS.mkdir(parents=True, exist_ok=True); eng = engine8(bb)
    method, r = next(iter(trained(bb).items())); d = r['domain']; N = len(S.states(d)); ed = load_editor9(eng, ROOT / r['path']); ops = {op: ed[op] for op in ('plus', 'minus')}
    for path, ol in PATHS(N).items(): run_chain12(eng, bb, d, method, ops, path, ol[:3], 'dev', limit=8)
    recs = {p: [x for f in files('chain', bb, d, 'natural', method, p, 8) for x in rows(f)] for p in PATHS(N)}
    out = dict(method=method, paths={p: dict(records=len(v), R3=float(np.mean([x['trajectory_success'] for x in v if x['step'] == 3])), keys=sorted(v[0])) for p, v in recs.items()},
               wl_dev=wl_shares(bb, d, ops, 'dev'))
    dump(ROOT / f'local/smoke/ws13_chains_smoke_{bb}.json', out); print('ws13 smoke', bb, method, {p: (o['records'], o['R3']) for p, o in out['paths'].items()}, out['wl_dev'], flush=True)


if __name__ == '__main__':
    main()
