"""v11 CONS preparation (GPU; before the lock; PLAN v11 CONS). --backbone bart|t5.
1. Encodings of the wm train, dev and confirm11 worlds (84 states; confirm11 is encoded before the lock and never decoded before it).
2. Closed-form editors per attribute view a (wm-w, wm-m): RRR-16 on all tokens (lib11.fit_rrr_wm) and S-RRR-(N_a - 1) on the slot of a
   (lib11.fit_srrr_wm); pairs change only a, the other attribute drawn uniformly.
3. Dev checks (dev chains only): single-attribute one-way R_2N (plus) of RRR-16 and S-RRR (the dev counterpart of gate G-wm, which is
   judged on confirm11 after the lock); the alternating chain I = (M+, W+)^12 and the single-attribute reference chains (M+ 24, W+ 14)
   for the closed-form editors (R_het(t), the discriminability pre-check).
4. The frozen downstream reader: two-head MLP on the masked mean-pooled encoder state (standardised; hidden 256, GELU; heads weekday 7,
   month 12), trained on the clean train encodings (Adam 1e-3, 30 epochs, batch 256, seed 53); accuracy on clean train and dev.
Output: local/<bb>_wm_{rrr,srrr}_<view>.pt, local/<bb>_wm_reader.pt, results/cons_prep_<bb>.json."""
import time
from lib11 import *


class Reader(nn.Module):
    def __init__(self, d, hidden=256):
        super().__init__(); self.mu = nn.Parameter(torch.zeros(d), requires_grad=False); self.sd = nn.Parameter(torch.ones(d), requires_grad=False)
        self.l1 = nn.Linear(d, hidden); self.hw = nn.Linear(hidden, 7); self.hm = nn.Linear(hidden, 12)

    def forward(self, h, m):
        z = (h.float() * m[..., None]).sum(1) / m.sum(1, keepdim=True); z = Fn.gelu(self.l1((z - self.mu) / self.sd)); return self.hw(z), self.hm(z)


def pooled(bb, split):
    X = []; y = []
    for s in range(84):
        c = cache5(bb, 'wm-w', split, s); m = c['m'].float(); X.append((c['h'] * m[..., None]).sum(1) / m.sum(1, keepdim=True)); y += [s] * len(m)
    return torch.cat(X), torch.tensor(y)


