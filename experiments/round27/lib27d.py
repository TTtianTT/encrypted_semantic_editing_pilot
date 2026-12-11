"""Round 27 E1 machinery (paper/LEAD_ROUND27.md section 5, B97): use transfer in decoder-only models.
Prompts (the model's own chat template, user message below, generation prompt; v16's template-ids encoding, lib16.DEngine16): the
sentence S first, so the prefix up to and including the slot token is the same in the three prompts (checked on token ids):
  COPY "{S}\\n\\nRepeat the sentence above exactly."  -> S
  PREV "{S}\\n\\nWhich {unit} comes right before the one in the sentence above? Answer with one word."  -> pred(x)
  NEXT "{S}\\n\\nWhich {unit} comes right after the one in the sentence above? Answer with one word."  (descriptive)
  unit: weekday 'day of the week', month 'month'. Answer of PREV / NEXT: the first state word of the output (case-insensitive, whole word;
  None if there is none). COPY success: dlib.success (generation ended and the output equals the target sentence, whitespace-normalised).
Edits replace the slot's residual after layer l during the prefill (dlib hook), as in rounds 9, 15 and 16.
Editors at l on the COPY prompt, training worlds (round 9's do_prep.train_editor, the rounds 15/16 decoder-only settings: slot rank-16
affine, AdamW 1e-3, batch 8, clip 1; C1: one-step CE, plus / minus alternating, 600 updates; C3-U4: unrolled CE + canonical L2, 1200 updates;
admission as do_prep: C1 dev single >= 0.90, C3-U4 dev plus R_4 >= 0.90, one retrain with twice the updates), plus
  C1-P: C1 with the update projected onto S_l, the top N-1 principal directions of the world-centred clean slot latents of the training
  worlds at l: v <- v + P_S(b + U V v);
S-RRR-(N-1), S-RRR-(N-2): lib11.fit_srrr_X on the training latents (closed form)."""
import re
import random
import lib16
from lib16 import *
import do_prep as DP
from do_sim import readout_fn
from lib9 import fit_srrr_X, next_idx, gram_planes, cbar_of, slot_pair

PROMPTS = {'COPY': '{S}\n\nRepeat the sentence above exactly.',
           'PREV': '{S}\n\nWhich {unit} comes right before the one in the sentence above? Answer with one word.',
           'NEXT': '{S}\n\nWhich {unit} comes right after the one in the sentence above? Answer with one word.'}
UNIT = {'weekday': 'day of the week', 'month': 'month'}
MAXNEW = {'COPY': 64, 'PREV': 16, 'NEXT': 16}
LV = {'gemma': 10, 'qwen3_32b': 28, 'gemma3_12b': 18}        # the layer of rounds 9/15 (Gemma 2 2B), 16 (Qwen3 32B), 15 (Gemma 3 12B)
E1_SEEDS = (84, 85, 86)
SEEDS = {'gemma': E1_SEEDS, 'qwen3_32b': (87, 88, 89), 'gemma3_12b': (87, 88, 89)}       # B101 (round 28): seeds 87-89 for the second model
VARIANTS = {'gemma': (('C1', 600), ('C3U4', 1200), ('C1P', 600)), 'qwen3_32b': (('C1', 600), ('C3U4', 1200)), 'gemma3_12b': (('C1', 600), ('C3U4', 1200))}   # B101: no C1-P
CONF1 = 'confirm7'


def ren(w, s): return S.render(w, s, 0)


class E1Engine(lib16.DEngine16):
    """DEngine16 (template ids) with the round-27 prompts; set .kind and .dom before encoding."""
    encoding = 'template-ids, round-27 prompts'

    def __init__(self, model, load_model=True):
        super().__init__(model, max_new_tokens=64, load_model=load_model); self.kind = 'COPY'; self.dom = 'weekday'

    def content(self, text): return PROMPTS[self.kind].format(S=text, unit=UNIT[self.dom])

    def prompt(self, text):
        return self.tok.apply_chat_template([dict(role='user', content=self.content(text))], tokenize=False, add_generation_prompt=True, **self.kw)

    def ids(self, text):
        return lib16.as_ids(self.tok.apply_chat_template([dict(role='user', content=self.content(text))], tokenize=True, add_generation_prompt=True, **self.kw))

    def set(self, kind, d):
        self.kind, self.dom, self.max_new = kind, d, MAXNEW[kind]; return self


