"""Derived values of the sixteenth round (composability_mechanisms_v15), for build_claims.py, and of the round-20 B63 output.

Written by the lead in round 21 and checked against the result files of the v16 lock (tag v16-lock, results 41c5240) and of
cc/round20 (4e1e88a) before use. Units: SS-P (the slot-only state editor with its update projected onto the span of the clean codes,
CL73), DO-M (Mistral-Small 24B with its chat format) and DO-Q (Qwen3 32B, non-thinking), together with the decoder-only combinations
of the ninth and fifteenth rounds (CL74); B63 (the slot-code simulation at measured levels, CL75).
"""
from common import read

E16 = 'experiments/composability_mechanisms_v15/results'
P16 = f'{E16}/predictions.json'
GPU16 = f'{E16}/gpu16.json'
P15 = 'experiments/composability_mechanisms_v14/results/predictions.json'
P9 = 'experiments/composability_mechanisms_v8/results/predictions.json'
SS15 = {bb: f'experiments/composability_mechanisms_v14/results/ss_{bb}.json' for bb in ('bart', 't5')}
SSP = {bb: f'{E16}/ssp_{bb}.json' for bb in ('bart', 't5')}
SSP_S = {bb: f'{E16}/ssp_S_{bb}.json' for bb in ('bart', 't5')}
TS = 'paper/generated/theory_sim.json'
DOMS = ('weekday', 'month')
N_OF = {'weekday': 7, 'month': 12}
DO16 = ('DO-M/mistral_small/weekday', 'DO-M/mistral_small/month', 'DO-Q/qwen3_32b/weekday', 'DO-Q/qwen3_32b/month')
SEEDS16 = (71, 72, 73)


def _counts():
    return read(P16)['counts']


def _eds(files, kind, bb, dom=None):
    return [e for e in read(files[bb])['editors'].values()
            if e['kind'] == kind and e.get('admitted') and (dom is None or e['domain'] == dom)]


def _ssp(bb, dom=None):
    return _eds(SSP, 'SS-P', bb, dom)


def _pooled_alt(eds):
    ok = sum(round(e['chains']['alt']['R2N'] * e['chains']['alt']['worlds']) for e in eds)
    return ok / sum(e['chains']['alt']['worlds'] for e in eds)


def _ssp_alt(bb, fn):
    return fn(_pooled_alt(_ssp(bb, d)) for d in DOMS)


def _t5_alt_pairs():
    """(v15 SS, v16 SS-P) alternating R_2N for the same T5Gemma seed and domain"""
    old = {(e['domain'], e['seed']): e['chains']['alt']['R2N'] for e in _eds(SS15, 'SS', 't5')}
    return [(old[(e['domain'], e['seed'])], e['chains']['alt']['R2N']) for e in _ssp('t5') if (e['domain'], e['seed']) in old]


def _ssp_r4n_alt(bb, fn):
    return fn(e['chains']['alt']['R4N'] for e in _ssp(bb))


def _do(test):
    return read(P16)['tests'][test]


def _cell(test, editor):
    return _do(test)['cells'][editor]['R2N']


def _rank(test, offset):
    return _cell(test, f'SRRR{N_OF[test.split("/")[-1]] - 1 + offset}/plus')


def _c3_seeds(tests):
    return [_cell(t, f'C3U4_s{s}/plus') for t in tests for s in SEEDS16]


def _all_do_verdicts():
    """every locked decoder-only combination run with the model's own prompt format: the ninth round's Gemma 2 2B weekday, the
    fifteenth round's Gemma 3 12B (both domains) and the sixteenth round's Mistral-Small 24B and Qwen3 32B (both domains)"""
    p9, p15 = read(P9), read(P15)
    out = [bool(p9['DO']['gemma']['weekday']['replicates'])]
    out += [p15['tests'][f'DO/gemma3_12b/{d}']['verdict'] == 'replicates' for d in DOMS]
    out += [_do(t)['verdict'] == 'replicates' for t in DO16]
    return out


def _all_do_records():
    """(domain, record) of the seven locked decoder-only combinations in their models' own prompt formats"""
    p9, p15 = read(P9), read(P15)
    out = [('weekday', p9['DO']['gemma']['weekday'])]
    out += [(d, p15['tests'][f'DO/gemma3_12b/{d}']) for d in DOMS]
    out += [(t.split('/')[-1], _do(t)) for t in DO16]
    return out


