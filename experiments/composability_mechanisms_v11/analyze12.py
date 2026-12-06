"""v12 analysis (CPU; after the runs; PLAN v12 sections 2 and 5). Reads the run outputs and writes results/predictions.json: every locked
test's verdict, raw values, the lead's expectation and the three-way class (as expected / against expectation / no expectation), plus the
completed MP inventory (decoded minus R_2N of the 15 completion cells).
- G12-0 (gate): results/g12_0_<bb>.json.
- WS (10 tests: 5 objectives x 2 backbones): results/ws_<bb>.json verdicts; per-objective summary over the backbones: 'stays' if both
  H-ws-stay, 'leaves' if both H-ws-leave, else 'inconsistent'. Expectation: WS-TFcyc and WS-TFinv H-ws-stay; others none.
- MP (1 test): the locked population (results/mp_population.json), predictions from results/mp_screen.json (encoder-decoder cells) and
  results/mp_gemma_screen.json (Gemma; decoded minus from results/mp_gemma_decode.json; enters iff its plus R_2N >= 0.90, which holds by
  the population file). Expectation: H-screen-miss. Descriptive: every cell with a readout.
- DXP (3 tests: probe, equal, re): the 18 locked cells of results/dxp_bart.json and results/dxp_t5.json. Expectations: probe and equal
  H-dxp-miss; re H-dxp-flag.
- CONS2 (if run; 2 backbones x 4 families x 3 directions, a decoding and a reading test each): results/cons2_<bb>.json. Expectations:
  RRR-16 H-cons2-state / H-read-ok; S-RRR H-cons2-state, reading H-read-ok on BART and H-read-drift on T5Gemma; C3-U4 H-cons2-state in pp
  (mm, pm none), reading H-read-drift on BART (T5Gemma none); C1 H-cons2-fail (reading none). Partly based on v11 results (stated)."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
R = lambda f: json.load(open(ROOT / 'results' / f))
E = lambda f: (ROOT / 'results' / f).exists()


def cls(verdict, expected):
    if expected is None: return 'no expectation'
    return 'as expected' if verdict == expected else 'against expectation'


def screen_verdict(pred, obs):
    nc = [k for k in obs if obs[k] < .90]; co = [k for k in obs if obs[k] >= .90]
    if len(nc) < 4: return dict(verdict='not evaluable', non_composing=len(nc), composing=len(co))
    caught = sum(pred[k] < .90 for k in nc) / len(nc); kept = sum(pred[k] >= .90 for k in co) / len(co) if co else None
    v = 'H-screen-catch' if caught >= .80 and kept is not None and kept >= .80 else 'H-screen-miss' if 1 - caught >= .5 else 'mixed'
    return dict(verdict=v, non_composing=len(nc), composing=len(co), noncomposing_predicted_below=sum(pred[k] < .90 for k in nc),
                noncomposing_predicted_above=sum(pred[k] >= .90 for k in nc), composing_predicted_above=sum(pred[k] >= .90 for k in co))


def dxp_verdict(D):
    k = sum(1 for v in D.values() if v is not None and v >= .5); n = sum(1 for v in D.values() if v is not None)
    return dict(flagged=k, evaluable=n, verdict='H-dxp-flag' if k >= 16 else 'H-dxp-miss' if k <= 9 else 'mixed')


CONS2_EXP = {('RRR16', 'decode'): lambda bb, dr: 'H-cons2-state', ('RRR16', 'read'): lambda bb, dr: 'H-read-ok',
             ('SRRR', 'decode'): lambda bb, dr: 'H-cons2-state', ('SRRR', 'read'): lambda bb, dr: 'H-read-ok' if bb == 'bart' else 'H-read-drift',
             ('C3U4', 'decode'): lambda bb, dr: 'H-cons2-state' if dr == 'pp' else None, ('C3U4', 'read'): lambda bb, dr: 'H-read-drift' if bb == 'bart' else None,
             ('C1', 'decode'): lambda bb, dr: 'H-cons2-fail', ('C1', 'read'): lambda bb, dr: None}


def main():
    assert os.environ.get('SLURM_JOB_ID'), 'run via srun'
    out = dict(tests={}, gate={}); T = out['tests']
    for bb in ('bart', 't5'):
        if E(f'g12_0_{bb}.json'): out['gate'][bb] = R(f'g12_0_{bb}.json')
    ws = {bb: R(f'ws_{bb}.json') for bb in ('bart', 't5') if E(f'ws_{bb}.json')}
    for bb, w in ws.items():
        for obj, v in w['verdicts'].items():
            exp = 'H-ws-stay' if obj in ('WS-TFcyc', 'WS-TFinv') else None
            T[f'WS/{obj}/{bb}'] = dict(verdict=v['verdict'], detail=v, expected=exp, cls=cls(v['verdict'], exp),
                                       seeds={k: {p: c['chains'][p]['R2N'] for p in ('plus', 'minus', 'alt')} for k, c in w['editors'].items() if c['objective'] == obj and c['alpha'] == 1.0})
    if len(ws) == 2:
        out['ws_summary'] = {obj: ('stays' if all(ws[b]['verdicts'][obj]['verdict'] == 'H-ws-stay' for b in ws) else
                                   'leaves' if all(ws[b]['verdicts'][obj]['verdict'] == 'H-ws-leave' for b in ws) else 'inconsistent') for obj in ws['bart']['verdicts']}
    if E('mp_screen.json') and E('mp_gemma_screen.json') and E('mp_gemma_decode.json'):
        pop = R('mp_population.json'); sc = R('mp_screen.json')['cells']; gs = R('mp_gemma_screen.json')['cells']; gd = R('mp_gemma_decode.json')['cells']
        pred, obs, dpred, dobs = {}, {}, {}, {}
        for c in pop['descriptive_population']:
            k = c['editor_id']
            if c['backbone'] == 'gemma':
                name = f"C3U4_s{c['seed']}"; p, o = gs[name]['R2N_minus_predicted'], gd[name]['minus_R2N']
            else: p, o = sc[k]['R2N_minus_predicted'], sc[k]['R2N_minus_decoded']
            dpred[k], dobs[k] = p, o
        for c in pop['locked_population']: pred[c['editor_id']], obs[c['editor_id']] = dpred[c['editor_id']], dobs[c['editor_id']]
        v = screen_verdict(pred, obs); T['MP/screen'] = dict(verdict=v['verdict'], detail=v, expected='H-screen-miss', cls=cls(v['verdict'], 'H-screen-miss'),
                                                              cells={k: dict(predicted=pred[k], decoded=obs[k]) for k in pred})
        out['mp_descriptive'] = dict(screen_verdict(dpred, dobs), cells={k: dict(predicted=dpred[k], decoded=dobs[k]) for k in dpred})
    if E('dxp_bart.json') and E('dxp_t5.json'):
        L = {f'{bb}:{k}': c for bb in ('bart', 't5') for k, c in R(f'dxp_{bb}.json')['cells'].items() if c['locked']}; assert len(L) == 18, len(L)
        for x, exp in (('probe', 'H-dxp-miss'), ('equal', 'H-dxp-miss'), ('re', 'H-dxp-flag')):
            v = dxp_verdict({k: (c[f'D_{x}'] if x != 're' or c['re_evaluable'] else None) for k, c in L.items()})
            T[f'DXP/{x}'] = dict(verdict=v['verdict'], detail=v, expected=exp, cls=cls(v['verdict'], exp), cells={k: c[f'D_{x}'] for k, c in L.items()})
    for bb in ('bart', 't5'):
        if not E(f'cons2_{bb}.json'): continue
        for key, f in R(f'cons2_{bb}.json')['families'].items():
            fam, dr = key.split('/')
            for kind in ('decode', 'read'):
                exp = CONS2_EXP[fam, kind](bb, dr); T[f'CONS2/{bb}/{fam}/{dr}/{kind}'] = dict(verdict=f[kind], expected=exp, cls=cls(f[kind], exp), seeds=f['seeds'])
    out['counts'] = {c: sum(1 for t in T.values() if t['cls'] == c) for c in ('as expected', 'against expectation', 'no expectation')}
    out['n_tests'] = len(T)
    (ROOT / 'results/predictions.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out['counts']), {k: (t['verdict'], t['cls']) for k, t in T.items()}, flush=True)


if __name__ == '__main__':
    main()
