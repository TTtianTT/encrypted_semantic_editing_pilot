"""Derived values added by the lead in round 27, for build_claims.py: the vote readout of the latent replay (round 21 B66,
generated/latent_replay.json), which Appendix D.10 now states in words (R7d F5). Values were recomputed by the lead from the per-run
records before use.

- lr_vote_*: one-way R_2N of the fitted slot operators replayed in latent space and read by the locked vote readout (Section 5), per
  run the smaller of the plus and minus paths. n1 = rank N-1 (offset 0); below = ranks N-2 and N-3 (offsets -1, -2).
"""
from common import read

LR = 'paper/generated/latent_replay.json'


def _oneway(rr, readout='vote'):
    lat = rr['latent']
    return min(lat['plus'][readout]['R2N'], lat['minus'][readout]['R2N'])


def _runs():
    return read(LR)['cells'].items()


def _at(offsets):
    return [(name, rr['offset'], _oneway(rr)) for name, c in _runs() for rr in c['ranks'].values() if rr['offset'] in offsets]


def _below_max_run():
    return max(_at((-1, -2)), key=lambda t: t[2])


DERIVED_R27 = {
    'lr_vote_n1_runs': (lambda: len(_at((0,))), [LR]),
    'lr_vote_n1_min': (lambda: min(v for _, _, v in _at((0,))), [LR]),
    'lr_vote_n1_g3_lo': (lambda: min(v for n, _, v in _at((0,)) if 'gemma3' in n), [LR]),
    'lr_vote_n1_g3_hi': (lambda: max(v for n, _, v in _at((0,)) if 'gemma3' in n), [LR]),
    'lr_vote_below_max': (lambda: _below_max_run()[2], [LR]),
    'lr_vote_below_other_max': (lambda: max(v for n, o, v in _at((-1, -2)) if (n, o) != _below_max_run()[:2]), [LR]),
}
