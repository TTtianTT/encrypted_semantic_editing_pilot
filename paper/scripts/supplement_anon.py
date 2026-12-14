"""Anonymous supplementary package (round 7 B17; paper v7.1: commit identifiers, layout, per-file lock dates, final ZIP).
Usage (via sbatch + srun): supplement_anon.py [--write DIR] [--zip OUT.zip]

What the package holds (layout = the repository's own: experiments/<directory>/..., paper/scripts/...):
- the code (*.py, *.slurm, *.sh) of the 20 locked rounds and of the paper, and each round's protocol and lock files (47 files);
- fig3_offline/: the offline Figure 3 package (generated/fig3_offline, built by fig3_offline.py);
- README.md, PROTOCOLS.md (round label -> directory, every protocol and lock file with its lock date and SHA-256), ANONYMISATION.md
  (every changed file, what changed, both SHA-256) and SHA256SUMS (every file).
Left out: the packaging tools that hold or use the author-word hashes (anon_words.py and every script importing it; the hashes of
short words could be inverted by brute force), and anything that is not code or a protocol file (reports, plans, instructions, logs,
REPRODUCE.md, which names lock commits).

Changes made in the exported copy only (no repository file is changed):
(i) Local absolute paths -> <ROOT> (approved in round 7): the repository root -> <ROOT>; the local model and environment directories ->
    <ROOT>/models and <ROOT>/envs. Reversible (asserted).
(ii) Git commit identifiers of this repository are removed (paper v7.1). The set of commits is read at run time from the local git
    history (git rev-list --all --reflog) and is never written to any file. A token is a commit identifier if it is a maximal run of
    7-40 hexadecimal characters that is a prefix of a commit of this repository, so 64-character data or weight SHA-256 and the 40-character
    Hugging Face model revisions (not commits of this repository) are kept.
    - protocol_lock.json: lock_commit is replaced by lock_date (the date of that commit); under units (v17, v18) each unit's lock commit
      is replaced by the date of that commit; a field 'anonymised' says so. Unit names and every other field are kept.
    - every other file: each identifier is replaced by the text <git-commit>.
The ZIP (--zip) is deterministic: sorted entries, a fixed timestamp, no extra fields (no uid or gid), no comment."""
import bisect
import hashlib
import re
import shutil
import subprocess
import tempfile
import zipfile
from common import *

ROOT_TOKEN = '<ROOT>'
COMMIT_TOKEN = '<git-commit>'
HEX = re.compile(r'(?<![0-9A-Fa-f])[0-9A-Fa-f]{7,40}(?![0-9A-Fa-f])')
MAIN = Path(subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()).parent
LOCAL = [(str(MAIN), ROOT_TOKEN)] + [(str(MAIN.parents[1] / x), f'{ROOT_TOKEN}/{x}') for x in ('models', 'envs')]   # the main checkout's root (as written in the files)
ZIP_TIME = (2026, 1, 1, 0, 0, 0)
TOP = 'supplement'


