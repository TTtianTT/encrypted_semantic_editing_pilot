"""Derived values added by the lead in round 28, for build_claims.py: the seventeenth round's locked tests E1 (use transfer, Gemma 2 2B)
and E2 (C1-P and C1-R on the encoder-decoder backbones), read from the result files of experiments/round27 (cc/round27, 875565e and
f9d5cdc). Every value below was recomputed by the lead from the per-world and per-editor records before use: E1 from e1_run_gemma (the
answers to PREV world by world), E2 from the editor table of e2_verdicts, with the locked classification rules re-applied.

E1 (CL82). COPY: "<S> Repeat the sentence above exactly."; PREV: "<S> Which day of the week | month comes right before the one in the
sentence above? Answer with one word." The edit replaces the slot's residual at layer 10. For a chain of k steps from x0 on the plus path
the edited state is x0 + k; U_k is the share of worlds whose PREV answer is its predecessor x0 + k - 1, 'echo' the share answering x0 + k
(the word COPY would print) and 'source' the share answering x0 - 1 (the predecessor of the unedited state). Trajectory shares count a
world only if every step 1..k is right. At k = 2N the edited state equals the start state, so U_2N alone cannot tell a state from the
source; the trajectory share can.

E2 (CL81). Per editor: R_1, R_2, R_2N on the one-way plus and minus paths and the alternating path, and D, on confirm5 (160 worlds).
"""
from common import read

E1 = 'experiments/round27/results/e1_run_gemma.json.gz'
E1V = 'experiments/round27/results/e1_verdicts_gemma.json'
E2V = 'experiments/round27/results/e2_verdicts.json'
SUB = ['experiments/round27/results/e2_subspaces_bart.json', 'experiments/round27/results/e2_subspaces_t5.json']
NST = {'weekday': 7, 'month': 12}


def _e1(prefix, path='plus'):
    """Per-unit arrays for units whose key starts with prefix (e.g. 'weekday/C1_') on the given path."""
    out = []
    for key, u in read(E1).items():
        dom, unit, p = key.split('/')
        if not (f'{dom}/{unit}'.startswith(prefix) and p == path):
            continue
        n, sgn = NST[dom], (1 if p == 'plus' else -1)
        s0 = u['start']; K = len(u['prev'])
        tgt = [[(a + sgn * (k + 1)) % n for a in s0] for k in range(K)]
        ok = [[(ans is not None and ans == (t - 1) % n) for ans, t in zip(u['prev'][k], tgt[k])] for k in range(K)]
        traj = [all(ok[j][w] for j in range(K)) for w in range(len(s0))]
        cp = [all(u['copy_ok'][j][w] for j in range(K)) for w in range(len(s0))]
        echo1 = sum(a == t for a, t in zip(u['prev'][0], tgt[0])) / len(s0)
        src1 = sum(a == (x - 1) % n for a, x in zip(u['prev'][0], s0)) / len(s0)
        out.append(dict(key=key, U1=sum(ok[0]) / len(s0), Utraj=sum(traj) / len(s0), U2Nm1=sum(ok[K - 2]) / len(s0),
                        U2N=sum(ok[K - 1]) / len(s0), R1=sum(u['copy_ok'][0]) / len(s0), R2N=sum(cp) / len(s0), echo1=echo1, src1=src1))
    return out


def _both(fam):
    return _e1(f'weekday/{fam}') + _e1(f'month/{fam}')


def _ed(fam, bb=None):
    return [e for k, e in read(E2V)['editors'].items() if k.startswith(fam + '_') and (bb is None or k.split('_')[1] == bb)]


def _angles():
    a = []
    for f in SUB:
        for d in read(f)['domains'].values():
            a += d['principal_angles_deg_R_vs_S']
    return a


