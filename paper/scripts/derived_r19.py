"""Derived values of round 19 (B56): evidence of the sixth round (experiments/composability_mechanisms_v5/results/predictions.json) that
the paper did not state, for build_claims.py (registered after DERIVED_V14, same form: name -> (function, [source files])).
- v6 M2 (locked; verdict 'neither' because BART R_1 < 0.90): C1 trained on the multi-template pool (C1n) on BART weekday / month / hour
  and T5Gemma month: R_2, D and R_1 per combination (CL64, 'more data').
- v6 M5 (D side locked) and the exploratory alternating chains: the slot-only state-target editor SC3U4 (BART, three multi-template
  domains, seeds 42-44): one-way R_2N and D of its 18 units (M5 cells, family 'state'), alternating R_2N per domain (M/exploratory/SC3U4)
  (CL65)."""
from common import read

P6 = 'experiments/composability_mechanisms_v5/results/predictions.json'
DOMS = ('weekday', 'month', 'hour')


def _m2():
    return {k: v for k, v in read(P6)['M']['M2'].items() if isinstance(v, dict)}


def _m5_sc():
    return [v for k, v in read(P6)['M']['M5']['cells'].items() if v['family'] == 'state' and '/SC3U4_' in k]


def _sc_alt(dom, fn):
    return fn(v for k, v in read(P6)['M']['exploratory']['SC3U4'].items() if k.split('/')[2] == f'{dom}-mt' and k.endswith('/alt'))


DERIVED_R19 = {
    'v6_m2_combos': (lambda: len(_m2()), [P6]),
    'v6_m2_r2_max': (lambda: max(v['R2'] for v in _m2().values()), [P6]),
    'v6_m2_d_min': (lambda: min(v['D'] for v in _m2().values()), [P6]),
    'v6_m2_d_max': (lambda: max(v['D'] for v in _m2().values()), [P6]),
    'v6_m2_r1_bart_min': (lambda: min(v['R1'] for k, v in _m2().items() if k.startswith('bart/')), [P6]),
    'v6_m2_r1_bart_max': (lambda: max(v['R1'] for k, v in _m2().items() if k.startswith('bart/')), [P6]),
    'v6_m5_sc_units': (lambda: len(_m5_sc()), [P6]),
    'v6_m5_sc_oneway_min': (lambda: min(v['R2N'] for v in _m5_sc()), [P6]),
    'v6_m5_sc_d_max': (lambda: max(v['D'] for v in _m5_sc()), [P6]),
    **{f'v6_m5_sc_alt_{d}_{q}': ((lambda d=d, fn=fn: _sc_alt(d, fn)), [P6]) for d in DOMS for q, fn in (('min', min), ('max', max))},
}
