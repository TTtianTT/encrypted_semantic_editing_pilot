"""Appendix A tables (CPU; INTEGRATION_v10 section 5): generated/tables/rounds.tex (round, lock date, units),
hypotheses.tex (hypothesis codes that won a locked decision, with the rounds and the meaning) and thresholds.tex (every locked prediction
text with its threshold, all rounds in the English rendering of locked_en.py: no raw dictionaries, lists or internal identifiers; LEAD_ROUND7
B1). Round 7 (LEAD_ROUND7 B2): no commit hashes in any table; a round is identified by its label and its lock date. Reads protocol.json /
protocol_lock.json of every round, generated/predictions_all.json and the git history (lock dates)."""
import re
import subprocess
from common import *
from locked_en import LOCKED_EN

ROUNDS = [('v1', 'symmetry_composability_v1'), ('v2', 'composability_mechanisms_v1'), ('v3', 'composability_mechanisms_v2'), ('v4', 'composability_mechanisms_v3'),
          ('v5', 'composability_mechanisms_v4'), ('v6', 'composability_mechanisms_v5'), ('v7', 'composability_mechanisms_v6'), ('v8', 'composability_mechanisms_v7'),
          ('v9', 'composability_mechanisms_v8'), ('v10', 'composability_mechanisms_v9'), ('v11', 'composability_mechanisms_v10'), ('v12', 'composability_mechanisms_v11'),
          ('v13', 'composability_mechanisms_v12'), ('v14', 'composability_mechanisms_v13'), ('v15', 'composability_mechanisms_v14'),
          ('v16', 'composability_mechanisms_v15'), ('v17', 'round27'), ('v18', 'round29'), ('v19', 'round30'), ('v20', 'round31')]
