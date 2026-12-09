"""v16 tokenizer check (CPU, tokenizers only; no model weights, nothing generated). PLAN v16 section 1 (DO-M, DO-Q): written into the lock.
Prompts: every prompt the DO pipeline encodes - the repeat prompt of every world of train, dev and confirm7, weekday and month, template 0,
every state (do_prep.ren). For each prompt and model:
- new: the ids of the new path (lib16.DEngine16: apply_chat_template(tokenize=True) with TEMPLATE_KW[model]), taken from the engine's
  padded batch (DEngine16.pad, batches of 64) with the padding stripped by the attention mask - the tensors the model receives;
- direct: tok.apply_chat_template([user message], tokenize=True, add_generation_prompt=True, **kw) called here, independently of lib16
  (Qwen3 32B: enable_thinking=False);
- v15: the v15 path (dlib.DEngine.prompt / ids / batch, unchanged code bound to the same tokenizer: render to text, then
  tok(text, add_special_tokens=False)).
Requirements (lock conditions): Mistral-Small 24B and Qwen3 32B - new == direct for every prompt, token by token; Gemma 2 2B and Gemma 3 12B
- new == v15 for every prompt, token by token (ids and padded batches). Descriptive: whether new == v15 for Mistral / Qwen3 (expected: not
for Mistral), the control tokens at the start and end of one prompt, the state token single and unique (dlib.slot_position on the new path),
and whether the CE targets (tok(sentence, add_special_tokens=False) + end of turn, as v15) equal the tail of the template tokenized with
the assistant turn. Output: results/tokcheck16.json."""
from lib16 import *
import do_prep as DP

SPLITS = ('train', 'dev', 'confirm7')
DOMS = ('weekday', 'month')


class V15Path:
    """the unchanged v15 encoding (dlib.DEngine.prompt / ids / batch) bound to a tokenizer."""
    prompt = dlib.DEngine.prompt
    ids = dlib.DEngine.ids
    def __init__(self, tok): self.tok = tok


def direct(tok, text, kw):
    r = tok.apply_chat_template([dict(role='user', content=dlib.PROMPT.format(text))], tokenize=True, add_generation_prompt=True, **kw)
    if hasattr(r, 'keys'): r = r['input_ids']
    if hasattr(r, 'tolist'): r = r.tolist()
    if r and isinstance(r[0], list): r = r[0]
    return [int(x) for x in r]


def ce_check(tok, ex, tgt, kw):
    """descriptive: the v15 CE target ids against the template tokenized with the assistant turn (the tail)."""
    msgs = [dict(role='user', content=dlib.PROMPT.format(ex)), dict(role='assistant', content=ex)]; note = None
    try: full = as_ids(tok.apply_chat_template(msgs, tokenize=True, **kw))
    except Exception as e:                       # mistral_common refuses a final assistant turn unless it is continued
        note = f'{type(e).__name__}; tokenized with continue_final_message=True (no end-of-turn token)'
        full = as_ids(tok.apply_chat_template(msgs, tokenize=True, continue_final_message=True, **kw)); tgt = tgt[:-1]
    t = [int(v) for v in tgt]
    return dict(target_ids=t, template_with_answer_tail=full[-len(t):], tail_equal=full[-len(t):] == t, note=note,
                template_with_answer_tail_tokens=tok.convert_ids_to_tokens(full[-len(t) - 2:]))


def main():
    require_slurm(); out = dict(prompts='repeat prompt (dlib.PROMPT) of every world of ' + ', '.join(SPLITS) + ' x ' + ', '.join(DOMS) + ', template 0, every state', models={})
    for m in ('mistral_small', 'qwen3_32b', 'gemma3_12b', 'gemma'):
        t0 = time.time(); eng = DEngine16(m, load_model=False); tok = eng.tok; kw = TEMPLATE_KW[m]; v15 = V15Path(tok)
        n = 0; eq_direct = 0; eq_v15 = 0; eq_batch_v15 = 0; nb = 0; first = {}; slot = {}
        for d in DOMS:
            for sp in SPLITS:
                ws = worlds5(d, sp); texts = [DP.ren(w, s) for w in ws for s in S.states(d)]
                for lo in range(0, len(texts), 64):
                    part = texts[lo:lo + 64]; ids, am = eng.pad(part)
                    new = [[int(x) for x, a in zip(r, mk) if a] for r, mk in zip(ids.tolist(), am.tolist())]
                    assert all(len(x) == int(a.sum()) for x, a in zip(new, am))
                    for t, x in zip(part, new):
                        dr = direct(tok, t, kw); old = v15.ids(t); n += 1
                        eq_direct += x == dr; eq_v15 += x == old
                        if x != dr and 'direct' not in first: first['direct'] = dict(text=t, new=x, direct=dr)
                        if x != old and 'v15' not in first: first['v15'] = dict(text=t, new=tok.convert_ids_to_tokens(x), v15=tok.convert_ids_to_tokens(old))
                    if m in ('gemma', 'gemma3_12b'):        # the padded batch of the v15 path (dlib.DEngine.batch, without .cuda())
                        b = tok([v15.prompt(t) for t in part], add_special_tokens=False, return_tensors='pt', padding=True); nb += 1
                        eq_batch_v15 += bool(torch.equal(b['input_ids'], ids) and torch.equal(b['attention_mask'], am))
                ps = [dlib.slot_position(eng, w, d) for w in ws]
                slot[f'{d}/{sp}'] = dict(worlds=len(ws), not_single_token=sum(p is None for p in ps))
        ex = DP.ren(worlds5('weekday', 'dev')[0], 0); x = eng.ids(ex)
        tgt = tok(ex, add_special_tokens=False)['input_ids'] + [tok.convert_tokens_to_ids(DMODELS15[m]['eot'] or tok.eos_token)]
        rec = dict(tokenizer_class=type(tok).__name__, template_kw=kw, prompts=n, new_equals_direct=eq_direct, new_equals_v15=eq_v15,
                   all_new_equal_direct=eq_direct == n, all_new_equal_v15=eq_v15 == n, first_mismatch=first, slot_positions=slot,
                   example=dict(text=ex, rendered=eng.prompt(ex), tokens=tok.convert_ids_to_tokens(x), ids=x),
                   ce_target=ce_check(tok, ex, tgt, kw), seconds=time.time() - t0)
        if m in ('gemma', 'gemma3_12b'): rec |= dict(batches=nb, batches_equal_v15=eq_batch_v15, all_batches_equal_v15=eq_batch_v15 == nb)
        rec['requirement'] = ('new == direct for every prompt' if m in DO_MODELS16 else 'new == v15 for every prompt and batch')
        rec['passes'] = rec['all_new_equal_direct'] if m in DO_MODELS16 else bool(rec['all_new_equal_v15'] and rec['all_batches_equal_v15'])
        out['models'][m] = rec
        print('tokcheck16', m, type(tok).__name__, 'prompts', n, 'new==direct', eq_direct, 'new==v15', eq_v15, 'batches==v15', rec.get('batches_equal_v15'), 'passes', rec['passes'],
              'slot not single', {k: v['not_single_token'] for k, v in slot.items()}, 'ce tail equal', rec['ce_target']['tail_equal'], flush=True)
        print('  example', rec['example']['tokens'], flush=True)
    out['passes'] = all(r['passes'] for r in out['models'].values())
    dump(ROOT / 'results/tokcheck16.json', out); print('tokcheck16 passes', out['passes'], flush=True)


if __name__ == '__main__':
    main()
