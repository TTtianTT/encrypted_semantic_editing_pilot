"""Round 8 (lead): derivations for the eleventh round (v11, experiments/composability_mechanisms_v10), read from its locked results only.
Imported by build_claims.py (DERIVED.update(DERIVED_V11)). Each entry: name -> (function, [files it reads])."""
from common import *

E11 = 'experiments/composability_mechanisms_v10/results'
P11 = f'{E11}/predictions.json'
DR11 = {bb: f'{E11}/dr_{bb}.json' for bb in ('bart', 't5')}
DXB11 = {bb: f'{E11}/dx_b_{bb}.json' for bb in ('bart', 't5')}
RES11 = {bb: f'{E11}/tfb_resid_{bb}_confirm.json' for bb in ('bart', 't5')}
CONFIRM7 = 'experiments/composability_mechanisms_v6/data/weekday/worlds.jsonl'
BB = ('bart', 't5')


# ---------- PC: label-only state target (CL39) ----------
def _pc_seeds(branches=('PC1', 'PCU4'), beta=None):
    for k, c in read(P11)['PC']['cells'].items():
        bb, dom, br, b = k.split('/')
        if br in branches and (beta is None or b == f'b{beta}'):
            yield from c['seeds'].values()


def _pc_curve(step, fn):
    """R_k (k = step) along the one-way plus and minus paths of every PC-U4 editor."""
    return fn(s['paths'][p]['R_curve'][step - 1] for s in _pc_seeds(('PCU4',)) for p in ('plus', 'minus'))


def _pc_unit_implied():
    """1 if the PC unit decision, classed 'no expectation' by analyze11, contradicts the expectation implied by the PC-U4 aggregates."""
    cls = {c['test']: c for c in read(P11)['classification']}
    u = cls['PC unit decision']
    implied_can = all(cls[f'PC-U4 beta {b}: >= 2 of 3 combinations H-label-state']['expected'] == '>= 2 of 3' for b in (1, 10))
    return int(u['cls'] == 'no expectation' and implied_can and u['verdict'] == 'cannot')


PB10 = 'experiments/composability_mechanisms_v9/results/pb_analysis.json'
PB_POPS = (('main/bart', 'state'), ('main/t5', 'state'), ('nat/bart', 'all'), ('nat/t5', 'all'), ('g9b/t5_9b', 'all'))
_pb_main = lambda p, g: read(PB10)[p][g]['main']['precision_success']


# ---------- CONS (CL40) ----------
def _cons(fams, key, fn, bbs=BB, idx=None):
    return fn(s[key][idx] if idx is not None else s[key] for bb in bbs for f in fams
              for s in read(P11)['CONS'][bb]['families'][f]['seeds'].values())


def _cons_reader(bb, fam, attr, fn):
    """Frozen downstream reader after the last (24th) step of the alternating chain, per seed."""
    return fn(s['reader'][-1][attr] for s in read(P11)['CONS'][bb]['families'][fam]['seeds'].values())


# ---------- FA (CL41) ----------
def _fa(fn, combos=None, kind='FAas', at='N-1', verdict=None):
    out = []
    for c, e in read(P11)['FA']['combos'].items():
        if (combos and c not in combos) or (verdict and e['verdict'] != verdict): continue
        ranks = [e['r']] if at == 'N-1' else e['ranks']
        out += [e['R2N'][f'{kind}{r}'][p] for r in ranks for p in ('plus', 'minus')]
    return fn(out)


def _fa_ord(prefixes, fn):
    return fn(v[p] for k, v in read(P11)['FA']['ORD_t5_descriptive'].items() if k.startswith(prefixes) for p in ('plus', 'minus'))


# ---------- TF-beta (CL42) ----------
def _tfb_judged(field, fn):
    """Admitted seeds at the betas that entered the locked verdict (at least two admitted seeds)."""
    out = []
    for e in read(P11)['TFB'].values():
        for b, bd in e['betas'].items():
            if float(b) in [float(x) for x in e['judged_betas']]:
                out += [s[field] for s in bd['seeds'].values() if s['admitted']]
    return fn(out)


def _tfb_unadmitted_r1_max():
    return max(s['R1'] for e in read(P11)['TFB'].values() for bd in e['betas'].values() for s in bd['seeds'].values() if not s['admitted'])


def _tfb_resid(fn):
    """Relative closure (inverse) residual, cell median on the confirmation worlds, cells with at least two admitted seeds."""
    return fn(c['rel_median'] for bb in BB for c in read(RES11[bb])['cells'].values() if c['admitted'] >= 2)


# ---------- DS (CL43) ----------
def _ds(): return read(P11)['DS']['chains']


