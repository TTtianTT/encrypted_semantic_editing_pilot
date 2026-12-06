"""v12 MP latent screen (GPU; PLAN v12 MP and section 5 item 5). --check | --run.
For every cell of results/mp_population.json (the locked population and the descriptive one; encoder-decoder backbones; the decoder-only
Gemma cells are screened by mp_gemma.py with v9's own DO code): the one-way minus chain of 2N steps simulated in latent space from each
world's start on the cell's original confirmation set (lib11.simulate_chain: the chain dynamics without decoding), read at every step
with the locked vote readout of the (backbone, domain) (lib11.vote_model: planes + the locked lam 'full'; egoside: vote_model12); predicted R_2N = share of
worlds whose readout equals the gold state at every step 1..2N.
Locked test (on the locked population; seed-cells whose decoded minus R_2N < 0.90 are 'non-composing', >= 0.90 'composing'):
  H-screen-catch: >= 80% of the non-composing seed-cells have a prediction < 0.90 and >= 80% of the composing ones a prediction >= 0.90;
  H-screen-miss: >= half of the non-composing seed-cells have a prediction >= 0.90; otherwise mixed; fewer than 4 non-composing: not evaluable.
--check (before the lock; no forward pass, no prediction): resolve and load every cell's editor, the caches of its split, its slot positions
and its readout model, and record the resolution (results/mp_screen_check.json).
--run (after the lock only): results/mp_screen.json (per cell: predicted R_2N, decoded R_2N, split; verdicts for the locked population;
the same counts for the descriptive population)."""
import time
import types
from lib12 import *

ROUND_SPLIT = {'v1': 'confirm', 'v3': 'confirm3', 'v4': 'confirm4', 'v5': 'confirm5', 'v6': 'confirm6', 'v7': 'confirm7', 'v9': 'confirm7'}
_slots12 = slots


def split_of(c):
    if c['round'] == 'v8': return 'confirm8' if c['domain'] == S.NAT else 'confirm7'
    return ROUND_SPLIT[c['round']]


def slots_v1(bb, d, split):
    """v1 confirm worlds (template 0): the constant slot position of the v4 table, or of v3's audit for egoside (not in the v4 table)."""
    tab = read(V4DIR / 'data/slot_positions.json')[bb]
    if d not in tab: tab = read(V3DIR / 'data/slot_positions.json')[bb]
    sp = tab[d]; assert 'all' in sp, (bb, d); return torch.tensor([sp['all']] * len(worlds5(d, split)))


def vote_model12(bb, d):
    """lib11.vote_model, except egoside (absent from lib11.vote_lams): v3's locked calibration (composability_mechanisms_v2/protocol.json
    calib/<bb>/egoside, identical to results/calib_<bb>.json, which lib11 reads for compass)."""
    if d != 'egoside': return vote_model(bb, d)
    m = read(V3DIR / 'protocol.json')['calib'][bb][d]['models']
    return dict(P=planes(bb, d), lams={k: torch.tensor(v['lam'], dtype=torch.float64) for k, v in m.items()})


def cell_slots(bb, d, split):
    return slots_v1(bb, d, split) if split == 'confirm' else slots(bb, d, split)


def _p(x):
    return x if isinstance(x, str) else x['path']


def resolve(c, dims):
    """(ops thunk, checkpoint path, loader name) of a population cell."""
    bb, d, s, e, rd = c['backbone'], c['domain'], c['seed'], c['editor'], c['round']; eng = types.SimpleNamespace(d=dims[bb]); split = split_of(c)
    be = lambda p: (p, 'load_editor', lambda: (lambda ed: {op: ed[op] for op in ('plus', 'minus')})(load_editor(eng, p)))
    b9 = lambda p: (p, 'load_editor9', lambda: (lambda ed: {op: ed[op] for op in ('plus', 'minus')})(load_editor9(eng, p)))
    sl = lambda p: (p, 'slot_ops_from', lambda: slot_ops_from(p, dims[bb], cell_slots(bb, d, split)))
    if rd == 'v1' and e == 'C3': return be(V1 / f'local/e1_C3_{d}_s{s}_0600.pt')
    if rd == 'v3' and e in ('C3_l3', 'C3_l10', 'C3_rrrinit'): return be(V3DIR / f"local/a_C3_{e[3:]}_{d}_s{s}.pt")
    if rd == 'v4' and e == 'C3U4': return be(V4DIR / f'local/u_C3U4_{d}_s{s}_u{read(V4DIR / "results/u_train.json")[f"C3U4/{d}/s{s}"]["updates"]}.pt')
    if rd == 'v4' and e == 'P2C3': return be(V4DIR / f'local/p2_a_C3_6000_{d}_s{s}.pt')
    if rd == 'v5' and e in ('P2b', 'P2c'): return be(V4DIR / f"local/p2_{'b_L2_600' if e == 'P2b' else 'c_L2_6000'}_{d}_s{s}.pt")
    if rd == 'v5' and e in ('C3n1200', 'C3n2400', 'C3U4n'): return be(V5DIR / read(V5DIR / f'results/train_new_{bb}_L.json')[f'{e}/{d}/s{s}']['path'])
    if rd == 'v6' and e.startswith('C3n'): return be(V6DIR / _p(read(V6DIR / 'results/train_new_bart_C.json')[f'{e}/{d}/s{s}']))
    if rd == 'v6' and e == 'SC3U4': return sl(V6DIR / _p(read(V6DIR / 'results/train_new_bart_M.json')[f'SC3U4/{d}/s{s}']))
    if rd == 'v7' and e.startswith('C3n') and e.endswith('s7'): return be(V7DIR / read(V7DIR / 'results/train_new_bart_C.json')[f'{e[:-2]}/{d}/s{s}']['path'])
    if rd == 'v8' and e == 'SC3U4nat': return sl(V8DIR / f'local/n8_bart_SC3U4_{d}_s{s}_u1200.pt')
    if rd == 'v8' and e == 'C3U4' and bb == 't5_9b': return be(V8DIR / f'local/n8_t5_9b_C3U4_{d}_s{s}_u1200.pt')
    if rd == 'v9' and e in ('C3U4', 'LoReFTC3U4') and bb in ('bart', 't5'): return b9(V9DIR / f'local/n9_{bb}_{e}_{d}_s{s}_u1200.pt')
    raise KeyError(f'unresolved cell {rd} {e} {bb} {d} s{s}')


