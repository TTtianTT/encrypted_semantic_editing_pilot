"""Unit C (PLAN.md section 4): minimum rank of multi-step cyclic edits, r_min = N - gcd(N, s); month, N = 12.
--part fit (GPU job, before protocol_C.json): synthetic checks (4.2, float64 CPU inside the job); BART-base confirm29 month encodings
  (all 12 states; encoded only); S-RRR fits for s = 1..6 and one random permutation per cycle type (gcd 1, 2, 3, 4, 6), ranks 1..12,
  directly on the s-step targets (lib11.fit_srrr_X, never a power of the +1 map); train fit errors. results/c29_fit.json, local/c29_*.
--part run (GPU, after protocol_C.json): latent chains of 24 steps from every (confirm29 world, start state), slot readout and BART decode
  per step; confirm29 fit errors. Then analyze -> results/c29_verdicts.json."""
import math
import gzip
from lib29 import *
import lib11

D3 = 'month'; N3 = 12; BB = 'bart'; POS = 7
SHIFTS = (1, 2, 3, 4, 5, 6)
GCDS = (1, 2, 3, 4, 6)
RANKS_FIT = tuple(range(1, 13))
SPLIT = sys.argv[sys.argv.index("--split") + 1] if "--split" in sys.argv else CONF      # Amendment 2: confirm7 (BART reconstructs only quantities 1-9)
LOCK = R29 / ("protocol_C.json" if SPLIT == CONF else "protocol_C2.json")
SUF = "" if SPLIT == CONF else f"_{SPLIT}"


def rmin(N, s): return N - math.gcd(N, s)


def shift_map(N, s): return [(i + s) % N for i in range(N)]


def perm_map(N, g, seed=PERM_SEED):
    """random permutation with g cycles of length N / g (the cycle type of the s-shift with gcd(N, s) = g)."""
    rng = random.Random(f'{seed}/{N}/{g}'); st = list(range(N)); rng.shuffle(st); L = N // g; nxt = [None] * N
    for c in range(g):
        cyc = st[c * L:(c + 1) * L]
        for j, x in enumerate(cyc): nxt[x] = cyc[(j + 1) % L]
    return nxt


def n_cycles(nxt):
    seen = set(); c = 0
    for i in range(len(nxt)):
        if i in seen: continue
        c += 1; j = i
        while j not in seen: seen.add(j); j = nxt[j]
    return c


def maps():
    out = {f's{s}': dict(kind='shift', s=s, nxt=shift_map(N3, s), r_min=rmin(N3, s)) for s in SHIFTS}
    for g in GCDS:
        nx = perm_map(N3, g); assert n_cycles(nx) == g; out[f'perm_g{g}'] = dict(kind='perm', g=g, nxt=nx, r_min=N3 - g)
    return out


# ---------------------------------------------------------------- synthetic (PLAN 4.2)
def rrr_residuals(X, Y, ranks):
    """reduced-rank affine least squares of the residual update D = Y - X on X (rows = points): relative residual per rank."""
    Xc = X - X.mean(0); D = Y - X; Dc = D - D.mean(0); B = np.linalg.pinv(Xc) @ Dc; F = Xc @ B
    _, sv, Vt = np.linalg.svd(F, full_matrices=False); tot = float((Dc ** 2).sum()); out = {}
    for r in ranks:
        Ar = B @ Vt[:r].T @ Vt[:r]; out[r] = float(((Dc - Xc @ Ar) ** 2).sum()) / tot
    return out, [float(x) for x in sv[:13]]


def synthetic():
    rng = np.random.default_rng(2905); dim = 64; C = rng.normal(size=(N3, dim)); res = dict(exact={}, approx={}, theory={})
    for name, m in maps().items():
        nx = m['nxt']; P = np.eye(N3)[nx]                       # (P x)_i = x_{nxt(i)}
        V0 = np.eye(N3) - 1.0 / N3                              # zero-sum projector
        res['theory'][name] = dict(r_min=m['r_min'], rank_P_minus_I_on_V0=int(np.linalg.matrix_rank((P - np.eye(N3)) @ V0, tol=1e-9)), cycles=n_cycles(nx))
        rr, sv = rrr_residuals(C, C[nx], RANKS_FIT)
        first = next((r for r in RANKS_FIT if rr[r] < 1e-8), None)
        res['exact'][name] = dict(residual=rr, singular_values=sv, first_exact_rank=first, matches=first == m['r_min'])
        Wn = 96; U = rng.normal(size=(Wn, 1, dim)); Xw = C[None] + U + 0.05 * rng.normal(size=(Wn, N3, dim))
        X = Xw.reshape(-1, dim); Y = Xw[:, nx].reshape(-1, dim); ra, sva = rrr_residuals(X, Y, RANKS_FIT)
        res['approx'][name] = dict(residual=ra, singular_values=sva, first_rank_below_5pct=next((r for r in RANKS_FIT if ra[r] <= .05), None))
    res['C1_holds'] = all(v['matches'] for v in res['exact'].values()) and all(v['rank_P_minus_I_on_V0'] == v['r_min'] for v in res['theory'].values())
    return res


