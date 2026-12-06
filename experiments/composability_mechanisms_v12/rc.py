"""v13 RC: controls of the CONS / CONS2 reader (GPU; descriptive; PLAN v13 RC). --backbone bart|t5 (--smoke | --run).
Reader: v11's frozen two-head reader (composability_mechanisms_v10/local/<bb>_wm_reader.pt; cons_prep.Reader, verbatim copy in v12 cons2.py).
(a) Clean encodings: every (weekday, month) combination (7 x 12 = 84 states) of every confirm11 world, from v11's clean encoding caches
    (cache5(bb, 'wm-w', 'confirm11', s), s = 0..83, state = 12 * weekday + month), read by each head; accuracy per head and per state.
(b) Re-encoding: the CONS2 chains of RRR-16, S-RRR and C3-U4 (seeds 53-55), directions pp, mm, pm (v12 results/cons2_shards): at steps
    1, 24 and 48 the decoded sentence is encoded again (eng.encode, the encoder that made the caches) and read; compared with the reading
    of the edited latent itself (the shard's read_weekday / read_month), per head: accuracy of each, and the share of worlds where they differ.
(c) The reading curve per step (both heads; from v12 results/cons2_<bb>.json), for an appendix figure.
--smoke (rule 10): (a) and (b) on the first 8 worlds of one cell (RRR-16 pp); outputs under local/smoke. Output: results/rc_<bb>.json."""
import gzip
import time
from lib13 import *


class Reader(nn.Module):
    """Verbatim copy of v11 cons_prep.Reader (composability_mechanisms_v10/cons_prep.py), as in v12 cons2.py."""
    def __init__(self, d, hidden=256):
        super().__init__(); self.mu = nn.Parameter(torch.zeros(d), requires_grad=False); self.sd = nn.Parameter(torch.ones(d), requires_grad=False)
        self.l1 = nn.Linear(d, hidden); self.hw = nn.Linear(hidden, 7); self.hm = nn.Linear(hidden, 12)

    def forward(self, h, m):
        z = (h.float() * m[..., None]).sum(1) / m.sum(1, keepdim=True); z = Fn.gelu(self.l1((z - self.mu) / self.sd)); return self.hw(z), self.hm(z)


SPLIT = 'confirm11'
STEPS = (1, 24, 48)
FAMS = ('RRR16_closed', 'SRRR_closed', 'C3U4_s53', 'C3U4_s54', 'C3U4_s55')


@torch.no_grad()
def clean(bb, reader, limit=None):
    n = len(worlds5('wm-w', SPLIT)[:limit]); aw = []; am = []; per = {}
    for s in range(84):
        c = cache5(bb, 'wm-w', SPLIT, s); h, m = c['h'][:n].to(DEV), c['m'][:n].to(DEV); a, b = reader(h, m)
        rw = (a.argmax(-1) == s // 12).float(); rm = (b.argmax(-1) == s % 12).float(); aw.append(rw); am.append(rm)
        per[s] = dict(weekday=float(rw.mean()), month=float(rm.mean()))
    aw, am = torch.cat(aw), torch.cat(am)
    return dict(worlds=n, states=84, weekday=float(aw.mean()), month=float(am.mean()), both=float((aw * am).mean()),
                weekday_min_state=min(v['weekday'] for v in per.values()), month_min_state=min(v['month'] for v in per.values()), per_state=per)


@torch.no_grad()
def reenc(eng, bb, reader, fam, dr, limit=None, bs=32):
    f = V12DIR / f'results/cons2_shards/{bb}_{fam}_{dr}.jsonl.gz'; recs = [json.loads(l) for l in gzip.open(f, 'rt') if l.strip()]
    ws = [w['world_id'] for w in worlds5('wm-w', SPLIT)][:limit]; keep = set(ws); out = {}
    for t in STEPS:
        R = sorted((r for r in recs if r['step'] == t and r['world_id'] in keep), key=lambda r: ws.index(r['world_id'])); rw, rm = [], []
        for i in range(0, len(R), bs):
            part = R[i:i + bs]; h, m = eng.encode([r['text'] for r in part]); a, b = reader(h.float().to(DEV), m.to(DEV))
            st = torch.tensor([r['state'] for r in part], device=DEV); rw += (a.argmax(-1) == st // 12).tolist(); rm += (b.argmax(-1) == st % 12).tolist()
        dw = [r['read_weekday'] for r in R]; dm = [r['read_month'] for r in R]
        out[t] = dict(worlds=len(R), decoded_correct=float(np.mean([r['success'] for r in R])),
                      reencoded=dict(weekday=float(np.mean(rw)), month=float(np.mean(rm))), latent=dict(weekday=float(np.mean(dw)), month=float(np.mean(dm))),
                      differ=dict(weekday=float(np.mean([x != y for x, y in zip(rw, dw)])), month=float(np.mean([x != y for x, y in zip(rm, dm)]))))
    return out


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv
    if not smoke: assert '--run' in sys.argv and lock_ok(), 'RC runs after the lock'
    t0 = time.time(); eng = engine8(bb); lim = 8 if smoke else None
    rp = load(V11DIR / f'local/{bb}_wm_reader.pt'); reader = Reader(eng.d).to(DEV); reader.load_state_dict(rp['state']); reader.eval()
    out = dict(split=SPLIT, clean=clean(bb, reader, lim), reencode={})
    for fam in (FAMS[:1] if smoke else FAMS):
        for dr in (('pp',) if smoke else ('pp', 'mm', 'pm')):
            out['reencode'][f'{fam}/{dr}'] = reenc(eng, bb, reader, fam, dr, lim); print('rc', bb, fam, dr, json.dumps(out['reencode'][f'{fam}/{dr}'])[:300], flush=True)
    if not smoke:
        c2 = read(V12DIR / f'results/cons2_{bb}.json')['cells']
        out['curves'] = {k: dict(weekday=[x['weekday'] for x in c['reader']], month=[x['month'] for x in c['reader']], R_het=c['R_het']) for k, c in c2.items()}
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0
    dump(ROOT / ('local/smoke' if smoke else 'results') / f'rc_{bb}.json', out); print('rc clean', bb, {k: out['clean'][k] for k in ('worlds', 'weekday', 'month', 'both')}, flush=True)


if __name__ == '__main__':
    main()
