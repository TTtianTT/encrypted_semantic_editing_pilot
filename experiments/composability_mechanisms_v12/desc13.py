"""v13 descriptive units added before the lock (PLAN v13 section 5 items 3 and 7; not locked tests). --part wscref | alt [--inventory]
[--backbone bart|t5].
WSC-ref (section 5 item 3): the C3-U4 editors trained from the identity that Table 1's C3-U4 rows use (fifth round,
  composability_mechanisms_v4: BART-base C3U4v4 seeds 42-44, T5Gemma 2B-2B C3U4n seeds 42-43; month), and the fifth round's weekday
  editors of the same recipe if any (none: the fifth round trained C3-U4 on month for BART-base and T5Gemma and on hour for BART-base
  only; its weekday editors are C1, C1-U4, C1-UN and C3-n). Measure: R_2N (t = 24) of the alternating chain and of the two one-way
  chains on confirm5. The fifth round's per-world shards (results/shards, gitignored, main checkout) cover exactly these 160 confirm5
  worlds (data/month/worlds.jsonl of the fifth round is the confirm5 file v13 reads); they are reused (trajectory_success at step 24) and
  their source is written into the output; an editor-path without full records would be decoded (none is expected). Shown beside WSC's
  per-seed R_2N of the three paths (results/ws13_<bb>.json). Output results/wscref.json.
ALT (section 5 item 7): the state-supervised seed-cells of the v12 MP locked population on BART-base and T5Gemma 2B-2B, i.e. the editors
  of LC's state-supervised units (results/lc_population.json, include; one editor per (backbone, domain, round, editor, seed, split)).
  Measure: R_2N of the alternating chain (plus, minus, plus, ...; 2N steps) on each cell's original confirmation set. Stored per-world
  records of the source round (results/shards, the cell's method and path 'alt', every world and steps 1..2N) are reused; otherwise the
  chain is decoded here (greedy, at every step, as LC's chain with the alternating operation list). Summary per (family, backbone,
  domain) and every seed-cell with R_2N < 0.90. symmetry_composability_v1 (v1) stored alternating chains from state 0
  (chain_<d>_C3_s<seed>_alternating_from_0), not from each world's start: not the same chain, so its cells are decoded. Outputs results/alt_inventory.json (--inventory: record coverage only, no value read),
  results/alt_<bb>.json, results/shards/alt/<cell>.jsonl.gz.
Both parts run only after the lock (except --inventory, which reads file coverage, not values)."""
import gzip
import time
from collections import defaultdict
from lib13 import *
import lc as LC

V5R = V5DIR / 'results/shards'
WSCREF = {'bart': ('C3U4v4', (42, 43, 44)), 't5': ('C3U4n', (42, 43))}


def path_records(shdir, bb, d, method, path, T):
    """{world_id: trajectory_success at step T} from a round's per-world shards, or {}."""
    out = {}
    for f in sorted(shdir.glob(f'chain_{bb}_{d}_natural_{method}_{path}_from_start_*.jsonl')):
        for r in rows(f):
            if r['step'] == T: out[r['world_id']] = bool(r['trajectory_success'])
    return out


