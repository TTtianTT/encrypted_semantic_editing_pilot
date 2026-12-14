"""Paper v5/v6 (CPU, read-only): the anonymous offline package that recomputes Figure 3 (paper/generated/fig3_offline/).

From the twentieth round's locked test (experiments/round31: data/conf31.jsonl, results/a31/<model>/*.json.gz, results/a31_verdicts.json)
and the post hoc example of paper/generated/r31_v4_checks.json it exports only what the recomputation needs:
  scenes.jsonl                  the 168 synthetic test scenes, with the fields the scorer uses (no prompts, no paths)
  outputs/<model>/<cond>.json.gz   per step: the target states and the decoded texts of COPY (with the EOS flag), table A and table B
  outputs/<model>/repeat_<cond>.json.gz   the repeat decodes (alone and batch) of the locked noise subset (21 scenes): target states,
                                COPY (text and EOS flag), table A and table B, as saved; each COPY record is compared with the main run
  expected.json                 the locked counts (G, L, W, net lap loss and its item interval; per repeat condition G, L, W, the
                                differing texts and the noise flag) and the example; post hoc counts from r31_v6_checks.json
  recompute.py, README.md, requirements.txt (copied from scripts/fig3_pkg/), SHA256SUMS
Dropped from the saved records: token ids, lengths, stop reasons, editor and file hashes, editor file names and prompt hashes. Every
packaged text is checked for the author strings (anon_words), absolute paths and user or host names; the gzip files carry no name or
time stamp, so the package is byte-identical across builds. Also writes paper/generated/fig3_offline.zip (fixed file dates)."""
import gzip
import hashlib
import io
import shutil
import zipfile

from common import *
from anon_words import has_author

R = REPO / 'experiments/round31'
OUT = PAPER / 'generated/fig3_offline'
SEEDS = dict(qwen3_32b=(87, 88, 89), gemma=(84, 85, 86))
KEEP = ('domain', 'world_id', 'scene_id', 'block', 'item', 'family', 'color', 'quantity', 'status', 'start_state', 'item_index')
FORBID = ('/' + REPO.parts[1] + '/', '/' + Path.home().parts[1] + '/', str(Path('/', 'home')) + '/', '/tmp/', 'slurm', '@')   # top directories: runtime values


def gz_read(p):
    with gzip.open(p, 'rt') as f: return json.load(f)


def gz_bytes(obj):
    b = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', fileobj=b, mtime=0) as f: f.write(json.dumps(obj, separators=(',', ':'), ensure_ascii=False).encode())
    return b.getvalue()


def clean_text(name, t):
    assert not has_author(t), f'author string in {name}'
    low = t.lower()
    for w in FORBID + (str(REPO).lower(),): assert w not in low, f'forbidden string in {name}'
    return t


