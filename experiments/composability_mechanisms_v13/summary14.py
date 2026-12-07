"""v14 pre-lock summary (CPU; PLAN v14 section 3 step 2). Reads results/train14/*.json and the per-update histories results/train_new/*.jsonl
(no editor is loaded). Per editor: admission and dev step-1 rates, distance from the start, training terms recomputed by update step
(first; mean over the first and the last 50 updates; WL2's CE monitor has 2 logged values per window), the term means over consecutive
windows of 100 updates (loss curve summary) and the relative change of the last window against the one before (convergence indicator),
the mean S drawn and the training seconds. Output: results/prelock14_summary.json."""
import json
import os
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


def ends(hist, key, k=50):
    v = [(h['step'], h[key]) for h in hist if key in h]
    if not v: return None
    T = hist[-1]['step']; a = [x for s, x in v if s <= k]; b = [x for s, x in v if s > T - k]
    return dict(first=v[0][1], first_k=float(np.mean(a)), last_k=float(np.mean(b)), logged_first=len(a), logged_last=len(b))


def windows(hist, key, w=100):
    T = hist[-1]['step']; out = []
    for lo in range(0, T, w):
        x = [h[key] for h in hist if key in h and lo < h['step'] <= lo + w]
        out.append(float(np.mean(x)) if x else None)
    return out


def main():
    assert os.environ.get('SLURM_JOB_ID'), 'run via srun'
    out = {}
    for f in sorted((ROOT / 'results/train14').glob('*.json')):
        r = json.loads(f.read_text()); hist = [json.loads(l) for l in open(ROOT / f"results/train_new/{Path(r['path']).stem}.jsonl")]
        terms = {k: ends(hist, k) for k in ('ce', 'l2')}; win = {k: windows(hist, k) for k in ('ce', 'l2')}
        last_change = {k: (w[-1] - w[-2]) / w[-2] if len(w) > 1 and w[-1] is not None and w[-2] else None for k, w in win.items()}
        out[f.stem] = dict(name=r['name'], unit=r['unit'], backbone=r['backbone'], domain=r['domain'], seed=r['seed'], updates=r['updates'],
                           admitted=r['admitted'], dev_plus=r['dev_step1']['plus']['rate'], dev_minus=r['dev_step1']['minus']['rate'],
                           dev_n=r['dev_step1']['plus'].get('n'), dist_from_init=r['dist_from_init'], terms=terms, windows_100=win,
                           last_window_rel_change=last_change, S_drawn_mean=r['S_drawn_mean'], train_seconds=r['train_seconds'])
        print(f.stem, 'adm', r['admitted'], 'dev', round(out[f.stem]['dev_plus'], 4), round(out[f.stem]['dev_minus'], 4),
              'ce', terms['ce'] and [round(terms['ce'][x], 4) for x in ('first', 'first_k', 'last_k')],
              'l2', terms['l2'] and [round(terms['l2'][x], 4) for x in ('first', 'first_k', 'last_k')],
              'chg', {k: v and round(v, 3) for k, v in last_change.items()}, 'sec', round(r['train_seconds']), flush=True)
    (ROOT / 'results/prelock14_summary.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
