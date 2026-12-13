"""Round 30 shared machinery (experiments/round30/PLAN.md section 1). Imports round-29 / round-27 modules read only (sys.path); writes
only under this directory (R30). One renderer (render) for every round-30 scene: COPY targets, slot positions, clean latents, prompts,
controls and editors all use it."""
import random
import re
import sys
import time
from pathlib import Path

R30 = Path(__file__).resolve().parent
R29 = R30.parent / 'round29'
if str(R29) not in sys.path: sys.path.insert(0, str(R29))
from lib29 import *            # noqa: E402,F401  (torch, np, S, dlib, Ev, lib27d, A29Engine, CODES, codebooks, lk_parse, boot2, ...)
import lib29                   # noqa: E402

D = 'weekday'
N = 7
LAYER = {'qwen3_32b': 28, 'gemma': 5}
BOOT30 = 3003
TASKS5 = ('COPY', 'PREV', 'NEXT', 'LKA', 'LKB')
MAXNEW30 = {'COPY': 64, 'PREV': 16, 'NEXT': 16, 'LKA': 8, 'LKB': 8}
DAYS = [S.word(D, i) for i in range(7)]

# ---------------------------------------------------------------- items and template families (PLAN section 1; fixed before any model run)
OLD_ITEMS = ['book', 'lamp', 'ticket', 'parcel', 'sensor', 'cup', 'box', 'key']
NEW_DEV = ['kettle', 'violin', 'helmet', 'ladder', 'compass', 'blanket', 'trophy', 'bucket', 'candle', 'mirror', 'wallet', 'hammer']
NEW_CONF = ['anchor', 'basket', 'blender', 'cabinet', 'camera', 'carpet', 'drone', 'guitar', 'jacket', 'kayak', 'lantern', 'magnet',
            'microscope', 'notebook', 'pillow', 'printer', 'rocket', 'saddle', 'scooter', 'telescope', 'toaster', 'trumpet', 'umbrella', 'whistle']
RESERVE_ITEMS = ['backpack', 'bicycle', 'clock', 'globe', 'hammock', 'kite', 'puzzle', 'statue']
ID_FAMILY = 'The {item} event is scheduled for'
FAM_DEV = ['The {item} meeting has been booked for', 'We expect the {item} shipment to arrive on', 'Last week the {item} training was set for',
           'The team scheduled the {item} launch for']
FAM_CONF = ['Our records show that the {item} review falls on', 'According to the newsletter, the {item} workshop takes place on',
            'After several delays, the {item} inspection was moved to', 'The committee agreed to hold the {item} auction on',
            'In the shared calendar, the {item} demonstration appears on', 'Everyone was told that the {item} pickup would happen on',
            'The final rehearsal with the {item} is planned for', 'As noted in the logbook, the {item} repair is due on']
RESERVE_FAM = ['The museum opened the {item} exhibit on', 'Rain postponed the {item} parade until']
CONDS = ('ID', 'new_item', 'new_template', 'both_new')
SPLIT_SEED = {'dev30': 3002, 'conf30': 3001}
BLOCKS_PER_DAY = {'dev30': 12, 'conf30': 24}


# ---------------------------------------------------------------- renderer (PLAN section 1)
def prefix_text(sc): return sc['family'].format(item=sc['item'])


def render(sc, x):
    """the scene's sentence at state x; the ID family reproduces the round-27 template 0 exactly."""
    q = int(sc['quantity']); tail = 'There is 1 copy.' if q == 1 else f'There are {q} copies.'
    return f"{prefix_text(sc)} {DAYS[x]}. Its status is {sc['status']}. The {sc['item']} is {sc['color']}. {tail}"


def content(task, sc, x):
    sent = render(sc, x)
    if task in ('COPY', 'PREV', 'NEXT'): return PROMPTS[task].format(S=sent, unit=UNIT[D])
    if task in LK:
        cb = codebooks(sc, D)[task]; rows_ = '\n'.join(f'{DAYS[i]} = {cb["code"][i]}' for i in cb['order'])
        return f'{sent}\n\nUse the following codebook to encode the {NOUN[D]} mentioned in the sentence above.\n\n{rows_}\n\nOutput only the corresponding code.'
    raise ValueError(task)