UNITS = {  # one line per round: the units of the plan (from each round's protocol predictions and plan)
    'v1': 'rank threshold, symmetry, write geometry (P1--P8)', 'v2': 'gate, scrambled cycles (A), binding (B), write geometry (M), rank (R), questions Q1--Q4',
    'v3': 'gate, harmonic freezes (H), binding (B), native operations (N), token writes (T)', 'v4': 'gate, spectrum and multi-scale readout (V), allocation (R), unrolled CE (U), attention editors (X), long chains (S)',
    'v5': 'gate, latent prediction and D (L), oracle decoupling (D), fundamental-first fits (F), binding (B), multi-template (N)',
    'v6': 'gate, unseen templates (M), context readout (C), binding closure (K)', 'v7': 'gate, repairs (R), predictor fix (U), cycle accumulation (A), binding (K)',
    'v8': 'natural text (N), 9B-9B (G); exploratory: size ladder, decoder-only Gemma (D), E1, E2', 'v9': 'baselines (B1--B6), seeds (S), decoder-only (DO), gate',
    'v10': 'gate, constant vectors (CV, CV-best), target-free constraints (TF), rank split (RK, RK\\_fund), ordinal attribute (ORD); descriptive: HP, PB, DA, DR, ST',
    'v11': 'gate (G11-0), label-only state targets (PC), target-free weight $\\beta$ (TF$\\beta$), fit and apply (FA), two attributes in alternation (CONS), decoding strategy (DS), readouts of $D$ (DX); descriptive: write location (WL); optional: decoded and re-encoded targets (DR)',
    'v12': 'gate (G12-0), editors trained from a closed-form state write (WS), inventory of the minus path and latent screen (MP), other readouts on the label-target cells (DXP), two attributes over 48 alternating steps (CONS2); descriptive: WS write location and distance from the start, the full minus-path inventory',
    'v13': 'gate (G13-0), warm starts with a state target, a label-target objective and on weekday (WSC, WSP, WSD), latent screen of the warm-started editors (WSS), chains to four cycles (LC); descriptive: reader controls (RC), C3-U4 from the identity on the same worlds (WSC-ref), alternating chains of the state-supervised seed-cells (ALT)',
    'v14': 'gate (G14-0), longer unrolls of C3-U4 (AU), the $L_2$ state target alone (WL2), alternating chains to $4N$ (LC2 a), S-RRR one-way chains to $10N$ (LC2 b); descriptive: WL2 from the identity, the other LC2 (b) units and their drift (LC2 c), AU on training worlds, simulated against decoded chains, $D_{\\mathrm{re}}$ on warm starts (DRE), slot motion (SM)',
    'v15': 'gate (G15-0), C1 restricted to the slot (SL), the state target restricted to the slot on one-way and alternating chains (SS), decoder-only replication on Mistral-Small 24B and Gemma 3 12B (DO); descriptive: C1 on the other tokens and on every token, C1 with a norm penalty or input noise, Gemma 2 2B month, write location',
    'v16': 'gate (G16-0), the slot-only state editor with its update projected onto the span of the clean codes on one-way and alternating chains (SS-P), decoder-only replication in each model\'s own chat format on Mistral-Small 24B (DO-M) and Qwen3 32B without thinking (DO-Q); descriptive: chains to $4N$, write shares, per-plane gain and angle error, comparison with the fifteenth round\'s SS and Mistral results',
    'v17': 'C1 confined to the state subspace or a random subspace (E2), use of the edited latent by a question about the attribute (E1, E1b); descriptive: learning-rate and update sweeps (E3)',
    'v18': 'one edited vector read by COPY and two codebook lookups (A; A$^\\prime$ at layer 5 after Amendment 1), state target versus unrolled training in a two-by-two design (B), minimum rank of a shift by $s$ steps (C, C2; Amendment 2); post hoc: long-chain re-reading (D)',
    'v19': 'frozen editors on unseen items and templates before the slot (P0-A, two models), the long-chain counterexample on those scenes (P1-B), state target versus unrolled training at layer 5 with the lookups (P1-A), re-scoring and longer decoding of the Qwen3 PREV test (P0-B, descriptive)',
    'v20': 'the same weekday on two laps with frozen editors on new items, templates and codebooks (A, two models); state target versus unrolled training at layers 5 and 10 on the same scenes (B, controlled re-test)',
}
MEANING = {  # code: (question, meaning of the winning hypothesis)
    'H-slot': 'v2: is symmetry necessary? On a single-token slot every cyclic permutation is implemented and composed by a linear edit. v4: no long-range symmetry effect at a composable rank. v6: a context term does not repair the readout.',
    'H-bind': 'Failures come from binding: the target token depends on other positions, which a per-token shared linear map cannot read.',
    'H-instr': 'A one-step CE editor writes a state-independent instruction that the decoder executes; the edited state still encodes the source.',
    'H-approx': '(rival of H-instr) the CE write is an approximate target plus an off-manifold residual.',
    'H-token': 'A CE editor always finds a write the decoder executes (e.g. naming the output token) without changing the state.',
    'H-ms': 'The readout is a weighted multi-scale vote over harmonic planes; the fundamental\'s share grows with the displacement.',
    'H-deep': 'Reading across tokens is not enough to compose binding edits.',
    'H-shortcut': 'Unrolled CE training succeeds only inside its horizon or still writes instructions.',
    'H-latent': 'The latent dynamics plus the locked readout predict each chain\'s outcome, clearly better than the step-1 rule.',
    'H-detector': 'A high step-1 disagreement $D$ identifies instruction writers, whose chains cannot compose.',
    'H-alloc': 'In the locked cells (rank $\\geq N-1$), keeping the fundamental repairs the full-sequence operator (fundamental-first fit FF-$r$ against RRR-$r$).',
    'H-readout': 'After decoupling, results still differ from the idealized prediction: the discrepancy is in the readout.',
    'H-general': 'The mechanisms hold on unseen templates.',
    'H-closure': 'A two-layer attention editor learns the two-hop pointer and composes past its horizon (v6 K2; superseded: not replicated in v7 (K5/K7)).',
    'H-unrepresentable': 'Even oracle routing does not compose binding past its horizon.',
    'H-inspan': 'The predictor over-estimates because the slot is not far enough along in its plane (under-written). Proposed reason; its replication was unstable.',
    'H-nofix': 'Adding margin and off-manifold checks does not fix the predictor.',
    'H-slow-decay': 'The binding editor decays slowly: median $R_{100} \\leq 0.50$.',
    'H-layer2-needed': 'Removing the second attention layer breaks the binding editor.',
    'H-natural': 'On natural sentences the slot operator composes and the instruction shortcut, freeze signatures and latent prediction hold.',
    'H-transfer': 'A slot operator fitted on templates transfers zero-shot to natural text.',
    'H-cancel': 'A global mean-difference steering vector cancels over a cycle and cannot take one step.',
    'H-state-aware': 'A readout-indexed mean difference composes.',
    'H-objective': 'Instruction writes come from the one-step objective, not from the editor family or its capacity.',
    'H-counter': 'CE-only unrolled editors learn a step counter and fail past the horizon.',
    'H-sufficient': 'Rotating the slot inside its harmonic planes alone composes.',
    'H-const-instr': 'A single constant vector takes one step from every state but cannot write the next state.',
    'H-const-weak': 'A single constant vector cannot take even one step.',
    'H-target-needed': 'Closure or inverse constraints without a target code do not produce state writes: one-way $\\Rk{2N} \\leq 0.20$.',
    'H-tokens': 'The extra rank a full-sequence operator needs is used by the context tokens (the slot-only fit composes at $N-1$).',
    'H-fund-first-real': 'At rank $N-1$ the full-sequence operator sacrifices the fundamental plane.',
    'H-label-state': '(rival of H-label-instr) Adding the target state\'s label, read by a frozen probe, to the CE objective yields state writes: one-way $\\Rk{2N} \\geq 0.90$ on both paths and $D \\leq 0.20$.',
    'H-label-instr': 'With the target state\'s label read by a frozen probe added to the CE objective, chains still do not compose (PC1: $R_2 \\leq 0.20$; PC-U4: one-way $\\Rk{2N} \\leq 0.20$).',
    'H-tradeoff': 'A target-free closure or inverse constraint gives only a trade-off over its weight $\\beta$: no $\\beta$ yields composing chains.',
    'H-tf-state': '(rival of H-tradeoff) Some weight $\\beta$ of a target-free constraint yields state writes.',
    'H-fit': 'A full-sequence operator at rank $N-1$ fails because its rank is spent fitting the context tokens: fitted on all tokens and applied to the slot it does not compose, fitted on the slot it does.',
    'H-apply': '(rival of H-fit) The full-sequence operator fits the slot but fails because it is applied to the context tokens.',
    'H-het-state': 'Editors of two different attributes, applied in alternation, compose over 24 steps ($R_{\\mathrm{het}}(24) \\geq 0.90$).',
    'H-het-instr': 'Instruction writers of two different attributes fail in alternation by the third step ($R_{\\mathrm{het}}(3) \\leq 0.20$).',
    'H-ds-same': 'The composition verdicts do not depend on greedy decoding: under beam 4, C1 still fails at step 2 and the editors that compose under greedy decoding still compose.',
    'H-dx-robust': 'The detection check $D$ separates decoder-trained editors from the others whichever readout of the edited state it uses.',
    'H-dr-state': 'An unrolled editor whose state target is the re-encoded greedy decode composes on both paths.',
    'H-ws-stay': 'Editors trained from a closed-form state write (RRR-16) keep composing: at least 2 seeds with one-way plus, one-way minus and alternating $\\Rk{2N} \\geq 0.90$.',
    'H-ws-leave': '(rival of H-ws-stay) Editors trained from a closed-form state write leave it: at least 2 seeds with one-way plus $\\Rk{2N} \\leq 0.20$.',
    'H-screen-catch': 'The latent readout, simulated along the minus path, flags the state-supervised seed-cells whose decoded minus chain fails: at least 80\\% of them predicted below 0.90 and at least 80\\% of the composing ones predicted at or above 0.90.',
    'H-screen-miss': '(rival of H-screen-catch) At least half of the seed-cells whose decoded minus chain fails are predicted to compose.',
    'H-dxp-flag': 'A readout $x$ of the edited state flags the label-target (PC) cells: $D_x \\geq 0.5$ in at least 16 of the 18 cells.',
    'H-dxp-miss': '(rival of H-dxp-flag) The readout misses them: $D_x \\geq 0.5$ in at most 9 of the 18 cells.',
    'H-cons2-state': 'Editors of two attributes applied in alternation still decode correctly after 48 steps (24 per attribute): $R_{48} \\geq 0.90$.',
    'H-cons2-fail': '(rival of H-cons2-state) The alternating chain fails: $R_{48} \\leq 0.20$.',
    'H-read-ok': 'A frozen downstream reader still reads both attributes of the edited state at step 48 (accuracy $\\geq 0.90$ for each).',
    'H-read-drift': '(rival of H-read-ok) The reader falls below 0.90 on at least one attribute at step 48.',
    'H-au-alt': 'C3-U4 trained on chains as long as the test composes on alternating chains: at least 2 seeds with alternating $\\Rk{2N} \\geq 0.90$.',
    'H-au-noalt': '(rival of H-au-alt) Trained on chains as long as the test, C3-U4 still does not compose on alternating chains: at least 2 seeds with alternating $\\Rk{2N} \\leq 0.50$.',
    'H-alt4N-holds': 'Units that compose on alternating chains to $2N$ hold to $4N$: at least 90\\% of them with $\\Rk{4N} \\geq 0.90$.',
    'H-alt4N-fails': '(rival of H-alt4N-holds) Fewer than 70\\% of the units that compose on alternating chains to $2N$ still have $\\Rk{4N} \\geq 0.90$.',
    'H-exact-holds': 'The slot step of rank $N-1$ (S-RRR) is exact: every one-way unit keeps $\\Rk{10N} \\geq 0.90$.',
    'H-exact-fails': '(rival of H-exact-holds) At least 3 of the 16 S-RRR one-way units fall below $\\Rk{10N} = 0.90$.',
    # round 20 B60: the fifteenth round
    'H-slot-instr': 'Restricted to the slot, the decoder objective (C1-slot) still writes an instruction: at least 2 seeds with $\\Rk{2} \\leq 0.10$ on both one-way paths and $D \\geq 0.5$.',
    'H-slot-state': '(rival of H-slot-instr) Restricted to the slot, the decoder objective writes the state: at least 2 seeds with $\\Rk{2N} \\geq 0.90$ on both one-way paths and $D \\leq 0.2$.',
    'H-ssl-oneway': 'The state target restricted to the slot (C3-U4-slot) keeps both one-way chains: at least 2 seeds with $\\Rk{2N} \\geq 0.90$ on plus and on minus.',
    'H-ssl-oneway-fails': '(rival of H-ssl-oneway) At least 2 seeds with $\\Rk{2N} \\leq 0.50$ on at least one one-way path.',
    'H-ssl-alt': 'C3-U4-slot also composes on alternating chains: at least 2 seeds with alternating $\\Rk{2N} \\geq 0.90$.',
    'H-ssl-noalt': '(rival of H-ssl-alt) At least 2 seeds with alternating $\\Rk{2N} \\leq 0.50$.',
    # round 21 B65: the sixteenth round
    'H-ssp-oneway': 'The slot-only state editor with its update projected onto the span of the clean codes (SS-P) keeps both one-way chains: at least 2 seeds with $\\Rk{2N} \\geq 0.90$ on plus and on minus.',
    'H-ssp-oneway-fails': '(rival of H-ssp-oneway) At least 2 seeds with $\\Rk{2N} \\leq 0.50$ on at least one one-way path.',
    'H-ssp-alt': 'SS-P also composes on alternating chains: at least 2 seeds with alternating $\\Rk{2N} \\geq 0.90$.',
    'H-ssp-noalt': '(rival of H-ssp-alt) At least 2 seeds with alternating $\\Rk{2N} \\leq 0.50$.',
    # round 30 v1: the seventeenth and eighteenth rounds
    'H-P-none': 'The decoder-trained editor confined to a subspace does not learn the first step: $R_1 < 0.50$ on both one-way paths in at least 2 of 3 seeds.',
    'H-state': 'In the two-by-two design the state target raises $J_{2N}$ at both horizons (a positive effect: seed mean at least 0.20, two-level interval above 0, positive in 2 of 3 seeds), whatever the effect of unrolling.',
}


