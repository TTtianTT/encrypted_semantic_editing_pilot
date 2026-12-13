"""Round 29 shared machinery (experiments/round29/PLAN.md). Imports round-27 modules read-only (sys.path); writes only under this
directory (R29). Data: confirm29 worlds (PLAN 1.1), codebooks (1.2), prompts (1.3), parsing (1.4), two-level bootstrap (2.7)."""
import random
import re
import sys
import time
from pathlib import Path

R29 = Path(__file__).resolve().parent
R27 = R29.parent / 'round27'
if str(R27) not in sys.path: sys.path.insert(0, str(R27))
from lib27d import *          # noqa: E402,F401  (torch, np, S, dlib, Ev, E1Engine, PROMPTS, UNIT, LV, ...)
import lib27d                 # noqa: E402

CONF = 'confirm29'
CODES = list('BCDEFGHJKLMNPQRSTUVWXYZ')             # 23 upper-case letters without A, I, O
NOUN = {'weekday': 'day', 'month': 'month'}
UNITS = {'weekday': 'days', 'month': 'months'}
WSEED = {'weekday': 2901, 'month': 2902}
BOOT29 = 2903
PERM_SEED = 2904
TASKS = ('COPY', 'PREV', 'NEXT', 'LKA', 'LKB', 'P2', 'M2')
MAXNEW29 = {'COPY': 64, 'PREV': 16, 'NEXT': 16, 'LKA': 8, 'LKB': 8, 'P2': 16, 'M2': 16}
LK = ('LKA', 'LKB')
SHIFT = ('P2', 'M2')


def rdump(rel, value): dump(R29 / rel, value)


def rjson(rel): return read(R29 / rel)


# ---------------------------------------------------------------- worlds (PLAN 1.1)
def history_contexts(d):
    """(object, colour, quantity, status) of every historical world of domain d (all experiments' world files, main checkout)."""
    used = set(); files = []
    for f in sorted(EXP.glob('*/data/**/worlds*.jsonl')):
        n = 0
        for w in rows(f):
            if w.get('domain') == d: used.add((w['object'], w['color'], int(w['quantity']), w['status'])); n += 1
        if n: files.append(str(f.relative_to(EXP)))
    return used, files


def wfile29(d): return R29 / f'data/{d}/worlds.jsonl'


def make_worlds(d, n=160):
    f = wfile29(d)
    if f.exists(): return rows(f)
    used, files = history_contexts(d)
    cand = sorted((o, c, q, st) for o in S.OBJECTS for c in S.COLORS for q in range(1, 13) for st in S.STATUSES if (o, c, q, st) not in used)
    rng = random.Random(WSEED[d]); pick = rng.sample(cand, n); N = len(S.states(d)); out = []
    for i, (o, c, q, st) in enumerate(pick):
        out.append(dict(domain=d, people=rng.sample(S.NAMES, 3), object=o, color=c, quantity=q, status=st, start_state=rng.randrange(N),
                        world_id=f'{d}_c29_{i:04d}', split=CONF))
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(''.join(json.dumps(w) + '\n' for w in out))
    rdump(f'data/{d}/provenance.json', dict(domain=d, n=n, seed=WSEED[d], history_files=files, history_contexts=len(used),
                                            template0_contexts_q1_9=len(S.OBJECTS) * len(S.COLORS) * 9 * len(S.STATUSES),
                                            candidates=len(cand), candidates_q1_9=sum(1 for x in cand if x[2] <= 9),
                                            picked_q1_9=sum(1 for x in pick if x[2] <= 9), picked_q10_12=sum(1 for x in pick if x[2] >= 10),
                                            overlap_with_history=sum(1 for x in pick if x in used), sha256=sha(f)))
    return out


def worlds29(d, split):
    if split == CONF: return rows(wfile29(d))
    return worlds5(d, split)


# ---------------------------------------------------------------- codebooks (PLAN 1.2)
def codebooks(w, d):
    N = len(S.states(d)); rng = random.Random(f"cb29/{w['world_id']}")
    A = rng.sample(CODES, N)
    while True:
        B = rng.sample(CODES, N)
        if all(a != b for a, b in zip(A, B)): break
    return dict(LKA=dict(code=A, order=rng.sample(range(N), N)), LKB=dict(code=B, order=rng.sample(range(N), N)))


def code_check(tok):
    return {L: dict(bare=len(tok.encode(L, add_special_tokens=False)), after_eq=len(tok.encode(' = ' + L, add_special_tokens=False)) - len(tok.encode(' =', add_special_tokens=False)))
            for L in CODES}


# ---------------------------------------------------------------- prompts (PLAN 1.3)
def content29(task, w, s, d):
    sent = lib27d.ren(w, s)
    if task in ('COPY', 'PREV', 'NEXT'): return PROMPTS[task].format(S=sent, unit=UNIT[d])
    if task in LK:
        cb = codebooks(w, d)[task]; rows_ = '\n'.join(f'{S.word(d, i)} = {cb["code"][i]}' for i in cb['order'])
        return f'{sent}\n\nUse the following codebook to encode the {NOUN[d]} mentioned in the sentence above.\n\n{rows_}\n\nOutput only the corresponding code.'
    if task in SHIFT:
        rel = 'after' if task == 'P2' else 'before'
        return f'{sent}\n\nWhich {UNIT[d]} comes two {UNITS[d]} {rel} the one in the sentence above? Answer with one word.'
    raise ValueError(task)


