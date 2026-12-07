"""v14 runs after the lock (GPU; PLAN v14 sections 2, 3 items 4-5 and 5). --backbone bart|t5 --part P (P below). Every part asserts the
lock (protocol.json) and is idempotent (finished editors / units are skipped). Decoding: greedy at every step (v13 code: ws13_chains.py and
lc.py, copied verbatim from composability_mechanisms_v12 and imported here).
- gate (G14-0): the RRR-16 refit's one-way plus and minus chains (2N) on confirm5 month and hour; holds iff all four R_2N >= 0.95.
  results/g14_0_<bb>.json. Every later part asserts G14-0 holds on both backbones.
- wl2: WL2-ws and WL2-id (month, seeds 62-64): plus, minus, alternating chains of 2N on confirm5 (ws13_chains.run_chain12), R_1, R_2,
  R_2N, D (ws13_chains.cell_summary), the step-1 write shares (slot in-plane / off-plane / context; ws13_chains.wl_shares), distance from
  the start; verdict of WL2-ws per backbone (ws13_chains.ws_verdict: H-ws-stay / H-ws-leave / mixed), WL2-id descriptive; reference: the
  RRR-16 refit's alternating chain. SIM-vs-DEC (section 5 item 4): per editor and path, the latent simulation (locked vote readout
  argmax_full of the chain's own latent at every step, recorded with each decoded step; the same readout and dynamics as
  lib11.simulate_chain) R_2N against the decoded R_2N, and the per-world agreement. results/wl2_<bb>.json.
- au: AU editors (BART-base hour 2400 updates, T5Gemma month 1200 updates; seeds 62-64): plus, minus and alternating chains of 4N on
  confirm5 (R_2N read at step 2N, R_4N descriptive), R_1, R_2, D, training terms; verdict per cell over the admitted seeds (>= 2): H-au-alt
  if >= 2 seeds alternating R_2N >= 0.90, H-au-noalt if >= 2 seeds <= 0.50, else mixed; reference: the original C3-U4 alternating R_2N
  (v13 ALT records, BART hour s42 / s44; T5Gemma month s42 / s43); SIM-vs-DEC as above. results/au_<bb>.json.
- aut (AU-train, section 5 item 4): every AU editor and the reference C3-U4 editors (fifth round C3U4n: BART-base hour s42-44, T5Gemma
  month s42-43), alternating chain of 2N from 160 (training world, start state) pairs (aut_sample: fixed sample, seed AUT_SEED,
  recorded in the lock; the training split has 96 worlds); R_2N and the first failing step per chain; the latent simulation alongside. results/aut_<bb>.json.
- lc2b-srrr / lc2b-rest (LC2 (b), (c)): one-way chains of 10N on each unit's split (results/lc2_population.json, b.units_list; S-RRR (N-1)
  locked; RRR-16 and Table-1 C3-U4 descriptive); per unit R_k for k = 1..10N, the hazard per step, the median slot distance to the gold
  state's clean encoding (in chords) per step; steps 1..4N compared per world with v13 LC (composability_mechanisms_v12
  results/shards/lc) where it exists, else steps 1..2N with the stored source-round records. results/lc2b_<bb>.json.
- lc2a (LC2 (a), locked): alternating chains of 4N on each unit's original confirmation set (a.units_list, include); R_4N; steps 1..2N
  compared per world with the stored records (v13 ALT shards for the cells ALT decoded, else the source round's shards).
  results/lc2a_<bb>.json.
Shards: results/shards/<part>/<unit>.jsonl.gz (lc2a, lc2b, aut); ws13_chains' shard files for gate, wl2 and au (results/shards)."""
import gzip
import random
import time
from collections import Counter, defaultdict
from lib14 import *
import ws13_chains as WC
import lc as LC

