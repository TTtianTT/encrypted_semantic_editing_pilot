"""Round 30 helper: unused (item, colour, quantity, status) weekday contexts per old item (no model): against every earlier world file,
and against the editors' train / dev worlds plus the round-29 confirmation worlds only."""
from lib30 import *
require_slurm(); used, files = history_contexts()
ed = {(w['object'], w['color'], int(w['quantity']), w['status']) for sp in ('train', 'dev') for w in worlds5(D, sp)}
ed |= {(w['object'], w['color'], int(w['quantity']), w['status']) for w in rows(lib29.wfile29(D))}
out = {}
for o in OLD_ITEMS:
    allc = [(c, q, st) for c in S.COLORS for q in range(1, 13) for st in S.STATUSES]
    out[o] = dict(all_files_q2_9=sum(1 for c, q, st in allc if 2 <= q <= 9 and (o, c, q, st) not in used),
                  editors_q2_9=sum(1 for c, q, st in allc if 2 <= q <= 9 and (o, c, q, st) not in ed),
                  editors_q1_12=sum(1 for c, q, st in allc if (o, c, q, st) not in ed))
print(json.dumps(dict(files=len(files), used_all=len(used), used_editors_conf29=len(ed), train=len(worlds5(D, 'train')), dev=len(worlds5(D, 'dev')), per_item=out)))
