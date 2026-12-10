"""Derived values of round 26 B90 (Claude Code), for build_claims.py: the numerical check of Remark 2 (Appendix C) on the ideal code with
every harmonic and equal amplitudes, nearest-clean-code readout, N = 3..12, 180 lines, every start, plus chains of 20N steps (ties wrong),
read from generated/remark2_check.json (remark2_check.py).

- r2_frozen_none_max / r2_frozen_all_min: the largest N at which no start composes with the fundamental frozen, and the smallest N from
  which every start does (asserted: 0 for every N up to the first, 1 for every N from the second, and the two adjacent);
- r2_cut_none_max: the largest N at which no (line, start) pair composes with the fundamental cut (asserted: none for every N up to it,
  some for every larger N);
- r2_cut_<N> / r2_inside_<N>: per N, the share of (line, start) pairs that compose with the fundamental cut, and the same share among the
  pairs whose start lies within a_1 sin(pi/N) of the line;
- r2_inside_all_min: the smallest N from which every such inside pair composes, at every larger N too;
- r2_outside_none_max: the largest N up to which no pair outside that band composes.
"""
from common import read

R2 = 'paper/generated/remark2_check.json'
WORDS = {3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve'}


def _c():
    c = {int(k): v for k, v in read(R2)['cells'].items()}; assert sorted(c) == list(range(3, 13)); return c


def _frozen(which):
    c = _c(); zero = [n for n in c if c[n]['frozen_share'] == 0]; one = [n for n in c if c[n]['frozen_share'] == 1]
    assert sorted(zero + one) == sorted(c) and max(zero) + 1 == min(one), (zero, one)
    return max(zero) if which == 'none' else min(one)


def _cut_none_max():
    c = _c(); none = [n for n in c if c[n]['cut_pairs'] == 0]; assert none == list(range(3, max(none) + 1)), none; return max(none)


def _inside_all_min():
    c = _c(); n0 = min(n for n in c if all(c[m]['inside_share'] == 1 for m in c if m >= n)); return n0


def _outside_none_max():
    c = _c(); n0 = max(n for n in c if all(c[m]['outside_composing'] == 0 for m in c if m <= n)); return n0


DERIVED_R26B = {
    'r2_frozen_none_max': (lambda: _frozen('none'), [R2]),
    'r2_frozen_all_min': (lambda: _frozen('all'), [R2]),
    'r2_cut_none_max': (_cut_none_max, [R2]),
    'r2_inside_all_min': (_inside_all_min, [R2]),
    'r2_outside_none_max': (_outside_none_max, [R2]),
    'r2_lines': (lambda: read(R2)['settings']['lines'], [R2]),
    'r2_steps_per_n': (lambda: read(R2)['settings']['steps_per_N'], [R2]),
}
for _n in range(3, 13):
    DERIVED_R26B[f'r2_cut_{_n}'] = (lambda n=_n: _c()[n]['cut_share'], [R2])
    DERIVED_R26B[f'r2_inside_{_n}'] = (lambda n=_n: _c()[n]['inside_share'], [R2])
