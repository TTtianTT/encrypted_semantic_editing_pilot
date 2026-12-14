"""Round 19 B55 (LEAD_ROUND19 section 2): seed-level uncertainty of the trained-editor results.
Rows: Table 1 (the 13 rows of table1.tex, both backbones; records as experiments/composability_mechanisms_v9/st.py and, for the C3-U4
minus row, c3u4_minus_v5.py), Table 2 (instr_compact.tex: C1, CV-best, LoReFT-C1, TFcyc, TFinv; R_1, R_2, D; records as st3.py), the
thirteenth round's locked WS units (WSC, WSP, WSD; admitted seeds; plus, minus, alternating R_2N) and the fourteenth round's locked AU and
WL2-ws units (admitted seeds; plus, minus, alternating R_2N).
Per row: the pooled value over (seed, world) records; the value of each seed; the world-cluster interval used in the main text (Table 1:
st.json, Table 2: st3.json, both with the Clopper-Pearson interval over the distinct worlds at 0 or 1 as table1.py / v10_tables.py print it;
v13 / v14 units: the same world-cluster bootstrap, lcore.cluster_boot, 2000, seed 3101, worlds clustered across seeds); and a two-level
interval: resample seeds with replacement, then worlds with replacement within each drawn seed, pooled mean over the drawn records, 2000
resamples, numpy default_rng(3101), 95% quantiles. Where every seed is exactly 0 (or every seed exactly 1) the interval is the Clopper-Pearson
interval over the distinct worlds (rule 11) and the row says 'every seed'. A row with only per-seed values recorded would resample seeds
only (dagger); every row here has per-world records. The 'seed' level is the editor seed; for the latent-agreement row (records = (world,
L cell)) it is the editor seed of the cell (closed-form operators count as one unit each).
Per-world records come from the gitignored shards of the main checkout (as c3u4_minus_v5.py); st.py, st3.py and lcore.py are imported
from the main checkout's experiments/composability_mechanisms_v9 so that their shard paths resolve there.
Writes generated/seed_ci.json and generated/tables/seed_ci.tex (a longtable since round 20 B64, tab:seed-ci); records the inputs in generated/tables/manifest.json."""
import subprocess
import sys
from collections import defaultdict
import numpy as np
from scipy.stats import beta as _beta
from common import *

MAIN = Path(subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()).parent
sys.path.insert(0, str(MAIN / 'experiments/composability_mechanisms_v9'))
import st as ST            # noqa: E402  (main checkout: shards resolve there)
import st3 as ST3          # noqa: E402
import lcore               # noqa: E402

BB = ('bart', 't5'); BBN = {'bart': 'BART', 't5': 'T5Gemma'}
STJ, ST3J = 'experiments/composability_mechanisms_v9/results/st.json', 'experiments/composability_mechanisms_v9/results/st3.json'
WS13 = {bb: f'experiments/composability_mechanisms_v12/results/ws13_{bb}.json' for bb in BB}
AU14 = {bb: f'experiments/composability_mechanisms_v13/results/au_{bb}.json' for bb in BB}
WL14 = {bb: f'experiments/composability_mechanisms_v13/results/wl2_{bb}.json' for bb in BB}
SH13, SH14 = MAIN / 'experiments/composability_mechanisms_v12/results/shards', MAIN / 'experiments/composability_mechanisms_v13/results/shards'
NS = {'weekday': 7, 'month': 12, 'hour': 12}
REPS, SEED = 2000, 3101
CAP = ('Seed-level uncertainty of the trained-editor results. For each row: the pooled value over (seed, world) units, the value of each seed, '
       'the world-cluster interval used in the main text, and a two-level interval that resamples seeds and then worlds within each seed (2000 '
       'resamples). Where every seed is exactly 0 or 1 the interval is the exact Clopper--Pearson interval over the distinct worlds; $\\dagger$: '
       'only per-seed values were recorded, so only seeds are resampled. Table 1 (L1): the fifth round\'s locked latent-prediction statistic and '
       'the naive prediction on the same records; the world-cluster interval is the one at the lock, Table~\\ref{tab:table1} prints the two-level '
       'interval, whose units are the cells\' operators (a trained editor\'s seed or one closed-form operator).')