SPLIT = 'confirm5'
AUT_SEED, AUT_N = 3141, 160
PATHS = lambda N, k=2: {'plus': ['plus'] * (k * N), 'minus': ['minus'] * (k * N), 'alt': [('plus', 'minus')[i % 2] for i in range(k * N)]}
REF_C3U4 = {('bart', 'hour'): [('v5', 'C3U4n', s) for s in (42, 43, 44)], ('t5', 'month'): [('v5', 'C3U4n', s) for s in (42, 43)]}
POP2 = ROOT / 'results/lc2_population.json'
V13POP = V13DIR / 'results/lc_population.json'


def gate_ok():
    """DEVIATIONS 9 (PLAN v14 section 6 item 1): on T5Gemma hour the gate is the base operator's retest (gate14b.py, RRR-32); the rank-16
    refit's hour result is a description. Every other gate cell as locked."""
    f = ROOT / 'results/g14_0_bart.json'; assert f.exists() and read(f)['holds'], 'G14-0 has not passed on bart (stop rule)'
    t = read(ROOT / 'results/g14_0_t5.json'); assert all(v >= .95 for k, v in t['R2N'].items() if k.startswith('month/')), 'G14-0 has not passed on t5 month (stop rule)'
    b = ROOT / 'results/g14_0b_t5.json'; assert b.exists() and read(b)['holds'], 'G14-0 retest (base operator) has not passed on t5 hour (stop rule)'


def sim_vs_dec(bb, d, method, path, n, T):
    """From the decoded shards: per world, decoded trajectory success at step T and the latent trajectory (argmax_full == gold at every step <= T)."""
    by = defaultdict(dict)
    for f in files('chain', bb, d, 'natural', method, path, n):
        for r in rows(f): by[r['world_id']][r['step']] = r
    dec_ok = [v[T]['trajectory_success'] for v in by.values()]; sim_ok = [all(v[k]['argmax_full'] == v[k]['state'] for k in range(1, T + 1)) for v in by.values()]
    return dict(t=T, worlds=len(by), R_dec=float(np.mean(dec_ok)), R_sim=float(np.mean(sim_ok)), agree=float(np.mean([a == b for a, b in zip(dec_ok, sim_ok)])),
                sim_ok_dec_fail=sum(1 for a, b in zip(dec_ok, sim_ok) if b and not a), sim_fail_dec_ok=sum(1 for a, b in zip(dec_ok, sim_ok) if a and not b))


def R_at(bb, d, method, path, n, k):
    return float(np.mean([r['trajectory_success'] for f in files('chain', bb, d, 'natural', method, path, n) for r in rows(f) if r['step'] == k]))


def editors14(bb, unit):
    out = {}
    for name, u in UNITS14.items():
        if u['backbone'] != bb or u['unit'] != unit: continue
        for s in SEEDS14:
            r = read(rec_path(name, s)); out[f'{tag(name)}_s{s}'] = r
    return out


def part_gate(eng, bb):
    R = {}; t0 = time.time()
    for d in ('month', 'hour'):
        n = len(worlds5(d, SPLIT)); N = len(S.states(d)); fits, _ = rrr16_refit(bb, d); rrr = {op: RRRop(fits[op]) for op in ('plus', 'minus')}
        for path in ('plus', 'minus'):
            WC.run_chain12(eng, bb, d, 'RRR16ref', rrr, path, PATHS(N)[path], SPLIT); R[f'{d}/{path}'] = WC.cell_summary(bb, d, 'RRR16ref', n, (path,))[path]['R2N']
    g = dict(backbone=bb, split=SPLIT, R2N=R, n=160, holds=all(v >= .95 for v in R.values()), seconds=time.time() - t0)
    dump(ROOT / f'results/g14_0_{bb}.json', g); print('G14-0', bb, json.dumps(g), flush=True)


