"""v11 CONS domain wm, step 3 (CPU; before the lock; PLAN v11 CONS). Template choice and splits. The candidate templates are tried in the
PLAN's order; a template passes the gate if (1) it passes the token gate (prep_wm.py) and (2-3) at least 95% of the drawn candidate worlds
reconstruct all 84 clean sentences exactly on both backbones (wm_gate.py; a world must pass on both). The first passing template is used.
Splits: the passing worlds, in draw order, give train 160, dev 32 and confirm11 160. Each world gets a start state (joint, uniform; fixed
seed) for the chains. Output: data/wm/template.json, data/wm/worlds.jsonl, data/slot_positions.json (per backbone and view, per world),
results/wm_gate.json."""
import random
from symutil import *
import sym5_semantics as S

SPLITS = (('train', 160), ('dev', 32), ('confirm11', 160))
START_SEED = 2026120512


def main():
    require_slurm(); tok = read(ROOT / 'results/wm_token_gate.json'); cand = rows(ROOT / 'data/wm/candidates.jsonl'); tried = []; chosen = None
    for tid in range(len(S.WM_TEMPLATES)):
        g = {bb: ROOT / f'results/wm_gate_{bb}_t{tid}.json' for bb in ('bart', 't5')}
        if not all(f.exists() for f in g.values()): tried.append(dict(template=tid, status='not run')); break
        g = {bb: read(f) for bb, f in g.items()}
        both = [c['candidate_id'] for c in cand if all(g[bb]['per_world'][c['candidate_id']] == 84 for bb in g)]
        ok = tok['templates'][str(tid)]['pass_'] and len(both) >= 0.95 * len(cand) and len(both) >= sum(n for _, n in SPLITS)
        tried.append(dict(template=tid, text=S.WM_TEMPLATES[tid], token_gate=tok['templates'][str(tid)]['pass_'],
                          pass_bart=g['bart']['n_pass'], pass_t5=g['t5']['n_pass'], pass_both=len(both), n=len(cand), rate_both=len(both) / len(cand), pass_=ok))
        if ok: chosen = (tid, both); break
    res = dict(tried=tried, chosen=None if chosen is None else chosen[0])
    if chosen is None:
        dump(ROOT / 'results/wm_gate.json', res); print('wm: no template passes', json.dumps(tried), flush=True); return
    tid, both = chosen; by = {c['candidate_id']: c for c in cand}; rng = random.Random(START_SEED); ws = []; i = 0
    for sp, n in SPLITS:
        for cid in both[i:i + n]:
            w = dict(by[cid]); w.update(world_id=f'wm_{len(ws):04d}', split=sp, start_state=rng.randrange(84)); ws.append(w)
        i += n
    dump(ROOT / 'data/wm/template.json', dict(template_id=tid, template=S.WM_TEMPLATES[tid])); write(ROOT / 'data/wm/worlds.jsonl', ws)
    pos = tok['templates'][str(tid)]['per_world']
    sl = {bb: {v: {'per_world': {w['world_id']: pos[bb][w['candidate_id']][k] for w in ws}} for v, k in (('wm-w', 'w'), ('wm-m', 'm'))} for bb in ('bart', 't5')}
    dump(ROOT / 'data/slot_positions.json', sl)
    res.update(splits={sp: n for sp, n in SPLITS}, unused_passing=len(both) - i, start_seed=START_SEED)
    dump(ROOT / 'results/wm_gate.json', res); print('wm template', tid, json.dumps(tried[-1]), flush=True)


if __name__ == '__main__':
    main()
