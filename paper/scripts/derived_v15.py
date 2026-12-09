"""Derived values of the fifteenth round (composability_mechanisms_v14), for build_claims.py, and of the round-19 B-line outputs.

Each entry maps a derived name to (function, [source files]). Written by the lead in round 20 and checked against the result files of
the v15 lock (tag v15-lock, results d8e432f) and of cc/round19 (e7961df) before use. Units: SL (where the decoder objective writes,
CL66), SS (the state target at the slot only, CL67), DO (decoder-only replication, CL68), the descriptive C1 controls (CL69); B57
(minus-path diagnostics, CL70), B58 (simulation of the slot-code theory, CL71), B55 (seed-level intervals, CL72).
Locked verdicts and their classes come from results/predictions.json (report15.py); a mixed verdict counts against an expectation
where the plan named one (no v15 verdict was mixed).
"""
from common import read

E15 = 'experiments/composability_mechanisms_v14/results'
P15 = f'{E15}/predictions.json'
GPU15 = f'{E15}/gpu15.json'
BB = ('bart', 't5')
DOMS = ('weekday', 'month')
SL = {bb: f'{E15}/sl_{bb}.json' for bb in BB}
SS = {bb: f'{E15}/ss_{bb}.json' for bb in BB}
CTRL = {bb: f'{E15}/ctrl_{bb}.json' for bb in BB}
MD = 'paper/generated/minus_diag.json'
TS = 'paper/generated/theory_sim.json'
SC = 'paper/generated/seed_ci.json'
DO_LOCKED = ('DO/mistral_small/weekday', 'DO/mistral_small/month', 'DO/gemma3_12b/weekday', 'DO/gemma3_12b/month')
N_OF = {'weekday': 7, 'month': 12}


def _tests():
    return read(P15)['tests']


def _counts():
    return read(P15)['counts']


def _eds(files, kind, bb=None, dom=None):
    out = []
    for b in (BB if bb is None else (bb,)):
        for e in read(files[b])['editors'].values():
            if e['kind'] == kind and e.get('admitted') and (dom is None or e['domain'] == dom):
                out.append(e)
    return out


def _r(e, path, key):
    return e['chains'][path][key]


def _oneway(e, key='R2N'):
    return [_r(e, p, key) for p in ('plus', 'minus')]


# --- SL ------------------------------------------------------------------------------------------------------------------------
def _sl(kind, fn, val):
    return fn(v for e in _eds(SL, kind) for v in val(e))


# --- SS ------------------------------------------------------------------------------------------------------------------------
def _ss_alt_pooled(bb, fn):
    """alternating R_2N pooled over the admitted seeds of each domain, from chain counts (successes / chains)"""
    vals = []
    for d in DOMS:
        eds = _eds(SS, 'SS', bb, d)
        ok = sum(round(_r(e, 'alt', 'R2N') * _r(e, 'alt', 'worlds')) for e in eds)
        vals.append(ok / sum(_r(e, 'alt', 'worlds') for e in eds))
    return fn(vals)


def _ss_share(bb, key, fn):
    return fn(e['wl'][key] for e in _eds(SS, 'SS', bb))


# --- DO ------------------------------------------------------------------------------------------------------------------------
def _do(test):
    return _tests()[test]


def _do_cell(test, editor):
    return _do(test)['cells'][editor]['R2N']


def _do_rank(test, offset):
    dom = test.split('/')[-1]
    return _do_cell(test, f'SRRR{N_OF[dom] - 1 + offset}/plus')


def _do_c3(tests):
    return [_do(t)['cells'][f'C3U4_s{s}/plus']['R2N'] for t in tests for s in (68, 69, 70)]


def _do_replicates(tests):
    return sum(_do(t)['verdict'] == 'replicates' for t in tests)


# --- B57, B58, B55 --------------------------------------------------------------------------------------------------------------
def _md_corr(q, key):
    return next(c[key] for c in read(MD)['correlations'] if c['quantity'] == q)


def _ts_level(n, level, rank, path):
    return read(TS)['results'][f'N={n}']['levels'][level]['R2N'][str(rank)][path]


def _ts_rstar(n, level):
    """smallest tested rank whose one-way R_2N are both >= 0.90 (means over the simulation seeds); None if none"""
    res = read(TS)['results'][f'N={n}']
    ok = [r for r in res['ranks'] if min(res['levels'][level]['R2N'][str(r)][p] for p in ('plus', 'minus')) >= 0.90]
    return min(ok) if ok else None


def _sc_row(source, editor, bb, dom, path_sub):
    rows = [r for r in read(SC)['rows'] if r['source'] == source and r['editor'] == editor and r['backbone'] == bb
            and r['domain'] == dom and path_sub in r['path']]
    assert len(rows) == 1, (source, editor, bb, dom, path_sub, len(rows))
    return rows[0]


def _sc_nonboundary():
    return sum(not r['every_seed_boundary'] for r in read(SC)['rows'])