def part_wl2(eng, bb):
    gate_ok(); of = ROOT / f'results/wl2_{bb}.json'; out = read(of) if of.exists() else dict(split=SPLIT, editors={}); d = 'month'
    n = len(worlds5(d, SPLIT)); N = len(S.states(d)); T = 2 * N
    if 'rrr16' not in out:
        fits, _ = rrr16_refit(bb, d); rrr = {op: RRRop(fits[op]) for op in ('plus', 'minus')}
        WC.run_chain12(eng, bb, d, 'RRR16ref', rrr, 'alt', PATHS(N)['alt'], SPLIT)
        out['rrr16'] = dict(chains=WC.cell_summary(bb, d, 'RRR16ref', n), wl=WC.wl_shares(bb, d, rrr, SPLIT),
                            sim_vs_dec={p: sim_vs_dec(bb, d, 'RRR16ref', p, n, T) for p in ('plus', 'minus', 'alt')}); dump(of, out)
    for unit in ('WL2-ws', 'WL2-id'):
        for k, r in editors14(bb, unit).items():
            if k in out['editors']: continue
            t1 = time.time(); ed = lib11.load_editor9(eng, ROOT / r['path']); ops = {op: ed[op] for op in ('plus', 'minus')}
            for path, ol in PATHS(N).items(): WC.run_chain12(eng, bb, d, k, ops, path, ol, SPLIT)
            c = dict(unit=unit, domain=d, seed=r['seed'], admitted=bool(r['admitted']), chains=WC.cell_summary(bb, d, k, n), wl=WC.wl_shares(bb, d, ops, SPLIT),
                     dist_from_init=r['dist_from_init'], train_terms=r['train_terms'], dev_step1={p: r['dev_step1'][p]['rate'] for p in ('plus', 'minus')},
                     sim_vs_dec={p: sim_vs_dec(bb, d, k, p, n, T) for p in ('plus', 'minus', 'alt')}, seconds=time.time() - t1)
            out['editors'][k] = c; dump(of, out)
            print('wl2', bb, k, {p: round(c['chains'][p]['R2N'], 3) for p in ('plus', 'minus', 'alt')}, 'D', c['chains']['D'],
                  'sim', {p: round(c['sim_vs_dec'][p]['R_sim'], 3) for p in ('plus', 'minus', 'alt')}, flush=True)
    out['verdict_ws'] = WC.ws_verdict([c for c in out['editors'].values() if c['unit'] == 'WL2-ws'])
    out['expectation_ws'] = 'H-ws-stay'; out['resources'] = eng.resources(); dump(of, out); print('wl2 verdict', bb, out['verdict_ws'], flush=True)


def au_verdict(cells):
    adm = [c for c in cells if c['admitted']]
    if len(adm) < 2: return dict(verdict='not learned', admitted=len(adm))
    a = sum(1 for c in adm if c['chains']['alt']['R2N'] >= .90); b = sum(1 for c in adm if c['chains']['alt']['R2N'] <= .50)
    return dict(verdict='H-au-alt' if a >= 2 else 'H-au-noalt' if b >= 2 else 'mixed', admitted=len(adm), alt_ge_090=a, alt_le_050=b)


