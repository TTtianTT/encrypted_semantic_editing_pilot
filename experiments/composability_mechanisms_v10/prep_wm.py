"""v11 CONS domain wm, step 1 (CPU; tokenizers only, no model; before the lock; PLAN v11 CONS).
Candidate worlds: N_CAND = 371 worlds drawn with a new seed (352 = train 160 + dev 32 + confirm11 160 are needed, and the gate requires at
least 95% of the drawn worlds to pass, so 371 = ceil(352 / 0.95)). A world = (name, object, colour, quantity, status); object, colour,
quantity and status come from the template-0 generator (S1 lists, quantity 1..9); the name from a list disjoint from the template-0 names
(so no CONS name occurs in any template-0 confirm set); every world key is unique.
Token gate (gate condition 1), per candidate template and tokenizer (BART-base; T5Gemma 2B-2B with the copy instruction): every weekday and
month word is one token in the sentence, i.e. the 7 weekday variants of a world (month fixed) differ in exactly one token position and the 12
month variants (weekday fixed) in exactly one other position, the same positions for all 84 states of the world. Per-world slot positions
are recorded. A template passes the token gate only if every candidate world passes on both tokenizers.
Output: data/wm/candidates.jsonl, results/wm_token_gate.json (per template: pass, failures, slot positions)."""
import random
import time
from collections import Counter
from transformers import AutoTokenizer
from symutil import *
import sym5_semantics as S

SEED = 2026120511
N_CAND = 371


def positions(seqs, vary):
    """seqs {state: ids}. vary 'wd' or 'mo': the single differing position across that attribute (other fixed), same for all levels."""
    if len({len(v) for v in seqs.values()}) != 1: return None
    pos = set()
    groups = range(12) if vary == 'wd' else range(7)
    for g in groups:
        ss = [S.wm_join(w, g) for w in range(7)] if vary == 'wd' else [S.wm_join(g, m) for m in range(12)]
        b0 = seqs[ss[0]]; diff = sorted({i for s in ss for i in range(len(b0)) if seqs[s][i] != b0[i]})
        if len(diff) != 1: return None
        pos.add(diff[0])
    return pos.pop() if len(pos) == 1 else None


def main():
    require_slurm(); t0 = time.time(); assert not set(S.WM_NAMES) & set(S.NAMES)
    cfg = read(SOURCE / 'config.json'); mm = read(SOURCE / 'model_manifest.json')
    tb = AutoTokenizer.from_pretrained(str(REPO / 'models/bart-base'), local_files_only=True)
    tt = AutoTokenizer.from_pretrained(mm['t5gemma']['directory'], local_files_only=True)
    ids = dict(bart=lambda t: tb(t)['input_ids'],
               t5=lambda t: tt(tt.apply_chat_template([dict(role='user', content=cfg['copy_instruction'] + t)], tokenize=False, add_generation_prompt=True),
                               add_special_tokens=False)['input_ids'])
    rng = random.Random(SEED); seen = set(); cand = []
    while len(cand) < N_CAND:
        w = dict(domain=S.WM, name=rng.choice(S.WM_NAMES), object=rng.choice(S.OBJECTS), color=rng.choice(S.COLORS), quantity=rng.randrange(1, 10),
                 status=rng.choice(S.STATUSES))
        k = (w['name'], w['object'], w['color'], w['quantity'], w['status'])
        if k in seen: continue
        seen.add(k); w['candidate_id'] = f'wmc_{len(cand):04d}'; cand.append(w)
    write(ROOT / 'data/wm/candidates.jsonl', cand)
    out = {}
    for tid in range(len(S.WM_TEMPLATES)):
        fails = Counter(); pos = {bb: {} for bb in ids}
        for w in cand:
            for bb in ids:
                seqs = {s: ids[bb](S.wm_text(w, s, tid)) for s in range(84)}
                pw, pm = positions(seqs, 'wd'), positions(seqs, 'mo')
                if pw is None or pm is None or pw == pm: fails[bb] += 1
                else: pos[bb][w['candidate_id']] = dict(w=pw, m=pm)
        out[str(tid)] = dict(template=S.WM_TEMPLATES[tid], failures=dict(fails), pass_=not fails,
                             slot_positions={bb: {v: dict(Counter(p[v] for p in pos[bb].values())) for v in ('w', 'm')} for bb in ids}, per_world=pos)
        print('wm token gate', tid, S.WM_TEMPLATES[tid], dict(fails), out[str(tid)]['slot_positions'], flush=True)
    dump(ROOT / 'results/wm_token_gate.json', dict(seed=SEED, n_candidates=N_CAND, names=S.WM_NAMES, templates=out, seconds=time.time() - t0))


if __name__ == '__main__':
    main()
