"""v5 gold semantics: v4 semantics (v1 domains, scrambled maps, binding domains, hour / compass8 / season) plus the multi-template
domains weekday-mt, month-mt, hour-mt (PLAN 5.2, appendix B): a world carries template_id (assigned after the GR/GT gates) and a fixed
same-domain distractor state; the gold output is the rendered sentence itself. The evaluator does not import this module."""
import json
import sys
from functools import lru_cache
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_V3 = _HERE.parents[0] / 'composability_mechanisms_v2'
if str(_V3) not in sys.path:
    sys.path.append(str(_V3))
import sym3_semantics as S3  # noqa: E402

S1 = S3.S1
NAMES, OBJECTS, COLORS, STATUSES = S3.NAMES, S3.OBJECTS, S3.COLORS, S3.STATUSES
V1_DOMAINS = S3.V1_DOMAINS
S1B = S3.S1B
FIX3, FIX3_SEED, FIXED, PRON = S3.FIX3, S3.FIX3_SEED, S3.FIXED, S3.PRON
MAPS = {**S3.MAPS, 'egoside': {'scrmax': [0, 1, 3, 2]}}
NEW_WORDS = {
    'hour': ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'],
    'compass8': ['north', 'northeast', 'east', 'southeast', 'south', 'southwest', 'west', 'northwest'],
    'season': ['spring', 'summer', 'autumn', 'winter'],
}
NEW = list(NEW_WORDS)
MT = ['weekday-mt', 'month-mt', 'hour-mt']
NAT = 'month-nat'                                       # v8 unit N: natural WikiText sentences (world = prefix + month + suffix)
CYCLIC_ALL = ['weekday', 'month', 'compass', 'egoside'] + NEW
TEMPLATES_MT = _HERE / 'data/templates_mt.json'


def base(domain):
    return domain[:-3] if domain in MT else 'month' if domain == NAT else domain


@lru_cache(None)
def mt_templates():
    return json.loads(TEMPLATES_MT.read_text())['templates']


def states(domain):
    d = base(domain)
    if d in NEW_WORDS:
        return list(range(len(NEW_WORDS[d])))
    return S3.states(d)


def advance(domain, current, operation, mapping='natural'):
    assert operation in ('plus', 'minus')
    d = base(domain)
    if d in NEW_WORDS:
        assert mapping == 'natural'
        return (current + (1 if operation == 'plus' else -1)) % len(NEW_WORDS[d])
    if domain in MT: assert mapping == 'natural'
    if mapping == 'natural' or d in S1B:
        return S3.advance(d, current, operation, mapping)
    cyc = MAPS[d][mapping]; i = cyc.index(current)
    return cyc[(i + (1 if operation == 'plus' else -1)) % len(cyc)]


def people(world):
    return S3.people(world)


def word(domain, current, world=None):
    d = base(domain)
    if d in NEW_WORDS:
        return NEW_WORDS[d][current]
    return S3.word(d, current, world)


def mt_fields(world, current):
    d = world['domain']
    return dict(X=word(d, current), Y=word(d, world['distractor']), a=world['people'][0], o=world['object'], st=world['status'],
                color=world['color'], q=str(world['quantity']))


def render_mt(world, current, template_id):
    return mt_templates()[world['domain']][template_id]['text'].format(**mt_fields(world, current))


def nat_render(world, current):
    return world["prefix"] + word("month", current) + world["suffix"]


def gold(world, current, template=0):
    d = world["domain"]
    if d == NAT: return dict(domain=d, state=current, text=nat_render(world, current), prefix=world["prefix"], suffix=world["suffix"], structure="nat")
    if d in MT:
        tid = world['template_id']
        return dict(domain=d, state=current, template_id=tid, text=render_mt(world, current, tid), fields=mt_fields(world, current), structure='mt')
    if d in NEW_WORDS:
        assert template == 0
        return dict(domain=d, state=current, value=word(d, current), people=world['people'], object=world['object'],
                    color=world['color'], quantity=world['quantity'], status=world['status'], structure=template)
    return S3.gold(world, current, template)


def render(world, current, template=0):
    d = world["domain"]
    if d == NAT: return nat_render(world, current)
    if d in MT:
        return render_mt(world, current, world['template_id'])
    if d not in NEW_WORDS:
        return S3.render(world, current, template)
    assert template == 0
    a = world['people'][0]; o = world['object']; X = word(d, current); st = world['status']; fact = S1.fact(world)
    if d == 'hour':
        return f"The {o} event starts at {X} o'clock. Its status is {st}. {fact}"
    if d == 'season':
        return f'The {o} event is held in {X}. Its status is {st}. {fact}'
    return f"In {a}'s report, the {o} is on the {X} side. {fact}"


# ================================================================ v10 (PLAN v10 section 3, ORD): non-cyclic ordinal domain
ORD = 'ord'                                             # number words one..twelve; plus / minus do not wrap (ValueError at the ends)
ORD_WORDS = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
ORD_TEMPLATES = _HERE.parents[0] / 'composability_mechanisms_v9/data/ord/templates.json'   # v11: the v10 ORD templates