def copy_ok(o, sc, target): return bool(o['ended'] and Ev.ws_norm(o['text']) == Ev.ws_norm(render(sc, target)))


# ---------------------------------------------------------------- scenes (PLAN sections 2 and 5)
def history_contexts():
    """(object, colour, quantity, status) of every earlier weekday world: the main checkout's world files and this worktree's (rounds 27-29)."""
    used = set(); files = []
    for root in (EXP, R30.parent):
        for f in sorted(root.glob('*/data/**/worlds*.jsonl')):
            if 'round30' in str(f): continue
            n = 0
            for w in rows(f):
                if w.get('domain') == D: used.add((w['object'], w['color'], int(w['quantity']), w['status'])); n += 1
            if n: files.append(str(f))
    return used, files


def editor_contexts():
    """Amendment 0 (PLAN): contexts of the frozen editors' train / dev worlds (round 27, weekday) and of the round-29 confirmation worlds."""
    ed = {(w['object'], w['color'], int(w['quantity']), w['status']) for sp in ('train', 'dev') for w in worlds5(D, sp)}
    return ed | {(w['object'], w['color'], int(w['quantity']), w['status']) for w in rows(lib29.wfile29(D))}


def make_scenes(split, items_new, fams_new, exclude=()):
    """split dev30 / conf30: blocks = 7 start days x BLOCKS_PER_DAY; four scenes per block (CONDS) sharing everything but item / family."""
    used = editor_contexts() | set(exclude); rng = random.Random(SPLIT_SEED[split]); K = BLOCKS_PER_DAY[split]; out = []; ctx = set()
    for b in range(7 * K):
        i = b % K; x0 = b // K; old = OLD_ITEMS[i % 8]
        for _try in range(100000):
            c = rng.choice(S.COLORS); q = rng.randint(2, 9); st = rng.choice(S.STATUSES)
            if (old, c, q, st) not in used and (old, c, q, st) not in ctx: break
        else: raise SystemExit(f"no unused context for {old}")
        ctx.add((old, c, q, st)); people = rng.sample(S.NAMES, 3); wid = f'wd_{split}_b{b:03d}'
        for cond in CONDS:
            item = old if cond in ('ID', 'new_template') else items_new[i]
            fam = ID_FAMILY if cond in ('ID', 'new_item') else fams_new[i % len(fams_new)]
            out.append(dict(domain=D, world_id=wid, scene_id=f'{wid}_{cond}', block=b, cond=cond, split=split, item=item, family=fam,
                            object=item, people=people, color=c, quantity=q, status=st, start_state=x0))
    return out


def make_test_worlds(n_per_day=24, seed=3004, exclude=()):
    """P1-A test set: new ID worlds (old items, ID family), contexts unseen in the editors. train / dev worlds, the round-29 confirmation worlds and `exclude` (Amendment 0)."""
    used = editor_contexts() | set(exclude); rng = random.Random(seed); out = []
    for b in range(7 * n_per_day):
        x0 = b // n_per_day; old = OLD_ITEMS[b % 8]
        for _try in range(100000):
            c = rng.choice(S.COLORS); q = rng.randint(2, 9); st = rng.choice(S.STATUSES)
            if (old, c, q, st) not in used: break
        else: raise SystemExit(f"no unused context for {old}")
        used.add((old, c, q, st)); wid = f'wd_test30_b{b:03d}'
        out.append(dict(domain=D, world_id=wid, scene_id=f'{wid}_ID', block=b, cond='ID', split='test30', item=old, family=ID_FAMILY, object=old,
                        people=rng.sample(S.NAMES, 3), color=c, quantity=q, status=st, start_state=x0))
    return out


def scene_file(name): return R30 / f'data/{name}.jsonl'


def scenes(name): return rows(scene_file(name))


# ---------------------------------------------------------------- tokenizer checks (PLAN section 1)
def raw_ids(eng, text):
    eng.kind = 'RAW'; return eng.ids(text)


def slot_pos(eng, sc):
    """the single position at which the seven COPY prompts differ (None unless equal length, one differing position)."""
    seqs = [raw_ids(eng, content('COPY', sc, x)) for x in range(N)]
    if len({len(s) for s in seqs}) != 1: return None
    diff = sorted({i for s in seqs for i in range(len(s)) if s[i] != seqs[0][i]}); return diff[0] if len(diff) == 1 else None