def tex(s):
    s = str(s).replace('\\', '/').replace('_', '\\_').replace('&', '\\&').replace('%', '\\%').replace('#', '\\#').replace('{', '\\{').replace('}', '\\}')
    return s.replace('>=', '$\\geq$').replace('<=', '$\\leq$').replace('~', '$\\sim$').replace('^', '\\^{}')


def git_date(h):
    return subprocess.run(['git', '-C', str(REPO), 'show', '-s', '--format=%cs', h], capture_output=True, text=True, check=True).stdout.strip()


def rounds():
    L = ['% generated by paper/scripts/appendix_tables.py; do not edit', '\\begin{tabular}{llp{0.62\\linewidth}}', '\\toprule round & lock date & units \\\\ \\midrule']
    for r, d in ROUNDS:
        h = read(f'experiments/{d}/protocol_lock.json')['lock_commit']; L.append(f'{r} & {git_date(h)} & {UNITS[r]} \\\\')
    L += ['\\bottomrule', '\\end{tabular}']; return L


def hypotheses():
    rows = json.loads((PAPER / 'generated/predictions_all.json').read_text()); won = {}
    for x in rows:
        if x['outcome'] not in ('decided', 'confirmed'): continue
        for h in re.findall(r'H-[A-Za-z0-9\-]+', str(x['verdict'])): won.setdefault(h, set()).add(x['round'])
    missing = sorted(set(won) - set(MEANING)); assert not missing, missing
    L = ['% generated by paper/scripts/appendix_tables.py; do not edit', '\\begin{longtable}{lp{0.10\\linewidth}p{0.62\\linewidth}}',
         '\\caption{Hypothesis codes that won a locked decision (named in the verdicts of Table~\\ref{tab:predictions-all}), the rounds in which they won, and their meaning. Rival hypotheses are named in Table~\\ref{tab:thresholds}.}\\label{tab:hypotheses} \\\\',
         '\\toprule code & rounds & meaning \\\\ \\midrule \\endfirsthead', '\\toprule code & rounds & meaning \\\\ \\midrule \\endhead']
    for h in sorted(won, key=lambda h: (min(int(r[1:]) for r in won[h]), h)):
        L.append(f"{h} & {', '.join(sorted(won[h], key=lambda r: int(r[1:])))} & {MEANING[h]} \\\\")
    L += ['\\bottomrule', '\\end{longtable}']; return L


