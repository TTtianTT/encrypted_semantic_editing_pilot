"""Shared v12 machinery (composability_mechanisms_v11; paper/PLAN_v12.md). lib11.py is a verbatim copy of v11's library
(composability_mechanisms_v10/lib11.py; sha256 recorded by the lock). This module changes only the routing, and adds the v12 sections:
- v11's own data (wm worlds and caches, PC probes, n11 editors, FA-w fits) are read from composability_mechanisms_v10 (V11DIR);
- the new month split confirm12 (if built) lives here (data/month/worlds.jsonl, local/, data/slot_positions.json);
- WS: RRR-16 refit (the v4 gates.py recipe: fit_rrr4(bb, d, 'natural', [16, 32]), base rank 16), the initialisation of a rank-16 backend
  editor from it (Delta = U_r S_r V_r^T; v.weight = (U_r S_r^1/2)^T, u.weight = (S_r^1/2 V_r^T)^T, b = fitted bias; alpha scales both
  factors by sqrt(alpha) and the bias by alpha), and the five warm-started objectives, trained by v11's unchanged trainers
  (train_editor C1, train_unrolled C1-U4, train_tf TFcyc / TFinv, train_pc PC1) through a patched make_editors.
Rule 10 (PLAN v12): before the lock only dev step-1 decodes, latent simulation and smoke tests (<= 8 worlds, one cell)."""
import contextlib
import lib11
from lib11 import *

V11DIR = EXP / 'composability_mechanisms_v10'        # the v11 experiment
SEEDS12 = (56, 57, 58)
HIST_SEEDS12 = tuple(range(42, 56))
WS_D = 'month'
CONFIRM12 = 'confirm12'
WS_OBJ = ('WS-C1', 'WS-C1U4', 'WS-TFcyc', 'WS-TFinv', 'WS-PC1')
WS_UPDATES = {'WS-C1': 600, 'WS-C1U4': 1200, 'WS-TFcyc': 600, 'WS-TFinv': 600, 'WS-PC1': 600}
TF_BETA10 = {('bart', 'TFcyc'): 0.1, ('bart', 'TFinv'): 1.0, ('t5', 'TFcyc'): 1.0, ('t5', 'TFinv'): 10.0}   # v10 select/<obj>/month (train10_<bb>_TF.json)
PC_BETA12 = 1.0

_wfile, _cpath, _slots = lib11.wfile, lib11.cpath, lib11.slots


def wfile(d, split):
    if S.base(d) == S.WM: return V11DIR / 'data/wm/worlds.jsonl'
    if split == CONFIRM12: return ROOT / f'data/{d}/worlds.jsonl'
    return _wfile(d, split)


def cpath(bb, d, split, s):
    if S.base(d) == S.WM: return V11DIR / f'local/{bb}_wm_{split}_twm_s{s}.pt'
    if split == CONFIRM12: return ROOT / f'local/{bb}_{d}_{split}_{tmpl_tag(d)}_s{s}.pt'
    return _cpath(bb, d, split, s)


def slots(bb, d, split):
    if S.base(d) == S.WM:
        sp = read(V11DIR / 'data/slot_positions.json')[bb][d]; ws = worlds5(d, split)
        return torch.tensor([sp['all'] if 'all' in sp else sp['per_world'][w['world_id']] for w in ws])
    if split == CONFIRM12:
        sp = read(ROOT / 'data/slot_positions.json')[bb][d]; return torch.tensor([sp['all']] * len(worlds5(d, split)))
    return _slots(bb, d, split)


def path11(bb, v, d, s, upd, beta=None):
    return V11DIR / ('local/' + f'n11_{bb}_{v}_{d}_s{s}_u{upd}' + ('' if beta is None else f'_b{beta:g}') + '.pt')


def probe_file(bb, d, which):
    return V11DIR / f'local/pc_probe_{bb}_{d}_{which}.pt'


S.WM_TEMPLATE_FILE = V11DIR / 'data/wm/template.json'          # v11 CONS (wm) template choice
S.TEMPLATES_MT = V6DIR / 'data/templates_mt.json'               # v6 multi-template domains (identical copies in v5-v7 directories)

for _n in ('wfile', 'cpath', 'slots', 'path11', 'probe_file'):
    setattr(lib11, _n, globals()[_n])                # lib11's own functions resolve these names in lib11's namespace


# ================================================================ WS
def rrr16_base(bb, d=WS_D):
    """The Table-1 RRR-16 (v5 F_empty = the v4 base operator): {op: fit dict}, from composability_mechanisms_v3."""
    f, r = base_fit(bb, d); assert r == 16, (bb, d, r)
    return {op: f[op, 16] for op in ('plus', 'minus')}


def rrr16_refit(bb, d=WS_D):
    """Refit with the v4 gates.py recipe (fit_rrr4 over ranks [16, 32]); cached in local/. Returns ({op: fit}, ridge info)."""
    f = ROOT / f'local/ws_rrr16_refit_{bb}_{d}.pt'
    if f.exists(): c = load(f); return c['fits'], c['info']
    fits, info = fit_rrr4(bb, d, 'natural', [16, 32]); out = {op: {k: fits[op, 16][k] for k in ('left', 'right', 'bias')} for op in ('plus', 'minus')}
    save(f, dict(fits=out, info=info)); return out, info


def delta_of(fit):
    return fit['left'].double() @ fit['right'].double()


