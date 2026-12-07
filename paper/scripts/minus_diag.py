"""Round 19 B57 (LEAD_ROUND19 section 2; descriptive, CPU only): diagnostics of the C3-U4 class editors on the minus path.
Editors: every C3-U4 class editor (C3-U4, C3-U4n, slot-only SC3U4 / SC3U4nat, LoReFT-C3U4, warm-started WS-C3U4, AU) with per-seed decoded
minus R_2N records, deduplicated by checkpoint:
- Table 1 rows 6-7 and the other fifth-round L cells (composability_mechanisms_v4 predictions.json L, path minus: BART C3U4v4 month s42-44,
  BART C3U4n hour s42-44, T5Gemma C3U4n month s42-43; confirm5; decoded records: that round's shards). LC2 (b)'s Table-1 C3-U4 units are
  these editors;
- the thirteenth round's ALT units of the class (composability_mechanisms_v12 results/alt_<bb>.json; LC2 (a)'s state-supervised units are
  these); the decoded minus records are the source round's shards (lc.stored_records with path minus); units without them are listed
  under 'excluded';
- the thirteenth round's WS-C3U4 editors (ws13_<bb>.json; confirm5) and the fourteenth round's AU editors (au_<bb>.json; confirm5).
Split: each editor is measured on the confirmation split of its decoded minus record (confirm5 where that exists; the plan says confirm5,
which has no caches for the multi-template, natural-text and seventh-round cells; recorded per editor).
Measurements per (editor, op in plus / minus), on the clean cached encodings of the split, one step from every (world, state):
- per harmonic plane k (lib11.planes: gram_planes of the training split's slot codes): with z_k(v) = B_k^T (v - mu_w) (mu_w the world's mean
  clean slot code), gain g_k = |z_k(T c(x))| / |z_k(c(x +- 1))| and angle error arg z_k(T c(x)) - arg z_k(c(x +- 1)) in (-pi, pi] (planes of
  dimension 1: 0 or pi by sign); median and interquartile range over (world, state);
- step-1 write shares (as ws13_chains.wl_shares, per op): energy of the edit on the slot inside the world's span of clean codes, on the slot
  outside it, and on the other tokens; per world over states, median over worlds;
- latent chain: 2N steps of op from each world's start state under the editor, locked vote readout (argmax_full); the first wrong step;
  latent R_2N (share never wrong); the slot's norm off the world's affine span of clean codes at steps 1, N, 2N, in chords (the world's
  mean distance between neighbouring clean codes); medians over worlds;
- training records: per-update path types are not recorded in any of these editors' records (only CE / L2 means of the first and last 50
  updates for WS and AU: 'train_terms'); reported as recorded.
Analysis: across editors, the Spearman correlation of every quantity (minus value, and minus minus plus) with the decoded minus R_2N; all
quantities listed; the area under the ROC curve of each quantity for 'composes' (decoded minus R_2N >= 0.90) against 'does not', with n.
Outputs: generated/minus_diag.json, generated/tables/minus_diag.tex, generated/figs/minus_diag.pdf."""
import subprocess
import sys
import types
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr, mannwhitneyu
from common import *

MAIN = Path(subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()).parent
sys.path.insert(0, str(MAIN / 'experiments/composability_mechanisms_v13'))
import lc as LC            # noqa: E402  (lib13 / lib11 names as LC.<name>; main checkout, where caches and checkpoints are)
import torch               # noqa: E402
if not torch.cuda.is_available():   # CPU only (B57): the older editor backends call .cuda(); on a CPU node it is the identity here
    torch.nn.Module.cuda = lambda self, *a, **k: self
    torch.Tensor.cuda = lambda self, *a, **k: self

EXPD = MAIN / 'experiments'
V5 = EXPD / 'composability_mechanisms_v4'; V12 = EXPD / 'composability_mechanisms_v12'; V13 = EXPD / 'composability_mechanisms_v13'
BB = ('bart', 't5'); BBN = {'bart': 'BART', 't5': 'T5Gemma'}
COMPOSE = 0.90
S = LC.S


