"""Unit D (PLAN.md section 5; post hoc re-analysis of existing records, no locked verdict changes). CPU only.
D1: round-27 E1 Gemma records (results/e1_run_gemma.json.gz): per step COPY / PREV / NEXT and J_k (all three correct at every step 1..k);
    regression targets of the round-29 brief recomputed from the raw per-world records.
D2: v13 LC (one-way chains to 4N, composability_mechanisms_v12/results/lc_<bb>.json) paired with v14 LC2a (alternating chains to 4N,
    composability_mechanisms_v13/results/lc2a_<bb>.json) on the unit key (backbone, domain, editor, seed); configurations whose plus,
    minus and alternating R_2N are all >= 0.90; R_4N per path; per domain; threshold sensitivity. -> results/d29.json"""
import gzip
from collections import Counter, defaultdict
from lib29 import *

PASS, FAIL = .90, .20


def word3(x): return 'pass' if x >= PASS else 'fail' if x <= FAIL else 'intermediate'


def d1():
    run = json.load(gzip.open(R27 / 'results/e1_run_gemma.json.gz', 'rt')); out = {}
    for key, rec in run.items():
        d, name, op = key.split('/'); N = len(S.states(d)); W = len(rec['world_ids']); T = len(rec['copy_ok'])
        jt = [True] * W; per = []
        for k in range(T):
            st = rec['states'][k]; c = rec['copy_ok'][k]; p = [a == lib27d.pred_of(d, s) for a, s in zip(rec['prev'][k], st)]
            n = [a == S.advance(d, s, 'plus') for a, s in zip(rec['next'][k], st)]; jt = [j and a and b and e for j, a, b, e in zip(jt, c, p, n)]
            echo_both = [a == s and b == s for a, b, s in zip(rec['prev'][k], rec['next'][k], st)]
            per.append(dict(k=k + 1, COPY=sum(c), PREV=sum(p), NEXT=sum(n), J=sum(jt), echo_both=sum(echo_both), n=W))
        out[key] = per
    agg = lambda d, pref, op, k, m: sum(out[f'{d}/{c}/{op}'][k - 1][m] for c in sorted({kk.split('/')[1] for kk in out if kk.startswith(f'{d}/{pref}')}) if f'{d}/{c}/{op}' in out)
    n_ = lambda d, pref, op: sum(out[f'{d}/{c}/{op}'][0]['n'] for c in sorted({kk.split('/')[1] for kk in out if kk.startswith(f'{d}/{pref}')}) if f'{d}/{c}/{op}' in out)
    reg = {}
    for d in ('weekday', 'month'):
        N = len(S.states(d)); T = 2 * N
        reg[d] = dict(C1_COPY1=(agg(d, 'C1_s', 'plus', 1, 'COPY'), n_(d, 'C1_s', 'plus')), C1_PREV1=(agg(d, 'C1_s', 'plus', 1, 'PREV'), n_(d, 'C1_s', 'plus')),
                      C1_NEXT1=(agg(d, 'C1_s', 'plus', 1, 'NEXT'), n_(d, 'C1_s', 'plus')), C1_echo_both1=(agg(d, 'C1_s', 'plus', 1, 'echo_both'), n_(d, 'C1_s', 'plus')),
                      **{f'SRRR{N - 2}_J{T}': (out[f'{d}/SRRR{N - 2}/plus'][-1]['J'], out[f'{d}/SRRR{N - 2}/plus'][-1]['n']),
                         f'SRRR{N - 1}_J{T}': (out[f'{d}/SRRR{N - 1}/plus'][-1]['J'], out[f'{d}/SRRR{N - 1}/plus'][-1]['n']),
                         f'C3U4_J{T}': (agg(d, 'C3U4_s', 'plus', T, 'J'), n_(d, 'C3U4_s', 'plus')), f'C1P_J{T}': (agg(d, 'C1P_s', 'plus', T, 'J'), n_(d, 'C1P_s', 'plus'))})
    target = dict(C1_COPY1=(480, 480), C1_PREV1=(0, 480), C1_NEXT1=(0, 480), C1_echo_both1=(458, 480), SRRR10_J24=(0, 160), C3U4_J24=(322, 480), SRRR11_J24=(152, 160))
    check = {k: dict(recomputed=list(reg['month'][k]), brief=list(v), equal=list(reg['month'][k]) == list(v)) for k, v in target.items()}
    return dict(per_cell=out, regression=reg, check_month_plus=check, all_equal=all(c['equal'] for c in check.values()))


