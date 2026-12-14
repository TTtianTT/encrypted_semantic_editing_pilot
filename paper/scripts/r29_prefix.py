"""Round 30 v1: how new are the confirm29 inputs? Token prefixes of the COPY prompt (model chat template, the encoding the editors were
trained and evaluated with) up to the slot (exclusive) and including the slot, for the confirm29 worlds and for the train and dev worlds
the round-27/29 editors were trained and selected on. Tokenizers only (no model weights). CPU; writes paper/generated/r29_prefix.json."""
import sys
from common import *

sys.path.insert(0, str(REPO / 'experiments/round29'))
import lib29          # noqa: E402  (read-only; imports experiments/round27/lib27d)
from lib29 import S, dlib, lib27d, worlds5, worlds29, CONF   # noqa: E402


def prefixes(eng, d, ws):
    pre, inc, pos, lens, objs = set(), set(), [], [], set()
    for w in ws:
        p = dlib.slot_position(eng, w, d)
        if p is None: continue
        pos.append(p); objs.add(w['object'])
        for s in S.states(d):
            ids = eng.ids(S.render(w, s, 0)); pre.add(tuple(ids[:p])); inc.add(tuple(ids[:p + 1])); lens.append(len(ids))
    return pre, inc, dict(worlds=len(ws), with_slot=len(pos), slot_pos_min=min(pos), slot_pos_max=max(pos), len_min=min(lens), len_max=max(lens), objects=sorted(objs))


def main():
    require_slurm(); out = {}
    for model in ('gemma', 'qwen3_32b'):
        eng = lib27d.E1Engine(model, load_model=False); out[model] = {}
        for d in (('weekday', 'month') if model == 'gemma' else ('weekday',)):
            eng.set('COPY', d); P = {}
            for sp in ('train', 'dev'): P[sp] = prefixes(eng, d, worlds5(d, sp))
            P[CONF] = prefixes(eng, d, worlds29(d, CONF))
            seen_pre = P['train'][0] | P['dev'][0]; seen_inc = P['train'][1] | P['dev'][1]
            out[model][d] = dict({sp: dict(unique_pre_slot=len(v[0]), unique_with_slot=len(v[1])) | v[2] for sp, v in P.items()},
                                 confirm29_pre_slot_seen_in_train=len(P[CONF][0] & P['train'][0]), confirm29_pre_slot_seen_in_train_or_dev=len(P[CONF][0] & seen_pre),
                                 confirm29_with_slot_seen_in_train=len(P[CONF][1] & P['train'][1]), confirm29_with_slot_seen_in_train_or_dev=len(P[CONF][1] & seen_inc),
                                 example_sentence=S.render(worlds29(d, CONF)[0], 0, 0))
            print('r29_prefix', model, d, json.dumps(out[model][d])[:600], flush=True)
    (PAPER / 'generated/r29_prefix.json').write_text(json.dumps(out, indent=1)); print('wrote paper/generated/r29_prefix.json', flush=True)


if __name__ == '__main__':
    main()
