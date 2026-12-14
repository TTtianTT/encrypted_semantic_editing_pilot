"""Round 21 B68 / round 22 B72 (CPU): submission checks on a fresh tectonic build of the paper and on the anonymous supplement.
Run: SCRIPT=scripts/submission_check.py sbatch --parsable --export=ALL paper/job_cpu.slurm   (defq; no GPU). Output: generated/submission_check.md.
(1) Page limit: the page holding '(limits: Section 7).' must be <= 8; the lines left on page 8 below that sentence (to the lowest body line
    of the page, in baselines of its column). Round 23: the sentence may break with a hyphen, and margin line numbers are ignored.
    Round 26 B88: located by the line that holds '(limits:', whatever glyph runs '7).' is split into; also the page and column where the
    paragraph 'What this means for latent pipelines.' starts.
(2) Anonymity: the author strings of anon_words.py, case-insensitive, in the PDF text (and its metadata) and in main.tex and every file it
    \\input's (recursively). Hits are reported as file, line and word only; no text is changed. B72: the words are stored only as SHA-256
    hashes (anon_words.py, n-gram matching), so no file of the package holds them in a reversible form; distinctive words match as
    substrings, the short ones as whole words only.
(3) Fonts: every font resource of every page (and of its form XObjects), via pypdf; embedded = a FontFile/FontFile2/FontFile3 in its
    descriptor (for Type0 fonts, in the descendant font's descriptor); Type3 fonts carry their glyphs as content streams and count as
    embedded. Also the file size.
(4) Impact Statement and AI Disclosure Statement: present (as headings), their pages, and whether they come before or after the References.
(5) Supplement (paper v7.1): the final anonymous ZIP ($SUPP_ZIP, written by supplement_anon.py --zip outside the repository) as uploaded,
    checked by supplement_check.py (structure, checksums, the 47 protocol and lock files, git commit identifiers, identity strings, Figure 3
    from the ZIP); its result for the same ZIP SHA-256 (generated/supplement_check.json) is reused. (6) generated/fig3_offline.zip is
    unpacked into a fresh directory outside git and run there, plus two tamper tests; the ZIP's fig3_offline/ must be byte-identical.
    (7) Paper v7.2.1: table captions numbered 1..n without gaps or repeats, continued headers inside their table, every table label on its
    caption page, every label destination on the page LaTeX recorded, no link to an undefined destination; a FAIL also ends the run with
    a non-zero exit. The temporary build directories are removed at the end."""
import codecs
import gzip
import hashlib
import re
import shutil
import subprocess
import tempfile
import zipfile
from common import *
from anon_words import find

MAIN = Path(subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()).parent
ROOTS = sorted({'/' + MAIN.parts[1] + '/', '/' + Path.home().parts[1] + '/'})   # paper v5: top directories of repository and home (runtime values)
TECTONIC = MAIN.parents[1] / 'envs' / 'tectonic' / 'bin' / 'tectonic'


def scan_text(name, text, variants='plain'):
    return [dict(file=name, line=i, word=w) for i, w in find(text, variants)]


def input_files(f, seen):
    """main.tex and every file it \\input's (recursively), relative to paper/."""
    if f in seen or not (PAPER / f).exists(): return
    seen.append(f)
    for m in re.finditer(r'\\input\{([^}]+)\}', (PAPER / f).read_text()):
        g = m.group(1); g = g if g.endswith('.tex') else g + '.tex'; input_files(g, seen)


def build(tmp):
    b = tmp / 'build'; shutil.copytree(PAPER, b, ignore=shutil.ignore_patterns('logs', 'local_review', 'main.pdf', '*.aux', '*.log', '*.bbl', '*.blg', '*.out'))
    r = subprocess.run([str(TECTONIC), '--keep-logs', '--keep-intermediates', 'main.tex'], cwd=b, capture_output=True, text=True)   # v7.2.1: main.aux for (7)
    undef = sorted({l.strip() for l in (b / 'main.log').read_text(errors='replace').split('\n') if re.search(r'undefined', l, re.I)}) if (b / 'main.log').exists() else ['main.log missing']
    return b / 'main.pdf', r.returncode, undef


def page_items(page):
    H = float(page.mediabox.height); items = []
    def v(text, cm, tm, fd, fs):
        if text.strip():
            x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]; y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]; items.append((x, H - y, text.strip(), fs))
    page.extract_text(visitor_text=v)
    return items, H, float(page.mediabox.width)


