"""v12 MP inventory (CPU; PLAN v12 MP 'clean-up', descriptive; before the lock: results files only).
Every state-supervised editor cell of the locked records (one-step C3 and its variants, P2 probes-with-state, C3-U4 of every round,
slot-only SC3-U4, LoReFT-C3U4, ORD C3-U4, 9B-9B C3-U4, the decoder-only C3-U4, the CONS single-attribute C3-U4, DR exploratory) with
whether its one-way minus chain was decoded and, if so, the decoded R at the chain's last step (2N for the cyclic domains; R_6 for the
binding / ordinal chains) and the number of worlds.
Rule 10: only decoded fields are read (R_t / R_k columns of chains.csv, trajectory_success of the shards, obs_rate / R2N_minus of the
results files); the latent_readout_correct column and every latent prediction field are not read (csv columns are selected by index,
JSON records through a whitelist).
Output: results/mp_inventory.json and results/mp_inventory.md (table for the lead)."""
import csv
import glob
import gzip
import json
import os
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXP = ROOT.parent
STATE = re.compile(r'^(C3|P2|SC3|LoReFTC3|ORDC3|DR_s)')
RND = {'composability_mechanisms_v1': 'v2', 'composability_mechanisms_v2': 'v3', 'composability_mechanisms_v3': 'v4', 'composability_mechanisms_v4': 'v5',
       'composability_mechanisms_v5': 'v6', 'composability_mechanisms_v7': 'v8', 'composability_mechanisms_v8': 'v9', 'composability_mechanisms_v9': 'v10',
       'composability_mechanisms_v10': 'v11'}
SAFE = ('worlds', 'n', 'obs_rate', 'R2N', 'R2N_minus', 'R2N_plus', 'R6_minus', 'R6_plus', 'admitted', 'updates')


def safe(x): return {k: v for k, v in x.items() if k in SAFE and not isinstance(v, (dict, list))}


def seed_of(m):
    q = re.search(r'_s(\d+)$', m); return (m[:q.start()], int(q[1])) if q else (m, None)


def rows_csv(d):
    """chains.csv: only the decoded columns (selected by index)."""
    f = EXP / d / 'results/chains.csv'
    if not f.exists(): return []
    out = defaultdict(dict)
    with open(f) as g:
        r = csv.reader(g); h = next(r)
        tcol, rcol = ('t', 'R_t') if 't' in h else ('k', 'R_k')
        I = {k: h.index(k) for k in ('domain', 'method', 'path', tcol, rcol) if k in h}; ib = h.index('backbone') if 'backbone' in h else None
        im = h.index('map') if 'map' in h else None; inn = h.index('n') if 'n' in h else None
        for row in r:
            m = row[I['method']]
            if not STATE.match(m) or (im is not None and row[im] not in ('natural',)): continue
            p = re.match(r'(plus|minus|alt)', row[I['path']])[1]
            key = (row[ib] if ib is not None else 'bart', row[I['domain']], m)
            out[key].setdefault(p, {})[int(row[I[tcol]])] = (float(row[I[rcol]]), int(row[inn]) if inn is not None else None)
    res = []
    for (bb, dom, m), paths in out.items():
        e, s = seed_of(m); mi = paths.get('minus')
        rec = dict(round=RND[d], source=f'{d}/results/chains.csv', editor=e, backbone=bb, domain=dom, seed=s, paths=sorted(paths))
        if mi:
            t = max(mi); rec.update(minus_decoded=True, t_last=t, R_minus_last=mi[t][0], worlds=mi[t][1])
        else: rec.update(minus_decoded=False)
        res.append(rec)
    return res


def rows_shards(d):
    """Shards (main checkout, gitignored; the round's tar.xz archives hold the same files): trajectory_success at the last step."""
    sh = EXP / d / 'results/shards'
    cells = defaultdict(list)
    for f in sh.glob('chain_*.jsonl'):
        q = re.fullmatch(r'chain_(bart|t5_9b|t5|gemma)_(.+?)_natural_(.+)_(plus|minus|alt)(?:_from_start)?_\d+\.jsonl', f.name)
        if q and STATE.match(q[3]): cells[(q[1], q[2], q[3], q[4])].append(f)
    res = {}
    for (bb, dom, m, p), fs in cells.items():
        last = {}
        for f in fs:
            for line in open(f):
                r = json.loads(line); w = r['world_id']
                if w not in last or r['step'] > last[w][0]: last[w] = (r['step'], float(r['trajectory_success']))
        e, s = seed_of(m); k = (bb, dom, e, s)
        o = res.setdefault(k, dict(round=RND[d], source=f'{d}/results/shards', editor=e, backbone=bb, domain=dom, seed=s, paths=[], minus_decoded=False))
        o['paths'] = sorted(set(o['paths']) | {p})
        if p == 'minus':
            ts = {v[0] for v in last.values()}; t = max(ts)
            o.update(minus_decoded=True, t_last=t, R_minus_last=sum(v[1] for v in last.values() if v[0] == t) / len(last), worlds=len(last), short=len(ts) > 1)
    return list(res.values())


