"""Round 21 B67 / round 22 B69 (CPU): audit of the number macros printed right after a bound, in the main text and the appendices
(main.tex and sections/*.tex, which hold all prose of the paper; the generated tables use no claim macros).
A bound is one of: the symbols <=, >=, <, > (as the Unicode signs or as \\le, \\leq, \\ge, \\geq, <, > in math), or the words 'at most',
'at least', 'under', 'below', 'above', 'no more than', 'as few as' (case-insensitive). A macro follows the bound if only spaces, '$', '~',
'{}' and thin spaces stand between them. Upper bounds (<=, <, at most, under, below, no more than) need printed value >= exact value;
lower bounds (>=, >, at least, above, as few as) need printed value <= exact value (exact value and printed text from claims.yaml,
written by build_claims.py from the derived or file value). Integers and non-numeric texts are listed and not judged.
B69: a bound macro carries round: up (upper bound) or round: down (lower bound) in claim_map.yaml; a macro used both after a bound and
as a plain value elsewhere in the text is listed under 'multi_use' with its bound positions, which take the macro <name>Bd (same source,
directed rounding) once the lead replaces them; the plain uses keep the round-to-nearest macro.
Round 23 B74: upper bounds also "less than", "fewer than", "up to", "within"; lower bounds also "more than", "over", "exceeds" (integers are
not judged, as for every bound). A macro followed by an en dash and another macro is the low end of an interval (lo--hi): listed under
"intervals", not judged, and counted as a plain (round-to-nearest) use.
Output: generated/bound_audit.json (every hit, its direction, exact and printed values, round, verdict, and the claim_map fmt)."""
import re
import yaml
from common import *

UPPER = (r'\\le(?:q)?(?![a-zA-Z])', r'≤', r'<', r'at\s+most', r'under', r'below', r'no\s+more\s+than',
         r'less\s+than', r'fewer\s+than', r'up\s+to', r'within')                                  # round 23 B74: the last four added
LOWER = (r'\\ge(?:q)?(?![a-zA-Z])', r'≥', r'>', r'at\s+least', r'above', r'as\s+few\s+as',
         r'more\s+than', r'over', r'exceed(?:s|ing)?')                                             # round 23 B74: the last three added (judged only for non-integer macros)
GAP = r'(?:\s|\$|~|\{\}|\\,|\;|\\!|\\ )*'
PAT = re.compile('(' + '|'.join(UPPER + LOWER) + ')' + GAP + r'\\(CL[A-Za-z]+)\b', re.I)
WORD = re.compile(r'^(at most|at least|under|below|above|no more than|as few as|less than|fewer than|up to|within|more than|over|exceed(?:s|ing)?)$', re.I)
ANY = re.compile(r'\\(CL[A-Za-z]+)\b')
INTERVAL = re.compile(GAP + r'(?:--|–|\\text(?:en)?dash\b)' + GAP + r'\\CL[A-Za-z]+')   # 'lo--hi': an interval, rounded to nearest, not judged
OTHER = re.compile(r'\b(greater\s+than|as\s+low\s+as|as\s+high\s+as)' + GAP + r'\\(CL[A-Za-z]+)\b', re.I)   # comparisons outside the list: reported, not judged


def direction(tok):
    for p in UPPER:
        if re.fullmatch(p, tok, re.I): return 'upper'
    for p in LOWER:
        if re.fullmatch(p, tok, re.I): return 'lower'
    raise ValueError(tok)