def part_au(eng, bb):
    gate_ok(); of = ROOT / f'results/au_{bb}.json'; out = read(of) if of.exists() else dict(split=SPLIT, editors={})
    for k, r in editors14(bb, 'AU').items():
        if k in out['editors']: continue
        d = r['domain']; n = len(worlds5(d, SPLIT)); N = len(S.states(d)); t1 = time.time()
        ed = lib11.load_editor9(eng, ROOT / r['path']); ops = {op: ed[op] for op in ('plus', 'minus')}
        for path, ol in PATHS(N, 4).items(): WC.run_chain12(eng, bb, d, k, ops, path, ol, SPLIT)
        ch = WC.cell_summary(bb, d, k, n)
        for p in ('plus', 'minus', 'alt'): ch[p]['R4N'] = R_at(bb, d, k, p, n, 4 * N)
        c = dict(unit='AU', domain=d, seed=r['seed'], updates=r['updates'], admitted=bool(r['admitted']), chains=ch, train_terms=r['train_terms'],
                 dev_step1={p: r['dev_step1'][p]['rate'] for p in ('plus', 'minus')},
                 sim_vs_dec={p: sim_vs_dec(bb, d, k, p, n, 2 * N) for p in ('plus', 'minus', 'alt')} | {f'{p}_4N': sim_vs_dec(bb, d, k, p, n, 4 * N) for p in ('plus', 'minus', 'alt')},
                 seconds=time.time() - t1)
        out['editors'][k] = c; dump(of, out)
        print('au', bb, k, {p: (round(ch[p]['R2N'], 3), round(ch[p]['R4N'], 3)) for p in ('plus', 'minus', 'alt')}, 'D', ch['D'],
              'sim', {p: round(c['sim_vs_dec'][p]['R_sim'], 3) for p in ('plus', 'minus', 'alt')}, flush=True)
    out['verdict'] = au_verdict(list(out['editors'].values())); out['expectation'] = 'H-au-alt' if bb == 'bart' else 'none'
    alt = read(V13DIR / f'results/alt_{bb}.json')['cells']; (b_, d_), = [k for k in REF_C3U4 if k[0] == bb]
    out['reference_alt_v13'] = {k: dict(R2N_alt=v['R2N_alt'], n=v['n'], source=v['source']) for k, v in alt.items() if v['domain'] == d_ and v['editor'] == 'C3U4n'}
    out['resources'] = eng.resources(); dump(of, out); print('au verdict', bb, out['verdict'], flush=True)


# ---------------------------------------------------------------- generic chain (LC2, AU-train)
@torch.no_grad()
def chain(eng, u, ops, oplist, world_idx=None, starts=None):
    """LC.lc_chain with an arbitrary operation list and a world subset; also the slot distance to the gold state's clean encoding (in chords:
    the world's mean distance between clean encodings of neighbouring states)."""
    assert lock_ok(); bb, d, split = u['backbone'], u['domain'], u['split']; W = worlds5(d, split)
    idx = list(range(len(W))) if world_idx is None else list(world_idx); ws = [W[i] for i in idx]; n = len(ws); I = torch.tensor(idx)
    C = {s: cache5(bb, d, split, s) for s in S.states(d)}; t = tmpl(d); model = LC.vote_model12(bb, d)
    pos = LC.cell_slots(bb, d, split)[I].to(DEV); ar = torch.arange(n, device=DEV); si = {s: i for i, s in enumerate(S.states(d))}
    Cw = torch.stack([C[s]['h'][I].to(DEV)[ar, pos].double() for s in S.states(d)], 1)
    chord = torch.stack([(Cw[:, si[S.advance(d, x, 'plus', 'natural')]] - Cw[:, si[x]]).norm(dim=-1) for x in S.states(d)], 1).mean(1)
    state = [w['start_state'] for w in ws] if starts is None else list(starts); key = (lambda j: ws[j]['world_id']) if starts is None else (lambda j: f"{ws[j]['world_id']}@{starts[j]}")
    h = torch.stack([C[s]['h'][i] for i, s in zip(idx, state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in zip(idx, state)]).to(DEV)
    ok = [True] * n; lat = [True] * n; recs = []
    for step, op in enumerate(oplist, 1):
        prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, op, 'natural') for s in state]; h = apply_op(ops[op], h, m, prev)
        out = dec(eng, h, m); am = readout(h, m, pos, Cw, model)['full']
        g = torch.tensor([si[s] for s in state], device=DEV); dist = ((h[ar, pos].double() - Cw[ar, g]).norm(dim=-1) / chord).cpu().tolist()
        for j, w in enumerate(ws):
            sc = Ev.score(out[j]['text'], S.gold(w, state[j], t), w, out[j]['ended']); ok[j] = ok[j] and sc['success']; lat[j] = lat[j] and am[j] == state[j]
            recs.append(dict(world_id=w['world_id'], key=key(j), step=step, operation=op, state=state[j], success=sc['success'], trajectory_success=ok[j], argmax_full=am[j],
                             latent_trajectory=lat[j], dist_chords=round(dist[j], 5), text=out[j]['text']))
    return recs, n


