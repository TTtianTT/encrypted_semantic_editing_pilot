"""v12 CONS2 (GPU; PLAN v12 CONS2 and section 5 item 6). --backbone bart|t5 (--smoke | --run).
v11's editors on the two-attribute wm domain, not retrained (composability_mechanisms_v10): RRR-16 and S-RRR (closed form, per attribute
view) and the trained C3-U4 and C1 (seeds 53-55, per view). On confirm11 (160 worlds), each attribute 24 steps, alternating month and
weekday edits (48 steps; month 24 = 2N, weekday 24 > 2N), in three directions:
  pp: (M+, W+)^24;  mm: (M-, W-)^24;  pm: (M+, W-)^24.
Every step is decoded (greedy, v11 wm_chain) and read with v11's frozen two-head reader (cons_prep.Reader, local/<bb>_wm_reader.pt).
Per (backbone, family, direction) and seed: R_het(t), t = 1..48 (all steps <= t decode exactly to the gold sentence), and the reader's
accuracy per head and step. Hypotheses (locked): decoding H-cons2-state if R_48 >= 0.90, H-cons2-fail if R_48 <= 0.20, else mixed; reading
H-read-ok if both heads' accuracy at step 48 >= 0.90, else H-read-drift. Trained families: a verdict needs >= 2 seeds on the same side
(the family's verdict is the side reached by >= 2 of the 3 seeds; otherwise mixed).
--smoke (rule 10, before the lock): one cell (closed-form RRR-16, direction pp) on the first 8 dev worlds, 3 steps, outputs under
local/smoke. --run: after the lock only; per-world records in results/cons2_shards/. Output: results/cons2_<bb>.json."""
import gzip
import time
from lib12 import *


class Reader(nn.Module):
    """Verbatim copy of v11 cons_prep.Reader (composability_mechanisms_v10/cons_prep.py)."""
    def __init__(self, d, hidden=256):
        super().__init__(); self.mu = nn.Parameter(torch.zeros(d), requires_grad=False); self.sd = nn.Parameter(torch.ones(d), requires_grad=False)
        self.l1 = nn.Linear(d, hidden); self.hw = nn.Linear(hidden, 7); self.hm = nn.Linear(hidden, 12)

    def forward(self, h, m):
        z = (h.float() * m[..., None]).sum(1) / m.sum(1, keepdim=True); z = Fn.gelu(self.l1((z - self.mu) / self.sd)); return self.hw(z), self.hm(z)

DIRS = {'pp': ('plus', 'plus'), 'mm': ('minus', 'minus'), 'pm': ('plus', 'minus')}
STEPS = 24


def seq(direction, n=STEPS):
    om, ow = DIRS[direction]; return [x for _ in range(n) for x in (('wm-m', om), ('wm-w', ow))]