V12_RULES = ('G12_0', 'WS_admission', 'WS', 'MP', 'DXP', 'CONS2')   # v12 protocol.json: the locked rules (budget and interval rules are general)
V13_RULES = ('G13_0', 'WS_admission', 'WS', 'WSS', 'LC')   # round 14 B45: v13 protocol.json, the locked tests (RC is descriptive; budget, run order, intervals general)
V14_RULES = ('G14_0', 'admission', 'AU', 'WL2-ws', 'LC2a', 'LC2b')   # round 19 B54: v14 protocol.json, the locked tests (WL2-id, LC2c, DRE, SM descriptive)
V15_RULES = ('G15-0', 'admission', 'SL', 'SS-oneway', 'SS-alt', 'DO')   # round 20 B60: v15 protocol.json (hypotheses and admission; controls and Gemma 2 descriptive)
V16_RULES = ('G16-0', 'SS-P-oneway', 'SS-P-alt', 'DO-M', 'DO-Q')   # round 21 B65: v16 protocol.json (hypotheses; no admission block in the protocol)
RULES = {'v12': V12_RULES, 'v13': V13_RULES, 'v14': V14_RULES, 'v15': V15_RULES, 'v16': V16_RULES}


def thresholds():
    L = ['% generated by paper/scripts/appendix_tables.py; do not edit', '\\begin{longtable}{lp{0.09\\linewidth}p{0.72\\linewidth}}',
         '\\caption{Every locked prediction with its threshold and decision rule, as written into each round\'s protocol at the lock, rendered in English (symbols in Table~\\ref{tab:glossary}). The table covers rounds v1--v16; for v17--v20 the locked rules are given with their results in Appendices~\\ref{app:v17}, \\ref{app:v18}, \\ref{app:v19} and~\\ref{app:v20}, respectively, which also state each test\'s sampling units, its reuse of data and editors, and its decision rule.}\\label{tab:thresholds} \\\\',
         '\\toprule round & id & locked rule \\\\ \\midrule \\endfirsthead', '\\toprule round & id & locked rule \\\\ \\midrule \\endhead']
    n = 0
    for r, d in ROUNDS:
        if r in ('v17', 'v18', 'v19', 'v20'): continue   # these rounds' locked rules are given in their own appendix sections (app:v17 to app:v20; caption, paper v7)
        pr = read(f'experiments/{d}/protocol.json')
        if r == 'v15': items = [(k, pr['admission'] if k == 'admission' else pr['hypotheses'][k]) for k in RULES[r]]   # v15: no thresholds summary; the hypotheses block
        elif r == 'v16': items = [(k, pr['hypotheses'][k]) for k in RULES[r]]   # round 21 B65: v16, the hypotheses block
        else: items = pr['predictions'].items() if 'predictions' in pr else ((k, v) for k, v in pr['thresholds'].items() if k in RULES[r])   # v12, v13: thresholds summary
        for k, v in items:
            assert (r, k) in LOCKED_EN, f'no English rendering of the locked rule {r}/{k} (locked_en.py)'
            txt = LOCKED_EN[r, k]
            kid = tex(k).replace('\\_', '\\_\\allowbreak{}'); L.append(f'{r} & {kid} & {txt} \\\\'); n += 1
        L.append('\\addlinespace')
    L += ['\\bottomrule', '\\end{longtable}']; return L, n

