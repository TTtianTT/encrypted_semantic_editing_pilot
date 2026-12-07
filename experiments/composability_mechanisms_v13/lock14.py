"""v14 lock (CPU; PLAN v14 section 3 item 3 and section 5). Writes protocol.json: PLAN v14 sections 1, 2 (AU, WL2, LC2, DRE, SM), 3 and 5
verbatim; a machine-readable THRESHOLDS summary that run14.py / dre14.py / sm14.py implement; the lead's expectations as written before the
pre-check (section 5 item 2: unchanged); the pre-check's implied outcomes on dev (results/precheck14_<bb>.json; recorded, not used); the
two descriptive measures added before the lock (section 5 item 4: AU-train with its world-sample seed, SIM-vs-DEC); the seed registry;
the admissions of the locked editors; the LC2 population (sha256 and counts); the pre-lock files, the smoke files, and the sha256 of the
data (local/*.pt) and of every source file.
Asserts:
- PLAN.md equals paper/PLAN_v14.md and has section 5;
- no confirmation-set chain was decoded before the lock: no results/shards, no run output (G14-0, WL2, AU, AU-train, LC2, DRE, SM);
  the only decodes before the lock were dev step 1 (admission, train14.py) and the smoke tests (DRE: 8 dev worlds, step 1; SM: latents
  only, 8 dev worlds), which are checked here;
- seeds 62-64 do not overlap 42-61; 18 locked editors (AU BART-base hour at 2400 updates, AU T5Gemma month at 1200, WL2-ws and WL2-id
  on both backbones), each record's admission equals the rule (dev step 1 plus and minus >= 0.90)."""
import re
import time
from lib14 import *
import run14

SECTIONS = {'rules': '## 1.', 'AU': '### AU', 'WL2': '### WL2', 'LC2': '### LC2', 'DRE': '### DRE', 'SM': '### SM', 'lock_and_jobs': '## 3.', 'pre_lock_decisions': '## 5.'}
THRESHOLDS = {
    'G14_0': 'RRR-16 (refit) one-way plus and minus R_2N >= 0.95 on confirm5 month and confirm5 hour, both backbones; otherwise stop (run14 --part gate)',
    'admission': 'dev step 1, plus and minus single-step success both >= 0.90 (as C3-U4 / WS)',
    'AU': 'per cell (BART-base hour, T5Gemma month), admitted seeds, >= 2 needed: H-au-alt if >= 2 seeds alternating R_2N >= 0.90; H-au-noalt if >= 2 seeds '
          'alternating R_2N <= 0.50; else mixed. confirm5, chains of 4N decoded at every step, R_2N read at step 2N; R_1, plus / minus R_2N, one-way and alternating '
          'R_4N, D and training terms reported',
    'WL2-ws': 'per backbone (month), admitted seeds, >= 2 needed: H-ws-stay if >= 2 seeds with plus, minus and alternating R_2N >= 0.90; H-ws-leave if >= 2 seeds '
              'with plus R_2N <= 0.20; else mixed (v13 ws_verdict); in-plane share of the step-1 write and distance from the start reported',
    'WL2-id': 'descriptive: R_2N of the three paths and D',
    'LC2a': 'population results/lc2_population.json a (include; 79 units): alternating chain of 4N decoded at every step on the unit\'s original confirmation set; '
            'H-alt4N-holds if >= 90% of units (>= 72) have R_4N >= 0.90; H-alt4N-fails if fewer than 70% (< 56); else mixed. Steps 1..2N checked per world against '
            'the stored records',
    'LC2b': 'S-RRR (N-1), the 16 one-way units of v13 LC: one-way chain of 10N; H-exact-holds if all 16 R_10N >= 0.90; H-exact-fails if >= 3 units < 0.90; else '
            'mixed. RRR-16 (16 units) and Table-1 C3-U4 (10 units) descriptive',
    'LC2c': 'descriptive, all (b) units: R_k for k = 1..10N, the hazard per step ((R_{k-1} - R_k) / R_{k-1}), median slot distance to the gold state\'s clean encoding '
            '(chords) per step',
    'DRE': 'descriptive: v12 (alpha 1 and 0.5) and v13 warm-started editors, both one-way paths, step-1 D_re on confirm5 from the stored step-1 texts (ratio > 1/2; '
           'a cell with > 10% of worlds unlocatable is not evaluable), beside D and the decoded R_2N (dre14.py --run)',
    'SM': 'descriptive: v13 WS-C1 weekday seeds 59-61, T5Gemma (object) and BART-base (comparison), plus path, 2N steps on confirm5: slot distance (chords), readout, '
          'write energy in-plane / off-plane / context (sm14.py --run)',
    'budget': 'GPU cap 9 h (4.18 h used before the lock); report at 7 h if unfinished',
    'run_order': 'PLAN v14 section 5 item 5: G14-0 -> WL2 (with SIM-vs-DEC) -> AU (with AU-train and SIM-vs-DEC) -> LC2(b) S-RRR -> LC2(a) -> DRE -> SM -> '
                 'LC2(b) rest -> LC2(c); if the budget is short, drop from the end',
    'rule_9_11': 'every proportion with n; 0 or 1: Clopper-Pearson with n = distinct worlds; otherwise world-cluster bootstrap (2000, seed 3101)',
}
EXPECTATIONS = {'AU/bart/hour': 'H-au-alt', 'AU/t5/month': 'none', 'WL2-ws/bart/month': 'H-ws-stay', 'WL2-ws/t5/month': 'H-ws-stay',
                'LC2a': 'none', 'LC2b S-RRR': 'H-exact-holds'}
