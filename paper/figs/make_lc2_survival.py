"""Round 19 B54 (LEAD_ROUND18 section 4 item 6), round 20 B61: generated/figs/lc2_survival.pdf, the survival curves of the fourteenth
round's long chains.
Left (unchanged): one-way chains to 10N (LC2 b), families S-RRR (N-1), the base operator (RRR-16; RRR-32 on T5Gemma hour) and the
Table-1 C3-U4 editors, from the 'curves' of lc2b_<bb>.json.
Right (B61): alternating chains to 4N (LC2 a), families S-RRR (N-1), base operator and state-supervised. The result files lc2a_<bb>.json
record no per-step curves; R_k (k = 1..4N) is computed here from the per-world chain shards of LC2 (a)
(experiments/composability_mechanisms_v13/results/shards/lc2a/<unit>.jsonl.gz in the main checkout; one record per world and step with
'trajectory_success' = correct at every step so far): R_k = share of the unit's worlds with trajectory_success at step k. Every unit is
checked against its result file: the number of worlds equals n, the last step is 4N, and R_2N and R_4N equal the stored values.
x = step / N, y = R_k; one thin line per unit, one colour per family (Okabe-Ito, colour-blind safe; same colours as the left panel), and the
family median (thick) on a common grid of x (each unit's R_k at k = ceil(x N)).
Drawn at the printed width (the one-column appendix, 6.75 in), every text >= 8 pt; the script reads back the PDF width and prints the
smallest printed font size."""
import gzip
import math
import subprocess
import numpy as np
from _style import *

E = 'experiments/composability_mechanisms_v13/results'
BB = ('bart', 't5')
LC2A = [f'{E}/lc2a_{bb}.json' for bb in BB]
LC2B = [f'{E}/lc2b_{bb}.json' for bb in BB]
MAIN = Path(subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()).parent
SHARDS = MAIN / E / 'shards/lc2a'
COL = {'closed-form S-RRR (N-1)': '#0072B2', 'closed-form RRR-16': '#E69F00', 'Table-1 C3-U4': '#CC79A7', 'state-supervised': '#009E73'}
NAME = {'closed-form S-RRR (N-1)': 'S-RRR ($N-1$)', 'closed-form RRR-16': 'base operator', 'Table-1 C3-U4': 'Table 1 C3-U4', 'state-supervised': 'state-supervised'}
OUT = PAPER / 'generated/figs'
FS = 8.5                 # every text at 8.5 pt in a figure drawn at 6.75 in: >= 8 pt printed unless the PDF is wider than 7.17 in
WIDTH = 6.75


def lc2a_curves(units):
    """per-step R_k of every LC2 (a) unit from its shard; asserts the stored n, 4N steps, R_2N and R_4N."""
    files = {}
    for key, u in units.items():
        f = SHARDS / (key.replace('/', '_') + '.jsonl.gz'); files[key] = f
        ok = {}
        with gzip.open(f, 'rt') as g:
            for line in g:
                r = json.loads(line); ok.setdefault(r['step'], {})[r['key']] = bool(r['trajectory_success'])
        N, n = u['N'], u['n']; K = max(ok)
        assert K == 4 * N, (key, K, N)
        assert all(len(ok[k]) == n for k in range(1, K + 1)), (key, 'worlds per step')
        R = [sum(ok[k].values()) / n for k in range(1, K + 1)]
        assert abs(R[2 * N - 1] - u['R_2N']) < 1e-9 and abs(R[4 * N - 1] - u['R_4N']) < 1e-9, (key, R[2 * N - 1], u['R_2N'], R[4 * N - 1], u['R_4N'])
        u['curves'] = dict(R=R)
    return files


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
    ax.set_xlim(0, xmax); ax.set_ylim(-.03, 1.03); ax.set_xlabel('step / $N$', fontsize=FS); ax.set_ylabel('$R_k$', fontsize=FS); ax.set_title(title, fontsize=FS)
    ax.tick_params(labelsize=FS); ax.legend(fontsize=FS, loc='lower left', frameon=False)


def main():
    require_slurm()
    A, B = {}, {}
    for f in LC2A: A.update(read(f)['units'])
    for f in LC2B: B.update(read(f)['units'])
    files = lc2a_curves(A)
    fig, axs = plt.subplots(1, 2, figsize=(WIDTH, 3.0))
    panel(axs[0], B, ('closed-form S-RRR (N-1)', 'closed-form RRR-16', 'Table-1 C3-U4'), 10, 'one-way chains to $10N$ (LC2 b)')
    panel(axs[1], A, ('closed-form S-RRR (N-1)', 'closed-form RRR-16', 'state-supervised'), 4, 'alternating chains to $4N$ (LC2 a)')
    OUT.mkdir(parents=True, exist_ok=True); fig.tight_layout(); fig.savefig(OUT / 'lc2_survival.pdf', bbox_inches='tight')
    if os.environ.get('PREVIEW_DIR'): fig.savefig(Path(os.environ['PREVIEW_DIR']) / 'lc2_survival.png', bbox_inches='tight', dpi=110)   # review copy outside paper/
    plt.close(fig)
    from pypdf import PdfReader
    w = float(PdfReader(str(OUT / 'lc2_survival.pdf')).pages[0].mediabox.width) / 72
    printed = FS * WIDTH / w if w > WIDTH else FS
    m = FIG / 'manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['lc2_survival'] = dict(script='paper/figs/make_lc2_survival.py', output='paper/generated/figs/lc2_survival.pdf', inputs={f: sha(f) for f in LC2A + LC2B},
                               shards=dict(dir=str(SHARDS.relative_to(MAIN)), files=len(files)))
    m.write_text(json.dumps(man, indent=1))
    fam = {f: sum(1 for u in A.values() if u['family'] == f) for f in COL}
    print('wrote lc2_survival; LC2 b units', len(B), 'LC2 a units with curves', sum(1 for u in A.values() if u.get('curves')), fam,
          'pdf width in', round(w, 3), 'smallest printed font pt (at 6.75 in)', round(printed, 2), flush=True)
    assert printed >= 8, printed


if __name__ == '__main__':
    main()