def d2(bbs=('bart', 't5')):
    res = {}
    for bb in bbs:
        lc = read(EXP / f'composability_mechanisms_v12/results/lc_{bb}.json')['units']; la = read(EXP / f'composability_mechanisms_v13/results/lc2a_{bb}.json')['units']
        cfg = defaultdict(dict)
        for k, u in lc.items():
            base, path = k.replace("/", "_").rsplit("_", 1); cfg[base][path] = dict(R2N=u['R2N_redecoded'], R4N=u['R_T'], domain=u['domain'], family=u['family'], n=u['n'], split=u.get('split'))
        for k, u in la.items():
            base, path = k.replace("/", "_").rsplit("_", 1); cfg[base]['alt'] = dict(R2N=u['R_2N'], R4N=u['R_4N'], domain=u['domain'], family=u['family'], n=u['n'], split=u.get('split'))
        full = {b: c for b, c in cfg.items() if all(p in c for p in ('plus', 'minus', 'alt'))}
        fam = "--trained-only" not in sys.argv
        sel = {b: c for b, c in full.items() if all(c[p]['R2N'] >= PASS for p in ('plus', 'minus', 'alt'))}
        cnt = lambda S_, p, th=PASS: sum(1 for c in S_.values() if c[p]['R4N'] >= th)
        both = {b: c for b, c in sel.items() if c['plus']['R4N'] >= PASS and c['minus']['R4N'] >= PASS}
        bydom = defaultdict(lambda: dict(n=0, plus=0, minus=0, alt=0, both_oneway=0, both_oneway_alt_below=0))
        for b, c in sel.items():
            x = bydom[c['plus']['domain']]; x['n'] += 1
            for p in ('plus', 'minus', 'alt'): x[p] += c[p]['R4N'] >= PASS
            if b in both: x['both_oneway'] += 1; x['both_oneway_alt_below'] += c['alt']['R4N'] < PASS
        sens = {}
        for th in (.80, .85, .90, .95):
            s2 = {b: c for b, c in full.items() if all(c[p]['R2N'] >= th for p in ('plus', 'minus', 'alt'))}
            b2 = {b: c for b, c in s2.items() if c['plus']['R4N'] >= th and c['minus']['R4N'] >= th}
            sens[str(th)] = dict(n=len(s2), plus=cnt(s2, 'plus', th), minus=cnt(s2, 'minus', th), alt=cnt(s2, 'alt', th), both_oneway=len(b2),
                                 both_oneway_alt_below=sum(1 for c in b2.values() if c['alt']['R4N'] < th))
        words = {p: dict(Counter(word3(c[p]['R4N']) for c in sel.values())) for p in ('plus', 'minus', 'alt')}
        res[bb] = dict(configs_with_all_three_paths=len(full), selected=len(sel), plus_4N=cnt(sel, 'plus'), minus_4N=cnt(sel, 'minus'), alt_4N=cnt(sel, 'alt'),
                       both_oneway_4N=len(both), both_oneway_alt_below=sum(1 for c in both.values() if c['alt']['R4N'] < PASS), by_domain=dict(bydom),
                       by_family={f: dict(n=sum(1 for c in sel.values() if c['plus']['family'] == f), alt_4N=sum(1 for c in sel.values() if c['plus']['family'] == f and c['alt']['R4N'] >= PASS))
                                  for f in sorted({c['plus']['family'] for c in sel.values()})},
                       words_4N=words, sensitivity=sens, splits=sorted({str(c[p].get('split')) for c in sel.values() for p in c}),
                       units={b: {p: c[p] for p in ('plus', 'minus', 'alt')} for b, c in sorted(sel.items())})
    res['brief'] = dict(bart=dict(selected=60, plus_4N=51, minus_4N=54, alt_4N=19, both_oneway_4N=48, both_oneway_alt_below=29))
    tr = {b: c for b, c in res["bart"]["units"].items() if c["plus"]["family"] == "state-supervised"}
    both = {b: c for b, c in tr.items() if c["plus"]["R4N"] >= PASS and c["minus"]["R4N"] >= PASS}
    res["bart_trained"] = dict(selected=len(tr), plus_4N=sum(c["plus"]["R4N"] >= PASS for c in tr.values()), minus_4N=sum(c["minus"]["R4N"] >= PASS for c in tr.values()),
                               alt_4N=sum(c["alt"]["R4N"] >= PASS for c in tr.values()), both_oneway_4N=len(both), both_oneway_alt_below=sum(c["alt"]["R4N"] < PASS for c in both.values()))
    res["check_bart"] = {k: dict(recomputed=res["bart_trained"][k], brief=v, equal=res["bart_trained"][k] == v) for k, v in res["brief"]["bart"].items()}
    res["note"] = "the brief counts the trained (state-supervised) BART editors (60); the closed-form units (S-RRR-(N-1), RRR-16) add 8 BART and 8 T5Gemma configurations"
    return res


def main():
    require_slurm(); t0 = time.time(); out = dict(post_hoc=True, note='post hoc re-analysis (PLAN 5); no locked verdict changes', D1=d1(), D2=d2())
    out['D1_inputs_sha256'] = sha(R27 / 'results/e1_run_gemma.json.gz'); out['seconds'] = time.time() - t0; dump(R29 / 'results/d29.json', out)
    print('D29 D1 all_equal', out['D1']['all_equal'], json.dumps(out['D1']['check_month_plus']), flush=True)
    print('D29 D2', json.dumps(out['D2']['check_bart']), json.dumps({bb: {k: out['D2'][bb][k] for k in ('selected', 'plus_4N', 'minus_4N', 'alt_4N', 'both_oneway_4N', 'both_oneway_alt_below')} for bb in ('bart', 't5')}), flush=True)


if __name__ == '__main__':
    main()