def curves(recs):
    by = defaultdict(dict)
    for r in recs: by[r['key']][r['step']] = r
    T = max(r['step'] for r in recs); R = [float(np.mean([v[k]['trajectory_success'] for v in by.values()])) for k in range(1, T + 1)]
    Rl = [float(np.mean([v[k]['latent_trajectory'] for v in by.values()])) for k in range(1, T + 1)]
    hz = [None if (R[k - 1] if k else 1.0) == 0 else ((R[k - 1] if k else 1.0) - R[k]) / (R[k - 1] if k else 1.0) for k in range(T)]
    dist = [float(np.median([v[k]['dist_chords'] for v in by.values()])) for k in range(1, T + 1)]
    first = [next((k for k in range(1, T + 1) if not v[k]['trajectory_success']), None) for v in by.values()]
    return by, dict(T=T, R=R, R_latent=Rl, hazard=hz, dist_median_chords=dist, first_fail=dict(Counter(x for x in first if x)))


def compare(by, stored, K):
    if not stored: return None
    mis = [(w, k + 1) for w, v in by.items() if w in stored for k, x in enumerate(stored[w][:K]) if v[k + 1]['trajectory_success'] != x]
    return dict(compared_worlds=sum(1 for w in by if w in stored), steps=K, mismatches=len(mis), first_mismatches=mis[:20])


def gz_records(f, maxstep):
    out = defaultdict(dict)
    with gzip.open(f, 'rt') as g:
        for line in g:
            if line.strip():
                x = json.loads(line)
                if x['step'] <= maxstep: out[x['world_id']][x['step']] = bool(x['trajectory_success'])
    return {w: [v[k] for k in sorted(v)] for w, v in out.items()}


def v13_units():
    return [u for u in read(V13POP)['units'] if u['include']]


def b_unit(x):
    """lc2 (b) unit -> an LC-style unit dict (closed forms: v13 LC's own unit; Table-1 C3-U4: BART C3U4v4 = fourth-round u_C3U4 (LC 'v4' C3U4),
    T5Gemma C3U4n = fifth-round C3U4n (LC 'v5'))."""
    if x['family'].startswith('closed-form'):
        hit = [u for u in v13_units() if u['family'] == x['family'] and u['backbone'] == x['backbone'] and u['domain'] == x['domain'] and u['path'] == x['path']]
        assert len(hit) == 1, x['key']; return hit[0]
    e, s = x['key'].split('/')[2].split('_s'); s = int(s); rd, ed = ('v4', 'C3U4') if e == 'C3U4v4' else ('v5', 'C3U4n')
    # DEVIATIONS 10: a v13 LC unit is reused only on the population's split; otherwise the unit is built as a state-supervised seed-cell (so that
    # LC.unit_ops resolves the editor itself; before this fix the family 'Table-1 C3-U4' fell through to the S-RRR branch of LC.unit_ops)
    hit = [u for u in v13_units() if (u['round'], u['editor'], u['seed'], u['backbone'], u['domain'], u['path'], u['split']) == (rd, ed, s, x['backbone'], x['domain'], x['path'], x['split'])]
    if hit: return hit[0]
    return dict(family='state-supervised', constructed=True, round=rd, editor=ed, editor_id=f"{x['backbone']}/{x['domain']}/{'u_C3U4' if rd == 'v4' else 'C3U4n'}/s{s}",
                backbone=x['backbone'], domain=x['domain'], seed=s, path=x['path'], N=x['N'], split=x['split'], stored_R2N=None)


