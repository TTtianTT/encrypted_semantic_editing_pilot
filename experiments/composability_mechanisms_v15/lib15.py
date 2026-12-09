"""Shared v15 machinery (composability_mechanisms_v14; PLAN.md = paper/PLAN_v15.md).
Verbatim copies: lib11.py, lib12.py, lib13.py, ws13_chains.py, symutil.py, sym5_semantics.py, sym5_evaluator.py, gpu_guard.sh (v14,
composability_mechanisms_v13); dlib.py, do_prep.py, do_sim.py, do_run.py, lcore.py (round 9, composability_mechanisms_v8); lib9.py
re-exports lib11 (which contains every name the round-9 modules import from lib9). ROOT (symutil) is this directory.
Additions only (PLAN v15 section 3 item 1: position masks are new; no existing editor changes its default behaviour):
- C1 recipe with a write position (SL): the training loop of lib11.train_editor, group C1 (rank-16 affine, one-step CE, plus / minus
  alternating, 600 updates, batch 8 (micro 2), AdamW lr 1e-3 without weight decay, clip 1), with the editor applied
  * 'all' (C1-all): the backend editor on every non-pad token (= lib11.train_editor's C1, same initialisation for the same seed);
  * 'slot' (C1-slot): lib11.SlotEditor (same parametrisation and initialisation; slot token only);
  * 'ctx' (C1-ctx): the same backend editor (same initialisation as C1-all for the seed) applied to every non-pad token except the slot
    (its mask with the slot zeroed, lib11.ctx_mask);
  descriptive controls (month): 'all' with an update-size penalty lam * mean ||Delta h||^2 / mean ||h||^2 over the batch's non-pad tokens
  (C1-all-norm) and with Gaussian noise added to the input encodings' non-pad tokens, sigma = 0.1 x the median per-token norm of the
  training encodings / sqrt(d) (C1-all-noise).
- SS (C3-U4-slot): lib11.train_unrolled_slot (the sixth-round B5 port of composability_mechanisms_v5/lib6.py) unchanged, on template 0.
- Admission (SL, SS, controls): dev step 1 decoded, plus and minus each >= 0.90; otherwise retrained once with twice the updates.
- DO: DEngine15 = round 9's dlib.DEngine with the v15 models (revision from the local download metadata; Gemma 3: the decoder layers of
  its language model, found by name and length; recorded)."""
import random
import time
import lib11
import lib13
from lib13 import *
import dlib

SEEDS15 = (65, 66, 67)
DO_SEEDS = (68, 69, 70)
SPLIT = 'confirm5'
CELLS = [(bb, d) for bb in ('bart', 't5') for d in ('weekday', 'month')]
LAMBDAS = (0.1, 1.0, 10.0, 100.0)
UPD = {'C1': 600, 'SS': 1200}
ADMIT = 0.90
TRAIN = ROOT / 'results/train15'


# ---------------------------------------------------------------- editors and their ops on a split
def where_of(kind):
    return 'slot' if kind == 'C1-slot' else 'ctx' if kind == 'C1-ctx' else 'all'


def apply_ed(mod, where, h, m, pos):
    if where == 'slot': return mod(h, m, pos)
    if where == 'ctx': return mod(h, ctx_mask(m, pos))
    return mod(h, m)


class PosOp:
    """op callable (h, m) for a split (pos: the split's slot positions, one per world, in world order)."""
    def __init__(self, mod, where, pos):
        self.mod, self.where, self.pos = mod, where, pos.to(DEV)
    def __call__(self, h, m):
        return apply_ed(self.mod, self.where, h, m, self.pos[:len(h)])


def new_editor(kind, dim, seed):
    return slot_pair(dim, seed) if kind in ('C1-slot', 'SS') else make_editors('rank16', dim, seed)


def load_ed(kind, dim, path):
    c = load(path); ed = new_editor(kind, dim, c['seed']); ed.load_state_dict(c['editor']); return ed.eval().requires_grad_(False)


def ops_of(kind, ed, bb, d, split):
    pos = slots(bb, d, split); w = 'slot' if kind == 'SS' else where_of(kind)
    return {op: PosOp(ed[op], w, pos) for op in ('plus', 'minus')}


# ---------------------------------------------------------------- training
@torch.no_grad()
def noise_sigma(bb, d):
    """0.1 x the median per-token norm of the training encodings (non-pad tokens, every state) / sqrt(d)."""
    nrm = []
    for s in S.states(d):
        c = cache5(bb, d, 'train', s); n = c['h'].float().norm(dim=-1); nrm.append(n[c['m'].bool()])
    v = torch.cat(nrm); return float(0.1 * v.median()) / float(np.sqrt(c['h'].shape[-1]))


