"""v12 lock (CPU; PLAN v12 section 3 item 3 and section 5). Run only with the lead's confirmation recorded (data/lead_confirmation.json).
Writes protocol.json:
- every prediction, threshold, decision rule and the lead's expectation: PLAN v12 section 2 (WS, MP, DXP, CONS2) and section 5 verbatim,
  plus a machine-readable summary (THRESHOLDS) that the run and analysis code implement;
- the seed registry (seed_registry.json), the WS admissions (ws_train_<bb>.json), the pre-lock latent pre-check and the MP population
  (sha256 of results/mp_population.json and results/mp_inventory.json);
- sha256 of the data (local/*.pt of this round: WS editors and the RRR-16 refits) and of every source file.
Asserts (PLAN v12 section 3 item 3):
- no decoded output on any confirmation set before the lock (no chain shard, no G12-0 / WS / MP decode / CONS2 / DXP run output);
- no MP latent minus prediction computed (no mp_screen.json, no mp_gemma_screen.json; mp_screen_check.json holds no prediction);
- no DXP D_probe / D_equal / D_re computed on a confirmation set (no dxp_<bb>.json; the rule-10 smoke file dxp_smoke_bart.json is dev,
  8 worlds, one cell, and is recorded as the known exception);
- the WS seeds 56-58 do not clash with the historical seeds."""
import re
import time
from symutil import *

SECTIONS = {'WS': '### WS', 'MP': '### MP', 'DXP': '### DXP', 'CONS2': '### CONS2', 'rules': '## 1.', 'lock_and_jobs': '## 3.', 'prelock_revision': '## 5.'}
THRESHOLDS = {
    'G12_0': 'RRR-16 (refit) one-way plus and minus R_2N >= 0.95 on confirm5, both backbones; otherwise stop',
    'WS_admission': 'dev step 1, plus and minus success >= 0.90 (all five objectives, section 5 item 2)',
    'WS': 'per (objective, backbone), admitted seeds, >= 2 needed: H-ws-stay >= 2 seeds with plus, minus, alt R_2N >= 0.90; H-ws-leave >= 2 seeds with plus R_2N <= 0.20; else mixed; '
          'objective summary: both stay = stays, both leave = leaves, else inconsistent. Expectation: TFcyc, TFinv H-ws-stay; C1, C1U4, PC1 none',
    'MP': 'locked population results/mp_population.json; non-composing = decoded minus R_2N < 0.90; H-screen-catch: >= 80% of non-composing predicted < 0.90 and >= 80% of '
          'composing predicted >= 0.90; H-screen-miss: >= 50% of non-composing predicted >= 0.90; else mixed; < 4 non-composing: not evaluable. Expectation: H-screen-miss',
    'DXP': 'D_x per seed = mean of one-way plus and minus; per cell = mean over seeds; flagged if >= 0.5; 18 locked cells: H-dxp-flag >= 16, H-dxp-miss <= 9, else mixed; '
           'D_re cell not evaluable if > 10% of records excluded. Expectations: probe, equal H-dxp-miss; re H-dxp-flag',
    'CONS2': 'confirm11, 48 alternating steps (24 per attribute), directions pp / mm / pm; decoding H-cons2-state R_48 >= 0.90, H-cons2-fail R_48 <= 0.20; reading H-read-ok both heads '
             '>= 0.90 at step 48, else H-read-drift; trained families need >= 2 seeds. Runs only if the cumulative GPU time after WS, MP and DXP is <= 10 h',
    'budget': 'GPU 15 h; report at 12 h',
    'rule_9_11': 'every proportion with n; 0 or 1: Clopper-Pearson with n = distinct worlds; otherwise world-cluster bootstrap (2000, seed 3101)',
}
SOURCES = ['symutil.py', 'sym5_semantics.py', 'sym5_evaluator.py', 'lib11.py', 'lib12.py', 'ws_prelock.py', 'ws_precheck.py', 'ws_identity_ce.py', 'seed_registry.py',
           'mp_inventory.py', 'mp_population.py', 'mp_screen.py', 'mp_gemma.py', 'mp_wm.py', 'ws_chains.py', 'dxp.py', 'cons2.py', 'analyze12.py', 'lock12.py',
           'job_gpu.slurm', 'job_cpu.slurm', 'gpu_guard.sh', 'PLAN.md', 'DEVIATIONS.md']
