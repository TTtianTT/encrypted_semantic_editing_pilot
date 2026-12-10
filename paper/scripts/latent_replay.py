"""Round 21 B66 (LEAD_ROUND21 section 4; descriptive, CPU, existing caches only): the real slot fits (S-RRR) replayed in latent space, to
test the reading of Section 5 that the decoder needs every harmonic plane reproduced while a nearest-state readout tolerates the weakest.

Cells (every combination with cached clean slot codes and a decoded S-RRR rank sweep; a combination whose cache is missing is listed as
skipped, never recomputed):
- encoder-decoder: BART-base and T5Gemma x weekday, month, hour, compass8; the tenth round's RK-slot fits (composability_mechanisms_v9,
  rk_fit.py: lib10.fit_srrr_X on the slot codes of the train worlds, relative ridge per rank on an inner split; local/rk_<bb>_<d>.pt,
  the very operators that were decoded), applied to the slot code only (lib10.SlotRRRop); confirmation split of the decoded runs
  (confirm7 for weekday and month, confirm5 for hour and compass8), every world, clean slot codes lib10.slot_matrix;
- decoder-only: every (model, domain) with cached layer-l latents and a decoded S-RRR sweep - Gemma 2 2B weekday (ninth round), Gemma 3
  12B weekday and month, Gemma 2 2B month (descriptive), Mistral-Small 24B weekday and month without control tokens (fifteenth round),
  Mistral-Small 24B weekday and month and Qwen3 32B weekday and month in their own chat formats (sixteenth round); do_prep's fits
  (local/do_<m>_<d>_srrr.pt, ranks N-4..N and 16, fit_srrr_X on the train latents); a rank of N-3..N+1 that was not fitted (N+1) is
  fitted here with the same function on the same train latents (identical in every round: lib9 / lib10 / lib11.fit_srrr_X); confirm7
  latents of the kept worlds (do_<m>_<d>_confirm7.pt).
Ranks N-3 .. N+1. Chains of 2N steps from each world's start state: plus, minus, alternating (plus first). Each step is read in two ways:
 (i) nearest: the state whose clean code (of the same world) is nearest to the edited code (Euclidean);
 (ii) vote: the paper's readout - encoder-decoder: the locked vote model of the fourth round (lib10.vote_model, weights 'full', planes
      of the train c-bar), candidates the world's clean codes; decoder-only: the locked latent predictor of the ninth round (do_sim.
      readout_fn: equal-weight plane readout, lambda_k = 1 / median one-step distance in plane k on the train latents).
A chain counts if the readout gives the gold state at every step; latent R_2N = share of worlds.
Decoded R_2N: encoder-decoder from the tenth round's chain shards (results/shards/chain_<bb>_<d>_natural_RKslot<r>_<path>_from_start_*.
jsonl, the final step's trajectory_success; plus and alternating checked against predictions.json RK cells); decoder-only from the
round's predictions.json cells SRRR<r>/plus (plus only was decoded; minus and alternating are latent only). A rank that was not decoded
is '--'.
Summary at rank N-2 (the threshold rank): a cell 'composes in latent space and fails decoded' if latent plus R_2N >= 0.90 and decoded
plus R_2N <= 0.50 (the papers' usual levels; every value is in the table).
Parts (separate processes: the two libraries share module names): --part encdec | do | table. Outputs generated/latent_replay_encdec.json,
generated/latent_replay_do.json (intermediate), generated/latent_replay.json, generated/tables/latent_replay.tex (tab:latent-replay)."""
import argparse
import glob
import subprocess
import sys
import numpy as np
from common import *

MAIN = Path(subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True,
                           check=True).stdout.strip()).parent
V10 = 'experiments/composability_mechanisms_v9'
ENC = [(bb, d) for bb in ('bart', 't5') for d in ('weekday', 'month', 'hour', 'compass8')]
DO = [('v9', 'composability_mechanisms_v8', 'gemma', 'weekday', 'locked'),
      ('v15', 'composability_mechanisms_v14', 'gemma3_12b', 'weekday', 'locked'), ('v15', 'composability_mechanisms_v14', 'gemma3_12b', 'month', 'locked'),
      ('v15', 'composability_mechanisms_v14', 'gemma', 'month', 'descriptive'),
      ('v15', 'composability_mechanisms_v14', 'mistral_small', 'weekday', 'no control tokens'), ('v15', 'composability_mechanisms_v14', 'mistral_small', 'month', 'no control tokens'),
      ('v16', 'composability_mechanisms_v15', 'mistral_small', 'weekday', 'locked'), ('v16', 'composability_mechanisms_v15', 'mistral_small', 'month', 'locked'),
      ('v16', 'composability_mechanisms_v15', 'qwen3_32b', 'weekday', 'locked'), ('v16', 'composability_mechanisms_v15', 'qwen3_32b', 'month', 'locked')]
