"""Paper v4 (post hoc, read only): descriptive checks on the twentieth round's saved records (experiments/round31), for the text of v4.

Nothing here is a locked test and nothing changes a verdict. From the scene files and the saved texts (scored by r31_audit's rules: COPY =
EOS reached and whitespace-normalised equality with the target sentence; a lookup = stripped output equals the target's code; PREV / NEXT
= first full day word) it computes:
  (1) S-RRR-6 over all 168 confirmation scenes: 14 steps of COPY, and of COPY with both lookups; the scenes and records behind the copy
      exceptions (day word written, EOS); scenes copying throughout with a lookup error; inside G, scenes with lookup errors in both laps;
  (2) the worked example (Qwen3 32B, C3-U4 seed 87, scene b114, steps 1 and 8): outputs and the day each code belongs to, the clean slot
      and S-RRR-6 at the same steps, and the repeat decoding (alone and in another batch) of the same two steps;
  (3) the net lap loss without seed 87 (G fixed; same item bootstrap as a31.py: 5,000 replicates, seed 3105);
  (4) wrong in-table lookup codes that are the source day's: all Qwen3 editors, both laps, all scenes; and the lap-2 errors of the L
      scenes of the C3-U4 seeds inside G;
  (5) Experiment B: per-layer gains of C3-U4 over C3 in J14, and the PREV / NEXT errors of the J14 failures by kind, with outputs that
      name a day only by an abbreviation the first-full-word parser does not read.
Writes paper/generated/r31_v4_checks.json. CPU only."""
import json
import re

import numpy as np

from common import PAPER, read, require_slurm
from r31_audit import R, R30, DAYS, all_steps, books, day, gz, rows, score, sentence, ws

ABBR = re.compile(r'\b(mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)\b\.?', re.I)
ABBR_I = dict(mon=0, tue=1, tues=1, wed=2, thu=3, thur=3, thurs=3, fri=4, sat=5, sun=6)
SEEDS = dict(qwen3_32b=(87, 88, 89), gemma=(84, 85, 86))
BOOT_A, REPS = 3105, 5000


def boot_items(dL, item, reps, seed):
    """a31.py's boot_items, copied: resample items (all scenes of an item together)."""
    rng = np.random.default_rng(seed); its = np.unique(item); pos = {i: np.flatnonzero(item == i) for i in its}; out = []
    for _ in range(reps):
        sel = np.concatenate([pos[i] for i in rng.choice(its, len(its))]); out.append(float(dL[:, sel].sum(1).mean() / len(sel)))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def code_day(sc, t, letter):
    b = books(sc)[t]; return DAYS[b.index(letter)] if letter in b else None


def load(m):
    scs = rows(R / 'data/conf31.jsonl'); eds = ['SRRR6'] + [f'C3U4_s{s}' for s in SEEDS[m]]; X = {}; F = {}
    for c in ['clean'] + eds:
        X[c] = gz(R / f'results/a31/{m}/{c}.json.gz'); assert X[c]['scene_ids'] == [s['scene_id'] for s in scs]
        F[c] = score(X[c]['steps'], scs, ('COPY', 'LKA', 'LKB'))
    G = all_steps(F['clean'], 0, 14, ('COPY', 'LKA', 'LKB')) & np.logical_and.reduce([all_steps(F[e], 0, 14, ('COPY',)) for e in eds])
    return scs, eds, X, F, G


def part_srrr(m, scs, X, F, G):
    f = F['SRRR6']; n = len(scs); c14 = all_steps(f, 0, 14, ('COPY',)); j14 = all_steps(f, 0, 14, ('COPY', 'LKA', 'LKB'))
    A = all_steps(f, 0, 7, ('LKA', 'LKB')); B = all_steps(f, 7, 14, ('LKA', 'LKB')); exc = []; recs = 0; ended = 0; wrongday = 0
    for i in np.flatnonzero(~c14):
        sc = scs[i]; bad = []
        for k in range(14):
            if not f[k]['COPY'][i]:
                r = X['SRRR6']['steps'][k]['recs']['COPY'][i]; tg = X['SRRR6']['steps'][k]['states'][i]; got = day(r['text']); recs += 1
                ended += bool(r['ended']); only_day = got is not None and ws(r['text']) == ws(sentence(sc, got)) and got != tg; wrongday += only_day
                bad.append(dict(step=k + 1, target=DAYS[tg], written=None if got is None else DAYS[got], ended=bool(r['ended']), only_day_word_differs=only_day))
        exc.append(dict(scene=sc['scene_id'], block=sc['block'], source=DAYS[sc['start_state']], errors=bad))
    return dict(n=n, copy14=int(c14.sum()), copy_and_lookups14=int(j14.sum()), copy14_with_lookup_error=int((c14 & ~j14).sum()),
                copy_exception_scenes=exc, copy_error_records=recs, copy_error_records_ended=ended, copy_error_records_only_day=wrongday,
                G=int(G.sum()), G_both_laps_lookup_error=int((~A & ~B & G).sum()), G_both_laps_right=int((A & B & G).sum()),
                G_L=int((A & ~B & G).sum()), G_W=int((~A & B & G).sum()))


