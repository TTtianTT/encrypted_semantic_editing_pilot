"""v10 PB populations (PLAN v10 section 3, PB; defined once): the cells of earlier rounds rebuilt with their own fits and editors.
- main (P_main and CE, per backbone bart / t5): the fifth round's L cells (composability_mechanisms_v4 cells.l_cells): surgeries on the base
  operator, the RRR / FF rank grid, the existing editors and the editors trained in that round; confirmation split confirm5;
- nat (per backbone): the eighth round's N cells (composability_mechanisms_v7 cells8.n_cells) on month-nat; confirmation split confirm8;
- g9b (t5_9b): the eighth round's G cells (cells8.g_cells), weekday and month; confirmation split confirm7.
family: 'state' (P_main), 'CE', 'ref' (natural-text full-sequence reference; reported, not pooled). Cell keys match the earlier rounds'
predictions.json so that the observed outcomes can be joined after the lock."""
from lib10 import *

PATHS = lambda N: dict(plus=['plus'] * (2 * N), minus=['minus'] * (2 * N), alt=['plus', 'minus'] * N)
V5L_TRAIN = lambda bb: V5DIR / f'results/train_new_{bb}_L.json'


def plane_sets(bb, d):
    P = planes(bb, d); ks = [k for k, _ in P]; nf = set(ks) - {1}; out = {'{1}': {1}, 'not1': nf}
    for k in ks:
        if k >= 2 and not (len(nf) == 1 and k in nf): out[f'{{{k}}}'] = {k}
    return P, out


def freeze_conditions(bb, d, T, pos, prefix=''):
    P, sets = plane_sets(bb, d)
    return {f'{prefix}F_empty': T, **{f'{prefix}F_{n}': {op: Freeze(T[op], bvec(P, Sset), pos) for op in T} for n, Sset in sets.items()}}


def editor_ops(eng, path):
    ed = load_editor(eng, path); return {op: ed[op] for op in ('plus', 'minus')}


def main_cells(eng, bb, split):
    """(key, family, domain, method, ops-or-thunk); key = 'L/<bb>/<d>/<method>' as in the fifth round's predictions."""
    out = []
    for d in L_DOMAINS[bb]:
        T = base_ops(bb, d); pos = slots(bb, d, split)
        for name, ops in freeze_conditions(bb, d, T, pos).items(): out.append((f'L/{bb}/{d}/{name}', 'state', d, name, ops))
        if d in GRID_DOMAINS:
            for r in grid_ranks(bb, d):
                for kind in ('RRR', 'FF'): out.append((f'L/{bb}/{d}/{kind}{r}', 'state', d, f'{kind}{r}', lambda d=d, kind=kind, r=r: grid_ops(bb, d, kind, r)))
    for e in existing_editors(bb): out.append((f"L/{bb}/{e['domain']}/{e['name']}", e['family'], e['domain'], e['name'], lambda p=e['path']: editor_ops(eng, p)))
    tr = read(V5L_TRAIN(bb))
    for b_, unit, v, d, seeds, fam, kind, upd in NEW_EDITORS:
        if b_ != bb or unit != 'L': continue
        for s in seeds:
            st = tr[f'{v}/{d}/s{s}']
            if st['status'] == 'ok': out.append((f'L/{bb}/{d}/{v}_s{s}', fam, d, f'{v}_s{s}', lambda p=V5DIR / st['path']: editor_ops(eng, p)))
    return out


