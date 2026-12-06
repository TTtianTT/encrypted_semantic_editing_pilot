"""v12 MP for the decoder-only Gemma-2-2B C3-U4 (seeds 45-47, weekday; GPU; PLAN v12 MP, section 5 item 5). --part decode|screen|smoke.
Runs v9's own DO code (composability_mechanisms_v8: do_sim.do_cells, do_run.run_cell, do_sim.readout_fn / simulate) unchanged, with the
one-way minus path added (2N = 14 steps from each world's start; v9 ran plus and alternating only):
- decode (after the lock): the completion decode of the one-way minus chain on confirm7 (greedy, as v9 DO); per seed R_2N; also the
  one-way plus chain re-read from v9's do_run_gemma.json.gz (decoded) for the population rule;
- screen (after the lock): the latent minus chain read with v9's locked DO readout (equal-weight plane readout on the world's clean
  latents); predicted R_2N = share of worlds whose readout equals the gold state at every step 1..14;
- smoke (before the lock; rule 10): seed 45, the first 8 dev worlds, the minus chain decoded for 3 steps (no latent minus simulation:
  PLAN v12 section 5 item 5); outputs under local/smoke.
Output: results/mp_gemma_decode.json, results/mp_gemma_screen.json."""
import gzip
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'composability_mechanisms_v8'))
from do_sim import *                     # noqa: E402  (v9 DO code; ROOT = composability_mechanisms_v8)
import do_run as DR                      # noqa: E402

V12 = HERE
MODEL, D, SEEDS = 'gemma', 'weekday', (45, 46, 47)


def lock12_ok():
    p = V12 / 'protocol.json'; return p.exists() and json.loads(p.read_text()).get('locked') is True


def setup(split):
    prep = read(ROOT / f'results/do_prep_{MODEL}.json'); layer = prep['layer']; L = load(ROOT / f'local/do_{MODEL}_{D}_{split}.pt')
    wmap = {w['world_id']: w for w in worlds5(D, split)}; ws = [wmap[i] for i in L['world_ids']]; cells = do_cells(MODEL, D, layer)
    return layer, L, ws, cells


def main():
    require_slurm(); part = sys.argv[sys.argv.index('--part') + 1]; t0 = time.time(); N = len(S.states(D))
    if part != 'smoke': assert lock12_ok(), 'MP Gemma: only after the v12 lock'
    split = 'dev' if part == 'smoke' else CONF(D); layer, L, ws, cells = setup(split); out = dict(split=split, layer=layer, cells={})
    if part in ('decode', 'smoke'):
        eng = DEngine(model=MODEL); n = 8 if part == 'smoke' else len(ws); steps = 3 if part == 'smoke' else 2 * N
        plus = json.load(gzip.open(ROOT / f'results/do_run_{MODEL}.json.gz', 'rt'))
        for s in (SEEDS[:1] if part == 'smoke' else SEEDS):
            step, _ = cells[f'C3U4_s{s}']; r = DR.run_cell(eng, D, ws[:n], L['pos'][:n], L['latents'][:n], layer, step, ['minus'] * steps)
            ok = r['ok']; c = dict(minus_R=[float(np.mean([x[k] for x in ok])) for k in range(steps)], worlds=len(ok), world_ids=r['world_ids'], ok=ok)
            if part == 'decode':
                pk = f'{split}/{D}/C3U4_s{s}/plus'; c['plus_R2N'] = float(np.mean([all(x) for x in plus[pk]['ok']])); c['minus_R2N'] = c['minus_R'][-1]
            out['cells'][f'C3U4_s{s}'] = c; print('mp gemma', part, s, [round(x, 3) for x in c['minus_R']][-3:], c.get('plus_R2N'), flush=True)
        out['resources'] = eng.resources()
        dst = V12 / ('local/smoke' if part == 'smoke' else 'results'); dst.mkdir(parents=True, exist_ok=True)
        dump(dst / ('mp_gemma_smoke.json' if part == 'smoke' else 'mp_gemma_decode.json'), dict(out, seconds=time.time() - t0)); return
    Xtr = load(ROOT / f'local/do_{MODEL}_{D}_train.pt')['latents']; P = load(ROOT / f'local/do_{MODEL}_{D}_srrr.pt')['planes']
    rd, lam = readout_fn(Xtr, L['latents'], P, D); out['lambda'] = lam.tolist()
    for s in SEEDS:
        step, _ = cells[f'C3U4_s{s}']; sim = simulate(step, L['latents'], ws, D, ['minus'] * (2 * N), rd)
        out['cells'][f'C3U4_s{s}'] = dict(R2N_minus_predicted=pred(sim), worlds=len(ws)); print('mp gemma screen', s, out['cells'][f'C3U4_s{s}'], flush=True)
    dump(V12 / 'results/mp_gemma_screen.json', dict(out, seconds=time.time() - t0))


if __name__ == '__main__':
    main()
