"""Shared v16 machinery (composability_mechanisms_v15; plan: paper/PLAN_v16.md on lead/round20).
Verbatim copies of v15 (composability_mechanisms_v14): lib9, lib11, lib12, lib13, lib15, ws13_chains, symutil, sym5_semantics,
sym5_evaluator, gpu_guard.sh, dlib, do_prep, do_sim, do_run, lcore. ROOT (symutil) is this directory.
Additions only (PLAN v16 section 1; no existing path changes its default behaviour):
- DEngine16: lib15.DEngine15 with a NEW prompt-encoding path. The prompt ids are taken directly from
  tok.apply_chat_template([user message], tokenize=True, add_generation_prompt=True, **TEMPLATE_KW[model]) and left-padded by hand;
  DEngine15 / dlib.DEngine (render the template to text, then tok(text, add_special_tokens=False)) are untouched. Everything else of
  DEngine15 (latents, hook, generate, ce, slot positions) is inherited unchanged; they all go through ids() / batch(). Targets of the CE
  loss stay as in v15 (tok(sentence, add_special_tokens=False) + the end-of-turn id). Qwen3 32B: enable_thinking=False (an empty think
  block before the assistant turn). DEngine16(model, load_model=False) loads the tokenizer only (tokenizer check, CPU).
- SS-P: the C3-U4-slot editor of v15 (lib11.SlotEditor: rank-16 affine on the slot token) with its update projected onto S:
  h_slot <- h_slot + P_S(b + U V h_slot), P_S = Q Q^T. S = the top N-1 principal directions of the world-centred clean slot codes of the
  TRAINING worlds (lib11.slot_matrix(bb, d, 'train'); each world minus its own mean over the N states, all worlds pooled), computed in
  float64 on the CPU. Same parametrisation and initialisation as SS for the seed (torch.manual_seed(seed), plus then minus), same
  training (lib11.train_unrolled_slot: paths, S in 1..4, 1200 updates, batch 8, CE + canonical L2), same admission (lib15: dev step 1
  plus and minus >= 0.90, else one retrain with twice the updates)."""
import contextlib
import lib11
import lib15
from lib15 import *

DO_SEEDS16 = (71, 72, 73)
DO_MODELS16 = ('mistral_small', 'qwen3_32b')                    # DO-M, DO-Q
TEMPLATE_KW = {'mistral_small': {}, 'qwen3_32b': dict(enable_thinking=False), 'gemma3_12b': {}, 'gemma': {}}
UNIT_OF = {'mistral_small': 'DO-M', 'qwen3_32b': 'DO-Q'}


# ---------------------------------------------------------------- DO: the new prompt-encoding path
def load_tok(model):
    """The tokenizer exactly as DEngine15.__init__ sets it up."""
    from transformers import AutoTokenizer
    cfg = DMODELS15[model]; tok = AutoTokenizer.from_pretrained(cfg['path'], local_files_only=True); tok.padding_side = 'left'
    if tok.chat_template is None and (Path(cfg['path']) / 'chat_template.json').exists():
        tok.chat_template = json.loads((Path(cfg['path']) / 'chat_template.json').read_text())['chat_template']
    if tok.pad_token_id is None: tok.pad_token = tok.eos_token
    return tok


def as_ids(r):
    """apply_chat_template(tokenize=True) output -> list of int (a list, a BatchEncoding / dict with input_ids, or a nested list)."""
    if hasattr(r, 'keys'): r = r['input_ids']
    if hasattr(r, 'tolist'): r = r.tolist()
    if r and isinstance(r[0], list): assert len(r) == 1; r = r[0]
    return [int(x) for x in r]


def template_ids(tok, text, kw):
    return as_ids(tok.apply_chat_template([dict(role='user', content=dlib.PROMPT.format(text))], tokenize=True, add_generation_prompt=True, **kw))


def left_pad(seqs, pad):
    n = max(len(s) for s in seqs); ids = torch.full((len(seqs), n), pad, dtype=torch.long); am = torch.zeros((len(seqs), n), dtype=torch.long)
    for i, s in enumerate(seqs): ids[i, n - len(s):] = torch.tensor(s, dtype=torch.long); am[i, n - len(s):] = 1
    return ids, am


class DEngine16(DEngine15):
    """DEngine15 with the prompt encoded by apply_chat_template(tokenize=True) (encoding 'template-ids')."""
    encoding = 'template-ids'

    def __init__(self, model, max_new_tokens=64, load_model=True):
        self.kw = TEMPLATE_KW[model]
        if load_model: super().__init__(model, max_new_tokens)
        else:
            require_slurm(); self.name = model; self.tok = load_tok(model)

    def prompt(self, text):          # the rendered text, for the records only (never encoded)
        return self.tok.apply_chat_template([dict(role='user', content=dlib.PROMPT.format(text))], tokenize=False, add_generation_prompt=True, **self.kw)

    def ids(self, text):
        return template_ids(self.tok, text, self.kw)

    def pad(self, texts):
        return left_pad([self.ids(t) for t in texts], self.tok.pad_token_id)

    def batch(self, texts):
        ids, am = self.pad(texts); return ids.cuda(), am.cuda()


# ---------------------------------------------------------------- SS-P
@torch.no_grad()
def subspace_S(bb, d):
    """Q (dim, N-1) float64 and the variance shares: S from the world-centred clean slot codes of the training worlds."""
    X = slot_matrix(bb, d, 'train').double().cpu(); W_, N, dim = X.shape
    Z = (X - X.mean(1, keepdim=True)).reshape(-1, dim); cov = Z.T @ Z / Z.shape[0]
    ev, V = torch.linalg.eigh(cov); ev, V = ev.flip(0), V.flip(1); Q = V[:, :N - 1].contiguous()
    tot = float(ev.clamp_min(0).sum()); Xa = X.reshape(-1, dim); Xa = Xa - Xa.mean(0)
    return Q, dict(worlds=W_, N=N, dim=dim, k=N - 1, share_world_centred=float(ev[:N - 1].sum()) / tot,
                   share_by_component=[float(x) / tot for x in ev[:N + 2]], share_of_total_variance=float((Xa @ Q).square().sum() / Xa.square().sum()))