def wscref():
    assert lock_ok(), 'WSC-ref values only after the lock'
    d = 'month'; T = 2 * len(S.states(d)); W = [w['world_id'] for w in worlds5(d, 'confirm5')]; out = dict(domain=d, split='confirm5', t=T, worlds=len(W), editors={})
    for bb, (m, seeds) in WSCREF.items():
        for s in seeds:
            e = {}
            for p in ('plus', 'minus', 'alt'):
                r = path_records(V5R, bb, d, f'{m}_s{s}', p, T)
                assert sorted(r) == sorted(W), f'{bb} {m} s{s} {p}: stored records do not cover confirm5 ({len(r)} of {len(W)}); decode needed'
                e[p] = dict(R2N=float(np.mean([r[w] for w in W])), n=len(W), source=f'composability_mechanisms_v4/results/shards/chain_{bb}_{d}_natural_{m}_s{s}_{p}_from_start_*.jsonl')
            out['editors'][f'{bb}/{m}_s{s}'] = e
    out['weekday'] = 'none: the fifth round trained no weekday C3-U4 editor (weekday: C1, C1-U4, C1-UN, C3-n)'
    wsc = {}
    for bb in ('bart', 't5'):
        f = ROOT / f'results/ws13_{bb}.json'
        if f.exists():
            for k, c in read(f)['editors'].items():
                if c['objective'] == 'WS-C3U4' and c['domain'] == 'month': wsc[f'{bb}/{k}'] = {p: c['chains'][p]['R2N'] for p in ('plus', 'minus', 'alt')} | dict(admitted=c['admitted'])
    out['wsc_side_by_side'] = wsc
    dump(ROOT / 'results/wscref.json', out); print(json.dumps(out, indent=1)[:4000], flush=True)


def alt_cells(bb=None):
    cells = {}
    for u in read(LC.POP)['units']:
        if not (u['include'] and u['family'] == 'state-supervised') or (bb and u['backbone'] != bb): continue
        k = (u['backbone'], u['domain'], u['round'], u['editor'], u['seed'], u['split'])
        if k not in cells: cells[k] = dict(u, path='alt', oneway_paths=[])
        cells[k]['oneway_paths'].append(u['path'])
    return cells


def cell_name(u):
    return LC.unit_name(u)          # path 'alt'


def stored_alt(u):
    """LC.stored_records with path 'alt': {world_id: [trajectory_success at steps 1..2N]} or None."""
    return LC.stored_records(u)


def plus_first(u):
    """The stored alternating chain starts with plus (operation field of a step-1 and a step-2 record, where the field exists)."""
    rd = LC.ROUND_DIR[u['round']]; m = LC.stored_method(u)
    fs = sorted((rd / 'results/shards').glob(f"chain_{u['backbone']}_{u['domain']}_natural_{m}_alt_from_start_*.jsonl"))
    r = [x for x in rows(fs[0]) if x['step'] in (1, 2)] if fs else []
    ops = {x['step']: x.get('operation') for x in r}
    return bool(fs) and ops.get(1) in ('plus', None) and ops.get(2) in ('minus', None)


def full_cover(u, st):
    return st is not None and plus_first(u) and sorted(st) == sorted(w['world_id'] for w in worlds5(u['domain'], u['split'])) and all(len(v) >= 2 * u['N'] for v in st.values())


def inventory():
    cells = alt_cells(); out = {}
    for k, u in cells.items():
        st = stored_alt(u); out[cell_name(u)] = dict(backbone=u['backbone'], domain=u['domain'], round=u['round'], editor=u['editor'], seed=u['seed'], split=u['split'], N=u['N'],
                                                    worlds=u['worlds'], stored_alt_worlds=len(st) if st else 0, stored_alt_min_steps=min(len(v) for v in st.values()) if st else 0,
                                                    reuse=full_cover(u, st), gpu_seconds_est_2N=u['gpu_seconds_est'] / 2 if not full_cover(u, st) else 0.0)
    s = dict(cells=len(out), reuse=sum(v['reuse'] for v in out.values()), decode=sum(not v['reuse'] for v in out.values()),
             decode_gpu_hours_est=sum(v['gpu_seconds_est_2N'] for v in out.values()) / 3600,
             by_backbone_domain_round_editor=dict(Counter(f"{v['backbone']}/{v['domain']}/{v['round']}/{v['editor']}/{'reuse' if v['reuse'] else 'decode'}" for v in out.values())))
    dump(ROOT / 'results/alt_inventory.json', dict(summary=s, cells=out)); print(json.dumps(s, indent=1), flush=True)