def refit_check(bb, d=WS_D):
    """Relative Frobenius differences of the refit against the Table-1 fit (Delta = left right, and the bias); PLAN: < 1e-4."""
    old = rrr16_base(bb, d); new, info = rrr16_refit(bb, d); out = {}
    for op in ('plus', 'minus'):
        A, B = delta_of(old[op]), delta_of(new[op]); a, b = old[op]['bias'].double(), new[op]['bias'].double()
        out[op] = dict(delta_rel=float((A - B).norm() / A.norm()), bias_rel=float((a - b).norm() / a.norm()))
    out['pass_'] = all(out[op][k] < 1e-4 for op in ('plus', 'minus') for k in ('delta_rel', 'bias_rel')); out['ridge'] = info
    return out


@torch.no_grad()
def init_from(ed, fits, alpha=1.0):
    """Rank-16 backend editor <- RRR-16: x Delta = x (U S^1/2)(S^1/2 V^T) in the row convention of RRRop (h + h left right + bias)."""
    for op in ('plus', 'minus'):
        Dl = delta_of(fits[op]); u, s_, vh = torch.linalg.svd(Dl, full_matrices=False); r = 16; sq = s_[:r].sqrt() * alpha ** .5
        ed[op].v.weight.copy_((u[:, :r] * sq).T.float()); ed[op].u.weight.copy_((sq[:, None] * vh[:r]).T.float())
        ed[op].b.copy_((alpha * fits[op]['bias'].double()).float())
    return ed


@contextlib.contextmanager
def warm_start(fits, alpha=1.0):
    """v11's trainers build their editors with lib11.make_editors('rank16', d, seed); inside this context that call returns the backend
    editors (same seed) initialised from the RRR-16 fits."""
    orig = lib11.make_editors

    def mk(kind, d, seed):
        ed = orig(kind, d, seed)
        if kind == 'rank16': init_from(ed, fits, alpha)
        return ed
    lib11.make_editors = mk
    try: yield
    finally: lib11.make_editors = orig


@torch.no_grad()
def init_match(ed, fits, bb, d=WS_D, split='dev'):
    """Per-world check before training: the initialised editor and the RRR-16 operator give the same latent on every dev (world, state),
    both ops (latents only, nothing decoded). Max abs and relative token differences."""
    C = {s: cache5(bb, d, split, s) for s in S.states(d)}; out = {}
    for op in ('plus', 'minus'):
        R = RRRop(fits[op]); mx = 0.; rel = 0.
        for s in S.states(d):
            h, m = C[s]['h'].to(DEV), C[s]['m'].to(DEV); a, b = ed[op](h, m).float(), R(h, m).float(); dlt = (a - b).abs() * m[..., None]
            mx = max(mx, float(dlt.max())); rel = max(rel, float((a - b).norm() / (b - h.float()).norm()))
        out[op] = dict(max_abs=mx, rel_to_step=rel)
    return out


def ws_path(bb, obj, s, alpha=1.0, d=WS_D):
    return ROOT / (f'local/ws_{bb}_{obj}_{d}_s{s}_u{WS_UPDATES[obj]}' + ('' if alpha == 1.0 else f'_a{alpha:g}') + '.pt')


def ws_train(eng, bb, obj, seed, fits, alpha=1.0, d=WS_D):
    """One warm-started editor pair with v11's trainer for the objective (hyper-parameters as in their rounds; AdamW lr 1e-3)."""
    with warm_start(fits, alpha):
        if obj == 'WS-C1': ed, hist, scale = train_editor(eng, bb, d, 'natural', 'C1', seed, updates=WS_UPDATES[obj]); beta = None
        elif obj == 'WS-C1U4': ed, hist, scale = train_unrolled(eng, bb, d, seed, (1, 2, 3, 4), updates=WS_UPDATES[obj], l2_weight=0.0); beta = None
        elif obj in ('WS-TFcyc', 'WS-TFinv'):
            v = obj[3:]; beta = TF_BETA10[bb, v]; ed, hist, scale = train_tf(eng, bb, d, seed, v, beta, WS_UPDATES[obj])
        elif obj == 'WS-PC1': beta = PC_BETA12; ed, hist = train_pc(eng, bb, d, seed, 'PC1', beta, WS_UPDATES[obj]); scale = None
        else: raise KeyError(obj)
    return ed, hist, scale, beta


@torch.no_grad()
def dist_from_init(ed, fits, alpha=1.0):
    """||W - W_init||_F / ||W_init||_F for the full map Delta (d x d) and for the bias, per op."""
    out = {}
    for op in ('plus', 'minus'):
        W = (ed[op].v.weight.T.double() @ ed[op].u.weight.T.double()).cpu(); W0 = alpha * delta_of(fits[op]).cpu()
        b = ed[op].b.double().cpu(); b0 = alpha * fits[op]['bias'].double().cpu()
        out[op] = dict(delta=float((W - W0).norm() / W0.norm()), bias=float((b - b0).norm() / b0.norm()))
    return out


def ce_ends(hist, k=50):
    """Training CE at the start (first update) and the end (mean of the last k logged updates)."""
    ce = [h['ce'] for h in hist if 'ce' in h]
    return dict(first=ce[0], first_k=float(np.mean(ce[:k])), last_k=float(np.mean(ce[-k:])), k=k)