# ---------------------------------------------------------------- BART
def cfile(s): return R29 / f'local/c29_{BB}_{D3}_{CONF}_s{s}.pt'


def encode_conf(eng):
    ws = worlds29(D3, CONF); ids = [w['world_id'] for w in ws]; tok = eng.tok
    seqs = [[tok(eng.wrap(lib27d.ren(w, s)), add_special_tokens=not eng.chat)['input_ids'] for s in S.states(D3)] for w in ws]
    diff = sorted({i for q in seqs for x in q for i in range(len(x)) if len({len(y) for y in q}) == 1 and x[i] != q[0][i]})
    for s in S.states(D3):
        f = cfile(s)
        if f.exists() and load(f)['world_ids'] == ids: continue
        hs, ms = [], []
        for i in range(0, len(ws), 32):
            h, m = eng.encode([lib27d.ren(w, s) for w in ws[i:i + 32]]); hs.append(h.float().cpu()); ms.append(m.cpu())
        save(f, dict(h=torch.cat(hs), m=torch.cat(ms), world_ids=ids))
    return dict(differing_positions=diff, same_length=all(len({len(y) for y in q}) == 1 for q in seqs))


def conf_X():
    if SPLIT != CONF:
        assert all(int(p) == POS for p in lib11.slots(BB, D3, SPLIT)); C = [lib11.cache5(BB, D3, SPLIT, s) for s in S.states(D3)]
        return torch.stack([c["h"][:, POS].double() for c in C], 1), C
    C = [load(cfile(s)) for s in S.states(D3)]; return torch.stack([c['h'][:, POS].double() for c in C], 1), C


def rel_resid(Xw, nx, f):
    L, R, b = (f[k].double() for k in ('left', 'right', 'bias')); X = Xw.reshape(-1, Xw.shape[-1]); Y = Xw[:, nx].reshape(-1, Xw.shape[-1])
    return float(((X + X @ L @ R + b - Y) ** 2).sum() / ((Y - X) ** 2).sum())


def part_fit():
    of = R29 / 'results/c29_fit.json'; t0 = time.time(); res = dict(maps=maps(), synthetic=synthetic()); print('C29 synthetic C1_holds', res['synthetic']['C1_holds'],
                                                                                                   json.dumps({k: v['first_exact_rank'] for k, v in res['synthetic']['exact'].items()}), flush=True)
    eng = lib11.engine5(BB); make_worlds(D3); res['encode'] = encode_conf(eng); res['confirm29_sha256'] = {s: sha(cfile(s)) for s in S.states(D3)}
    Xtr = lib11.slot_matrix(BB, D3, 'train'); res['train_shape'] = list(Xtr.shape); fits = {}; res['train_resid'] = {}
    for name, m in res['maps'].items():
        F, info = fit_srrr_X(Xtr, {'plus': m['nxt']}, list(RANKS_FIT))
        for r in RANKS_FIT: fits[name, r] = F['plus', r]
        res['train_resid'][name] = {r: rel_resid(Xtr, m['nxt'], F['plus', r]) for r in RANKS_FIT}
        print('C29 fit', name, m['r_min'], json.dumps({r: round(v, 4) for r, v in res['train_resid'][name].items()}), flush=True)
    save(R29 / 'local/c29_fits.pt', fits); res['fits_sha256'] = sha(R29 / 'local/c29_fits.pt')
    res["smoke_train"] = smoke(eng, fits, res["maps"]); print("C29 smoke", json.dumps({k: (v["traj"], v["latent"], v["example"]) for k, v in res["smoke_train"].items()}), flush=True); res['seconds'] = time.time() - t0; dump(of, res)


def run_ranks(m):
    return [r for r in range(4, 13)] if m['kind'] == 'shift' else [r for r in range(max(4, m['r_min'] - 2), 13)]


