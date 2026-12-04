"""v10 cells (PLAN v10 sections 3-4; members listed in advance, design rules 5-6: every cell that is run is reported).
Families: 'CE' = trained through the decoder only; 'state' = closed form or objective with a canonical state target; 'TF' = decoder
objective plus a closure or inverse constraint, no canonical target (PLAN v10 TF).
Splits (template 0): dev; confirmation confirm7 for weekday and month (as v9), confirm5 for hour and compass8 (RK only; DEVIATIONS 3); ORD
dev / confirm (new, PLAN v10 ORD).
Units and members:
- base (G10-0 gate): RRR-16 (v4 base fit, template 0) on weekday and month;
- CV: CVc1, CVslot, CVst x seeds 50-52, weekday and month (all trained editors; no admission);
- CVbest: CVc1 at the configuration chosen on dev (train10 --part CVbest) x seeds 50-52, weekday and month (lead decision 2026-12-04);
- TF: TFcyc, TFinv, TFcycU x seeds 50-52, weekday and month: every trained editor (the editor kept after a retrain); the editors that were
  not admitted are run on confirm as well and reported descriptively, outside the judgement (lead decision 2026-12-04, DEVIATIONS 12);
- RK: RK-full and RK-slot at every grid rank, RK-world at N-3..N-1 (rk_fit.py), weekday, month, hour, compass8;
- ORD: ORDC1, ORDC3U4 x seeds 50-52 (admitted), RRR-11 and RRR-16 (fit_rrr4 on ORD train pairs x = 1..11, fitted here once).
Paths: cyclic domains plus / minus / alternating, 2N steps; ORD plus from start_plus and minus from start_minus, 6 steps."""
from lib10 import *
from rk_fit import rk_split, RK_DOMAINS

PATHS = lambda N: dict(plus=['plus'] * (2 * N), minus=['minus'] * (2 * N), alt=['plus', 'minus'] * N)
ORD_PATHS = lambda N: dict(plus=['plus'] * 6, minus=['minus'] * 6)
ORD_START = dict(plus='start_plus', minus='start_minus')
CE_V = ('CVc1', 'CVslot', 'ORDC1')
T0 = ['weekday', 'month']


class WorldSlotRRRop:
    """RK-world: a per-world RRR on the slot only (stacked fits for the worlds of one split, in world order)."""
    def __init__(self, f, pos):
        self.left, self.right, self.bias = (f[k].float().to(DEV) for k in ('left', 'right', 'bias')); self.pos = pos.to(DEV)

    def __call__(self, h, m):
        ar = torch.arange(len(h), device=h.device); out = h.clone(); hs = h[ar, self.pos].float()
        d = torch.einsum('wd,wdr->wr', hs, self.left); d = torch.einsum('wr,wre->we', d, self.right)
        out[ar, self.pos] = (hs + d + self.bias).to(h.dtype); return out


def split_of(d, kind):
    if kind == 'dev': return 'dev'
    return 'confirm' if d == S.ORD else rk_split(d)


def trained(bb, part, admitted_only):
    f = ROOT / f'results/train10_{bb}_{part}.json'; r = read(f) if f.exists() else {}
    return {k: v for k, v in r.items() if not k.startswith(('_', 'select/')) and isinstance(v, dict) and (v.get('admitted') or not admitted_only)}


def ed_ops(eng, path):
    ed = load_editor9(eng, path); return {op: ed[op] for op in ('plus', 'minus')}


def ord_rrr(bb):
    f = ROOT / f'local/ord_rrr_{bb}.pt'
    if not f.exists(): fits, info = fit_rrr4(bb, S.ORD, 'natural', [11, 16]); save(f, dict(fits=fits, info=info))
    return load(f)['fits']


def cells10(eng, bb, kind):
    """[(unit, family, domain, method, ops-or-thunk, paths)] for one backbone; kind 'dev' or 'confirm'."""
    out = []
    for d in T0: out.append(('base', 'state', d, 'RRR16', lambda d=d: base_ops(bb, d), PATHS))
    for key, st in trained(bb, 'CV', False).items():
        v, d, s = key.split('/'); out.append(('CV', 'CE' if v in CE_V else 'state', d, f'{v}_{s}', lambda p=ROOT / st['path']: ed_ops(eng, p), PATHS))
    for key, st in trained(bb, 'CVbest', False).items():
        v, d, s = key.split('/'); out.append(('CVbest', 'CE', d, f'{v}_{s}', lambda p=ROOT / st['path']: ed_ops(eng, p), PATHS))
    for key, st in trained(bb, 'TF', False).items():
        v, d, s = key.split('/'); out.append(('TF', 'TF', d, f'{v}_{s}', lambda p=ROOT / st['path']: ed_ops(eng, p), PATHS))
    for d in RK_DOMAINS:
        f = ROOT / f'local/rk_{bb}_{d}.pt'
        if not f.exists(): continue
        R = load(f); sp = split_of(d, kind)
        for r in R['ranks']:
            out.append(('RK', 'state', d, f'RKfull{r}', lambda R=R, r=r: {op: RRRop(R['full'][op, r]) for op in ('plus', 'minus')}, PATHS))
            out.append(('RK', 'state', d, f'RKslot{r}', lambda R=R, r=r, d=d, sp=sp: {op: SlotRRRop(R['slot'][op, r], slots(bb, d, sp)) for op in ('plus', 'minus')}, PATHS))
        if kind != 'dev':                                                   # per-world fits exist for the confirmation worlds only
            for r in R['world_ranks']:
                out.append(('RK', 'state', d, f'RKworld{r}', lambda R=R, r=r, d=d, sp=sp: {op: WorldSlotRRRop(R['world'][op, r], slots(bb, d, sp)) for op in ('plus', 'minus')}, PATHS))
    for key, st in trained(bb, 'ORD', True).items():
        v, d, s = key.split('/'); out.append(('ORD', 'CE' if v in CE_V else 'state', d, f'{v}_{s}', lambda p=ROOT / st['path']: ed_ops(eng, p), ORD_PATHS))
    for r in (11, 16):
        out.append(('ORD', 'state', S.ORD, f'RRR{r}', lambda r=r: {op: RRRop(ord_rrr(bb)[op, r]) for op in ('plus', 'minus')}, ORD_PATHS))
    return out
