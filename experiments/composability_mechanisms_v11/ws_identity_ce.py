"""v12 WS measurement 'end CE of the same kind of editor trained from the identity (if recorded)' (CPU, training histories only; PLAN v12
WS, measurements). For each WS objective and backbone, month: the training histories of the identity-initialised editors of the earlier
rounds with the same objective and weight (C1: ninth-round seeds 45-49 / fifth-round C1n; C1-U4: fifth-round C1U4n / C1U4v4; TFcyc /
TFinv: eleventh-round TFbeta at the v10 beta of the backbone; PC1: eleventh-round PC1 at beta = 1). End CE = mean of the last 50 logged
updates (ws ce_ends), start = first update. Output: results/ws_identity_ce.json."""
import glob
import json
import os
import re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
EXP = ROOT.parent
TF_BETA10 = {('bart', 'TFcyc'): 0.1, ('bart', 'TFinv'): 1.0, ('t5', 'TFcyc'): 1.0, ('t5', 'TFinv'): 10.0}


def src(bb, obj):
    if obj == 'WS-C1': return [f'composability_mechanisms_v8/results/train_new/n9_{bb}_C1_month_s*_u600.jsonl', f'composability_mechanisms_v4/results/train_new/{bb}_C1n_month_s*_u600.jsonl']
    if obj == 'WS-C1U4': return [f'composability_mechanisms_v4/results/train_new/{bb}_C1U4n_month_s*_u1200.jsonl', f'composability_mechanisms_v4/results/train_new/{bb}_C1U4v4_month_s*_u*.jsonl',
                                 f'composability_mechanisms_v3/results/train_new/{bb}_C1U4*month*.jsonl']
    if obj in ('WS-TFcyc', 'WS-TFinv'): b = TF_BETA10[bb, obj[3:]]; return [f'composability_mechanisms_v10/results/train_new/n11_{bb}_{obj[3:]}_month_s*_u600_b{b:g}.jsonl']
    if obj == 'WS-PC1': return [f'composability_mechanisms_v10/results/train_new/n11_{bb}_PC1_month_s*_u600_b1.jsonl']


def ends(f, k=50):
    ce = [json.loads(l).get('ce') for l in open(f) if l.strip()]; ce = [c for c in ce if c is not None]
    return dict(file=str(Path(f).relative_to(EXP)), first=ce[0], first_k=float(np.mean(ce[:k])), last_k=float(np.mean(ce[-k:])), updates_logged=len(ce))


def main():
    assert os.environ.get('SLURM_JOB_ID'), 'run via srun'
    out = {}
    for bb in ('bart', 't5'):
        for obj in ('WS-C1', 'WS-C1U4', 'WS-TFcyc', 'WS-TFinv', 'WS-PC1'):
            fs = []
            for pat in src(bb, obj):
                fs = sorted(glob.glob(str(EXP / pat)))
                if fs: break
            recs = [ends(f) for f in fs]
            out[f'{bb}/{obj}'] = dict(files=len(recs), last_k_median=float(np.median([r['last_k'] for r in recs])) if recs else None,
                                     first_median=float(np.median([r['first'] for r in recs])) if recs else None, records=recs, note=None if recs else 'no identity-trained history recorded')
            print(bb, obj, len(recs), out[f'{bb}/{obj}']['first_median'], out[f'{bb}/{obj}']['last_k_median'], flush=True)
    (ROOT / 'results/ws_identity_ce.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