def cat_pad(C):
    """states stacked (chain j = s0 * W + w), every state padded to the longest encoding (right padding, mask 0)."""
    T = max(c["h"].shape[1] for c in C); F = torch.nn.functional
    return (torch.cat([F.pad(c["h"], (0, 0, 0, T - c["h"].shape[1])) for c in C]), torch.cat([F.pad(c["m"], (0, T - c["m"].shape[1])) for c in C]))


@torch.no_grad()
def chains(eng, Xc, C, ws, nxt, fr, n_steps=24, bs=640):
    """latent chains from every (world, start state): slot v <- v + v L R + b; nearest-code readout and BART decode of every step."""
    Wn = len(ws); H0, M0 = cat_pad(C)          # chain j = s0 * W + w
    widx = torch.arange(Wn).repeat(N3); s0 = torch.arange(N3).repeat_interleave(Wn); nx = torch.tensor(nxt)
    L, R, b = (fr[k].double() for k in ('left', 'right', 'bias'))
    v = Xc[widx, s0].clone(); st = s0.clone(); ok = torch.ones(len(st), dtype=torch.bool); lok = torch.ones(len(st), dtype=torch.bool); traj, lat, step_acc, lat_traj = [], [], [], []
    for k in range(1, n_steps + 1):
        v = v + v @ L @ R + b; st = nx[st]
        dist = ((Xc[widx] - v[:, None]) ** 2).sum(-1); lc = dist.argmin(1) == st; lok &= lc
        h = H0.clone(); h[:, POS] = v.to(h.dtype); outs = []
        for lo in range(0, len(h), bs): outs += lib11.dec(eng, h[lo:lo + bs].cuda(), M0[lo:lo + bs].cuda())
        sc = torch.tensor([bool(Ev.score(o['text'], S.gold(ws[int(wi)], int(si), 0), ws[int(wi)], o['ended'])['success']) for o, wi, si in zip(outs, widx, st)])
        ok &= sc; traj.append(float(ok.float().mean())); step_acc.append(float(sc.float().mean())); lat.append(float(lc.float().mean())); lat_traj.append(float(lok.float().mean()))
    return dict(traj=traj, step=step_acc, latent=lat, latent_traj=lat_traj, per_chain_traj_end=ok.tolist(), example=outs[0]['text'])


def smoke(eng, fits, maps_):
    """pre-test on 8 TRAIN worlds (never confirm29): s1 and s6 at rank 11, 3 steps."""
    ws = worlds5(D3, 'train')[:8]; C = [{k: v[:8] for k, v in lib11.cache5(BB, D3, 'train', s).items() if k in ('h', 'm')} for s in S.states(D3)]
    Xs = lib11.slot_matrix(BB, D3, 'train')[:8]
    return {n: chains(eng, Xs, C, ws, maps_[n]['nxt'], fits[n, 11], 3) for n in ('s1', 's6')}


@torch.no_grad()
def recon(eng, C, ws, bs=640):
    """Amendment 2 gate: unedited reconstruction of every (world, state) clean encoding of the split (k = 0), overall and by quantity."""
    Wn = len(ws); H0, M0 = cat_pad(C); outs = []
    widx = torch.arange(Wn).repeat(N3); s0 = torch.arange(N3).repeat_interleave(Wn)
    for lo in range(0, len(H0), bs): outs += lib11.dec(eng, H0[lo:lo + bs].cuda(), M0[lo:lo + bs].cuda())
    ok = [bool(Ev.score(o['text'], S.gold(ws[int(wi)], int(si), 0), ws[int(wi)], o['ended'])['success']) for o, wi, si in zip(outs, widx, s0)]
    byq = {}
    for o, wi in zip(ok, widx): byq.setdefault(str(ws[int(wi)]['quantity']), []).append(o)
    return dict(split=SPLIT, rate=float(np.mean(ok)), n=len(ok), by_quantity={q: [int(sum(v)), len(v)] for q, v in sorted(byq.items(), key=lambda x: int(x[0]))},
                passes=float(np.mean(ok)) >= .95, examples=[o['text'] for o in outs[:2]])


