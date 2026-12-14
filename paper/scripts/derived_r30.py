"""Derived values of the nineteenth round (experiments/round30) for build_claims.py (round 30 v2). Values come from the locked verdict files
(p0a_verdicts_<model>.json, p1a_verdicts.json, p0b_verdicts.json, p0b_rescore.json), which r30_audit.py re-computes from the raw texts,
and thresholds from the locked rule text in protocol.json (no bare decimals in the text)."""
import re

from common import read

R30 = 'experiments/round30/results'
PROT = 'experiments/round30/protocol.json'
AUD = 'paper/generated/r30_audit.json'
PV = {m: f'{R30}/p0a_verdicts_{m}.json' for m in ('qwen3_32b', 'gemma')}
P1 = f'{R30}/p1a_verdicts.json'
TRN = f'{R30}/p1a_train.json'
PB = f'{R30}/p0b_verdicts.json'
PR = f'{R30}/p0b_rescore.json'
SEEDS = dict(qwen3_32b=(87, 88, 89), gemma=(84, 85, 86))
M = dict(Q='qwen3_32b', G='gemma')


def v(m): return read(PV[M[m]])


def prim(m, k):
    d = v(m)['primary']['delta']; return {'mean': d['mean'], 'lo': d['ci'][0], 'hi': d['ci'][1]}[k]


def c1copy(m, i): return sorted(v(m)['conds']['both_new']['step1'][f'C1_s{s}']['COPY'] for s in SEEDS[M[m]])[i]


def p1b(m, c, n, k): return v(m)['conds'][c]['p1b'][n][k]


def p1b_hits():
    """C3-U4 seed-conditions (both models, ID and both new) with |E and F| >= 1, and their number."""
    xs = [p1b(m, c, f'C3U4_s{s}', 'E_and_F') >= 1 for m in 'QG' for c in ('ID', 'both_new') for s in SEEDS[M[m]]]; return sum(xs), len(xs)


def eff(u, k, j):
    e = read(P1)['by_checkpoint'][u]['effects']['Mbar'][k]; return {'mean': e['mean'], 'lo': e['ci'][0], 'hi': e['ci'][1]}[j]


def per(u, arm, k, f=max): return f(read(P1)['by_checkpoint'][u]['per_seed'][f'{arm}/s{s}'][k] for s in (90, 91, 92))


def copy_thr():
    r = read(PROT)['tests']['P0A/primary/<model>']['rule']; return float(re.search(r'COPY >= (\d\.\d+)', r)[1])


def ce_ratio():
    c = read(P1)['compute']; return sum(c[f'C3U4/s{s}']['ce_calls'] for s in (90, 91, 92)) / sum(c[f'C3/s{s}']['ce_calls'] for s in (90, 91, 92))


def pb(arm, lim, sc, k): return read(PB)[f'{arm}/{lim}'][sc][k]


DERIVED_R30 = {
    'r30_n': (lambda: v('Q')['conds']['both_new']['n'], [PV['qwen3_32b']]),
    'r30_copy_thr': (copy_thr, [PROT]),
    'r30_audit_mismatches': (lambda: len(read(AUD)['mismatches']), [AUD]),
}
for m in 'QG':
    for k in ('mean', 'lo', 'hi'): DERIVED_R30[f'r30_{m}_delta_{k}'] = ((lambda m=m, k=k: prim(m, k)), [PV[M[m]]])
    DERIVED_R30[f'r30_{m}_srrr_mbar_id'] = ((lambda m=m: p1b(m, 'ID', 'SRRR6', 'Mbar14_unfiltered')), [PV[M[m]]])
    DERIVED_R30[f'r30_{m}_srrr_mbar_bn'] = ((lambda m=m: p1b(m, 'both_new', 'SRRR6', 'Mbar14_unfiltered')), [PV[M[m]]])
    DERIVED_R30[f'r30_{m}_clean_bn'] = ((lambda m=m: p1b(m, 'both_new', 'SRRR6', 'clean_all')), [PV[M[m]]])
    DERIVED_R30[f'r30_{m}_srrr_ef_bn'] = ((lambda m=m: p1b(m, 'both_new', 'SRRR6', 'E_and_F')), [PV[M[m]]])
    DERIVED_R30[f'r30_{m}_srrr_e_bn'] = ((lambda m=m: p1b(m, 'both_new', 'SRRR6', 'E')), [PV[M[m]]])
DERIVED_R30['r30_Q_c1copy_lo'] = (lambda: c1copy('Q', 0), [PV['qwen3_32b']])
DERIVED_R30['r30_Q_c1copy_mid'] = (lambda: c1copy('Q', 1), [PV['qwen3_32b']])
DERIVED_R30['r30_p1b_hits'] = (lambda: p1b_hits()[0], list(PV.values()))
DERIVED_R30['r30_p1b_cells'] = (lambda: p1b_hits()[1], list(PV.values()))
for k in ('state_h1', 'state_h4', 'unroll_l2', 'unroll_ce'):
    for j in ('mean', 'lo', 'hi'): DERIVED_R30[f'r30_p1a_{k}_{j}'] = ((lambda k=k, j=j: eff('1200', k, j)), [P1])
DERIVED_R30['r30_p1a_c3_j_max'] = (lambda: per('1200', 'C3', 'J'), [P1])
DERIVED_R30['r30_p1a_c3_m1_min'] = (lambda: per('1200', 'C3', 'M1', min), [P1])
DERIVED_R30['r30_p1a_ce_ratio'] = (ce_ratio, [P1])

# P0-B (descriptive): the PREV question on the round-29 confirmation worlds, Qwen3 32B, replayed at 16 and 64 new tokens
ARMS_B = ('srrr6', 'clean', 'true_text')
DERIVED_R30.update({
    'r30_pb_true_old_ubar': (lambda: pb('true_text', '16', 'old', 'Ubar'), [PB]),
    'r30_pb_lim': (lambda: max(int(k.split('/')[1]) for k in read(PB) if '/' in k), [PB]),
    'r30_pb_unique_min': (lambda: min(pb(a, '64', s, 'Ubar') for a in ARMS_B for s in ('unique', 'last', 'constrained')), [PB]),
    'r30_pb_at_limit_max': (lambda: max(read(PB)[f'{a}/64']['length']['at_limit'] for a in ARMS_B), [PB]),
    'r30_pb_err64': (lambda: sum(read(PB)[f'{a}/64']['errors_old']['n'] for a in ARMS_B), [PB]),
    'r30_pb_fmt64': (lambda: sum(read(PB)[f'{a}/64']['errors_old']['cls']['format'] for a in ARMS_B), [PB]),
    'r30_pb_repro_bad': (lambda: sum(read(PB)[f'{a}/16']['reproduction']['records'] - read(PB)[f'{a}/16']['reproduction']['identical'] for a in ('srrr6', 'clean')), [PB]),
})
DERIVED_R30['r30_audit_tol'] = (lambda: read(AUD)['tolerance'], [AUD])
DERIVED_R30['r30_p1a_state_level'] = (lambda: 100 * read(P1)['by_checkpoint']['1200']['effects']['Mbar']['state_h1']['level'], [P1])