def train_reader(bb, d):
    torch.manual_seed(53); X, y = pooled(bb, 'train'); Xd, yd = pooled(bb, 'dev'); R = Reader(d).to(DEV)
    with torch.no_grad(): R.mu.copy_(X.mean(0)); R.sd.copy_(X.std(0).clamp_min(1e-6))
    opt = torch.optim.Adam([p for p in R.parameters() if p.requires_grad], lr=1e-3); g = torch.Generator().manual_seed(53)
    head = lambda R, Z: (lambda a, b: (a, b))(*[f(Fn.gelu(R.l1((Z - R.mu) / R.sd))) for f in (R.hw, R.hm)])
    for ep in range(30):
        perm = torch.randperm(len(X), generator=g)
        for lo in range(0, len(X), 256):
            i = perm[lo:lo + 256]; Z = X[i].to(DEV); yy = y[i].to(DEV); a, b = head(R, Z)
            loss = Fn.cross_entropy(a, yy // 12) + Fn.cross_entropy(b, yy % 12); opt.zero_grad(); loss.backward(); opt.step()
    R.eval()
    with torch.no_grad():
        acc = {}
        for sp, (Z, yy) in (('train', (X, y)), ('dev', (Xd, yd))):
            a, b = head(R, Z.to(DEV)); acc[sp] = dict(weekday=float((a.argmax(-1).cpu() == yy // 12).float().mean()), month=float((b.argmax(-1).cpu() == yy % 12).float().mean()))
    return R, acc


@torch.no_grad()
def wm_chain(eng, bb, ops, seq, split='dev', reader=None):
    """In-memory chain on a non-confirm split. ops {view: {'plus': callable, 'minus': callable}}; seq [(view, op), ...].
    Returns R_het(t) for t = 1..len(seq) (all steps <= t decode exactly to the gold sentence) and the reader's accuracy per step."""
    assert not split.startswith('confirm')
    ws = worlds5('wm-w', split); n = len(ws); C = {s: cache5(bb, 'wm-w', split, s) for s in range(84)}; state = [w['start_state'] for w in ws]
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).cuda(); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).cuda()
    ok = [True] * n; R = []; rd = []
    for view, op in seq:
        state = [S.advance(view, s, op) for s in state]; h = ops[view][op](h, m); out = dec(eng, h, m)
        for j, w in enumerate(ws): ok[j] = ok[j] and Ev.score(out[j]['text'], S.gold(w, state[j]), w, out[j]['ended'])['success']
        R.append(rate(ok)['rate'])
        if reader is not None:
            a, b = reader(h, m); st = torch.tensor(state, device=h.device)
            rd.append(dict(weekday=float((a.argmax(-1) == st // 12).float().mean()), month=float((b.argmax(-1) == st % 12).float().mean())))
    return dict(R=R, reader=rd)


def alt_seq(n=12):
    return [x for _ in range(n) for x in (('wm-m', 'plus'), ('wm-w', 'plus'))]


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb); out = ROOT / f'results/cons_prep_{bb}.json'
    res = read(out) if out.exists() else {}
    for split in ('train', 'dev', 'confirm11'): encode_split5(eng, bb, 'wm-w', split)
    res['encoded_seconds'] = time.time() - t0; ops = {}
    for v in WM_VIEWS:
        fr = ROOT / f'local/{bb}_wm_rrr_{v}.pt'; fs = ROOT / f'local/{bb}_wm_srrr_{v}.pt'
        if not fr.exists(): f, info = fit_rrr_wm(bb, v, (16,)); save(fr, f); res[f'ridge_rrr_{v}'] = info
        if not fs.exists(): save(fs, fit_srrr_wm(bb, v))
        pos = slots(bb, v, 'dev'); r = WM_N[v] - 1
        ops[v] = dict(RRR16={op: RRRop(load(fr)[op, 16]) for op in ('plus', 'minus')}, SRRR={op: SlotRRRop(load(fs)[op, r], pos) for op in ('plus', 'minus')})
    dump(out, res)
    R, acc = train_reader(bb, eng.d); save(ROOT / f'local/{bb}_wm_reader.pt', dict(state=R.state_dict(), accuracy=acc)); res['reader_accuracy'] = acc; dump(out, res)
    print('cons_prep reader', bb, acc, flush=True)
    dv = {}
    for fam in ('RRR16', 'SRRR'):
        for v in WM_VIEWS:
            dv[f'{fam}/{v}/plus{2 * WM_N[v]}'] = wm_chain(eng, bb, {v: ops[v][fam]}, [(v, 'plus')] * (2 * WM_N[v]))['R']
        dv[f'{fam}/alt24'] = wm_chain(eng, bb, {v: ops[v][fam] for v in WM_VIEWS}, alt_seq(), reader=R)
        dv[f'{fam}/M+24'] = wm_chain(eng, bb, {'wm-m': ops['wm-m'][fam]}, [('wm-m', 'plus')] * 24)['R']
        dv[f'{fam}/W+14'] = wm_chain(eng, bb, {'wm-w': ops['wm-w'][fam]}, [('wm-w', 'plus')] * 14)['R']
        print('cons_prep dev', bb, fam, {k: (v[-1] if isinstance(v, list) else v['R'][-1]) for k, v in dv.items() if k.startswith(fam)}, flush=True)
    res['dev_chains'] = dv; res['G_wm_dev'] = {v: dv[f'RRR16/{v}/plus{2 * WM_N[v]}'][-1] for v in WM_VIEWS}
    res['resources'] = eng.resources(); res['seconds'] = time.time() - t0; dump(out, res)


if __name__ == '__main__':
    main()
