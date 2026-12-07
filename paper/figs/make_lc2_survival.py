"""Round 19 B54 (LEAD_ROUND18 section 4 item 6): generated/figs/lc2_survival.pdf, the survival curves of the fourteenth round's long chains.
Left: one-way chains to 10N (LC2 b), families S-RRR (N-1), the base operator (RRR-16; RRR-32 on T5Gemma hour) and the Table-1 C3-U4
editors. Right: alternating chains to 4N (LC2 a), families S-RRR, base operator and state-supervised.
x = step / N, y = R_k; one thin line per unit, one colour per family (Okabe-Ito, colour-blind safe), and the family median (thick) on a
common grid of x (each unit's R_k at k = ceil(x N)). Only the 'curves' of the result files are read.
The LC2 (a) result files (lc2a_<bb>.json) record no 'curves' (only R_2N, R_4N and the first failures), so the right panel is drawn only
if they do; otherwise it states that the curves are not recorded (reported to the lead, round 19)."""
import math
import numpy as np
from _style import *

E = 'experiments/composability_mechanisms_v13/results'
BB = ('bart', 't5')
LC2A = [f'{E}/lc2a_{bb}.json' for bb in BB]
LC2B = [f'{E}/lc2b_{bb}.json' for bb in BB]
COL = {'closed-form S-RRR (N-1)': '#0072B2', 'closed-form RRR-16': '#E69F00', 'Table-1 C3-U4': '#CC79A7', 'state-supervised': '#009E73'}
NAME = {'closed-form S-RRR (N-1)': 'S-RRR ($N-1$)', 'closed-form RRR-16': 'base operator', 'Table-1 C3-U4': 'Table 1 C3-U4', 'state-supervised': 'state-supervised'}
OUT = PAPER / 'generated/figs'


def panel(ax, units, fams, xmax, title):
    grid = np.arange(1, int(xmax * 20) + 1) / 20
    for fam in fams:
        us = [u for u in units.values() if u['family'] == fam and u.get('curves')]
        if not us: continue
        G = []
        for u in us:
            R = u['curves']['R']; N = u['N']; assert len(R) == round(xmax * N), (fam, len(R), N)
            ax.plot(np.arange(1, len(R) + 1) / N, R, color=COL[fam], lw=.4, alpha=.45)
            G.append([R[min(len(R), math.ceil(x * N - 1e-9)) - 1] for x in grid])
        top = fam == 'closed-form S-RRR (N-1)'                 # S-RRR stays at 1: drawn last and dashed so the base operator does not hide it
        ax.plot(grid, np.median(G, 0), color=COL[fam], lw=2.0, ls='--' if top else '-', zorder=5 if top else 3, label=f'{NAME[fam]} ({len(us)} units)')
    ax.set_xlim(0, xmax); ax.set_ylim(-.03, 1.03); ax.set_xlabel('step / $N$'); ax.set_ylabel('$R_k$'); ax.set_title(title)
    ax.legend(fontsize=7, loc='lower left', frameon=False)


def main():
    require_slurm()
    A, B = {}, {}
    for f in LC2A: A.update(read(f)['units'])
    for f in LC2B: B.update(read(f)['units'])
    fig, axs = plt.subplots(1, 2, figsize=(7, 2.8))
    panel(axs[0], B, ('closed-form S-RRR (N-1)', 'closed-form RRR-16', 'Table-1 C3-U4'), 10, 'one-way chains to $10N$ (LC2 b)')
    if any(u.get('curves') for u in A.values()):
        panel(axs[1], A, ('closed-form S-RRR (N-1)', 'closed-form RRR-16', 'state-supervised'), 4, 'alternating chains to $4N$ (LC2 a)')
    else:
        axs[1].set_axis_off(); axs[1].text(.5, .5, 'alternating chains to $4N$ (LC2 a):\nper-step $R_k$ not recorded\nin the result files', ha='center', va='center', fontsize=8)
    OUT.mkdir(parents=True, exist_ok=True); fig.tight_layout(); fig.savefig(OUT / 'lc2_survival.pdf', bbox_inches='tight'); plt.close(fig)
    m = FIG / 'manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['lc2_survival'] = dict(script='paper/figs/make_lc2_survival.py', output='paper/generated/figs/lc2_survival.pdf', inputs={f: sha(f) for f in LC2A + LC2B}); m.write_text(json.dumps(man, indent=1))
    print('wrote lc2_survival; LC2 b units', len(B), 'LC2 a units with curves', sum(1 for u in A.values() if u.get('curves')), flush=True)


if __name__ == '__main__':
    main()