def answer(text, d):
    """first state word of the output (index) or None."""
    t = text.lower(); best = None
    for i, s in enumerate(S.states(d)):
        m = re.search(r'\b' + re.escape(S.word(d, s).lower()) + r'\b', t)
        if m and (best is None or m.start() < best[0]): best = (m.start(), i)
    return None if best is None else best[1]


def pred_of(d, x): return S.advance(d, x, 'minus')


def token_check(eng, d, ws):
    """per world: the slot position for each prompt kind (dlib.slot_position), equality of the ids up to and including the slot across the
    three kinds for every state, and the first index where the kinds differ."""
    bad = dict(no_slot=0, slot_differs=0, prefix_differs=0); first_diff = []
    for w in ws:
        P = {k: dlib.slot_position(eng.set(k, d), w, d) for k in PROMPTS}
        if any(p is None for p in P.values()): bad['no_slot'] += 1; continue
        if len(set(P.values())) != 1: bad['slot_differs'] += 1; continue
        p = P['COPY']
        for s in S.states(d):
            I = {k: eng.set(k, d).ids(ren(w, s)) for k in PROMPTS}
            if any(I[k][:p + 1] != I['COPY'][:p + 1] for k in PROMPTS): bad['prefix_differs'] += 1
            a, b = I['COPY'], I['PREV']; first_diff.append(next(i for i in range(min(len(a), len(b))) if a[i] != b[i]) - p)
    eng.set('COPY', d)
    return dict(worlds=len(ws), **bad, passes=all(v == 0 for v in bad.values()), first_diff_after_slot=dict(min=min(first_diff), max=max(first_diff)) if first_diff else None)


def positions(eng, d, ws):
    eng.set('COPY', d); return [dlib.slot_position(eng, w, d) for w in ws]


@torch.no_grad()
def gen(eng, kind, d, ws, states, pos=None, layer=None, V=None, bs=48):
    """outputs for the prompts (kind) of (world, state) pairs, optionally with the slot latent after layer replaced by V (n, dim)."""
    eng.set(kind, d); out = []
    for lo in range(0, len(ws), bs):
        texts = [ren(w, s) for w, s in zip(ws[lo:lo + bs], states[lo:lo + bs])]
        if V is None: out += eng.generate(texts)
        else: out += eng.generate(texts, pos[lo:lo + bs], layer, V[lo:lo + bs].float())
    eng.set('COPY', d); return out


@torch.no_grad()
def latents_at(eng, kind, d, ws, pos, layers, bs=64):
    """(W, N, dim) float64 slot latents after each layer, prompts of kind."""
    eng.set(kind, d); per = {l: [] for l in layers}
    for s in S.states(d):
        z = {l: [] for l in layers}
        for lo in range(0, len(ws), bs):
            o = eng.latents([ren(w, s) for w in ws[lo:lo + bs]], pos[lo:lo + bs], layers)
            for l in layers: z[l].append(o[l])
        for l in layers: per[l].append(torch.cat(z[l]))
    eng.set('COPY', d); return {l: torch.stack(per[l], 1).double() for l in layers}


def gate(eng, d, ws, pos):
    """unedited, every (dev world, state): COPY exact match, PREV accuracy (answer = pred(x)), NEXT accuracy (descriptive)."""
    pairs = [(w, s, p) for s in S.states(d) for w, p in zip(ws, pos)]; W = [a for a, _, _ in pairs]; X = [b for _, b, _ in pairs]
    oc = gen(eng, 'COPY', d, W, X); op = gen(eng, 'PREV', d, W, X); on = gen(eng, 'NEXT', d, W, X)
    copy = [dlib.success(o, w, s, d) for o, w, s in zip(oc, W, X)]; prev = [answer(o['text'], d) == pred_of(d, s) for o, s in zip(op, X)]
    nxt = [answer(o['text'], d) == S.advance(d, s, 'plus') for o, s in zip(on, X)]
    return dict(COPY=rate(copy), PREV=rate(prev), NEXT=rate(nxt), passes=bool(rate(copy)['rate'] >= .95 and rate(prev)['rate'] >= .90),
                examples=dict(COPY=oc[0]['text'], PREV=[o['text'] for o in op[:5]], NEXT=[o['text'] for o in on[:5]]))


