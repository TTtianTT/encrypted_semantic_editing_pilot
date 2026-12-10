"""Round 21 B67 (LEAD_ROUND21 section 4; CPU): audit of the number macros printed right after a bound, in the main text and the
appendices (main.tex, sections/*.tex; every \\input'ed file of the paper that holds prose).
A bound is one of: the symbols <=, >=, <, > (as the Unicode signs or as \\le, \\leq, \\ge, \\geq, <, > in math), or the words 'at most',
'at least', 'under', 'below', 'above', 'no more than', 'as few as' (case-insensitive). A macro follows the bound if only spaces, '$', '~',
'{}' and thin spaces stand between them. Upper bounds (<=, <, at most, under, below, no more than) need printed value >= exact value;
lower bounds (>=, >, at least, above, as few as) need printed value <= exact value (exact value and printed text from claims.yaml,
written by build_claims.py from the derived or file value). Integers and non-numeric texts are listed and not judged.
Output: generated/bound_audit.json (every hit, its direction, exact and printed values, verdict, and the claim_map fmt)."""
import re
import yaml
from common import *

UPPER = (r'\\le(?:q)?(?![a-zA-Z])', r'≤', r'<', r'at most', r'under', r'below', r'no more than')
LOWER = (r'\\ge(?:q)?(?![a-zA-Z])', r'≥', r'>', r'at least', r'above', r'as few as')
GAP = r'(?:\s|\$|~|\{\}|\\,|\\;|\\!|\\ )*'
PAT = re.compile('(' + '|'.join(UPPER + LOWER) + ')' + GAP + r'\\(CL[A-Za-z]+)\b', re.I)
WORD = re.compile(r'^(at most|at least|under|below|above|no more than|as few as)$', re.I)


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
    cmap = yaml.safe_load((PAPER / 'claim_map.yaml').read_text()); FMT = {}
    for c in cmap['claims']:
        for n in c.get('numbers', []): FMT[n['macro']] = n.get('fmt')
    files = [PAPER / 'main.tex'] + sorted((PAPER / 'sections').glob('*.tex')); hits = []
    for f in files:
        for i, line in enumerate(f.read_text().split('\n'), 1):
            body = line.split('%')[0] if not line.lstrip().startswith('%') else ''
            for m in PAT.finditer(body):
                tok, mac = m.group(1), m.group(2)
                if WORD.match(tok) and m.start(1) > 0 and body[m.start(1) - 1].isalpha(): continue      # part of a longer word
                if WORD.match(tok) and m.end(1) < len(body) and body[m.end(1)].isalpha(): continue
                h = dict(file=str(f.relative_to(PAPER)), line=i, bound=tok, direction=direction(tok), macro=mac, fmt=FMT.get(mac), context=body[max(0, m.start() - 50):m.end() + 10].strip())
                rec = M.get(mac)
                if rec is None: h['verdict'] = 'macro not in claims.yaml'; hits.append(h); continue
                v, t = rec['value'], rec['text']; h.update(exact=v, printed=t, claim=rec['claim'])
                try: tv = float(str(t).replace('\\%', '').replace('%', ''))
                except ValueError: h['verdict'] = 'not numeric'; hits.append(h); continue
                if isinstance(v, bool) or not isinstance(v, (int, float)): h['verdict'] = 'not numeric'; hits.append(h); continue
                if isinstance(v, int) or float(v).is_integer() and str(t).lstrip('-').isdigit(): h['verdict'] = 'integer'; hits.append(h); continue
                pct = '%' in str(t); ev = float(v) * (100 if pct and abs(float(v)) <= 1 else 1)
                ok = tv >= ev - 1e-12 if h['direction'] == 'upper' else tv <= ev + 1e-12
                h['verdict'] = 'ok' if ok else 'violates'; hits.append(h)
    out = dict(rule=__doc__.split('\n')[3], files=[str(f.relative_to(PAPER)) for f in files], hits=hits,
               violations=sorted({h['macro'] for h in hits if h['verdict'] == 'violates'}),
               counts={k: sum(h['verdict'] == k for h in hits) for k in ('ok', 'violates', 'integer', 'not numeric', 'macro not in claims.yaml')})
    (PAPER / 'generated/bound_audit.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print('bound_audit hits', len(hits), out['counts'], 'violations', out['violations'], flush=True)
    for h in hits:
        if h['verdict'] == 'violates': print(' ', h['macro'], h['direction'], 'exact', h['exact'], 'printed', h['printed'], 'fmt', h['fmt'], h['file'], h['line'], flush=True)


if __name__ == '__main__':
    main()