def shard_R(d, bb, method, path, N, root):
    st = defaultdict(dict)
    for f in sorted((root / 'results/shards').glob(f'chain_{bb}_{d}_natural_{method}_{path}_from_start_*.jsonl')):
        for r in LC.rows(f):
            if r['step'] == 2 * N: st[r['world_id']] = float(r['trajectory_success'])
    return (float(np.mean(list(st.values()))), len(st)) if st else (None, 0)


def rec_R(recs, N):
    if not recs: return None, 0
    v = [x[2 * N - 1] for x in recs.values() if len(x) >= 2 * N]; return (float(np.mean(v)), len(v)) if v else (None, 0)


def inventory(dims):
    E, seen, excluded = [], set(), []
    def add(e, ck):
        if ck in seen: excluded.append(dict(e, reason='duplicate checkpoint (kept the earlier entry)')); return
        seen.add(ck); e['ckpt'] = str(Path(e['ckpt']).resolve().relative_to(MAIN)); E.append(e)
    # (1) fifth-round L cells (Table 1 rows 6-7; BART hour)
    for ck, c in read(V5 / 'results/predictions.json')['L']['cells'].items():
        _, bb, d, meth, path = ck.split('/')
        if path != 'minus' or not meth.startswith('C3U4'): continue
        e, s = meth.rsplit('_s', 1); s = int(s); N = len(S.states(d))
        u = dict(round='v4' if e == 'C3U4v4' else 'v5', editor='C3U4' if e == 'C3U4v4' else 'C3U4n', backbone=bb, domain=d, seed=s, split='confirm5', family='state-supervised')
        p, how, thunk = LC.resolve(u, dims); rm, n = shard_R(d, bb, meth, 'minus', N, V5); rp, _ = shard_R(d, bb, meth, 'plus', N, V5)
        grp = 'Table 1' if d == 'month' else 'fifth-round L'
        add(dict(group=grp, backbone=bb, domain=d, editor=e, seed=s, split='confirm5', N=N, ckpt=str(p), loader=how, thunk=thunk, minus_R2N=rm, plus_R2N=rp, n=n,
                 record=f'composability_mechanisms_v4 shards {meth}'), str(p))
    # (2) WS-C3U4 (v13) and AU (v14), confirm5
    for bb in BB:
        for k, e in read(V12 / f'results/ws13_{bb}.json')['editors'].items():
            if e['objective'] != 'WS-C3U4': continue
            r = read(V12 / f"results/ws13_train/{bb}_WS-C3U4_{e['domain']}_s{e['seed']}.json"); p = V12 / r['path']; N = len(S.states(e['domain']))
            th = (lambda p=p, bb=bb: (lambda ed: {op: ed[op] for op in ('plus', 'minus')})(LC.load_editor9(types.SimpleNamespace(d=dims[bb]), p)))
            add(dict(group='v13 WS', backbone=bb, domain=e['domain'], editor='WS-C3U4', seed=e['seed'], split='confirm5', N=N, ckpt=str(p), loader='load_editor9', thunk=th,
                     minus_R2N=e['chains']['minus']['R2N'], plus_R2N=e['chains']['plus']['R2N'], n=e['chains']['minus']['worlds'], admitted=e['admitted'], train_terms=e.get('train_terms'),
                     record=f'ws13_{bb}.json'), str(p))
        for k, e in read(V13 / f'results/au_{bb}.json')['editors'].items():
            r = read(V13 / f'results/train14/{k}.json'); p = V13 / r['path']; N = len(S.states(e['domain']))
            th = (lambda p=p, bb=bb: (lambda ed: {op: ed[op] for op in ('plus', 'minus')})(LC.load_editor9(types.SimpleNamespace(d=dims[bb]), p)))
            add(dict(group='v14 AU', backbone=bb, domain=e['domain'], editor='AU', seed=e['seed'], split='confirm5', N=N, ckpt=str(p), loader='load_editor9', thunk=th,
                     minus_R2N=e['chains']['minus']['R2N'], plus_R2N=e['chains']['plus']['R2N'], n=e['chains']['minus']['worlds'], admitted=e['admitted'], train_terms=e.get('train_terms'),
                     record=f'au_{bb}.json'), str(p))
    # (3) v13 ALT units of the class (source-round decoded one-way records)
    for bb in BB:
        for k, c in read(V12 / f'results/alt_{bb}.json')['cells'].items():
            if 'C3U4' not in c['editor']: continue
            u = dict(round=c['round'], editor=c['editor'], backbone=bb, domain=c['domain'], seed=c['seed'], split=c['split'], family='state-supervised', N=c['N'])
            p, how, thunk = LC.resolve(u, dims)
            rm, n = rec_R(LC.stored_records(dict(u, path='minus')), c['N']); rp, _ = rec_R(LC.stored_records(dict(u, path='plus')), c['N'])
            e = dict(group='v13 ALT', backbone=bb, domain=c['domain'], editor=c['editor'], seed=c['seed'], split=c['split'], N=c['N'], ckpt=str(p), loader=how, thunk=thunk,
                     minus_R2N=rm, plus_R2N=rp, n=n, alt_R2N=c['R2N_alt'], record=f"{c['round']} shards {LC.stored_method(dict(u, path='minus'))}")
            if rm is None: excluded.append(dict(e, reason='no decoded minus record')); continue
            add(e, str(p))
    return E, excluded


