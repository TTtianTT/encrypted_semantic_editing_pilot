"""Shared v13 machinery (composability_mechanisms_v12; paper/PLAN_v13.md). lib11.py and lib12.py are verbatim copies of the v12 libraries
(composability_mechanisms_v11; sha256 recorded by the lock); ROOT (symutil) is this directory, so lib12's RRR-16 refit cache, the editors and
the shards of this round live here. v12's own files (WS editors, its RRR-16 month refit, MP population and inventory, CONS2) are read from
composability_mechanisms_v11 (V12DIR); v11's (PC probes, wm reader and caches) through lib12's V11DIR.
v13 warm starts (PLAN v13 WSC, WSP, WSD): initialisation exactly as v12 WS (lib12.init_from: rank-16 SVD factorisation of the RRR-16 refit,
bias = fitted b), trained by v11's unchanged trainers through lib12.warm_start:
- WS-C3U4: train_unrolled(S in 1..4, 1200 updates, l2_weight = 1), the fifth-round C3-U4 recipe (lambda = 1; CE + normalised L2 to E(x_s));
- WS-PCU4: train_pc('PCU4', beta = 1, 1200 updates), v11's PC-U4 with the frozen probe P_fit (as WS-PC1);
- WS-C1: train_editor('C1', 600 updates), as v12 WS-C1.
Rule 10 (PLAN v13): before the lock only dev step-1 decodes, latent simulation (LC: at most 2N steps) and smoke tests (<= 8 worlds, one editor)."""
from collections import Counter, defaultdict
import lib12
from lib12 import *

V12DIR = EXP / 'composability_mechanisms_v11'          # the v12 experiment
SEEDS13 = (59, 60, 61)
HIST_SEEDS13 = tuple(range(42, 59))
UPD13 = {'WS-C1': 600, 'WS-C3U4': 1200, 'WS-PCU4': 1200}
PC_BETA13 = 1.0
# (unit, objective, domain); WSC and WSP on month (confirm5, as v12 WS), WSD on weekday (confirm5)
WS13 = (('WSC', 'WS-C3U4', 'month'), ('WSP', 'WS-PCU4', 'month'), ('WSD', 'WS-C1', 'weekday'), ('WSD', 'WS-C3U4', 'weekday'))
WS13_SPLIT = 'confirm5'


def ws13_path(bb, obj, d, s):
    return ROOT / f'local/ws13_{bb}_{obj}_{d}_s{s}_u{UPD13[obj]}.pt'


def ws13_rec(bb, obj, d, s):
    return ROOT / f'results/ws13_train/{bb}_{obj}_{d}_s{s}.json'


def ws13_train(eng, bb, obj, d, seed, fits):
    """One warm-started editor pair (plus and minus trained jointly, as each objective's original recipe; AdamW lr 1e-3, no weight decay)."""
    with warm_start(fits):
        if obj == 'WS-C1': ed, hist, scale = train_editor(eng, bb, d, 'natural', 'C1', seed, updates=UPD13[obj]); beta = None
        elif obj == 'WS-C3U4': ed, hist, scale = train_unrolled(eng, bb, d, seed, (1, 2, 3, 4), updates=UPD13[obj], l2_weight=1.0); beta = None
        elif obj == 'WS-PCU4': beta = PC_BETA13; ed, hist = train_pc(eng, bb, d, seed, 'PCU4', beta, UPD13[obj]); scale = None
        else: raise KeyError(obj)
    return ed, hist, scale, beta


def term_ends(hist, key, k=50):
    """A training term at the start (first update) and the end (mean of the last k updates); the v12 train_ce fields."""
    v = [h[key] for h in hist if key in h]
    return dict(first=v[0], first_k=float(np.mean(v[:k])), last_k=float(np.mean(v[-k:])), k=k) if v else None


def v12_refit(bb, d='month'):
    """v12's cached RRR-16 refit (composability_mechanisms_v11/local), for the comparison with this round's refit."""
    c = load(V12DIR / f'local/ws_rrr16_refit_{bb}_{d}.pt'); return c['fits']


def fit_diff(A, B):
    out = {}
    for op in ('plus', 'minus'):
        x, y = delta_of(A[op]), delta_of(B[op]); a, b = A[op]['bias'].double(), B[op]['bias'].double()
        out[op] = dict(delta_rel=float((x - y).norm() / x.norm()), bias_rel=float((a - b).norm() / a.norm()))
    return out
