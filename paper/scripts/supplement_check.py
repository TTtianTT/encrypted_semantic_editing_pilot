"""Paper v7.1: independent check of the final anonymous supplementary ZIP (written separately from supplement_anon.py, sharing no
anonymisation code; it imports only the round list and the hashed author words).
Usage (via sbatch + srun): supplement_check.py ZIP [--repo REPO] [--layout experiments] [--report OUT.md] [--selftest]
Exit code 0 only if every check passes (and, with --selftest, every regression test gives its expected outcome).

Checks on the ZIP as uploaded (every member; .gz members decompressed, nested .zip members opened):
 1 structure   one top directory; no .git, no absolute or '..' names, no symlinks; only code, JSON, the four README/index files,
               requirements.txt and SHA256SUMS; no reports, plans, instructions, logs, REPRODUCE.md or anon_words.py; no ZIP comment
               and no extra fields (no uid or gid).
 2 checksums   SHA256SUMS lists every other file exactly once and every hash matches.
 3 protocols   every protocol and lock file of the 20 rounds (from the repository) is at experiments/<directory>/<file>; its content
               equals the repository file after the documented changes (local paths -> <ROOT>; commit identifiers removed; in the lock
               files lock_commit -> lock_date and the units' commits -> their dates); PROTOCOLS.md lists each file once with the
               original SHA-256, the packaged SHA-256 and the lock date of the commit that locked it.
 4 commits     no git commit identifier of the repository (full, or abbreviated to 7 or more characters) in any file name or content.
               The commits are read at run time from the local git history (git rev-list --all --reflog); none is stored here.
 5 identity    no author string (hashed words, also rot13 and reversed), user name, git user name or e-mail, home or repository path,
               top-level local directories, repository owner or name, code-hosting URL, e-mail address or host domain; all read at run
               time, none stored here.
 6 fig3        fig3_offline/ unpacked into a fresh directory outside any git work tree: python -I recompute.py exits 0; two tampered
               copies (checksums updated so only the recomputation can catch them) must exit non-zero.
--selftest: regression tests on modified temporary copies of the ZIP (A nested and abbreviated commit identifiers, B a missing or
moved protocol file, C a wrong checksum, D legitimate model revisions and data hashes that must pass)."""
import argparse
import bisect
import codecs
import getpass
import gzip
import hashlib
import io
import json
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HEX = re.compile(r'(?<![0-9A-Fa-f])[0-9A-Fa-f]{7,40}(?![0-9A-Fa-f])')
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
TOP_FILES = {'README.md', 'PROTOCOLS.md', 'ANONYMISATION.md', 'SHA256SUMS'}
CODE_EXT = ('.py', '.slurm', '.sh', '.json', '.jsonl', '.json.gz')
FIG3_EXTRA = {'fig3_offline/README.md', 'fig3_offline/requirements.txt', 'fig3_offline/SHA256SUMS'}


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def sha(b):
    return hashlib.sha256(b).hexdigest()


class Repo:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.commits = sorted(set(run(['git', 'rev-list', '--all', '--reflog'], self.path).stdout.split()))
        assert len(self.commits) > 10, 'no git history found'
        sys.path.insert(0, str(self.path / 'paper/scripts'))
        from appendix_tables import ROUNDS
        from anon_words import find
        self.rounds, self.find = ROUNDS, find
        main = Path(run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], self.path).stdout.strip()).parent
        self.main = main
        self.roots = [(str(main), '<ROOT>'), (str(main.parents[1] / 'models'), '<ROOT>/models'), (str(main.parents[1] / 'envs'), '<ROOT>/envs')]
        terms = {'user name': getpass.getuser(), 'home directory': str(Path.home()), 'repository path': str(main),
                 'local top directory (repository)': '/' + main.parts[1] + '/', 'local top directory (home)': '/' + Path.home().parts[1] + '/'}
        for k in ('user.name', 'user.email'):
            v = run(['git', 'config', k], self.path).stdout.strip()
            if v: terms[f'git {k}'] = v
        for line in run(['git', 'remote', '-v'], self.path).stdout.splitlines():
            m = re.search(r'[:/]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?\s', line + ' ')
            if m: terms['repository owner'] = m.group(1); terms['repository name'] = m.group(2)
        host = socket.getfqdn()
        if '.' in host: terms['host domain'] = host.split('.', 1)[1]
        terms['code-hosting URL'] = 'github.com'
        self.terms = {k: v for k, v in terms.items() if v and len(v) >= 4}

    def commit_of(self, tok):
        t = tok.lower(); i = bisect.bisect_left(self.commits, t)
        return self.commits[i] if i < len(self.commits) and self.commits[i].startswith(t) else None

    def date(self, h):
        return run(['git', 'show', '-s', '--format=%cs', h], self.path).stdout.strip()

    def protocol_files(self, d):
        fs = run(['git', 'ls-files', f'experiments/{d}/'], self.path).stdout.split()
        return sorted(Path(f).name for f in fs if Path(f).parent == Path(f'experiments/{d}') and re.fullmatch(r'protocol(_[A-Za-z0-9]+)?\.json', Path(f).name))