def part_lc2b(eng, bb, which):
    gate_ok(); of = ROOT / f'results/lc2b_{bb}.json'; out = read(of) if of.exists() else dict(units={}); sh = ROOT / 'results/shards/lc2b'; sh.mkdir(parents=True, exist_ok=True)
    U = [x for x in read(POP2)['b']['units_list'] if x['backbone'] == bb and (x['locked'] if which == 'srrr' else not x['locked'])]
    for x in U:
        k = x['key']
        if k in out['units']: continue
        t1 = time.time(); u = b_unit(x); ops = LC.unit_ops(u, {bb: eng.d})[2](); N = u['N']
        recs, n = chain(eng, u, ops, [u['path']] * (10 * N))
        nm = LC.unit_name(u)
        with gzip.open(sh / f'{nm}.jsonl.gz', 'wt') as g: g.write('\n'.join(json.dumps(r) for r in recs) + '\n')
        by, cv = curves(recs); v13f = V13DIR / f'results/shards/lc/{nm}.jsonl.gz'
        if v13f.exists() and not u.get('constructed'): chk = dict(source=str(v13f.relative_to(EXP)), **compare(by, gz_records(v13f, 4 * N), 4 * N))
        else:
            if x['family'] == 'Table-1 C3-U4':   # the fifth round's chains of the Table-1 editors (as v13 WSC-ref): method C3U4v4_s<s> / C3U4n_s<s>
                pat = f"chain_{bb}_{u['domain']}_natural_{x['key'].split('/')[2]}_{u['path']}_from_start_*.jsonl"; st = defaultdict(dict)
                for f in sorted((V5DIR / 'results/shards').glob(pat)):
                    for r in rows(f):
                        if r['step'] <= 2 * N: st[r['world_id']][r['step']] = bool(r['trajectory_success'])
                st = {w: [v[q] for q in sorted(v)] for w, v in st.items()}; src = f'composability_mechanisms_v4/results/shards/{pat}'
            else: st, src = LC.stored_records(u), 'source-round shards'
            chk = dict(source=src, **compare(by, st, 2 * N)) if st else None
        o = dict(family=x['family'], locked=x['locked'], domain=u['domain'], path=u['path'], N=N, split=u['split'], n=n, unit_name=nm, R_10N=cv['R'][-1],
                 R_4N=cv['R'][4 * N - 1], R_2N=cv['R'][2 * N - 1], v13_R4N=x.get('v13_R4N'), curves=cv, per_world_check=chk, seconds=time.time() - t1)
        out['units'][k] = o; dump(of, out)
        print('lc2b', bb, k, json.dumps({q: o[q] for q in ('n', 'R_2N', 'R_4N', 'R_10N', 'v13_R4N')}), 'check', chk and chk.get('mismatches'), round(o['seconds']), flush=True)
    out['resources'] = eng.resources(); dump(of, out)


def a_unit(x):
    """lc2 (a) unit -> an LC-style unit dict with path 'alt' (state-supervised: the v13 ALT cell, i.e. a v13 LC unit with path 'alt')."""
    if x['family'] == 'state-supervised':
        hit = {LC.unit_name(dict(u, path='alt')): dict(u, path='alt') for u in v13_units() if u['family'] == 'state-supervised' and u['backbone'] == x['backbone']}
        return hit[x['key']]
    hit = [u for u in v13_units() if u['family'] == x['family'] and u['backbone'] == x['backbone'] and u['domain'] == x['domain']]
    return dict(hit[0], path='alt')


