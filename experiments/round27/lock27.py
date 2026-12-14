"""Round 27 locks (CPU). --unit E2|E1|E3. Writes protocol_<unit>.json: predictions, thresholds, rules, the trained editors (SHA-256) and the
SHA-256 of every source file of this directory. Run after the unit's pre-lock training, before any confirmation chain of the unit is
decoded; the file is committed before the confirmation jobs are submitted."""
import datetime
from symutil import *

RULE_B96 = {
    'per seed (one-way plus / minus and alternating chains of 2N steps on confirm5, 160 worlds; R_k = trajectory success at step k; D = '
    'ws13_chains.cell_summary D: mean over the plus and minus paths of the step-1 share, among parsable step-1 decodes, whose locked vote '
    'readout argmax_full differs from the decoded state)': {
        'H-P-state': 'one-way plus R_2N >= 0.90 and one-way minus R_2N >= 0.90, and D <= 0.20',
        'H-P-instr': 'R_1 >= 0.90 on both one-way paths, D >= 0.50, and one-way plus and minus R_2N <= 0.50',
        'H-P-none': 'R_1 < 0.50 on both one-way paths',
        'other': 'none of the above'},
    'per cell (backbone x domain x editor kind; seeds 81-83, every trained seed counted whether admitted or not)':
        'the class held by >= 2 of the 3 seeds (H-P-state, H-P-instr or H-P-none); otherwise mixed'}


def sources():
    return {p.name: sha(p) for p in sorted(ROOT.glob('*.py')) + sorted(ROOT.glob('*.slurm')) + sorted(ROOT.glob('*.sh'))}


def lock_e2():
    eds = {}
    for f in sorted((ROOT / 'results/train27').glob('C1-*.json')):
        r = read(f); assert sha(ROOT / r['path']) == r['sha256']
        eds[r['name']] = dict(kind=r['kind'], backbone=r['backbone'], domain=r['domain'], seed=r['seed'], updates=r['updates'], admitted=r['admitted'], sha256=r['sha256'],
                              dev_step1=dict(plus=r['dev_step1']['plus']['rate'], minus=r['dev_step1']['minus']['rate']))
    assert len(eds) == 24, len(eds)
    sub = {bb: read(ROOT / f'results/e2_subspaces_{bb}.json') for bb in ('bart', 't5')}
    return dict(unit='E2', plan='paper/LEAD_ROUND27.md section 5, B96', split='confirm5', cells=[f'{bb}/{d}' for bb in ('bart', 't5') for d in ('weekday', 'month')],
                kinds={'C1-P': 'C1-slot (v15 recipe) with the update projected onto S (SS-P: top N-1 principal directions of the world-centred clean slot codes of the training worlds)',
                       'C1-R': 'the same with a fixed random (N-1)-dimensional subspace (lib27.rand_Q, seed per backbone x domain)'},
                seeds=[81, 82, 83], rule=RULE_B96,
                expectations={'C1-P': None, 'C1-R': 'not H-P-state in any of the four cells (H-P-instr or H-P-none expected)'},
                expectation_notes='C1-P: no directional expectation; any H-P-state cell means the claim "editors that start at the identity, use only a decoded target and learn the step write instructions" fails for this form.',
                descriptive=['R_2 per path', 'alternating R_2N', 'write shares (ws13_chains.wl_shares)', 'step-1 write: distance to c(target) in chords and vote readout, projected and unprojected (lib27.step1_writes)',
                             'principal angles between R and S', 'admission'],
                subspaces={bb: {d: dict(S_sha256=v['domains'][d]['S']['sha256'], R_sha256=v['domains'][d]['R']['sha256'], R_seed=v['domains'][d]['R']['seed'],
                                        angles_deg=v['domains'][d]['principal_angles_deg_R_vs_S']) for d in v['domains']} for bb, v in sub.items()},
                editors=eds)