NAME = {'bart': 'BART-base', 't5': 'T5Gemma', 'gemma': 'Gemma 2 2B', 'gemma3_12b': 'Gemma 3 12B', 'mistral_small': 'Mistral-Small 24B', 'qwen3_32b': 'Qwen3 32B'}
NOF = {'weekday': 7, 'month': 12, 'hour': 12, 'compass8': 8}
PATHS = lambda N: dict(plus=['plus'] * (2 * N), minus=['minus'] * (2 * N), alt=['plus', 'minus'] * N)
OUT_E, OUT_D = 'paper/generated/latent_replay_encdec.json', 'paper/generated/latent_replay_do.json'


def chains(torch, S, d, step, X0, start, Cw, readers):
    """X0: (W, N, dim) float64 clean codes of the chain's worlds; start: start states; Cw: candidates (W, N, dim); step(op, V) -> V';
    readers: {name: fn(V) -> argmax list}. Returns {path: {reader: R_2N}} and per-world success lists."""
    out = {}
    for p, ops in PATHS(len(S.states(d))).items():
        st = list(start); V = torch.stack([X0[i, s] for i, s in enumerate(st)]); ok = {k: [True] * len(st) for k in readers}
        for op in ops:
            st = [S.advance(d, s, op) for s in st]; V = step(op, V)
            for k, f in readers.items(): ok[k] = [a and x == g for a, x, g in zip(ok[k], f(V), st)]
        out[p] = {k: dict(R2N=float(np.mean(v)), per_world=[bool(x) for x in v]) for k, v in ok.items()}
    return out


def part_encdec():
    sys.path.insert(0, str(MAIN / V10)); import torch; import lib10 as L; S = L.S
    for f in ('lib10.py', 'rk_fit.py'): assert (MAIN / V10 / f).read_bytes() == (REPO / V10 / f).read_bytes(), f'{f} differs from the main checkout'
    pred = read(f'{V10}/results/predictions.json')['RK']; res, skipped, inputs = {}, [], {}
    for bb, d in ENC:
        N = NOF[d]; assert len(S.states(d)) == N; sp = 'confirm7' if d in ('weekday', 'month') else 'confirm5'
        fit = MAIN / V10 / f'local/rk_{bb}_{d}.pt'
        miss = [str(L.cpath(bb, d, sp, s)) for s in S.states(d) if not Path(L.cpath(bb, d, sp, s)).exists()] + ([str(fit)] if not fit.exists() else [])
        if miss: skipped.append(dict(cell=f'{bb}/{d}', missing=miss)); print('skip', bb, d, miss[:2], flush=True); continue
        R = L.load(fit); ws = L.worlds5(d, sp); start = [w['start_state'] for w in ws]; C = L.slot_matrix(bb, d, sp)    # (W, N, dim) float64
        vm = L.vote_model(bb, d); lam = vm['lams']['full']; P = [(k, B.double()) for k, B in vm['P']]
        readers = dict(nearest=lambda V: (V[:, None, :] - C).square().sum(-1).argmin(-1).tolist(),
                       vote=lambda V: L.vote_scores(L.plane_dists(V, C, P), lam).argmax(-1).tolist())
        cell = dict(kind='encoder-decoder', backbone=bb, domain=d, N=N, split=sp, worlds=len(ws), fit_file=str(fit.relative_to(MAIN)), ranks={})
        for r in range(N - 3, N + 2):
            assert ('plus', r) in R['slot'], (bb, d, r)
            fs = {op: {k: R['slot'][op, r][k].double() for k in ('left', 'right', 'bias')} for op in ('plus', 'minus')}
            step = lambda op, V, fs=fs: V + V @ fs[op]['left'] @ fs[op]['right'] + fs[op]['bias']
            lat = chains(torch, S, d, step, C, start, C, readers); dec = {}
            for p in ('plus', 'minus', 'alt'):
                fl = sorted(glob.glob(str(MAIN / V10 / f'results/shards/chain_{bb}_{d}_natural_RKslot{r}_{p}_from_start_*.jsonl')))
                if not fl: dec[p] = None; continue
                last = {}
                for f in fl:
                    for line in open(f):
                        x = json.loads(line)
                        if x['step'] == 2 * N: last[x['world_id']] = bool(x['trajectory_success'])
                assert sorted(last) == sorted(w['world_id'] for w in ws), (bb, d, r, p, len(last))
                dec[p] = dict(R2N=float(np.mean([last[w['world_id']] for w in ws])), per_world=[last[w['world_id']] for w in ws])
            c = pred[f'{bb}/{d}']['cells'].get(f'RKslot{r}')
            if c is not None:
                assert dec['plus'] is not None and abs(dec['plus']['R2N'] - c['R2N']) < 1e-9, (bb, d, r, dec['plus'], c)
                assert dec['alt'] is not None and abs(dec['alt']['R2N'] - c['R2N_alt']) < 1e-9, (bb, d, r, dec['alt'], c)
            cell['ranks'][str(r)] = dict(offset=r - (N - 1), latent=lat, decoded=dec)
            print('encdec', bb, d, r, {p: {k: round(v['R2N'], 3) for k, v in lat[p].items()} for p in lat}, {p: (round(v['R2N'], 3) if v else None) for p, v in dec.items()}, flush=True)
        res[f'{bb}/{d}'] = cell; inputs[str(fit.relative_to(MAIN))] = sha(MAIN / fit.relative_to(MAIN))
    (REPO / OUT_E).write_text(json.dumps(dict(cells=res, skipped=skipped, inputs=inputs), indent=1))


