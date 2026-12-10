"""Derived values added by the lead in round 26, for build_claims.py: the round-25 B-line B85 (descriptive, CPU), read from the json file
that srrr_ridge.py wrote (cc/round25, 8a7ece2) and checked against its per-plane values before use (the ordering, the retained planes'
shrinkage and the crossover were recomputed from v_k, e_k, d_k and lambda and agree with the stored fields).

- sr_*: the ridge of the real slot fits (S-RRR) at ranks N-1 and N-2, plus and minus, in the sixteen combinations run in the model's own
  prompt format (CL80). lambda / v_1 is the fit's absolute ridge over the fundamental's input variance per dimension; gamma_k =
  v_k / (v_k + lambda) is the shrinkage of a retained plane (shrink_min_kept: its smallest value over the planes the ordering keeps);
  lam_crit_over_v1 the ridge at which another plane would rank below the fundamental; rho_k (rk_fit.rho) the share of plane k's squared
  one-step change on the train codes that lies in the output span of the fit's linear part, and fit_drops the plane with the smallest
  rho_k. Percentages are 100 times the ratio.
"""
from common import read

SR = 'paper/generated/srrr_ridge.json'


def _fits(offset=None):
    return [f for c in read(SR)['cells'].values() for f in c['ranks'].values() if offset is None or f['offset'] == offset]


DERIVED_R26 = {
    'sr_combos': (lambda: len(read(SR)['cells']), [SR]),
    'sr_fits': (lambda: len(_fits()), [SR]),
    'sr_lam_pct_max': (lambda: 100 * max(f['lam_over_v1'] for f in _fits()), [SR]),
    'sr_one_minus_gamma_pct_max': (lambda: 100 * max(1 - f['shrink_min_kept'] for f in _fits()), [SR]),
    'sr_fund_first': (lambda: sum(bool(f['fundamental_first_ridge']) for f in _fits()), [SR]),
    'sr_crit_min': (lambda: min(f['lam_crit_over_v1'] for f in _fits()), [SR]),
    'sr_ntwo_fits': (lambda: len(_fits(-1)), [SR]),
    'sr_ntwo_drop_fund': (lambda: sum(str(f['fit_drops']) == '1' for f in _fits(-1)), [SR]),
    'sr_rho1_lo': (lambda: min(f['rho']['1'] for f in _fits(-1)), [SR]),
    'sr_rho1_hi': (lambda: max(f['rho']['1'] for f in _fits(-1)), [SR]),
    'sr_rho_other_min': (lambda: min(min(v for k, v in f['rho'].items() if k != '1') for f in _fits(-1)), [SR]),
}
