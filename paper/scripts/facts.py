"""Fact table (CPU; INTEGRATION_v10 section 6): paper/FACTS.md, one section per claim of claims.yaml (CL1-CL37, THEORY, META last), built
from the ledger (claims.yaml, claim_map notes), the predictions table (generated/predictions_all.json) and the v10 DR table. Every value is
written as "`\\macro` = value" and is checked against generated/numbers.tex by paper/check.py (step 5). The scope and relation lines are
written by hand below and contain no numbers."""
import re
import yaml
from common import *

SCOPE = {  # cell set of each claim (no numbers; n per cell comes from the ST macros where they exist)
    'CL1': 'v1 C1 (domains x seeds); v2 G2-0 (five v1 domains); v5 G5-0 (ten single-template (backbone, domain) combinations); v5 L (BART C1v1 cells, one-way paths); ST: v5 L month, both backbones.',
    'CL2': 'v2 M1-M3 (write cosines and probes over the v1 domains); v5 L3b (all CE cells).',
    'CL2b': 'v4 P5 transplant (BART weekday, month, compass, egoside, daysago; T5Gemma).',
    'CL3': 'v4 U1, U1b, U2 (BART, three domains); v5 L4 (T5Gemma month); ST: v5 L month C1-U4.',
    'CL4': 'v5 L4 (T5Gemma month C3-U4); v6 C exploratory (training length); ST: v5 L month C3-U4, both backbones.',
    'CL5': 'v2 R1-R2 and v3 HS1-HS3 (cyclic domains); v4 V1-V2a (domains with N >= 7 x both backbones); v8 N4 (natural text) and G3 (9B-9B); ST: v5 L month F{1}.',
    'CL6': 'v3 HV1, v4 V4 (conflict conditions, both backbones).',
    'CL7': 'v8 G4 (9B-9B weekday and month); v3 (7 exploratory cells) and v4 V0 (new domains).',
    'CL8': 'v5 L1, L2 (state-supervised cells per backbone); v8 N5 (natural text), G5 (9B-9B); ST: v5 L, all non-CE cells per backbone.',
    'CL8b': 'v6 P1a post-hoc (exploratory).',
    'CL9': 'v5 L3a-L3c (all trained editor cells); v8 G5; ST: v5 L3 extreme cells (exact Clopper-Pearson over the 160 worlds of the cell).',
    'CL10': 'v5 F / Q16 (T5Gemma rank-deficient cells).',
    'CL11': 'v2 A1-A3, Q1 (scrambled cycles).',
    'CL12': 'v4 V2b, v5 D1-D2 (idealized vs observed classes).',
    'CL13': 'v5 B, v6 K, v7 K (bind3, name3, bind3fix; BART); ST: v7 K bind3, 8 seeds pooled.',
    'CL14': 'v6 M (held-out templates, multi-template domains); ST: v6 M1 month-mt.',
    'CL15': 'v6 CT, v7 R, U, Q21 and post-hoc P (predictor errors).',
    'CL16': 'v7 A1-A3 (four (backbone, domain) combinations on held-out templates); v8 E1 exploratory.',
    'CL17': 'v8 N (WikiText month sentences, confirm8, both backbones); ST: month-nat.',
    'CL18': 'v8 G (T5Gemma 9B-9B weekday and month); ST: per domain.',
    'CL19': 'v8 D (Gemma 2 2B month; exploratory).',
    'CL20': 'v9 B1a-B1c (both backbones x weekday, month); ST: month.',
    'CL21': 'v9 B2, B3 (both backbones x weekday, month); ST: month LoReFT-C1.',
    'CL22': 'v9 B4 (decided on BART weekday only; other combinations descriptive).',
    'CL23': 'v9 B5 (descriptive), P9b (exploratory).',
    'CL24': 'v9 S (BART weekday, BART month, T5Gemma month; five new seeds plus three earlier); ST: per combination, the five new seeds.',
    'CL25': 'v9 DO (Gemma 2 2B weekday); ST: same cells.',
    'CL26': 'v9 P9a, P9d (exploratory).',
    'CL27': 'v9 P9c (exploratory).',
    'CL28': 'v9 B6 (reference, month, both backbones).',
    'CL29': 'v10 CV-best: both backbones x weekday, month (4 cells x 3 seeds, both one-way paths); CV with the C1 setting: same cells x placements CVc1, CVslot; CVst descriptive.',
    'CL30': 'v10 TF: objectives TFcyc, TFinv, TFcycU x both backbones x weekday, month; judged cells are those with an admitted seed; admitted seeds only.',
    'CL31': 'v10 RK: both backbones x weekday, month, hour, compass8 (8 combinations); judged only where RK-full r* > N - 1 (5 combinations).',
    'CL32': 'v10 RK_fund: the judged RK combinations.',
    'CL33': 'v10 ORD: number words one to twelve, both backbones, seeds 50-52, plus and minus paths (6 steps).',
    'CL34': 'v10 PB: v5 L state cells per backbone, v8 natural text per backbone, v8 9B-9B (five populations).',
    'CL35': 'v10 HP: one-way plus chains, confirm7, weekday and month, both backbones; s_k and CV-best added after the lock.',
    'CL36': 'v10 DA: all v10 cells with a decoded D and R_2N.',
    'CL37': 'v10 DR: the locked conditions of v1-v9 removed, demoted or made descriptive.',
    'THEORY': 'v7 T (numerical checks of propositions 1-4).',
    'META': 'Run ledgers of all rounds; v3 audit.',
}
RELATION = {
    'CL1': 'Foundation for CL2, CL3, CL9; extended to steering and other editor families by CL20, CL21, CL29, CL30.',
    'CL2': 'Mechanism behind CL1; replicated on natural text (CL17), at 9B-9B (CL18), decoder-only (CL25); extended to constant vectors (CL29), target-free objectives (CL30) and a non-cyclic attribute (CL33).',
    'CL2b': 'Refines CL2 (what the instruction is).',
    'CL3': 'CL22 extends it to longer and random horizons; TFcycU in CL30 shows the same counter with a closure term.',
    'CL4': 'Counterpart of CL2/CL3; replicated in CL18, CL24, CL25, CL33 (C3-U4).',
    'CL5': 'Proposition 1; CL31 shows the threshold is exact on the slot; CL10 and CL32 concern which plane a rank-limited fit drops.',
    'CL6': 'Readout model used by CL8 and CL12.',
    'CL7': 'Spectral premise of CL10 and CL32.',
    'CL8': 'CL34 compares the readout with six other predictors; CL15 and CL27 analyse its errors and gain.',
    'CL8b': 'Related to CL34 (equal-weight readout as a baseline).',
    'CL9': 'CL36 evaluates D as a criterion on v10 cells.',
    'CL10': 'CL32 confirms the fundamental-first sacrifice for full-sequence fits at N - 1.',
    'CL11': 'Scope condition for CL5.',
    'CL12': 'Motivates the simulated predictor of CL8.',
    'CL13': 'Binding is outside the slot-code mechanism of CL5-CL8.',
    'CL14': 'Generalisation of CL4/CL5/CL8 to unseen templates (partial).',
    'CL15': 'Error analysis of CL8.',
    'CL16': 'Explanation attempt for alternating-chain behaviour (proposition 4).',
    'CL17': 'Replicates CL2, CL5, CL8 on natural text.',
    'CL18': 'Replicates CL2, CL4, CL5, CL7, CL8 at 9B-9B; CL5 lower side fails on month.',
    'CL19': 'Exploratory precursor of CL25.',
    'CL20': 'CL29 extends the constant steering vector to an optimised constant vector.',
    'CL21': 'CL29 and CL30 extend "the objective, not the family" to constant vectors and target-free objectives.',
    'CL22': 'Extends CL3.',
    'CL23': 'Related to CL35 (composing editors stay close to the code on every plane).',
    'CL24': 'Seed robustness of CL2 and CL4.',
    'CL25': 'Decoder-only replication of CL2, CL4, CL5, CL7, CL8.',
    'CL26': 'Write geometry behind CL2; CL35 s_k adds the distance to the source code along chains.',
    'CL27': 'Superseded in scope by CL34 (seven predictors, five populations).',
    'CL28': 'Reference for all chain results.',
    'CL29': 'Extends CL20 from mean-difference vectors to an optimised constant vector; same phenomenon as CL2.',
    'CL30': 'Shows that the constraints of an algebra without a target code do not yield state writes; complements CL4 (state supervision does).',
    'CL31': 'Refines CL5: the threshold is exact on the slot; the extra rank of full-sequence fits goes to context tokens.',
    'CL32': 'Confirmatory counterpart of CL10 and CL7 for full-sequence fits.',
    'CL33': 'Extends CL2 and CL4 to a non-cyclic attribute.',
    'CL34': 'Re-evaluates CL8 against baselines.',
    'CL35': 'Descriptive support for CL4/CL23 (composing editors keep the code) and CL29/CL30 (instruction writers leave the slot at or drift from the source).',
    'CL36': 'Evaluates CL9.',
    'CL37': 'Accounting for the predictions table (Appendix A).',
    'THEORY': 'Numerical checks for the propositions behind CL5, CL7, CL10, CL16.',
    'META': 'Bookkeeping.',
}
DR_CLAIM = {'U1': ['CL15'], 'U2': ['CL15'], 'K8': ['CL13'], 'N2': ['CL17'], 'N4/': ['CL5', 'CL17'], 'G3/': ['CL5', 'CL18'], 'B5': ['CL23'], 'B4': ['CL22'], 'LoReFT': ['CL21']}