def part_do():
    E = MAIN / 'experiments/composability_mechanisms_v15'; sys.path.insert(0, str(E)); import torch; import lib9 as L; S = L.S
    import do_sim as DS
    res, skipped, inputs = {}, [], {}
    for rnd, dr, m, d, status in DO:
        D = MAIN / 'experiments' / dr; N = NOF[d]
        files = {k: D / f'local/do_{m}_{d}_{k}.pt' for k in ('train', 'confirm7', 'srrr')}
        miss = [str(f) for f in files.values() if not f.exists()]
        if miss: skipped.append(dict(cell=f'{rnd}/{m}/{d}', missing=miss)); print('skip', m, d, miss, flush=True); continue
        p = read(f'experiments/{dr}/results/predictions.json')
        if rnd == 'v9': cells = p['DO'][m][d]['cells']
        elif rnd == 'v15': cells = (p['tests'].get(f'DO/{m}/{d}') or p['descriptive'][f'DO/{m}/{d}'])['cells']
        else: cells = p['tests'][f"{'DO-M' if m == 'mistral_small' else 'DO-Q'}/{m}/{d}"]['cells']
        Xtr = L.load(files['train'])['latents'].double(); Z = L.load(files['confirm7']); X = Z['latents'].double(); F = L.load(files['srrr'])
        wmap = {w['world_id']: w for w in L.worlds5(d, 'confirm7')}; start = [wmap[i]['start_state'] for i in Z['world_ids']]
        rd, lam = DS.readout_fn(Xtr, X, F['planes'], d)
        readers = dict(nearest=lambda V: (V[:, None, :] - X).square().sum(-1).argmin(-1).tolist(), vote=rd)
        cell = dict(kind='decoder-only', round=rnd, model=m, domain=d, status=status, N=N, layer=Z.get('layer'), worlds=len(start), ranks={}, fitted_here=[])
        need = [r for r in range(N - 3, N + 2) if ('plus', r) not in F['fits']]
        if need:
            fits, _ = L.fit_srrr_X(Xtr, {op: L.next_idx(d, op) for op in ('plus', 'minus')}, need); cell['fitted_here'] = need
        else: fits = {}
        for r in range(N - 3, N + 2):
            fs = {op: {k: (F['fits'] if ('plus', r) in F['fits'] else fits)[op, r][k].double() for k in ('left', 'right', 'bias')} for op in ('plus', 'minus')}
            step = lambda op, V, fs=fs: V + V @ fs[op]['left'] @ fs[op]['right'] + fs[op]['bias']
            lat = chains(torch, S, d, step, X, start, X, readers)
            c = cells.get(f'SRRR{r}/plus')
            dec = dict(plus=dict(R2N=c['R2N']) if c is not None else None, minus=None, alt=None)
            cell['ranks'][str(r)] = dict(offset=r - (N - 1), latent=lat, decoded=dec)
            print('do', rnd, m, d, r, {p: {k: round(v['R2N'], 3) for k, v in lat[p].items()} for p in lat}, dec['plus'], flush=True)
        res[f'{rnd}/{m}/{d}'] = cell
        for f in files.values(): inputs[str(f.relative_to(MAIN))] = sha(MAIN / f.relative_to(MAIN))
    (REPO / OUT_D).write_text(json.dumps(dict(cells=res, skipped=skipped, inputs=inputs), indent=1))