def cp(k, n): return [0.0 if k == 0 else float(_beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(.975, k + 1, n - k))]


def two_level(recs):
    """recs: list of (seed, world, value). 95% interval of the pooled mean, resampling seeds and then worlds within each seed."""
    by = defaultdict(lambda: defaultdict(list))
    for s, w, v in recs: by[s][w].append(float(v))
    S = sorted(by); ws = [(np.array([sum(by[s][w]) for w in sorted(by[s])]), np.array([len(by[s][w]) for w in sorted(by[s])], float)) for s in S]
    rng = np.random.default_rng(SEED); out = np.empty(REPS)
    for b in range(REPS):
        num = den = 0.0
        for j in rng.integers(len(S), size=len(S)):
            x, c = ws[j]; d = rng.integers(len(x), size=len(x)); num += x[d].sum(); den += c[d].sum()
        out[b] = num / den
    return np.quantile(out, [.025, .975]).tolist()


def world_cluster(recs):
    wid = [w for _, w, _ in recs]; val = np.array([float(v) for _, _, v in recs])[:, None]
    _, rm = lcore.cluster_boot(wid, val, reps=REPS, seed=SEED); return np.quantile(rm[:, 0], [.025, .975]).tolist()


def summarise(recs, main_ci=None, main_value=None):
    """pooled value, per-seed values, world interval (main text's if given), two-level interval; boundary rule."""
    val = np.array([float(v) for _, _, v in recs]); pooled = float(val.mean()); W = len({w for _, w, _ in recs})
    seeds = defaultdict(list)
    for s, _, v in recs: seeds[s].append(float(v))
    sv = {s: float(np.mean(v)) for s, v in sorted(seeds.items())}
    if main_value is not None: assert abs(main_value - pooled) < 1e-9, ('pooled value differs from the main text', main_value, pooled)
    every = pooled in (0.0, 1.0)                     # every seed exactly 0, or every seed exactly 1
    if every:
        ci = cp(round(pooled * W), W); wci, sci = ci, ci; how = 'Clopper-Pearson over the distinct worlds (every seed)'
    else:
        wci = main_ci if main_ci is not None else world_cluster(recs); sci = two_level(recs); how = 'world-cluster bootstrap / seed-then-world bootstrap'
    return dict(pooled=pooled, n_records=len(val), worlds=W, seeds=len(sv), seed_values=sv, world_ci=wci, seed_ci=sci, every_seed_boundary=every,
                interval=how, seed_only=False)