@torch.no_grad()
def chain(eng, bb, ops, sq, split, reader, limit=None):
    if split.startswith('confirm'): assert lock_ok(), 'CONS2: confirm11 is decoded only after the lock'
    ws = worlds5('wm-w', split)[:limit]; n = len(ws); C = {s: cache5(bb, 'wm-w', split, s) for s in range(84)}; state = [w['start_state'] for w in ws]
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).cuda(); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).cuda()
    ok = [True] * n; R = []; rd = []; recs = []
    for k, (view, op) in enumerate(sq, 1):
        state = [S.advance(view, s, op) for s in state]; h = ops[view][op](h, m); out = dec(eng, h, m)
        a, b = reader(h, m); st = torch.tensor(state, device=h.device); ra, rb = (a.argmax(-1) == st // 12).tolist(), (b.argmax(-1) == st % 12).tolist()
        for j, w in enumerate(ws):
            sc = Ev.score(out[j]['text'], S.gold(w, state[j]), w, out[j]['ended']); ok[j] = ok[j] and sc['success']
            recs.append(dict(world_id=w['world_id'], step=k, view=view, op=op, state=state[j], success=sc['success'], trajectory_success=ok[j],
                             read_weekday=ra[j], read_month=rb[j], text=out[j]['text']))
        R.append(rate(ok)['rate']); rd.append(dict(weekday=float(np.mean(ra)), month=float(np.mean(rb))))
    return dict(R=R, reader=rd, n=n), recs


def verdicts(R48, rd48):
    dec_ = 'H-cons2-state' if R48 >= .90 else 'H-cons2-fail' if R48 <= .20 else 'mixed'
    return dec_, ('H-read-ok' if rd48['weekday'] >= .90 and rd48['month'] >= .90 else 'H-read-drift')


def family_verdict(vs):
    if len(vs) == 1: return vs[0]                                  # closed-form family: one cell
    for v in set(vs):
        if v != 'mixed' and vs.count(v) >= 2: return v
    return 'mixed'


def families(eng, bb, split):
    fams = {}
    for v in WM_VIEWS:
        fr = load(V11DIR / f'local/{bb}_wm_rrr_{v}.pt'); fs = load(V11DIR / f'local/{bb}_wm_srrr_{v}.pt'); pos = slots(bb, v, split)
        fams.setdefault(('RRR16', 'closed'), {})[v] = {op: RRRop(fr[op, 16]) for op in ('plus', 'minus')}
        fams.setdefault(('SRRR', 'closed'), {})[v] = {op: SlotRRRop(fs[op, WM_N[v] - 1], pos) for op in ('plus', 'minus')}
    for key, r in read(V11DIR / f'results/train11_{bb}_CONS.json').items():
        if key.startswith('_'): continue
        fam, v, s = key.split('/'); ed = load_editor9(eng, V11DIR / r['path']); fams.setdefault((fam, s), {})[v] = {op: ed[op] for op in ('plus', 'minus')}
    return fams


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv
    if not smoke: assert lock_ok(), 'CONS2 chains only after the lock'
    t0 = time.time(); eng = engine8(bb); split = 'dev' if smoke else 'confirm11'; base = ROOT / ('local/smoke' if smoke else 'results')
    sh = base / 'cons2_shards'; sh.mkdir(parents=True, exist_ok=True)
    rp = load(V11DIR / f'local/{bb}_wm_reader.pt'); reader = Reader(eng.d).to(DEV); reader.load_state_dict(rp['state']); reader.eval()
    fams = families(eng, bb, split); out = dict(split=split, cells={}, families={})
    for (fam, s), ops in fams.items():
        for dr in DIRS:
            if smoke and ((fam, s) != ('RRR16', 'closed') or dr != 'pp'): continue
            r, recs = chain(eng, bb, ops, seq(dr)[:3] if smoke else seq(dr), split, reader, limit=8 if smoke else None)
            gzip.open(sh / f'{bb}_{fam}_{s}_{dr}.jsonl.gz', 'wt').write('\n'.join(json.dumps(x) for x in recs) + '\n')
            c = dict(R_het=r['R'], reader=r['reader'], n=r['n'])
            if not smoke: c['decode'], c['read'] = verdicts(r['R'][-1], r['reader'][-1])
            out['cells'][f'{fam}/{s}/{dr}'] = c; print('cons2', bb, fam, s, dr, round(r['R'][-1], 3), r['reader'][-1], c.get('decode'), c.get('read'), flush=True)
    if not smoke:
        for fam in sorted({f for f, _ in fams}):
            for dr in DIRS:
                cs = [c for k, c in out['cells'].items() if k.startswith(f'{fam}/') and k.endswith(f'/{dr}')]
                out['families'][f'{fam}/{dr}'] = dict(seeds=len(cs), decode=family_verdict([c['decode'] for c in cs]), read=family_verdict([c['read'] for c in cs]))
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0; dump(base / f'cons2_{bb}.json', out)


if __name__ == '__main__':
    main()