def _ds_violation():
    (k, g, b), = [(k, e['R_last'], _ds()[k.replace('/greedy/', '/beam4/')]['R_last']) for k, e in _ds().items()
                  if '/greedy/' in k and not k.split('/')[2].startswith('C1') and e['R_last'] >= .90 and _ds()[k.replace('/greedy/', '/beam4/')]['R_last'] < .90]
    return g, b


def _confirm7_worlds():
    return sum(1 for l in (REPO / CONFIRM7).read_text().split('\n') if '"confirm7"' in l)


def _ds_minus_ok(combo):
    """Five further C3-U4 seeds (ninth round, seeds 45-49), one-way minus path, greedy decoding: seeds with R_2N >= 0.90."""
    return sum(1 for k, e in _ds().items() if k.startswith(combo + '/C3U4v9_') and k.endswith('/greedy/minus') and e['R_last'] >= .90)


def _ds_curve_first_fail(fn):
    """Five further C3-U4 seeds (C3U4v9_s45-49), month, greedy, one-way minus: first step whose trajectory success falls below 0.90,
    over the seeds that fail within 2N steps (ds_<bb>.json, per-step R on confirm7)."""
    out = []
    for bb in BB:
        for k, e in read(f'{E11}/ds_{bb}.json')['month'].items():
            if k.startswith('C3U4v9_') and k.endswith('/greedy/minus'):
                first = next((i + 1 for i, r in enumerate(e['R']) if r < .90), None)
                if first is not None: out.append(first)
    return fn(out)


def _ds_minus_class(lo, hi):
    """Five further C3-U4 seeds, greedy, one-way minus R_2N: seeds that do not compose (< 0.90), with lo < R_2N <= hi."""
    return sum(1 for k, e in _ds().items() if '/C3U4v9_' in k and k.endswith('/greedy/minus') and e['R_last'] < .90 and lo < e['R_last'] <= hi)


def _ds_sample(bb, dom, ed):
    """R_2N of one editor's sampled chains (temperature 0.7) on both one-way paths, and the clean-encoding recovery rate under the same
    sampling on the editor's own confirmation split (ds_<bb>.json)."""
    d = read(f'{E11}/ds_{bb}.json')[dom]
    paths = [d[f'{ed}/sample07/{p}'] for p in ('plus', 'minus')]
    clean = d[f"clean/sample07/{paths[0]['split']}"]
    return [e['R'][-1] for e in paths], clean['rate'], len(paths[0]['R'])


# ---------- round 9 (lead): the original C3-U4 seeds on the minus path (CL4) ----------
V5C = 'experiments/composability_mechanisms_v4/results/chains.csv'
V5_C3U4 = {'bart': 'C3U4v4_s', 't5': 'C3U4n_s'}          # the seeds behind Table 1's C3-U4 row (st.py: C3U4v4 on BART, C3U4n on T5Gemma)


def _v5_c3_minus(bb):
    """Fifth round, month, original C3-U4 seeds: one-way minus R_2N (t = 24) per seed, from the round's chain table."""
    import csv
    with open(REPO / V5C) as f:
        return [float(r['R_t']) for r in csv.DictReader(f) if r['backbone'] == bb and r['domain'] == 'month'
                and r['method'].startswith(V5_C3U4[bb]) and r['path'] == 'minus_from_start' and int(r['t']) == 24]


# ---------- DX (CL44) ----------
def _dx(readout, field): return read(P11)['DX'][readout][field]


def _dx_count(readout, which):
    e = read(P11)['DX'][readout]
    return int(round(e[f'{which}_flagged'] * e[f'n_{which}']))


def _dx_ratio(ce, fn):
    """Median ratio per cell of the readout-free D_re: decoder-trained cells (ce) or the other cells flagged at the locked threshold."""
    return fn(c['ratio_median'] for bb in BB for c in read(DXB11[bb])['cells'].values()
              if c['ce'] == ce and (ce or c['D_re'] >= .5))


# ---------- WL (CL45) ----------
def _wl(fams, fn):
    return fn(v['median']['slot_in_plane'] for bb in BB for f, v in read(P11)['WL'][f'wl_{bb}_confirm'].items() if f.startswith(fams))


# ---------- DR (CL46) ----------
def _dr(bb, field, fn, admitted_only=False):
    return fn(s[field] for s in read(DR11[bb])['seeds'].values() if s['admitted'] or not admitted_only)