@torch.no_grad()
def alt_chain(eng, u, ops):
    """LC.lc_chain with the alternating operation list (plus first), 2N steps, on the cell's original confirmation set."""
    assert lock_ok(); bb, d, split = u['backbone'], u['domain'], u['split']; T = 2 * u['N']
    ws = worlds5(d, split); n = len(ws); C = {s: cache5(bb, d, split, s) for s in S.states(d)}; t = tmpl(d); model = LC.vote_model12(bb, d)
    pos = LC.cell_slots(bb, d, split)[:n].to(DEV); ar = torch.arange(n, device=DEV)
    Cw = torch.stack([C[s]['h'][:n].to(DEV)[ar, pos].double() for s in S.states(d)], 1)
    state = [w['start_state'] for w in ws]
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    ok = [True] * n; recs = []
    for step in range(1, T + 1):
        op = ('plus', 'minus')[(step - 1) % 2]; prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, op, 'natural') for s in state]; h = apply_op(ops[op], h, m, prev)
        out = dec(eng, h, m); am = readout(h, m, pos, Cw, model)['full']
        for j, w in enumerate(ws):
            sc = Ev.score(out[j]['text'], S.gold(w, state[j], t), w, out[j]['ended']); ok[j] = ok[j] and sc['success']
            recs.append(dict(world_id=w['world_id'], step=step, operation=op, state=state[j], success=sc['success'], trajectory_success=ok[j], argmax_full=am[j], text=out[j]['text']))
    return recs


def alt_run(bb):
    assert lock_ok(), 'ALT only after the lock'; t0 = time.time(); of = ROOT / f'results/alt_{bb}.json'; out = read(of) if of.exists() else dict(cells={})
    sh = ROOT / 'results/shards/alt'; sh.mkdir(parents=True, exist_ok=True); eng = None
    for k, u in alt_cells(bb).items():
        nm = cell_name(u)
        if nm in out['cells']: continue
        t1 = time.time(); st = stored_alt(u); T = 2 * u['N']
        if full_cover(u, st):
            R = float(np.mean([v[T - 1] for v in st.values()])); o = dict(source='reused', source_dir=str(LC.ROUND_DIR[u['round']].relative_to(EXP) / 'results/shards'), n=len(st))
            first = [next((i + 1 for i, x in enumerate(v[:T]) if not x), None) for v in st.values()]
        else:
            if eng is None: eng = engine8(bb)
            ops = LC.unit_ops(u, {bb: eng.d})[2](); recs = alt_chain(eng, u, ops)
            with gzip.open(sh / f'{nm}.jsonl.gz', 'wt') as g: g.write('\n'.join(json.dumps(x) for x in recs) + '\n')
            by = defaultdict(dict)
            for r in recs: by[r['world_id']][r['step']] = r
            R = float(np.mean([v[T]['trajectory_success'] for v in by.values()])); o = dict(source='decoded', n=len(by),
                                                                                           latent_R2N_desc=float(np.mean([all(v[i]['argmax_full'] == v[i]['state'] for i in range(1, T + 1)) for v in by.values()])))
            first = [next((i for i in range(1, T + 1) if not v[i]['trajectory_success']), None) for v in by.values()]
        o.update(backbone=bb, domain=u['domain'], round=u['round'], editor=u['editor'], seed=u['seed'], split=u['split'], N=u['N'], family_tag=u['editor_id'].split('/')[-2],
                 t=T, R2N_alt=R, oneway_paths_in_LC=u['oneway_paths'], first_fail=dict(Counter(x for x in first if x)), seconds=time.time() - t1)
        out['cells'][nm] = o; dump(of, out); print('alt', nm, json.dumps({x: o[x] for x in ('source', 'n', 'R2N_alt')}), flush=True)
    if eng is not None: out['resources'] = eng.resources()
    out['seconds'] = time.time() - t0; dump(of, out)


def main():
    require_slurm(); a = sys.argv
    part = a[a.index('--part') + 1]
    if part == 'wscref': return wscref()
    if '--inventory' in a: return inventory()
    return alt_run(a[a.index('--backbone') + 1])


if __name__ == '__main__':
    main()