@torch.no_grad()
def measure(e, ops):
    bb, d, split, N = e['backbone'], e['domain'], e['split'], e['N']; DEV = LC.DEV
    ws = LC.worlds5(d, split); W = len(ws); ar = torch.arange(W, device=DEV); st = S.states(d); si = {s: i for i, s in enumerate(st)}
    pos = LC.cell_slots(bb, d, split).to(DEV); Cw = LC.slot_matrix(bb, d, split).to(DEV); mu = Cw.mean(1)
    P = [(k, B.double().to(DEV)) for k, B in LC.planes(bb, d)]; model = LC.vote_model12(bb, d)
    Q = []
    for w in range(W):
        U, sv, _ = torch.linalg.svd((Cw[w] - mu[w]).T, full_matrices=False); Q.append(U[:, sv > 1e-6 * sv.max()])
    chord = torch.stack([(Cw[:, si[S.advance(d, x, 'plus', 'natural')]] - Cw[:, si[x]]).norm(dim=-1) for x in st], 1).mean(1)
    def offspan(v):
        v = v - mu; return torch.stack([(v[w] - Q[w] @ (Q[w].T @ v[w])).norm() for w in range(W)]) / chord
    out = {}
    for op in ('plus', 'minus'):
        G = {k: [] for k, _ in P}; A = {k: [] for k, _ in P}; En = torch.zeros(W, 3, dtype=torch.float64, device=DEV)
        for x in st:
            c = LC.cache5(bb, d, split, x); h, m = c['h'].to(DEV), c['m'].to(DEV); o = LC.apply_op(ops[op], h, m, torch.full((W,), si[x], device=DEV))
            y = o[ar, pos].double(); tg = Cw[:, si[S.advance(d, x, op, 'natural')]]
            for k, B in P:
                zy, zt = ((y - mu) @ B).cpu().numpy(), ((tg - mu) @ B).cpu().numpy()
                G[k] += (np.linalg.norm(zy, axis=1) / np.linalg.norm(zt, axis=1)).tolist()
                if B.shape[1] == 2: A[k] += np.angle((zy[:, 0] + 1j * zy[:, 1]) * np.conj(zt[:, 0] + 1j * zt[:, 1])).tolist()
                else: A[k] += np.where(np.sign(zy[:, 0]) == np.sign(zt[:, 0]), 0.0, np.pi).tolist()
            dl = (o.float() - h.float()) * m[..., None]; ds = dl[ar, pos].double()
            for w in range(W):
                pin = (ds[w] @ Q[w]).square().sum(); En[w, 0] += pin; En[w, 1] += ds[w].square().sum() - pin
            En[:, 2] += dl.double().square().sum((1, 2)) - ds.square().sum(1)
        sh = (En / En.sum(1, keepdim=True).clamp_min(1e-30)).cpu().numpy(); shares = dict(zip(('slot_in_span', 'slot_off_span', 'context'), np.median(sh, 0).tolist()))
        q = lambda v: dict(median=float(np.median(v)), iqr=[float(np.quantile(v, .25)), float(np.quantile(v, .75))])
        planes = {str(k): dict(dim=int(B.shape[1]), gain=q(G[k]), angle=q(A[k])) for k, B in P}
        # latent chain
        state = [w['start_state'] for w in ws]; C = {s: LC.cache5(bb, d, split, s) for s in st}
        h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).to(DEV); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).to(DEV)
        first = [None] * W; off = {}
        for t in range(1, 2 * N + 1):
            prev = torch.tensor([si[s] for s in state], device=DEV); state = [S.advance(d, s, op, 'natural') for s in state]; h = LC.apply_op(ops[op], h, m, prev)
            am = LC.readout(h, m, pos, Cw, model)['full']
            for j in range(W):
                if first[j] is None and am[j] != state[j]: first[j] = t
            if t in (1, N, 2 * N): off[t] = float(offspan(h[ar, pos].double()).median())
        ff = [2 * N + 1 if f is None else f for f in first]
        out[op] = dict(planes=planes, shares=shares, latent_R2N=float(np.mean([f is None for f in first])), first_wrong_median_over_N=float(np.median(ff)) / N,
                       offspan_chords={'1': off[1], 'N': off[N], '2N': off[2 * N]})
    return out, W


