"""Write-once protocol lock of round 31 (PLAN section 4): predictions, metrics, gates, code and data hashes, editors, model versions,
seeds, statistics, deviation handling. Refuses to overwrite. Writes experiments/round31/protocol.json (commit it before any confirmation run)."""
import json
import os
import sys
from pathlib import Path

R31 = Path(__file__).resolve().parent
sys.path.insert(0, str(R31))
from lib31 import *          # noqa: E402,F401
import prep31 as P           # noqa: E402
import b31                   # noqa: E402

REPO = R31.parent.parent


def main():
    require_slurm(); out = R31 / 'protocol.json'; assert not out.exists(), 'protocol.json is write-once'
    for m in ('qwen3_32b', 'gemma'):
        g = read(R31 / f'results/prep31_gate_{m}.json'); assert g['passes'] is not None
    code = {}
    for f in ['experiments/round31/' + x for x in ('lib31.py', 'prep31.py', 'a31.py', 'b31.py', 'lock31.py', 'job_gpu.slurm', 'job_steps.slurm', 'PLAN.md')] + \
             ['experiments/round30/' + x for x in ('lib30.py', 'prep30.py', 'p1a.py')] + ['experiments/round29/' + x for x in ('lib29.py', 'a29.py')] + \
             ['experiments/round27/' + x for x in ('lib27d.py', 'lib16.py', 'symutil.py')]:
        code[f] = sha(REPO / f)
    editors = {}
    for m in ('qwen3_32b', 'gemma'): editors[m] = P.editors31(m)[1]
    bed = {}
    for L in (5, 10):
        for arm in b31.ARMS:
            for s in b31.SEEDS: bed[f'L{L}/{arm}/s{s}'] = sha(b31.efile(L, arm, s))
    bc = read(R31 / 'results/prep31_bcheck.json')
    gates = {m: read(R31 / f'results/prep31_gate_{m}.json') for m in ('qwen3_32b', 'gemma')}
    lk = dict(locked=True, round=31, written='before any conf31 editor output and before any experiment-B layer-10 editor output',
              data=dict(conf31=sha(scene_file('conf31')), dev31=sha(scene_file('dev31')), test30=sha(lib30.scene_file('test30')),
                        **{f'{m}_conf31_codes': sha(P.lat_file(m, 'conf31')) for m in ('qwen3_32b', 'gemma')}),
              code=code, editors=editors, layers=dict(LAYER), models=dict(qwen3_32b='Qwen3-32B (thinking off)', gemma='Gemma 2 2B (instruction-tuned)'),
              model_resources={m: gates[m]['resources'] for m in gates},
              dev_gates={m: dict(passes=gates[m]['passes'], controls=gates[m]['controls'], decoder_equality=gates[m]['decoder_equality']) for m in gates},
              generation=dict(greedy=True, max_new=MAXNEW31, batch_size=48, lookups_primary_max_new=8),
              experiment_A=dict(
                  prediction='D > 0 on each model: more scenes lose both lookups between laps (lap 1 all right, lap 2 some wrong) than gain them',
                  primary='D = mean over the three C3-U4 seeds of (L - W) / 168, L and W counted inside G',
                  G='clean slot COPY LKA LKB right at all 14 steps and S-RRR-6 and the three C3-U4 seeds COPY right at all 14 steps',
                  bootstrap=dict(unit='item (8 scenes each), shared across models, seeds, editors and laps', reps=5000, seed=BOOT_A, ci='95% percentile'),
                  sensitivity=['leave one family out', 'two-way item x family bootstrap (seed 3106)', 'per editor filter', 'common in-table subset'],
                  confirmation_rule='both models pass the dev31 and conf31 gates; on each model D CI lower bound > 0 and L > W for at least two of three seeds',
                  otherwise='existence statement only if some L > 0; G empty: not evaluable',
                  noise='repeat subset (item rank + family rank) % 8 == 0: chain recomputation, batch-size-1 and subset-batch decoding; material if > 2% of lookup records differ or the subset L or W of an editor changes -> existence statements only',
                  truncation_trigger='more than half of the lap-2 lookup errors of the L scenes (three C3-U4 seeds pooled) truncated -> every lookup of that model decoded again at 64 tokens; sensitivity only',
                  semantic_claim='only with in-table wrong-code evidence; otherwise output-protocol failure'),
              experiment_B=dict(editors=bed, L10_codes=bc['L10_codes']['sha256'], L5_codes=sha(R30 / 'local/gemma_test30_codes.pt'), checks=bc,
                                measure='J14 per scene; DiD = mean over seeds of [J14(C3U4) - J14(C3)] at L5 minus at L10', expectation='DiD > 0 (layer 5 seen; controlled re-test)',
                                bootstrap=dict(unit='scene', reps=5000, seed=BOOT_B, sensitivity='old-item clusters (seed 3107)')),
              deviations='recorded in DEVIATIONS.md with reasons; technical faults rerun with the original records kept; no other change after this lock')
    out.write_text(json.dumps(lk, indent=1, default=str) + '\n'); print('locked', sha(out), flush=True)


if __name__ == '__main__':
    main()