def part_example(m, scs, X, block=114, seed=87, steps=(1, 8)):
    i = [s['block'] for s in scs].index(block); sc = scs[i]; ed = f'C3U4_s{seed}'; out = dict(model=m, scene=sc['scene_id'], editor=ed,
                                                                                               source=DAYS[sc['start_state']], steps=[])
    rep = gz(R / f'results/a31/{m}/repeat_{ed}.json.gz'); j = rep['idx'].index(i)
    for k in steps:
        st = X[ed]['steps'][k - 1]; tg = st['states'][i]; e = dict(step=k, lap=1 if k <= 7 else 2, target=DAYS[tg])
        r = st['recs']['COPY'][i]; e['COPY_right'] = bool(r['ended']) and ws(r['text']) == ws(sentence(sc, tg)); e['COPY_text'] = r['text']
        for t in ('LKA', 'LKB'):
            o = st['recs'][t][i]['text'].strip(); e[t] = o; e[t + '_day'] = code_day(sc, t, o); e[t + '_right_code'] = books(sc)[t][tg]
            for c in ('clean', 'SRRR6'):
                e[f'{c}_{t}'] = X[c]['steps'][k - 1]['recs'][t][i]['text'].strip()
        rs = rep['steps'][k - 1]; assert rs['states'][j] == tg
        e['repeat'] = {how: {t: rs[how][t][j]['text'].strip() for t in ('COPY', 'LKA', 'LKB')} for how in ('alone', 'batch')}
        e['repeat_equal'] = all(rs[how][t][j]['text'].strip() == st['recs'][t][i]['text'].strip() for how in ('alone', 'batch') for t in ('COPY', 'LKA', 'LKB'))
        out['steps'].append(e)
    return out


def part_drop(m, scs, F, G, eds):
    n = len(scs); item = np.array([s['item_index'] for s in scs]); dL = []
    for e in eds[1:]:
        A = all_steps(F[e], 0, 7, ('LKA', 'LKB')); B = all_steps(F[e], 7, 14, ('LKA', 'LKB')); dL.append((A & ~B & G).astype(int) - (~A & B & G).astype(int))
    dL = np.array(dL); full = float(dL.sum(1).mean() / n); out = dict(D_all=full, D_all_ci=boot_items(dL, item, REPS, BOOT_A))
    for k, e in enumerate(eds[1:]):
        keep = [j for j in range(len(dL)) if j != k]; out[f'without_{e}'] = dict(value=float(dL[keep].sum(1).mean() / n), ci95_item=boot_items(dL[keep], item, REPS, BOOT_A))
    out['condit_fail'] = {e: dict(L=int(((all_steps(F[e], 0, 7, ('LKA', 'LKB'))) & ~all_steps(F[e], 7, 14, ('LKA', 'LKB')) & G).sum()),
                                  both=int((all_steps(F[e], 0, 7, ('LKA', 'LKB')) & all_steps(F[e], 7, 14, ('LKA', 'LKB')) & G).sum())) for e in eds}
    for v in out['condit_fail'].values(): v['rate'] = v['L'] / (v['both'] + v['L']) if v['both'] + v['L'] else None
    return out


def part_source(m, scs, X, F, G, eds):
    allc = dict(in_table_wrong=0, source=0); per = {}
    for e in eds:
        a = dict(in_table_wrong=0, source=0)
        for k in range(14):
            st = X[e]['steps'][k]
            for t in ('LKA', 'LKB'):
                for i, sc in enumerate(scs):
                    if F[e][k][t][i]: continue
                    o = st['recs'][t][i]['text'].strip(); b = books(sc)[t]
                    if o in b: a['in_table_wrong'] += 1; a['source'] += o == b[sc['start_state']]
        per[e] = a; allc = {k: allc[k] + a[k] for k in allc}
    sub = dict(errors=0, in_table_wrong=0, source=0, truncated=0)
    for e in eds[1:]:
        L = all_steps(F[e], 0, 7, ('LKA', 'LKB')) & ~all_steps(F[e], 7, 14, ('LKA', 'LKB')) & G
        for k in range(7, 14):
            st = X[e]['steps'][k]
            for t in ('LKA', 'LKB'):
                for i in np.flatnonzero(L & ~F[e][k][t]):
                    sc = scs[i]; r = st['recs'][t][i]; o = r['text'].strip(); b = books(sc)[t]; sub['errors'] += 1
                    sub['truncated'] += not r['ended']
                    if o in b: sub['in_table_wrong'] += 1; sub['source'] += o == b[sc['start_state']]
    return dict(all_editors_all_scenes=allc, per_editor=per, G_L_scenes_lap2=sub)


