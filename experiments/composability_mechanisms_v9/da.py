"""v10 DA (CPU; existing data only; descriptive; PLAN v10 section 3, DA; review M6). D used as an acceptance test, on the fifth round's L
cells (composability_mechanisms_v4/results/predictions.json, L/cells): P_main = every non-CE cell (closed-form operators, surgeries,
state-supervised editors), and the CE cells (family 'CE'). A cell is (backbone, domain, method) on the one-way plus path, whose observed
R_2N is the cell's obs_rate and whose D is the step-1 disagreement of the locked readout with the decoded state.
- false-accept rate of 'D <= 0.20 => composable': among cells with D <= 0.20, the share with one-way R_2N < 0.90 (P_main; and the trained
  state-supervised editors alone);
- detection rate of 'D >= 0.50 => instruction write': among CE cells, the share with D >= 0.50; and among P_main cells, the share with
  D >= 0.50 (false alarms).
Output: results/da.json."""
from symutil import *

V5 = EXP / 'composability_mechanisms_v4'


def main():
    require_slurm(); cells = read(V5 / 'results/predictions.json')['L']['cells']; out = {}
    plus = {k: c for k, c in cells.items() if k.endswith('/plus') and c.get('D') is not None}
    fam = {}
    for k, c in plus.items(): fam.setdefault(c['family'], []).append((k, c))
    ce = fam.get('CE', []); main_ = [x for f, v in fam.items() if f != 'CE' for x in v]
    trained = [x for x in main_ if not x[0].split('/')[3].startswith(('F', 'RRR', 'FF', 'P2'))]
    def accept(group):
        acc = [(k, c) for k, c in group if c['D'] <= .20]; bad = [k for k, c in acc if c['obs_rate'] < .90]
        return dict(cells=len(group), accepted=len(acc), accepted_not_composable=len(bad), false_accept_rate=len(bad) / len(acc) if acc else None, examples=bad[:12])
    def detect(group):
        hit = [k for k, c in group if c['D'] >= .50]; return dict(cells=len(group), flagged=len(hit), rate=len(hit) / len(group) if group else None, examples=hit[:12])
    out = dict(source=dict(file=str((V5 / 'results/predictions.json').relative_to(REPO)), sha256=sha(V5 / 'results/predictions.json')),
               families={f: len(v) for f, v in fam.items()}, accept_P_main=accept(main_), accept_trained_state=accept(trained),
               detect_CE=detect(ce), false_alarm_P_main=detect(main_),
               composable_P_main=sum(c['obs_rate'] >= .90 for _, c in main_), composable_CE=sum(c['obs_rate'] >= .90 for _, c in ce))
    dump(ROOT / 'results/da.json', out); print(json.dumps({k: v for k, v in out.items() if k != 'source'})[:1500], flush=True)


if __name__ == '__main__':
    main()