def main():
    require_slurm()
    C = yaml.safe_load((PAPER / 'claims.yaml').read_text()); M = {}
    for c in C['claims']:
        for n in c.get('numbers', []): M[n['macro']] = dict(value=n.get('value'), text=n.get('text'), claim=c['id'])
    cmap = yaml.safe_load((PAPER / 'claim_map.yaml').read_text()); FMT = {}; RND = {}
    for c in cmap['claims']:
        for n in c.get('numbers', []): FMT[n['macro']] = n.get('fmt'); RND[n['macro']] = n.get('round')
    files = [PAPER / 'main.tex'] + sorted((PAPER / 'sections').glob('*.tex')); hits = []; uses = []
    other = []; interval = []
    for f in files:
        body = '\n'.join(re.sub(r'(?<!\\)%.*', '', l) for l in f.read_text().split('\n'))      # comments removed; a bound may wrap to the next line
        ln = lambda p: body.count('\n', 0, p) + 1
        ctx = lambda a, b: re.sub(r'\s+', ' ', body[max(0, a - 50):b + 10]).strip()
        at = set()
        if True:
            for m in OTHER.finditer(body):
                if not (m.start(1) > 0 and body[m.start(1) - 1].isalpha()): other.append(dict(file=str(f.relative_to(PAPER)), line=ln(m.start(2)), words=re.sub(r'\s+', ' ', m.group(1)), macro=m.group(2), context=ctx(m.start(), m.end())))
            for m in PAT.finditer(body):
                tok, mac = m.group(1), m.group(2)
                if WORD.match(re.sub(r'\s+', ' ', tok)) and m.start(1) > 0 and body[m.start(1) - 1].isalpha(): continue      # part of a longer word
                if WORD.match(re.sub(r'\s+', ' ', tok)) and m.end(1) < len(body) and body[m.end(1)].isalpha(): continue
                if INTERVAL.match(body, m.end()): interval.append(dict(file=str(f.relative_to(PAPER)), line=ln(m.start(2)), bound=re.sub(r"\s+", " ", tok), macro=mac, context=ctx(m.start(), m.end() + 30))); continue   # B74: lo--hi, a plain (nearest) use
                at.add(m.start(2) - 1); tok = re.sub(r'\s+', ' ', tok); i = ln(m.start(2))
                h = dict(file=str(f.relative_to(PAPER)), line=i, bound=tok, direction=direction(tok), macro=mac, fmt=FMT.get(mac), round=RND.get(mac),
                         context=ctx(m.start(), m.end()))
                rec = M.get(mac)
                if rec is None: h['verdict'] = 'macro not in claims.yaml'; hits.append(h); continue
                v, t = rec['value'], rec['text']; h.update(exact=v, printed=t, claim=rec['claim'])
                try: tv = float(str(t).replace('\\%', '').replace('%', ''))
                except ValueError: h['verdict'] = 'not numeric'; hits.append(h); continue
                if isinstance(v, bool) or not isinstance(v, (int, float)): h['verdict'] = 'not numeric'; hits.append(h); continue
                if isinstance(v, int) or float(v).is_integer() and str(t).lstrip('-').isdigit(): h['verdict'] = 'integer'; hits.append(h); continue
                pct = '%' in str(t); ev = float(v) * (100 if pct and abs(float(v)) <= 1 else 1)
                ok = tv >= ev - 1e-12 if h['direction'] == 'upper' else tv <= ev + 1e-12
                h['verdict'] = 'ok' if ok else 'violates'
                h['round_matches'] = h['round'] == {'upper': 'up', 'lower': 'down'}[h['direction']]
                hits.append(h)
            for m in ANY.finditer(body):
                if m.start() not in at: uses.append(dict(file=str(f.relative_to(PAPER)), line=ln(m.start()), macro=m.group(1), context=ctx(m.start(), m.end())))
    bound_macros = {h['macro'] for h in hits if h['verdict'] in ('ok', 'violates')}
    multi = {}
    for mac in sorted(bound_macros):
        plain = [u for u in uses if u['macro'] == mac]
        if plain: multi[mac] = dict(bd=mac + 'Bd', exact=M[mac]['value'], bound_positions=[dict(file=h['file'], line=h['line'], direction=h['direction'], context=h['context']) for h in hits if h['macro'] == mac],
                                    plain_positions=[dict(file=u['file'], line=u['line'], context=u['context']) for u in plain])
    dirs = {}
    for h in hits:
        if h['verdict'] in ('ok', 'violates'): dirs.setdefault(h['macro'], set()).add(h['direction'])
    out = dict(rule=__doc__.split('\n')[3], files=[str(f.relative_to(PAPER)) for f in files], hits=hits, multi_use=multi,
               other_comparisons=other, intervals=interval, both_directions=sorted(m for m, d in dirs.items() if len(d) > 1),
               violations=sorted({h['macro'] for h in hits if h['verdict'] == 'violates'}),
               violations_outside_multi_use=sorted({h['macro'] for h in hits if h['verdict'] == 'violates' and h['macro'] not in multi}),
               round_mismatch=sorted({h['macro'] for h in hits if h.get('round_matches') is False and h['macro'] not in multi}),
               counts={k: sum(h['verdict'] == k for h in hits) for k in ('ok', 'violates', 'integer', 'not numeric', 'macro not in claims.yaml')})
    (PAPER / 'generated/bound_audit.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print('bound_audit hits', len(hits), out['counts'], 'violations', out['violations'], flush=True)
    print('violations outside multi-use', out['violations_outside_multi_use'], 'round mismatch', out['round_mismatch'], 'both directions', out['both_directions'], flush=True)
    for h in hits:
        if h['verdict'] in ('ok', 'violates'): print(' ', h['verdict'], h['macro'], h['direction'], 'exact', h['exact'], 'printed', h['printed'], 'fmt', h['fmt'], 'round', h['round'], h['file'], h['line'], flush=True)
    for o in interval: print(" interval (not judged)", o["bound"], o["macro"], o["file"], o["line"], "|", o["context"], flush=True)
    for o in other: print(' other', o['words'], o['macro'], o['file'], o['line'], '|', o['context'], flush=True)
    for mac, d in multi.items():
        print(' multi', mac, '->', d['bd'], 'bound at', [(p['file'], p['line']) for p in d['bound_positions']], 'plain at', [(p['file'], p['line']) for p in d['plain_positions']], flush=True)


if __name__ == '__main__':
    main()
