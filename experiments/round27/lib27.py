"""Round 27 shared machinery for E2 (paper/LEAD_ROUND27.md section 5, B96).
Verbatim copies of v16 (composability_mechanisms_v15): lib9, lib11, lib12, lib13, lib15, lib16, ws13_chains, sym5_semantics,
sym5_evaluator, dlib, do_prep, do_sim, do_run, lcore, gpu_guard.sh; symutil with one change: REPO is the main checkout (this directory
lives in the paper worktree; the gitignored caches, .venv and the data worktrees are in the main checkout). ROOT is this directory.
Additions only:
- C1-P: v15's C1-slot recipe (lib15.train_c1, kind C1-slot: lib11.SlotEditor, rank 16, update initialised at 0, one editor per op, AdamW
  1e-3 without weight decay, clip 1, 600 updates, batch 8 (micro 2), plus / minus alternating, one-step decoder CE) with the update
  projected onto S: h_slot <- h_slot + P_S(b + U V h_slot) (lib16.ProjSlotEditor; same parameters and initialisation as C1-slot for the
  seed). S = lib16.subspace_S: the top N-1 principal directions of the world-centred clean slot codes of the training worlds (SS-P's S).
- C1-R: the same with a fixed random (N-1)-dimensional subspace: Q = the Q factor of a dim x (N-1) standard normal matrix (float64,
  CPU torch.Generator seeded with RAND_SEED[backbone, domain]); one subspace per (backbone, domain), shared by the three seeds.
- Admission as lib15.train_admit (dev step 1 decoded, plus and minus each >= 0.90; otherwise retrained once with twice the updates);
  every trained editor is measured whether admitted or not (the record says which).
- Step-1 write measures (confirmation worlds, from every (world, state) clean encoding, plus and minus): distance of the written slot to
  the clean code of the target state in chords (the world's mean neighbour distance of clean slot codes), and the locked vote readout
  (argmax_full, as D uses) of the written slot, for the projected write (the editor) and the unprojected write h + b + U V h (the same
  parameters without P)."""
import contextlib
import lib11
import lib15
import lib16
from lib16 import *

E2_SEEDS = (81, 82, 83)
E2_KINDS = ('C1-P', 'C1-R')
RAND_SEED = {('bart', 'weekday'): 2701, ('bart', 'month'): 2702, ('t5', 'weekday'): 2703, ('t5', 'month'): 2704}
TRAIN27 = ROOT / 'results/train27'
SPLIT27 = 'confirm5'


@torch.no_grad()
def rand_Q(bb, d):
    dim = slot_matrix(bb, d, 'train').shape[-1]; N = len(S.states(d))
    g = torch.Generator().manual_seed(RAND_SEED[bb, d]); G = torch.randn(dim, N - 1, generator=g, dtype=torch.float64)
    Q, _ = torch.linalg.qr(G); return Q.contiguous()


def r_file(bb, d): return ROOT / f'local/c1r_Q_{bb}_{d}.pt'


def get_Q(kind, bb, d):
    if kind == 'C1-P': return get_S(bb, d)
    f = r_file(bb, d)
    if not f.exists(): save(f, dict(Q=rand_Q(bb, d), seed=RAND_SEED[bb, d], backbone=bb, domain=d))
    return load(f)['Q']


def q_file(kind, bb, d): return s_file(bb, d) if kind == 'C1-P' else r_file(bb, d)


@torch.no_grad()
def principal_angles(Qa, Qb):
    """degrees, ascending."""
    sv = torch.linalg.svdvals(Qa.double().T @ Qb.double()).clamp(-1, 1)
    return sorted(float(x) for x in torch.rad2deg(torch.arccos(sv)))


@contextlib.contextmanager
def proj_c1(Q):
    """lib15.new_editor builds C1-slot editors with lib15.slot_pair; inside this block that name builds the projected pair (lib16.ssp_pair:
    torch.manual_seed(seed), plus then minus, ProjSlotEditor = SlotEditor's parameters and initialisation plus the buffer Q)."""
    orig = lib15.slot_pair; lib15.slot_pair = lambda dim, seed: ssp_pair(dim, seed, Q)
    try: yield
    finally: lib15.slot_pair = orig


def name27(kind, bb, d, seed): return f'{kind}_{bb}_{d}_s{seed}'


def load27(kind, bb, d, path, dim):
    c = load(path); ed = ssp_pair(dim, c["seed"], get_Q(kind, bb, d)); ed.load_state_dict(c['editor']); return ed.eval().requires_grad_(False)




@torch.no_grad()
def off_Q(ed, bb, d, Q):
    """share of the step-1 slot update outside span(Q) on the dev clean slot codes (max over plus / minus; ~0 by construction)."""
    X = slot_matrix(bb, d, 'dev').float().to(DEV).reshape(-1, Q.shape[0]); Qd = Q.float().to(DEV); out = {}
    for op in ('plus', 'minus'):
        m = ed[op]; u = (m.b + m.u(m.v(X))); u = (u @ m.Q) @ m.Q.T; r = u - (u @ Qd) @ Qd.T; out[op] = float(r.norm() / u.norm().clamp_min(1e-12))
    return out


