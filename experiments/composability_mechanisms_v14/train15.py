"""v15 training before the lock (GPU; PLAN v15 sections 1 and 3 item 2). --backbone bart|t5 --parts sl+ss+lam+noise. Idempotent per editor.
- sl: C1-slot, C1-ctx, C1-all (seeds 65-67; weekday and month, template 0; lib15.train_admit: 600 updates, dev step 1 plus and minus
  >= 0.90, else retrained once with 1200).
- ss: C3-U4-slot (lib11.train_unrolled_slot; 1200 updates, retrain 2400), same cells, seeds and admission.
- lam: C1-all-norm, month: seed 65 for every lambda in {0.1, 1, 10, 100} (one run each, no retrain: the selection is defined on the plan's
  updates); the chosen lambda = the largest with dev step 1 plus and minus both >= 0.90 (results/lam15_<bb>.json); seeds 66 and 67 with it
  (admission as SL). No lambda meeting the rule: nothing chosen, recorded (a decision for the lead).
- noise: C1-all-noise, month, seeds 65-67 (admission as SL), sigma = lib15.noise_sigma.
Outputs: local/<name>_u<updates>.pt, results/train15/<name>.json, results/train15/hist/<name>_u<updates>.jsonl, results/lam15_<bb>.json."""
from lib15 import *


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; parts = sys.argv[sys.argv.index('--parts') + 1].replace('+', ',').split(','); t0 = time.time(); eng = engine5(bb)   # '+' also separates parts (sbatch --export splits on commas)
    for part in parts:
        if part == 'sl':
            for d in ('weekday', 'month'):
                for s in SEEDS15:
                    for kind in ('C1-slot', 'C1-ctx', 'C1-all'): train_admit(eng, kind, bb, d, s)
        elif part == 'ss':
            for d in ('weekday', 'month'):
                for s in SEEDS15: train_admit(eng, 'SS', bb, d, s)
        elif part == 'lam':
            grid = {lam: train_admit(eng, 'C1-all-norm', bb, 'month', 65, lam=lam, retrain=False) for lam in LAMBDAS}
            ok = [lam for lam, r in grid.items() if r['admitted']]; chosen = max(ok) if ok else None
            dump(ROOT / f'results/lam15_{bb}.json', dict(backbone=bb, domain='month', seed=65, grid={str(k): dict(plus=v['dev_step1']['plus']['rate'], minus=v['dev_step1']['minus']['rate'], admitted=v['admitted']) for k, v in grid.items()},
                                                    chosen=chosen, rule='the largest lambda with dev step 1 plus and minus both >= 0.90 (seed 65)'))
            print('lam15', bb, 'chosen', chosen, flush=True)
            if chosen is not None:
                for s in (66, 67): train_admit(eng, 'C1-all-norm', bb, 'month', s, lam=chosen)
        elif part == 'noise':
            sg = noise_sigma(bb, 'month')
            for s in SEEDS15: train_admit(eng, 'C1-all-noise', bb, 'month', s, sigma=sg)
        else: raise KeyError(part)
    print('train15 done', bb, parts, round(time.time() - t0), eng.resources() if hasattr(eng, 'resources') else '', flush=True)


if __name__ == '__main__':
    main()