def train_c1(eng, bb, d, seed, kind, updates=600, lam=0.0, sigma=0.0, batch=8, micro=2, lr=1e-3, clip=1.0, mp='natural'):
    """lib11.train_editor (group C1) with a write position (kind C1-all / C1-slot / C1-ctx), an optional update-size penalty (lam) and
    optional input noise (sigma). Returns editor, per-update history."""
    ws = worlds5(d, 'train'); C = {s: cache5(bb, d, 'train', s) for s in S.states(d)}; t = tmpl(d); dt = mdtype(eng); P = slots(bb, d, 'train')
    pool = {op: [(i, s) for s in S.states(d) for i in range(len(ws)) if legal_step(d, s, op, mp)] for op in ('plus', 'minus')}
    stack = lambda its: (torch.stack([C[s]['h'][i] for i, s in its]).cuda(), torch.stack([C[s]['m'][i] for i, s in its]).cuda())
    ed = new_editor(kind, eng.d, seed); where = where_of(kind); g = torch.Generator(device='cuda').manual_seed(seed)
    opt = torch.optim.AdamW(ed.parameters(), lr=lr, weight_decay=0); rng = random.Random(seed); hist = []
    for k in range(updates):
        op = ('plus', 'minus')[k % 2]; bt = [rng.choice(pool[op]) for _ in range(batch)]; opt.zero_grad(set_to_none=True); tot = dict(ce=0., reg=0., loss=0.)
        for lo in range(0, batch, micro):
            part = bt[lo:lo + micro]; h, m = stack(part); pos = P[[i for i, _ in part]].cuda(); tgt = [(i, S.advance(d, s, op, mp)) for i, s in part]
            if sigma: h = (h.float() + sigma * torch.randn(h.shape, device='cuda', generator=g) * m[..., None]).to(h.dtype)
            e = apply_ed(ed[op], where, h, m, pos)
            ce = eng.ce(e.to(dt), m, [S.render(ws[i], s, t) for i, s in tgt])[0].mean()
            if lam:
                mk = m.bool(); reg = lam * (e.float() - h.float()).square().sum(-1)[mk].mean() / h.float().square().sum(-1)[mk].mean()
            else: reg = torch.zeros((), device='cuda')
            loss = ce + reg; assert torch.isfinite(loss); (loss * len(part) / batch).backward()
            for kk, v in (('ce', ce), ('reg', reg), ('loss', loss)): tot[kk] += float(v.detach()) * len(part) / batch
        gn = torch.nn.utils.clip_grad_norm_(ed.parameters(), clip); assert torch.isfinite(gn)
        assert all(x.grad is None for x in eng.model.parameters()); opt.step()
        hist.append(dict(step=k + 1, op=op, grad=float(gn), **tot))
    return ed.eval().requires_grad_(False), hist


def terms(hist, k=50):
    keys = [x for x in ('ce', 'l2', 'reg', 'loss') if x in hist[0]]
    out = {x: dict(first_k=float(np.mean([h[x] for h in hist[:k]])), last_k=float(np.mean([h[x] for h in hist[-k:]])), k=k) for x in keys}
    if 'kind' in hist[0]:     # per path type, last 100 updates (B57's request for future editors)
        out['by_kind_last100'] = {pk: {x: float(np.mean([h[x] for h in hist[-100:] if h['kind'] == pk])) for x in ('ce', 'l2')} for pk in ('plus', 'minus', 'alt') if any(h['kind'] == pk for h in hist[-100:])}
    return out


def name_of(kind, bb, d, seed, lam=None):
    return f"{kind}_{bb}_{d}_s{seed}" + (f'_lam{lam:g}' if lam is not None else '')


def rec_file(name): return TRAIN / f'{name}.json'


def admit(eng, kind, ed, bb, d):
    ops = ops_of(kind, ed, bb, d, 'dev'); t0 = time.time()
    r = {op: dev_single(eng, bb, d, 'natural', ops, 'dev', op_only=op) for op in ('plus', 'minus')}
    return dict(plus=r['plus'], minus=r['minus'], admitted=bool(r['plus']['rate'] >= ADMIT and r['minus']['rate'] >= ADMIT), decode_seconds=time.time() - t0)