def squash(s): return re.sub(r'\s+', '', s)


def col_lines(items, W):
    """Round 26 B88: the body text of a page as lines: {(column, baseline): text in reading order}; a line is every glyph run with the same
    baseline (to 0.5 pt) in the same column, so a phrase split into several runs ('7', ').') is still one line."""
    out = {}
    for x, y, t, fs in sorted(items, key=lambda i: (round(i[1] * 2) / 2, i[0])):     # baselines of one line differ by ~0.01 pt
        key = ('right' if x >= W / 2 else 'left', round(y * 2) / 2); out[key] = (out.get(key, '') + ' ' + t).strip()
    return out


def check_pages(R):
    out = dict(pages=len(R.pages)); texts = [p.extract_text() or '' for p in R.pages]
    hit = [i for i, t in enumerate(texts) if "(limits:Section7)." in squash(re.sub(r"-\n", "", t))]      # round 23: the sentence may break with a hyphen
    out['limits_page'] = hit[0] + 1 if hit else None; out['limits_ok'] = bool(hit) and hit[0] + 1 <= 8
    for p in range(min(9, len(R.pages))):                 # round 26 B88: where the paragraph 'What this means for latent pipelines.' starts
        items, H, W = page_items(R.pages[p]); L = col_lines(items, W)
        at = [k for k, t in L.items() if 'Whatthismeansforlatentpipelines' in squash(t)]
        if at: out['latent_para'] = dict(page=p + 1, column=at[0][0], y=at[0][1]); break
    if len(R.pages) >= 8:
        items, H, W = page_items(R.pages[7])
        lineno = lambda i: i[2].isdigit() and (i[0] < 50 or W / 2 - 18 < i[0] < W / 2 - 3)        # round 23: margin line numbers (review mode)
        items = [i for i in items if not lineno(i) and i[3] > 6.5 and 30 < i[1] < H - 40]
        L = col_lines(items, W)
        start = [k for k, t in L.items() if '(limits:' in t]
        if start:
            # round 26 B88: located by the line that holds '(limits:'; the sentence ends on the first line from there (same column) whose
            # squashed text, joined to the lines before it, contains 'Section7).' - independent of how the glyphs of '7).' are split
            colname = start[-1][0]; ys = sorted(y for c, y in L if c == colname); i0 = ys.index(start[-1][1]); acc = ''; end = None
            for y in ys[i0:]:
                acc = (acc[:-1] if acc.endswith('-') else acc) + squash(L[colname, y])       # a word hyphenated across lines
                if 'Section7).' in acc[acc.find('(limits:'):]: end = y; break
            gaps = sorted(b - a for a, b in zip(ys, ys[1:]) if b - a > 3); skip = gaps[len(gaps) // 2]
            bottom = max(y for _, y in L)
            if end is not None:
                out.update(p8_column=colname, p8_y=end, p8_skip=round(skip, 2), p8_space_pt=round(bottom - end, 1), p8_lines=round((bottom - end) / skip, 1))
    return out, texts


CAPTION = re.compile(r'(?m)^\s*(?:\d+\s+)?Table (\d+)\. ')          # a caption line ('Table 14. Every ...'; review mode may prefix a line number)
CONTINUED = re.compile(r'Table (\d+), continued')
NEWLABEL = re.compile(r'\\newlabel\{([^}]*)\}\{\{(.*?)\}\{(\d+)\}\{.*\}\{([A-Za-z]+\.[0-9A-Za-z.]+)\}\{')


def table_numbers(R, texts, aux):
    """Paper v7.2.1: table numbering and links. (a) Captions: the lines of the PDF text that start 'Table <n>. ' (a continued panel prints
    'Table <n>, continued' and does not match); they must read 1, 2, ..., n_max, each once, on non-decreasing pages. (b) Every 'Table <n>, continued'
    lies between the caption of table n and that of table n + 1. (c) Every tab: label of main.aux names a caption that is on the page LaTeX
    recorded. (d) Every \\newlabel's PDF destination is on the page LaTeX recorded, and every internal link names a defined destination."""
    caps = [(int(m.group(1)), i + 1) for i, t in enumerate(texts) for m in CAPTION.finditer(t)]
    nums = [n for n, _ in caps]; nmax = max(nums, default=0); cap_page = {n: p for n, p in caps}
    out = dict(captions=len(caps), n_max=nmax, missing=sorted(set(range(1, nmax + 1)) - set(nums)),
               duplicated=sorted({n for n in nums if nums.count(n) > 1}),
               in_order=all(p <= q for (_, p), (_, q) in zip(sorted(caps), sorted(caps)[1:])))   # by page: captions on one page may be extracted in any order
    cont = [(int(m.group(1)), i + 1) for i, t in enumerate(texts) for m in CONTINUED.finditer(t)]
    out['continued'] = len(cont)
    out['continued_misplaced'] = [(n, p) for n, p in cont if n not in cap_page or p < cap_page[n] or (n + 1 in cap_page and p > cap_page[n + 1])]
    nd = R.named_destinations; labs = [m.groups() for m in map(NEWLABEL.match, aux.splitlines()) if m]
    out['labels'] = len(labs); out['tab_labels'] = 0; out['tab_wrong'] = []; out['dest_wrong'] = []; out['dest_missing'] = []
    for name, num, page, anc in labs:
        page = int(page)
        if name.startswith('tab:'):
            out['tab_labels'] += 1
            if not num.isdigit() or cap_page.get(int(num)) != page: out['tab_wrong'].append((name, num, page, cap_page.get(int(num)) if num.isdigit() else None))
        if anc not in nd: out['dest_missing'].append(name); continue
        d = R.get_destination_page_number(nd[anc]) + 1
        if d != page: out['dest_wrong'].append((name, num, page, d))
    links = undefined = 0
    for p in R.pages:
        for a in p.get('/Annots') or []:
            a = a.get_object()
            if a.get('/Subtype') != '/Link': continue
            d = a.get('/Dest') if a.get('/Dest') is not None else (a['/A'].get('/D') if a.get('/A') is not None else None)
            if d is None: continue
            links += 1; undefined += str(d) not in nd and not str(d).startswith('[')
    out['links'] = links; out['links_undefined'] = undefined
    out['ok'] = bool(caps) and out['tab_labels'] > 0 and not (out['missing'] or out['duplicated'] or out['continued_misplaced'] or out['tab_wrong'] or out['dest_wrong']
                                    or out['dest_missing'] or undefined) and out['in_order']
    return out


def table_report(t):
    return ['', '## (7) Table numbering and links (paper v7.2.1)', '',
            f'- Captions in the PDF text: {t["captions"]}, numbered 1 to {t["n_max"]}; missing numbers: {t["missing"] or "none"}; '
            f'duplicated: {t["duplicated"] or "none"}; in page order: {"yes" if t["in_order"] else "NO"}.',
            f'- "Table n, continued" headers: {t["continued"]}; outside their table: {t["continued_misplaced"] or "none"}.',
            f'- Table labels (tab:) of main.aux: {t["tab_labels"]}; not on their caption page: {t["tab_wrong"] or "none"}.',
            f'- All {t["labels"]} labels: PDF destination on another page than LaTeX recorded: {t["dest_wrong"] or "none"}; anchor missing: '
            f'{t["dest_missing"] or "none"}. Internal links: {t["links"]}; to undefined destinations: {t["links_undefined"]}.',
            f'- Overall: {"PASS" if t["ok"] else "FAIL"}.']


def heading_pos(texts, title):
    """(page, offset) of the first line that is exactly the heading (pypdf text, whitespace squashed)."""
    for p, t in enumerate(texts):
        off = 0
        for l in t.split('\n'):
            if squash(l).lower() == squash(title).lower(): return p + 1, off
            off += len(l) + 1
    return None


def fonts(R):
    seen = {}
    def walk(res):
        if res is None: return
        res = res.get_object(); fd = res.get('/Font')
        for _, ref in (fd.get_object().items() if fd is not None else []):
            f = ref.get_object(); name = str(f.get('/BaseFont', f.get('/Name', '?'))); sub = str(f.get('/Subtype'))
            if sub == '/Type3': emb = True
            else:
                d = f['/DescendantFonts'][0].get_object() if sub == '/Type0' else f; desc = d.get('/FontDescriptor')
                emb = desc is not None and any(k in desc.get_object() for k in ('/FontFile', '/FontFile2', '/FontFile3'))
            seen[(name, sub)] = seen.get((name, sub), True) and emb
        xo = res.get('/XObject')
        for _, ref in (xo.get_object().items() if xo is not None else []):
            x = ref.get_object()
            if x.get('/Subtype') == '/Form': walk(x.get('/Resources'))
    for p in R.pages: walk(p.get('/Resources'))
    return seen


def supplement(tmp):
    """Paper v7.1: the final anonymous ZIP (path in $SUPP_ZIP, written by supplement_anon.py --zip) is checked as uploaded, by the
    independent supplement_check.py (structure, checksums, the 47 protocol and lock files, commit identifiers, identity, Figure 3 from the
    ZIP with its tamper tests); its fig3_offline/ is also compared with generated/fig3_offline.zip, which is run again below."""
    import supplement_check as sc
    zp = Path(os.environ['SUPP_ZIP']); prev = PAPER / 'generated/supplement_check.json'
    pj = json.loads(prev.read_text()) if prev.exists() else {}
    # the result of supplement_check.py on this very ZIP (same SHA-256) is reused; otherwise the checks run again here
    res = pj['result'] if pj.get('zip_sha256') == hashlib.sha256(zp.read_bytes()).hexdigest() else sc.check(zp, sc.Repo(REPO))
    with zipfile.ZipFile(zp) as z: files, _ = sc.members(z)
    d = tmp / 'supplement_fig3'
    for n, b in files.items():
        if '/fig3_offline/' in n: p = d / n.split('/fig3_offline/', 1)[1]; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
    fig3 = fig3_offline(d)
    hits = [dict(file=h['file'], line='', word=h['kind']) for h in res['identity']['hits']]
    paths = [h['file'] for h in res['identity']['hits'] if 'directory' in h['kind'] or 'path' in h['kind']]
    return dict(files=len(files), bytes=sum(len(b) for b in files.values()), zip_bytes=zp.stat().st_size, zip_sha=hashlib.sha256(zp.read_bytes()).hexdigest(),
                zip_name=zp.name, abs_paths=paths, fig3=fig3, check=res), hits


def fig3_offline(sup_dir):
    zp = PAPER / 'generated/fig3_offline.zip'; base = Path(tempfile.mkdtemp(prefix='fig3-'))
    with zipfile.ZipFile(zp) as z: z.extractall(base); names = [n for n in z.namelist() if not n.endswith('/')]
    run = base / 'fig3_offline'
    in_git = subprocess.run(['git', 'rev-parse', '--is-inside-work-tree'], cwd=run, capture_output=True, text=True).returncode == 0
    same = all((sup_dir / n.split('/', 1)[1]).read_bytes() == (base / n).read_bytes() for n in names) and \
        len(names) == sum(1 for p in sup_dir.rglob('*') if p.is_file())
    rr = subprocess.run([sys.executable, '-I', 'recompute.py'], cwd=run, capture_output=True, text=True)

    def tampered(tag, edit):
        t = base / f'tamper_{tag}'; shutil.copytree(run, t, ignore=shutil.ignore_patterns('results.json', 'fig3.pdf')); f = edit(t)
        lines = [l if not l.endswith('  ' + f) else f'{hashlib.sha256((t / f).read_bytes()).hexdigest()}  {f}' for l in (t / 'SHA256SUMS').read_text().splitlines()]
        (t / 'SHA256SUMS').write_text('\n'.join(lines) + '\n')       # checksums updated, so only the recomputation can catch it
        r = subprocess.run([sys.executable, '-I', 'recompute.py', '--out', str(t)], cwd=t, capture_output=True, text=True)
        return dict(rc=r.returncode, first=[l for l in r.stdout.splitlines() if l.startswith('   ')][:2])

    def exp_g(t):
        e = json.loads((t / 'expected.json').read_text()); e['models']['qwen3_32b']['G'] += 1; (t / 'expected.json').write_text(json.dumps(e, indent=1) + '\n'); return 'expected.json'

    def rep_text(t):
        f = 'outputs/gemma/repeat_C3U4_s85.json.gz'
        with gzip.open(t / f, 'rt') as h: x = json.load(h)
        r = x['steps'][9]['alone']['COPY'][0]; r[1] = not r[1]           # every saved repeat EOS flag equals the main run's, so this must show
        (t / f).write_bytes(gzip.compress(json.dumps(x).encode(), mtime=0)); return f
    tests = dict(expected_G=tampered('exp', exp_g), repeat_text=tampered('rep', rep_text))
    return dict(rc=rr.returncode, out=rr.stdout.strip().splitlines(), err=rr.stderr.strip().splitlines()[-5:], pdf=(run / 'fig3.pdf').exists(),
                files=len(names), bytes=sum((base / n).stat().st_size for n in names), zip_bytes=zp.stat().st_size, in_git=in_git,
                supplement_identical=same, tamper=tests)


def main():
    require_slurm()
    import pypdf
    tmp = Path(tempfile.mkdtemp(prefix='subcheck-'))
    try:
        pdf, rc, undef = build(tmp); R = pypdf.PdfReader(str(pdf)); size = pdf.stat().st_size
        pg, texts = check_pages(R)
        T = table_numbers(R, texts, (pdf.parent / 'main.aux').read_text(errors='replace') if (pdf.parent / 'main.aux').exists() else '')
        tex = []; input_files('main.tex', tex)
        tex_hits = [h for f in tex for h in scan_text(f, (PAPER / f).read_text())]
        pdf_hits = [dict(file=f'main.pdf p.{i + 1}', line=h['line'], word=h['word']) for i, t in enumerate(texts) for h in scan_text('', t)]
        meta = {str(k): str(v) for k, v in (R.metadata or {}).items()}
        pdf_hits += [dict(file='main.pdf metadata', line=k, word=w) for k, v in meta.items() for _, w in find(v)]
        F = fonts(R)
        pos = {t: heading_pos(texts, t) for t in ('Impact Statement', 'AI Disclosure Statement', 'References')}
        sup, sup_hits = supplement(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    def rel(t):
        a, b = pos[t], pos['References']
        if a is None: return 'missing'
        if b is None: return 'References heading not found'
        return 'before the References' if a < b else 'after the References'
    L = ['# Submission check (generated by `paper/scripts/submission_check.py`; do not edit)', '',
         f'Fresh tectonic build of `paper/` in a temporary directory: exit {rc}, {pg["pages"]} pages, undefined references or citations: {len(undef)}.', '',
         '## (1) Page limit', '',
         f'- "(limits: Section 7)." is on page {pg["limits_page"]}: {"PASS" if pg["limits_ok"] else "FAIL"} (limit: page 8).']
    if 'p8_lines' in pg:
        L.append(f'- Page 8, {pg["p8_column"]} column: the sentence ends on the line at {pg["p8_y"]} pt from the page top; {pg["p8_space_pt"]} pt to the lowest body line of the page, '
                 f'i.e. {pg["p8_lines"]} lines at a baseline skip of {pg["p8_skip"]} pt.')
    lp = pg.get('latent_para')
    L.append(f'- "What this means for latent pipelines." starts on page {lp["page"]}, {lp["column"]} column, baseline {lp["y"]} pt from the page top.' if lp else '- "What this means for latent pipelines." not found on pages 1-9.')
    L += ['', '## (2) Anonymity (PDF text, PDF metadata, main.tex and its \\input files)', '',
          f'{len(tex)} tex files scanned; {len(R.pages)} PDF pages; metadata fields: {", ".join(sorted(meta)) or "none"}.', '',
          'Self-test of the hashed matcher on the absolute path of the local repository (a runtime value, held in no file): '
          f'{len(find(str(MAIN)))} hits in the path, {len(find(codecs.encode(str(MAIN), "rot13"), "all"))} in its rot13 encoding (both expected > 0 on the machine the package is built on; counts only).', '']
    hits = tex_hits + pdf_hits
    L += [f'{len(hits)} hits.' if hits else 'No hits.']
    if hits: L += ['', '| file | line | word |', '| --- | --- | --- |'] + [f'| `{h["file"]}` | {h["line"]} | `{h["word"]}` |' for h in hits]
    bad = sorted(k for k, e in F.items() if not e)
    L += ['', '## (3) Fonts and file size', '', f'PDF size: {size:,} bytes ({size / 2 ** 20:.2f} MiB). {len(F)} fonts; not embedded: {len(bad)}.', '',
          '| font | type | embedded |', '| --- | --- | --- |'] + [f'| `{n}` | {s.lstrip("/")} | {"yes" if e else "NO"} |' for (n, s), e in sorted(F.items())]
    L += ['', '## (4) Statements', '']
    for t in ('Impact Statement', 'AI Disclosure Statement'):
        L.append(f'- {t}: ' + (f'present, page {pos[t][0]}, {rel(t)}' if pos[t] else 'MISSING') + '.')
    L.append(f'- References heading: page {pos["References"][0] if pos["References"] else "not found"}.')
    ck = sup['check']
    L += ['', f'## (5) Anonymous supplement: the final ZIP `{sup["zip_name"]}` as uploaded (`supplement_check.py`)', '',
          f'- {sup["files"]} files, {sup["bytes"]:,} bytes unpacked ({sup["bytes"] / 2 ** 20:.2f} MiB); ZIP {sup["zip_bytes"]:,} bytes ({sup["zip_bytes"] / 2 ** 20:.2f} MiB), SHA-256 `{sup["zip_sha"]}`.',
          f'- Structure: {"PASS" if ck["structure"]["ok"] else "FAIL"}; checksums (SHA256SUMS, {ck["checksums"]["listed"]} files): {"PASS" if ck["checksums"]["ok"] else "FAIL"}.',
          f'- Protocol and lock files: {ck["protocols"]["present"]} of {ck["protocols"]["expected"]} present at `experiments/<directory>/`, {ck["protocols"]["listed"]} in PROTOCOLS.md, content and lock dates checked against the repository: {"PASS" if ck["protocols"]["ok"] else "FAIL"}.',
          f'- Git commit identifiers of the repository (full or abbreviated): {len(ck["commits"]["hits"])}: {"PASS" if ck["commits"]["ok"] else "FAIL"}.',
          f'- Figure 3 from the ZIP (fresh directory, `python -I recompute.py`, two tamper tests): {"PASS" if ck["fig3"]["ok"] else "FAIL"}.',
          f'- Anonymity check (2) and the identity terms on every file, name and nested content: ' + (f'{len(sup_hits)} hits.' if sup_hits else 'no hits.')]
    if sup_hits: L += ['', '| file | line | word |', '| --- | --- | --- |'] + [f'| `{h["file"]}` | {h["line"]} | `{h["word"]}` |' for h in sup_hits]
    L.append(f'- Absolute paths (the top directories of the repository and home on the build machine) in packaged files: ' + (', '.join(f'`{p}`' for p in sup['abs_paths']) if sup['abs_paths'] else 'none.'))
    f3 = sup['fig3']
    tt = f3['tamper']; ok = f3['rc'] == 0 and not f3['in_git'] and f3['supplement_identical'] and all(v['rc'] != 0 for v in tt.values())
    L += ['', '## (6) Offline recomputation of Figure 3 (`generated/fig3_offline.zip` unpacked into a fresh temporary directory, `python -I recompute.py`)', '',
          f'- {f3["files"]} files, {f3["bytes"]:,} bytes unpacked ({f3["zip_bytes"]:,} bytes zipped); run directory inside a git work tree: '
          f'{"yes" if f3["in_git"] else "no"}; the final supplement ZIP\'s `fig3_offline/` byte-identical to this package: {"yes" if f3["supplement_identical"] else "no"}.',
          f'- Exit code {f3["rc"]}; fig3.pdf written: {"yes" if f3["pdf"] else "no"}.',
          f'- Tamper tests (checksums updated, so only the recomputation can detect them): one expected count changed (G of Qwen3 + 1): exit code '
          f'{tt["expected_G"]["rc"]}; the EOS flag of one repeated COPY record of Gemma 2 flipped: exit code {tt["repeat_text"]["rc"]} (both must be non-zero).',
          f'- Overall: {"PASS" if ok else "FAIL"}.', '', '```'] + f3['out'] + f3['err'] + ['```', '', f'Final supplement ZIP, all checks of supplement_check.py: {"PASS" if ck["ok"] else "FAIL"} (regression tests: generated/supplement_check.md).']
    L += table_report(T)
    if undef: L += ['', '## Undefined references (main.log)', ''] + [f'- `{u}`' for u in undef]
    (PAPER / 'generated/submission_check.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L), flush=True)
    if not T['ok']: raise SystemExit('table numbering or table links: FAIL (generated/submission_check.md, section 7)')


if __name__ == '__main__':
    main()