def main():
    require_slurm()
    claims = yaml.safe_load((PAPER / 'claims.yaml').read_text())['claims']; rows = json.loads((PAPER / 'generated/predictions_all.json').read_text())
    dr = read('experiments/composability_mechanisms_v9/results/dr.json')['conditions']
    def resolve(pid):
        r, name = pid.split('/', 1); cand = [x for x in rows if x['round'] == r and (lambda i: i == name or i.endswith('/' + name) or i.startswith(name + '/') or '/' + name + '/' in i)(x['id'].split(' ')[0])]
        return min(cand, key=lambda x: len(x['id'])) if cand else None
    order = [c for c in claims if c['id'] not in ('META', 'THEORY')] + [c for c in claims if c['id'] == 'THEORY'] + [c for c in claims if c['id'] == 'META']
    L = ['# FACTS: per-claim fact table (generated by paper/scripts/facts.py; do not edit by hand)', '',
         'Source: the claim ledger (claims.yaml, built from claim_map.yaml by build_claims.py), the predictions table and the v10 results.',
         'Every value is written as a macro name in backticks, an equals sign and the value; it equals the macro in generated/numbers.tex (checked by check.py, step 5).',
         'ST families: `\\XVal` (point value, pooled over worlds and seeds), `\\XN` (world x seed records), `\\XLo` / `\\XHi` (95% world-cluster',
         'bootstrap); cross-cell ranges `\\XMin` / `\\XMax` / `\\XCells`. Values marked "post-lock" were added after the v10 lock (descriptive).', 'Verdict strings in parentheses are quoted from the predictions table; numbers inside ledger notes are quoted from the ledger.', '']
    for c in order:
        nums = {n['macro']: n for n in c['numbers']}; done = set()
        L += [f"## {c['id']}", '', f"1. **Statement.** {c['en']}", f"2. **Status.** {c['nature']}"]
        sup = [(p, resolve(p)) for p in c['predictions']]; cou = [(p, resolve(p)) for p in c['counter_predictions']]
        if sup: L.append('   - Supporting predictions: ' + '; '.join(f"{p} ({x['outcome']}{', ' + str(x['verdict']) if x['outcome'] in ('decided', 'mixed') else ''})" for p, x in sup))
        if c.get('exploratory_sources'): L.append('   - Exploratory or descriptive sources: ' + '; '.join(map(str, c['exploratory_sources'])))
        st_n = [f"`\\{m}` = {nums[m]['text']}" for m in nums if m.endswith('N') and m[:-1] + 'Val' in nums]
        L.append(f"3. **Cells and n.** {SCOPE.get(c['id'], '')}" + (' n per ST cell: ' + '; '.join(st_n) if st_n else ''))
        L.append('4. **Key numbers.**')
        for m, n in nums.items():
            if m in done: continue
            base = m[:-3] if m.endswith('Val') else None
            if base and all(base + s in nums for s in ('N', 'Lo', 'Hi')):
                L.append(f"   - `\\{m}` = {n['text']} (n: `\\{base}N` = {nums[base + 'N']['text']}; 95% CI [`\\{base}Lo` = {nums[base + 'Lo']['text']}, `\\{base}Hi` = {nums[base + 'Hi']['text']}])"
                         + (f" — {n['note']}" if n.get('note') else '')); done |= {m, base + 'N', base + 'Lo', base + 'Hi'}; continue
            if m.endswith(('N', 'Lo', 'Hi')) and any(m == b + s and b + 'Val' in nums for b in [m[:-1], m[:-2]] for s in ('N', 'Lo', 'Hi')): continue
            L.append(f"   - `\\{m}` = {n['text']}" + (f" — {n['note']}" if n.get('note') else '') + (' (post-lock)' if re.match(r'CLthirtyfive(Src|Chord|CVbest)', m) and 'post-lock' not in (n.get('note') or '') else '')); done.add(m)
        L.append('5. **Counter-predictions and failed predictions.** ' + ('; '.join(f"{p} ({x['outcome']}, {x['verdict']})" if x else f'{p} (not found)' for p, x in cou) if cou else 'none listed'))
        rem = [d for d in dr if any(k in d['id'] and c['id'] in v for k, v in DR_CLAIM.items())]
        notes = c.get('notes') or []
        L.append('6. **Removed or demoted conditions.** ' + ('; '.join(f"{d['round']} {d['id']} ({d['kind']}; observed value in the removed-conditions table; original rule: {({True: 'met', False: 'not met', None: 'not evaluable'})[d['meets_locked_threshold']]})" for d in rem) if rem else 'none'))
        allm = {n['macro']: n['text'] for cc in claims for n in cc['numbers']}
        if notes: L.append('   - Notes: ' + re.sub(r'\{(CL[A-Za-z]+)\}', lambda m: f'`\\{m.group(1)}` = {allm[m.group(1)]}', ' '.join(notes)))
        L += [f"7. **Relations.** {RELATION.get(c['id'], '')}", '']
    (PAPER / 'FACTS.md').write_text('\n'.join(L) + '\n'); print('facts', len(order), 'claims', flush=True)


if __name__ == '__main__':
    main()
