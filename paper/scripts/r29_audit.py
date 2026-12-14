"""Round 30 v1 (paper update): an independent re-computation of the eighteenth round (experiments/round29) and of the Qwen3 32B use test
(experiments/round27, E1b) from the per-world records, for the paper's numbers, figures and checks. CPU only; reads results, writes
paper/generated/r29_audit.json. Nothing here changes a locked verdict: the locked values are re-read and compared ('regression').

Definitions (paper Section 2). For a chain on the plus path from the world's start state x0, step k edits the slot to x0 + k.
  m_k      = COPY, LKA and LKB all correct at step k (one edited vector, three readers);
  M1       = share of worlds with m_1;   Mbar_k = share with m_1 ... m_k all true (trajectory);
  R_k      = COPY correct at every step 1..k;   J_k = COPY, PREV and NEXT correct at every step 1..k;
  LK_k     = LKA and LKB both correct at step k only (not cumulative).
Parsers: 'old' is the locked parser (lib29.lk_parse: the first stand-alone capital letter); 'strict' (sensitivity, post hoc) counts a
lookup only if the whole output, stripped of leading and trailing white space, equals the correct letter.
Post hoc counterexample (weekday; PLAN of round 30 section 1.2): E = worlds where the clean target replacement has m_k at every step
1..2N, the editor's COPY is right at every step and its step-1 lookups are both right; F = some step 2..2N where the two lookups are not
both right. Reported per seed as |E and F| / |E| with the unfiltered rates."""
import collections
import re
import numpy as np
from common import *

R29 = 'experiments/round29/results'
R27 = 'experiments/round27/results'
RUNS = {'qwen3_32b': (f'{R29}/a29_run_qwen3_32b.json.gz', ('weekday',), (87, 88, 89), 28),
        'gemma_A2': (f'{R29}/a29_run_gemma_A2.json.gz', ('weekday', 'month'), (84, 85, 86), 5),
        'gemma_L10': (f'{R29}/a29_run_gemma.json.gz', ('weekday', 'month'), (84, 85, 86), 10)}
VERD = {'qwen3_32b': f'{R29}/a29_verdicts_qwen3_32b.json', 'gemma_A2': f'{R29}/a29_verdicts_gemma_A2.json', 'gemma_L10': f'{R29}/a29_verdicts_gemma.json'}
NST = {'weekday': 7, 'month': 12}
BOOT_N, BOOT29 = 2000, 2903
DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']


def boot2(per_seed, reps=BOOT_N, seed=BOOT29):
    """The locked two-level bootstrap (experiments/round29/lib29.boot2, copied): resample seeds, then worlds (one world resample shared by
    the seeds of a replicate)."""
    A = np.asarray(per_seed, dtype=float); K, W = A.shape; rng = np.random.default_rng(seed); est = np.empty(reps)
    for r in range(reps):
        si = rng.integers(K, size=K); wi = rng.integers(W, size=W); est[r] = A[si][:, wi].mean()
    return dict(mean=float(A.mean()), ci95=[float(np.percentile(est, 2.5)), float(np.percentile(est, 97.5))], per_seed=[float(x) for x in A.mean(1)])


def ok(step, t, strict=False):
    R = step['recs'][t]
    if not strict or t not in ('LKA', 'LKB'): return np.array([r['ok'] for r in R], bool)
    return np.array([r['ok'] and r['text'].strip() == r['ans'] for r in R], bool)


def m(step, strict=False): return ok(step, 'COPY') & ok(step, 'LKA', strict) & ok(step, 'LKB', strict)


def curves(rec):
    """per step k: counts of the per-step and trajectory measures (worlds n)."""
    st = rec['steps']; n = len(rec['start']); mb = np.ones(n, bool); rr = np.ones(n, bool); jj = np.ones(n, bool); out = []
    for s in st:
        M = m(s); mb &= M; rr &= ok(s, 'COPY'); has3 = 'PREV' in s['recs'] and 'NEXT' in s['recs']
        if has3: jj &= ok(s, 'COPY') & ok(s, 'PREV') & ok(s, 'NEXT')
        lk = ok(s, 'LKA') & ok(s, 'LKB')
        out.append(dict(COPY=int(ok(s, 'COPY').sum()), LKA=int(ok(s, 'LKA').sum()), LKB=int(ok(s, 'LKB').sum()), LK=int(lk.sum()), m=int(M.sum()),
                        Mbar=int(mb.sum()), R=int(rr.sum()), J=int(jj.sum()) if has3 else None,
                        PREV=int(ok(s, 'PREV').sum()) if has3 else None, NEXT=int(ok(s, 'NEXT').sum()) if has3 else None))
    return dict(n=n, steps=out)