def rows_json():
    out = []
    v8 = json.load(open(EXP / 'composability_mechanisms_v8/results/predictions.json'))
    do = json.load(gzip.open(EXP / 'composability_mechanisms_v8/results/do_run_gemma.json.gz', 'rt'))
    for k in do:
        sp, dom, m, p = k.split('/')
        if STATE.match(m): e, s = seed_of(m); out.append(dict(round='v9', source='composability_mechanisms_v8/results/do_run_gemma.json.gz', editor=e, backbone='gemma-2-2b (decoder-only)',
                                                                   domain=dom, seed=s, split=sp, paths=[p], minus_decoded=False))
    v11 = json.load(open(EXP / 'composability_mechanisms_v10/results/predictions.json'))
    for bb, r in v11['CONS'].items():
        for f in ('C3U4',):
            for s in r['families'][f]['seeds']:
                for att in ('weekday', 'month'):
                    out.append(dict(round='v11', source='composability_mechanisms_v10/results/predictions.json (CONS)', editor=f'CONS single-attribute C3U4 ({att} editor)',
                                    backbone=bb, domain=f'wm ({att} attribute)', seed=int(str(s).lstrip('s')), split='confirm11', paths=['alternating pair (plus)'], minus_decoded=False))
    for bb in ('bart', 't5'):            # v11 DS: the ninth-round C3-U4 seeds, greedy one-way minus (the same editors as the v9 shards)
        ds = json.load(open(EXP / f'composability_mechanisms_v10/results/ds_{bb}.json'))
        for dom in ('weekday', 'month'):
            for k, v in ds.get(dom, {}).items():
                q = re.fullmatch(r'(C3U4v9|C3U4v5)_s(\d+)/greedy/minus', k)
                if q: out.append(dict(round='v11 (DS)', source=f'composability_mechanisms_v10/results/ds_{bb}.json', editor=q[1], backbone=bb, domain=dom, seed=int(q[2]),
                                      paths=['minus'], minus_decoded=True, R_minus_last=v['R'][-1], t_last=len(v['R']), worlds=None, split=v.get('split'), duplicate_of='v9 shards' if q[1] == 'C3U4v9' else 'v5 chains.csv'))
    return out


def main():
    assert os.environ.get('SLURM_JOB_ID'), 'run via srun'
    rows = []
    for d in ('composability_mechanisms_v1', 'composability_mechanisms_v2', 'composability_mechanisms_v3', 'composability_mechanisms_v4', 'composability_mechanisms_v5'):
        rows += rows_csv(d)
    for d in ('composability_mechanisms_v7', 'composability_mechanisms_v8', 'composability_mechanisms_v9', 'composability_mechanisms_v10'):
        rows += rows_shards(d)
    rows += rows_json()
    for r in rows:
        r['status'] = 'exploratory (DR)' if r['editor'] == 'DR' else 'locked record'
        if r.get('duplicate_of'): r['status'] = f"second decode of the same editors ({r['duplicate_of']}; v11 DS, greedy); not a separate cell"
    miss = [r for r in rows if not r['minus_decoded']]
    cells = [r for r in rows if not r.get('duplicate_of')]
    out = dict(rule='rule 10: decoded fields only; no latent readout field read', n_rows=len(rows), n_cells=len(cells), n_cells_decoded=sum(r['minus_decoded'] for r in cells),
               n_missing=len(miss), n_cells_below_090=sum(1 for r in cells if r['minus_decoded'] and r['R_minus_last'] < .9), rows=rows)
    (ROOT / 'results/mp_inventory.json').write_text(json.dumps(out, indent=1))
    L = ['| round | editor | backbone | domain | seed | minus decoded | R (last step) | t | worlds | source |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in sorted(rows, key=lambda r: (int(re.sub(r'\D', '', r['round'].split()[0])), r['editor'], r['backbone'], r['domain'], r['seed'] or 0)):
        L.append(f"| {r['round']} | {r['editor']} | {r['backbone']} | {r['domain']} | {r['seed']} | {'yes' if r['minus_decoded'] else '**no**'} | "
                 f"{'' if not r['minus_decoded'] else format(r['R_minus_last'], '.3f')} | {r.get('t_last', '')} | {r.get('worlds', '')} | {r['source']} |")
    (ROOT / 'results/mp_inventory.md').write_text('\n'.join(L) + '\n')
    print({k: v for k, v in out.items() if k != 'rows'}, flush=True)
    for r in miss: print('  missing', r['round'], r['editor'], r['backbone'], r['domain'], r['seed'], flush=True)


if __name__ == '__main__':
    main()