FORBIDDEN = ['g12_0_*.json', 'ws_bart.json', 'ws_t5.json', 'mp_screen.json', 'mp_gemma_screen.json', 'mp_gemma_decode.json', 'mp_wm_*.json', 'dxp_bart.json', 'dxp_t5.json',
             'cons2_*.json', 'predictions.json']


def section(text, head):
    i = text.index('\n' + head) + 1; m = re.search(r'\n(### |## |---)', text[i + len(head):]); return text[i:i + len(head) + (m.start() if m else len(text))]


def main():
    require_slurm(); t0 = time.time(); lc = ROOT / 'data/lead_confirmation.json'
    assert lc.exists() and read(lc).get('confirmed') is True, 'the lead has not confirmed (data/lead_confirmation.json)'
    assert not (ROOT / 'protocol.json').exists(), 'already locked'
    for d in ('results/shards', 'results/cons2_shards'): sh = ROOT / d; assert not sh.exists() or not any(sh.iterdir()), f'confirmation decoded output exists before the lock: {d}'
    for pat in FORBIDDEN: assert not list((ROOT / 'results').glob(pat)), f'run output exists before the lock: {pat}'
    chk = read(ROOT / 'results/mp_screen_check.json'); assert not any('R2N_minus_predicted' in c for c in chk['cells'].values()), 'mp_screen_check holds a prediction'
    smoke = read(ROOT / 'results/dxp_smoke_bart.json'); assert smoke['split'].startswith('dev') and len(smoke['cells']) == 1
    reg = read(ROOT / 'seed_registry.json'); assert not reg['clash'] and set(reg['ws_seeds']) == {56, 57, 58} and not set(reg['ws_seeds']) & set(reg['historical_training_seeds'])
    plan = (ROOT / 'PLAN.md').read_text(); verbatim = {k: section(plan, h) for k, h in SECTIONS.items()}
    tr = {bb: read(ROOT / f'results/ws_train_{bb}.json') for bb in ('bart', 't5')}
    adm = {bb: {k: dict(admitted_step1=v['admitted_step1'], dev_step1={p: v['dev_step1'][p]['rate'] for p in ('plus', 'minus')}) for k, v in t.items() if '/' in k} for bb, t in tr.items()}
    for bb, a in adm.items(): assert all(v['admitted_step1'] == all(r >= .90 for r in v['dev_step1'].values()) for v in a.values()), bb
    pop = read(ROOT / 'results/mp_population.json')
    data = {str(f.relative_to(REPO)): sha(f) for f in sorted((ROOT / 'local').glob('*.pt'))}
    p = dict(experiment='composability_mechanisms_v11 (v12)', plan_sha256=sha(ROOT / 'PLAN.md'), deviations_sha256=sha(ROOT / 'DEVIATIONS.md'),
             predictions_verbatim=verbatim, thresholds=THRESHOLDS, lead_confirmation=read(lc), seed_registry=dict(ws=reg['ws_seeds'], historical=reg['historical_training_seeds'], clash=reg['clash']),
             ws_admission=adm, ws_train_sha256={bb: sha(ROOT / f'results/ws_train_{bb}.json') for bb in tr},
             prelock={f.name: sha(f) for f in sorted((ROOT / 'results').glob('ws_precheck_*.json'))} | {'ws_identity_ce.json': sha(ROOT / 'results/ws_identity_ce.json'),
                                                                                                        'PRELOCK_REPORT.md': sha(ROOT / 'PRELOCK_REPORT.md')},
             mp_population=dict(sha256=sha(ROOT / 'results/mp_population.json'), n_locked=pop['n_locked'], n_locked_noncomposing=pop['n_locked_noncomposing'],
                                n_descriptive=pop['n_descriptive'], cells=[c['editor_id'] for c in pop['locked_population']]),
             mp_inventory_sha256=sha(ROOT / 'results/mp_inventory.json'), mp_screen_check_sha256=sha(ROOT / 'results/mp_screen_check.json'),
             known_exceptions=dict(dxp_smoke='results/dxp_smoke_bart.json: rule-10 smoke (dev, 8 worlds, BART weekday PC1 beta 1 seed 53); not a confirmation value',
                                   v8_prediction_seen='DEVIATIONS 4: the v8 9B month C3U4 s50 minus prediction was seen; the cell is excluded from the MP population'),
             sources={f: sha(ROOT / f) for f in SOURCES}, data=data, locked=True, locked_at=time.strftime('%Y-%m-%dT%H:%M:%S'))
    dump('protocol.json', p); print('locked; protocol sha256', sha(ROOT / 'protocol.json'), round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