def cell(run, d, seeds, vd):
    N = NST[d]; ed = {f'SRRR{N - 1}': 'SRRR_N1', f'SRRR{N - 2}': 'SRRR_N2'} | {f'C1_s{s}': f'C1_s{s}' for s in seeds} | {f'C3U4_s{s}': f'C3U4_s{s}' for s in seeds}
    res = dict(N=N, editors={}, step1={}, controls={})
    oracle = run[f'{d}/oracle/plus']; res['editors']['oracle'] = curves(oracle)
    for k, name in ed.items():
        p, mi = run[f'{d}/{k}/plus'], run[f'{d}/{k}/minus']; res['editors'][name] = curves(p)
        s1, s1m = p['steps'][0], mi['steps'][0]
        a_p = [r['ans'] for r in s1['recs']['LKA']]; a_m = [r['ans'] for r in s1m['recs']['LKA']]
        res['step1'][name] = dict(n=len(p['start']), COPY=int(ok(s1, 'COPY').sum()), M1=int(m(s1).sum()), M1_strict=int(m(s1, True).sum()),
                                  LK=int((ok(s1, 'LKA') & ok(s1, 'LKB')).sum()), LKA=int(ok(s1, 'LKA').sum()), LKB=int(ok(s1, 'LKB').sum()),
                                  CF=int((ok(s1, 'LKA') & ok(s1, 'LKB') & ok(s1m, 'LKA') & ok(s1m, 'LKB')).sum()),
                                  LKA_answer_changes_plus_vs_minus=int(sum(a != b for a, b in zip(a_p, a_m))),
                                  LKA_classes=dict(collections.Counter(r['cls'] for r in s1['recs']['LKA'])),
                                  PREV_classes=dict(collections.Counter(r['cls'] for r in s1['recs']['PREV'])) if 'PREV' in s1['recs'] else None,
                                  minus_COPY=int(ok(s1m, 'COPY').sum()), minus_LK=int((ok(s1m, 'LKA') & ok(s1m, 'LKB')).sum()))
    for c in ('unedited', 'refill', 'true_plus', 'true_minus', 'oracle_minus1'):
        key = f'{d}/control/{c}'
        if key in run:
            R = run[key]['recs']; okc = lambda t: np.array([r['ok'] for r in R[t]], bool)
            res['controls'][c] = dict(n=len(R['COPY']), COPY=int(okc('COPY').sum()), LK=int((okc('LKA') & okc('LKB')).sum()), PREV=int(okc('PREV').sum()), NEXT=int(okc('NEXT').sum()))
    # paired Delta M1 (S-RRR-(N-1) minus C1, per seed; locked parser and strict sensitivity), two-level bootstrap as locked
    a = run[f'{d}/SRRR{N - 1}/plus']['steps'][0]; dl = {}
    for strict in (False, True):
        ds = [m(a, strict).astype(float) - m(run[f'{d}/C1_s{s}/plus']['steps'][0], strict).astype(float) for s in seeds]
        dl['strict' if strict else 'locked_parser'] = boot2(ds)
    res['delta_M1'] = dl
    lockd = vd['domains'][d]['hypotheses']['A1'] if d in vd.get('domains', {}) else None
    if lockd: res['regression_A1'] = dict(locked_mean=lockd['boot']['mean'], locked_ci=lockd['boot']['ci95'], recomputed=dl['locked_parser'],
                                          equal=abs(lockd['boot']['mean'] - dl['locked_parser']['mean']) < 1e-12 and np.allclose(lockd['boot']['ci95'], dl['locked_parser']['ci95']))
    # post hoc counterexample (weekday only, as specified; month given for completeness)
    om = np.ones(len(oracle['start']), bool)
    for s in oracle['steps']: om &= m(s)
    ce = {}
    for sd in seeds:
        c = run[f'{d}/C3U4_s{sd}/plus']; st = c['steps']; rr = np.ones(len(c['start']), bool)
        for s in st: rr &= ok(s, 'COPY')
        lk1 = ok(st[0], 'LKA') & ok(st[0], 'LKB'); E = om & rr & lk1
        later_bad = np.zeros(len(c['start']), bool); first = np.full(len(c['start']), -1)
        for k, s in enumerate(st[1:], 2):
            bad = ~(ok(s, 'LKA') & ok(s, 'LKB')); first[(first < 0) & bad] = k; later_bad |= bad
        ce[f's{sd}'] = dict(n=len(c['start']), oracle_all_steps=int(om.sum()), and_R2N=int((om & rr).sum()), E=int(E.sum()), E_and_F=int((E & later_bad).sum()),
                            F_all=int(later_bad.sum()), R2N_unfiltered=int(rr.sum()), Mbar2N_unfiltered=curves(c)['steps'][-1]['Mbar'],
                            first_error_step=dict(collections.Counter(int(x) for x in first[E & later_bad])),
                            example_worlds=[c['world_ids'][i] for i in np.where(E & later_bad)[0][:3].tolist()],
                            example_success=[c['world_ids'][i] for i in np.where(E & ~later_bad)[0][:2].tolist()])
    res['counterexample_post_hoc'] = ce
    return res


