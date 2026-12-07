"""v14 SM (GPU, latents only, no decoding; descriptive; PLAN v14 SM). --backbone bart|t5 and --smoke | --run.
Editors: the thirteenth round's WS-C1 on weekday (composability_mechanisms_v12 local/ws13_<bb>_WS-C1_weekday_s<seed>_u600.pt, seeds 59-61);
T5Gemma is the object, BART-base the comparison (same objective, domain and seeds). Path: one-way plus, 2N steps (the stored chain length)
from each world's start on confirm5 (as the round's chains). At every step t, per world:
- slot distance: ||h_t[slot] - c_w(g_t)|| / chord_w, with g_t the gold state after t steps, c_w the world's clean slot encodings and
  chord_w = mean over the N states x of ||c_w(advance(x, plus)) - c_w(x)|| (one chord = the distance between neighbouring states);
- the locked vote readout of the slot (lib11.readout, argmax_full) and whether it equals g_t;
- the step-t write h_t - h_{t-1}: energy in the slot's planes (the span of the world's centred clean slot encodings, as the round's WL
  shares), on the slot off the planes, and on the other tokens (context); shares and absolute energies.
Summaries per editor and step: medians over worlds (distance, energies, shares) and the share of worlds read as g_t.
--smoke (rule 10, before the lock): one editor, the first 8 dev worlds, 2N steps; local/smoke. --run: after the lock.
Output: results/sm_<bb>.json (results/sm_smoke_<bb>.json)."""
import time
from lib14 import *

D_SM, SEEDS_SM = 'weekday', (59, 60, 61)


@torch.no_grad()
def walk(bb, d, ed, split, limit=None):
    ws = worlds5(d, split)[:limit]; n = len(ws); N = len(S.states(d)); pos = slots(bb, d, split)[:n].to(DEV); ar = torch.arange(n, device=DEV)
    Cw = slot_matrix(bb, d, split)[:n].to(DEV); model = vote_model(bb, d); C = {s: cache5(bb, d, split, s) for s in S.states(d)}
    Q = []
    for w in range(n):
        X = Cw[w] - Cw[w].mean(0); U, sv, _ = torch.linalg.svd(X.T, full_matrices=False); Q.append(U[:, sv > 1e-6 * sv.max()])
    idx = {s: i for i, s in enumerate(S.states(d))}
    chord = torch.stack([torch.stack([(Cw[w, idx[S.advance(d, x, 'plus')]] - Cw[w, idx[x]]).norm() for x in S.states(d)]).mean() for w in range(n)])
    g = [w['start_state'] for w in ws]; h = torch.stack([C[s]['h'][i] for i, s in enumerate(g)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(g)]).to(DEV)
    steps = []
    for t in range(1, 2 * N + 1):
        prev = torch.tensor(g, device=DEV); g = [S.advance(d, s, 'plus') for s in g]; h1 = apply_op(ed['plus'], h, m, prev)
        dl = (h1.double() - h.double()) * m[..., None]; ds = dl[ar, pos]; hs = h1[ar, pos].double()
        dist = torch.stack([(hs[w] - Cw[w, idx[g[w]]]).norm() / chord[w] for w in range(n)])
        pin = torch.stack([(ds[w] @ Q[w]).square().sum() for w in range(n)]); slot = ds.square().sum(1); ctx = dl.square().sum((1, 2)) - slot
        tot = (slot + ctx).clamp_min(1e-30); rd_ = readout(h1, m, pos, Cw, model)['full']; read_ok = [int(rd_[w]) == g[w] for w in range(n)]
        med = lambda x: float(torch.median(x).cpu())
        steps.append(dict(step=t, slot_distance_chords=med(dist), slot_distance_q90=float(torch.quantile(dist.float(), .9).cpu()), read_gold=float(np.mean(read_ok)),
                          energy_in_plane=med(pin), energy_slot_off_plane=med(slot - pin), energy_context=med(ctx),
                          share_in_plane=med(pin / tot), share_slot_off_plane=med((slot - pin) / tot), share_context=med(ctx / tot)))
        h = h1
    return dict(worlds=n, steps=steps, chord_median=float(torch.median(chord).cpu()))


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv; t0 = time.time(); eng = engine8(bb)
    if not smoke: assert lock_ok(), 'SM --run only after the lock'
    split, lim = ('dev', 8) if smoke else ('confirm5', None); out = {}
    for s in (SEEDS_SM[:1] if smoke else SEEDS_SM):
        f = V13DIR / f'local/ws13_{bb}_WS-C1_{D_SM}_s{s}_u{UPD13["WS-C1"]}.pt'; ed = lib11.load_editor9(eng, f)
        out[f'WS-C1_{D_SM}_s{s}'] = r = dict(checkpoint=str(f.relative_to(EXP)), split=split, **walk(bb, D_SM, ed, split, lim))
        print('sm', bb, s, json.dumps([(x['step'], round(x['slot_distance_chords'], 3), round(x['read_gold'], 3), round(x['share_in_plane'], 3)) for x in r['steps']]), flush=True)
    dump(ROOT / (f'results/sm_smoke_{bb}.json' if smoke else f'results/sm_{bb}.json'), dict(editors=out, resources=eng.resources(), seconds=time.time() - t0))


if __name__ == '__main__':
    main()
