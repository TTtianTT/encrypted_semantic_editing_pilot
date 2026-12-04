"""v10 ORD data and tokenizer audit (CPU; tokenizers only, no model; before the lock; PLAN v10 section 3, ORD).
Domain: the number words one..twelve (12 states); plus / minus do not wrap. Five templates of the form '... {n} of the {noun} ...', which
stay grammatical for every number (DEVIATIONS 1: the PLAN's example templates such as 'There are {n} apples' break agreement at n = one).
A world = (template, noun). Nouns are split between train, dev and confirm, so the three splits share no world and no noun
(20 / 8 / 36 nouns -> 100 / 40 / 180 worlds). Each world gets a plus start in 1..6 and a minus start in 7..12 (states 0..5 and 6..11),
balanced by a fixed permutation.
Gates (per backbone tokenizer; BART-base and T5Gemma 2B-2B with the copy instruction): the 12 variants of a world differ in exactly one
token (the slot) -> per-world slot position; every gold scores as success and parses to its state; the next state's text never scores as
the gold (negative control); no text repeats across worlds. A template or noun that fails the token gate is removed (reported).
Output: data/ord/templates.json, data/ord/worlds.jsonl, data/slot_positions.json (ord only), results/ord_audit.json."""
import random
import time
from collections import Counter
from transformers import AutoTokenizer
from symutil import *
import sym5_semantics as S
import sym5_evaluator as Ev

TEMPLATES = ['She counted {n} of the {noun} on the table.', 'He bought {n} of the {noun} yesterday.', 'We need {n} of the {noun} for the meeting.',
             'They kept {n} of the {noun} in the garage.', 'The box holds {n} of the {noun}.']
NOUNS = ('apples books chairs pencils cards cups bottles tickets coins plates boxes shirts keys lamps bags hats shoes maps pens bowls spoons forks '
         'candles stamps rings buttons towels pillows blankets baskets buckets jars mugs notebooks folders envelopes letters photos posters flowers '
         'oranges lemons carrots potatoes tomatoes eggs cookies cakes sandwiches bicycles wheels tables doors windows mirrors clocks radios phones '
         'cameras tools hammers nails screws ropes').split()
SPLIT_N = dict(train=20, dev=8, confirm=36)
SEED = 1010


def single_diff(seqs):
    if len({len(v) for v in seqs.values()}) != 1: return None
    b0 = next(iter(seqs.values())); diff = sorted({i for v in seqs.values() for i in range(len(b0)) if v[i] != b0[i]})
    return diff[0] if len(diff) == 1 else None


def main():
    require_slurm(); t0 = time.time(); assert len(NOUNS) == len(set(NOUNS)) == sum(SPLIT_N.values()), (len(NOUNS), len(set(NOUNS)))
    cfg = read(SOURCE / 'config.json'); mm = read(SOURCE / 'model_manifest.json')
    tb = AutoTokenizer.from_pretrained(str(REPO / 'models/bart-base'), local_files_only=True)
    tt = AutoTokenizer.from_pretrained(mm['t5gemma']['directory'], local_files_only=True)
    t5ids = lambda t: tt(tt.apply_chat_template([dict(role='user', content=cfg['copy_instruction'] + t)], tokenize=False, add_generation_prompt=True),
                         add_special_tokens=False)['input_ids']
    ids = dict(bart=lambda t: tb(t)['input_ids'], t5=t5ids)
    (ROOT / 'data/ord').mkdir(parents=True, exist_ok=True); dump(ROOT / 'data/ord/templates.json', dict(templates=TEMPLATES))
    S.ord_templates.cache_clear()
    rng = random.Random(SEED); nouns = NOUNS[:]; rng.shuffle(nouns); split_of = {}
    lo = 0
    for sp, k in SPLIT_N.items():
        for n in nouns[lo:lo + k]: split_of[n] = sp
        lo += k
    # token gate per (template, noun): a template failing for any noun on either tokenizer is removed; then nouns failing are removed
    bad = Counter(); cand = []
    for ti in range(len(TEMPLATES)):
        for n in NOUNS:
            w = dict(domain=S.ORD, template_id=ti, noun=n)
            ok = all(single_diff({s: ids[bb](S.render(w, s)) for s in S.states(S.ORD)}) is not None for bb in ids)
            cand.append((ti, n, ok)); bad[('template', ti)] += not ok; bad[('noun', n)] += not ok
    drop_t = sorted(ti for ti in range(len(TEMPLATES)) if bad[('template', ti)] > len(NOUNS) // 4)
    drop_n = sorted(n for n in NOUNS if any(not ok for ti, nn, ok in cand if nn == n and ti not in drop_t))
    ws = []
    for sp in SPLIT_N:
        k = 0
        for n in sorted(x for x in NOUNS if split_of[x] == sp and x not in drop_n):
            for ti in range(len(TEMPLATES)):
                if ti in drop_t: continue
                ws.append(dict(domain=S.ORD, template_id=ti, noun=n, split=sp))
    for sp in SPLIT_N:
        sel = [w for w in ws if w['split'] == sp]; perm = random.Random(SEED + len(sp)).sample(range(len(sel)), len(sel))
        for j, w in zip(perm, sel): w['start_plus'] = j % 6; w['start_minus'] = 6 + (j // 6) % 6
    for i, w in enumerate(ws): w['world_id'] = f'ord_{i:04d}'
    write(ROOT / 'data/ord/worlds.jsonl', ws)
    slots = {bb: {S.ORD: {'per_world': {}}} for bb in ids}; fails = Counter(); texts = Counter()
    for w in ws:
        for bb in ids:
            p = single_diff({s: ids[bb](S.render(w, s)) for s in S.states(S.ORD)})
            if p is None: fails[f'{bb}_not_single_token'] += 1
            else: slots[bb][S.ORD]['per_world'][w['world_id']] = p
        for s in S.states(S.ORD):
            x = S.render(w, s); texts[x] += 1; g = S.gold(w, s)
            if not Ev.score(x, g, w, True)['success'] or Ev.parse_state(x, S.ORD, gold=g)[0] != s: fails['gold'] += 1
            for op in ('plus', 'minus'):
                try: y = S.render(w, S.advance(S.ORD, s, op))
                except ValueError: continue
                if Ev.score(y, g, w, True)['success']: fails['negative_control'] += 1
            if Ev.score(x, g, w, False)['success'] or Ev.score(x[:-1], g, w, True)['success']: fails['negative_control'] += 1
    dump(ROOT / 'data/slot_positions.json', slots)
    by = Counter(w['split'] for w in ws); dup = sum(1 for c in texts.values() if c > 1)
    res = dict(templates=TEMPLATES, dropped_templates=drop_t, dropped_nouns=drop_n, worlds=dict(by), failures=dict(fails), duplicate_texts=dup,
               slot_positions={bb: dict(Counter(slots[bb][S.ORD]['per_world'].values())) for bb in ids}, seconds=time.time() - t0,
               pass_=not fails and dup == 0 and by['confirm'] >= 160)
    dump(ROOT / 'results/ord_audit.json', res); print(json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
