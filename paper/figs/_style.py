"""Shared figure style and loaders (W3): only locked results and shards are read; output vector PDF with complete legends; fixed
backbone colours. Each make_*.py records its inputs (SHA256) in figs/manifest.json."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BB_COL = {'bart': '#1f77b4', 't5': '#d62728'}
BB_NAME = {'bart': 'BART-base', 't5': 'T5Gemma'}
plt.rcParams.update({'font.size': 8, 'axes.titlesize': 8, 'legend.fontsize': 6.5, 'pdf.fonttype': 42})
FIG = PAPER / 'figs'


def chains(f):
    out = defaultdict(dict)
    with open(REPO / f) as g:
        for r in csv.DictReader(g):
            key = (r['backbone'], r['domain'], r['method'], r['path'].replace('_from_start', ''))
            out[key][int(r['t'])] = dict(A=float(r['A_t']), R=float(r['R_t']))
    return out


def curve(ch, key, field='R'):
    d = ch.get(key)
    return None if not d else ([t for t in sorted(d)], [d[t][field] for t in sorted(d)])


def seed_median(ch, bb, d, stem, path, field='R', seeds=(42, 43, 44)):
    import numpy as np
    cs = [curve(ch, (bb, d, f'{stem}_s{s}', path), field) for s in seeds]; cs = [c for c in cs if c]
    if not cs: return None
    n = min(len(c[0]) for c in cs); return cs[0][0][:n], list(np.median([c[1][:n] for c in cs], 0))


def finish(fig, name, inputs):
    fig.tight_layout(); fig.savefig(FIG / f'{name}.pdf', bbox_inches='tight'); plt.close(fig)
    m = FIG / 'manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man[name] = dict(script=f'paper/figs/make_{name}.py', inputs={f: sha(f) for f in inputs}); m.write_text(json.dumps(man, indent=1))
    print('wrote', name, flush=True)


# Round 22 B71: the main-text figures (one column, 3.3 in): Times-like serif (matplotlib's bundled STIX fonts, which match the paper's
# Times), every text 8 pt at the printed width, Okabe-Ito colours. The figures are saved without a tight bounding box, so the PDF is
# exactly COL_W wide and 8 pt in the file is 8 pt in print; check_width() asserts it.
COL_W = 3.3
TEXT_W = 6.75            # round 23 B75: the full-width (figure*) figures use the same style at the text width
OKABE = dict(black='#000000', orange='#E69F00', sky='#56B4E9', green='#009E73', yellow='#F0E442', blue='#0072B2', vermillion='#D55E00', purple='#CC79A7')


def main_style():
    plt.rcParams.update({'font.family': 'serif', 'font.serif': ['STIXGeneral'], 'mathtext.fontset': 'stix', 'font.size': 8, 'axes.titlesize': 8,
                         'axes.labelsize': 8, 'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8, 'pdf.fonttype': 42,
                         'axes.linewidth': .6, 'xtick.major.width': .6, 'ytick.major.width': .6})


def save_main(fig, name, inputs, extra=None, width=COL_W, max_h=None):
    """figs/<name>.pdf at the given printed width (the column, or TEXT_W for figure*); asserts the width and, if given, the largest height;
    records the inputs in figs/manifest.json; returns the PDF width in inches."""
    out = FIG / f'{name}.pdf'; fig.savefig(out)
    if os.environ.get('PREVIEW_DIR'): fig.savefig(Path(os.environ['PREVIEW_DIR']) / f'{name}.png', dpi=200)   # review copy outside paper/
    plt.close(fig)
    from pypdf import PdfReader
    mb = PdfReader(str(out)).pages[0].mediabox; w, h = float(mb.width) / 72, float(mb.height) / 72
    assert abs(w - width) < 0.01, (name, w); assert max_h is None or h <= max_h + 1e-6, (name, h, max_h)
    m = FIG / 'manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man[name] = dict(script=f'paper/figs/make_{name}.py', inputs={f: sha(f) for f in inputs}, **(extra or {})); m.write_text(json.dumps(man, indent=1))
    print("wrote", name, "pdf size in", round(w, 3), "x", round(h, 3), "(all text 8 pt at this width)", flush=True)
    return w
