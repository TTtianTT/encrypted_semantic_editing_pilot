"""Derived values added by the lead in round 25, for build_claims.py: the round-24 B-line B80 (two descriptive CPU analyses), read from
the json files that readout_nearest.py and c1_proj.py wrote (cc/round24, 473e2b2) and checked against their per-cell records before use.

- rn_*: the fifth round's locked D test (L3: 66 decoder-trained and 82 state-supervised cells) recomputed with the nearest clean code
  instead of the plane vote model (CL78). The step-1 vectors were recomputed on the CPU from the cached clean encodings and the stored
  editors; the locked vote model applied to them reproduces the step-1 readout the post-lock chains recorded in every world.
- cp_*: the fifteenth round's twelve C1-slot editors with their first write projected onto S, the sixteenth round's SS-P subspace, read in
  latent space by the nearest clean code (CL79). Ranges are over the four backbone-domain cells' medians.
"""
from common import read

RN = 'paper/generated/readout_nearest.json'
CP = 'paper/generated/c1_proj.json'


def _rn_cells():
    c = read(RN)['cells']
    return list(c.values()) if isinstance(c, dict) else c


def _cp_cells():
    return list(read(CP)['summary']['by_cell'].values())


DERIVED_R25 = {
    'rn_cells': (lambda: len(_rn_cells()), [RN]),
    'rn_ce': (lambda: sum(c['family'] == 'CE' for c in _rn_cells()), [RN]),
    'rn_state': (lambda: sum(c['family'] == 'state' for c in _rn_cells()), [RN]),
    'rn_ce_dmin': (lambda: min(c['D_nearest'] for c in _rn_cells() if c['family'] == 'CE'), [RN]),
    'rn_state_dmax': (lambda: max(c['D_nearest'] for c in _rn_cells() if c['family'] == 'state'), [RN]),
    'rn_cells_differ': (lambda: sum((c['side_vote'] != c['side_nearest']) or abs(c['D_nearest'] - c['D_vote']) > 1e-12
                                    for c in _rn_cells()), [RN]),
    'rn_recompute_min': (lambda: min(c['step1_vote_recomputed_agrees'] for c in _rn_cells()), [RN]),
    'cp_editors': (lambda: read(CP)['summary']['editors'], [CP]),
    'cp_source': (lambda: read(CP)['summary']['projected']['source'], [CP]),
    'cp_target': (lambda: read(CP)['summary']['projected']['target'], [CP]),
    'cp_norm_lo': (lambda: min(c['norm_ratio_median'] for c in _cp_cells()), [CP]),
    'cp_norm_hi': (lambda: max(c['norm_ratio_median'] for c in _cp_cells()), [CP]),
    'cp_step_lo': (lambda: min(c['proj_over_step_median'] for c in _cp_cells()), [CP]),
    'cp_step_hi': (lambda: max(c['proj_over_step_median'] for c in _cp_cells()), [CP]),
    'cp_write_lo': (lambda: min(c['write_over_step_median'] for c in _cp_cells()), [CP]),
    'cp_write_hi': (lambda: max(c['write_over_step_median'] for c in _cp_cells()), [CP]),
}
