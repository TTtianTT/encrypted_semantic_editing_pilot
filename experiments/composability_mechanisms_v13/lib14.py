"""Shared v14 machinery (composability_mechanisms_v13; PLAN.md = paper/PLAN_v14.md). lib11.py, lib12.py and lib13.py are verbatim copies of
the v13 libraries (composability_mechanisms_v12); ROOT (symutil) is this directory, so lib12's RRR-16 refit cache and this round's editors
and shards live here. The v13 experiment (warm starts WS13, ALT, LC) is read from V13DIR, v12's (WS) from lib13.V12DIR.

Editors trained before the lock (PLAN v14 section 2; seeds 62-64; AdamW lr 1e-3, no weight decay, clip 1, batch 8 (micro 2), plus and
minus trained jointly; path kind uniform over plus^S / minus^S / alternating, S uniform over the cell's set):
- AU: the C3-U4 recipe (lib11.train_unrolled, CE + normalised L2 to E(x_s), l2_weight = 1), from the identity (the backend editors'
  own initialisation, as the original C3-U4), 1200 updates, S in {1..2N} on BART-base hour (2N = 24), {1..N} on T5Gemma month (N = 12).
- WL2-ws: the L2 term of C3-U4 alone (no CE; S in {1..4}), initialised from the RRR-16 refit of month (lib12.warm_start, as v12 / v13 WS),
  1200 updates, BART-base and T5Gemma month. WL2-id: the same objective from the identity.
WL2's CE is not part of the objective; it is recorded every CE_EVERY updates without gradient (monitor only)."""
import contextlib
import random
import lib11
import lib13
from lib13 import *

V13DIR = EXP / 'composability_mechanisms_v12'          # the v13 experiment
SEEDS14 = (62, 63, 64)
UPD14 = 1200
CE_EVERY = 25
# PLAN v14 AU: 'if training does not converge at long S, the updates may be doubled once before the lock' (DEVIATIONS 1): on BART-base hour
# CE and L2 were still falling at 1200 updates and none of the 3 editors was admitted (minus step 1 0.54-0.67), so it is trained for 2400.
UPD_UNIT = {'AU/bart/hour': 2400}
# name -> (backbone, domain, S set, init, objective)
AU = {('bart', 'hour'): tuple(range(1, 25)), ('t5', 'month'): tuple(range(1, 13))}
UNITS14 = {}
for (bb, d), Sset in AU.items(): UNITS14[f'AU/{bb}/{d}'] = dict(unit='AU', backbone=bb, domain=d, Sset=Sset, init='identity', objective='CE+L2')
for bb in ('bart', 't5'):
    UNITS14[f'WL2-ws/{bb}/month'] = dict(unit='WL2-ws', backbone=bb, domain='month', Sset=(1, 2, 3, 4), init='RRR-16', objective='L2')
    UNITS14[f'WL2-id/{bb}/month'] = dict(unit='WL2-id', backbone=bb, domain='month', Sset=(1, 2, 3, 4), init='identity', objective='L2')


def tag(name): return name.replace('/', '_')


def upd_of(name): return UPD_UNIT.get(name, UPD14)


def ed_path(name, s, upd=None): return ROOT / f'local/{tag(name)}_s{s}_u{upd or upd_of(name)}.pt'


def rec_path(name, s, upd=None):
    u = upd or upd_of(name); return ROOT / (f'results/train14/{tag(name)}_s{s}' + ('' if u == UPD14 else f'_u{u}') + '.json')


def train_unrolled_l2only(eng, bb, d, seed, Sset, updates=UPD14, batch=8, micro=2, lr=1e-3, clip=1.0, mp='natural', kind='rank16',
                          ce_every=CE_EVERY, max_updates=None):
    """lib11.train_unrolled with the CE term removed from the loss: loss = (1/S) sum_s L2(h_s, E(x_s)) / scale[op] (the C3-U4 L2 term,
    same normalisation, same sampling of path kind, S and (world, start), same seed use). The decoder is run only every ce_every updates,
    without gradient, to record the CE of the chain (monitor)."""
    ws = worlds5(d, 'train'); C = {s: cache5(bb, d, 'train', s) for s in S.states(d)}; t = tmpl(d); dt = mdtype(eng)
    pool = [(i, s) for s in S.states(d) for i in range(len(ws))]
    stack = lambda its: (torch.stack([C[s]['h'][i] for i, s in its]).cuda(), torch.stack([C[s]['m'][i] for i, s in its]).cuda())
    with torch.no_grad(): scale = l2_scales(bb, d, mp)
    l2_fn = lambda h, y, m, op: token_mse(h, y, m).mean() / scale[op]
    ed = lib11.make_editors(kind, eng.d, seed); opt = torch.optim.AdamW(ed.parameters(), lr=lr, weight_decay=0); rng = random.Random(seed); hist = []
    for k in range(updates if max_updates is None else max_updates):
        pk = rng.choice(('plus', 'minus', 'alt')); S_ = rng.choice(list(Sset)); ops_seq = path_seq(pk, S_)
        bt = [rng.choice(pool) for _ in range(batch)]; opt.zero_grad(set_to_none=True); tot = dict(l2=0., loss=0.); mon = (k % ce_every == 0)
        if mon: tot['ce'] = 0.
        for lo in range(0, batch, micro):
            part = bt[lo:lo + micro]; h, m = stack(part); states = [s for _, s in part]; texts = []; tg = []
            for op in ops_seq:
                states = [S.advance(d, s, op, mp) for s in states]; texts.append([S.render(ws[i], s, t) for (i, _), s in zip(part, states)])
                y, _ = stack([(i, s) for (i, _), s in zip(part, states)]); tg.append(y)
            hh = h; l2 = 0.; ce = 0.
            for s_, op in enumerate(ops_seq):
                hh = ed[op](hh, m); l2 = l2 + l2_fn(hh, tg[s_], m, op)
                if mon:
                    with torch.no_grad(): ce = ce + float(eng.ce(hh.detach().to(dt), m, texts[s_])[0].mean())
            loss = l2 / len(ops_seq); assert torch.isfinite(loss); (loss * len(part) / batch).backward()
            tot['l2'] += float(loss.detach()) * len(part) / batch; tot['loss'] = tot['l2']
            if mon: tot['ce'] += ce / len(ops_seq) * len(part) / batch
        gn = torch.nn.utils.clip_grad_norm_(ed.parameters(), clip); assert torch.isfinite(gn)
        assert all(x.grad is None for x in eng.model.parameters()); opt.step()
        hist.append(dict(step=k + 1, kind=pk, S=S_, grad=float(gn), **tot))
    ed.eval().requires_grad_(False)
    return ed, hist, scale


def train14(eng, name, seed, max_updates=None, Sset=None):
    """One editor pair of a v14 unit. max_updates, Sset: timing runs only (not saved)."""
    u = UNITS14[name]; bb, d = u["backbone"], u["domain"]; Sset = Sset or u["Sset"]; fits = rrr16_refit(bb, d)[0] if u['init'] == 'RRR-16' else None
    upd = upd_of(name) if max_updates is None else max_updates
    ctx = warm_start(fits) if fits is not None else contextlib.nullcontext()
    with ctx:
        if u['objective'] == 'CE+L2': ed, hist, scale = lib11.train_unrolled(eng, bb, d, seed, Sset, updates=upd, l2_weight=1.0)
        else: ed, hist, scale = train_unrolled_l2only(eng, bb, d, seed, Sset, updates=upd_of(name), max_updates=max_updates)
    return ed, hist, scale, fits
