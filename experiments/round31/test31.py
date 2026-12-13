"""Unit tests of round-31 analysis code on synthetic inputs (CPU; run via sbatch + srun)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0]]
from lib31 import *          # noqa: E402
import a31                   # noqa: E402
import b31                   # noqa: E402
from collections import Counter


def t_design():
    sc = design('conf31', ITEMS_CONF, FAM_CONF); assert len(sc) == 168 and len({s['scene_id'] for s in sc}) == 168
    assert Counter(s['start_state'] for s in sc) == {d: 24 for d in range(7)}
    fd = Counter((s['family'], s['start_state']) for s in sc); assert set(fd.values()) == {3} and len(fd) == 56
    assert Counter((s['item'], s['family']) for s in sc).most_common(1)[0][1] == 1
    rep = [s for s in sc if in_repeat(s)]; assert len(rep) == 21 and len({s['item'] for s in rep}) == 21 and len({s['family'] for s in rep}) == 8
    assert sc == design('conf31', ITEMS_CONF, FAM_CONF)                      # deterministic
    assert sc == rows(scene_file('conf31'))                                  # file equals the generator


def t_scoring():
    s = rows(scene_file('conf31'))[0]; x = s['start_state']; cb = books(s)['LKA']['code']
    assert copy_ok31(dict(text=render(s, x), ended=True), s, x) and not copy_ok31(dict(text=render(s, x), ended=False), s, x)
    assert lk_ok31(dict(text=f' {cb[x]}\n', ended=True), s, 'LKA', x)
    wrong = cb[(x + 1) % 7]; out = next(c for c in CODES if c not in cb)
    assert lk_class31(dict(text=wrong, ended=True), s, 'LKA', x) == 'in_table_wrong'
    assert lk_class31(dict(text=out, ended=True), s, 'LKA', x) == 'out_of_table_letter'
    assert lk_class31(dict(text='The code is', ended=False), s, 'LKA', x) == 'truncated'
    assert lk_class31(dict(text=f'{cb[x]}.', ended=True), s, 'LKA', x) == 'not_single_letter'
    assert set(books(s)['LKA']['code']).isdisjoint([]) and all(a != b for a, b in zip(books(s)['LKA']['code'], books(s)['LKB']['code']))


def t_cells_boot():
    A = np.array([1, 1, 0, 0, 1], bool); B = np.array([1, 0, 1, 0, 0], bool); m = np.array([1, 1, 1, 1, 0], bool)
    assert a31.cells4(A, B, m) == {'11': 1, '10': 1, '01': 1, '00': 1}
    item = np.repeat(np.arange(21), 8); dL = np.zeros((3, 168)); dL[:, ::4] = 1
    v = dL.sum(1).mean() / 168; lo, hi = a31.boot_items(dL, item, 500, 1); assert lo <= v <= hi and abs(v - .25) < 1e-9
    fam = np.tile(np.arange(8), 21); lo2, hi2 = a31.boot_twoway(dL, item, fam, 300, 2); assert lo2 <= .25 + 1e-9 and hi2 >= .25 - 1e-9
    z = np.zeros((3, 168)); assert a31.boot_items(z, item, 100, 3) == [0.0, 0.0]
    d = np.array([1., 0., 1., 0.]); lo3, hi3 = b31.boot(d, 400, 4); assert 0 <= lo3 <= .5 <= hi3 <= 1


def t_lap():
    F = [dict(LKA=np.array([True, True]), LKB=np.array([True, k < 9])) for k in range(14)]
    A = a31.lap(F, 0, 7, ('LKA', 'LKB')); B = a31.lap(F, 7, 14, ('LKA', 'LKB')); assert A.tolist() == [True, True] and B.tolist() == [True, False]


if __name__ == '__main__':
    require_slurm()
    for t in (t_design, t_scoring, t_cells_boot, t_lap): t(); print('ok', t.__name__, flush=True)
    print('all tests pass', flush=True)