DERIVED_V11 = {
    # CL38 (v11 expectations, the round's own classification under its rule 8)
    'v11_tests': (lambda: sum(read(P11)['class_counts'].values()), [P11]),
    'v11_as_expected': (lambda: read(P11)['class_counts']['as expected'], [P11]),
    # Round 9 (lead): the PC unit decision is counted against expectation, because the expectation for PC-U4 at beta 1 and 10
    # (at least 2 of 3 combinations H-label-state) implied the unit decision 'can'; analyze11 had classed it 'no expectation'.
    'v11_against': (lambda: read(P11)['class_counts']['against expectation'] + _pc_unit_implied(), [P11]),
    'v11_none': (lambda: read(P11)['class_counts']['no expectation'] - _pc_unit_implied(), [P11]),
    'v11_pc_cells': (lambda: sum(1 for k in read(P11)['PC']['cells'] if '/PConly/' not in k), [P11]),
    'v11_pc_flagged': (lambda: sum(1 for k, c in read(P11)['PC']['cells'].items() if '/PConly/' not in k
                                   and sum(s['D'] for s in c['seeds'].values()) / len(c['seeds']) >= .5), [P11]),
    'r9_readout_prec_lo': (lambda: min(_pb_main(p, g) for p, g in PB_POPS), [PB10]),
    'r9_readout_prec_hi': (lambda: max(_pb_main(p, g) for p, g in PB_POPS), [PB10]),
    'v11_against_mixed': (lambda: sum(1 for c in read(P11)['classification'] if c['cls'] == 'against expectation' and c['verdict'] == 'mixed'), [P11]),
    'v11_dr_against': (lambda: sum(1 for bb in BB if read(DR11[bb])['verdict'] != 'H-dr-state'), list(DR11.values())),
    # CL39 PC
    'v11_pc_editors': (lambda: sum(len(c['seeds']) for c in read(P11)['PC']['cells'].values()), [P11]),
    'v11_pc_r2n_max': (lambda: max(s[f] for s in _pc_seeds(('PC1', 'PCU4', 'PConly')) for f in ('R2N_plus', 'R2N_minus', 'R2N_alt')), [P11]),
    'v11_pc_peval_min': (lambda: min(s['peval_step1_target'] for s in _pc_seeds()), [P11]),
    'v11_pc_r1_min': (lambda: min(s['R1'] for s in _pc_seeds()), [P11]),
    'v11_pcu4_r4_min': (lambda: _pc_curve(4, min), [P11]),
    'v11_pcu4_r7_max': (lambda: _pc_curve(7, max), [P11]),
    'v11_pc_d10_max': (lambda: max(s['D'] for s in _pc_seeds(('PC1', 'PCU4'), 10.0)), [P11]),
    'v11_pconly_r1_min': (lambda: min(s['R1'] for s in _pc_seeds(('PConly',))), [P11]),
    'v11_pconly_r1_max': (lambda: max(s['R1'] for s in _pc_seeds(('PConly',))), [P11]),
    # CL40 CONS
    'v11_cons_state_min': (lambda: _cons(('RRR16', 'SRRR', 'C3U4'), 'R_het', min, idx=23), [P11]),
    'v11_cons_c1_r3_max': (lambda: _cons(('C1',), 'R_het', max, idx=2), [P11]),
    'v11_cons_c1_r2_bart_lo': (lambda: _cons(('C1',), 'R_het', min, ('bart',), idx=1), [P11]),
    'v11_cons_c1_r2_bart_hi': (lambda: _cons(('C1',), 'R_het', max, ('bart',), idx=1), [P11]),
    'v11_cons_c1_r2_t5_lo': (lambda: _cons(('C1',), 'R_het', min, ('t5',), idx=1), [P11]),
    'v11_cons_c1_r2_t5_hi': (lambda: _cons(('C1',), 'R_het', max, ('t5',), idx=1), [P11]),
    'v11_cons_worlds': (lambda: _cons(('C1',), 'n', min), [P11]),
    'v11_cons_reader_rrr_min': (lambda: min(_cons_reader(bb, 'RRR16', a, min) for bb in BB for a in ('weekday', 'month')), [P11]),
    'v11_cons_reader_c3_bart_wd_lo': (lambda: _cons_reader('bart', 'C3U4', 'weekday', min), [P11]),
    'v11_cons_reader_c3_bart_wd_hi': (lambda: _cons_reader('bart', 'C3U4', 'weekday', max), [P11]),
    'v11_cons_reader_other_wd_min': (lambda: min(_cons_reader(bb, f, 'weekday', min) for bb in BB for f in ('SRRR', 'C3U4')), [P11]),
    'v11_cons_reader_other_mo_min': (lambda: min(_cons_reader(bb, f, 'month', min) for bb in BB for f in ('SRRR', 'C3U4')), [P11]),
    'r9_v5_c3_minus_bart_lo': (lambda: min(_v5_c3_minus('bart')), [V5C]),
    'r9_v5_c3_minus_bart_hi': (lambda: max(_v5_c3_minus('bart')), [V5C]),
    'r9_v5_c3_minus_bart_below': (lambda: sum(1 for v in _v5_c3_minus('bart') if v < .90), [V5C]),
    'r9_v5_c3_minus_bart_seeds': (lambda: len(_v5_c3_minus('bart')), [V5C]),
    'r9_v5_c3_minus_t5_min': (lambda: min(_v5_c3_minus('t5')), [V5C]),
    # CL41 FA
    'v11_fa_combos': (lambda: len(read(P11)['FA']['combos']), [P11]),
    'v11_fa_hfit': (lambda: read(P11)['FA']['counts']['H-fit'], [P11]),
    'v11_fa_as_max_hfit': (lambda: _fa(max, verdict='H-fit'), [P11]),
    'v11_fa_ss_min': (lambda: _fa(min, kind='FAss'), [P11]),
    'v11_fa_w_min': (lambda: _fa(min, kind='FAw', at='all'), [P11]),
    'v11_fa_t5_month_as_plus': (lambda: read(P11)['FA']['combos']['t5/month']['R2N']['FAas11']['plus'], [P11]),
    'v11_fa_t5_month_as_minus': (lambda: read(P11)['FA']['combos']['t5/month']['R2N']['FAas11']['minus'], [P11]),
    'v11_fa_sa_hour_max': (lambda: _fa(max, ('bart/hour', 't5/hour'), 'FAsa'), [P11]),
    'v11_fa_sa_t5_lo': (lambda: _fa(min, ('t5/month', 't5/compass8'), 'FAsa'), [P11]),
    'v11_fa_sa_t5_hi': (lambda: _fa(max, ('t5/month', 't5/compass8'), 'FAsa'), [P11]),
    'v11_fa_ord_slot_min': (lambda: _fa_ord(('RKslot',), min), [P11]),
    'v11_fa_ord_full_max': (lambda: _fa_ord(('RKfull', 'FAas'), max), [P11]),
    # CL42 TF-beta
    'v11_tfb_tradeoff': (lambda: sum(1 for e in read(P11)['TFB'].values() if e['verdict'] == 'H-tradeoff'), [P11]),
    'v11_tfb_r1_min': (lambda: _tfb_judged('R1', min), [P11]),
    'v11_tfb_r2_max': (lambda: _tfb_judged('R2', max), [P11]),
    'v11_tfb_d_min': (lambda: _tfb_judged('D', min), [P11]),
    'v11_tfb_unadmitted_r1_max': (_tfb_unadmitted_r1_max, [P11]),
    'v11_tfb_resid_lo': (lambda: _tfb_resid(min), list(RES11.values())),
    'v11_tfb_resid_hi': (lambda: _tfb_resid(max), list(RES11.values())),
    # CL43 DS
    'v11_ds_greedy': (lambda: _ds_violation()[0], [P11]),
    'v11_ds_beam': (lambda: _ds_violation()[1], [P11]),
    'v11_ds_worlds': (lambda: int(round((_ds_violation()[0] - _ds_violation()[1]) * _confirm7_worlds())), [P11, CONFIRM7]),
    'v11_ds_n': (_confirm7_worlds, [CONFIRM7]),
    'v11_ds_c1_beam_max': (lambda: max(e['R2'] for k, e in _ds().items() if k.split('/')[2].startswith('C1') and '/beam4/' in k), [P11]),
    'v11_ds_c3_minus_bart_weekday': (lambda: _ds_minus_ok('bart/weekday'), [P11]),
    'v11_ds_c3_minus_bart_month': (lambda: _ds_minus_ok('bart/month'), [P11]),
    'v11_ds_c3_minus_t5_month': (lambda: _ds_minus_ok('t5/month'), [P11]),
    'v11_ds_c3_seeds': (lambda: len({k.split('/')[2] for k in _ds() if k.startswith('t5/month/C3U4v9_')}), [P11]),
    'v11_ds_c3_minus_between': (lambda: _ds_minus_class(.20, .90), [P11]),
    'v11_ds_c3_minus_failed': (lambda: _ds_minus_class(-1, .20), [P11]),
    'v11_ds_sample_rrr_t5_lo': (lambda: min(_ds_sample('t5', 'month', 'RRR16')[0]), [f'{E11}/ds_t5.json']),
    'v11_ds_sample_rrr_t5_hi': (lambda: max(_ds_sample('t5', 'month', 'RRR16')[0]), [f'{E11}/ds_t5.json']),
    'v11_ds_clean_sample_t5': (lambda: _ds_sample('t5', 'month', 'RRR16')[1], [f'{E11}/ds_t5.json']),
    'v11_ds_clean_sample_t5_chain': (lambda: _ds_sample('t5', 'month', 'RRR16')[1] ** _ds_sample('t5', 'month', 'RRR16')[2], [f'{E11}/ds_t5.json']),
    'v11_ds_c3_minus_fail_lo': (lambda: _ds_curve_first_fail(min), [f'{E11}/ds_{bb}.json' for bb in BB]),
    'v11_ds_c3_minus_fail_hi': (lambda: _ds_curve_first_fail(max), [f'{E11}/ds_{bb}.json' for bb in BB]),
    # CL44 DX
    'v11_dx_ce': (lambda: _dx('D_probe', 'n_ce'), [P11]),
    'v11_dx_other': (lambda: _dx('D_probe', 'n_other'), [P11]),
    'v11_dx_probe_other': (lambda: _dx_count('D_probe', 'other'), [P11]),
    'v11_dx_equal_other': (lambda: _dx_count('D_equal', 'other'), [P11]),
    'v11_dx_re_other': (lambda: _dx_count('D_re', 'other'), [P11]),
    'v11_dx_ce_flagged_min': (lambda: min(_dx_count(r, 'ce') for r in ('D_probe', 'D_equal', 'D_re')), [P11]),
    'v11_dx_probe_equal_other_max': (lambda: max(_dx_count(r, 'other') for r in ('D_probe', 'D_equal')), [P11]),
    'v11_dx_probe_auroc': (lambda: min(_dx(r, 'auroc') for r in ('D_probe', 'D_equal')), [P11]),
    'v11_dx_re_auroc': (lambda: _dx('D_re', 'auroc'), [P11]),
    'v11_dx_re_ratio_other_lo': (lambda: _dx_ratio(False, min), list(DXB11.values())),
    'v11_dx_re_ratio_other_hi': (lambda: _dx_ratio(False, max), list(DXB11.values())),
    'v11_dx_re_ratio_ce_lo': (lambda: _dx_ratio(True, min), list(DXB11.values())),
    'v11_dx_re_ratio_ce_hi': (lambda: _dx_ratio(True, max), list(DXB11.values())),
    # CL45 WL
    'v11_wl_state_lo': (lambda: _wl(('RRR16', 'C3U4'), min), [P11]),
    'v11_wl_state_hi': (lambda: _wl(('RRR16', 'C3U4'), max), [P11]),
    'v11_wl_instr_max': (lambda: _wl(('C1', 'CVbest'), max), [P11]),
    'v11_wl_pc_max': (lambda: _wl(('PC',), max), [P11]),
    'v11_wl_tf_max': (lambda: _wl(('TF',), max), [P11]),
    # CL46 DR
    'v11_dr_seeds': (lambda: len(read(DR11['t5'])['seeds']), [DR11['t5']]),
    'v11_dr_bart_admitted': (lambda: _dr('bart', 'admitted', sum), [DR11['bart']]),
    'v11_dr_bart_updates': (lambda: _dr('bart', 'updates', max), [DR11['bart']]),
    'v11_dr_bart_r2_plus_max': (lambda: _dr('bart', 'R2_plus', max), [DR11['bart']]),
    'v11_dr_bart_dev_r1_max': (lambda: max(sd['dev']['R_plus'][0]['rate'] for sd in read(DR11['bart'])['seeds'].values()), [DR11['bart']]),
    'v11_dr_t5_admitted': (lambda: _dr('t5', 'admitted', sum), [DR11['t5']]),
    'v11_dr_t5_plus_min': (lambda: _dr('t5', 'R2N_plus', min, True), [DR11['t5']]),
    'v11_dr_t5_minus_ok': (lambda: sum(1 for s in read(DR11['t5'])['seeds'].values() if s['admitted'] and s['R2N_minus'] >= .90), [DR11['t5']]),
    'v11_dr_t5_minus_lo': (lambda: _dr('t5', 'R2N_minus', min, True), [DR11['t5']]),
    'v11_dr_t5_minus_hi': (lambda: _dr('t5', 'R2N_minus', max, True), [DR11['t5']]),
    'v11_dr_yne_bart': (lambda: read(DR11['bart'])['y_ne_gold_mean'], [DR11['bart']]),
    'v11_dr_yne_t5': (lambda: read(DR11['t5'])['y_ne_gold_mean'], [DR11['t5']]),
}