DESCRIPTIVE = {
    'AU-train': dict(status='descriptive, not a locked test (PLAN v14 section 5 item 4)', world_sample_seed=run14.AUT_SEED, worlds=run14.AUT_N,
                     object='every AU editor and the original C3-U4 reference editors of the same cells (fifth round C3U4n: BART-base hour s42-44, '
                            'T5Gemma month s42-43; the checkpoints of precheck14.REF_C3U4)',
                     measure='alternating chain of 2N decoded at every step from 160 (training world, start state) pairs drawn without replacement from the training '
                             'pool (96 training worlds x N states; run14.aut_sample, the seed above): the training split has 96 worlds, not 160 (DEVIATIONS 7); '
                             'R_2N and the first failing step per chain; the latent readout alongside',
                     code='run14.py --part aut', output='results/aut_<bb>.json'),
    'SIM-vs-DEC': dict(status='descriptive, not a locked test (PLAN v14 section 5 item 4)',
                       object='every AU and WL2 editor (and the RRR-16 reference of WL2), confirm5, the three paths',
                       measure='latent simulation R_2N (locked vote readout argmax_full of the chain latent at every step, recorded with each decoded step: the '
                               'dynamics and readout of lib11.simulate_chain) beside the decoded R_2N, and the per-world agreement; AU also at 4N',
                       code='run14.py --part wl2 / au', output='results/wl2_<bb>.json, results/au_<bb>.json (sim_vs_dec)'),
}
SOURCES = ['symutil.py', 'sym5_semantics.py', 'sym5_evaluator.py', 'lib11.py', 'lib12.py', 'lib13.py', 'lib14.py', 'seed_registry.py', 'train14.py',
           'summary14.py', 'lc2_inventory.py', 'precheck14.py', 'dre14.py', 'sm14.py', 'ws13_chains.py', 'lc.py', 'run14.py', 'lock14.py',
           'job_gpu.slurm', 'job_seq.slurm', 'job_cpu.slurm', 'gpu_guard.sh', 'PLAN.md', 'DEVIATIONS.md', 'PRELOCK_REPORT.md']
FORBIDDEN = ['g14_0_*.json', 'wl2_*.json', 'au_*.json', 'aut_*.json', 'lc2a_*.json', 'lc2b_*.json', 'dre_bart.json', 'dre_t5.json', 'sm_bart.json', 'sm_t5.json']


def section(text, head):
    i = text.index('\n' + head) + 1; m = re.search(r'\n(### |## |---)', text[i + len(head):]); return text[i:i + len(head) + (m.start() if m else len(text))]