def t1_rows():
    """Table 1 (st.py's rows, the C3-U4 minus row as c3u4_minus_v5.py): per (row, backbone) the (seed, world, value) records."""
    stj = read(STJ); out = []
    LAB = [('RRR16_R1', 'closed-form RRR-16', '$R_1$'), ('RRR16_R2N', 'closed-form RRR-16', 'plus $\\Rk{2N}$'), ('C1_R1', 'C1', '$R_1$'),
           ('C1_R2N', 'C1', 'plus $\\Rk{2N}$'), ('C1U4_R2N', 'C1-U4', 'plus $\\Rk{2N}$'), ('C3U4_R2N', 'C3-U4', 'plus $\\Rk{2N}$'),
           ('C3U4_minus_R2N', 'C3-U4', 'minus $\\Rk{2N}$'), ('F1_plus_R2N', 'frozen $F\\{1\\}$', 'plus $\\Rk{2N}$'), ('F1_alt_R2N', 'frozen $F\\{1\\}$', 'alt. $\\Rk{2N}$'),
           ('latent_agreement', 'latent prediction', 'agreement'), ('B1a_R1', 'constant vector', '$R_1$'), ('B1c_R2N', 'readout-indexed steering', 'plus $\\Rk{2N}$'),
           ('LoReFTC1_R2', 'LoReFT-C1', '$\\Rk{2}$')]
    for bb in BB:
        c1 = 'C1v1' if bb == 'bart' else 'C1v3'; u1 = 'C1U4v4' if bb == 'bart' else 'C1U4n'; u3 = 'C3U4v4' if bb == 'bart' else 'C3U4n'
        sd = lambda m: [f'{m}_s{s}' for s in (ST.S3 if not m.endswith('n') or bb == 'bart' else (42, 43))]
        spec = {'RRR16_R1': ('v5', 'month', ['F_empty'], 'plus', 1), 'RRR16_R2N': ('v5', 'month', ['F_empty'], 'plus', 24),
                'C1_R1': ('v5', 'month', sd(c1), 'plus', 1), 'C1_R2N': ('v5', 'month', sd(c1), 'plus', 24), 'C1U4_R2N': ('v5', 'month', sd(u1), 'plus', 24),
                'C3U4_R2N': ('v5', 'month', sd(u3), 'plus', 24), 'C3U4_minus_R2N': ('v5', 'month', sd(u3), 'minus', 24),
                'F1_plus_R2N': ('v5', 'month', ['F_{1}'], 'plus', 24), 'F1_alt_R2N': ('v5', 'month', ['F_{1}'], 'alt', 24),
                'B1a_R1': ('v9', 'month', ['B1a'], 'plus', 1), 'B1c_R2N': ('v9', 'month', ['B1c'], 'plus', 24),
                'LoReFTC1_R2': ('v9', 'month', [f'LoReFTC1_s{s}' for s in (45, 46, 47)], 'plus', 2)}          # st.py main(), verbatim
        for key, ed, q in LAB:
            if key == 'latent_agreement':
                recs = []
                for ck, c in read(ST.V['v5'] / 'results/predictions.json')['L']['cells'].items():
                    if c['family'] == 'CE' or not ck.startswith(f'L/{bb}/'): continue
                    _, _, d, method, path = ck.split('/'); rs = ST.recs('v5', bb, d, method, path)
                    if not rs or 'argmax_full' not in rs[0]: continue
                    import sym5_semantics as S5
                    for w, x in lcore.world_table(rs, 2 * len(S5.states(d))).items(): recs.append((method, f'{d}/{w}', float(x['pred'] == x['obs'])))
                main = stj[bb][key]
            else:
                r, d, ms, p, k = spec[key]; recs = []
                for m in ms:
                    for w, v in ST.per_world(ST.recs(r, bb, d, m, p), k).items(): recs.append((m, w, v))
                main = stj[bb].get(key)
            if not recs: continue
            mci = None if main is None else main['ci95']; mval = None if main is None else main['value']
            if key == 'C3U4_minus_R2N':
                mval = None
                c3 = read('paper/generated/c3u4_minus_v5.json')
            out.append(dict(source='Table 1', editor=ed, backbone=bb, domain='month', path=q, **summarise(recs, mci, mval)))
            if key == 'C3U4_minus_R2N':                  # the main text's interval for this row: the ledger's (c3u4_minus_v5.json)
                row = c3['rows'][bb]; assert abs(row['value'] - out[-1]['pooled']) < 1e-9
                if not out[-1]['every_seed_boundary']: out[-1]['world_ci'] = row['ci95']
    return out


