"""v13 lock (CPU; PLAN v13 section 3 items 3-4). DRAFT: run only after the lead's reply, with data/lead_confirmation.json recorded.
Writes protocol.json: PLAN v13 sections 1, 2 (WSC, WSP, WSD, WSS, LC, RC) and 3 verbatim, a machine-readable THRESHOLDS summary that the
run code implements, the seed registry, the WS admissions (results/ws13_train/*.json), the LC population (sha256 of lc_population.json),
the pre-lock checks and the sha256 of the data (local/*.pt) and of every source file.
Asserts (PLAN v13 section 3 item 3):
- no decoded output of a new editor on a confirmation set (no results/shards, no ws13_<bb>.json, no g13_0_*.json);
- no LC decode or latent readout past step 2N (no lc_<bb>.json, no results/shards/lc; the smoke file local/smoke/lc_smoke.json has
  <= 8 worlds and <= 2N steps);
- no WSS prediction (no results/wss.json; the smoke file local/smoke/wss_smoke.json is dev, one editor, <= 3 steps);
- the seeds 59-61 do not clash with the historical seeds 42-58;
- no WSC-ref or ALT value (no results/wscref.json, alt_<bb>.json or results/shards/alt; results/alt_inventory.json records coverage only).
PLAN v13 section 5 (pre-lock revisions, the lead, 2026-12-07): the descriptive units WSC-ref and ALT (object, measure, reuse rule;
DESCRIPTIVE below), the notes of section 5 item 4 (NOTES below), the budget of item 5 and the run order of item 8. No hypothesis,
threshold, decision rule or expectation is changed. The hashes cover PLAN.md (this directory's copy) and paper/PLAN_v13.md, which are
identical."""
import re
import time
from lib13 import *