def members(z):
    """{name: bytes} of the regular files of a ZIP, and the problems of its metadata."""
    out, meta = {}, []
    if z.comment: meta.append('ZIP comment present')
    for i in z.infolist():
        if i.extra: meta.append(f'extra field (e.g. uid/gid) on {i.filename}')
        if i.filename.startswith('/') or '..' in Path(i.filename).parts: meta.append(f'unsafe name {i.filename}')
        if (i.external_attr >> 16) & 0o170000 == 0o120000: meta.append(f'symlink {i.filename}')
        if not i.is_dir(): out[i.filename] = z.read(i)
    return out, meta


def texts(name, data, depth=0):
    """[(label, text)] of a member: its name, its content (decompressed if .gz, members if .zip)."""
    out = [(name + ' (file name)', name)]
    if name.endswith('.gz'):
        try: data = gzip.decompress(data)
        except OSError: pass
    if name.endswith('.zip') and depth < 3:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            ms, _ = members(z)
            for n, b in ms.items(): out += texts(f'{name}!{n}', b, depth + 1)
        return out
    out.append((name, data.decode('utf-8', errors='replace')))
    return out


SCAN_CACHE = {}


def scan_member(n, b, repo):
    """Commit identifiers and identity strings in one member (its name and content, decompressed or unpacked)."""
    chits, ihits, n40, n64 = [], [], 0, 0
    for label, t in texts(n, b):
        for m in HEX.finditer(t):
            if repo.commit_of(m.group(0)): chits.append(dict(file=label, line=t.count('\n', 0, m.start()) + 1, token=m.group(0)))
        n40 += len(re.findall(r'(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])', t)); n64 += len(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])', t))
        low = t.lower()
        for k, v in repo.terms.items():
            if v.lower() in low: ihits.append(dict(file=label, kind=k))
        for line, w in repo.find(t, 'all'): ihits.append(dict(file=label, kind=f'author string (line {line})'))
        for m in EMAIL.finditer(t): ihits.append(dict(file=label, kind='e-mail address', token=m.group(0)))
    return chits, ihits, n40, n64