def quantities(e):
    """scalar quantities per op (keys shared across editors: planes k = 1, 2, 3 exist in every domain, N >= 7)"""
    q = {}
    for op in ('plus', 'minus'):
        r = e['diag'][op]; v = {}
        for k in ('1', '2', '3'):
            v[f'gain k={k}'] = r['planes'][k]['gain']['median']; v[f'|angle| k={k}'] = abs(r['planes'][k]['angle']['median'])
        v['max |log gain|'] = max(abs(np.log(p['gain']['median'])) for p in r['planes'].values())
        v['max |angle|'] = max(abs(p['angle']['median']) for p in r['planes'].values())
        v['share slot in span'] = r['shares']['slot_in_span']; v['share slot off span'] = r['shares']['slot_off_span']; v['share context'] = r['shares']['context']
        v['latent R_2N'] = r['latent_R2N']; v['first wrong step / N'] = r['first_wrong_median_over_N']
        for t in ('1', 'N', '2N'): v[f'off-span at {t} (chords)'] = r['offspan_chords'][t]
        q[op] = v
    tt = e.get('train_terms') or {}
    q['train'] = {'CE, last 50 updates': tt['ce']['last_k'] if 'ce' in tt else None, 'L2, last 50 updates': tt['l2']['last_k'] if 'l2' in tt else None}
    return q


def auc(x, y):
    a = [v for v, c in zip(x, y) if c]; b = [v for v, c in zip(x, y) if not c]
    if not a or not b: return None
    return float(mannwhitneyu(a, b).statistic / (len(a) * len(b)))