def tuesday():
    """E1b scoring audit: S-RRR-6 PREV errors on the old confirmation set (answers only; the texts were not kept) and on confirm29 (texts)."""
    out = {}
    u = read(f'{R27}/e1_run_qwen3_32b.json.gz')['weekday/SRRR6/plus']; errs = collections.Counter(); ans = collections.Counter(); n = 0
    for k in range(len(u['prev'])):
        for w, a in enumerate(u['prev'][k]):
            st = u['states'][k][w]; n += 1
            if a != (st - 1) % 7: errs[st] += 1; ans[a] += 1
    out['old_confirm'] = dict(records=n, errors=sum(errs.values()), errors_by_edited_state=dict(errs), parsed_answer_of_errors=dict(ans), texts_kept=False)
    r = read(f'{R29}/a29_run_qwen3_32b.json.gz')['weekday/SRRR6/plus']; errs = collections.Counter(); cls = collections.Counter(); n = 0; ex = {}
    for k, s in enumerate(r['steps']):
        for w, rec in enumerate(s['recs']['PREV']):
            n += 1
            if rec['ok']: continue
            st = s['states'][w]; errs[st] += 1; t = rec['text']; words = re.findall(r'[a-z]+', t.lower()); dw = [x for x in words if x in DAYS]
            last = DAYS.index(dw[-1]) if dw else None; ended = bool(re.search(r'[.!?]\**\s*$', t))
            c = ('last_day_word_correct' if last == (st - 1) % 7 else 'last_day_word_other') if ended else 'truncated'
            cls[c] += 1; ex.setdefault(c, t)
    out['confirm29'] = dict(records=n, errors=sum(errs.values()), errors_by_edited_state=dict(errs), classes=dict(cls), examples=ex,
                            note='last_day_word_correct: the output ends (sentence-final punctuation) and its last day word is the right answer; '
                                 'truncated: no sentence-final punctuation within the 16-token limit')
    # alternative scoring (post hoc sensitivity): last day word of the output, for every S-RRR-6 PREV record on confirm29
    good = np.ones(len(r['start']), bool); first = None
    for k, s in enumerate(r['steps']):
        v = []
        for w, rec in enumerate(s['recs']['PREV']):
            dw = [x for x in re.findall(r'[a-z]+', rec['text'].lower()) if x in DAYS]; v.append(bool(dw) and DAYS.index(dw[-1]) == (s['states'][w] - 1) % 7)
        v = np.array(v); good &= v
        if k == 0: first = int(v.sum())
    out['confirm29_last_word'] = dict(U1=first, Ubar2N=int(good.sum()), n=len(r['start']))
    good = np.ones(len(r['start']), bool)
    for s in r['steps']: good &= np.array([rec['ok'] for rec in s['recs']['PREV']])
    out['confirm29_locked_parser'] = dict(U1=int(sum(rec['ok'] for rec in r['steps'][0]['recs']['PREV'])), Ubar2N=int(good.sum()), n=len(r['start']))
    return out


def b_unit():
    """the 2 x 2 (round 29 unit B, Gemma 2 2B weekday, layer 10): per arm and seed, trajectory counts at 2N on the plus path."""
    run = read(f'{R29}/a29_run_b29.json.gz'); out = {}
    for key, rec in run.items():
        d, name, op = key.split('/')
        if op != 'plus': continue
        c = curves(rec); out[name] = dict(n=c['n'], J2N=c['steps'][-1]['J'], R2N=c['steps'][-1]['R'], R2=c['steps'][1]['R'], PREV1=c['steps'][0]['PREV'],
                                          NEXT1=c['steps'][0]['NEXT'], LK1=c['steps'][0]['LK'], Mbar2N=c['steps'][-1]['Mbar'], curve=c['steps'])
    return out


def main():
    require_slurm(); res = dict(cells={}, notes=__doc__)
    for tag, (f, doms, seeds, layer) in RUNS.items():
        run = read(f); vd = read(VERD[tag])
        for d in doms:
            res['cells'][f'{tag}/{d}'] = cell(run, d, seeds, vd) | dict(layer=layer, seeds=list(seeds), source=f, source_sha256=sha(f))
            print('r29_audit', tag, d, {k: (v['M1'], v['M1_strict'], v['COPY']) for k, v in res['cells'][f'{tag}/{d}']['step1'].items()}, flush=True)
    g = read(f'{R29}/a29_gate_gemma.json')['domains']
    res['gemma_L10_gate'] = {d: dict(oracle=g[d]['gate']['oracle'], unedited=g[d]['gate']['unedited'], lk_classes_oracle=g[d]['classes']['oracle'].get('LKA'),
                                     sweep={l: v['rates'] for l, v in g[d]['sweep']['by_layer'].items()}, l_prime=g[d]['l_prime']) for d in g}
    res['tuesday'] = tuesday(); res['B'] = b_unit()
    print('r29_audit tuesday', json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'examples'} for k, v in res['tuesday'].items()}), flush=True)
    for k, v in res['cells'].items():
        if 'regression_A1' in v: print('r29_audit regression A1', k, v['regression_A1']['equal'], flush=True)
        print('r29_audit counterexample', k, {s: (c['E_and_F'], c['E']) for s, c in v['counterexample_post_hoc'].items()}, flush=True)
    (PAPER / 'generated/r29_audit.json').write_text(json.dumps(res, indent=1))
    print('wrote paper/generated/r29_audit.json', flush=True)


if __name__ == '__main__':
    main()