@torch.no_grad()
def part_run():
    lk = read(LOCK); assert lk.get('locked') is True; fitres = read(R29 / 'results/c29_fit.json'); assert sha(R29 / 'local/c29_fits.pt') == lk['fits_sha256']
    fits = load(R29 / 'local/c29_fits.pt'); eng = lib11.engine5(BB); Xc, C = conf_X(); ws = worlds29(D3, SPLIT)
    f = R29 / f"results/c29_run{SUF}.json.gz"; out = json.load(gzip.open(f, 'rt')) if f.exists() else {}; t0 = time.time()
    rf = R29 / f"results/c29_recon{SUF}.json"
    if not rf.exists(): rc = recon(eng, C, ws); dump(rf, rc); print("C29 recon", json.dumps(rc), flush=True)
    for name, m in fitres['maps'].items():
        for r in run_ranks(m):
            key = f'{name}/r{r}'
            if key in out: continue
            t1 = time.time(); fr = fits[name, r]
            out[key] = dict(map=name, rank=r, r_min=m['r_min'], conf_resid=rel_resid(Xc, m['nxt'], fr), train_resid=fitres['train_resid'][name][str(r)]) | chains(eng, Xc, C, ws, m['nxt'], fr)
            with gzip.open(f, 'wt') as g: json.dump(out, g)
            print('C29 run', key, 'r_min', m['r_min'], 'traj24', round(out[key]['traj'][-1], 3), 'lat24', round(out[key]['latent'][-1], 3), round(time.time() - t1), flush=True)
    dump(R29 / f"results/c29_run{SUF}_complete.json", dict(split=SPLIT, keys=sorted(out), sha256=sha(f), seconds=time.time() - t0, resources=dict(max_memory_gb=torch.cuda.max_memory_allocated() / 1e9)))
    part_analyze()


def part_analyze():
    run = json.load(gzip.open(R29 / f"results/c29_run{SUF}.json.gz", "rt")); fitres = read(R29 / 'results/c29_fit.json'); res = dict(maps={}, synthetic_C1=fitres['synthetic']['C1_holds'])
    for name, m in fitres['maps'].items():
        cyc = 2 * N3 // math.gcd(N3, m['s']) if m['kind'] == 'shift' else 2 * N3 // m['g']
        rows_ = {int(k.split('/r')[1]): v for k, v in run.items() if v['map'] == name}
        tab = {r: dict(traj24=v['traj'][23], traj_2cyc=v['traj'][cyc - 1], latent24=v['latent'][23], latent_2cyc=v['latent'][cyc - 1], latent_traj24=v['latent_traj'][23],
                       train_resid=v['train_resid'], conf_resid=v['conf_resid']) for r, v in sorted(rows_.items())}
        dec = next((r for r in sorted(tab) if tab[r]['traj24'] >= .90 and tab[r]['traj_2cyc'] >= .90), None)
        fit = next((r for r in range(1, 13) if fitres['train_resid'][name][str(r)] <= .05), None)
        ok_r = {r: tab[r]["traj24"] >= .90 and tab[r]["traj_2cyc"] >= .90 for r in tab}; stable = next((r for r in sorted(tab) if all(ok_r[q] for q in tab if q >= r)), None)   # descriptive (not locked)
        res["maps"][name] = dict(kind=m["kind"], r_min=m["r_min"], two_cycles=cyc, r_dec=dec, r_dec_stable=stable, r_fit=fit, by_rank=tab)
    rd = lambda s: res['maps'][f's{s}']['r_dec'] or 13
    res['C2'] = dict(r_dec={s: res['maps'][f's{s}']['r_dec'] for s in SHIFTS}, rule='r_dec(5) > r_dec(6) and r_dec(1) > r_dec(6); None counts as > 12',
                     verdict='not evaluable' if res['maps']['s6']['r_dec'] is None else 'holds' if rd(5) > rd(6) and rd(1) > rd(6) else 'fails')
    res['C3'] = {s: dict(r_min=rmin(N3, s), r_dec=res['maps'][f's{s}']['r_dec'], r_fit=res['maps'][f's{s}']['r_fit'], equal=res['maps'][f's{s}']['r_dec'] == rmin(N3, s)) for s in SHIFTS}
    rf = R29 / f"results/c29_recon{SUF}.json"; res["recon"] = read(rf) if rf.exists() else None
    if res["recon"] is not None and not res["recon"]["passes"]: res["C2"]["verdict"] = "not evaluable (reconstruction gate, Amendment 2)"
    res["split"] = SPLIT; dump(R29 / f"results/c29_verdicts{SUF}.json", res); print('C29 verdicts', json.dumps(res['C2']), json.dumps(res['C3']), flush=True)


def main():
    require_slurm(); part = sys.argv[sys.argv.index('--part') + 1]
    {'fit': part_fit, 'run': part_run, 'analyze': part_analyze}[part]()


if __name__ == '__main__':
    main()