def main():
    require_slurm(); dims = LC.dims_of(); E, excl = inventory(dims); print('editors', len(E), 'excluded', len(excl), flush=True)
    E.sort(key=lambda e: (e['backbone'], e['domain'], e['split']))
    last = None
    for e in E:
        g = (e['backbone'], e['domain'], e['split'])
        if g != last: LC.cache5.cache_clear(); last = g
        ops = e.pop('thunk')(); e['diag'], e['W'] = measure(e, ops); e['q'] = quantities(e)
        print(e['group'], e['backbone'], e['domain'], e['editor'], e['seed'], e['split'], 'minus R2N', e['minus_R2N'], 'latent', e['diag']['minus']['latent_R2N'],
              'gain k1', round(e['diag']['minus']['planes']['1']['gain']['median'], 3), flush=True)
    for x in excl:
        x.pop('thunk', None); x['ckpt'] = str(Path(x['ckpt']).resolve().relative_to(MAIN))
    y = [e['minus_R2N'] for e in E]; comp = [v >= COMPOSE for v in y]; corr = []
    names = list(E[0]['q']['minus'])
    for nm in names:
        xm = [e['q']['minus'][nm] for e in E]; xd = [e['q']['minus'][nm] - e['q']['plus'][nm] for e in E]
        corr.append(dict(quantity=nm, rho_minus=float(spearmanr(xm, y).statistic), rho_diff=float(spearmanr(xd, y).statistic), auc_minus=auc(xm, comp), auc_diff=auc(xd, comp), n=len(E)))
    for nm in ('CE, last 50 updates', 'L2, last 50 updates'):
        idx = [i for i, e in enumerate(E) if e['q']['train'][nm] is not None]
        if len(idx) >= 3:
            xm = [E[i]['q']['train'][nm] for i in idx]; yy = [y[i] for i in idx]
            corr.append(dict(quantity=nm, rho_minus=float(spearmanr(xm, yy).statistic), rho_diff=None, auc_minus=auc(xm, [comp[i] for i in idx]), auc_diff=None, n=len(idx)))
    sep = lambda c: max(abs(c['auc_minus'] - .5) if c['auc_minus'] is not None else 0, abs(c['auc_diff'] - .5) if c['auc_diff'] is not None else 0)
    best = max(corr, key=sep)
    res = dict(note=__doc__, compose_threshold=COMPOSE, n_editors=len(E), n_compose=sum(comp), n_not=len(E) - sum(comp), editors=E, excluded=excl, correlations=corr,
               best_separator=dict(quantity=best['quantity'], auc_minus=best['auc_minus'], auc_diff=best['auc_diff'], n=best['n']))
    (PAPER / 'generated/minus_diag.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    # table
    L = ['% generated by paper/scripts/minus_diag.py; do not edit', '\\begin{table}[H]', '\\centering',
         '\\caption{Minus-path diagnostics of the C3-U4 class editors (descriptive). Decoded $\\Rk{2N}$ minus (plus); at one step on the minus path: '
         'gain and angle error (radians) of the fundamental plane $k = 1$ (median over world and state), write shares (slot inside the span of clean '
         'codes / slot outside / other tokens); on a latent minus chain of $2N$ steps: latent $\\Rk{2N}$ and the slot\'s distance from the span at $2N$ (chords). '
         'Lower panel: Spearman $\\rho$ of each quantity with the decoded minus $\\Rk{2N}$ (minus value; minus minus plus) and the area under the ROC curve for '
         '$\\Rk{2N} \\geq 0.90$.}\\label{tab:minus-diag}', '{\\tiny\\setlength{\\tabcolsep}{2pt}', '\\begin{tabular}{llllrlrrrlrr}', '\\toprule',
         'group & backbone & domain & editor & seed & split & $\\Rk{2N}$ $-$ (+) & gain$_1$ & angle$_1$ & shares & latent & off-span \\\\', '\\midrule']
    for e in E:
        r = e['diag']['minus']; s = r['shares']
        L.append(' & '.join([e['group'], BBN[e['backbone']], e['domain'], e['editor'].replace('_', '\\_'), str(e['seed']), e['split'],
                             f"{pnum(e['minus_R2N'])} ({pnum(e['plus_R2N']) if e['plus_R2N'] is not None else '--'})", f"{r['planes']['1']['gain']['median']:.2f}",
                             f"{r['planes']['1']['angle']['median']:+.2f}", f"{s['slot_in_span']:.2f}/{s['slot_off_span']:.2f}/{s['context']:.2f}", pnum(r['latent_R2N']),
                             f"{r['offspan_chords']['2N']:.2f}"]) + ' \\\\')
    L += ['\\bottomrule', '\\end{tabular}', '\\\\[4pt]', '\\begin{tabular}{lrrrrr}', '\\toprule', 'quantity & $\\rho$ (minus) & $\\rho$ (minus $-$ plus) & AUC (minus) & AUC (diff.) & $n$ \\\\', '\\midrule']
    f = lambda v: '--' if v is None or v != v else f'{v:+.2f}'
    g = lambda v: '--' if v is None else f'{v:.2f}'
    for c in corr: qn = c['quantity'].replace('_', '\\_'); L.append(f"{qn} & {f(c['rho_minus'])} & {f(c['rho_diff'])} & {g(c['auc_minus'])} & {g(c['auc_diff'])} & {c['n']} \\\\")
    L += ['\\bottomrule', '\\end{tabular}}', '\\end{table}']
    (PAPER / 'generated/tables/minus_diag.tex').write_text('\n'.join(L) + '\n')
    # figure: (a) best separator vs decoded minus R_2N, (b) gain per k / N (minus), (c) angle error per k / N (minus), (d) Spearman rho (minus) of every quantity
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 8, 'pdf.fonttype': 42})
    GC = {'Table 1': '#0072B2', 'fifth-round L': '#56B4E9', 'v13 ALT': '#009E73', 'v13 WS': '#E69F00', 'v14 AU': '#D55E00'}
    fig, axs = plt.subplots(2, 2, figsize=(6.75, 6.2)); axs = axs.ravel()      # drawn at the text width (6.75 in): fonts stay at 8 pt
    bq = best['quantity']; use_diff = (abs((best['auc_diff'] or .5) - .5) > abs((best['auc_minus'] or .5) - .5))
    for e in E:
        src = e['q']['train'] if bq in e['q']['train'] else e['q']['minus']
        xv = src[bq] if not use_diff else e['q']['minus'][bq] - e['q']['plus'][bq]
        if xv is None: continue
        axs[0].scatter(xv, e['minus_R2N'], s=14, color=GC[e['group']], marker='o' if e['backbone'] == 'bart' else '^', edgecolor='k', lw=.3)
        for i, (key, ax) in enumerate((('gain', axs[1]), ('angle', axs[2]))):
            ks = sorted(e['diag']['minus']['planes'], key=int); xs = [int(k) / e['N'] for k in ks]
            ys = [e['diag']['minus']['planes'][k][key]['median'] for k in ks]
            ax.plot(xs, ys, color='#000000' if e['minus_R2N'] >= COMPOSE else '#E69F00', lw=.6, alpha=.6, ls='-' if e['minus_R2N'] >= COMPOSE else '--')
    axs[0].set_xlabel(bq + (' (minus $-$ plus)' if use_diff else ' (minus)')); axs[0].set_ylabel('decoded minus $R_{2N}$'); axs[0].set_title(f'(a) best separator, n = {len(E)}')
    axs[1].set_xlabel('harmonic $k / N$'); axs[1].set_ylabel('gain (median)'); axs[1].set_yscale('log'); axs[1].set_title('(b) minus: gain per plane')
    axs[2].set_xlabel('harmonic $k / N$'); axs[2].set_ylabel('angle error (rad, median)'); axs[2].set_title('(c) minus: angle error')
    for ax in axs[1:3]:
        ax.plot([], [], color='#000000', lw=1, label='minus $R_{2N} \\geq 0.90$'); ax.plot([], [], color='#E69F00', lw=1, ls='--', label='minus $R_{2N} < 0.90$')
    axs[1].legend(frameon=False, fontsize=8)
    cs = [c for c in corr if c['rho_minus'] == c['rho_minus']]
    axs[3].barh(range(len(cs)), [c['rho_minus'] for c in cs], color='#0072B2'); axs[3].set_yticks(range(len(cs))); axs[3].set_yticklabels([c['quantity'] for c in cs], fontsize=8)
    axs[3].axvline(0, color='k', lw=.5); axs[3].invert_yaxis(); axs[3].set_xlabel('Spearman $\\rho$ with minus $R_{2N}$'); axs[3].set_title('(d) all quantities (minus)')
    for g_, c_ in GC.items(): axs[0].scatter([], [], color=c_, s=14, label=g_)
    axs[0].legend(frameon=False, fontsize=8, loc='best')
    fig.tight_layout(); (PAPER / 'generated/figs').mkdir(parents=True, exist_ok=True); fig.savefig(PAPER / 'generated/figs/minus_diag.pdf', bbox_inches='tight'); plt.close(fig)
    for mf, out_ in ((PAPER / 'generated/tables/manifest.json', ['paper/generated/tables/minus_diag.tex', 'paper/generated/figs/minus_diag.pdf', 'paper/generated/minus_diag.json']),):
        man = json.loads(mf.read_text()) if mf.exists() else {}; man['minus_diag'] = dict(script='paper/scripts/minus_diag.py', outputs=out_, inputs={}); mf.write_text(json.dumps(man, indent=1))
    print('minus_diag editors', len(E), 'compose', sum(comp), 'best', res['best_separator'], flush=True)


if __name__ == '__main__':
    main()