def proto_files(d):
    """round 30 v1: protocol.json, or (rounds 17 and 18) the unit protocol files protocol_<unit>.json."""
    if (REPO / f'experiments/{d}/protocol.json').exists(): return ['protocol.json']
    return sorted(p.name for p in (REPO / f'experiments/{d}').glob('protocol_*.json') if p.name != 'protocol_lock.json')



def supplement_hashes():
    """LEAD_ROUND7 B2 / B17: the supplementary list of every round's protocol and lock file with its SHA-256 (no author information, no git
    objects; the files are identified by round label and file name): the original file (as locked), the file with local paths replaced by
    <ROOT> (B17 i, approved), and for the lock file the variant without lock_commit (B17 ii, if the repository is not private in review)."""
    from supplement_anon import variants
    L = ['# Protocol and lock files of every locked round (SHA-256)', '',
         'Generated by paper/scripts/appendix_tables.py. Each round froze its predictions, thresholds and decision rules in `protocol.json`',
         'and recorded the lock in `protocol_lock.json`; the supplementary material contains both files of every round under',
         '`rounds/<round>/`. The hashes below identify the files byte for byte. *original*: the file as locked (its hash is the one the',
         'lock recorded); *`<ROOT>`*: local absolute paths replaced by `<ROOT>` (reversible; see `anonymisation.md`); *no lock_commit*: the',
         'lock file without its `lock_commit` field, used if the repository is not private during review (the authors decide).', '',
         '| round | lock date | file | SHA-256 original | SHA-256 `<ROOT>` | SHA-256 `<ROOT>`, no lock_commit |', '| --- | --- | --- | --- | --- | --- |']
    for r, d in ROUNDS:
        ld = git_date(read(f'experiments/{d}/protocol_lock.json')['lock_commit'])
        for fn in proto_files(d) + ['protocol_lock.json']:
            v, _ = variants(f'experiments/{d}/{fn}'); same = v['root'] == v['original']
            L.append(f"| {r} | {ld} | `rounds/{r}/{fn}` | `{v['original']}` | {'same' if same else '`' + v['root'] + '`'} | {('`' + v['root_no_lock_commit'] + '`') if 'root_no_lock_commit' in v else '--'} |")
    return L


def main():
    require_slurm(); out = PAPER / 'generated/tables'
    (PAPER / 'generated/supplement').mkdir(parents=True, exist_ok=True); (PAPER / 'generated/supplement/protocol_sha256.md').write_text('\n'.join(supplement_hashes()) + '\n')
    (out / 'rounds.tex').write_text('\n'.join(rounds()) + '\n'); (out / 'hypotheses.tex').write_text('\n'.join(hypotheses()) + '\n')
    th, n = thresholds(); (out / 'thresholds.tex').write_text('\n'.join(th) + '\n'); print('thresholds', n, flush=True)
    m = out / 'manifest.json'; man = json.loads(m.read_text()) if m.exists() else {}
    man['appendix_tables'] = dict(script='paper/scripts/appendix_tables.py', inputs={f'experiments/{d}/{fn}': sha(f'experiments/{d}/{fn}') for _, d in ROUNDS for fn in proto_files(d)}); m.write_text(json.dumps(man, indent=1))


if __name__ == '__main__':
    main()
