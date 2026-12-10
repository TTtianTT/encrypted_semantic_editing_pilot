"""Shared helpers for the paper scripts (CPU only; read locked results, never write into experiment directories)."""
import gzip
import hashlib
import json
import os
import re
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
REPO = PAPER.parent


def require_slurm():
    assert os.environ.get('SLURM_JOB_ID') and os.environ.get('SLURM_STEP_ID'), 'run via sbatch + srun (login node: git and file edits only)'


def read(p):
    p = REPO / p if not Path(p).is_absolute() else Path(p)
    if str(p).endswith('.gz'):
        with gzip.open(p, 'rt') as g: return json.load(g)
    return json.loads(p.read_text())


def sha(p):
    h = hashlib.sha256()
    with open(REPO / p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def get(obj, path):
    for k in (s.replace('~1', '/') for s in str(path).split('/')):        # '~1' escapes a '/' inside a key (JSON-pointer style)
        obj = obj[int(k)] if isinstance(obj, list) else obj[k]
    return obj


def macro_name(s):
    """LaTeX macro names: letters only."""
    assert s.isalpha(), s
    return s


def fmt_num(fmt, v, rnd=None):
    """Round 22 B69: the printed text of a claim_map number. rnd None: fmt as is (round half to even on the binary value). rnd 'up' / 'down'
    (a bound printed after <=, 'at most', ... / >=, 'at least', ...): directed rounding to the decimals of a fixed-point fmt '{:.Nf}', with a
    1e-9 tolerance so that an exact value such as 0.20 is not pushed to the next step (up: ceil(v - 1e-9); down: floor(v + 1e-9))."""
    if rnd is None: return fmt.format(v)
    import math
    m = re.fullmatch(r'\{:\.(\d+)f\}', fmt); assert m and rnd in ('up', 'down'), (fmt, rnd)
    q = 10 ** int(m[1]); x = math.ceil((v - 1e-9) * q) if rnd == 'up' else math.floor((v + 1e-9) * q)
    return fmt.format(x / q)


def pnum(v, nd=2):
    """Round 15 (LEAD_ROUND15 D1): a proportion that is not exactly 0 or 1 but prints as 0.00 or 1.00 gets three decimals, and four if it
    still prints as 0.000 or 1.000; anything else prints with nd decimals. Use pdec(v) for the matching interval decimals."""
    s = f'{v:.{nd}f}'
    if v in (0, 1) or float(s) not in (0.0, 1.0): return s
    for k in (3, 4):
        s = f'{v:.{k}f}'
        if float(s) not in (0.0, 1.0): break
    return s


def pdec(v, nd=2):
    """Decimals pnum(v, nd) uses."""
    s = pnum(v, nd); return len(s.split('.')[1]) if '.' in s else 0


def fmt_ci(lo, hi, value=None, cp=False, nd=2):
    """Round 7 B15: interval text. A Clopper-Pearson interval at a boundary proportion prints its trivial end as 0 or 1 and its non-trivial
    end with three decimals ([0.998, 1], [0, 0.002]); any other interval whose ends would print equal at nd decimals gets more decimals
    (3, then 4), and an end that is exactly 0 or 1 is then printed as 0 or 1. No table prints [1.00, 1.00] or [0.00, 0.00]."""
    if cp and value in (0.0, 1.0): return f'[{lo:.3f}, 1]' if value == 1.0 else f'[0, {hi:.3f}]'
    for k in (nd, 3, 4):
        a, b = f'{lo:.{k}f}', f'{hi:.{k}f}'
        if a != b: break
    if k > nd: a, b = ('0' if lo == 0 else '1' if lo == 1 else a), ('0' if hi == 0 else '1' if hi == 1 else b)
    return f'[{a}, {b}]'