def oracle(eng, d, ws, pos, X, layer):
    """every (dev world, state x): the slot after layer replaced by the clean latent of x+1 (same world); COPY -> S(x+1) and PREV -> x."""
    N = len(S.states(d)); pairs = [(i, x) for x in range(N) for i in range(len(ws))]
    W = [ws[i] for i, _ in pairs]; St = [x for _, x in pairs]; P = [pos[i] for i, _ in pairs]; V = torch.stack([X[i, S.advance(d, x, 'plus')] for i, x in pairs])
    oc = gen(eng, 'COPY', d, W, St, P, layer, V); op = gen(eng, 'PREV', d, W, St, P, layer, V)
    copy = [dlib.success(o, w, S.advance(d, x, 'plus'), d) for o, w, x in zip(oc, W, St)]; prev = [answer(o['text'], d) == x for o, x in zip(op, St)]
    return dict(layer=layer, COPY=rate(copy), PREV=rate(prev), passes=bool(rate(copy)['rate'] >= .95 and rate(prev)['rate'] >= .90))


def subspace(Xtr):
    W_, N, dim = Xtr.shape; Z = (Xtr - Xtr.mean(1, keepdim=True)).reshape(-1, dim).double(); cov = Z.T @ Z / Z.shape[0]
    ev, V = torch.linalg.eigh(cov); ev, V = ev.flip(0), V.flip(1); tot = float(ev.clamp_min(0).sum())
    return V[:, :N - 1].contiguous(), dict(share=float(ev[:N - 1].sum()) / tot, k=N - 1)


def train_editor_p(eng, d, ws, pos, X, layer, seed, updates, Q):
    """do_prep.train_editor (unrolled=False: C1) with the update projected onto span(Q): v <- v + P_Q(b + U V v); everything else verbatim."""
    ed = slot_pair(eng.d, seed).cuda(); opt = torch.optim.AdamW(ed.parameters(), lr=1e-3, weight_decay=0); rng = random.Random(seed); hist = []
    pool = [(i, x) for x in range(X.shape[1]) for i in range(len(ws))]; Xc = X.float().cuda(); Qc = Q.float().cuda()
    for k in range(updates):
        seq = [('plus', 'minus')[k % 2]]
        bt = [rng.choice(pool) for _ in range(8)]; opt.zero_grad(set_to_none=True); st = [x for _, x in bt]; v = torch.stack([Xc[i, x] for i, x in bt]); ce = 0.
        for op in seq:
            st = [S.advance(d, s, op) for s in st]; mod = ed[op]; v = v + ((mod.b + mod.u(mod.v(v))) @ Qc) @ Qc.T
            ce = ce + eng.ce([ren(ws[i], x) for i, x in bt], [ren(ws[i], s) for (i, _), s in zip(bt, st)], [pos[i] for i, _ in bt], layer, v)
        loss = ce / len(seq); assert torch.isfinite(loss); loss.backward(); gn = torch.nn.utils.clip_grad_norm_(ed.parameters(), 1.0); opt.step()
        if k % 25 == 0 or k == updates - 1: hist.append(dict(step=k + 1, loss=float(loss), grad=float(gn), S=len(seq)))
    return ed.eval().requires_grad_(False), hist


def step_of(ed, Q=None):
    edc = {op: m.cpu().double() for op, m in ed.items()}
    if Q is None: return lambda op, x: x + edc[op].b + edc[op].u(edc[op].v(x))
    Qd = Q.double()
    return lambda op, x: x + ((edc[op].b + edc[op].u(edc[op].v(x))) @ Qd) @ Qd.T


def load_step(path, Q=None):
    c = load(path); ed = slot_pair(c['editor']['plus.b'].shape[0], c['seed']).cpu(); ed.load_state_dict(c['editor']); return step_of(ed.eval().requires_grad_(False), Q)


def seed_class(r):
    """B96's rule on E1 chains: r = dict(plus=dict(R1, R2N), minus=dict(R1, R2N), D)."""
    p, m, D = r['plus'], r['minus'], r['D']
    if p['R2N'] >= .90 and m['R2N'] >= .90 and D is not None and D <= .20: return 'H-P-state'
    if min(p['R1'], m['R1']) >= .90 and D is not None and D >= .50 and max(p['R2N'], m['R2N']) <= .50: return 'H-P-instr'
    if max(p['R1'], m['R1']) < .50: return 'H-P-none'
    return 'other'
