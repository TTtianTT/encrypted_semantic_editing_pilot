"""v13 LC: two cycles and after (GPU; PLAN v13 LC). --check | --smoke | --run [--backbone bart|t5].
Population: results/lc_population.json (lc_inventory.py; units with stored decoded one-way R_2N >= 0.90). Per unit, on its original
confirmation set, the one-way chain of the unit's path is decoded at every step (greedy) for 4N steps from each world's start;
R_4N = share of worlds correct at every step 1..4N. Steps 1..2N are re-decoded and compared per world with the stored per-world records
(the round's results/shards, editor name and seed in the file name) where these exist, else with the stored aggregate R_2N; disagreements
are listed. Every step also records the locked vote readout (argmax_full) of the edited slot (descriptive, after the lock: the latent
prediction of R_4N = share of worlds whose readout equals the gold state at every step 1..4N).
Hypotheses (locked; over all units): H-2N-holds if >= 90% of the units have R_4N >= 0.90; H-2N-fails if fewer than 70% do; else mixed.
Descriptive: per (family, domain, path, backbone); the first failing step of every unit with R_4N < 0.90.
--check (before the lock; no forward pass): resolve and load every unit's operators, caches, slot positions and readout, and locate the
stored per-world records (their step-2N rate against the stored R_2N). --smoke (rule 10): one unit, the first 8 confirmation worlds, at
most 2N steps (nothing past 2N), compared per world with the stored records; outputs under local/smoke. --run: after the lock only.
Outputs: results/lc_check.json, results/lc_<bb>.json, results/shards/lc/<unit>.jsonl.gz."""
import gzip
from collections import defaultdict
import time
import types
from lib13 import *

POP = ROOT / 'results/lc_population.json'
ROUND_DIR = {'v1': V1, 'v3': V3DIR, 'v4': V4DIR, 'v5': V5DIR, 'v6': V6DIR, 'v7': V7DIR, 'v8': V8DIR, 'v9': V9DIR, 'v10': V10DIR}


# ---- verbatim from v12 mp_screen.py (composability_mechanisms_v11): the locked resolution of the MP population's checkpoints
def slots_v1(bb, d, split):
    tab = read(V4DIR / 'data/slot_positions.json')[bb]
    if d not in tab: tab = read(V3DIR / 'data/slot_positions.json')[bb]
    sp = tab[d]; assert 'all' in sp, (bb, d); return torch.tensor([sp['all']] * len(worlds5(d, split)))


def vote_model12(bb, d):
    if d != 'egoside': return vote_model(bb, d)
    m = read(V3DIR / 'protocol.json')['calib'][bb][d]['models']
    return dict(P=planes(bb, d), lams={k: torch.tensor(v['lam'], dtype=torch.float64) for k, v in m.items()})


def cell_slots(bb, d, split):
    return slots_v1(bb, d, split) if split == 'confirm' else slots(bb, d, split)


def _p(x):
    return x if isinstance(x, str) else x['path']


def resolve(c, dims):
    bb, d, s, e, rd = c['backbone'], c['domain'], c['seed'], c['editor'], c['round']; eng = types.SimpleNamespace(d=dims[bb]); split = c['split']
    be = lambda p: (p, 'load_editor', lambda: (lambda ed: {op: ed[op] for op in ('plus', 'minus')})(load_editor(eng, p)))
    b9 = lambda p: (p, 'load_editor9', lambda: (lambda ed: {op: ed[op] for op in ('plus', 'minus')})(load_editor9(eng, p)))
    sl = lambda p: (p, 'slot_ops_from', lambda: slot_ops_from(p, dims[bb], cell_slots(bb, d, split)))
    if rd == 'v1' and e == 'C3': return be(V1 / f'local/e1_C3_{d}_s{s}_0600.pt')
    if rd == 'v3' and e in ('C3_l3', 'C3_l10', 'C3_rrrinit'): return be(V3DIR / f"local/a_C3_{e[3:]}_{d}_s{s}.pt")
    if rd == 'v4' and e == 'C3U4': return be(V4DIR / f'local/u_C3U4_{d}_s{s}_u{read(V4DIR / "results/u_train.json")[f"C3U4/{d}/s{s}"]["updates"]}.pt')
    if rd == 'v4' and e == 'P2C3': return be(V4DIR / f'local/p2_a_C3_6000_{d}_s{s}.pt')
    if rd == 'v5' and e in ('P2b', 'P2c'): return be(V4DIR / f"local/p2_{'b_L2_600' if e == 'P2b' else 'c_L2_6000'}_{d}_s{s}.pt")
    if rd == 'v5' and e in ('C3n1200', 'C3n2400', 'C3U4n'): return be(V5DIR / read(V5DIR / f'results/train_new_{bb}_L.json')[f'{e}/{d}/s{s}']['path'])
    if rd == 'v6' and e.startswith('C3n'): return be(V6DIR / _p(read(V6DIR / 'results/train_new_bart_C.json')[f'{e}/{d}/s{s}']))
    if rd == 'v6' and e == 'SC3U4': return sl(V6DIR / _p(read(V6DIR / 'results/train_new_bart_M.json')[f'SC3U4/{d}/s{s}']))
    if rd == 'v7' and e.startswith('C3n') and e.endswith('s7'): return be(V7DIR / read(V7DIR / 'results/train_new_bart_C.json')[f'{e[:-2]}/{d}/s{s}']['path'])
    if rd == 'v8' and e == 'SC3U4nat': return sl(V8DIR / f'local/n8_bart_SC3U4_{d}_s{s}_u1200.pt')
    if rd == 'v9' and e in ('C3U4', 'LoReFTC3U4') and bb in ('bart', 't5'): return b9(V9DIR / f'local/n9_{bb}_{e}_{d}_s{s}_u1200.pt')
    raise KeyError(f'unresolved cell {rd} {e} {bb} {d} s{s}')