@lru_cache(None)
def ord_templates():
    return json.loads(ORD_TEMPLATES.read_text())['templates']


def ord_render(world, current):
    return ord_templates()[world['template_id']].format(n=ORD_WORDS[current], noun=world['noun'])


_states5, _advance5, _word5, _gold5, _render5, _base5 = states, advance, word, gold, render, base


def base(domain):
    return ORD if domain == ORD else _base5(domain)


def states(domain):
    return list(range(len(ORD_WORDS))) if domain == ORD else _states5(domain)


def advance(domain, current, operation, mapping='natural'):
    if domain != ORD: return _advance5(domain, current, operation, mapping)
    assert operation in ('plus', 'minus') and mapping == 'natural'
    nxt = current + (1 if operation == 'plus' else -1)
    if not 0 <= nxt < len(ORD_WORDS): raise ValueError(f'ord: {operation} from {current} leaves the range')
    return nxt


def word(domain, current, world=None):
    return ORD_WORDS[current] if domain == ORD else _word5(domain, current, world)


def gold(world, current, template=0):
    if world['domain'] != ORD: return _gold5(world, current, template)
    tt = ord_templates()[world['template_id']].format(n='{n}', noun=world['noun'])
    return dict(domain=ORD, state=current, text=ord_render(world, current), text_template=tt, template_id=world['template_id'], noun=world['noun'], structure='ord')


def render(world, current, template=0):
    return ord_render(world, current) if world['domain'] == ORD else _render5(world, current, template)


# ================================================================ v11 (PLAN v11 CONS): two-attribute domain wm (weekday x month)
# One world = one sentence with a weekday slot and a month slot; joint state s = 12 * weekday + month (84 states). The two attribute
# views share worlds, caches and states: 'wm-w' moves the weekday (mod 7), 'wm-m' moves the month (mod 12). The world fillers are the
# template-0 generator's (object, colour, quantity, status: S1 lists and the template-0 tail sentence); the person name is drawn from a
# list disjoint from the template-0 names (PLAN v11: names disjoint from the template-0 confirm sets; DEVIATIONS 1).
WM = 'wm'
WM_VIEWS = {'wm-w': 'weekday', 'wm-m': 'month'}
WM_WEEKDAYS = S1.WORDS['weekday']
WM_MONTHS = S1.WORDS['month']
WM_NAMES = ['Olivia', 'Liam', 'Noah', 'Sophia', 'Lucas', 'Mia', 'Ethan', 'Chloe', 'Ryan', 'Laura', 'Peter', 'Nina', 'Oscar', 'Julia', 'Victor', 'Hannah']
WM_TEMPLATES = ['{name} met us on {wd} in {mo}.', 'On {wd} in {mo}, {name} arrived.', 'The {mo} meeting was on {wd}.']   # PLAN v11 CONS, in order
WM_TEMPLATE_FILE = _HERE / 'data/wm/template.json'


def wm_split(s):
    return divmod(s, 12)                                # (weekday index, month index)


def wm_join(wd, mo):
    return 12 * wd + mo


@lru_cache(None)
def wm_template():
    return json.loads(WM_TEMPLATE_FILE.read_text())['template_id']


def wm_text(world, s, template_id=None):
    wd, mo = wm_split(s); tid = wm_template() if template_id is None else template_id
    core = WM_TEMPLATES[tid].format(name=world['name'], wd=WM_WEEKDAYS[wd], mo=WM_MONTHS[mo])
    return f"{core} Its status is {world['status']}. {S1.fact(world)}"


def _wm_text_template(world):
    """The gold sentence with both slots open ({wd}, {mo})."""
    tid = wm_template(); core = WM_TEMPLATES[tid].format(name=world['name'], wd='{wd}', mo='{mo}')
    return f"{core} Its status is {world['status']}. {S1.fact(world)}"


_states10, _advance10, _word10, _gold10, _render10, _base10 = states, advance, word, gold, render, base


def base(domain):
    return WM if domain in WM_VIEWS or domain == WM else _base10(domain)


def states(domain):
    return list(range(84)) if domain in WM_VIEWS or domain == WM else _states10(domain)


def advance(domain, current, operation, mapping='natural'):
    if domain not in WM_VIEWS: return _advance10(domain, current, operation, mapping)
    assert operation in ('plus', 'minus') and mapping == 'natural'; wd, mo = wm_split(current); dlt = 1 if operation == 'plus' else -1
    return wm_join((wd + dlt) % 7, mo) if WM_VIEWS[domain] == 'weekday' else wm_join(wd, (mo + dlt) % 12)


def word(domain, current, world=None):
    if domain in WM_VIEWS:
        wd, mo = wm_split(current); return WM_WEEKDAYS[wd] if WM_VIEWS[domain] == 'weekday' else WM_MONTHS[mo]
    return _word10(domain, current, world)


def gold(world, current, template=0):
    if world['domain'] != WM: return _gold10(world, current, template)
    return dict(domain=WM, state=current, text=wm_text(world, current), text_template=_wm_text_template(world), structure='wm')


def render(world, current, template=0):
    return wm_text(world, current) if world['domain'] == WM else _render10(world, current, template)
