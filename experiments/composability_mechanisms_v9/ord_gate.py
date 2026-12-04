"""v10 ORD encodings and reconstruction gate (GPU; before the lock; PLAN v10 section 3, ORD). --backbone bart|t5.
Encodes train, dev and confirm (confirm is encoded before the lock but never decoded before it). Gate: decoded clean encodings on dev
reconstruct the sentence exactly in >= 0.99 of (world, state) pairs; train is reported. Per-word and per-template dev rates are reported
so that a failing word or template can be removed (PLAN: 'remove failing words or templates and say so'); removal is then done in
prep_ord.py and this job is rerun. Output: local/<bb>_ord_<split>_tord_s<s>.pt, results/ord_gate_<bb>.json."""
import time
from collections import defaultdict
from lib10 import *


@torch.no_grad()
def gate(eng, bb, split):
    ws = worlds5(S.ORD, split); by_w = defaultdict(list); by_t = defaultdict(list); ok = []; bad = []
    for s in S.states(S.ORD):
        c = cache5(bb, S.ORD, split, s)
        for o, w in zip(dec(eng, c['h'].cuda(), c['m'].cuda()), ws):
            x = Ev.score(o['text'], S.gold(w, s), w, o['ended'])['success']; ok.append(x); by_w[S.ORD_WORDS[s]].append(x); by_t[w['template_id']].append(x)
            if not x and len(bad) < 20: bad.append(dict(world_id=w['world_id'], state=s, text=o['text']))
    return dict(rate=rate(ok), by_word={k: rate(v) for k, v in by_w.items()}, by_template={k: rate(v) for k, v in by_t.items()}, failures=bad)


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); eng = engine8(bb)
    for split in ('train', 'dev', 'confirm'): encode_split5(eng, bb, S.ORD, split)
    res = dict(dev=gate(eng, bb, 'dev'), train=gate(eng, bb, 'train'))
    res['pass_'] = res['dev']['rate']['rate'] >= .99; res['resources'] = eng.resources(); res['seconds'] = time.time() - t0
    dump(ROOT / f'results/ord_gate_{bb}.json', res); print('ord_gate', bb, res['dev']['rate'], res['train']['rate'], res['pass_'], flush=True)


if __name__ == '__main__':
    main()
