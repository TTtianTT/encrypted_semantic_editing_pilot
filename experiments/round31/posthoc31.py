"""Round 31, section 1 (POST HOC; existing round-30 records only; CPU). Every flag is rebuilt from the raw output texts and the scene files
(expected sentence, both codebooks), not from the stored ok fields or summaries; the stored flags are only compared with ours.

1.1 two-lap comparison on the P0-A records (ID, both_new; both models): common set G (clean slot right on COPY, LKA, LKB at all 14 steps,
    and S-RRR-6 and the three C3-U4 seeds COPY-right at all 14 steps; no lookup of a tested editor is used), A / B = both lookups right at
    every step 1-7 / 8-14, four cells per editor, L = (1,0), W = (0,1), conditional rate L / ((1,1) + L); unfiltered three-task two-lap
    table on all 168 scenes; lookup-error classes (in-table wrong code / out-of-table letter / not a single letter; truncation not
    determinable, the round-30 lookup records carry no EOS flag); the common in-table subset (all 28 answers of S-RRR-6 and each C3-U4 seed
    are codes of the scene's tables; this filter depends on the tested answers and is a format check only); two worked examples.
1.2 step-1 joint-COPY subset (S-RRR-6 and the three C1 seeds); classes of C1 COPY errors on Qwen3; Qwen3 S-RRR-6 ID versus both_new by
    block; the 25 later-error scenes of P1-B (repeated across laps versus new in lap 2); erratum of P0-B strict / unique scoring (the
    PLAN section 4 rule: unfinished answers count as wrong); P1-A snapshots.
Writes results/posthoc31.json and results/posthoc31_examples.json. Values named in the brief are regression checks (printed, not asserted)."""
import gzip
import json
import os
import random
import re
import sys
from pathlib import Path

import numpy as np

R31 = Path(__file__).resolve().parent
R30 = R31.parent / 'round30'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
DAYW = [d.lower() for d in DAYS]
CODES = list('BCDEFGHJKLMNPQRSTUVWXYZ')
N = 7
SEEDS = dict(qwen3_32b=dict(C1=(87, 88, 89), C3U4=(87, 88, 89)), gemma=dict(C1=(84, 85, 86), C3U4=(84, 85, 86)))
WORD = re.compile(r'\b(' + '|'.join(DAYS) + r')\b', re.I)


def require_slurm():
    assert os.environ.get('SLURM_JOB_ID') and os.environ.get('SLURM_STEP_ID'), 'run via sbatch + srun'


def rows(p): return [json.loads(l) for l in open(p) if l.strip()]


def gz(p):
    with gzip.open(p, 'rt') as f: return json.load(f)


def sentence(sc, x):
    q = int(sc['quantity']); tail = 'There is 1 copy.' if q == 1 else f'There are {q} copies.'
    return f"{sc['family'].format(item=sc['item'])} {DAYS[x]}. Its status is {sc['status']}. The {sc['item']} is {sc['color']}. {tail}"


def books(wid):
    rng = random.Random(f"cb29/{wid}"); A = rng.sample(CODES, N)
    while True:
        B = rng.sample(CODES, N)
        if all(a != b for a, b in zip(A, B)): break
    return dict(LKA=A, LKB=B)


def norm(t): return ' '.join(t.split())


def copy_ok(r, sc, x): return bool(r.get('ended', True)) and norm(r['text']) == norm(sentence(sc, x))


def lk_ok(r, sc, t, x): return r['text'].strip() == books(sc['world_id'])[t][x]


def lk_class(r, sc, t, x):
    s = r['text'].strip(); cb = books(sc['world_id'])[t]
    if s == cb[x]: return 'right'
    if re.fullmatch(r'[A-Z]', s): return 'in_table_wrong' if s in cb else 'out_of_table_letter'
    return 'not_single_letter'