class A29Engine(E1Engine):
    """E1Engine (template ids) whose user message is given in full (kind 'RAW')."""
    def content(self, text): return text if self.kind == 'RAW' else super().content(text)


@torch.no_grad()
def gen29(eng, d, task, ws, states, pos=None, layer=None, V=None, bs=48):
    """outputs [{text, ended}] for task prompts of (world, state) pairs, optionally with the slot after layer replaced by V (n, dim)."""
    eng.kind, eng.dom, eng.max_new = 'RAW', d, MAXNEW29[task]; out = []
    try:
        for lo in range(0, len(ws), bs):
            texts = [content29(task, w, s, d) for w, s in zip(ws[lo:lo + bs], states[lo:lo + bs])]
            out += eng.generate(texts) if V is None else eng.generate(texts, pos[lo:lo + bs], layer, V[lo:lo + bs].float())
    finally:
        eng.set('COPY', d)
    return out


def token_check29(eng, d, ws, pos, tasks=TASKS):
    """every world and state: ids of every task prompt equal the COPY prompt's ids up to and including the slot."""
    bad = 0; worst = []
    for w, p in zip(ws, pos):
        for s in S.states(d):
            eng.kind = 'RAW'; I = {t: eng.ids(content29(t, w, s, d)) for t in tasks}
            if any(I[t][:p + 1] != I['COPY'][:p + 1] for t in tasks): bad += 1; worst.append(w['world_id'])
    eng.set('COPY', d); return dict(worlds=len(ws), prefix_differs=bad, failing_worlds=sorted(set(worst)), passes=bad == 0)


# ---------------------------------------------------------------- parsing (PLAN 1.4)
LETTER = re.compile(r'(?<![A-Za-z])([A-Z])(?![A-Za-z])')


def lk_parse(text):
    m = LETTER.search(text); return m.group(1) if m else None


def lk_class(letter, text, cb, d, target, x0):
    code = cb['code']
    if letter is not None:
        if letter == code[target]: return 'correct'
        if letter == code[x0]: return 'source'
        return 'other_code' if letter in code else 'not_in_table'
    a = lib27d.answer(text, d)
    if a is None: return 'none'
    return 'target_word' if a == target else 'state_word'


def parse_out(task, o, w, d, target, x0):
    """one decoded output -> compact record: ok (correct for the target), ans (parsed answer), cls (category)."""
    t = o['text']
    if task == 'COPY':
        ok = bool(dlib.success(o, w, target, d)); st = Ev.parse_state(t, d)[0]
        return dict(ok=ok, ans=st, cls='correct' if ok else ('source' if st == x0 else 'none' if st is None else 'other'))
    if task in LK:
        cb = codebooks(w, d)[task]; L = lk_parse(t); c = lk_class(L, t, cb, d, target, x0); return dict(ok=c == 'correct', ans=L, cls=c)
    a = lib27d.answer(t, d); N = len(S.states(d))
    want = {'PREV': -1, 'NEXT': 1, 'P2': 2, 'M2': -2}[task]; good = (target + want) % N; src = (x0 + want) % N
    c = 'correct' if a == good else 'source' if a == src else 'echo' if a == target else 'none' if a is None else 'other'
    return dict(ok=a == good, ans=a, cls=c)


# ---------------------------------------------------------------- two-level bootstrap (PLAN 2.7)
def boot2(per_seed, reps=BOOT_N, seed=BOOT29):
    """per_seed: list of equal-length per-world arrays (one per seed; worlds aligned). Resample seeds, then worlds (one world resample
    shared by the seeds of a replicate). Returns mean of seed means and the 95% percentile interval."""
    A = np.asarray(per_seed, dtype=float); K, W = A.shape; rng = np.random.default_rng(seed); est = np.empty(reps)
    for r in range(reps):
        si = rng.integers(K, size=K); wi = rng.integers(W, size=W); est[r] = A[si][:, wi].mean()
    return dict(mean=float(A.mean()), ci95=[float(np.percentile(est, 2.5)), float(np.percentile(est, 97.5))], seeds=K, worlds=W,
                per_seed=[float(x) for x in A.mean(1)])


def boot1(values, reps=BOOT_N, seed=BOOT29):
    a = np.asarray(values, dtype=float); rng = np.random.default_rng(seed); W = len(a); idx = rng.integers(W, size=(reps, W)); est = a[idx].mean(1)
    return dict(mean=float(a.mean()), k=int(a.sum()) if set(np.unique(a)) <= {0, 1} else None, n=W,
                ci95=[float(np.percentile(est, 2.5)), float(np.percentile(est, 97.5))])


def gpu_seconds(t0):
    torch.cuda.synchronize(); return time.time() - t0
