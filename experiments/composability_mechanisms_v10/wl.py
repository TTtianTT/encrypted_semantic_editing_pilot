"""v11 WL: where the write goes (GPU, encoder states and editors only, no decoding; descriptive; PLAN v11 WL). --backbone bart|t5 [--split s].
For every listed editor on month (BART-base and T5Gemma 2B-2B), the step-1 write D = T(h) - h from every source state of every world (plus
and minus) is split into three parts by energy:
  (1) on the slot, inside S_w, the span of the world's centred clean slot codes (orthonormal basis by SVD, relative tolerance 1e-6);
  (2) on the slot, outside S_w;
  (3) on the non-slot (non-pad) tokens.
Per world the energies are summed over states and both operations and turned into shares; reported: the median over worlds of each share,
seeds pooled (worlds of all seeds of a family together), and the per-seed medians.
Editors: C1 (BART v1 s42-44; T5Gemma v3 s42-44), CV-best (v10, seeds 50-52), TFcyc and TFinv (v10, the beta chosen in v10, admitted
seeds; v11 TFbeta: every beta, the final editor of each seed as recorded by train11), the v11 PC branches (every beta, likewise), C3-U4 (BART v9 S 45-49; T5Gemma v5
42-43 and v9 S 45-49), RRR-16 (base). Pre-lock the split is dev; after the lock each family's original confirmation set (--split).
Output: results/wl_<bb>_<split>.json."""
import re
import time
from lib11 import *

D_WL = 'month'


def editors(eng, bb):
    d = D_WL; E = []
    for s in (42, 43, 44): E.append(('C1', f's{s}', (lambda s=s: load_editor(eng, V1 / f'local/e1_C1_{d}_s{s}_0600.pt')) if bb == 'bart' else (lambda s=s: load_editor(eng, V3DIR / f'local/t5_C1_{d}_s{s}.pt'))))
    E.append(('RRR16', 'base', lambda: base_ops(bb, d)))
    for f in sorted((V10DIR / 'local').glob(f'n10_{bb}_CVbest_{d}_s*_u*_lr*.pt')):
        sel = read(V10DIR / f'results/train10_{bb}_CVbest.json')[f'select/CVbest/{d}']; m = re.search(r'_s(\d+)_u(\d+)_lr([\d.e-]+)', f.stem)
        if int(m[2]) == sel['updates'] and float(m[3]) == sel['lr']: E.append(('CVbest', f's{m[1]}', lambda f=f: load_editor9(eng, f)))
    tr = read(V10DIR / f'results/train10_{bb}_TF.json')
    for v in ('TFcyc', 'TFinv'):
        for s in (50, 51, 52):
            r = tr[f'{v}/{d}/s{s}']
            if r['admitted']: E.append((f'{v}_v10_b{r["beta"]:g}', f's{s}', lambda p=r['path']: load_editor9(eng, V10DIR / p)))
    for part in ('PC', 'TFB'):   # the final editor of each seed as recorded by train11 (a retrained editor replaces its first attempt)
        tf = ROOT / f'results/train11_{bb}_{part}.json'
        for k, r in (read(tf).items() if tf.exists() else ()):
            if k.startswith('_') or k.split('/')[1] != d: continue
            v, _, beta, s = k.split('/'); f = ROOT / r['path']
            E.append((v if beta == 'bNone' else f'{v}_b{float(beta[1:]):g}', f'{s}_u{r["updates"]}', lambda f=f: load_editor9(eng, f)))
    if bb == 't5':
        for s in (42, 43): E.append(('C3U4', f'v5s{s}', lambda s=s: load_editor(eng, V5DIR / f'local/n_t5_C3U4n_{d}_s{s}_u1200.pt')))
    for s in range(45, 50): E.append(('C3U4', f'v9s{s}', lambda s=s: load_editor9(eng, V9DIR / f'local/n9_{bb}_C3U4_{d}_s{s}_u1200.pt')))
    return E


@torch.no_grad()
def shares(bb, d, ops, split):
    ws = worlds5(d, split); pos = slots(bb, d, split).to(DEV); Cw = slot_matrix(bb, d, split).to(DEV); ar = torch.arange(len(ws), device=DEV)
    Q = []
    for w in range(len(ws)):
        X = Cw[w] - Cw[w].mean(0); U, sv, _ = torch.linalg.svd(X.T, full_matrices=False); Q.append(U[:, sv > 1e-6 * sv.max()].float())
    E = torch.zeros(len(ws), 3, device=DEV, dtype=torch.float64)
    for s in S.states(d):
        c = cache5(bb, d, split, s); h, m = c['h'].to(DEV), c['m'].to(DEV)
        for op in ('plus', 'minus'):
            try: S.advance(d, s, op)
            except ValueError: continue
            dl = (ops[op](h, m).float() - h.float()) * m[..., None]; ds = dl[ar, pos]
            for w in range(len(ws)):
                pin = (ds[w] @ Q[w]).square().sum(); tot_s = ds[w].square().sum(); E[w, 0] += pin; E[w, 1] += tot_s - pin
            E[:, 2] += dl.square().sum((1, 2)).double() - ds.square().sum(1).double()
    Sh = E / E.sum(1, keepdim=True).clamp_min(1e-30); return Sh.cpu().numpy()


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; split = sys.argv[sys.argv.index('--split') + 1] if '--split' in sys.argv else 'dev'
    if split.startswith('confirm'): assert lock_ok()
    t0 = time.time(); eng = engine8(bb); fam = {}; out = dict(split=split, families={}, editors={})
    for name, tag, fn in editors(eng, bb):
        ed = fn(); ops = ed if isinstance(ed, dict) else {op: ed[op] for op in ('plus', 'minus')}
        sp = split if split == 'dev' else ('confirm5' if name in ('C1', 'RRR16') or tag.startswith('v5') else 'confirm7')   # DEVIATIONS 3
        sh = shares(bb, D_WL, ops, sp); fam.setdefault(name, []).append(sh)
        out['editors'][f'{name}/{tag}'] = dict(split=sp, median=dict(zip(('slot_in_plane', 'slot_off_plane', 'context'), np.median(sh, 0).tolist())))
    for name, L in fam.items():
        sh = np.concatenate(L); out['families'][name] = dict(n_worlds=len(sh), n_seeds=len(L), median=dict(zip(('slot_in_plane', 'slot_off_plane', 'context'), np.median(sh, 0).tolist())))
        print('wl', bb, name, len(L), {k: round(v, 3) for k, v in out['families'][name]['median'].items()}, flush=True)
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0; dump(ROOT / f'results/wl_{bb}_{split}.json', out)


if __name__ == '__main__':
    main()