# ---- end of the verbatim part


def unit_ops(u, dims):
    """(ops thunk, checkpoint, loader) of a unit: the MP resolution for state-supervised seed-cells; the closed-form operators."""
    bb, d = u['backbone'], u['domain']
    if u['family'] == 'state-supervised': return resolve(u, dims)
    if u['family'] == 'closed-form RRR-16': return (str(V4DIR / f'local/{bb}_rrr_{d}_natural_base.pt'), 'base_ops', lambda: base_ops(bb, d))
    r = u['N'] - 1
    return (str(V10DIR / f'local/rk_{bb}_{d}.pt'), 'rk slot', lambda: {op: SlotRRRop(rk_fits(bb, d)['slot'][op, r], slots(bb, d, u['split'])) for op in ('plus', 'minus')})


def unit_name(u):
    tag = u['editor_id'].split('/')[-2] if u['family'] == 'state-supervised' else 'RRR16' if u['family'] == 'closed-form RRR-16' else u['editor']
    return f"{u['backbone']}_{u['domain']}_{tag}" + \
           (f"_s{u['seed']}" if u['seed'] is not None else '') + f"_{u['path']}"


def stored_method(u):
    if u['family'] == 'closed-form RRR-16': return 'F_empty'
    if u['family'] == 'closed-form S-RRR (N-1)': return u['editor']
    return f"{u['editor']}_s{u['seed']}"


def stored_records(u):
    """{world_id: [trajectory_success at steps 1..2N]} from the source round's per-world shards, or None."""
    rd = ROUND_DIR[u['round']]
    pat = f"chain_{u['domain']}_{stored_method(u)}_{u['path']}_from_start_*.jsonl" if u['round'] == 'v1' else \
          f"chain_{u['backbone']}_{u['domain']}_natural_{stored_method(u)}_{u['path']}_from_start_*.jsonl"          # v1 (BART only): no backbone or text tag
    fs = sorted((rd / 'results/shards').glob(pat))
    if not fs: return None
    out = defaultdict(dict)
    for f in fs:
        for x in rows(f):
            if x['step'] <= 2 * u['N']: out[x['world_id']][x['step']] = bool(x['trajectory_success'])
    return {w: [v[k] for k in sorted(v)] for w, v in out.items()}


def dims_of():
    return {bb: int(cache5(bb, 'month', 'confirm5', 0)['h'].shape[-1]) for bb in ('bart', 't5')}


@torch.no_grad()
def lc_chain(eng, u, ops, steps, limit=None):
    bb, d, split = u['backbone'], u['domain'], u['split']
    if steps > 2 * u['N']: assert lock_ok(), 'LC: nothing past 2N before the lock'
    ws = worlds5(d, split)[:limit]; n = len(ws); C = {s: cache5(bb, d, split, s) for s in S.states(d)}; t = tmpl(d); model = vote_model12(bb, d)
    pos = cell_slots(bb, d, split)[:n].to(DEV); ar = torch.arange(n, device=DEV)
    Cw = torch.stack([C[s]['h'][:n].to(DEV)[ar, pos].double() for s in S.states(d)], 1)
    state = [w['start_state'] for w in ws]
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    ok = [True] * n; lat = [True] * n; recs = []
    for step in range(1, steps + 1):
        op = u['path']; prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, op, 'natural') for s in state]; h = apply_op(ops[op], h, m, prev)
        out = dec(eng, h, m); am = readout(h, m, pos, Cw, model)['full']
        for j, w in enumerate(ws):
            g = S.gold(w, state[j], t); sc = Ev.score(out[j]['text'], g, w, out[j]['ended']); ok[j] = ok[j] and sc['success']; lat[j] = lat[j] and am[j] == state[j]
            recs.append(dict(world_id=w['world_id'], step=step, state=state[j], success=sc['success'], trajectory_success=ok[j], argmax_full=am[j],
                             latent_trajectory=lat[j], text=out[j]['text']))
    return recs, n


