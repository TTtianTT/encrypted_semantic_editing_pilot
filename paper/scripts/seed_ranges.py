"""Round 15 (LEAD_ROUND14 B49): per-seed ranges of the trained-editor rows that pool several seeds, for Table 1 (tab:table1 and its
continuation tab:table1-more, paper/scripts/table1.py) and Table 2 (tab:instr and its continuation, paper/scripts/v10_tables.py).

A 'seed' is one trained editor: for Table 1 one seed of the row's editor (the per-seed values st.json and c3u4_minus_v5.json store, the
row's measure and path); for Table 2 one (cell, seed), i.e. one editor trained on one domain, whose value is its one-way R_2N averaged
over the paths the row pools (plus only for the ninth-round editors, plus and minus for the tenth-round ones; R_6 for ORD-C1), records
selected exactly as v10_tables.instr selects them (TF: admitted seeds only). Rows with one seed get no range ('--' in the tables).

Used by build_claims.py (derived values -> macros in claims.yaml, META) and, through the ledger, by the two table scripts.
"""
from common import read

ST = 'experiments/composability_mechanisms_v9/results/st.json'
C3M = 'paper/generated/c3u4_minus_v5.json'
D9, D10 = 'experiments/composability_mechanisms_v8', 'experiments/composability_mechanisms_v9'
P9, P10 = f'{D9}/results/predictions.json', f'{D10}/results/predictions.json'
DOM = ('weekday', 'month')
BB = ('bart', 't5')
TAB1_KEYS = ('C1_R1', 'C1_R2N', 'C1U4_R2N', 'C3U4_R2N', 'C3U4_minus_R2N', 'LoReFTC1_R2', 'nat_C1_R2', 'bind_R30', 'bind_R100')
INSTR_KEYS = ('C1', 'CV', 'CVbest', 'LoReFTC1', 'FullC1', 'MLPC1', 'TFcyc', 'TFinv', 'TFcycU', 'ORDC1')
TAG = {'C1_R1': 'COneROne', 'C1_R2N': 'COneRTwoN', 'C1U4_R2N': 'COneUFourRTwoN', 'C3U4_R2N': 'CThreeUFourRTwoN', 'C3U4_minus_R2N': 'CThreeUFourMinus',
       'LoReFTC1_R2': 'LoReFTRTwo', 'nat_C1_R2': 'NatCOneRTwo', 'bind_R30': 'BindRThirty', 'bind_R100': 'BindRHundred',
       'C1': 'COne', 'CV': 'CV', 'CVbest': 'CVbest', 'LoReFTC1': 'LoReFT', 'FullC1': 'Full', 'MLPC1': 'MLP', 'TFcyc': 'TFcyc', 'TFinv': 'TFinv',
       'TFcycU': 'TFcycU', 'ORDC1': 'ORD'}
BBT = {'bart': 'Bart', 't5': 'Tfive'}


def tab1_seeds(bb, key):
    if key == 'C3U4_minus_R2N':
        r = read(C3M)['rows'].get(bb); return r['seed_values'] if r else None
    x = read(ST).get(bb, {}).get(key); return x.get('seed_values') if x else None


def instr_seeds(bb, key):
    """One value per (cell, seed) editor, as described in the module docstring."""
    p9, p10 = read(P9)['B'], read(P10)
    def v9(get):
        return [x['R2N'] for d in DOM if d in p9[bb] for s, x in get(p9[bb][d]).items()]
    def v10(unit, pick):
        out = []
        for k, v in p10[unit].items():
            if not k.startswith(bb + '/') or not pick(k): continue
            for s, x in v['seeds'].items():
                if unit == 'TF' and not x['admitted']: continue
                out.append((x['R2N'] + x.get('R2N_minus', x.get('R2N'))) / 2)
        return out
    if key == 'C1': return v9(lambda c: c.get('S', {}).get('C1', {}).get('seeds', {}))
    if key == 'LoReFTC1': return v9(lambda c: c['B2']['LoReFTC1']['seeds'])
    if key == 'FullC1': return v9(lambda c: c['B3']['seeds']['FullC1'])
    if key == 'MLPC1': return v9(lambda c: c['B3']['seeds']['MLPC1'])
    if key == 'CV': return v10('CV', lambda k: not k.endswith('CVst'))
    if key == 'CVbest': return v10('CVbest', lambda k: True)
    if key in ('TFcyc', 'TFinv', 'TFcycU'): return v10('TF', lambda k: k.endswith('/' + key))
    if key == 'ORDC1': return [(r['R6_plus'] + r['R6_minus']) / 2 for r in p10['ORD'][bb]['ORDC1']['seeds'].values()]
    raise KeyError(key)


def seed_range(vals):
    """(min, max) over the seeds, or None for fewer than two seeds."""
    return (min(vals), max(vals)) if vals and len(vals) >= 2 else None


def macro(table, key, bb, end):
    return f"CLseed{'TabOne' if table == 1 else 'TabTwo'}{TAG[key]}{BBT[bb]}{end}"


def entries():
    """[(macro, value, sources)] for every row and backbone with at least two seeds (end Lo / Hi)."""
    out = []
    for table, keys, fn, src in ((1, TAB1_KEYS, tab1_seeds, [ST, C3M]), (2, INSTR_KEYS, instr_seeds, [P9, P10])):
        for key in keys:
            for bb in BB:
                r = seed_range(fn(bb, key))
                if r: out += [(macro(table, key, bb, 'Lo'), r[0], src), (macro(table, key, bb, 'Hi'), r[1], src)]
    return out