SECTIONS = {'rules': '## 1.', 'WSC': '### WSC', 'WSP': '### WSP', 'WSD': '### WSD', 'WSS': '### WSS', 'LC': '### LC', 'RC': '### RC', 'lock_and_jobs': '## 3.', 'pre_lock_revisions': '## 5.'}
THRESHOLDS = {
    'G13_0': 'RRR-16 (refit) one-way plus and minus R_2N >= 0.95 on confirm5 month and confirm5 weekday, both backbones; otherwise stop',
    'WS_admission': 'dev step 1, plus and minus success >= 0.90',
    'WS': 'per (objective, domain, backbone), admitted seeds, >= 2 needed: H-ws-stay >= 2 seeds with plus, minus, alt R_2N >= 0.90; H-ws-leave >= 2 seeds with plus '
          'R_2N <= 0.20; else mixed. Expectations: WSC WS-C3U4 month stay; WSP WS-PCU4 month leave; WSD WS-C1 weekday leave, WS-C3U4 weekday stay',
    'WSS': 'admitted WSC/WSP/WSD editors, one-way plus and minus, confirm5; predicted R_2N = share of worlds whose locked vote readout equals gold at steps 1..2N; '
           'over pairs with decoded R_2N < 0.90: H-wss-catch >= 80% predicted < 0.90; H-wss-miss >= 50% predicted >= 0.90; else mixed; < 4 pairs: not evaluable. Expectation: none',
    'LC': 'population results/lc_population.json (include); one-way chains to 4N on the original confirmation set; R_4N all steps correct; H-2N-holds >= 90% of units R_4N >= 0.90; '
          'H-2N-fails < 70%; else mixed. Steps 1..2N re-decoded and checked per world against the stored records. Expectation: H-2N-holds',
    'RC': 'descriptive: confirm11 clean encodings of 84 states, re-encoding at steps 1/24/48 of CONS2 RRR-16, S-RRR, C3-U4 s53-55 (pp, mm, pm), per-step reader curves',
    'budget': 'PLAN v13 section 5 item 5: crossing 6 GPU h does not stop the run; stop and report at 7.5 GPU h if unfinished (cap 8 h)',
    'run_order': 'PLAN v13 section 5 item 8: G13-0 -> WS confirmation chains -> WSS -> WSC-ref -> LC -> RC -> ALT; if the budget is short, drop from the end and report',
    'rule_9_11': 'every proportion with n; 0 or 1: Clopper-Pearson with n = distinct worlds; otherwise world-cluster bootstrap (2000, seed 3101)',
}
DESCRIPTIVE = {
    'WSC-ref': dict(status='descriptive reference, not a locked test (PLAN v13 section 5 item 3)',
                    object='the C3-U4 editors trained from the identity used by Table 1 C3-U4 rows: fifth round (composability_mechanisms_v4) BART-base C3U4v4 '
                           'seeds 42-44 and T5Gemma 2B-2B C3U4n seeds 42-43, month; the fifth round has no weekday C3-U4 editor of the same recipe',
                    measure='R_2N (t = 24) of the alternating chain and of the one-way plus and minus chains on confirm5 (160 worlds), shown beside WSC per seed',
                    reuse='existing per-world decoded records on the same worlds are reused with their source written out (fifth-round results/shards, '
                          'trajectory_success at step 24, world set asserted equal to confirm5); only editor-paths without such records are decoded (none expected)',
                    code='desc13.py --part wscref', output='results/wscref.json'),
    'ALT': dict(status='descriptive count, not a locked test (PLAN v13 section 5 item 7)',
                object='the state-supervised seed-cells of the v12 MP locked population on BART-base and T5Gemma 2B-2B, i.e. the editors of the state-supervised '
                       'LC units (results/lc_population.json, include), one per (backbone, domain, round, editor, seed, split)',
                measure="R_2N of the alternating chain (plus, minus, ...; 2N steps) on each cell's original confirmation set; summary per (family, backbone, domain) "
                        'and every seed-cell with R_2N < 0.90',
                reuse="per-world records of the source round (results/shards, the cell's method, path alt, every world, steps 1..2N) are reused; otherwise the "
                      'chain is decoded (greedy, every step, LC chain with the alternating operation list); coverage before the lock: results/alt_inventory.json',
                code='desc13.py --part alt --backbone bart|t5', output='results/alt_<bb>.json, results/shards/alt/'),
}
NOTES = [
    'PLAN v13 section 5 item 4 (record only; no test is changed):',
    'WSC alternating chains simulate low on dev (pre-check, 32 dev worlds): 0.34-0.84, against 1.00 for the untrained RRR-16 reference.',
    'The WS-C1 simulation is unreliable: v12 WS-C1 month simulated 0.56-1.00 one-way and decoded 0.00.',
    'C3-U4 trained from the identity does not always compose on the alternating chain: sixth round, confirmation set, BART month seeds 0.825, 0.925, 1.00; '
    'tenth round PB dev chains (32 worlds per cell): T5Gemma month 0.00 and 0.09, BART hour 0.25-0.38, 9B-9B month 0.16-0.19. The lead found these values '
    'after the pre-check.',
    'The pre-check simulated all 24 new editors on 32 dev worlds (allowed by section 3 step 1); no WSS prediction on the confirmation set was computed. '
    'Section 1 ("no latent prediction of a new editor before the lock") refers to the confirmation set only (DEVIATIONS 9).',
]
SOURCES = ['symutil.py', 'sym5_semantics.py', 'sym5_evaluator.py', 'lib11.py', 'lib12.py', 'lib13.py', 'seed_registry.py', 'ws13_prelock.py', 'ws13_precheck.py',
           'lc_inventory.py', 'lc.py', 'ws13_chains.py', 'wss.py', 'rc.py', 'lock13.py', 'desc13.py', 'job_gpu.slurm', 'job_seq.slurm', 'job_cpu.slurm', 'gpu_guard.sh', 'PLAN.md', 'DEVIATIONS.md']
FORBIDDEN = ['g13_0_*.json', 'ws13_bart.json', 'ws13_t5.json', 'wss.json', 'lc_bart.json', 'lc_t5.json', 'rc_*.json', 'predictions.json', 'wscref.json', 'alt_bart.json', 'alt_t5.json']


def section(text, head):
    i = text.index('\n' + head) + 1; m = re.search(r'\n(### |## |---)', text[i + len(head):]); return text[i:i + len(head) + (m.start() if m else len(text))]


