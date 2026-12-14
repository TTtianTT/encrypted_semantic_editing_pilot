"""Paper v6 (post hoc, read only): descriptive checks on the twentieth round's saved records (experiments/round31), for the text of v6.

Nothing here is a locked test and nothing changes a verdict. Scoring is r31_audit's (as locked). It computes:
  (1) per editor over all 168 scenes: COPY right at all 14 steps (R_14) and COPY with both lookups right at all 14 steps (Mbar_14);
  (2) the anatomy of the lap losses L inside G (Qwen3 32B and Gemma 2 2B, C3-U4 seeds): in how many scene-seed pairs lap 2 has an error
      only in table A, only in table B, or in both tables (at some step), and of the last in how many both tables are wrong at one step;
      the number of distinct scenes behind the pairs;
  (3) the repeat-decoding subset (21 scenes) rebuilt independently for each of main, alone and batch from that condition's own saved
      outputs (COPY with EOS, LKA, LKB; G of the subset recomputed per condition, never taken from main): texts that differ from the
      main run per task and condition, COPY EOS flags that differ, G and L / W per editor, and the noise rule both as implemented in
      a31.py (lookup records of alone and batch pooled; > 2% or any change of L or W) and as worded in PLAN.md (> 2% in alone or in
      batch, each on its own; or any change of L or W). Checked against a31_verdicts.json.
Writes paper/generated/r31_v6_checks.json. CPU only."""
import json

import numpy as np

from common import PAPER, read, require_slurm
from r31_audit import R, all_steps, gz, rows, score

SEEDS = dict(qwen3_32b=(87, 88, 89), gemma=(84, 85, 86))
T3 = ('COPY', 'LKA', 'LKB')


def cells4(A, B, m): return {'11': int((A & B & m).sum()), '10': int((A & ~B & m).sum()), '01': int((~A & B & m).sum()), '00': int((~A & ~B & m).sum())}