DERIVED_R28 = {
    # E1, Gemma 2 2B (plus path unless named); S-RRR at N-1 is SRRR6 (weekday) and SRRR11 (month), at N-2 SRRR5 and SRRR10
    'e1_layer': (lambda: read('experiments/round27/results/e1_prep_gemma.json')['domains']['weekday']['layer'],
                 ['experiments/round27/results/e1_prep_gemma.json']),
    'e1_srrr_utraj_min': (lambda: min(u['Utraj'] for p in ('plus', 'minus') for u in _e1('weekday/SRRR6', p) + _e1('month/SRRR11', p)), [E1]),
    'e1_c3_u1_min': (lambda: min(u['U1'] for u in _both('C3U4')), [E1]),
    'e1_c1_r1_min': (lambda: min(u['R1'] for u in _both('C1_')), [E1]),
    'e1_c1_u1_max': (lambda: max(u['U1'] for u in _both('C1_')), [E1]),
    'e1_c1_echo_wd_lo': (lambda: min(u['echo1'] for u in _e1('weekday/C1_')), [E1]),
    'e1_c1_echo_wd_hi': (lambda: max(u['echo1'] for u in _e1('weekday/C1_')), [E1]),
    'e1_c1_echo_mo_lo': (lambda: min(u['echo1'] for u in _e1('month/C1_')), [E1]),
    'e1_c1_echo_mo_hi': (lambda: max(u['echo1'] for u in _e1('month/C1_')), [E1]),
    'e1_c1_src_max': (lambda: max(u['src1'] for u in _both('C1_')), [E1]),
    'e1_ntwo_u1_min': (lambda: min(u['U1'] for u in _e1('weekday/SRRR5') + _e1('month/SRRR10')), [E1]),
    'e1_ntwo_utraj_max': (lambda: max(u['Utraj'] for u in _e1('weekday/SRRR5') + _e1('month/SRRR10')), [E1]),
    'e1_ntwo_u2nm1_max': (lambda: max(u['U2Nm1'] for u in _e1('weekday/SRRR5') + _e1('month/SRRR10')), [E1]),
    'e1_ntwo_u2n_wd': (lambda: read(E1V)['verdicts']['weekday']['U5']['U2N'], [E1V]),
    'e1_ntwo_u2n_mo': (lambda: read(E1V)['verdicts']['month']['U5']['U2N'], [E1V]),
    'e1_c1p_u1_lo': (lambda: min(u['U1'] for u in _both('C1P')), [E1]),
    'e1_c1p_u1_hi': (lambda: max(u['U1'] for u in _both('C1P')), [E1]),
    'e1_c1p_r2n_max': (lambda: max(u['R2N'] for p in ('plus', 'minus') for u in _e1('weekday/C1P', p) + _e1('month/C1P', p)), [E1]),
    # E2, encoder-decoder
    'e2_bart_p_r1_min': (lambda: min(min(e['R1']['plus'], e['R1']['minus']) for e in _ed('C1-P', 'bart')), [E2V]),
    'e2_bart_p_d_max': (lambda: max(e['D'] for e in _ed('C1-P', 'bart')), [E2V]),
    'e2_bart_p_r2_lo': (lambda: min(min(e['R2']['plus'], e['R2']['minus']) for e in _ed('C1-P', 'bart')), [E2V]),
    'e2_bart_p_r2_hi': (lambda: max(max(e['R2']['plus'], e['R2']['minus']) for e in _ed('C1-P', 'bart')), [E2V]),
    'e2_p_r2n_max': (lambda: max(max(e['R2N'].values()) for e in _ed('C1-P')), [E2V]),
    'e2_t5_p_r1both_max': (lambda: max(min(e['R1']['plus'], e['R1']['minus']) for e in _ed('C1-P', 't5')), [E2V]),
    'e2_r_r1_max': (lambda: max(max(e['R1']['plus'], e['R1']['minus']) for e in _ed('C1-R')), [E2V]),
    'e2_r_cells_none': (lambda: sum(v['verdict'] == 'H-P-none' for k, v in read(E2V)['cells'].items() if k.startswith('C1-R/')), [E2V]),
    'e2_angle_min': (lambda: min(_angles()), SUB),
    'e2_angle_max': (lambda: max(_angles()), SUB),
}