def flags(x, scs):
    """per step: dict of boolean arrays (COPY, LKA, LKB) rebuilt from texts; also agreement with the stored ok flags."""
    out = []; agree = []
    for st in x['steps']:
        R = st['recs']; tg = st['states']
        f = dict(COPY=np.array([copy_ok(r, s, t) for r, s, t in zip(R['COPY'], scs, tg)]),
                 LKA=np.array([lk_ok(r, s, 'LKA', t) for r, s, t in zip(R['LKA'], scs, tg)]),
                 LKB=np.array([lk_ok(r, s, 'LKB', t) for r, s, t in zip(R['LKB'], scs, tg)]))
        for k in f: agree.append(float(np.mean(f[k] == np.array([r['ok'] for r in R[k]]))))
        out.append(f)
    return out, min(agree)


def lap(f, k0, k1, keys): return np.logical_and.reduce([f[k][key] for k in range(k0, k1) for key in keys])


def cells(A, B, msk):
    return {'11': int((A & B & msk).sum()), '10': int((A & ~B & msk).sum()), '01': int((~A & B & msk).sum()), '00': int((~A & ~B & msk).sum())}


def load_cond(model, cond):
    allsc = {s['scene_id']: s for s in rows(R30 / 'data/conf30.jsonl')}; G = lambda n: gz(R30 / f'results/p0a/{model}/{cond}__{n}.json.gz')
    tr = G('transplant'); ids = tr['scene_ids']; scs = [allsc[i] for i in ids]; raw = {'transplant': tr}
    for n in ['SRRR6'] + [f'C3U4_s{s}' for s in SEEDS[model]['C3U4']] + [f'C1_s{s}' for s in SEEDS[model]['C1']]:
        raw[n] = G(n); assert raw[n]['scene_ids'] == ids
    F, agr = {}, 1.0
    for n, x in raw.items(): F[n], a = flags(x, scs); agr = min(agr, a)
    return scs, ids, raw, F, agr


def two_lap(model, cond, scs, ids, raw, F):
    ed = ['SRRR6'] + [f'C3U4_s{s}' for s in SEEDS[model]['C3U4']]; n = len(ids)
    clean = lap(F['transplant'], 0, 14, ('COPY', 'LKA', 'LKB')); copy_all = np.logical_and.reduce([lap(F[e], 0, 14, ('COPY',)) for e in ed])
    G = clean & copy_all; res = dict(n=n, G=int(G.sum()), clean_all=int(clean.sum()), editors={})
    for e in ed:
        A = lap(F[e], 0, 7, ('LKA', 'LKB')); B = lap(F[e], 7, 14, ('LKA', 'LKB')); c = cells(A, B, G)
        A3 = lap(F[e], 0, 7, ('COPY', 'LKA', 'LKB')); B3 = lap(F[e], 7, 14, ('COPY', 'LKA', 'LKB'))
        # lookup errors of this editor inside G, by class
        cls = {}
        for k in range(14):
            for t in ('LKA', 'LKB'):
                for i in np.flatnonzero(G):
                    c_ = lk_class(raw[e]['steps'][k]['recs'][t][i], scs[i], t, raw[e]['steps'][k]['states'][i])
                    if c_ != 'right': cls[c_] = cls.get(c_, 0) + 1
        # common in-table subset is computed below (needs every editor)
        res['editors'][e] = dict(cells_G=c, L=c['10'], W=c['01'], cond_rate_L=(c['10'] / (c['11'] + c['10'])) if (c['11'] + c['10']) else None,
                                 cells_all_three_tasks_168=cells(A3, B3, np.ones(n, bool)), lookup_errors_in_G=cls, truncation='not determinable (no EOS flag in round-30 lookup records)')
    intab = np.ones(n, bool)
    for e in ed:
        for k in range(14):
            for t in ('LKA', 'LKB'):
                intab &= np.array([r['text'].strip() in books(s['world_id'])[t] for r, s in zip(raw[e]['steps'][k]['recs'][t], scs)])
    H = G & intab; res['in_table_subset'] = dict(n=int(H.sum()), L={e: cells(lap(F[e], 0, 7, ('LKA', 'LKB')), lap(F[e], 7, 14, ('LKA', 'LKB')), H)['10'] for e in ed},
                                                W={e: cells(lap(F[e], 0, 7, ('LKA', 'LKB')), lap(F[e], 7, 14, ('LKA', 'LKB')), H)['01'] for e in ed})
    # paired step transitions k vs k+7 (both lookups), inside G
    res['k_vs_k7'] = {e: [cells(F[e][k]['LKA'] & F[e][k]['LKB'], F[e][k + 7]['LKA'] & F[e][k + 7]['LKB'], G) for k in range(7)] for e in ed}
    return res, G


