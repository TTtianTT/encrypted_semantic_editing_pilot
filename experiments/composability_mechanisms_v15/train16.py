"""v16 SS-P before the lock (GPU; PLAN v16 section 1 SS-P and section 3 item 4). --backbone bart|t5.
1. S for weekday and month (lib16.subspace_S: top N-1 principal directions of the world-centred clean slot codes of the training worlds;
   local/ssp_S_<bb>_<d>.pt) and its variance shares -> results/ssp_S_<bb>.json.
2. SS-P editors, seeds 65-67, weekday and month, template 0 (lib16.ssp_train_admit: lib11.train_unrolled_slot with the projected editor,
   1200 updates; admission dev step 1 plus and minus >= 0.90, else one retrain with 2400). Idempotent per editor.
Outputs: local/SS-P_<bb>_<d>_s<seed>_u<updates>.pt, results/train16/<name>.json, results/train16/hist/<name>_u<updates>.jsonl."""
from lib16 import *


def main():
    require_slurm(); bb = sys.argv[sys.argv.index('--backbone') + 1]; t0 = time.time(); info = {}
    for d in ('weekday', 'month'):
        get_S(bb, d); c = load(s_file(bb, d)); info[d] = c['info'] | dict(sha256=sha(s_file(bb, d)))
        print('SS-P S', bb, d, json.dumps({k: v for k, v in c['info'].items() if k != 'share_by_component'}), flush=True)
    dump(ROOT / f'results/ssp_S_{bb}.json', dict(backbone=bb, rule='top N-1 principal directions of the world-centred clean slot codes of the training worlds (lib11.slot_matrix train)', domains=info))
    eng = engine5(bb)
    for d in ('weekday', 'month'):
        for s in SEEDS15: ssp_train_admit(eng, bb, d, s)
    print('train16 done', bb, round(time.time() - t0), eng.resources() if hasattr(eng, 'resources') else '', flush=True)


if __name__ == '__main__':
    main()