def check(zp, repo, layout='experiments', fig3=True):
    res = {}
    with zipfile.ZipFile(zp) as z: files, meta = members(z)
    tops = {n.split('/', 1)[0] for n in files}
    top = tops.pop() if len(tops) == 1 else None
    rel = {n.split('/', 1)[1]: b for n, b in files.items()} if top else {}

    # 1 structure
    bad = list(meta) + ([] if top else [f'top directories: {sorted(tops)}'])
    for n in rel:
        p = Path(n); low = n.lower()
        if '.git' in p.parts: bad.append(f'.git in {n}')
        if n in TOP_FILES or n in FIG3_EXTRA: continue
        if p.name == 'anon_words.py': bad.append(f'author-word hashes: {n}')
        elif not low.endswith(CODE_EXT): bad.append(f'not code or protocol: {n}')
    res['structure'] = dict(ok=not bad, problems=bad, files=len(rel), top=top)

    # 2 checksums
    bad = []; sums = {}
    for line in rel.get('SHA256SUMS', b'').decode(errors='replace').splitlines():
        m = re.fullmatch(r'([0-9a-f]{64})  (.+)', line)
        if not m: bad.append(f'malformed line: {line[:80]}'); continue
        if m.group(2) in sums: bad.append(f'listed twice: {m.group(2)}')
        sums[m.group(2)] = m.group(1)
    others = set(rel) - {'SHA256SUMS'}
    bad += [f'not listed: {n}' for n in sorted(others - set(sums))] + [f'listed but missing: {n}' for n in sorted(set(sums) - others)]
    bad += [f'hash mismatch: {n}' for n in sorted(others & set(sums)) if sha(rel[n]) != sums[n]]
    if 'SHA256SUMS' not in rel: bad.append('SHA256SUMS missing')
    res['checksums'] = dict(ok=not bad, problems=bad, listed=len(sums))

    # 3 protocols
    bad = []; n_exp = 0; index = {}
    for line in rel.get('PROTOCOLS.md', b'').decode(errors='replace').splitlines():
        m = re.fullmatch(r'\| (v\d+) \| `([^`]+)` \| ([^|]+) \| `([0-9a-f]{64})` \| (same|`[0-9a-f]{64}`) \|', line.strip())
        if m:
            if m.group(2) in index: bad.append(f'PROTOCOLS.md lists twice: {m.group(2)}')
            index[m.group(2)] = dict(round=m.group(1), date=m.group(3).strip(), orig=m.group(4), pkg=m.group(5).strip('`'))
    expected = set()
    for r, d in repo.rounds:
        lock = json.loads((repo.path / f'experiments/{d}/protocol_lock.json').read_text())
        units = lock.get('units') if isinstance(lock.get('units'), dict) else None
        for fn in repo.protocol_files(d):
            n_exp += 1; f = f'experiments/{d}/{fn}' if layout == 'experiments' else f'rounds/{r}/{fn}'; expected.add(f)
            raw = (repo.path / f'experiments/{d}/{fn}').read_bytes()
            if f not in rel: bad.append(f'missing: {f}'); continue
            got = rel[f]
            # the documented changes, re-implemented here
            t = raw.decode()
            for a, b in repo.roots: t = t.replace(a, b)
            if fn == 'protocol_lock.json':
                try: gj = json.loads(got)
                except ValueError: bad.append(f'not JSON: {f}'); continue
                exp = {k: v for k, v in json.loads(t).items() if k != 'lock_commit'}
                if 'lock_commit' in lock: exp['lock_date'] = repo.date(lock['lock_commit'])
                if units: exp['units'] = {u: repo.date(c) for u, c in units.items()}
                exp = json.loads(HEX.sub(lambda m: '<git-commit>' if repo.commit_of(m.group(0)) else m.group(0), json.dumps(exp, ensure_ascii=False)))
                if 'anonymised' not in gj: bad.append(f'no anonymisation note: {f}')
                if {k: v for k, v in gj.items() if k != 'anonymised'} != exp: bad.append(f'content differs from the repository file after the documented changes: {f}')
                want_date = '; '.join(f'{x} ({", ".join(u for u in units if repo.date(units[u]) == x)})' for x in sorted({repo.date(c) for c in units.values()})) if units else repo.date(lock['lock_commit'])
            else:
                exp = HEX.sub(lambda m: '<git-commit>' if repo.commit_of(m.group(0)) else m.group(0), t).encode()
                if got != exp: bad.append(f'content differs from the repository file after the documented changes: {f}')
                unit = re.fullmatch(r'protocol_(.+)\.json', fn)
                want_date = repo.date(units[unit.group(1)]) if (unit and units) else repo.date(lock['lock_commit'])
            row = index.get(f)
            if not row: bad.append(f'not in PROTOCOLS.md: {f}'); continue
            if row['round'] != r: bad.append(f'PROTOCOLS.md round label {row["round"]} for {f} (expected {r})')
            if row['orig'] != sha(raw): bad.append(f'PROTOCOLS.md original SHA-256 wrong: {f}')
            if (row['orig'] if row['pkg'] == 'same' else row['pkg']) != sha(got): bad.append(f'PROTOCOLS.md package SHA-256 wrong: {f}')
            if row['date'] != want_date: bad.append(f'PROTOCOLS.md lock date {row["date"]} for {f} (git: {want_date})')
    bad += [f'PROTOCOLS.md lists a file not expected: {f}' for f in sorted(set(index) - expected)]
    res['protocols'] = dict(ok=not bad and n_exp == len(index), problems=bad, expected=n_exp, listed=len(index),
                            rounds=len(repo.rounds), present=sum(f in rel for f in expected))

    # 4 commits and 5 identity
    chits, ihits, n_hex40, n_hex64 = [], [], 0, 0
    for n, b in sorted(rel.items()):
        key = (n, sha(b))
        if key not in SCAN_CACHE: SCAN_CACHE[key] = scan_member(n, b, repo)    # same name and bytes give the same result (self-tests)
        c, i, h40, h64 = SCAN_CACHE[key]; chits += c; ihits += i; n_hex40 += h40; n_hex64 += h64
    res['commits'] = dict(ok=not chits, hits=chits, commits_in_history=len(repo.commits), hex40_kept=n_hex40, hex64_kept=n_hex64)
    res['identity'] = dict(ok=not ihits, hits=ihits, terms=sorted(repo.terms))

    # 6 fig3
    if fig3: res['fig3'] = fig3_check({n[len('fig3_offline/'):]: b for n, b in rel.items() if n.startswith('fig3_offline/')})
    res['ok'] = all(v['ok'] for k, v in res.items() if isinstance(v, dict))
    return res