def _all_rank(offset, fn):
    return fn(rec['cells'][f'SRRR{N_OF[d] - 1 + offset}/plus']['R2N'] for d, rec in _all_do_records())


def _all_c1_r2n_max():
    return max(v['R2N'] for d, rec in _all_do_records() for k, v in rec['cells'].items() if k.startswith('C1_s'))


LR = 'paper/generated/latent_replay.json'


def _lr_cells():
    return read(LR)['cells']


def _lr_dec(v):
    d = v.get('decoded') or {}
    return (d.get('plus') or {}).get('R2N')


def _lr_at(offset):
    """(cell, nearest, vote, decoded) plus R_2N at rank N-1+offset, ranks with a decoded value only"""
    out = []
    for name, c in _lr_cells().items():
        for v in c['ranks'].values():
            if v['offset'] == offset and _lr_dec(v) is not None:
                lat = v['latent']['plus']
                out.append((name, lat['nearest']['R2N'], lat['vote']['R2N'], _lr_dec(v)))
    return out


def _cal():
    return read(TS)['calibrated']


def _cal_count(pred):
    return sum(pred(v) for v in _cal().values())


def _sim_n1(v):
    return min(v['sim']['at_N_minus_1'][p] for p in ('plus', 'minus'))


DERIVED_V16 = {
    # locked verdict counts (gate aside)
    'v16_tests': (lambda: sum(_counts()[k] for k in ('as_expected', 'against', 'none', 'not_evaluable')), [P16]),
    'v16_as_expected': (lambda: _counts()['as_expected'], [P16]),
    'v16_against': (lambda: _counts()['against'], [P16]),
    'v16_none': (lambda: _counts()['none'], [P16]),
    'v16_mixed': (lambda: _counts()['mixed'], [P16]),
    'v16_gpu_total': (lambda: read(GPU16)['total'], [GPU16]),

    # SS-P (CL73)
    'v16_ssp_oneway_min': (lambda: min(min(e['chains']['plus']['R2N'], e['chains']['minus']['R2N'])
                                        for bb in ('bart', 't5') for e in _ssp(bb)), list(SSP.values())),
    'v16_ssp_alt_bart_lo': (lambda: _ssp_alt('bart', min), [SSP['bart']]),
    'v16_ssp_alt_bart_hi': (lambda: _ssp_alt('bart', max), [SSP['bart']]),
    'v16_ssp_alt_t5_lo': (lambda: _ssp_alt('t5', min), [SSP['t5']]),
    'v16_ssp_alt_t5_hi': (lambda: _ssp_alt('t5', max), [SSP['t5']]),
    'v16_ssp_t5_pairs': (lambda: len(_t5_alt_pairs()), [SSP['t5'], SS15['t5']]),
    'v16_ssp_t5_raised': (lambda: sum(new > old for old, new in _t5_alt_pairs()), [SSP['t5'], SS15['t5']]),
    'v16_ssp_off_max': (lambda: max(e['wl']['slot_off_plane'] for bb in ('bart', 't5') for e in _ssp(bb)), list(SSP.values())),
    'v16_ssp_t5_r4n_alt_lo': (lambda: _ssp_r4n_alt('t5', min), [SSP['t5']]),
    'v16_ssp_t5_r4n_alt_hi': (lambda: _ssp_r4n_alt('t5', max), [SSP['t5']]),
    'v16_ssp_s_share_min': (lambda: min(read(SSP_S[bb])['domains'][d]['share_world_centred'] for bb in ('bart', 't5') for d in DOMS),
                            list(SSP_S.values())),

    # DO-M and DO-Q (CL74)
    'v16_do_locked': (lambda: len(DO16), [P16]),
    'v16_do_replicates': (lambda: sum(_do(t)['verdict'] == 'replicates' for t in DO16), [P16]),
    'v16_do_srrr_n1_min': (lambda: min(_rank(t, 0) for t in DO16), [P16]),
    'v16_do_srrr_n2_max': (lambda: max(_rank(t, -1) for t in DO16), [P16]),
    'v16_do_c1_r2n_max': (lambda: max(_cell(t, f'C1_s{s}/plus') for t in DO16 for s in SEEDS16), [P16]),
    'v16_do_c1_d_min': (lambda: min(_do(t)['DO4']['D'] for t in DO16), [P16]),
    'v16_do_agree_lo': (lambda: min(_do(t)['DO6']['agreement'] for t in DO16), [P16]),
    'v16_do_agree_hi': (lambda: max(_do(t)['DO6']['agreement'] for t in DO16), [P16]),
    'v16_do_naive_lo': (lambda: min(_do(t)['DO6']['naive'] for t in DO16), [P16]),
    'v16_do_naive_hi': (lambda: max(_do(t)['DO6']['naive'] for t in DO16), [P16]),
    'v16_do_m_month_f1plus': (lambda: _cell('DO-M/mistral_small/month', 'F_{1}/plus'), [P16]),
    'v15_do_m_month_f1plus': (lambda: read(P15)['tests']['DO/mistral_small/month']['cells']['F_{1}/plus']['R2N'], [P15]),
    'v16_do_m_weekday_f1alt': (lambda: _cell('DO-M/mistral_small/weekday', 'F_{1}/alt'), [P16]),
    'v16_do_c3_compose': (lambda: sum(v >= 0.95 for v in _c3_seeds(DO16)), [P16]),
    'v16_do_c3_n': (lambda: len(_c3_seeds(DO16)), [P16]),
    'do_all_locked': (lambda: len(_all_do_verdicts()), [P9, P15, P16]),
    'do_all_replicates': (lambda: sum(_all_do_verdicts()), [P9, P15, P16]),
    'do_all_n1_min': (lambda: _all_rank(0, min), [P9, P15, P16]),
    'do_all_n2_max': (lambda: _all_rank(-1, max), [P9, P15, P16]),
    'do_all_c1_r2n_max': (lambda: _all_c1_r2n_max(), [P9, P15, P16]),
    'do_all_c1_d_min': (lambda: min(rec['DO4']['D'] for d, rec in _all_do_records()), [P9, P15, P16]),
    'do_all_agree_lo': (lambda: min(rec['DO6']['agreement'] for d, rec in _all_do_records()), [P9, P15, P16]),
    'do_all_agree_hi': (lambda: max(rec['DO6']['agreement'] for d, rec in _all_do_records()), [P9, P15, P16]),
    'do_all_naive_lo': (lambda: min(rec['DO6']['naive'] for d, rec in _all_do_records()), [P9, P15, P16]),
    'do_all_naive_hi': (lambda: max(rec['DO6']['naive'] for d, rec in _all_do_records()), [P9, P15, P16]),

    # B66 (CL76)
    'b66_cells': (lambda: len(_lr_cells()), [LR]),
    'b66_n2_latent_max': (lambda: max(max(n, v) for _, n, v, d in _lr_at(-1)), [LR]),
    'b66_n2_decoded_max': (lambda: max(d for _, n, v, d in _lr_at(-1)), [LR]),
    'b66_n2_latent_ok_decoded_fail': (lambda: sum((n >= 0.90 or v >= 0.90) and d <= 0.50 for _, n, v, d in _lr_at(-1)), [LR]),
    'b66_n1_agree': (lambda: sum(min(n, v) >= 0.90 and d >= 0.90 for _, n, v, d in _lr_at(0)), [LR]),
    'b66_g3_n1_latent_lo': (lambda: min(min(n, v) for c, n, v, d in _lr_at(0) if 'gemma3' in c), [LR]),
    'b66_g3_n1_latent_hi': (lambda: max(max(n, v) for c, n, v, d in _lr_at(0) if 'gemma3' in c), [LR]),

    # B63 (CL75)
    'b63_cells': (lambda: len(_cal()), [TS]),
    'b63_match': (lambda: _cal_count(lambda v: v['sim']['r_star'] == v['real']['r_star']), [TS]),
    'b63_below': (lambda: _cal_count(lambda v: v['sim']['r_star'] is not None and v['sim']['r_star'] < v['real']['r_star']), [TS]),
    'b63_fail_n1': (lambda: _cal_count(lambda v: _sim_n1(v) < 0.90), [TS]),
    'b63_ins_offset_max_other': (lambda: max(v['levels']['d'] for k, v in _cal().items() if not k.startswith('gemma3')), [TS]),
    'b63_ins_offset_gemma3_lo': (lambda: min(v['levels']['d'] for k, v in _cal().items() if k.startswith('gemma3')), [TS]),
    'b63_ins_offset_gemma3_hi': (lambda: max(v['levels']['d'] for k, v in _cal().items() if k.startswith('gemma3')), [TS]),
}