def cells_of(pop):
    """Unique cells of the locked and descriptive populations (encoder-decoder backbones), keyed by editor_id."""
    out = {}
    for c in pop['descriptive_population']:
        if c['backbone'] != 'gemma': out[c['editor_id']] = dict(c, locked=False)
    for c in pop['locked_population']:
        if c['backbone'] != 'gemma': out[c['editor_id']]['locked'] = True
    return out


def screen_verdict(pred, obs):
    """pred, obs: {cell: R_2N}. Non-composing: obs < 0.90."""
    nc = [k for k in obs if obs[k] < .90]; co = [k for k in obs if obs[k] >= .90]
    if len(nc) < 4: return dict(verdict='not evaluable', non_composing=len(nc), composing=len(co))
    caught = sum(pred[k] < .90 for k in nc) / len(nc); kept = sum(pred[k] >= .90 for k in co) / len(co) if co else None; missed = 1 - caught
    v = 'H-screen-catch' if caught >= .80 and (kept is not None and kept >= .80) else 'H-screen-miss' if missed >= .5 else 'mixed'
    return dict(verdict=v, non_composing=len(nc), composing=len(co), share_noncomposing_predicted_below=caught, share_noncomposing_predicted_above=missed,
                share_composing_predicted_above=kept)


def main():
    require_slurm(); run = '--run' in sys.argv; t0 = time.time()
    if run: assert lock_ok(), 'MP latent minus predictions only after the lock (rule 10)'
    pop = read(ROOT / 'results/mp_population.json'); cells = cells_of(pop)
    dims = {bb: int(cache5(bb, d, split_of(c), 0)['h'].shape[-1]) for c in cells.values() for bb, d in [(c['backbone'], c['domain'])]}
    out = dict(cells={}, n=len(cells))
    for k, c in sorted(cells.items()):
        bb, d = c['backbone'], c['domain']; split = split_of(c); p, how, thunk = resolve(c, dims); N = len(S.states(d))
        ws = worlds5(d, split); pos = cell_slots(bb, d, split); model = vote_model12(bb, d)
        rec = dict(round=c['round'], editor=c['editor'], backbone=bb, domain=d, seed=c['seed'], split=split, worlds=len(ws), checkpoint=str(Path(p).relative_to(EXP)),
                   loader=how, locked=c['locked'], R2N_minus_decoded=c['R2N_minus'], R2N_plus_decoded=c['R2N_plus'], decoded_worlds=c['worlds'])
        if not run:
            ops = thunk(); assert set(ops) == {'plus', 'minus'}; assert len(pos) == len(ws) and len(cache5(bb, d, split, 0)['h']) == len(ws), (k, len(pos), len(ws))
            rec.update(caches_ok=all(cpath(bb, d, split, s).exists() for s in S.states(d)), planes=len(model['P']), lams=sorted(model['lams']))
        else:
            ops = thunk(); lib11.slots = lambda bb_, d_, sp_: cell_slots(bb_, d_, sp_)
            sim = simulate_chain(bb, d, ops, ['minus'] * (2 * N), model, split=split); A, G = sim['argmax']['full'], sim['states']
            rec['R2N_minus_predicted'] = float(np.mean([all(a == g for a, g in zip(x, y)) for x, y in zip(A, G)])); lib11.slots = slots
        out['cells'][k] = rec; print('mp', 'run' if run else 'check', k, split, len(ws), how, rec.get('R2N_minus_predicted', rec.get('caches_ok')), flush=True)
    if run:
        L = {k: r for k, r in out['cells'].items() if r['locked']}
        out['verdict_locked'] = screen_verdict({k: r['R2N_minus_predicted'] for k, r in L.items()}, {k: r['R2N_minus_decoded'] for k, r in L.items()})
        out['descriptive_all'] = screen_verdict({k: r['R2N_minus_predicted'] for k, r in out['cells'].items()}, {k: r['R2N_minus_decoded'] for k, r in out['cells'].items()})
    out['seconds'] = time.time() - t0; dump(ROOT / ('results/mp_screen.json' if run else 'results/mp_screen_check.json'), out)


if __name__ == '__main__':
    main()