def main():
    require_slurm(); V = read('experiments/round31/results/a31_verdicts.json')['models']
    out = dict(note='post hoc, descriptive; read only; no verdict changes', models={}); bad = []
    scs = rows(R / 'data/conf31.jsonl'); n = len(scs)
    for m, seeds in SEEDS.items():
        eds = ['SRRR6'] + [f'C3U4_s{s}' for s in seeds]; X = {}; F = {}
        for c in ['clean'] + eds:
            X[c] = gz(R / f'results/a31/{m}/{c}.json.gz'); assert X[c]['scene_ids'] == [s['scene_id'] for s in scs]
            F[c] = score(X[c]['steps'], scs, T3)
        G = all_steps(F['clean'], 0, 14, T3) & np.logical_and.reduce([all_steps(F[e], 0, 14, ('COPY',)) for e in eds])
        res = dict(n=n, G=int(G.sum()), records_main=sum(len(X[c]['steps']) * n * 3 for c in X), per_editor={}, loss_anatomy={})
        for e in ['clean'] + eds:
            res['per_editor'][e] = dict(R14=int(all_steps(F[e], 0, 14, ('COPY',)).sum()), Mbar14=int(all_steps(F[e], 0, 14, T3).sum()))
        Lscenes = set(); tot = dict(pairs=0, only_A=0, only_B=0, both_tables=0, both_same_step=0)
        for e in eds[1:]:
            A = all_steps(F[e], 0, 7, ('LKA', 'LKB')); B = all_steps(F[e], 7, 14, ('LKA', 'LKB')); L = A & ~B & G
            wa = np.array([[not F[e][k]['LKA'][i] for k in range(7, 14)] for i in range(n)])
            wb = np.array([[not F[e][k]['LKB'][i] for k in range(7, 14)] for i in range(n)])
            a, b, same = wa.any(1), wb.any(1), (wa & wb).any(1)
            r = dict(pairs=int(L.sum()), only_A=int((L & a & ~b).sum()), only_B=int((L & ~a & b).sum()), both_tables=int((L & a & b).sum()),
                     both_same_step=int((L & same).sum()))
            assert r['only_A'] + r['only_B'] + r['both_tables'] == r['pairs']
            if r['pairs'] != V[m]['editors'][e]['L']: bad.append(f'{m}/{e}/L')
            res['loss_anatomy'][e] = r; Lscenes |= set(np.flatnonzero(L).tolist())
            for k in tot: tot[k] += r[k]
        tot['distinct_scenes'] = len(Lscenes); res['loss_anatomy']['all_seeds'] = tot
        # (3) repeat subset, each condition from its own outputs
        rep = {c: gz(R / f'results/a31/{m}/repeat_{c}.json.gz') for c in ['clean'] + eds}
        idx = rep['clean']['idx']; sub = [scs[i] for i in idx]; ns = len(idx)
        assert all(rep[c]['idx'] == idx for c in rep) and len(rep['clean']['steps']) == 14
        recs = dict(lookup=0, copy=0); differ = {h: {t: 0 for t in T3} for h in ('alone', 'batch')}; eos_differ = {h: 0 for h in ('alone', 'batch')}
        states_differ = 0; Fm = {'main': {}, 'alone': {}, 'batch': {}}
        for c in ['clean'] + eds:
            Fm['main'][c] = [{t: F[c][k][t][idx] for t in T3} for k in range(14)]
            for h in ('alone', 'batch'):
                steps = []
                for k, st in enumerate(rep[c]['steps']):
                    main_k = X[c]['steps'][k]; states_differ += sum(st['states'][j] != main_k['states'][i] for j, i in enumerate(idx))
                    for t in T3:
                        differ[h][t] += sum(a['text'] != main_k['recs'][t][i]['text'] for a, i in zip(st[h][t], idx))
                    eos_differ[h] += sum(bool(a['ended']) != bool(main_k['recs']['COPY'][i]['ended']) for a, i in zip(st[h]['COPY'], idx))
                    recs['lookup'] += 2 * ns; recs['copy'] += ns
                    steps.append(dict(states=st['states'], recs=st[h]))
                Fm[h][c] = score(steps, sub, T3)
        sc = {}
        for h, Fh in Fm.items():
            Gh = all_steps(Fh['clean'], 0, 14, T3) & np.logical_and.reduce([all_steps(Fh[e], 0, 14, ('COPY',)) for e in eds])
            sc[h] = {e: cells4(all_steps(Fh[e], 0, 7, ('LKA', 'LKB')), all_steps(Fh[e], 7, 14, ('LKA', 'LKB')), Gh) for e in eds}
            sc[h]['G'] = int(Gh.sum())
        if sc != V[m]['repeat']['subset_cells']: bad.append(f'{m}/subset_cells')
        lk = {h: differ[h]['LKA'] + differ[h]['LKB'] for h in differ}; lk_tot = recs['lookup']; per_mode = lk_tot // 2
        lw_changed = {h: any(sc[h][e]['10'] != sc['main'][e]['10'] or sc[h][e]['01'] != sc['main'][e]['01'] for e in eds) for h in ('alone', 'batch')}
        rule_impl = bool(sum(lk.values()) > .02 * lk_tot or any(lw_changed.values()))
        rule_plan = bool(any(lk[h] > .02 * per_mode for h in lk) or any(lw_changed.values()))
        mv = V[m]['repeat']['material']
        if [sum(lk.values()), lk_tot, any(lw_changed.values()), rule_impl] != [mv['lookup_differ'], mv['lookup_total'], mv['LW_changed'], mv['material']]: bad.append(f'{m}/material')
        res['repeat'] = dict(subset_scenes=ns, records=dict(lookup=lk_tot, copy=recs['copy']), text_differ=differ, copy_eos_differ=eos_differ,
                             states_differ=states_differ, lookup_differ=dict(alone=[lk['alone'], per_mode], batch=[lk['batch'], per_mode],
                                                                             pooled=[sum(lk.values()), lk_tot]),
                             subset_cells=sc, LW_changed=lw_changed, material_as_implemented=rule_impl, material_as_worded=rule_plan,
                             rules_agree=rule_impl == rule_plan, verdict=V[m]['verdict'])
        out['models'][m] = res
    out['mismatches_with_locked'] = bad
    (PAPER / 'generated/r31_v6_checks.json').write_text(json.dumps(out, indent=1))
    for m, r in out['models'].items():
        p = r['repeat']
        print('r31_v6_checks', m, json.dumps(dict(G=r['G'], records_main=r['records_main'], per_editor=r['per_editor'], anatomy=r['loss_anatomy']['all_seeds'],
              rep_records=p['records'], lk=p['lookup_differ'], copy_differ={h: p['text_differ'][h]['COPY'] for h in p['text_differ']},
              eos=p['copy_eos_differ'], states=p['states_differ'],
              LW={h: {e: (c['10'], c['01']) for e, c in p['subset_cells'][h].items() if e != 'G'} for h in p['subset_cells']},
              G_sub={h: p['subset_cells'][h]['G'] for h in p['subset_cells']}, impl=p['material_as_implemented'], worded=p['material_as_worded'],
              verdict=p['verdict'])), flush=True)
    print('r31_v6_checks mismatches with locked', bad, flush=True)
    assert not bad


if __name__ == '__main__':
    main()