def t2_rows():
    """Table 2 (instr_compact.tex): C1, CV-best, LoReFT-C1, TFcyc, TFinv; R_1, R_2, D (st3.py records)."""
    s3j = read(ST3J)['rows']; p9 = read(ST3.V9 / 'results/predictions.json')['B']; p10 = read(ST3.ROOT / 'results/predictions.json'); out = []
    NAME = {'C1': 'C1', 'CVbest': 'CV-best', 'LoReFTC1': 'LoReFT-C1', 'TFcyc': 'TFcyc', 'TFinv': 'TFinv'}
    for bb in BB:
        s9, s10 = ST3.sims(ST3.V9, 'sim9', bb), ST3.sims(ST3.ROOT, 'sim10', bb)
        def v9row(unit, stem, seeds_of):
            acc = defaultdict(list)
            for d in ST3.DOM:
                if d not in p9[bb] or not seeds_of(p9[bb][d]): continue
                for s in seeds_of(p9[bb][d]):
                    for m, v in ST3.collect(ST3.V9, s9, unit, bb, d, f'{stem}_{s}', ('plus',), 2 * ST3.N_[d]).items(): acc[m] += [(s, f'{d}/{w}', x) for w, x, _ in v]
            return acc
        def v10row(unitkey, pick, simunit):
            acc = defaultdict(list)
            for key, rec in p10[unitkey].items():
                if not key.startswith(bb + '/') or not pick(key): continue
                d, v = key.split('/')[1], key.split('/')[2]
                for s, x in rec['seeds'].items():
                    if unitkey == 'TF' and not x['admitted']: continue
                    for m, vv in ST3.collect(ST3.ROOT, s10, simunit, bb, d, f'{v}_{s}', ('plus', 'minus'), 2 * ST3.N_[d]).items(): acc[m] += [(s, f'{d}/{w}', z) for w, z, _ in vv]
            return acc
        spec = {'C1': lambda: v9row('S', 'C1', lambda c: [s for s in c.get('S', {}).get('C1', {}).get('seeds', {})]),
                'CVbest': lambda: v10row('CVbest', lambda k: True, 'CVbest'),
                'LoReFTC1': lambda: v9row('B2', 'LoReFTC1', lambda c: list(c['B2']['LoReFTC1']['seeds'])),
                'TFcyc': lambda: v10row('TF', lambda k: k.endswith('/TFcyc'), 'TF'), 'TFinv': lambda: v10row('TF', lambda k: k.endswith('/TFinv'), 'TF')}
        for name, fn in spec.items():
            acc = fn()
            for m, q in (('R1', '$R_1$'), ('R2', '$\\Rk{2}$'), ('D', '$D$')):
                main = s3j[f'{bb}/{name}'][m]; boundary = main['interval'].startswith('Clopper')
                out.append(dict(source='Table 2', editor=NAME[name], backbone=bb, domain='weekday, month', path=q,
                                **summarise(acc[m], None if boundary else main['ci95'], main['value'])))
    return out


def shard_world(sh, bb, d, key, path, k):
    recs = {}
    for f in sorted(sh.glob(f'chain_{bb}_{d}_natural_{key}_{path}_[0-9][0-9][0-9].jsonl')):
        for line in f.read_text().split('\n'):
            if line.strip():
                r = json.loads(line)
                if r['step'] == k: recs[r['world_id']] = float(r['trajectory_success'])
    return recs


def locked_rows():
    out = []
    for bb in BB:
        E = read(WS13[bb])['editors']
        for obj, d, unit in (('WS-C3U4', 'month', 'WSC'), ('WS-PCU4', 'month', 'WSP'), ('WS-C1', 'weekday', 'WSD'), ('WS-C3U4', 'weekday', 'WSD')):
            ks = [k for k, e in E.items() if e['objective'] == obj and e['domain'] == d and e['admitted']]
            for p in ('plus', 'minus', 'alt'):
                recs = [(k, w, v) for k in ks for w, v in shard_world(SH13, bb, d, k, p, 2 * NS[d]).items()]
                for k in ks: assert abs(np.mean([v for kk, _, v in recs if kk == k]) - E[k]['chains'][p]['R2N']) < 1e-9, (bb, k, p)
                out.append(dict(source=f'v13 {unit}', editor=obj[3:], backbone=bb, domain=d, path=f'{p} $\\Rk{{2N}}$', **summarise(recs)))
        for src, F in (('v14 AU', AU14), ('v14 WL2-ws', WL14)):
            E = read(F[bb])['editors']; ks = [k for k, e in E.items() if e['admitted'] and (src == 'v14 AU' or k.startswith('WL2-ws'))]
            d = E[ks[0]]['domain'] if src == 'v14 AU' else 'month'
            for p in ('plus', 'minus', 'alt'):
                recs = [(k, w, v) for k in ks for w, v in shard_world(SH14, bb, d, k, p, 2 * NS[d]).items()]
                for k in ks: assert abs(np.mean([v for kk, _, v in recs if kk == k]) - E[k]['chains'][p]['R2N']) < 1e-9, (bb, k, p)
                out.append(dict(source=src, editor=src.split()[1], backbone=bb, domain=d, path=f'{p} $\\Rk{{2N}}$', **summarise(recs)))
    return out