def part_lc2a(eng, bb):
    gate_ok(); of = ROOT / f'results/lc2a_{bb}.json'; out = read(of) if of.exists() else dict(units={}); sh = ROOT / 'results/shards/lc2a'; sh.mkdir(parents=True, exist_ok=True)
    alt13 = read(V13DIR / f'results/alt_{bb}.json')['cells']
    for x in [x for x in read(POP2)['a']['units_list'] if x['include'] and x['backbone'] == bb]:
        k = x['key']
        if k in out['units']: continue
        t1 = time.time(); u = a_unit(x); N = u['N']; assert u['split'] == x['split'] and u['N'] == x['N'], k
        ops = LC.unit_ops(u, {bb: eng.d})[2](); recs, n = chain(eng, u, ops, PATHS(N, 4)['alt']); nm = LC.unit_name(u)
        with gzip.open(sh / f'{nm}.jsonl.gz', 'wt') as g: g.write('\n'.join(json.dumps(r) for r in recs) + '\n')
        by, cv = curves(recs)
        a13 = V13DIR / f'results/shards/alt/{nm}.jsonl.gz'
        if x['family'] == 'state-supervised' and alt13.get(nm, {}).get('source') == 'decoded' and a13.exists(): st, src = gz_records(a13, 2 * N), str(a13.relative_to(EXP))
        else: st, src = LC.stored_records(u), 'source-round shards'
        chk = dict(source=src, **compare(by, st, 2 * N)) if st else dict(source='aggregate only', stored_R2N=x['stored_R2N'])
        o = dict(family=x['family'], domain=u['domain'], N=N, split=u['split'], n=n, R_2N=cv['R'][2 * N - 1], R_4N=cv['R'][-1], R_4N_latent=cv['R_latent'][-1],
                 stored_R2N=x['stored_R2N'], first_fail=cv['first_fail'], per_world_check=chk, seconds=time.time() - t1)
        out['units'][k] = o; dump(of, out)
        print('lc2a', bb, k, json.dumps({q: o[q] for q in ('n', 'stored_R2N', 'R_2N', 'R_4N')}), 'check', chk.get('mismatches'), round(o['seconds']), flush=True)
    out['resources'] = eng.resources(); dump(of, out)


def aut_sample(W, d):
    """160 chains: distinct (training world, start state) pairs drawn without replacement from the training pool (all training worlds x all
    states, as train_unrolled draws its starts) with AUT_SEED; the training split has 96 worlds (DEVIATIONS 7). Returns (world indices, starts)."""
    pool = [(i, s) for i in range(len(W)) for s in S.states(d)]; pick = sorted(random.Random(AUT_SEED).sample(pool, AUT_N))
    return [i for i, _ in pick], [s for _, s in pick]


def part_aut(eng, bb):
    gate_ok(); assert read(ROOT / 'protocol.json')['descriptive']['AU-train']['world_sample_seed'] == AUT_SEED
    of = ROOT / f'results/aut_{bb}.json'; out = read(of) if of.exists() else dict(editors={}, seed=AUT_SEED); sh = ROOT / 'results/shards/aut'; sh.mkdir(parents=True, exist_ok=True)
    (b_, d), = [k for k in REF_C3U4 if k[0] == bb]; W = worlds5(d, 'train'); N = len(S.states(d)); idx, st0 = aut_sample(W, d)
    out['chains'] = [f"{W[i]['world_id']}@{s}" for i, s in zip(idx, st0)]; out['train_worlds_total'] = len(W); out['distinct_worlds'] = len(set(idx))
    E = {k: (ROOT / r['path'], dict(admitted=r['admitted'], seed=r['seed'], updates=r['updates'], kind='AU')) for k, r in editors14(bb, 'AU').items()}
    for rd, e, s in REF_C3U4[(bb, d)]:   # the fifth-round checkpoints the pre-check used (precheck14.REF_C3U4)
        E[f'ref_{e}_s{s}'] = (V5DIR / f'local/n_{bb}_{e}_{d}_s{s}_u1200.pt', dict(seed=s, kind='reference C3-U4'))
    for k, (f, meta) in E.items():
        if k in out['editors']: continue
        t1 = time.time(); ed = lib11.load_editor9(eng, f); ops = {op: ed[op] for op in ('plus', 'minus')}
        u = dict(backbone=bb, domain=d, split='train', N=N); recs, n = chain(eng, u, ops, PATHS(N)['alt'], idx, st0)
        with gzip.open(sh / f'{bb}_{k}.jsonl.gz', 'wt') as g: g.write('\n'.join(json.dumps(r) for r in recs) + '\n')
        by, cv = curves(recs)
        out['editors'][k] = dict(meta, checkpoint=str(Path(f).relative_to(EXP)), n=n, R2N_alt=cv['R'][-1], R2N_alt_latent=cv['R_latent'][-1], R1=cv['R'][0],
                                 first_fail=cv['first_fail'], R=cv['R'], seconds=time.time() - t1)
        dump(of, out); print('aut', bb, k, round(cv['R'][-1], 3), 'latent', round(cv['R_latent'][-1], 3), cv['first_fail'], flush=True)
    out['resources'] = eng.resources(); dump(of, out)