def task_prefix_ok(eng, sc, p):
    for x in range(N):
        ref = raw_ids(eng, content('COPY', sc, x))[:p + 1]
        for t in TASKS5[1:]:
            if raw_ids(eng, content(t, sc, x))[:p + 1] != ref: return False
    return True


def pre_slot(eng, sc, p): return tuple(raw_ids(eng, content('COPY', sc, sc['start_state']))[:p])


# ---------------------------------------------------------------- generation (round-29 engine, RAW user messages)
@torch.no_grad()
def gen(eng, task, scs, states, pos=None, layer=None, V=None, bs=48, max_new=None):
    eng.kind, eng.dom, eng.max_new = 'RAW', D, max_new or MAXNEW30[task]; out = []
    try:
        for lo in range(0, len(scs), bs):
            texts = [content(task, s, x) for s, x in zip(scs[lo:lo + bs], states[lo:lo + bs])]
            out += eng.generate(texts) if V is None else eng.generate(texts, pos[lo:lo + bs], layer, V[lo:lo + bs].float())
    finally:
        eng.set('COPY', D)
    return out


@torch.no_grad()
def gen_texts(eng, texts, pos=None, layer=None, V=None, bs=48, max_new=16):
    """greedy outputs of full user messages (RAW), with the new token ids, EOS reached, length and stop reason (P0-B)."""
    eng.kind, eng.dom, eng.max_new = 'RAW', D, max_new; out = []
    try:
        for lo in range(0, len(texts), bs):
            ids, am = eng.batch(texts[lo:lo + bs]); hk = None
            if V is not None:
                off = ids.shape[1] - am.sum(1); p = (torch.as_tensor(pos[lo:lo + bs], device='cuda') + off).long(); hk = eng._hook(layer, p, V[lo:lo + bs].float().cuda())
            try:
                o = eng.model.generate(input_ids=ids, attention_mask=am, max_new_tokens=max_new, do_sample=False, num_beams=1,
                                       eos_token_id=list(eng.stop), pad_token_id=eng.tok.pad_token_id)
            finally:
                if hk is not None: hk.remove()
            for row in o[:, ids.shape[1]:].tolist():
                cut = next((i for i, t in enumerate(row) if t in eng.stop), None); body = row[:cut] if cut is not None else row
                out.append(dict(text=eng.tok.decode(body, skip_special_tokens=True).strip(), ended=cut is not None, tokens=body,
                                length=len(body), stop='eos' if cut is not None else 'length'))
    finally:
        eng.set('COPY', D)
    return out


@torch.no_grad()
def cand_logprob(eng, texts, cands, pos=None, layer=None, V=None, bs=8):
    """(n, len(cands)) summed log-probability of each candidate as the whole assistant answer (candidate tokens + end of turn),
    teacher forced, with the same slot patch as the generation (constrained readout, P0-B)."""
    eng.kind = 'RAW'; eot = eng.tok.convert_tokens_to_ids(eng.eot); C = [eng.tok(c, add_special_tokens=False)['input_ids'] + [eot] for c in cands]
    out = torch.zeros(len(texts), len(cands), dtype=torch.float64)
    try:
        for lo in range(0, len(texts), bs):
            P_ = [eng.ids(t) for t in texts[lo:lo + bs]]; seqs = []; meta = []
            for i, a in enumerate(P_):
                for j, c in enumerate(C): seqs.append(a + c); meta.append((i, j, len(a), len(c)))
            n = max(len(s) for s in seqs); pad = eng.tok.pad_token_id
            ids = torch.full((len(seqs), n), pad, dtype=torch.long); am = torch.zeros((len(seqs), n), dtype=torch.long); pp = []
            for r, (s, (i, j, la, lc)) in enumerate(zip(seqs, meta)):
                o = n - len(s); ids[r, o:] = torch.tensor(s); am[r, o:] = 1
                if V is not None: pp.append(o + pos[lo + i])
            hk = eng._hook(layer, torch.tensor(pp, device='cuda'), V[lo:lo + bs].float().cuda().repeat_interleave(len(C), 0)) if V is not None else None
            try: lp = torch.log_softmax(eng.model(input_ids=ids.cuda(), attention_mask=am.cuda()).logits.float(), -1)
            finally:
                if hk is not None: hk.remove()
            for r, (i, j, la, lc) in enumerate(meta):
                tgt = ids[r, n - lc:].cuda(); out[lo + i, j] = float(lp[r, n - lc - 1:n - 1].gather(1, tgt[:, None]).sum())
    finally:
        eng.set('COPY', D)
    return out