def fig3_check(files):
    base = Path(tempfile.mkdtemp(prefix='fig3-final-')); run_dir = base / 'fig3_offline'
    try:
        for n, b in files.items(): p = run_dir / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
        in_git = run(['git', 'rev-parse', '--is-inside-work-tree'], run_dir).returncode == 0
        r = run([sys.executable, '-I', 'recompute.py'], run_dir)

        def tampered(tag, edit):
            t = base / f'tamper_{tag}'; shutil.copytree(run_dir, t, ignore=shutil.ignore_patterns('results.json', 'fig3.pdf')); f = edit(t)
            lines = [l if not l.endswith('  ' + f) else f'{sha((t / f).read_bytes())}  {f}' for l in (t / 'SHA256SUMS').read_text().splitlines()]
            (t / 'SHA256SUMS').write_text('\n'.join(lines) + '\n')
            return run([sys.executable, '-I', 'recompute.py', '--out', str(t)], t).returncode

        def exp_g(t):
            e = json.loads((t / 'expected.json').read_text()); e['models']['qwen3_32b']['G'] += 1; (t / 'expected.json').write_text(json.dumps(e, indent=1) + '\n'); return 'expected.json'

        def rep_text(t):
            f = 'outputs/gemma/repeat_C3U4_s85.json.gz'
            with gzip.open(t / f, 'rt') as h: x = json.load(h)
            rr = x['steps'][9]['alone']['COPY'][0]; rr[1] = not rr[1]
            (t / f).write_bytes(gzip.compress(json.dumps(x).encode(), mtime=0)); return f
        tam = dict(expected_G=tampered('exp', exp_g), repeat_eos=tampered('rep', rep_text))
        return dict(ok=r.returncode == 0 and not in_git and all(v != 0 for v in tam.values()), rc=r.returncode, in_git=in_git,
                    pdf=(run_dir / 'fig3.pdf').exists(), tamper=tam, out=r.stdout.strip().splitlines()[:8], err=r.stderr.strip().splitlines()[-3:])
    finally:
        shutil.rmtree(base, ignore_errors=True)


def rezip(zp, out, edit):
    with zipfile.ZipFile(zp) as z: files, _ = members(z)
    top = next(iter(files)).split('/', 1)[0]
    rel = {n.split('/', 1)[1]: b for n, b in files.items()}
    resum = edit(rel)
    if resum:
        rel['SHA256SUMS'] = ''.join(f'{sha(rel[n])}  {n}\n' for n in sorted(rel) if n != 'SHA256SUMS').encode()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in sorted(rel):
            zi = zipfile.ZipInfo(f'{top}/{n}', date_time=(2026, 1, 1, 0, 0, 0)); zi.external_attr = 0o644 << 16; z.writestr(zi, rel[n])


def set_pkg_hash(rel, f):
    """Update the PROTOCOLS.md row of f to the new content, so that only the targeted check can catch the change."""
    t = rel['PROTOCOLS.md'].decode()
    t = re.sub(r'(\| `' + re.escape(f) + r'` \| [^|]+ \| `[0-9a-f]{64}` \| )(same|`[0-9a-f]{64}`)( \|)', lambda m: m.group(1) + f'`{sha(rel[f])}`' + m.group(3), t)
    rel['PROTOCOLS.md'] = t.encode()


