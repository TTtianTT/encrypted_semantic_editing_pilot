"""v11 CONS domain wm, step 2: reconstruction gate (GPU; before the lock; PLAN v11 CONS gate conditions 2-3). --backbone bart|t5
--template <id>. Every candidate world of data/wm/candidates.jsonl: its 84 clean sentences are encoded and greedily decoded; the world passes
on this backbone only if all 84 decode exactly (whitespace-normalised exact match, ended). These are clean candidate sentences, not chains:
the split assignment (train / dev / confirm11) is made only afterwards from the passing worlds (wm_finalize.py).
Output: results/wm_gate_<bb>_t<id>.json."""
import time
from lib11 import *


@torch.no_grad()
def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; tid = int(sys.argv[sys.argv.index('--template') + 1]); t0 = time.time()
    eng = engine8(bb); cand = rows(ROOT / 'data/wm/candidates.jsonl'); per = {}; bad = []
    for w in cand:
        texts = [S.wm_text(w, s, tid) for s in range(84)]; ok = 0
        for lo in range(0, 84, 42):
            h, m = eng.encode(texts[lo:lo + 42])
            for o, x in zip(dec(eng, h, m), texts[lo:lo + 42]):
                good = bool(o['ended'] and Ev.ws_norm(o['text']) == Ev.ws_norm(x)); ok += good
                if not good and len(bad) < 30: bad.append(dict(candidate_id=w['candidate_id'], gold=x, text=o['text']))
        per[w['candidate_id']] = ok
    n_pass = sum(v == 84 for v in per.values())
    res = dict(backbone=bb, template=tid, n_candidates=len(cand), n_pass=n_pass, pass_rate=n_pass / len(cand), sentences_ok=sum(per.values()),
               sentences=84 * len(cand), per_world=per, failures=bad, resources=eng.resources(), seconds=time.time() - t0)
    dump(ROOT / f'results/wm_gate_{bb}_t{tid}.json', res); print('wm_gate', bb, tid, n_pass, len(cand), res['sentences_ok'], round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