def train_admit(eng, kind, bb, d, seed, lam=None, sigma=None, retrain=True):
    """Train (base updates), admit on dev; if not admitted, retrain once with twice the updates (PLAN v15 SL). Writes the checkpoint and
    results/train15/<name>.json; idempotent."""
    name = name_of(kind, bb, d, seed, lam); rf = rec_file(name)
    if rf.exists(): return read(rf)
    base = UPD['SS'] if kind == 'SS' else UPD['C1']; first = None
    for upd in ((base, 2 * base) if retrain else (base,)):
        t0 = time.time()
        if kind == 'SS': ed, hist, _ = train_unrolled_slot(eng, bb, d, seed, (1, 2, 3, 4), updates=upd, l2_weight=1.0)
        else: ed, hist = train_c1(eng, bb, d, seed, kind, updates=upd, lam=lam or 0.0, sigma=sigma or 0.0)
        tsec = time.time() - t0; a = admit(eng, kind, ed, bb, d); path = ROOT / f'local/{name}_u{upd}.pt'
        save(path, dict(editor={k: v.cpu() for k, v in ed.state_dict().items()}, seed=seed, kind=kind, updates=upd, lam=lam, sigma=sigma))
        write(f'results/train15/hist/{name}_u{upd}.jsonl', hist)
        rec = dict(name=name, kind=kind, backbone=bb, domain=d, seed=seed, lam=lam, sigma=sigma, updates=upd, path=str(path.relative_to(ROOT)), sha256=sha(path),
                   admitted=a['admitted'], dev_step1=dict(plus=a['plus'], minus=a['minus']), train_seconds=tsec, decode_seconds=a['decode_seconds'],
                   train_terms=terms(hist), first_attempt=first)
        print('train15', name, upd, 'dev', round(a['plus']['rate'], 3), round(a['minus']['rate'], 3), 'admitted', a['admitted'], round(tsec), flush=True)
        if a['admitted'] or not retrain: break
        first = dict(updates=upd, dev_step1=rec['dev_step1'], sha256=rec['sha256'])
    if not rec['admitted'] and retrain: rec['note'] = 'not admitted after the retrain with twice the updates'
    dump(rf, rec); return rec


# ---------------------------------------------------------------- DO models (PLAN v15 DO)
MODELS = '/dataset1/zailong/models'
DMODELS15 = {'mistral_small': dict(path=f'{MODELS}/Mistral-Small-24B-Instruct-2501', repo='mistralai/Mistral-Small-24B-Instruct-2501', eot=None, attn='sdpa', family='non-Gemma'),
             'qwen3_32b': dict(path=f'{MODELS}/Qwen3-32B', repo='Qwen/Qwen3-32B', eot='<|im_end|>', attn='sdpa', family='non-Gemma'),
             'gemma3_12b': dict(path=f'{MODELS}/gemma-3-12b-it', repo='google/gemma-3-12b-it', eot='<end_of_turn>', attn='eager', family='Gemma'),
             'gemma': dict(path=dlib.GEMMA, repo='google/gemma-2-2b-it', eot='<end_of_turn>', attn='eager', family='Gemma')}
NONGEMMA_ORDER = ('mistral_small', 'qwen3_32b')
DO_DOMAINS = ('weekday', 'month')


def revision(model):
    if model == 'gemma': return read(EXP / 'composability_mechanisms_v7/data/model_manifest_v8.json')['D']['revision']
    f = Path(DMODELS15[model]['path']) / '.cache/huggingface/download/config.json.metadata'
    return f.read_text().split('\n')[0].strip()


def decoder_layers(model, L):
    """(name, ModuleList) of the language model's decoder layers (Gemma 3: inside the multimodal wrapper)."""
    hits = [(n, m) for n, m in model.named_modules() if isinstance(m, torch.nn.ModuleList) and n.endswith('layers') and 'vision' not in n and len(m) == L]
    assert len(hits) == 1, [n for n, _ in hits]; return hits[0]


class DEngine15(dlib.DEngine):
    """dlib.DEngine (round 9; prompt, latents, hook, generate, ce unchanged) for the v15 models."""
    def __init__(self, model, max_new_tokens=64):
        require_slurm(); cfg = DMODELS15[model]; self.name = model
        from transformers import AutoTokenizer, AutoModelForCausalLM
        self.tok = AutoTokenizer.from_pretrained(cfg['path'], local_files_only=True); self.tok.padding_side = 'left'
        if self.tok.chat_template is None and (Path(cfg['path']) / 'chat_template.json').exists():
            self.tok.chat_template = json.loads((Path(cfg['path']) / 'chat_template.json').read_text())['chat_template']
        if self.tok.pad_token_id is None: self.tok.pad_token = self.tok.eos_token
        torch.backends.cuda.matmul.allow_tf32 = False; torch.backends.cudnn.allow_tf32 = False
        if cfg['attn'] != 'eager': torch.backends.cuda.enable_cudnn_sdp(False)            # B300 (round 9 DEVIATIONS 4)
        self.model = AutoModelForCausalLM.from_pretrained(cfg['path'], local_files_only=True, dtype=torch.bfloat16, attn_implementation=cfg['attn']).cuda().eval()
        for p in self.model.parameters(): p.requires_grad_(False)
        tc = getattr(self.model.config, 'text_config', None) or self.model.config
        self.L = tc.num_hidden_layers; self.d = tc.hidden_size; self.layers_name, self.layers = decoder_layers(self.model, self.L)
        self.eot = cfg['eot'] or self.tok.eos_token; ge = self.model.generation_config.eos_token_id
        self.stop = {self.tok.eos_token_id, self.tok.convert_tokens_to_ids(self.eot)} | set(ge if isinstance(ge, list) else [ge] if ge is not None else []); self.max_new = max_new_tokens
        self.revision = revision(model); self.model_class = type(self.model).__name__