def selftest(zp, repo):
    tmp = Path(tempfile.mkdtemp(prefix='suppself-')); out = []
    some_commit = repo.commits[len(repo.commits) // 2]
    with zipfile.ZipFile(zp) as z: names = [n.split('/', 1)[1] for n in z.namelist()]
    lock27 = next(n for n in names if n.endswith('round27/protocol_lock.json'))
    p29 = next(n for n in names if n.endswith('round29/protocol_C2.json'))
    p31 = next(n for n in names if n.endswith('round31/protocol.json'))
    py = next(n for n in names if n.startswith('paper/scripts/') and n.endswith('.py'))
    revs = sorted({m for n in names if n.endswith('protocol.json') for m in re.findall(r'"revision": "([0-9a-f]{40})"', zipfile.ZipFile(zp).read(f'supplement/{n}').decode())})
    assert revs and not any(repo.commit_of(r) for r in revs)

    def a1(rel):
        j = json.loads(rel[lock27]); u = next(iter(j['units'])); j['units'][u] = {'lock_date': j['units'][u], 'source': {'commit': some_commit}}
        rel[lock27] = (json.dumps(j, indent=2) + '\n').encode(); set_pkg_hash(rel, lock27); return True

    def a2(rel):
        rel[py] = rel[py] + f'# checked against {some_commit[:8]}\n'.encode(); return True

    def b1(rel):
        del rel[p29]; return True

    def b2(rel):
        rel[p29.replace('protocol_C2.json', 'old/protocol_C2.json')] = rel.pop(p29); return True

    def c1(rel):
        t = rel['SHA256SUMS'].decode().splitlines(); i = next(k for k, l in enumerate(t) if l.endswith('  ' + p31))
        h = t[i][:64]; t[i] = ('0' if h[0] != '0' else '1') + t[i][1:]; rel['SHA256SUMS'] = ('\n'.join(t) + '\n').encode(); return False

    def c2(rel):
        rel[p31] = rel[p31].replace(b'"', b"'", 1) if rel[p31].count(b'"') else rel[p31] + b' '; return False

    def c3(rel):
        t = rel['PROTOCOLS.md'].decode(); f = p31
        t2 = re.sub(r'(\| `' + re.escape(f) + r'` \| [^|]+ \| `)([0-9a-f])', lambda m: m.group(1) + ('0' if m.group(2) != '0' else '1'), t)
        assert t2 != t, 'C3: no original SHA-256 column for round31/protocol.json'; t = t2
        rel['PROTOCOLS.md'] = t.encode(); return True

    def c4(rel):
        t = rel['PROTOCOLS.md'].decode(); f = lock27
        t2 = re.sub(r'(\| `' + re.escape(f) + r'` \| [^|]+ \| `[0-9a-f]{64}` \| `)([0-9a-f])', lambda m: m.group(1) + ('0' if m.group(2) != '0' else '1'), t)
        assert t2 != t, 'C4: no package SHA-256 column for the round27 lock'
        rel['PROTOCOLS.md'] = t2.encode(); return True

    def d(rel):
        rel['experiments/round31/selftest_revisions.json'] = (json.dumps({'models': {'m': {'revision': revs[0], 'weights_sha256': sha(b'weights')}},
                                                                          'data': {'sha256': sha(b'data'), 'revisions': revs}}, indent=2) + '\n').encode(); return True
    cases = [('A1 nested full commit identifier in a lock file', a1, 'commits', False),
             ('A2 abbreviated commit identifier (8 characters) in a code comment', a2, 'commits', False),
             ('B1 protocol file deleted', b1, 'protocols', False), ('B2 protocol file moved to another path', b2, 'protocols', False),
             ('C1 one SHA256SUMS entry altered', c1, 'checksums', False), ('C2 one protocol file altered, SHA256SUMS kept', c2, 'checksums', False),
             ('C3 one original (repository) SHA-256 in PROTOCOLS.md altered', c3, 'protocols', False),
             ('C4 one package SHA-256 of an anonymised lock file in PROTOCOLS.md altered', c4, 'protocols', False),
             (f'D {len(revs)} Hugging Face model revisions (40 hex) and data and weight SHA-256 (64 hex) added', d, None, True)]
    try:
        for i, (name, edit, target, expect_ok) in enumerate(cases):
            q = tmp / f'case{i}.zip'; rezip(zp, q, edit); r = check(q, repo, fig3=False)
            failed = sorted(k for k, v in r.items() if isinstance(v, dict) and not v['ok'])
            good = (r['ok'] == expect_ok) and (target is None or target in failed)
            out.append(dict(case=name, expected='pass' if expect_ok else f'fail ({target})', overall='pass' if r['ok'] else 'fail', failed=failed, as_expected=good))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def report(zp, res, st):
    L = ['# Check of the anonymous supplementary ZIP (generated by `paper/scripts/supplement_check.py`; do not edit)', '',
         f'- File: `{zp.name}`, {zp.stat().st_size:,} bytes, SHA-256 `{sha(zp.read_bytes())}`.',
         f'- Overall: {"PASS" if res["ok"] else "FAIL"}.', '']
    s = res['structure']; L += [f'## 1 Structure: {"PASS" if s["ok"] else "FAIL"}', '', f'- {s["files"]} files under `{s["top"]}/`.'] + [f'- {p}' for p in s['problems']]
    c = res['checksums']; L += ['', f'## 2 Checksums: {"PASS" if c["ok"] else "FAIL"}', '', f'- SHA256SUMS lists {c["listed"]} files; every hash recomputed.'] + [f'- {p}' for p in c['problems']]
    p = res['protocols']; L += ['', f'## 3 Protocol and lock files: {"PASS" if p["ok"] else "FAIL"}', '',
                                f'- {p["rounds"]} rounds; {p["expected"]} files expected from the repository; {p["present"]} present at `experiments/<directory>/`; {p["listed"]} listed in PROTOCOLS.md.',
                                '- Each file\'s content equals the repository file after the documented changes; original and package SHA-256 and the lock date (git) checked.'] + [f'- {x}' for x in p['problems']]
    c = res['commits']; L += ['', f'## 4 Git commit identifiers: {"PASS" if c["ok"] else "FAIL"}', '',
                              f'- {len(c["hits"])} identifiers of the repository found ({c["commits_in_history"]} commits in the local history, read at run time).',
                              f'- Kept and allowed: {c["hex40_kept"]} 40-character hexadecimal strings (model revisions, not commits of the repository) and {c["hex64_kept"]} SHA-256 values.']
    L += [f'- `{h["file"]}` line {h["line"]}: `{h["token"]}`' for h in c['hits'][:50]]
    i = res['identity']; L += ['', f'## 5 Identity: {"PASS" if i["ok"] else "FAIL"}', '', f'- Looked for (values read at run time, not printed): {", ".join(i["terms"])}; hashed author strings (plain, rot13, reversed); e-mail addresses.',
                               f'- {len(i["hits"])} hits.'] + [f'- `{h["file"]}`: {h["kind"]}' for h in i['hits'][:50]]
    if 'fig3' in res:
        f = res['fig3']; L += ['', f'## 6 Figure 3 from the ZIP: {"PASS" if f["ok"] else "FAIL"}', '',
                               f'- Unpacked into a fresh temporary directory (inside a git work tree: {"yes" if f["in_git"] else "no"}); `python -I recompute.py`: exit code {f["rc"]}; fig3.pdf written: {"yes" if f["pdf"] else "no"}.',
                               f'- Tamper tests (checksums updated): expected G of Qwen3 + 1: exit code {f["tamper"]["expected_G"]}; one repeated COPY EOS flag of Gemma 2 flipped: exit code {f["tamper"]["repeat_eos"]} (both must be non-zero).', '', '```'] + f['out'] + f['err'] + ['```']
    if st is not None:
        L += ['', f'## Regression tests on modified copies: {"PASS" if all(x["as_expected"] for x in st) else "FAIL"}', '', '| test | expected | overall | failed checks | as expected |', '| --- | --- | --- | --- | --- |']
        L += [f'| {x["case"]} | {x["expected"]} | {x["overall"]} | {", ".join(x["failed"]) or "none"} | {"yes" if x["as_expected"] else "NO"} |' for x in st]
    return L


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('zip'); ap.add_argument('--repo', default='.'); ap.add_argument('--layout', default='experiments', choices=['experiments', 'rounds'])
    ap.add_argument('--report'); ap.add_argument('--selftest', action='store_true'); a = ap.parse_args()
    zp = Path(a.zip).resolve(); repo = Repo(a.repo)
    res = check(zp, repo, a.layout); print('\n'.join(report(zp, res, None)), flush=True)
    st = selftest(zp, repo) if a.selftest else None
    L = report(zp, res, st); print('\n'.join(L), flush=True)
    if a.report:
        Path(a.report).write_text('\n'.join(L) + '\n')
        Path(a.report).with_suffix('.json').write_text(json.dumps(dict(zip_sha256=sha(zp.read_bytes()), result=res, selftest=st), indent=1) + '\n')
    sys.exit(0 if res['ok'] and (st is None or all(x['as_expected'] for x in st)) else 1)


if __name__ == '__main__':
    main()
