"""v11 CONS confirmation chains (GPU; after the lock; PLAN v11 CONS). --backbone bart|t5.
On confirm11 (160 worlds, plus direction only):
- gate G-wm: single-attribute RRR-16 one-way R_2N (wm-w 14 steps, wm-m 24 steps); both must be >= 0.95 or CONS on this backbone is not
  evaluable;
- per family (RRR-16 and S-RRR closed form; C1 and C3-U4 seeds 53-55): the alternating chain I = (M+, W+)^12 (24 steps) with R_het(t)
  (all steps <= t decoded exactly to the gold sentence) and the frozen downstream reader's accuracy per step and head (descriptive);
  reference chains M+ 24 and W+ 14.
Per-world records in results/cons_shards/<bb>_<family>_<chain>.jsonl.gz. Output: results/cons_<bb>.json.
--smoke (before the lock): dev split, 3-step chains, the closed-form families and the first seed of each trained family, outputs under
local/smoke (code-path test only)."""
import gzip
import time
from lib11 import *
from cons_prep import Reader, alt_seq


@torch.no_grad()
def wm_chain_c(eng, bb, ops, seq, split, reader=None):
    if split.startswith('confirm'): assert lock_ok(), 'CONS: confirm11 is decoded only after the lock'
    ws = worlds5('wm-w', split); n = len(ws); C = {s: cache5(bb, 'wm-w', split, s) for s in range(84)}; state = [w['start_state'] for w in ws]
    h = torch.stack([C[s]['h'][i] for i, s in enumerate(state)]).cuda(); m = torch.stack([C[s]['m'][i] for i, s in enumerate(state)]).cuda()
    ok = [True] * n; R = []; rd = []; recs = []
    for k, (view, op) in enumerate(seq, 1):
        state = [S.advance(view, s, op) for s in state]; h = ops[view][op](h, m); out = dec(eng, h, m)
        for j, w in enumerate(ws):
            sc = Ev.score(out[j]['text'], S.gold(w, state[j]), w, out[j]['ended']); ok[j] = ok[j] and sc['success']
            recs.append(dict(world_id=w['world_id'], step=k, view=view, state=state[j], success=sc['success'], trajectory_success=ok[j], text=out[j]['text']))
        R.append(rate(ok)['rate'])
        if reader is not None:
            a, b = reader(h, m); st = torch.tensor(state, device=h.device)
            rd.append(dict(weekday=float((a.argmax(-1) == st // 12).float().mean()), month=float((b.argmax(-1) == st % 12).float().mean())))
    return dict(R=R, reader=rd, n=n), recs


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; smoke = '--smoke' in sys.argv
    if not smoke: assert lock_ok(), 'CONS chains only after the lock'
    t0 = time.time(); eng = engine8(bb); split = 'dev' if smoke else 'confirm11'; base = ROOT / ('local/smoke' if smoke else 'results')
    sh = base / 'cons_shards'; sh.mkdir(parents=True, exist_ok=True); L = (lambda x: x[:3]) if smoke else (lambda x: x)
    rp = load(ROOT / f'local/{bb}_wm_reader.pt'); reader = Reader(eng.d).to(DEV); reader.load_state_dict(rp['state']); reader.eval()
    fams = {}
    for v in WM_VIEWS:
        fr = load(ROOT / f'local/{bb}_wm_rrr_{v}.pt'); fs = load(ROOT / f'local/{bb}_wm_srrr_{v}.pt'); pos = slots(bb, v, split)
        fams.setdefault(('RRR16', 'closed'), {})[v] = {op: RRRop(fr[op, 16]) for op in ('plus', 'minus')}
        fams.setdefault(('SRRR', 'closed'), {})[v] = {op: SlotRRRop(fs[op, WM_N[v] - 1], pos) for op in ('plus', 'minus')}
    for key, r in read(ROOT / f'results/train11_{bb}_CONS.json').items():
        if key.startswith('_'): continue
        fam, v, s = key.split('/')
        if smoke and s != 's53': continue
        ed = load_editor9(eng, ROOT / r['path']); fams.setdefault((fam, s), {})[v] = {op: ed[op] for op in ('plus', 'minus')}
    save_recs = lambda name, recs: gzip.open(sh / f'{bb}_{name}.jsonl.gz', 'wt').write('\n'.join(json.dumps(x) for x in recs) + '\n')
    out = dict(split=split, G_wm={}, families={})
    for v in WM_VIEWS:
        r, recs = wm_chain_c(eng, bb, {v: fams[('RRR16', 'closed')][v]}, L([(v, 'plus')] * (2 * WM_N[v])), split); save_recs(f'RRR16_closed_G-wm_{v}', recs)
        out['G_wm'][v] = dict(R2N=r['R'][-1], R=r['R'], n=r['n']); print('cons G-wm', bb, v, r['R'][-1], flush=True)
    for (fam, s), ops in fams.items():
        alt, ra = wm_chain_c(eng, bb, ops, L(alt_seq()), split, reader=reader); save_recs(f'{fam}_{s}_alt24', ra)
        m24, rm = wm_chain_c(eng, bb, {'wm-m': ops['wm-m']}, L([('wm-m', 'plus')] * 24), split); save_recs(f'{fam}_{s}_M24', rm)
        w14, rw = wm_chain_c(eng, bb, {'wm-w': ops['wm-w']}, L([('wm-w', 'plus')] * 14), split); save_recs(f'{fam}_{s}_W14', rw)
        out['families'].setdefault(fam, dict(seeds={}))['seeds'][s] = dict(R_het=alt['R'], reader=alt['reader'], M24=m24['R'], W14=w14['R'], n=alt['n'])
        print('cons', bb, fam, s, [round(x, 3) for x in alt['R'][:3]], round(alt['R'][-1], 3), flush=True)
    out['resources'] = eng.resources(); out['seconds'] = time.time() - t0; dump(base / f'cons_{bb}.json', out)


if __name__ == '__main__':
    main()