def resolve_check():
    """Before the lock (CPU; no forward pass, no decoding, no readout): resolve every LC2 unit (operators loaded), its split's worlds, caches
    and slots, and locate its stored per-world records (count of worlds only); load the AU-train world sample and training-split caches and
    slots. Output: local/smoke/run14_resolve.json."""
    dims = LC.dims_of(); out = dict(a={}, b={}, aut={})
    for part, U, fn in (('a', [x for x in read(POP2)['a']['units_list'] if x['include']], a_unit), ('b', read(POP2)['b']['units_list'], b_unit)):
        for x in U:
            try:
                u = fn(x); ops = LC.unit_ops(u, dims)[2](); ws = worlds5(u['domain'], u['split']); pos = LC.cell_slots(u['backbone'], u['domain'], u['split'])
                c = cache5(u['backbone'], u['domain'], u['split'], S.states(u['domain'])[0]); LC.vote_model12(u['backbone'], u['domain'])
                nm = LC.unit_name(u); v13f = V13DIR / f'results/shards/lc/{nm}.jsonl.gz'; a13 = V13DIR / f'results/shards/alt/{nm}.jsonl.gz'
                st = None if (part == 'b' and v13f.exists()) or (part == 'a' and a13.exists()) else LC.stored_records(u)
                out[part][x['key']] = dict(ok=True, unit_name=nm, split=u['split'], worlds=len(ws), slots=len(pos), cache_rows=int(c['h'].shape[0]),
                                           v13_lc_shard=v13f.exists(), v13_alt_shard=a13.exists(), stored_worlds=len(st) if st else 0)
            except Exception as ex: out[part][x['key']] = dict(ok=False, error=repr(ex))
    for (bb, d), refs in REF_C3U4.items():
        W = worlds5(d, 'train'); idx, st0 = aut_sample(W, d)
        try:
            pos = slots(bb, d, 'train'); C = cache5(bb, d, 'train', S.states(d)[0])
            out['aut'][f'{bb}/{d}'] = dict(ok=True, train_worlds=len(W), sample=len(idx), slots=len(pos), cache_rows=int(C['h'].shape[0]),
                                           refs={f'{e}_s{s}': (V5DIR / f'local/n_{bb}_{e}_{d}_s{s}_u1200.pt').exists() for _, e, s in refs})
        except Exception as ex: out['aut'][f'{bb}/{d}'] = dict(ok=False, error=repr(ex))
    s = {k: dict(units=len(v), ok=sum(1 for x in v.values() if x['ok'])) for k, v in out.items()}
    (ROOT / 'local/smoke').mkdir(parents=True, exist_ok=True); dump(ROOT / 'local/smoke/run14_resolve.json', dict(summary=s, **out))
    print('resolve', json.dumps(s), [k for v in out.values() for k, x in v.items() if not x['ok']][:20], flush=True)


def main():
    require_slurm()
    if '--resolve' in sys.argv: return resolve_check()
    assert lock_ok(), 'v14 runs only after the lock'
    bb = sys.argv[sys.argv.index('--backbone') + 1]; part = sys.argv[sys.argv.index('--part') + 1]; t0 = time.time(); eng = engine8(bb)
    {'gate': part_gate, 'wl2': part_wl2, 'au': part_au, 'aut': part_aut, 'lc2a': part_lc2a,
     'lc2b-srrr': lambda e, b: part_lc2b(e, b, 'srrr'), 'lc2b-rest': lambda e, b: part_lc2b(e, b, 'rest')}[part](eng, bb)
    print('done', part, bb, round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
