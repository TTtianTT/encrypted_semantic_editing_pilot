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
- `outputs/<model>/repeat_<condition>.json.gz`: the lookup texts of the locked repeat-decoding subset (21 scenes), decoded alone and in a
  subset batch.
- `expected.json`: the values `recompute.py` must reproduce.
  - The locked counts: G, L and W per editor; the net lap loss Δ_lap (as a fraction, result key `D`) and its item-bootstrap interval; and
    the number of repeated lookup texts that differ from the main run.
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
   - L and W: scenes of G whose two lookups pass lap 1 (steps 1–7) and fail lap 2 (steps 8–14), or the reverse;
   - Δ_lap and its item-bootstrap interval (5,000 resamples, seed 3105);
   - the repeat-decoding differences;
   - the example.
5. Writes `results.json` and `fig3.pdf`.

The exit code is 0 only if every value matches. Expected output, abridged:

```
qwen3_32b G 130 L/W {'SRRR6': (0, 0), 'C3U4_s87': (75, 0), 'C3U4_s88': (16, 0), 'C3U4_s89': (8, 0)} net lap loss 0.1964 [0.1627, 0.2302] ...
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
- **Gemma 2.** On Gemma 2, repeat decoding changed some lookup texts and some L and W counts. For this reason the paper claims only that
  the pattern exists on Gemma 2.
- **Removed fields.** Token ids, lengths, stop reasons, editor file names and hashes, and prompt hashes were removed from the saved
  records. The removal does not affect any value that the package recomputes.