def nat_cells(eng, bb, split):
    d = S.NAT; pos = slots(bb, d, split); g = read(V8DIR / f'results/gates_nat_{bb}.json')['GN']; base = g['base'] or 'SRRR16'; out = []
    if base == 'Eall':
        f = load(V8DIR / f'local/{bb}_eall_{d}.pt'); T = {op: PlaneEd(f['fits'][op][0], f['fits'][op][1], f['B'], pos) for op in ('plus', 'minus')}
    else:
        f = load(V8DIR / f'local/{bb}_srrr_{d}.pt'); r = int(base[4:]); T = {op: SlotRRRop(f[op, r], pos) for op in ('plus', 'minus')}
    for name, ops in freeze_conditions(bb, d, T, pos, 'nat_').items(): out.append((f'N/{bb}/{name}', 'state', d, name, ops))
    syn = load(V6DIR / f'local/{bb}_srrr_month-mt.pt'); out.append((f'N/{bb}/syn_F_empty', 'state', d, 'syn_F_empty', {op: SlotRRRop(syn[op, 16], pos) for op in ('plus', 'minus')}))
    full = load(V8DIR / f'local/{bb}_rrr_{d}_full16.pt'); out.append((f'N/{bb}/RRR16full', 'ref', d, 'RRR16full', {op: RRRop(full[op, 16]) for op in ('plus', 'minus')}))
    tr = V8DIR / f'results/train8_{bb}_N.json'
    for key, st in (read(tr).items() if tr.exists() else []):
        if key.startswith('_') or not isinstance(st, dict) or not st.get('admitted'): continue
        v, _, s = key.split('/'); p = V8DIR / f"local/n8_{bb}_{v}_{d}_s{int(s[1:])}_u{st['updates']}.pt"
        if v == 'C1': out.append((f'N/{bb}/C1nat_{s}', 'CE', d, f'C1nat_{s}', lambda p=p: editor_ops(eng, p)))
        elif v == 'SC3U4': out.append((f'N/{bb}/SC3U4nat_{s}', 'state', d, f'SC3U4nat_{s}', lambda p=p, pos=pos: slot_ops_from(p, eng.d, pos)))
    return out


def g9b_cells(eng, split):
    bb = 't5_9b'; gp = read(V8DIR / f'results/g_prep_{bb}.json'); out = []
    for d in ('weekday', 'month'):
        if not gp['domains'][d].get('gate'): continue
        fits = load(V8DIR / f'local/{bb}_R_{d}_v8.pt'); r_ = gp['domains'][d]; pos = slots(bb, d, split)
        T = {op: RRRop(fits['RRR', op, 16]) for op in ('plus', 'minus')}
        for name, ops in freeze_conditions(bb, d, T, pos).items(): out.append((f'G/{d}/{name}', 'state', d, name, ops))
        for r in r_['ranks']:
            if r != 16: out.append((f'G/{d}/RRR{r}', 'state', d, f'RRR{r}', {op: RRRop(fits['RRR', op, r]) for op in ('plus', 'minus')}))
        for r in r_['ff_ranks']: out.append((f'G/{d}/FF{r}', 'state', d, f'FF{r}', {op: RRRop(fits['FF', op, r]) for op in ('plus', 'minus')}))
        tr = V8DIR / f'results/train8_{bb}_G.json'
        for key, st in (read(tr).items() if tr.exists() else []):
            if key.startswith('_') or not isinstance(st, dict) or not st.get('admitted'): continue
            v, dd, s = key.split('/')
            if dd == d: out.append((f'G/{d}/{v}_{s}', 'CE' if v == 'C1' else 'state', d, f'{v}_{s}',
                                    lambda p=V8DIR / f"local/n8_{bb}_{v}_{d}_s{int(s[1:])}_u{st['updates']}.pt": editor_ops(eng, p)))
    return out


def population(pop, eng, bb, kind):
    """kind 'dev' or 'confirm' -> (split per domain, cells)."""
    if pop == 'main': return (lambda d: 'dev' if kind == 'dev' else 'confirm5'), main_cells(eng, bb, 'dev' if kind == 'dev' else 'confirm5')
    if pop == 'nat': return (lambda d: 'dev' if kind == 'dev' else 'confirm8'), nat_cells(eng, bb, 'dev' if kind == 'dev' else 'confirm8')
    return (lambda d: 'dev' if kind == 'dev' else 'confirm7'), g9b_cells(eng, 'dev' if kind == 'dev' else 'confirm7')