L1J = 'paper/generated/latent_l1_v5.json'


def l1_rows():
    """Round 28 B103: the fifth round's locked L1 statistic (Table 1's latent and naive agreement rows, latent_l1_v5.py): the world-cluster
    interval of the lock, which Table 1 printed until round 27, beside the two-level interval Table 1 prints now (units: the cells' operators)."""
    out = []
    for bb in BB:
        x = read(L1J)['per_backbone'][bb]; t = x['two_level']
        for k, lab in (('latent', 'latent prediction (locked L1)'), ('naive', 'naive step-1 prediction (locked L1)')):
            out.append(dict(source='Table 1 (L1)', editor=lab, backbone=bb, domain='all', path='agreement', seeds=t['units'], pooled=x[k], seed_values=t[f'unit_{k}'],
                            world_ci=x[f'{k}_ci95'], seed_ci=t[k], every_seed_boundary=False, seed_only=False))
    return out


def f2(v): return pnum(v)


def psv(sv):
    """per-seed values; more than 5 units (the latent-agreement rows, units = editor seeds of the L cells): their range and count"""
    v = list(sv.values())
    return ', '.join(f2(x) for x in v) if len(v) <= 5 else f'{f2(min(v))}--{f2(max(v))} ({len(v)} units)'


def ci(x): return f'[{pnum(x[0], 3) if 0 < x[0] < 1 else pnum(x[0])}, {pnum(x[1], 3) if 0 < x[1] < 1 else pnum(x[1])}]'


def main():
    require_slurm()
    rows = t1_rows() + l1_rows() + t2_rows() + locked_rows()
    (PAPER / 'generated/seed_ci.json').write_text(json.dumps(dict(note=__doc__, reps=REPS, seed=SEED, rows=rows), indent=1) + '\n')
    # round 20 B64: a longtable (breaks across pages; the same rows and columns as the float of round 19)
    HEAD = 'source & editor & backbone & domain & path & seeds & pooled & per seed & world-cluster & seed, then world \\\\'
    L = ['% generated by paper/scripts/seed_ci.py; do not edit', '{\\tiny\\setlength{\\tabcolsep}{2pt}', '\\begin{longtable}{llllp{0.11\\linewidth}rlp{0.16\\linewidth}ll}',
         f'\\caption{{{CAP}}}\\label{{tab:seed-ci}} \\\\', '\\toprule', HEAD, '\\midrule \\endfirsthead', '\\toprule', HEAD, '\\midrule \\endhead',
         '\\bottomrule \\endlastfoot']
    last = None
    for r in rows:
        if last is not None and r['source'] != last: L.append('\\addlinespace')
        last = r['source']; ev = ' (every seed)' if r['every_seed_boundary'] else ''
        L.append(' & '.join([r['source'], r['editor'], BBN[r['backbone']], r['domain'], r['path'], str(r['seeds']), f2(r['pooled']),
                             psv(r['seed_values']), ci(r['world_ci']) + ev, ci(r['seed_ci']) + ('$^\\dagger$' if r['seed_only'] else '')]) + ' \\\\')
    L += ['\\end{longtable}}']
    (PAPER / 'generated/tables/seed_ci.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['seed_ci'] = dict(script='paper/scripts/seed_ci.py', inputs={f: sha(f) for f in [STJ, ST3J, *WS13.values(), *AU14.values(), *WL14.values(), 'paper/generated/c3u4_minus_v5.json', L1J]})
    m.write_text(json.dumps(man, indent=1))
    print('seed_ci rows', len(rows), 'by source', {s: sum(1 for r in rows if r['source'] == s) for s in dict.fromkeys(r['source'] for r in rows)},
          'every-seed boundary', sum(r['every_seed_boundary'] for r in rows), flush=True)


if __name__ == '__main__':
    main()
