"""v12 MP inventory completion for the v7 binding editors (GPU, BART; after the lock; descriptive; DEVIATIONS 18). --run.
The v7 K editors (composability_mechanisms_v6 cells7.k_cells7: Att2L-U8, Att2L-U4, Att1-U8 seeds 42-49, OR-U8 seeds 42-44) were decoded
in v7 on bind3 in all three paths but on name3 and bind3fix only on the plus path; the three layer-2 ablations of Att2L-U8 only on bind3
plus. Here, with v7's own code unchanged (k_cells7, k_chains.ablated, a per-step copy of v7's devchains.decode_chain) on v7's confirm7: the one-way minus chain of 30
steps (v7's bind3 minus length) from each world's start, for every such cell without a decoded minus chain. Non-cyclic domains: inventory
only (no vote readout; section 5 item 5). Output: results/mp_bind.json (per cell R_k, k = 1..30)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'composability_mechanisms_v6'))
from lib7 import *                       # noqa: E402  (v7 code; ROOT = composability_mechanisms_v6)
from cells7 import k_cells7              # noqa: E402
from k_chains import ablated             # noqa: E402
import time                              # noqa: E402


def lock12_ok():
    p = HERE / 'protocol.json'; return p.exists() and json.loads(p.read_text()).get('locked') is True


@torch.no_grad()
def chain_R(eng, d, ops, oplist, split):
    """v7 devchains.decode_chain (without the snap branch), recording the trajectory success R_k after every step."""
    ws = worlds5(d, split); n = len(ws); C = {s: cache5('bart', d, split, s) for s in S.states(d)}; t = tmpl(d)
    state = [w['start_state'] for w in ws]; h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
    ok = [True] * n; R = []
    for op in oplist:
        prev = torch.tensor(state, device=DEV); state = [S.advance(d, s, op) for s in state]; h = apply_op(ops[op], h, m, prev); out = dec(eng, h, m)
        ok = [a and Ev.score(out[j]['text'], S.gold(w, state[j], t), w, out[j]['ended'])['success'] for j, (a, w) in enumerate(zip(ok, ws))]; R.append(rate(ok)['rate'])
    return R


def main():
    require_slurm(); assert '--run' in sys.argv and lock12_ok(), 'MP binding decode only after the v12 lock'
    t0 = time.time(); eng = engine5('bart'); inv = json.loads((HERE / 'results/mp_inventory.json').read_text())['rows']
    todo = {(r['domain'], f"{r['editor']}_s{r['seed']}") for r in inv if r['round'] == 'v7' and not r['minus_decoded'] and not r.get('duplicate_of')}
    out = dict(split=CONFIRM, steps=30, cells={}, todo=sorted(map(list, todo)))
    for d, name, kind, ops in k_cells7(eng, CONFIRM):
        want = [(d, name)] + ([('bind3', name.replace(kind, f'{kind}-abl{am}')) for am in ('drop', 'uniform', 'self')] if d == 'bind3' and kind == 'Att2LU8' else [])
        if not any(w in todo for w in want): continue
        ops = ops() if callable(ops) else ops
        for dd, nm in want:
            if (dd, nm) not in todo: continue
            o = ops if nm == name else ablated(ops, nm.split('-abl')[1].rsplit('_s', 1)[0])
            R = chain_R(eng, dd, o, ['minus'] * 30, CONFIRM); out['cells'][f'{dd}/{nm}'] = dict(R=R, R30=R[-1])
            print('mp bind', dd, nm, out['cells'][f'{dd}/{nm}'], round(time.time() - t0), flush=True)
    out['missing'] = sorted(f'{d}/{n}' for d, n in todo if f'{d}/{n}' not in out['cells'])
    out['seconds'] = time.time() - t0; out['resources'] = eng.resources(); (HERE / 'results/mp_bind.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