def main():
    require_slurm(); t0 = time.time()
    assert not (ROOT / 'protocol.json').exists(), 'already locked'
    sh = ROOT / 'results/shards'; assert not sh.exists() or not any(sh.rglob('*')), 'decoded chain output exists before the lock'
    for pat in FORBIDDEN: assert not list((ROOT / 'results').glob(pat)), f'run output exists before the lock: {pat}'
    plan_paper = REPO / 'paper/PLAN_v14.md'; assert sha(ROOT / 'PLAN.md') == sha(plan_paper), 'PLAN.md differs from paper/PLAN_v14.md'
    plan = (ROOT / 'PLAN.md').read_text(); assert '## 5.' in plan, 'PLAN.md lacks section 5'
    smoke = {}
    for bb in ('bart', 't5'):
        d = read(ROOT / f'results/dre_smoke_{bb}.json')['editors']; assert len(d) == 1
        for e in d.values():
            for p in e['paths'].values(): assert p['split'] == 'dev' and p['worlds'] <= 8
        s = read(ROOT / f'results/sm_smoke_{bb}.json')['editors']; assert len(s) == 1 and all(e['split'] == 'dev' and e['worlds'] <= 8 for e in s.values())
        smoke[f'dre_smoke_{bb}.json'] = sha(ROOT / f'results/dre_smoke_{bb}.json'); smoke[f'sm_smoke_{bb}.json'] = sha(ROOT / f'results/sm_smoke_{bb}.json')
    reg = read(ROOT / 'seed_registry.json'); assert not reg['clash'] and not set(SEEDS14) & set(range(42, 62))
    adm = {}
    for name, u in UNITS14.items():
        for s in SEEDS14:
            f = rec_path(name, s); r = read(f); assert r['updates'] == upd_of(name) and r['name'] == name and r['seed'] == s, f
            assert r['admitted'] == all(r['dev_step1'][p]['rate'] >= .90 for p in ('plus', 'minus')), f
            assert (ROOT / r['path']).exists(), r['path']
            adm[f'{name}/s{s}'] = dict(admitted=r['admitted'], updates=r['updates'], dev_step1={p: r['dev_step1'][p]['rate'] for p in ('plus', 'minus')},
                                       record=str(f.relative_to(ROOT)), record_sha256=sha(f), checkpoint=r['path'])
    assert len(adm) == 18
    pop = read(ROOT / 'results/lc2_population.json'); assert pop['a']['units'] == 79 and pop['b']['units'] == 42
    pre = {bb: read(ROOT / f'results/precheck14_{bb}.json')['summary'] for bb in ('bart', 't5')}
    implied = {k: dict(implied_on_dev=v['implied_on_dev'], alt_R2N_sim=v['alt_R2N_sim'], plus_R2N_sim=v['plus_R2N_sim']) for bb in pre for k, v in pre[bb].items()}
    p = dict(experiment='composability_mechanisms_v13 (v14)', plan_sha256=sha(ROOT / 'PLAN.md'), paper_plan_sha256=sha(plan_paper),
             predictions_verbatim={k: section(plan, h) for k, h in SECTIONS.items()}, thresholds=THRESHOLDS, expectations_of_the_lead=EXPECTATIONS,
             expectations_note='written before the pre-check; locked unchanged (PLAN v14 section 5 item 2)',
             precheck_implied_on_dev=implied, precheck_note='dev, 32 worlds, latent simulation only; recorded, not used for any decision (rule 1)',
             descriptive=DESCRIPTIVE, lead_decisions='PLAN v14 section 5 (lead, round 16): T5Gemma AU at 1200 updates; expectations unchanged; T5Gemma AU S in {1..N}; '
                                                   'AU-train and SIM-vs-DEC added; run order; budget; LC2 population as reported',
             no_confirmation_decode_before_lock=('No confirmation-set chain of any unit was decoded, and no latent readout of an LC2 unit was computed, before the '
                                                 'lock. Decodes before the lock: dev step 1 of the AU and WL2 editors (admission) and the smoke tests (DRE: 8 dev '
                                                 'worlds, step 1; SM: 8 dev worlds, latents only). The pre-check simulated latents on the 32 dev worlds only.'),
             seed_registry=dict(new=list(SEEDS14), historical='42-61', clash=reg['clash']), admissions=adm,
             lc2_population=dict(sha256=sha(ROOT / 'results/lc2_population.json'), a_units=pop['a']['units'], b_units=pop['b']['units'],
                                 b_locked=sum(1 for u in pop['b']['units_list'] if u['locked'])),
             prelock={f.name: sha(f) for f in sorted((ROOT / 'results').glob('*.json')) if not f.name.startswith(('dre_smoke', 'sm_smoke'))},
             smoke=smoke, sources={f: sha(ROOT / f) for f in SOURCES},
             data={str(f.relative_to(REPO)): sha(f) for f in sorted((ROOT / 'local').glob('*.pt'))},
             locked=True, locked_at=time.strftime('%Y-%m-%dT%H:%M:%S'))
    dump(ROOT / 'protocol.json', p); print('locked; protocol sha256', sha(ROOT / 'protocol.json'), 'editors', len(adm), 'data', len(p['data']), round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