def _sc_ratios():
    """width of the seed-level interval over that of the world-level one, rows whose seeds are not all at 0 or 1"""
    out = []
    for r in read(SC)['rows']:
        if r['every_seed_boundary']:
            continue
        ww, sw = r['world_ci'][1] - r['world_ci'][0], r['seed_ci'][1] - r['seed_ci'][0]
        out.append(sw / ww if ww > 0 else float('inf'))
    return out


DERIVED_V15 = {
    # locked verdict counts (gate aside)
    'v15_tests': (lambda: sum(_counts()[k] for k in ('as_expected', 'against', 'none', 'not_evaluable')), [P15]),
    'v15_as_expected': (lambda: _counts()['as_expected'], [P15]),
    'v15_against': (lambda: _counts()['against'], [P15]),
    'v15_none': (lambda: _counts()['none'], [P15]),
    'v15_mixed': (lambda: _counts()['mixed'], [P15]),
    'v15_gpu_total': (lambda: read(GPU15)['total'], [GPU15]),

    # SL (CL66)
    'v15_sl_slot_r2_max': (lambda: _sl('C1-slot', max, lambda e: _oneway(e, 'R2')), list(SL.values())),
    'v15_sl_slot_d_min': (lambda: _sl('C1-slot', min, lambda e: [e['chains']['D']]), list(SL.values())),
    'v15_sl_slot_off_min': (lambda: _sl('C1-slot', min, lambda e: [e['wl']['slot_off_plane']]), list(SL.values())),
    'v15_sl_slot_dist_lo': (lambda: _sl('C1-slot', min, lambda e: [e['dist_c_next_chords']['median']]), list(SL.values())),
    'v15_sl_slot_dist_hi': (lambda: _sl('C1-slot', max, lambda e: [e['dist_c_next_chords']['median']]), list(SL.values())),
    'v15_sl_ctx_r1_min': (lambda: _sl('C1-ctx', min, lambda e: _oneway(e, 'R1')), list(SL.values())),
    'v15_sl_ctx_r2_max': (lambda: _sl('C1-ctx', max, lambda e: _oneway(e, 'R2')), list(SL.values())),
    'v15_sl_r2n_max': (lambda: max(_sl(k, max, lambda e: _oneway(e) + [_r(e, 'alt', 'R2N')]) for k in ('C1-slot', 'C1-ctx', 'C1-all')),
                       list(SL.values())),
    'v15_sl_all_ctx_lo': (lambda: _sl('C1-all', min, lambda e: [e['wl']['context']]), list(SL.values())),
    'v15_sl_all_ctx_hi': (lambda: _sl('C1-all', max, lambda e: [e['wl']['context']]), list(SL.values())),

    # descriptive C1 controls (CL69)
    'v15_ctrl_r2_max': (lambda: max(max(_oneway(e, 'R2')) for k in ('C1-all-norm', 'C1-all-noise') for e in _eds(CTRL, k)),
                        list(CTRL.values())),
    'v15_ctrl_r2n_max': (lambda: max(max(_oneway(e)) for k in ('C1-all-norm', 'C1-all-noise') for e in _eds(CTRL, k)),
                         list(CTRL.values())),
    'v15_ctrl_d_min': (lambda: min(e['chains']['D'] for k in ('C1-all-norm', 'C1-all-noise') for e in _eds(CTRL, k)),
                       list(CTRL.values())),
    'v15_ctrl_norm_dist_lo': (lambda: min(e['dist_c_next_chords']['median'] for e in _eds(CTRL, 'C1-all-norm')), list(CTRL.values())),
    'v15_ctrl_norm_dist_hi': (lambda: max(e['dist_c_next_chords']['median'] for e in _eds(CTRL, 'C1-all-norm')), list(CTRL.values())),

    # SS (CL67)
    'v15_ss_oneway_min': (lambda: min(min(_oneway(e)) for e in _eds(SS, 'SS')), list(SS.values())),
    'v15_ss_d_max': (lambda: max(e['chains']['D'] for e in _eds(SS, 'SS')), list(SS.values())),
    'v15_ss_alt_bart_lo': (lambda: _ss_alt_pooled('bart', min), [SS['bart']]),
    'v15_ss_alt_bart_hi': (lambda: _ss_alt_pooled('bart', max), [SS['bart']]),
    'v15_ss_alt_t5_lo': (lambda: _ss_alt_pooled('t5', min), [SS['t5']]),
    'v15_ss_alt_t5_hi': (lambda: _ss_alt_pooled('t5', max), [SS['t5']]),
    'v15_ss_off_bart_max': (lambda: _ss_share('bart', 'slot_off_plane', max), [SS['bart']]),
    'v15_ss_off_t5_lo': (lambda: _ss_share('t5', 'slot_off_plane', min), [SS['t5']]),
    'v15_ss_off_t5_hi': (lambda: _ss_share('t5', 'slot_off_plane', max), [SS['t5']]),

    # DO (CL68): the four locked combinations of the fifteenth round
    'v15_do_locked': (lambda: len(DO_LOCKED), [P15]),
    'v15_do_replicates': (lambda: _do_replicates(DO_LOCKED), [P15]),
    'v15_do_srrr_n1_min': (lambda: min(_do_rank(t, 0) for t in DO_LOCKED), [P15]),
    'v15_do_srrr_n2_max': (lambda: max(_do_rank(t, -1) for t in DO_LOCKED), [P15]),
    'v15_do_c1_r2n_max': (lambda: max(_do_cell(t, f'C1_s{s}/plus') for t in DO_LOCKED for s in (68, 69, 70)), [P15]),
    'v15_do_c1_d_min': (lambda: min(_do(t)['DO4']['D'] for t in DO_LOCKED), [P15]),
    'v15_do_agree_lo': (lambda: min(_do(t)['DO6']['agreement'] for t in DO_LOCKED), [P15]),
    'v15_do_agree_hi': (lambda: max(_do(t)['DO6']['agreement'] for t in DO_LOCKED), [P15]),
    'v15_do_naive_lo': (lambda: min(_do(t)['DO6']['naive'] for t in DO_LOCKED), [P15]),
    'v15_do_naive_hi': (lambda: max(_do(t)['DO6']['naive'] for t in DO_LOCKED), [P15]),
    'v15_do_g3_s1': (lambda: _do('DO/gemma3_12b/month')['DO3']['s']['1'], [P15]),
    'v15_do_g3_s6': (lambda: _do('DO/gemma3_12b/month')['DO3']['s']['6'], [P15]),
    'v15_do_g3_c3_compose': (lambda: sum(v >= 0.95 for v in _do_c3(('DO/gemma3_12b/weekday', 'DO/gemma3_12b/month'))), [P15]),
    'v15_do_g3_c3_n': (lambda: len(_do_c3(('DO/gemma3_12b/weekday', 'DO/gemma3_12b/month'))), [P15]),
    'v15_do_mistral_c3_compose': (lambda: sum(v >= 0.95 for v in _do_c3(DO_LOCKED[:2])), [P15]),
    'v15_do_mistral_c3_seed_min': (lambda: min(_do_c3(DO_LOCKED[:2])), [P15]),
    'v15_do_g2_month_replicates': (lambda: int(read(P15)['descriptive']['DO/gemma/month']['verdict'] == 'replicates'), [P15]),

    # B57 (CL70)
    'b57_n': (lambda: read(MD)['n_editors'], [MD]),
    'b57_latent_auc': (lambda: _md_corr('latent R_2N', 'auc_minus'), [MD]),
    'b57_gain_rho': (lambda: _md_corr('max |log gain|', 'rho_minus'), [MD]),
    'b57_angle_rho': (lambda: _md_corr('max |angle|', 'rho_minus'), [MD]),

    # B58 (CL71)
    'b58_rstar_cos45_n7': (lambda: _ts_rstar(7, 'a=0.45'), [TS]),
    'b58_rstar_cos45_n12': (lambda: _ts_rstar(12, 'a=0.45'), [TS]),
    'b58_offset_in_oneway_max': (lambda: max(_ts_level(n, 'd=0.3', n - 1, p) for n in (7, 12) for p in ('plus', 'minus')), [TS]),
    'b58_offset_in_alt_min': (lambda: min(_ts_level(n, 'd=0.3', n - 1, 'alt') for n in (7, 12)), [TS]),

    # B55 (CL72)
    'b55_rows': (lambda: len(read(SC)['rows']), [SC]),
    'b55_nonboundary': (lambda: _sc_nonboundary(), [SC]),
    'b55_wider_twice': (lambda: sum(x >= 2 for x in _sc_ratios()), [SC]),
    'b55_median_ratio': (lambda: sorted(_sc_ratios())[len(_sc_ratios()) // 2] if len(_sc_ratios()) % 2 else
                         sum(sorted(_sc_ratios())[len(_sc_ratios()) // 2 - 1:len(_sc_ratios()) // 2 + 1]) / 2, [SC]),
    'b55_ex_pooled': (lambda: _sc_row('Table 1', 'C3-U4', 'bart', 'month', 'minus')['pooled'], [SC]),
    'b55_ex_world_lo': (lambda: _sc_row('Table 1', 'C3-U4', 'bart', 'month', 'minus')['world_ci'][0], [SC]),
    'b55_ex_world_hi': (lambda: _sc_row('Table 1', 'C3-U4', 'bart', 'month', 'minus')['world_ci'][1], [SC]),
    'b55_ex_seed_lo': (lambda: _sc_row('Table 1', 'C3-U4', 'bart', 'month', 'minus')['seed_ci'][0], [SC]),
    'b55_ex_seed_hi': (lambda: _sc_row('Table 1', 'C3-U4', 'bart', 'month', 'minus')['seed_ci'][1], [SC]),
}
