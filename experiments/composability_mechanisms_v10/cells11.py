"""v11 cells (PLAN v11 sections 2-3; members listed in advance, design rules 6-7: every cell that is run is reported).
Units decoded by chains11.py (template-0 domains; CONS, DS, DX and WL have their own drivers):
- G11_0 (gate): RRR-16 (base fit) on weekday and month, plus and minus one-way paths (2N steps); judged on the plus path as v10's G10-0.
- PC: every trained editor (PC1, PCU4, PConly x beta x seeds 53-55, admitted or not; PConly has no admission), on BART weekday, BART
  month and T5Gemma month; paths plus, minus (2N steps) and alternating (descriptive).
- TFB: every trained editor (TFcyc, TFinv x beta {0.1, 1, 10, 100, 1000} x seeds 53-55; the editor kept after a retrain), BART month and
  T5Gemma month; paths plus and minus (2N steps). Editors not admitted are decoded and reported descriptively.
- FA: the five FA combinations, variants FA-aa, FA-as, FA-sa, FA-ss, FA-w at the FA ranks (N-1, N, N+1, RK-full r*); plus and minus.
  ORD x T5Gemma (descriptive): RK-slot, FA-as and RK-full at r in {11, 12, 16}; plus from start_plus and minus from start_minus, 6 steps.
Splits (DEVIATIONS 3): weekday and month confirm7 (G11_0, PC, TFB, FA month); hour and compass8 confirm5 (v10 RK); ORD its v10 confirm
split. kind='dev' gives the same cells on dev (the lead-requested pre-lock dev decoding of PC and TFB, DEVIATIONS 7)."""
from lib11 import *

PATHS2 = lambda N: dict(plus=['plus'] * (2 * N), minus=['minus'] * (2 * N))
PATHS3 = lambda N: dict(plus=['plus'] * (2 * N), minus=['minus'] * (2 * N), alt=['plus', 'minus'] * N)
ORD_PATHS = lambda N: dict(plus=['plus'] * 6, minus=['minus'] * 6)
ORD_START = dict(plus='start_plus', minus='start_minus')
ORDER = ['G11_0', 'PC', 'FA', 'TFB']


def split_of(d, kind):
    if kind == 'dev': return 'dev'
    return 'confirm' if d == S.ORD else ('confirm7' if d in ('weekday', 'month') else 'confirm5')


def ed_ops(eng, path):
    ed = load_editor9(eng, path); return {op: ed[op] for op in ('plus', 'minus')}


def trained11(bb, part):
    f = ROOT / f'results/train11_{bb}_{part}.json'; r = read(f) if f.exists() else {}
    return {k: v for k, v in r.items() if not k.startswith('_')}


def method_name(key):
    """'PC1/weekday/b0.1/s53' -> 'PC1_b0.1_s53'; 'PConly/month/bNone/s53' -> 'PConly_s53'; 'TFcyc/month/b10/s53' -> 'TFcyc_b10_s53'."""
    v, _, b, s = key.split('/')
    return f'{v}_{s}' if b == 'bNone' else f'{v}_b{float(b[1:]):g}_{s}'


def cells11(eng, bb, kind):
    """[(unit, domain, method, ops thunk, paths, start)]"""
    out = []
    for d in ('weekday', 'month'): out.append(('G11_0', d, 'RRR16', lambda d=d: base_ops(bb, d), PATHS2, None))
    for key, r in trained11(bb, 'PC').items(): out.append(('PC', key.split('/')[1], method_name(key), lambda p=ROOT / r['path']: ed_ops(eng, p), PATHS3, None))
    for b, d in FA_COMBOS:
        if b != bb: continue
        sp = split_of(d, kind)
        for v in FA_VARIANTS:
            for r in fa_ranks(bb, d): out.append(('FA', d, f'{v}{r}', lambda d=d, v=v, r=r, sp=sp: fa_ops(bb, d, v, r, sp), PATHS2, None))
    if bb == 't5':
        sp = split_of(S.ORD, kind)
        for r in (11, 12, 16):
            out.append(('FA', S.ORD, f'ORD_RKslot{r}', lambda r=r, sp=sp: {op: SlotRRRop(load(ROOT / 'local/fa_ord_t5.pt')['slot'][op, r], slots(bb, S.ORD, sp)) for op in ('plus', 'minus')}, ORD_PATHS, ORD_START))
            out.append(('FA', S.ORD, f'ORD_FAas{r}', lambda r=r, sp=sp: {op: SlotRRRop(load(ROOT / 'local/fa_ord_t5.pt')['full'][op, r], slots(bb, S.ORD, sp)) for op in ('plus', 'minus')}, ORD_PATHS, ORD_START))
            out.append(('FA', S.ORD, f'ORD_RKfull{r}', lambda r=r: {op: RRRop(load(ROOT / 'local/fa_ord_t5.pt')['full'][op, r]) for op in ('plus', 'minus')}, ORD_PATHS, ORD_START))
    for key, r in trained11(bb, 'TFB').items(): out.append(('TFB', key.split('/')[1], method_name(key), lambda p=ROOT / r['path']: ed_ops(eng, p), PATHS2, None))
    return out
