"""Derived values added by the lead in round 24, for build_claims.py: counts that the R7 review (paper/REVIEW_R7.md) asked the text to
state, all computed from records that already exist (no new run).

- b66_combos: distinct model--domain combinations among the latent-replay cells. Mistral-Small weekday and month were run twice (the
  fifteenth round without the model's control tokens, the sixteenth with its own chat format); they count once each.
- pa_demoted: ledger entries removed or demoted before or at their lock, over all rounds (outcome 'demoted' in predictions_all.json).
- do_*: the seven locked decoder-only combinations in their models' own prompt formats (derived_v16._all_do_records). A condition
  'removed' is one that the dev latent pre-check took out before the lock because it predicted that the condition would fail; the
  ledger records its decoded value and whether it would have held ('meets'). The fifteenth-round Mistral-Small runs (no control tokens)
  are not among the seven and are excluded.
- do_c1_d_lo / do_c1_d_hi: the decoder-trained slot editor's seed-median D (DO4) over the seven, printed with ordinary rounding to match
  Table 3 (the existing CLseventyfourAllCOneDMin is a bound and rounds down).
- b70_fund_*: under the measured spectrum of amp_profile.json (B70), the cells where the fundamental changes least per dimension
  (the plane a rank-(N-2) least-squares fit cuts, Proposition 2) and where it has the largest amplitude; the same count under 1/k.
- do_dec_cos_max: the largest principal cosine between measured harmonic planes over the decoder-only combinations of code_stats.json
  (the encoder-decoder maximum is CL56).
"""
from common import read

LR = 'paper/generated/latent_replay.json'
AP = 'paper/generated/amp_profile.json'
PA = 'paper/generated/predictions_all.json'
CS = 'paper/generated/code_stats.json'
P9 = 'experiments/composability_mechanisms_v8/results/predictions.json'
P15 = 'experiments/composability_mechanisms_v14/results/predictions.json'
P16 = 'experiments/composability_mechanisms_v15/results/predictions.json'

# (round, test) of the seven locked combinations, as the ledger names them
OWN = [('v9', 'DO/gemma/weekday'), ('v15', 'DO/gemma3_12b/weekday'), ('v15', 'DO/gemma3_12b/month'),
       ('v16', 'DO-M/mistral_small/weekday'), ('v16', 'DO-M/mistral_small/month'),
       ('v16', 'DO-Q/qwen3_32b/weekday'), ('v16', 'DO-Q/qwen3_32b/month')]
TESTS = ('DO1a', 'DO1b', 'DO2', 'DO3', 'DO4', 'DO5', 'DO6')


def _combo(cell):
    """'v16/mistral_small/weekday' -> 'mistral_small/weekday'; encoder-decoder cells have no round prefix"""
    parts = cell.split('/')
    return '/'.join(parts[-2:])


def _removed():
    """removed conditions of the seven combinations: list of ((round, test), condition, meets)"""
    own = set(OWN)
    out = []
    for e in read(PA):
        r = e.get('removed')
        if r and (e['round'], r['test']) in own:
            out.append(((e['round'], r['test']), f"{r['sub']} {r['condition']}", bool(r['meets'])))
    return out


def _records():
    from derived_v16 import _all_do_records
    recs = _all_do_records()
    assert len(recs) == len(OWN)
    return recs


def _locked_ok():
    """per combination (in OWN order): True if no locked, non-exploratory test failed"""
    out = []
    for d, rec in _records():
        failed = [t for t in TESTS if t in rec and not rec[t].get('exploratory') and rec[t].get('holds') is False]
        out.append(not failed)
    return out


def _allcond_hold():
    bad = {k for k, _, meets in _removed() if not meets}
    return sum(ok and key not in bad for ok, key in zip(_locked_ok(), OWN))


def _c3(rnd_test):
    recs = dict(zip(OWN, (rec for d, rec in _records())))
    return [v['R2N'] for k, v in recs[rnd_test]['cells'].items() if k.startswith('C3U4_s')]


def _e_least(spec):
    """per amp_profile cell: the plane k with the smallest one-step change per dimension, e_k = 2 a_k^2 sin^2(pi k / N) for a plane
    and 4 a_k^2 for the Nyquist line (Proposition 2), under the measured spectrum ('a') or 1/k ('inv_k'), both normalised alike"""
    import math
    out = []
    for c in read(AP)['cells'].values():
        N = c['N']
        e = {k: (4 * a * a if (N % 2 == 0 and k == N // 2) else 2 * a * a * math.sin(math.pi * k / N) ** 2) for k, a in zip(c['k'], c[spec])}
        out.append(min(e, key=e.get))
    return out


def _amp_largest():
    return [c['k'][max(range(len(c['a'])), key=lambda i: c['a'][i])] for c in read(AP)['cells'].values()]


DERIVED_R24 = {
    'b66_combos': (lambda: len({_combo(c) for c in read(LR)['cells']}), [LR]),
    'pa_demoted': (lambda: sum(e['outcome'] == 'demoted' for e in read(PA)), [PA]),
    'do_locked_allheld': (lambda: sum(_locked_ok()), [P9, P15, P16]),
    'do_removed_n': (lambda: len(_removed()), [PA]),
    'do_removed_fail': (lambda: sum(not meets for _, _, meets in _removed()), [PA]),
    'do_allcond_hold': (lambda: _allcond_hold(), [PA, P9, P15, P16]),
    'do_g3_wd_c3': (lambda: sum(v >= 0.90 for v in _c3(('v15', 'DO/gemma3_12b/weekday'))), [P15]),
    'do_g3_mo_c3': (lambda: sum(v >= 0.90 for v in _c3(('v15', 'DO/gemma3_12b/month'))), [P15]),
    'do_c3_seeds_per': (lambda: len(_c3(('v15', 'DO/gemma3_12b/weekday'))), [P15]),
    'do_c1_d_lo': (lambda: min(rec['DO4']['D'] for d, rec in _records()), [P9, P15, P16]),
    'do_c1_d_hi': (lambda: max(rec['DO4']['D'] for d, rec in _records()), [P9, P15, P16]),
    'b70_fund_least_meas': (lambda: sum(k == 1 for k in _e_least('a')), [AP]),
    'b70_fund_least_invk': (lambda: sum(k == 1 for k in _e_least('inv_k')), [AP]),
    'b70_fund_largest': (lambda: sum(k == 1 for k in _amp_largest()), [AP]),
    'do_dec_cos_max': (lambda: max(v['a']['max_principal_cos'] for v in read(CS)['cells'].values() if v['kind'] == 'decoder-only'), [CS]),
}