def example(model, cond, sid, ed, steps, scs, ids, raw):
    i = ids.index(sid); sc = scs[i]; cb = books(sc['world_id']); out = dict(model=model, scene_id=sid, editor=ed, source_day=DAYS[sc['start_state']],
                                                                           sentence=sentence(sc, sc['start_state']), codebooks={t: {DAYS[x]: cb[t][x] for x in range(N)} for t in cb}, steps=[])
    for k in steps:
        st = raw[ed]['steps'][k - 1]; x = st['states'][i]; trs = raw['transplant']['steps'][k - 1]
        out['steps'].append(dict(step=k, target_day=DAYS[x], COPY=st['recs']['COPY'][i]['text'], LKA=st['recs']['LKA'][i]['text'], LKB=st['recs']['LKB'][i]['text'],
                                 right_LKA=cb['LKA'][x], right_LKB=cb['LKB'][x],
                                 LKA_day=next((DAYS[j] for j in range(N) if cb['LKA'][j] == st['recs']['LKA'][i]['text'].strip()), None),
                                 LKB_day=next((DAYS[j] for j in range(N) if cb['LKB'][j] == st['recs']['LKB'][i]['text'].strip()), None),
                                 clean_slot=dict(COPY=trs['recs']['COPY'][i]['text'], LKA=trs['recs']['LKA'][i]['text'], LKB=trs['recs']['LKB'][i]['text'])))
    lapA = all(lk_ok(raw[ed]['steps'][k]['recs'][t][i], sc, t, raw[ed]['steps'][k]['states'][i]) for k in range(7) for t in ('LKA', 'LKB'))
    out['lap1_all_right'] = lapA; out['label'] = 'example selected from existing round-30 data (P0-A, both_new), post hoc'
    return out