def part_b():
    V = read('experiments/round31/results/b31_verdicts.json'); scs = rows(R30 / 'data/test30.jsonl'); n = len(scs); J = {}; err = {}
    for L in (5, 10):
        for arm in ('C3', 'C3U4'):
            for s in (90, 91, 92):
                x = gz(R / f'results/b31/L{L}_{arm}_s{s}.json.gz'); F = score(x['steps'], scs, ('COPY', 'PREV', 'NEXT'))
                J[L, arm, s] = all_steps(F, 0, 14, ('COPY', 'PREV', 'NEXT')).astype(float)
                c = dict(PREV={}, NEXT={}); ex = []
                for k, st in enumerate(x['steps']):
                    for t in ('PREV', 'NEXT'):
                        for i in np.flatnonzero(~F[k][t]):
                            r = st['recs'][t][i]; tg = st['states'][i]; want = (tg + (-1 if t == 'PREV' else 1)) % 7; d = day(r['text'])
                            if d is None:
                                m_ = ABBR.search(r['text']); kind = 'abbreviation' if m_ else 'no_day'
                                if m_ and ABBR_I[m_.group(1).lower()] == want: kind = 'abbreviation_of_right_day'
                                if m_ and len(ex) < 12: ex.append(dict(step=k + 1, task=t, text=r['text'][:60], wanted=DAYS[want]))
                            elif d == tg: kind = 'echo'
                            else: kind = 'other_day'
                            c[t][kind] = c[t].get(kind, 0) + 1
                err[f'L{L}/{arm}/s{s}'] = dict(counts=c, abbreviation_examples=ex)
    gain = {L: [float((J[L, 'C3U4', s] - J[L, 'C3', s]).mean()) for s in (90, 91, 92)] for L in (5, 10)}
    tot = dict(PREV={}, NEXT={})
    for v in err.values():
        for t in tot:
            for k, c in v['counts'][t].items(): tot[t][k] = tot[t].get(k, 0) + c
    return dict(n=n, gain_L5=float(np.mean(gain[5])), gain_L10=float(np.mean(gain[10])), gain_per_seed={f'L{k}': v for k, v in gain.items()},
                DiD=V['DiD']['value'], DiD_ci=V['DiD']['ci95_scene'], errors=err, errors_total=tot)


def main():
    require_slurm(); out = dict(note='post hoc, descriptive; read only; no verdict changes', models={})
    for m in ('qwen3_32b', 'gemma'):
        scs, eds, X, F, G = load(m)
        out['models'][m] = dict(srrr6=part_srrr(m, scs, X, F, G), drop_seed=part_drop(m, scs, F, G, eds), source_day=part_source(m, scs, X, F, G, eds))
        if m == 'qwen3_32b': out['example'] = part_example(m, scs, X)
    out['B'] = part_b()
    (PAPER / 'generated/r31_v4_checks.json').write_text(json.dumps(out, indent=1))
    q = out['models']['qwen3_32b']; print('r31_v4_checks', json.dumps(dict(
        srrr=[q['srrr6'][k] for k in ('copy14', 'copy_and_lookups14', 'copy14_with_lookup_error', 'G_both_laps_lookup_error', 'copy_error_records', 'copy_error_records_ended')],
        exc=[e['scene'][-12:] for e in q['srrr6']['copy_exception_scenes']], drop87=q['drop_seed']['without_C3U4_s87'],
        src_all=q['source_day']['all_editors_all_scenes'], src_GL=q['source_day']['G_L_scenes_lap2'],
        ex=[(s['step'], s['target'], s['COPY_right'], s['LKA'], s['LKA_day'], s['LKB'], s['LKB_day'], s['clean_LKA'], s['clean_LKB'], s['SRRR6_LKA'], s['SRRR6_LKB'], s['repeat_equal']) for s in out['example']['steps']],
        B=[out['B']['gain_L5'], out['B']['gain_L10'], out['B']['errors_total']])), flush=True)


if __name__ == '__main__':
    main()
