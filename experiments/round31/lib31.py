"""Round 31 shared machinery (experiments/round31/PLAN.md). Imports the round-30 machinery read only (renderer, codebooks, engine, editors);
writes only under this directory. New in this round: the conf31 / dev31 scene sets (item x family designs), decoding that keeps tokens, EOS,
stop reason and length for every task, prompt hashes, and the scoring used by the analyses (rebuilt from texts)."""
import hashlib
import random
import re
import sys
from pathlib import Path

R31 = Path(__file__).resolve().parent
R30 = R31.parent / 'round30'
if str(R30) not in sys.path: sys.path.insert(0, str(R30))
from lib30 import *          # noqa: E402,F401  (render, content, gen_texts, slot_pos, task_prefix_ok, clean_codes, codebooks, ...)
import lib30                 # noqa: E402
import prep30                # noqa: E402

TASKS3 = ('COPY', 'LKA', 'LKB')
MAXNEW31 = {'COPY': 64, 'LKA': 8, 'LKB': 8, 'PREV': 16, 'NEXT': 16}
GATE31 = dict(prep30.GATE)                     # the round-30 dev thresholds, unchanged

# ---------------------------------------------------------------- items and families (PLAN section 2; fixed before any model run)
ITEMS_CONF = ['accordion', 'bagpipe', 'canvas', 'dinghy', 'fiddle', 'gazebo', 'harpoon', 'igloo', 'jukebox', 'lawnmower', 'mandolin', 'oboe',
              'parachute', 'quilt', 'radiator', 'sled', 'tambourine', 'tuba', 'unicycle', 'vase', 'wheelbarrow']
ITEMS_DEV = ['xylophone', 'yacht', 'zither', 'banjo', 'catamaran', 'dumbbell', 'flute', 'grill', 'hourglass', 'jigsaw', 'kiln', 'loom', 'metronome',
             'paddle']
ITEMS_RESERVE = ['easel', 'ferret', 'goblet', 'harmonica', 'inkwell', 'javelin']
FAM_CONF = ['The {item} fair is set for', 'The {item} class meets on', 'The {item} sale starts on', 'The {item} talk is planned for',
            'The {item} tour leaves on', 'The {item} demo happens on', 'The {item} contest ends on', 'The {item} drive is held on']
FAM_DEV = ['The {item} show opens on', 'The {item} lesson is on', 'The {item} visit is due on', 'The {item} test runs on']
FAM_RESERVE = ['The {item} picnic falls on', 'The {item} sermon is given on']
SEED = dict(conf31=3101, dev31=3102)
BOOT_A, BOOT_B = 3105, 3106
REPEAT_MOD = 8                                 # repeat-decode subset: (item rank + family rank) % 8 == 0 (one scene per item, 21 of 168)


def in_repeat(sc): return (sc['item_rank'] + sc['family_rank']) % REPEAT_MOD == 0


def design(split, items, fams):
    """every item with every family once; item and family indices shuffled; start day (item index + family index) mod 7."""
    rng = random.Random(SEED[split]); it = list(range(len(items))); fm = list(range(len(fams))); rng.shuffle(it); rng.shuffle(fm)
    out = []; b = 0
    for ii, i in enumerate(it):
        for ff, f in enumerate(fm):
            x0 = (ii + ff) % N; c = rng.choice(S.COLORS); q = rng.randint(2, 9); st = rng.choice(S.STATUSES); wid = f'wd_{split}_b{b:03d}'
            out.append(dict(domain=D, world_id=wid, scene_id=f'{wid}_both_new', block=b, cond='both_new', split=split, item=items[i], family=fams[f],
                            object=items[i], people=rng.sample(S.NAMES, 3), color=c, quantity=q, status=st, start_state=x0, item_index=i, family_index=f,
                            item_rank=ii, family_rank=ff))
            b += 1
    return out


def scene_file(name): return R31 / f'data/{name}.jsonl'


def scenes31(name): return rows(scene_file(name))


def prompt_sha(task, sc): return hashlib.sha256(content(task, sc, sc['start_state']).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- decoding with full records
def eval31(eng, scs, targets, pos=None, layer=None, V=None, tasks=TASKS3, bs=48, maxnew=None):
    """prompts always carry the scene's start state (the source sentence); the slot is replaced by V (n, dim) when given, else the prompt
    of each target state is decoded (true target). Returns {task: [record]} with text, tokens, ended, stop, length."""
    out = {}
    for t in tasks:
        if V is None: texts = [content(t, s, x) for s, x in zip(scs, targets)]
        else: texts = [content(t, s, s['start_state']) for s in scs]
        out[t] = gen_texts(eng, texts, pos, layer, V, bs=bs, max_new=(maxnew or MAXNEW31)[t])
    return out


# ---------------------------------------------------------------- scoring (rebuilt from texts; used by every analysis)
def books(sc): return codebooks(sc, D)


def copy_ok31(r, sc, x): return bool(r['ended']) and Ev.ws_norm(r['text']) == Ev.ws_norm(render(sc, x))


def lk_ok31(r, sc, t, x): return r['text'].strip() == books(sc)[t]['code'][x]


def lk_class31(r, sc, t, x):
    s = r['text'].strip(); cb = books(sc)[t]['code']
    if s == cb[x]: return 'right'
    if not r['ended']: return 'truncated'
    if re.fullmatch(r'[A-Z]', s): return 'in_table_wrong' if s in cb else 'out_of_table_letter'
    return 'not_single_letter'