def lock_e1(models=('gemma',)):
    P = {m: read(f) for m in models if (f := ROOT / f'results/e1_prep_{m}.json').exists()}; assert P, models
    models = {}
    for m, p in P.items():
        models[m] = {}
        for d, r in p['domains'].items():
            if r.get('stopped'): models[m][d] = dict(stopped=r['stopped']); continue
            for k, e in r['editors'].items(): assert sha(ROOT / e['path']) == e['sha256']
            models[m][d] = dict(layer=r['layer'], latents_sha256=r['latents_sha256'], fits_sha256=r['fits_sha256'],
                                editors={k: dict(sha256=e['sha256'], updates=e['updates'], admitted=e['admitted'], dev=e['dev']['rate']) for k, e in r['editors'].items()})
    return dict(unit='E1', plan='paper/LEAD_ROUND27.md section 5, B97', split='confirm7', models=models,
                measures={'R_k': 'COPY trajectory success at step k (dlib.success at every step 1..k)',
                          'U_k': 'share of worlds whose PREV answer at step k (first state word) is pred(x0 + k) (per step, not a trajectory)',
                          'source share': 'PREV answer = pred(x0)', 'echo share': 'PREV answer = x0 + k', 'other': 'anything else, including no state word',
                          'D': 'step-1 share, among parsable COPY decodes, whose plane readout (do_sim.readout_fn on the layer-l latents) differs from the decoded state',
                          'agreement': 'per world, U_k correct vs R_k (trajectory), share equal'},
                paths='one-way plus and one-way minus, 2N steps, every cell (the lead asked for plus, and minus for S-RRR; minus of the trained editors is descriptive except for U4, whose B96 rule needs both)',
                hypotheses={'U1': dict(editor='S-RRR-(N-1)', rule='plus path: U_1 >= 0.90 and U_2N >= 0.90', expectation='holds'),
                             'U2': dict(editor='C1 (seeds 84-86)', rule='among the seeds with plus R_1 >= 0.90: U_1 <= 0.20 (plus) in a majority of them (more than half); no such seed: not evaluable', expectation='holds',
                                        descriptive='whether the dominant wrong answer is the source answer pred(x0) or the echo x0+1'),
                             'U3': dict(editor='C3-U4 (seeds 84-86)', rule='plus path: U_1 >= 0.90 in >= 2 of 3 seeds', expectation='holds', descriptive='U_k and R_k against k'),
                             'U4': dict(editor='C1-P (seeds 84-86)', rule='the B96 rule (lib27d.seed_class on the plus and minus paths, D as above; >= 2 of 3 seeds, else mixed); U_1 reported', expectation=None),
                             'U5': dict(editor='S-RRR-(N-2)', rule='plus path: U_2N <= 0.20', expectation='holds')},
                notes=['At k = N and k = 2N the state answer pred(x0+k) equals the source answer pred(x0), so U_N and U_2N cannot separate a state write from '
                       'reading the source; U1 and U5 are locked as the plan states them. Descriptive companions: U_{2N-1} and the trajectory version (PREV correct '
                       'at every step 1..k).',
                       'Every trained seed counts in U3 / U4 whether admitted or not; U2 counts the seeds with plus R_1 >= 0.90 on the confirmation worlds.'])


def lock_e1b(models):
    body = lock_e1(models)
    body.update(unit='E1b', plan='paper/LEAD_ROUND28.md section 5, B101 (second E1 model; prompts, gate and layer rule as E1)',
                paths='one-way plus and one-way minus, 2N steps, every cell; the rules use the plus path',
                hypotheses={"U1'": dict(editor='S-RRR-(N-1)', rule='plus path: U_1 >= 0.90 and trajectory share Ubar_2N >= 0.90 (worlds whose PREV answer is pred(x0 + k) at every step k = 1..2N)', expectation='holds'),
                            'U2': dict(editor='C1 (seeds 87-89)', rule='among the seeds with plus R_1 >= 0.90: U_1 <= 0.20 (plus) in a majority of them (more than half); no such seed: not evaluable', expectation='holds',
                                       descriptive='source vs echo share of the wrong step-1 answers'),
                            'U3': dict(editor='C3-U4 (seeds 87-89)', rule='plus path: U_1 >= 0.90 in >= 2 of 3 seeds', expectation='holds'),
                            "U5'": dict(editor='S-RRR-(N-2)', rule='plus path: trajectory share Ubar_2N <= 0.20', expectation='holds')},
                descriptive=['U_{2N-1} (per step) for every cell', 'NEXT accuracy (answer = x0 + k + 1) per step'],
                notes=['Ubar_k replaces U_2N in U1 / U5 because at k = 2N the state answer equals the source answer (round-27 U5).',
                       'Every trained seed counts in U3; U2 counts the seeds with plus R_1 >= 0.90 on the confirmation worlds.'])
    return body


def lock_e3():
    eds = {}
    for f in sorted((ROOT / 'results/train27/e3').glob('*.json')):
        r = read(f); assert sha(ROOT / r['path']) == r['sha256']; eds[r['name']] = {k: r[k] for k in ('group', 'tag', 'backbone', 'domain', 'seed', 'lr', 'updates', 'sha256', 'dev_step1') if k in r}
    return dict(unit='E3', plan='paper/LEAD_ROUND27.md section 5, B98', split='confirm5', editors=eds,
                hypotheses={'C1-LR': dict(rule='every seed with plus R_1 >= 0.90 (confirm5, one-way plus chain): D >= 0.50 and plus R_2 <= 0.10; holds per setting if every such seed satisfies it',
                                          expectation='holds', D='ws13_chains.cell_summary D (plus and minus paths)'),
                            'C3-U4 sweep': dict(rule='none (descriptive): per seed one-way plus and minus R_2N, alternating R_2N and alternating R_4N', expectation=None,
                                                note='if a setting composes on every seed and every path, the main text "compose only in part" must be narrowed (the lead decides)')})


def main():
    require_slurm(); unit = sys.argv[sys.argv.index('--unit') + 1]; f = ROOT / f'protocol_{unit}.json'
    assert not f.exists(), f'{f.name} exists: a lock is written once'
    body = {'E2': lock_e2, 'E1': lock_e1, 'E1b': lambda: lock_e1b(tuple(sys.argv[sys.argv.index('--models') + 1].split('+'))), 'E3': lock_e3}[unit]()
    out = dict(locked=True, created=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), **body, sources=sources())
    dump(f, out); print('locked', unit, json.dumps({k: v for k, v in out.items() if k not in ('editors', 'sources', 'models')})[:3000], flush=True)


if __name__ == '__main__':
    main()