def s_file(bb, d): return ROOT / f'local/ssp_S_{bb}_{d}.pt'


def get_S(bb, d):
    f = s_file(bb, d)
    if not f.exists():
        Q, info = subspace_S(bb, d); save(f, dict(Q=Q, info=info, backbone=bb, domain=d))
    return load(f)['Q']


class ProjSlotEditor(SlotEditor):
    """lib11.SlotEditor (same parameters, same initialisation) with the update projected onto S: h_slot + P_S(b + U V h_slot)."""
    def __init__(self, d, Q, rank=16):
        super().__init__(d, rank); self.register_buffer('Q', Q.float().clone())

    def forward(self, h, m, pos):
        z = h.float(); ar = torch.arange(len(h), device=h.device); hs = z[ar, pos]; out = z.clone()
        u = self.b + self.u(self.v(hs)); out[ar, pos] = hs + (u @ self.Q) @ self.Q.T; return out.to(h.dtype)


def ssp_pair(dim, seed, Q):
    torch.manual_seed(seed); return nn.ModuleDict({op: ProjSlotEditor(dim, Q) for op in ('plus', 'minus')}).to(DEV).float()


@contextlib.contextmanager
def projected(Q):
    """lib11.train_unrolled_slot builds its editor with lib11.slot_pair; inside this block that name builds the projected pair."""
    orig = lib11.slot_pair; lib11.slot_pair = lambda dim, seed: ssp_pair(dim, seed, Q)
    try: yield
    finally: lib11.slot_pair = orig


def load_ssp(dim, path, Q):
    c = load(path); ed = ssp_pair(dim, c['seed'], Q); ed.load_state_dict(c['editor']); return ed.eval().requires_grad_(False)


def ssp_ops(ed, bb, d, split):
    pos = slots(bb, d, split); return {op: PosOp(ed[op], 'slot', pos) for op in ('plus', 'minus')}


TRAIN16 = ROOT / 'results/train16'


def ssp_name(bb, d, seed): return f'SS-P_{bb}_{d}_s{seed}'


def ssp_admit(eng, ed, bb, d):
    ops = ssp_ops(ed, bb, d, 'dev'); t0 = time.time()
    r = {op: dev_single(eng, bb, d, 'natural', ops, 'dev', op_only=op) for op in ('plus', 'minus')}
    return dict(plus=r['plus'], minus=r['minus'], admitted=bool(r['plus']['rate'] >= ADMIT and r['minus']['rate'] >= ADMIT), decode_seconds=time.time() - t0)


def ssp_train_admit(eng, bb, d, seed):
    """As lib15.train_admit for SS, with the projected editor. Writes local/<name>_u<upd>.pt and results/train16/<name>.json; idempotent."""
    name = ssp_name(bb, d, seed); rf = TRAIN16 / f'{name}.json'
    if rf.exists(): return read(rf)
    Q = get_S(bb, d); first = None
    for upd in (UPD['SS'], 2 * UPD['SS']):
        t0 = time.time()
        with projected(Q): ed, hist, _ = lib11.train_unrolled_slot(eng, bb, d, seed, (1, 2, 3, 4), updates=upd, l2_weight=1.0)
        assert isinstance(ed['plus'], ProjSlotEditor)
        tsec = time.time() - t0; a = ssp_admit(eng, ed, bb, d); path = ROOT / f'local/{name}_u{upd}.pt'; off = off_S(ed, bb, d, Q)
        save(path, dict(editor={k: v.cpu() for k, v in ed.state_dict().items()}, seed=seed, kind='SS-P', updates=upd, S_sha256=sha(s_file(bb, d))))
        write(f'results/train16/hist/{name}_u{upd}.jsonl', hist)
        rec = dict(name=name, kind='SS-P', backbone=bb, domain=d, seed=seed, updates=upd, path=str(path.relative_to(ROOT)), sha256=sha(path), S_sha256=sha(s_file(bb, d)),
                   admitted=a['admitted'], dev_step1=dict(plus=a['plus'], minus=a['minus']), train_seconds=tsec, decode_seconds=a['decode_seconds'], update_outside_S=off,
                   train_terms=terms(hist), first_attempt=first)
        print('train16', name, upd, 'dev', round(a['plus']['rate'], 3), round(a['minus']['rate'], 3), 'admitted', a['admitted'], round(tsec), flush=True)
        if a['admitted']: break
        first = dict(updates=upd, dev_step1=rec['dev_step1'], sha256=rec['sha256'])
    if not rec['admitted']: rec['note'] = 'not admitted after the retrain with twice the updates'
    dump(rf, rec); return rec


@torch.no_grad()
def off_S(ed, bb, d, Q):
    """check: share of the step-1 slot update outside S on the dev clean slot codes (every world and state), max over plus / minus (~0)."""
    X = slot_matrix(bb, d, 'dev').float().to(DEV).reshape(-1, Q.shape[0]); Qd = Q.float().to(DEV); out = {}
    for op in ('plus', 'minus'):
        m = ed[op]; u = (m.b + m.u(m.v(X)))
        u = (u @ m.Q) @ m.Q.T; r = u - (u @ Qd) @ Qd.T; out[op] = float(r.norm() / u.norm().clamp_min(1e-12))
    return out
