"""Derived values of the round-22 B-line, for build_claims.py: B70, the measured amplitude spectrum of the harmonic planes and the
calibrated simulation run with the 1/k, flat and measured spectra (CL77); and B73, the seeds of the state-supervised slot editor in the
seven locked decoder-only combinations of Table 3 (CL74).

Written by the lead in round 23 and checked against cc/round22 (585652f: generated/amp_profile.json, generated/theory_sim.json) before
use. The 1/k panel is the one of B63 (CL75, unchanged by B70); this module reads only the flat and measured panels and the spectra.
A simulated r* is the smallest rank whose two one-way R_2N (means over the 5 simulation seeds) are both >= 0.90 (None if no rank); the
real r* is the one recorded beside it (plus chain). Per-seed values are the plus path's R_2N of each simulation seed.
"""
from common import read

AP = 'paper/generated/amp_profile.json'
TS = 'paper/generated/theory_sim.json'
P9 = 'experiments/composability_mechanisms_v8/results/predictions.json'
P15 = 'experiments/composability_mechanisms_v14/results/predictions.json'
P16 = 'experiments/composability_mechanisms_v15/results/predictions.json'
PANEL = {'1/k': 'calibrated', 'flat': 'calibrated_flat', 'measured': 'calibrated_measured'}


def _panel(spec):
    return read(TS)[PANEL[spec]]


def _count(spec, f):
    return sum(1 for v in _panel(spec).values() if f(v))


def _match(v):
    return v['sim']['r_star'] == v['real']['r_star']


def _below(v):
    return v['sim']['r_star'] is not None and v['sim']['r_star'] < v['real']['r_star']


def _alphas():
    return [c['alpha'] for c in read(AP)['cells'].values()]


def _seeds(v, at):
    return v['sim']['per_seed'][at]['plus']


def _do_c3():
    """B73 (Table 3): one-way plus R_2N of every seed of the state-supervised slot editor C3-U4 in the seven locked decoder-only
    combinations run in their models' own prompt formats (the records of derived_v16._all_do_records)."""
    from derived_v16 import _all_do_records
    return [v['R2N'] for d, rec in _all_do_records() for k, v in rec['cells'].items() if k.startswith('C3U4_s')]


DERIVED_R22 = {
    # B70 (CL77)
    'b70_cells': (lambda: len(_panel('measured')), [TS]),
    'b70_amp_cells': (lambda: len(read(AP)['cells']), [AP]),
    'b70_alpha_lo': (lambda: min(_alphas()), [AP]),
    'b70_alpha_hi': (lambda: max(_alphas()), [AP]),
    'b70_match_measured': (lambda: _count('measured', _match), [TS]),
    'b70_match_flat': (lambda: _count('flat', _match), [TS]),
    'b70_below_flat': (lambda: _count('flat', _below), [TS]),
    'b70_none_measured': (lambda: _count('measured', lambda v: v['sim']['r_star'] is None), [TS]),
    'b70_meas_n1_all_seeds': (lambda: _count('measured', lambda v: all(x >= 0.90 for x in _seeds(v, 'N-1'))), [TS]),
    'b70_meas_n2_any_seed': (lambda: _count('measured', lambda v: any(x >= 0.90 for x in _seeds(v, 'N-2'))), [TS]),
    'b70_meas_n2_seed_max': (lambda: max(max(_seeds(v, 'N-2')) for v in _panel('measured').values()), [TS]),
    'b70_meas_n2_max': (lambda: max(v['sim']['at_N_minus_2']['plus'] for v in _panel('measured').values()), [TS]),
    'b70_real_n2_max': (lambda: max(v['real']['at_N_minus_2']['plus'] for v in _panel('measured').values()), [TS]),
    'b70_invk_n2_all_seeds': (lambda: _count('1/k', lambda v: all(x >= 0.90 for x in _seeds(v, 'N-2'))), [TS]),

    # B73 (CL74, Table 3): the state-supervised slot editor in the decoder-only combinations; round 24: the paper's own criterion
    # 'composes' (one-way R_2N >= 0.90), which gives the same 13 as the 0.95 first used (no seed lies in between)
    'do_all_c3_compose': (lambda: sum(v >= 0.90 for v in _do_c3()), [P9, P15, P16]),
    'do_all_c3_n': (lambda: len(_do_c3()), [P9, P15, P16]),
}