def summarise(u, recs, n, stored):
    T = max(r['step'] for r in recs); by = defaultdict(dict)
    for r in recs: by[r['world_id']][r['step']] = r
    R = lambda k: float(np.mean([v[k]['trajectory_success'] for v in by.values()]))
    first = [min((k for k in sorted(v) if not v[k]['trajectory_success']), default=None) for v in by.values()]
    o = dict(n=n, steps=T, R2N_redecoded=R(min(T, 2 * u['N'])), R_T=R(T), latent_R_T=float(np.mean([v[T]['latent_trajectory'] for v in by.values()])),
             first_fail_steps=sorted(x for x in first if x is not None))
    if stored is not None:
        mis = [(w, k + 1) for w, v in by.items() if w in stored for k, x in enumerate(stored[w][:min(T, 2 * u['N'])]) if v[k + 1]['trajectory_success'] != x]
        o['per_world_check'] = dict(compared_worlds=sum(1 for w in by if w in stored), mismatches=len(mis), first_mismatches=mis[:20])
    else: o['per_world_check'] = None
    o['stored_R2N'] = u['stored_R2N']; return o


def check():
    pop = read(POP); dims = dims_of(); out = {}
    for u in [x for x in pop['units'] if x['include']]:
        k = unit_name(u); t1 = time.time()
        try:
            path, loader, th = unit_ops(u, dims); ops = th(); ws = worlds5(u['domain'], u['split']); C = cache5(u['backbone'], u['domain'], u['split'], 0)
            pos = cell_slots(u['backbone'], u['domain'], u['split']); vote_model12(u['backbone'], u['domain']); st = stored_records(u)
            srate = float(np.mean([v[-1] for v in st.values()])) if st else None
            out[k] = dict(ok=True, checkpoint=str(path), loader=loader, worlds=len(ws), cache_rows=int(C['h'].shape[0]), slots=len(pos), stored_per_world=st is not None,
                          stored_worlds=len(st) if st else 0, stored_steps=min(len(v) for v in st.values()) if st else None, stored_step2N_rate=srate,
                          agrees_with_stored_R2N=None if srate is None else abs(srate - u['stored_R2N']) < 1e-9, seconds=time.time() - t1)
        except Exception as ex: out[k] = dict(ok=False, error=repr(ex))
        print('lc check', k, json.dumps(out[k])[:300], flush=True)
    s = dict(units=len(out), ok=sum(v['ok'] for v in out.values()), with_per_world=sum(1 for v in out.values() if v.get('stored_per_world')),
             per_world_agree=sum(1 for v in out.values() if v.get('agrees_with_stored_R2N')), per_world_disagree=[k for k, v in out.items() if v.get('agrees_with_stored_R2N') is False])
    dump(ROOT / 'results/lc_check.json', dict(summary=s, units=out)); print('lc check summary', json.dumps(s), flush=True)


def main():
    require_slurm()
    if '--check' in sys.argv: return check()
    bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv; t0 = time.time()
    if not smoke: assert lock_ok(), 'LC chains only after the lock'
    eng = engine8(bb); dims = {bb: eng.d}; units = [x for x in read(POP)['units'] if x['include'] and x['backbone'] == bb]
    if smoke:
        k = sys.argv[sys.argv.index('--unit') + 1]; units = [u for u in units if unit_name(u) == k]; assert len(units) == 1, k
    sh = ROOT / ('local/smoke/lc' if smoke else 'results/shards/lc'); sh.mkdir(parents=True, exist_ok=True)
    of = ROOT / ('local/smoke/lc_smoke.json' if smoke else f'results/lc_{bb}.json'); out = read(of) if of.exists() and not smoke else dict(units={})
    for u in units:
        k = unit_name(u)
        if k in out['units']: continue
        t1 = time.time(); ops = unit_ops(u, dims)[2](); steps = 2 * u['N'] if smoke else 4 * u['N']
        recs, n = lc_chain(eng, u, ops, steps, limit=8 if smoke else None)
        with gzip.open(sh / f'{k}.jsonl.gz', 'wt') as g: g.write('\n'.join(json.dumps(x) for x in recs) + '\n')
        o = summarise(u, recs, n, stored_records(u)); o.update(family=u['family'], domain=u['domain'], path=u['path'], seconds=time.time() - t1)
        out['units'][k] = o; dump(of, out); print('lc', bb, k, json.dumps({x: o[x] for x in ('n', 'steps', 'R2N_redecoded', 'stored_R2N', 'R_T', 'per_world_check')})[:400], flush=True)
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0; dump(of, out)


if __name__ == '__main__':
    main()