def train_admit27(eng, kind, bb, d, seed):
    """lib15.train_admit for C1-slot with the projected editor (kind C1-P / C1-R). Writes local/<name>_u<upd>.pt,
    results/train27/<name>.json and results/train27/hist/<name>_u<upd>.jsonl; idempotent."""
    name = name27(kind, bb, d, seed); rf = TRAIN27 / f'{name}.json'
    if rf.exists(): return read(rf)
    Q = get_Q(kind, bb, d); first = None
    for upd in (UPD['C1'], 2 * UPD['C1']):
        t0 = time.time()
        with proj_c1(Q): ed, hist = lib15.train_c1(eng, bb, d, seed, 'C1-slot', updates=upd)
        assert isinstance(ed['plus'], ProjSlotEditor) and torch.equal(ed['plus'].Q.cpu(), Q.float())
        tsec = time.time() - t0; a = lib15.admit(eng, 'C1-slot', ed, bb, d); path = ROOT / f'local/{name}_u{upd}.pt'
        save(path, dict(editor={k: v.cpu() for k, v in ed.state_dict().items()}, seed=seed, kind=kind, updates=upd, Q_sha256=sha(q_file(kind, bb, d))))
        write(f'results/train27/hist/{name}_u{upd}.jsonl', hist)
        rec = dict(name=name, kind=kind, backbone=bb, domain=d, seed=seed, updates=upd, path=str(path.relative_to(ROOT)), sha256=sha(path),
                   Q_sha256=sha(q_file(kind, bb, d)), admitted=a['admitted'], dev_step1=dict(plus=a['plus'], minus=a['minus']), train_seconds=tsec,
                   decode_seconds=a['decode_seconds'], update_outside_Q=off_Q(ed, bb, d, Q), train_terms=terms(hist), first_attempt=first)
        print('train27', name, upd, 'dev', round(a['plus']['rate'], 3), round(a['minus']['rate'], 3), 'admitted', a['admitted'], round(tsec), flush=True)
        if a['admitted']: break
        first = dict(updates=upd, dev_step1=rec['dev_step1'], sha256=rec['sha256'])
    if not rec['admitted']: rec['note'] = 'not admitted after the retrain with twice the updates'
    dump(rf, rec); return rec


def ops27(ed, bb, d, split):
    pos = slots(bb, d, split); return {op: PosOp(ed[op], 'slot', pos) for op in ('plus', 'minus')}


class Unproj:
    """the same parameters without the projection: h_slot + b + U V h_slot."""
    def __init__(self, m): self.m = m
    def __call__(self, h, mk, pos):
        z = h.float(); ar = torch.arange(len(h), device=h.device); hs = z[ar, pos]; out = z.clone()
        out[ar, pos] = hs + self.m.b + self.m.u(self.m.v(hs)); return out.to(h.dtype)


@torch.no_grad()
def step1_writes(bb, d, ed, split=SPLIT27):
    """Per op: chord distance of the step-1 slot to c(target) and the share whose vote readout (argmax_full) is the target, for the projected
    and the unprojected write, from every (world, state) clean encoding of the split."""
    ws = worlds5(d, split); pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV)
    st = S.states(d); model = vote_model(bb, d)
    chord = torch.stack([(Cw[:, (i + 1) % len(st)] - Cw[:, i]).norm(dim=-1) for i in range(len(st))], 1).mean(1); out = {}
    for op in ('plus', 'minus'):
        for tag, fn in (('projected', ed[op]), ('unprojected', Unproj(ed[op]))):
            dist, hit, hit0 = [], [], []
            for s in st:
                c = cache5(bb, d, split, s); h, m = c['h'].to(DEV), c['m'].to(DEV); y = S.advance(d, s, op, 'natural'); e = fn(h, m, pos)
                dist.append(((e[ar, pos].double() - Cw[:, y]).norm(dim=-1) / chord).cpu())
                ro = readout(e, m, pos, Cw, model)['full']; hit += [int(r == y) for r in ro]; hit0 += [int(r == s) for r in ro]
            v = torch.cat(dist).numpy()
            out[f'{op}/{tag}'] = dict(dist_chords=dict(median=float(np.median(v)), q25=float(np.quantile(v, .25)), q75=float(np.quantile(v, .75))),
                                      readout_target=float(np.mean(hit)), readout_source=float(np.mean(hit0)), n=len(v))
    return out


# ---------------------------------------------------------------- locked verdict (B96)
def seed_class(ch):
    """ch: ws13_chains.cell_summary output of one editor (plus, minus, alt, D)."""
    p, m, D = ch['plus'], ch['minus'], ch['D']
    if p['R2N'] >= .90 and m['R2N'] >= .90 and D is not None and D <= .20: return 'H-P-state'
    if min(p['R1'], m['R1']) >= .90 and D is not None and D >= .50 and max(p['R2N'], m['R2N']) <= .50: return 'H-P-instr'
    if max(p['R1'], m['R1']) < .50: return 'H-P-none'
    return 'other'


def cell_verdict(classes):
    from collections import Counter
    c = Counter(classes)
    for k in ('H-P-state', 'H-P-instr', 'H-P-none'):
        if c[k] >= 2: return k
    return 'mixed'