def main():
    require_slurm(); t0 = time.time(); lc = ROOT / 'data/lead_confirmation.json'
    assert lc.exists() and read(lc).get('confirmed') is True, 'the lead has not confirmed (data/lead_confirmation.json)'
    assert not (ROOT / 'protocol.json').exists(), 'already locked'
    sh = ROOT / 'results/shards'; assert not sh.exists() or not any(sh.rglob('*')), 'confirmation decoded output exists before the lock'
    for pat in FORBIDDEN: assert not list((ROOT / 'results').glob(pat)), f'run output exists before the lock: {pat}'
    al = ROOT / 'results/shards/alt'; assert not al.exists() or not any(al.rglob('*')), 'ALT decoded output exists before the lock'
    plan_paper = REPO / 'paper/PLAN_v13.md'; assert sha(ROOT / 'PLAN.md') == sha(plan_paper), 'PLAN.md differs from paper/PLAN_v13.md'
    assert '## 5.' in (ROOT / 'PLAN.md').read_text(), 'PLAN.md lacks section 5 (pre-lock revisions)'
    sm = ROOT / 'local/smoke/lc_smoke.json'
    if sm.exists():
        for k, u in read(sm)['units'].items(): assert u['n'] <= 8 and u['steps'] <= 2 * len(S.states(u['domain'])), f'LC smoke past 2N or > 8 worlds: {k}'
    ws = ROOT / 'local/smoke/wss_smoke.json'
    if ws.exists(): w = read(ws); assert w['split'].startswith('dev') and sum(len(B) for B in w['backbones'].values()) <= 1
    reg = read(ROOT / 'seed_registry.json'); assert not reg['clash'] and set(reg['ws_seeds']) == set(SEEDS13) and not set(SEEDS13) & set(reg['historical_training_seeds'])
    plan = (ROOT / 'PLAN.md').read_text(); verbatim = {k: section(plan, h) for k, h in SECTIONS.items()}
    tr = {f.stem: read(f) for f in sorted((ROOT / 'results/ws13_train').glob('*.json'))}
    assert len(tr) == 24, f'{len(tr)} of 24 WS editors trained'
    for k, r in tr.items(): assert r['admitted'] == all(r['dev_step1'][p]['rate'] >= .90 for p in ('plus', 'minus')), k
    pop = read(ROOT / 'results/lc_population.json')
    p = dict(experiment='composability_mechanisms_v12 (v13)', plan_sha256=sha(ROOT / 'PLAN.md'), paper_plan_sha256=sha(plan_paper), deviations_sha256=sha(ROOT / 'DEVIATIONS.md'),
             predictions_verbatim=verbatim, thresholds=THRESHOLDS, descriptive_units=DESCRIPTIVE, notes=NOTES, lead_confirmation=read(lc),
             seed_registry=dict(ws=reg['ws_seeds'], historical=reg['historical_training_seeds'], clash=reg['clash']),
             ws_admission={k: dict(admitted=r['admitted'], dev_step1={q: r['dev_step1'][q]['rate'] for q in ('plus', 'minus')}) for k, r in tr.items()},
             ws_train_sha256={k: sha(ROOT / f'results/ws13_train/{k}.json') for k in tr},
             init_checks={f.name: sha(f) for f in sorted((ROOT / 'results').glob('ws13_init_*.json'))},
             lc_population=dict(sha256=sha(ROOT / 'results/lc_population.json'), units=sum(u['include'] for u in pop['units'])),
             prelock={f.name: sha(f) for f in sorted((ROOT / 'results').glob('*precheck*.json'))} | {'lc_check.json': sha(ROOT / 'results/lc_check.json'),
                                                                                                    'PRELOCK_REPORT.md': sha(ROOT / 'PRELOCK_REPORT.md'),
                                                                                                    'alt_inventory.json': sha(ROOT / 'results/alt_inventory.json')},
             smoke={f.name: sha(f) for f in sorted((ROOT / 'local/smoke').glob('*.json'))},
             sources={f: sha(ROOT / f) for f in SOURCES}, data={str(f.relative_to(REPO)): sha(f) for f in sorted((ROOT / 'local').glob('*.pt'))},
             locked=True, locked_at=time.strftime('%Y-%m-%dT%H:%M:%S'))
    dump(ROOT / 'protocol.json', p); print('locked; protocol sha256', sha(ROOT / 'protocol.json'), round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
