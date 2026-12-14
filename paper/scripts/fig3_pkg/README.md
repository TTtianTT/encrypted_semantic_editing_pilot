# Offline recomputation of Figure 3 (two-lap test)

This package lets a reader recompute Figure 3 of the paper, and the counts behind it, from saved model outputs. No model is loaded and
nothing is decoded again.

## What it contains

- `scenes.jsonl`: the 168 synthetic test scenes (weekday domain). Each scene has the fields the scorer uses: world id, scene id, block,
  item, sentence family, colour, quantity, status, start day and item index.
- `outputs/<model>/<condition>.json.gz`: the decoded texts of the locked test.
  - Models: Qwen3 32B (layer 28) and Gemma 2 2B (layer 5).
  - Conditions: the clean target (`clean`), the closed-form S-RRR-6 (`SRRR6`) and three seeds of the state-supervised editor C3-U4
    (`C3U4_s<seed>`).
  - For each of the 14 chain steps the file holds:
    - the target state of every scene;
    - the COPY output, with a flag for whether decoding ended at EOS;
    - the outputs of the two codebook lookups (table A and table B).
- `outputs/<model>/repeat_<condition>.json.gz`: the locked repeat-decoding subset (21 scenes, 12.5% of 168), decoded again from the
  saved edited states, once alone (batch size 1) and once in a batch of the 21 scenes. For every step it holds the target states and,
  for each of the two repeat conditions, the COPY output with its EOS flag and both lookup outputs, as saved.
- `expected.json`: the values `recompute.py` must reproduce.
  - The locked counts: G, L and W per editor; the net lap loss Δ_lap (as a fraction, result key `D`) and its item-bootstrap interval.
  - The locked repeat-decoding results: for main, alone and batch, G of the subset and L / W per editor; the texts that differ from
    the main run; whether the noise rule fired.
  - Counts from post hoc checks: the lap losses split by which table is wrong in lap 2.
  - The example of panel (a).
- `recompute.py`: the scorer, the statistics and the plotting code, standalone. `requirements.txt` lists the dependencies; `SHA256SUMS`
  holds a checksum for every file.

## Run

```bash
python3 -m venv env && env/bin/pip install numpy matplotlib   # matplotlib is needed only for fig3.pdf
env/bin/python -I recompute.py
```

The script does the following:

1. Checks `SHA256SUMS`.
2. Rebuilds both codebooks of every world from its id.
3. Re-scores every saved text:
   - COPY is right if decoding ended and the whitespace-normalised text equals the expected sentence;
   - a lookup is right if the stripped output is exactly the target day's code.
4. Recomputes the quantities and compares each with `expected.json`:
   - G: scenes in which the clean target passes all three tasks at all 14 steps and every editor copies right at all 14 steps;
   - L and W: scenes of G whose two lookups are right at every step of lap 1 (steps 1–7) while at least one lookup is wrong at some
     step of lap 2 (steps 8–14), or the reverse (a loss and a recovery of perfect lookups);
   - Δ_lap and its item-bootstrap interval (5,000 resamples, seed 3105);
   - on the repeat subset, G, L and W rebuilt separately for main, alone and batch, each from its own COPY and lookup outputs (the G
     of main is never reused); the texts and EOS flags that differ from the main run; and the noise rule, under which decoding noise
     is material if more than 2% of the repeated lookup records differ or any editor's L or W on the subset changes (the round's code
     pools alone and batch for the 2%; the plan words it per condition; both are reported and agree);
   - the post hoc split of the lap losses;
   - the example.
5. Writes `results.json` and `fig3.pdf`.

The exit code is 0 only if every value matches. Expected output, abridged:

```
qwen3_32b G 130 L/W {'SRRR6': (0, 0), 'C3U4_s87': (75, 0), 'C3U4_s88': (16, 0), 'C3U4_s89': (8, 0)} net lap loss 0.1964 [0.1627, 0.2302] ...
  repeat subset (21 scenes): lookup texts differing from main: alone 17/2940, batch 4/2940, pooled 21/5880; ...
gemma G 123 ...
mismatches 0
```

## Scope and limits

- **What is not included.** The package holds the model outputs, not the models, the editors or the code that produced the outputs.
  - The model weights are public, but they were not redistributed.
  - The edit vectors and editor weights (several GB) are excluded.
  - The prompts appear only as the rule that builds each sentence.
- **What can be checked.** Panel (b) and the counts in the text can be checked from these outputs. Regenerating the outputs requires the
  full code package and GPUs.
- **The example.** The example of panel (a) (scene block 114, seed 87, steps 1 and 8) was chosen after the data were seen. It is an
  illustration; the counts follow the locked rules.
- **Gemma 2.** On Gemma 2, 14 of 5,880 repeated lookup texts differ from the main run, and on the subset seed 85 goes from L / W
  4 / 1 (main) to 3 / 0 (alone) and 4 / 0 (batch) and seed 86 from 3 / 0 to 3 / 0 and 2 / 0. The noise rule therefore fires, and the
  paper claims only that the pattern exists on Gemma 2. On Qwen3 32B, 21 of 5,880 lookup texts differ and no L or W changes. No
  repeated COPY text or EOS flag differs from the main run on either model.
- **Removed fields.** Token ids, lengths, stop reasons, editor file names and hashes, and prompt hashes were removed from the saved
  records. The removal does not affect any value that the package recomputes.