def gen_full(eng, task, scs, states, pos=None, layer=None, V=None, bs=48, max_new=16):
    return gen_texts(eng, [content(task, s, x) for s, x in zip(scs, states)], pos, layer, V, bs, max_new)


@torch.no_grad()
def latents(eng, scs, states, pos, layer, bs=64):
    """(n, dim) slot latents after layer of the COPY prompts of (scene, state) pairs."""
    eng.kind = 'RAW'; out = []
    try:
        for lo in range(0, len(scs), bs):
            texts = [content('COPY', s, x) for s, x in zip(scs[lo:lo + bs], states[lo:lo + bs])]
            out.append(eng.latents(texts, pos[lo:lo + bs], [layer])[layer])
    finally:
        eng.set('COPY', D)
    return torch.cat(out).double()


def clean_codes(eng, scs, pos, layer):
    """(n_scenes, N, dim): the clean slot latent of every state of every scene (same prefix)."""
    per = [latents(eng, scs, [x] * len(scs), pos, layer) for x in range(N)]; return torch.stack(per, 1)


# ---------------------------------------------------------------- parsing (PLAN section 1)
STRICT = re.compile(r'([A-Z])')


def lk_strict(text): m = STRICT.fullmatch(text.strip()); return m.group(1) if m else None


def parse(task, o, sc, target, x0):
    t = o['text']
    if task == 'COPY':
        ok = copy_ok(o, sc, target); return dict(ok=ok, text=t, ended=o['ended'])
    if task in LK:
        cb = codebooks(sc, D)[task]['code']; L1 = lk_parse(t); Ls = lk_strict(t)
        return dict(ok=Ls == cb[target], ok_first=L1 == cb[target], ans=Ls, ans_first=L1, src=L1 == cb[x0], text=t)
    a = lib27d.answer(t, D); want = -1 if task == 'PREV' else 1
    return dict(ok=a == (target + want) % N, ans=a, text=t, ended=o['ended'])


def eval_tasks(eng, scs, prompt_states, targets, x0s, pos=None, layer=None, V=None, tasks=TASKS5):
    out = {}
    for t in tasks:
        o = gen(eng, t, scs, prompt_states, pos, layer, V)
        out[t] = [parse(t, oo, s, tg, x0) for oo, s, tg, x0 in zip(o, scs, targets, x0s)]
    return out


def okv(recs, t, key='ok'): return np.array([r[key] for r in recs[t]], dtype=bool)


def m_of(recs, key='ok'): return okv(recs, 'COPY') & okv(recs, 'LKA', key) & okv(recs, 'LKB', key)


def boot_blocks(per_seed, reps=2000, seed=BOOT30, alpha=0.05, clusters=None):
    """two-level bootstrap: seeds, then blocks (or clusters of blocks: one cluster resample shared by the seeds of a replicate)."""
    A = np.asarray(per_seed, dtype=float); K, W = A.shape; rng = np.random.default_rng(seed); est = np.empty(reps)
    if clusters is None: groups = [np.array([j]) for j in range(W)]
    else:
        keys = sorted(set(clusters)); groups = [np.array([j for j in range(W) if clusters[j] == k]) for k in keys]
    G = len(groups)
    for r in range(reps):
        si = rng.integers(K, size=K); gi = rng.integers(G, size=G); wi = np.concatenate([groups[g] for g in gi]); est[r] = A[si][:, wi].mean()
    lo, hi = 100 * alpha / 2, 100 * (1 - alpha / 2)
    return dict(mean=float(A.mean()), ci=[float(np.percentile(est, lo)), float(np.percentile(est, hi))], level=1 - alpha, seeds=K, blocks=W,
                groups=G, per_seed=[float(x) for x in A.mean(1)], reps=reps)