def main():
    require_slurm(); res = dict(note='post hoc; round-30 records; flags rebuilt from texts', models={}); ex = []; checks = []
    for model in ('gemma', 'qwen3_32b'):
        M = res['models'][model] = {}
        for cond in ('ID', 'both_new'):
            scs, ids, raw, F, agr = load_cond(model, cond); r, G = two_lap(model, cond, scs, ids, raw, F); r['text_flag_agreement_min'] = agr
            if cond == 'both_new':
                # 1.2 step-1 joint COPY subset: S-RRR-6 and the three C1 seeds
                c1 = [f'C1_s{s}' for s in SEEDS[model]['C1']]; J = F['SRRR6'][0]['COPY'] & np.logical_and.reduce([F[e][0]['COPY'] for e in c1])
                m1 = lambda e: F[e][0]['COPY'] & F[e][0]['LKA'] & F[e][0]['LKB']
                r['step1_joint_copy'] = dict(n=int(J.sum()), SRRR6_M1=int((m1('SRRR6') & J).sum()), C1_M1=[int((m1(e) & J).sum()) for e in c1])
                errs = {}
                for e in c1:
                    for i in np.flatnonzero(~F[e][0]['COPY']):
                        rr = raw[e]['steps'][0]['recs']['COPY'][i]; want = sentence(scs[i], raw[e]['steps'][0]['states'][i])
                        if not rr['ended']: k = 'unfinished'
                        elif WORD.sub('DAY', norm(rr['text'])) == WORD.sub('DAY', norm(want)): k = 'day_word_only'
                        else: k = 'other'
                        errs[k] = errs.get(k, 0) + 1
                r['c1_copy_errors_step1'] = errs
            if cond == 'both_new' and model == 'qwen3_32b':
                ex.append(example(model, cond, 'wd_conf30_b077_both_new', 'C3U4_s87', [1, 8], scs, ids, raw))
            if cond == 'both_new' and model == 'gemma':
                ex.append(example(model, cond, 'wd_conf30_b160_both_new', 'C3U4_s84', [6, 13], scs, ids, raw))
            M[cond] = r; M[f'_{cond}'] = (scs, ids, raw, F)
        # 1.2 S-RRR-6 ID versus both_new by block (Qwen3 asked; both models reported)
        sI, iI, rI, FI = M.pop('_ID'); sB, iB, rB, FB = M.pop('_both_new')
        bI = {s['block']: j for j, s in enumerate(sI)}; bB = {s['block']: j for j, s in enumerate(sB)}; blocks = sorted(set(bI) & set(bB))
        ok = lambda F_, j: bool(lap(F_['transplant'], 0, 14, ('COPY', 'LKA', 'LKB'))[j] and lap(F_['SRRR6'], 0, 14, ('COPY',))[j])
        sel = [b for b in blocks if ok(FI, bI[b]) and ok(FB, bB[b])]
        lkI = lap(FI['SRRR6'], 0, 14, ('LKA', 'LKB')); lkB = lap(FB['SRRR6'], 0, 14, ('LKA', 'LKB'))
        M['srrr6_ID_vs_both_new'] = dict(blocks=len(sel), only_ID=sum(1 for b in sel if lkI[bI[b]] and not lkB[bB[b]]), only_both_new=sum(1 for b in sel if lkB[bB[b]] and not lkI[bI[b]]),
                                         both=sum(1 for b in sel if lkI[bI[b]] and lkB[bB[b]]), neither=sum(1 for b in sel if not lkI[bI[b]] and not lkB[bB[b]]))
        # 1.2 the P1-B later-error scenes of S-RRR-6 (both_new): E = clean all, COPY every step, both lookups at step 1; F = a later step wrong
        trB = lap(FB['transplant'], 0, 14, ('COPY', 'LKA', 'LKB')); f6 = FB['SRRR6']
        E = trB & lap(f6, 0, 14, ('COPY',)) & f6[0]['LKA'] & f6[0]['LKB']; lk = [f6[k]['LKA'] & f6[k]['LKB'] for k in range(14)]
        EF = [i for i in np.flatnonzero(E) if not all(lk[k][i] for k in range(1, 14))]
        rep = [i for i in EF if any(not lk[k][i] and not lk[k + 7][i] for k in range(7))]
        new2 = [i for i in EF if any(lk[k][i] and not lk[k + 7][i] for k in range(7))]
        only_rep = [i for i in EF if all((lk[k][i] == lk[k + 7][i]) for k in range(7))]
        M['srrr6_p1b_later_errors'] = dict(E=int(E.sum()), E_and_F=len(EF), some_day_wrong_in_both_laps=len(rep), some_day_right_lap1_wrong_lap2=len(new2),
                                           all_errors_repeat_across_laps=len(only_rep))
    # 1.2 P0-B erratum (PLAN section 4: unfinished answers count as wrong for strict and unique)
    er = {}
    for arm in ('srrr6', 'clean', 'true_text'):
        for lim in (16, 64):
            x = gz(R30 / f'results/p0b/{arm}_{lim}.json.gz'); ok = {k: [] for k in ('strict_old', 'strict_plan', 'unique_old', 'unique_plan', 'constrained')}
            cls = dict(truncation=0, format=0, semantic=0, ambiguous=0)
            for st in x['steps']:
                want = [(q - 1) % N for q in st['states']]
                for key in ok: ok[key].append([])
                for r, w in zip(st['recs'], want):
                    ok['strict_old'][-1].append(r['strict'] == w); ok['unique_old'][-1].append(r['unique'] == w)
                    ok['strict_plan'][-1].append(r['ended'] and r['strict'] == w); ok['unique_plan'][-1].append(r['ended'] and r['unique'] == w)
                    ok['constrained'][-1].append(r.get('constrained') == w if 'constrained' in r else None)
                    if r['old'] != w:
                        if r['stop'] == 'length': cls['truncation'] += 1
                        elif r['unique'] == w: cls['format'] += 1
                        elif r['unique'] is None: cls['ambiguous'] += 1
                        else: cls['semantic'] += 1
            sm = lambda a: dict(U1=int(sum(a[0])), Ubar=int(np.logical_and.reduce(np.array(a, bool), 0).sum()))
            er[f'{arm}/{lim}'] = {k: sm(v) for k, v in ok.items() if not (k == 'constrained' and lim == 16)} | dict(errors_old_parser_classes=cls)
    res['p0b_erratum'] = er
    # 1.2 P1-A snapshots (L5, test30)
    sc30 = rows(R30 / 'data/test30.jsonl'); pa = {}
    for u in (600, 1200):
        for arm in ('C3', 'C3U4'):
            for s in (90, 91, 92):
                x = gz(R30 / f'results/p1a/{arm}-u{u}_s{s}.json.gz'); f = []
                for st in x['steps']:
                    R = st['recs']; tg = st['states']; c = np.array([copy_ok(r, s_, t) for r, s_, t in zip(R['COPY'], sc30, tg)])
                    la = np.array([lk_ok(r, s_, 'LKA', t) for r, s_, t in zip(R['LKA'], sc30, tg)]); lb = np.array([lk_ok(r, s_, 'LKB', t) for r, s_, t in zip(R['LKB'], sc30, tg)])
                    pv = np.array([r['ok'] for r in R['PREV']]); nx = np.array([r['ok'] for r in R['NEXT']]); f.append(dict(C=c, M=c & la & lb, J=c & pv & nx))
                cum = lambda key: np.logical_and.reduce([g[key] for g in f])
                pa[f'{arm}/u{u}/s{s}'] = dict(M1=int(f[0]['M'].sum()), R14=int(cum('C').sum()), J14=int(cum('J').sum()), Mbar14=int(cum('M').sum()))
    tp = gz(R30 / 'results/p1a/transplant.json.gz')
    res['p1a_snapshots'] = dict(per_seed=pa, C3U4_Mbar14_sum={u: sum(pa[f'C3U4/u{u}/s{s}']['Mbar14'] for s in (90, 91, 92)) for u in (600, 1200)},
                                C3U4_M1_sum={u: sum(pa[f'C3U4/u{u}/s{s}']['M1'] for s in (90, 91, 92)) for u in (600, 1200)}, n_per_seed=len(sc30),
                                clean_slot_Mbar14=None)
    fl = []
    for st in tp['steps']:
        R = st['recs']; tg = st['states']
        fl.append(np.array([copy_ok(r, s_, t) for r, s_, t in zip(R['COPY'], sc30, tg)]) & np.array([lk_ok(r, s_, 'LKA', t) for r, s_, t in zip(R['LKA'], sc30, tg)])
                  & np.array([lk_ok(r, s_, 'LKB', t) for r, s_, t in zip(R['LKB'], sc30, tg)]))
    res['p1a_snapshots']['clean_slot_Mbar14'] = int(np.logical_and.reduce(fl).sum())
    (R31 / 'results').mkdir(exist_ok=True)
    (R31 / 'results/posthoc31.json').write_text(json.dumps(res, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)))
    (R31 / 'results/posthoc31_examples.json').write_text(json.dumps(ex, indent=1))
    # regression printout against the values named in the brief (no assertion)
    for model in ('gemma', 'qwen3_32b'):
        b = res['models'][model]['both_new']
        print('1.1', model, 'G', b['G'], 'L', [b['editors'][e]['L'] for e in b['editors']], 'W', [b['editors'][e]['W'] for e in b['editors']],
              'in-table', b['in_table_subset']['n'], b['in_table_subset']['L'], 'agree', b['text_flag_agreement_min'], flush=True)
        print('1.2', model, b['step1_joint_copy'], b['c1_copy_errors_step1'], res['models'][model]['srrr6_ID_vs_both_new'], res['models'][model]['srrr6_p1b_later_errors'], flush=True)
    print('p0b', json.dumps({k: (v['unique_old'], v['unique_plan']) for k, v in er.items()}), flush=True)
    print('p1a', res['p1a_snapshots']['C3U4_Mbar14_sum'], res['p1a_snapshots']['C3U4_M1_sum'], res['p1a_snapshots']['per_seed']['C3/u1200/s91'], res['p1a_snapshots']['clean_slot_Mbar14'], flush=True)
    print('examples', json.dumps([[(s['step'], s['COPY'][-40:], s['LKA'], s['LKB'], s['LKA_day'], s['LKB_day']) for s in e['steps']] for e in ex]), flush=True)


if __name__ == '__main__':
    main()