def _commits():
    out = subprocess.run(['git', 'rev-list', '--all', '--reflog'], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    return sorted(set(out))


COMMITS = _commits()


def commit_of(tok):
    """The commit of this repository that the hexadecimal token names (full or abbreviated, >= 7 characters), or None."""
    t = tok.lower(); i = bisect.bisect_left(COMMITS, t)
    return COMMITS[i] if i < len(COMMITS) and COMMITS[i].startswith(t) else None


def commit_tokens(text):
    return [m.group(0) for m in HEX.finditer(text) if commit_of(m.group(0))]


def git_date(h):
    return subprocess.run(['git', '-C', str(REPO), 'show', '-s', '--format=%cs', h], capture_output=True, text=True, check=True).stdout.strip()


def rounds_list():
    from appendix_tables import ROUNDS
    return ROUNDS


def protocol_files(d):
    """The protocol files of a round: protocol.json, or (v17, v18) one protocol_<unit>.json per unit; then protocol_lock.json."""
    fs = subprocess.run(['git', 'ls-files', f'experiments/{d}/'], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    names = sorted(Path(f).name for f in fs if Path(f).parent == Path(f'experiments/{d}') and re.fullmatch(r'protocol(_[A-Za-z0-9]+)?\.json', Path(f).name))
    names = [n for n in names if n != 'protocol_lock.json']
    assert names and ('protocol.json' in names) == (len(names) == 1), (d, names)
    return names + ['protocol_lock.json']


def importers_of_anon_words(fs):
    return {f for f in fs if f.endswith('.py') and re.search(r'^\s*(from anon_words import|import anon_words)', (REPO / f).read_text(), re.M)}


def package_files():
    spec = [f':(glob)experiments/{d}/**' for _, d in rounds_list()] + [':(glob)paper/**']
    fs = subprocess.run(['git', 'ls-files', *spec], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    proto = {f'experiments/{d}/{fn}' for _, d in rounds_list() for fn in protocol_files(d)}
    fs = [f for f in fs if re.search(r'\.(py|slurm|sh)$', f) or f in proto]
    skip = importers_of_anon_words(fs) | {'paper/scripts/anon_words.py'}
    assert proto <= set(fs), sorted(proto - set(fs))
    return [f for f in fs if f not in skip], sorted(skip)


def anon_paths(t):
    if not any(a in t for a, _ in LOCAL): return t                              # nothing to replace
    assert ROOT_TOKEN not in t                                                   # reversibility
    for a, b in LOCAL:
        if b != ROOT_TOKEN: assert f'{MAIN}/{b.split("/", 1)[1]}' not in t      # reversibility: no repository path models/ or envs/
    for a, b in LOCAL: t = t.replace(a, b)
    return t


def deanon_paths(t):
    for a, b in reversed(LOCAL[1:]): t = t.replace(b, a)
    return t.replace(ROOT_TOKEN, LOCAL[0][0])


def anon_commits(t):
    n = [0]
    def sub(m):
        if commit_of(m.group(0)): n[0] += 1; return COMMIT_TOKEN
        return m.group(0)
    assert COMMIT_TOKEN not in t
    return HEX.sub(sub, t), n[0]


def lock_dates(d):
    """{unit or '': lock date} of a round from its protocol_lock.json ('' = the round's lock)."""
    j = json.loads((REPO / f'experiments/{d}/protocol_lock.json').read_text())
    if isinstance(j.get('units'), dict): return {u: git_date(c) for u, c in j['units'].items()}
    return {'': git_date(j['lock_commit'])}


def anon_lock(t):
    j = json.loads(t); out = {}; units = False
    if 'lock_commit' in j: out['lock_date'] = git_date(j.pop('lock_commit'))
    if isinstance(j.get('units'), dict):
        j['units'] = {u: (git_date(c) if isinstance(c, str) and commit_of(c) and len(c) == 40 else c) for u, c in j['units'].items()}; units = True
    out.update(j)
    out['anonymised'] = ('for anonymous review the git commit identifiers are removed: lock_commit is replaced by lock_date, the date of the lock commit'
                         + ("; under units, each unit's lock commit is replaced by the date of that commit" if units else '') + '.')
    return json.dumps(out, indent=2, ensure_ascii=False) + '\n'


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def variants(f):
    """{'original', 'root' (after i), 'package' (after i and ii)} SHA-256, the packaged text and what changed."""
    from anon_words import has_author
    raw = (REPO / f).read_bytes(); t = raw.decode(); a = anon_paths(t); assert a == t or deanon_paths(a).encode() == raw, f
    if f.endswith('/protocol_lock.json'): p = anon_lock(a); p, n = anon_commits(p); n_lock = 1
    else: p, n = anon_commits(a); n_lock = 0
    assert not commit_tokens(p), f; assert not has_author(p), f'author string left in {f}'
    if f.endswith('.json'): json.loads(p)
    what = [x for x, c in (('local paths -> <ROOT>', a != t), ('lock commits -> lock dates', n_lock), (f'{n} other commit identifier(s) -> {COMMIT_TOKEN}', n)) if c]
    return dict(original=sha_bytes(raw), root=sha_bytes(a.encode()), package=sha_bytes(p.encode())), dict(package=p), what


def round_index():
    rr = []
    for r, d in rounds_list():
        dates = lock_dates(d)
        for fn in protocol_files(d):
            if fn == 'protocol_lock.json':
                if '' in dates: ld = dates['']
                else:
                    g = {}
                    for u, x in dates.items(): g.setdefault(x, []).append(u)
                    ld = '; '.join(f'{x} ({", ".join(us)})' for x, us in sorted(g.items()))
            elif fn == 'protocol.json': ld = dates['']
            else: ld = dates[re.fullmatch(r'protocol_(.+)\.json', fn).group(1)]
            rr.append((r, d, fn, ld))
    return rr


def appendix_number(label):
    """Paper v7.2: the printed number of an appendix label, read from the compiled paper/main.aux (asserted to exist)."""
    m = re.search(r'\\newlabel\{' + re.escape(label) + r'\}\{\{([^}]*)\}', (PAPER / 'main.aux').read_text(errors='replace'))
    assert m, f'{label} not in paper/main.aux: compile the paper first'
    return m.group(1)


def protocol_index():
    rr = round_index(); R = rounds_list()
    L = ['# Protocol and lock files of the 20 locked rounds', '',
         f'Generated by paper/scripts/supplement_anon.py. {len(rr)} files. The paper labels the rounds v1-v20; the directories keep the names',
         'used during the work:', '',
         '| round | directory |', '| --- | --- |'] + [f'| {r} | `experiments/{d}/` |' for r, d in R] + ['',
         'Each round fixed its predictions, thresholds and decision rules in `protocol.json` (v17 and v18: one `protocol_<unit>.json` per',
         'unit, each locked by its own commit) and recorded the lock in `protocol_lock.json`. Changes after a lock were recorded as',
         'amendments, errata or documented deviations in the round\'s own records, which are not part of this package (paper, Appendices A',
         'and B). One decision rule is not in a protocol file: for Experiment B of v20 (`experiments/round31/`), `protocol.json` fixes the',
         'expected direction (difference in differences > 0) and the bootstrap analysis, but the pass rule (the paired scene-bootstrap 95%',
         'interval of the difference in differences entirely above zero, and at least two of the three seed-wise differences in differences',
         'positive) was recorded after the lock and before any Experiment B output was generated, in the round\'s deviation log (entry 6).',
         'Experiment B is a controlled re-test on scenes whose layer-5 results had been seen; see Appendix '
         + appendix_number('app:v20') + ' of the paper.', '',
         '*Lock date*: the date of the commit that locked the file (for a unit file, that unit\'s lock; for the lock files of v17 and v18, the',
         'date of each unit). *Original*: the SHA-256 of the file as locked in the repository. *Package*: the SHA-256 of the file in this',
         'package, after local paths were replaced by `<ROOT>` and the git commit identifiers were removed (see ANONYMISATION.md).', '',
         '| round | file | lock date | SHA-256 original | SHA-256 package |', '| --- | --- | --- | --- | --- |']
    for r, d, fn, ld in rr:
        v, _, _ = variants(f'experiments/{d}/{fn}')
        L.append(f"| {r} | `experiments/{d}/{fn}` | {ld} | `{v['original']}` | {'same' if v['package'] == v['original'] else '`' + v['package'] + '`'} |")
    return L


def anonymisation_md(files, skipped):
    L = ['# Anonymisation of the supplementary material', '',
         'Generated by paper/scripts/supplement_anon.py. Changes were made in the exported copy only:', '',
         '- Local absolute paths are replaced by `<ROOT>` (the repository root; the local model and environment directories become',
         '  `<ROOT>/models` and `<ROOT>/envs`). This change alone is reversible byte for byte.',
         '- Git commit identifiers of the repository are removed. In `protocol_lock.json`, `lock_commit` becomes `lock_date` (the date of',
         '  the lock commit) and, for v17 and v18, each unit\'s lock commit under `units` becomes its date; elsewhere each identifier becomes',
         f'  `{COMMIT_TOKEN}`. Data, editor and weight SHA-256 and the Hugging Face model revisions are kept.', '',
         'Files not listed are byte-identical to the repository. Left out of the package: the packaging tools that hold or use the hashed',
         'author words (' + ', '.join(f'`{Path(f).name}`' for f in skipped) + ').', '',
         '| file | change | SHA-256 original | SHA-256 package |', '| --- | --- | --- | --- |']
    n = 0
    for f in files:
        v, _, what = variants(f)
        if v['original'] != v['package']: L.append(f'| `{f}` | {"; ".join(what)} | `{v["original"]}` | `{v["package"]}` |'); n += 1
    return L + ['', f'{n} of {len(files)} files changed.']


README = """# Supplementary material: Decodable Is Not Composable

Anonymous supplementary material of the submission. It contains:

- `fig3_offline/`: a self-contained recomputation of Figure 3 (the two-lap test) from the saved model outputs. No model is loaded and
  nothing is decoded again; it needs only Python 3 with numpy (and matplotlib for the figure).
- `experiments/<directory>/`: the code and the protocol and lock files of the 20 locked rounds. `PROTOCOLS.md` maps the round labels
  of the paper (v1-v20) to the directories and lists all {nproto} protocol and lock files with their lock dates and SHA-256.
- `paper/scripts/`: the scripts that compute the tables, figures and numbers of the paper from the experiment records.
- `ANONYMISATION.md`: what was changed for anonymity, file by file. `SHA256SUMS`: the checksum of every file.

## Check the package and reproduce Figure 3

Run every command below from the unpacked `supplement/` directory, in this order. The first checks the whole package (every file
except `SHA256SUMS` itself) before anything else is run. The virtual environment and the output are created next to `supplement/`,
outside the package, so the package itself is not modified.

```bash
sha256sum -c SHA256SUMS
python3 -m venv ../fig3_env
../fig3_env/bin/pip install numpy matplotlib
mkdir -p ../fig3_out
../fig3_env/bin/python -I fig3_offline/recompute.py --out ../fig3_out
```

`python3 -m venv` needs Python's `ensurepip` (on Debian and Ubuntu, the `python3-venv` package), and the installation step
needs network access. Where numpy and matplotlib are already installed, the last line can be
`python3 -I fig3_offline/recompute.py --out ../fig3_out` instead (without matplotlib, every number is still checked but no figure is
drawn). `recompute.py` checks `fig3_offline/SHA256SUMS`, rescores every saved output, recomputes the counts, the net lap loss and its
interval, compares them with `expected.json`, prints `mismatches 0` and exits with code 0 only if every value matches, and writes
`results.json` and `fig3.pdf` to `../fig3_out`. `fig3_offline/README.md` describes the files.

## Limits

The decoded chains and model states of the rounds, the trained editors and the models are not included (too large); the scripts under
`experiments/` and `paper/` read them and do not run from this package alone. Local absolute paths are written as `<ROOT>`, and git
commit identifiers have been removed (`ANONYMISATION.md`).
"""


def write(out):
    files, skipped = package_files()
    for f in files:
        _, t, _ = variants(f); p = out / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t['package'])
    fig3 = PAPER / 'generated/fig3_offline'                                     # the offline Figure 3 package (fig3_offline.py)
    assert (fig3 / 'SHA256SUMS').exists(), 'run scripts/fig3_offline.py first'
    shutil.copytree(fig3, out / 'fig3_offline', dirs_exist_ok=True)
    nproto = len(round_index())
    (out / 'README.md').write_text(README.replace('{nproto}', str(nproto)))
    (out / 'PROTOCOLS.md').write_text('\n'.join(protocol_index()) + '\n')
    (out / 'ANONYMISATION.md').write_text('\n'.join(anonymisation_md(files, skipped)) + '\n')
    allf = sorted(str(p.relative_to(out)) for p in out.rglob('*') if p.is_file())
    (out / 'SHA256SUMS').write_text(''.join(f'{sha_bytes((out / f).read_bytes())}  {f}\n' for f in allf))
    return files, skipped


def make_zip(src, zp):
    names = sorted(str(p.relative_to(src)) for p in src.rglob('*') if p.is_file())
    zp.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in names:
            zi = zipfile.ZipInfo(f'{TOP}/{n}', date_time=ZIP_TIME); zi.external_attr = 0o644 << 16; zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, (src / n).read_bytes())
    return names


def main():
    require_slurm(); g = PAPER / 'generated/supplement'; g.mkdir(parents=True, exist_ok=True)
    files, skipped = package_files()
    (g / 'anonymisation.md').write_text('\n'.join(anonymisation_md(files, skipped)) + '\n')
    (g / 'protocol_sha256.md').write_text('\n'.join(protocol_index()) + '\n')
    if '--write' in sys.argv: write(Path(sys.argv[sys.argv.index('--write') + 1]))
    if '--zip' in sys.argv:
        zp = Path(sys.argv[sys.argv.index('--zip') + 1]); tmp = Path(tempfile.mkdtemp(prefix='supp-'))
        try: write(tmp); names = make_zip(tmp, zp)
        finally: shutil.rmtree(tmp, ignore_errors=True)
        print(f'zip {zp.name}: {len(names)} files, sha256 {sha_bytes(zp.read_bytes())}', flush=True)
    print(f'anonymisation written: {len(files)} files packaged, {len(skipped)} left out', flush=True)


if __name__ == '__main__':
    main()
