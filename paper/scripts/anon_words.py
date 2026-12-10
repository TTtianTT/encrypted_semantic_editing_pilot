"""Round 22 B72 (LEAD_ROUND22 section 4): the author strings the anonymity checks look for, stored only as SHA-256 of the lower-cased word,
so that no file of the supplementary package holds them in a reversible form (plain, rot13 or otherwise). Used by supplement_anon.py
(no author string may remain in a packaged file) and submission_check.py (PDF, tex sources, and the package).
Matching, case-insensitive: SUBSTRING words match anywhere (every distinct n-gram of the text of the word's length is hashed and compared);
WHOLE words match as whole alphanumeric tokens only (as substrings the short ones would hit common English words).
find(text) returns [(line, matched text)]; variants='all' also scans the rot13 and the reversed text (a check that no file carries an
encoded copy), reporting the line and the decoded match."""
import codecs
import hashlib
import re

SUBSTRING = {                       # length -> SHA-256 of the lower-cased word
    6: {'3b122b9d4638c4ddb162f8b7c7de993f1ed87faafb21796fcebe2540fe6d8f4d'},
    7: {'2f4e712628eb2c707bfb85cd12b012fa8a2b8679733925d02ea0efaa325c42dc', '42177699386fb25ccb0092ec83fb701b8e96cc11ef8ecda5a642c0ee8da4f69a'},
    8: {'dc7df93b8f83d89f16a0622ca45fdde177768b9eab6207e7350741f7b480da48'},
    9: {'d864a1115e6c4c4048a7d933fa9e15e9d31109a1b48c76a904756ffab062e369'},
    10: {'3aeb002460381c6f258e8395d3026f571f0d9a76488dcd837639b13aed316560'},
    12: {'7c853651f58caf1e3c21765db4d6d975bfeb4f8b4ef86d168afce49fbe4255cc'},
}
WHOLE = {'2de2a32d6fe8f588139f503673d6f951204993186cf2f9af5701408452a2f46c', '0852de026b7efe21918afa89648ad82a8d3a211406709adcda46285c432ce099'}


def _h(s):
    return hashlib.sha256(s.encode('utf-8', 'surrogatepass')).hexdigest()


def _scan(low):
    """[(start, end)] of every match in the lower-cased text."""
    out = []
    for L, hs in SUBSTRING.items():
        grams = {low[i:i + L] for i in range(len(low) - L + 1)}
        for g in grams:
            if _h(g) in hs: out += [(m.start(), m.end()) for m in re.finditer(re.escape(g), low)]
    toks = {}
    for m in re.finditer(r'[a-z0-9]+', low): toks.setdefault(m.group(0), []).append((m.start(), m.end()))
    for t, pos in toks.items():
        if _h(t) in WHOLE: out += pos
    return sorted(set(out))


def find(text, variants='plain'):
    low = text.lower(); hits = []
    for s, e in _scan(low): hits.append((low.count('\n', 0, s) + 1, text[s:e] if len(text) == len(low) else low[s:e]))
    if variants == 'all':
        r = codecs.encode(low, 'rot13')
        for s, e in _scan(r): hits.append((r.count('\n', 0, s) + 1, 'rot13:' + r[s:e]))
        v = low[::-1]
        for s, e in _scan(v): hits.append((low.count('\n', 0, len(low) - e) + 1, 'reversed:' + v[s:e]))
    return hits


def has_author(text):
    return bool(_scan(text.lower()))