def main():
    require_slurm()
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / 'outputs').mkdir(parents=True)
    files = {}
    scs = [json.loads(l) for l in open(R / 'data/conf31.jsonl') if l.strip()]
    files['scenes.jsonl'] = ''.join(json.dumps({k: s[k] for k in KEEP}, ensure_ascii=False) + '\n' for s in scs).encode()
    V = read('experiments/round31/results/a31_verdicts.json')['models']; exp = dict(models={})
    P6 = read('paper/generated/r31_v6_checks.json')['models']; n_main = n_rep_lk = n_rep_copy = 0; copy_check = dict(text_differ=0, eos_differ=0, states_differ=0)
    for m, seeds in SEEDS.items():
        conds = ['clean', 'SRRR6'] + [f'C3U4_s{s}' for s in seeds]
        for c in conds:
            x = gz_read(R / f'results/a31/{m}/{c}.json.gz')
            steps = [dict(states=st['states'], COPY=[[r['text'], bool(r['ended'])] for r in st['recs']['COPY']],
                          LKA=[r['text'] for r in st['recs']['LKA']], LKB=[r['text'] for r in st['recs']['LKB']]) for st in x['steps']]
            n_main += sum(3 * len(s['states']) for s in steps)
            files[f'outputs/{m}/{c}.json'] = dict(model=m, layer=x['layer'], condition=c, scene_ids=x['scene_ids'], steps=steps)
            y = gz_read(R / f'results/a31/{m}/repeat_{c}.json.gz'); rsteps = []
            for k, st in enumerate(y['steps']):
                rs = dict(states=st['states'])
                for h in ('alone', 'batch'):
                    rs[h] = dict(COPY=[[r['text'], bool(r['ended'])] for r in st[h]['COPY']], LKA=[r['text'] for r in st[h]['LKA']], LKB=[r['text'] for r in st[h]['LKB']])
                    for (t, e), i in zip(rs[h]['COPY'], y['idx']):         # every exported repeat COPY record against the main run
                        copy_check['text_differ'] += t != steps[k]['COPY'][i][0]; copy_check['eos_differ'] += e != steps[k]['COPY'][i][1]
                    for r, (t, e) in zip(st[h]['COPY'], rs[h]['COPY']): assert r['text'] == t and bool(r['ended']) == e   # copy is faithful
                    n_rep_lk += 2 * len(y['idx']); n_rep_copy += len(y['idx'])
                copy_check['states_differ'] += sum(st['states'][j] != steps[k]['states'][i] for j, i in enumerate(y['idx']))
                rsteps.append(rs)
            files[f'outputs/{m}/repeat_{c}.json'] = dict(model=m, condition=c, idx=y['idx'], steps=rsteps)
        v = V[m]; p = P6[m]['repeat']
        exp['models'][m] = dict(G=v['G'], editors={e: dict(L=v['editors'][e]['L'], W=v['editors'][e]['W']) for e in conds[1:]},
                                net_lap_loss=v['D']['value'], ci95_item=v['D']['ci95_item'],
                                repeat_lookup_differ=[v['repeat']['material']['lookup_differ'], v['repeat']['material']['lookup_total']],
                                repeat=dict(subset_cells=v['repeat']['subset_cells'], LW_changed=v['repeat']['material']['LW_changed'],
                                            material=v['repeat']['material']['material'], verdict=v['verdict'],
                                            lookup_differ_alone=p['lookup_differ']['alone'], lookup_differ_batch=p['lookup_differ']['batch'],
                                            copy_differ=dict(alone=p['text_differ']['alone']['COPY'], batch=p['text_differ']['batch']['COPY']),
                                            copy_eos_differ=p['copy_eos_differ']),
                                loss_anatomy_posthoc=P6[m]['loss_anatomy']['all_seeds'])
    assert (n_main, n_rep_lk, n_rep_copy) == (70560, 11760, 5880), (n_main, n_rep_lk, n_rep_copy)
    exp['records'] = dict(main=n_main, repeat_lookup=n_rep_lk, repeat_copy=n_rep_copy)
    print('fig3_offline: records main', n_main, 'repeat lookup', n_rep_lk, 'repeat COPY', n_rep_copy, 'repeat COPY vs main', copy_check, flush=True)
    ex = read('paper/generated/r31_v4_checks.json')['example']
    keys = ('step', 'lap', 'target', 'COPY_right', 'LKA', 'LKA_day', 'LKA_right_code', 'LKB', 'LKB_day', 'LKB_right_code', 'clean_LKA', 'clean_LKB', 'SRRR6_LKA', 'SRRR6_LKB')
    blk = next(s['block'] for s in scs if s['scene_id'] == ex['scene'])
    exp['example'] = dict(model=ex['model'], block=blk, editor=ex['editor'], step_list=[s['step'] for s in ex['steps']], source=ex['source'],
                          steps=[{k: s[k] for k in keys} for s in ex['steps']])
    exp['note'] = ('Locked counts of the twentieth round (Qwen3 32B layer 28, Gemma 2 2B layer 5); the example of panel (a) was chosen after '
                   'the data were seen and is an illustration. net_lap_loss is the paper\'s Delta_lap as a fraction (result key D).')
    files['expected.json'] = (json.dumps(exp, indent=1) + '\n').encode()
    for f in ('recompute.py', 'README.md'): files[f] = (PAPER / 'scripts/fig3_pkg' / f).read_bytes()
    files['requirements.txt'] = b'numpy>=1.22\nmatplotlib>=3.5  # optional: only for fig3.pdf\n'
    blobs = {}
    for f, v in files.items():
        if isinstance(v, dict):
            clean_text(f, json.dumps(v, ensure_ascii=False)); blobs[f + '.gz'] = gz_bytes(v)
        else:
            clean_text(f, v.decode()); blobs[f] = v
    for f, b in blobs.items(): p = OUT / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
    sums = ''.join(f'{hashlib.sha256(b).hexdigest()}  {f}\n' for f, b in sorted(blobs.items())); (OUT / 'SHA256SUMS').write_text(sums)
    blobs['SHA256SUMS'] = sums.encode()
    with zipfile.ZipFile(PAPER / 'generated/fig3_offline.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(blobs): zi = zipfile.ZipInfo(f'fig3_offline/{f}', date_time=(2026, 1, 1, 0, 0, 0)); zi.external_attr = 0o644 << 16; z.writestr(zi, blobs[f], zipfile.ZIP_DEFLATED)
    print('fig3_offline:', len(blobs), 'files,', sum(map(len, blobs.values())), 'bytes; zip', (PAPER / 'generated/fig3_offline.zip').stat().st_size, 'bytes', flush=True)


if __name__ == '__main__':
    main()