def part_table():
    A, B = read(OUT_E), read(OUT_D); cells = {**A['cells'], **B['cells']}
    for c in cells.values():
        for r in c['ranks'].values():
            for p in r['latent'].values():
                for v in p.values(): v.pop('per_world', None)
            for v in r['decoded'].values():
                if v: v.pop('per_world', None)
    comp, fail = .90, .50; summ = dict(rule=f'at rank N-2: latent plus R_2N >= {comp} (per readout) and decoded plus R_2N <= {fail}', by_readout={})
    for rd in ('nearest', 'vote'):
        rows = []
        for k, c in cells.items():
            r = c['ranks'][str(c['N'] - 2)]; lp = r['latent']['plus'][rd]['R2N']; dp = r['decoded']['plus']['R2N'] if r['decoded']['plus'] else None
            rows.append(dict(cell=k, latent_plus=lp, decoded_plus=dp, latent_composes=lp >= comp, decoded_fails=dp is not None and dp <= fail))
        summ['by_readout'][rd] = dict(cells=len(rows), latent_composes=sum(x['latent_composes'] for x in rows),
                                      latent_composes_decoded_fails=sum(x['latent_composes'] and x['decoded_fails'] for x in rows),
                                      latent_fails=sum(x['latent_plus'] <= fail for x in rows), decoded_fails=sum(x['decoded_fails'] for x in rows), rows=rows)
    out = dict(note=__doc__.split('\n')[0], cells=cells, skipped=A['skipped'] + B['skipped'], summary_n_minus_2=summ, inputs={**A['inputs'], **B['inputs']})
    (REPO / 'paper/generated/latent_replay.json').write_text(json.dumps(out, indent=1))
    f2 = lambda v: '--' if v is None else pnum(v)
    lab = lambda k, c: (f"{NAME[c['backbone']]} {c['domain']}" if c['kind'] == 'encoder-decoder'
                        else f"{NAME[c['model']]} {c['domain']} ({ {'v9': 'ninth', 'v15': 'fifteenth', 'v16': 'sixteenth'}[c['round']]}" + (f"; {c['status']}" if c['status'] != 'locked' else '') + ')')
    L = ['% generated by paper/scripts/latent_replay.py; do not edit', '{\\scriptsize\\setlength{\\tabcolsep}{2.5pt}',
         '\\begin{longtable}{l' + 'c' * 5 + '}',
         '\\caption{The real slot fits (S-RRR) replayed in latent space on the confirmation worlds of the decoded runs: one-way plus $\\Rk{2N}$ at '
         'ranks $N-3$ to $N+1$, read by (i) the nearest clean code of the same world and (ii) the paper\'s vote readout, against the decoded '
         '$\\Rk{2N}$ (nearest / vote / decoded; -- not decoded). Minus and alternating chains are in \\texttt{generated/latent\\_replay.json}.}\\label{tab:latent-replay} \\\\',
         '\\toprule combination & $N-3$ & $N-2$ & $N-1$ & $N$ & $N+1$ \\\\ \\midrule \\endfirsthead', '\\toprule combination & $N-3$ & $N-2$ & $N-1$ & $N$ & $N+1$ \\\\ \\midrule \\endhead']
    for k, c in cells.items():
        vals = []
        for r in range(c['N'] - 3, c['N'] + 2):
            x = c['ranks'][str(r)]; vals.append(' / '.join([pnum(x['latent']['plus']['nearest']['R2N']), pnum(x['latent']['plus']['vote']['R2N']),
                                                          f2(x['decoded']['plus']['R2N'] if x['decoded']['plus'] else None)]))
        L.append(f"{lab(k, c)} & " + ' & '.join(vals) + ' \\\\')
    L += ['\\bottomrule', '\\end{longtable}', '}']
    (PAPER / 'generated/tables/latent_replay.tex').write_text('\n'.join(L) + '\n')
    m = PAPER / 'generated/tables/manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['latent_replay'] = dict(script='paper/scripts/latent_replay.py', inputs={OUT_E: sha(OUT_E), OUT_D: sha(OUT_D)}); m.write_text(json.dumps(man, indent=1))
    print('latent_replay', len(cells), 'cells; skipped', len(out['skipped']), json.dumps({k: {kk: v[kk] for kk in v if kk != 'rows'} for k, v in summ['by_readout'].items()}), flush=True)


if __name__ == '__main__':
    require_slurm(); a = argparse.ArgumentParser(); a.add_argument('--part', required=True, choices=('encdec', 'do', 'table')); args = a.parse_args()
    {'encdec': part_encdec, 'do': part_do, 'table': part_table}[args.part]()
