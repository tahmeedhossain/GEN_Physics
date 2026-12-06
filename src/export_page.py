"""
export_page.py -- writes out/page/data.json for the explorer page from engine.run results.
Usage: python3 export_page.py
"""
import os, json, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_dsl, engine

BRANCH_ORDER = ['MECH', 'CONT', 'NLD', 'THERMO', 'STAT', 'EM', 'OPT', 'SR', 'GR', 'QM', 'AMO', 'NUC', 'HEP', 'CMP',
                'SOFT', 'PLASMA', 'ASTRO', 'COSMO', 'GEO', 'QG', 'QIF', 'STRUCT', 'METRO', 'ABS']


def build(R, res):
    N = R.N
    node_rule = {}
    for ev in res['events']:
        if ev['itype'] == 'node':
            node_rule[ev['src']] = (ev['rule'], ev['guard'], ev['detail'])
    nodes = []
    for i, n in N.items():
        r, g, d = node_rule.get(i, (None, None, ''))
        nodes.append([i, n['layer'], n['tier'], n['title'], n['year'], 1 if n.get('approx') else 0, n['branch'], n['kind'],
                      '; '.join(n.get('refs') or []), r, g, d,
                      R.active_y.get(i), R.restricted_y.get(i), R.retired_y.get(i)])
    edges = []
    for e in R.E:
        extra = e.get('status') or e.get('op') or e.get('mode') or e.get('ptype') or e.get('role') or ''
        note = e.get('note') or e.get('reason') or e.get('ref') or ''
        if e['kind'] == 'conf' and e.get('resolved'):
            note = (note + ' | resolved by ' + e['resolved'] + (' in ' + str(e.get('resolved_year')) if e.get('resolved_year') else '')).strip(' |')
        edges.append([e['kind'], e['src'], e.get('tgt'), e['_y'], e.get('_rule'), e.get('_guard'), extra,
                      1 if e.get('pred') else 0, note, e['where'], e.get('_known')])
    tests = [[ev['year'], ev['rule'], ev['guard'], ev['src'], ev['tgt'], ev['detail']]
             for ev in res['events'] if ev['itype'] == 'derived']
    keys = ['year', 'O0', 'M0', 'S0', 'O1', 'M1', 'S1', 'M2', 'M3', 'edges', 'observed', 'full', 'partial', 'fail_only', 'none',
            'closure', 'models_proposed', 'models_active', 'models_restricted', 'models_retired', 'open_conf', 'open_pred',
            'T1', 'T0_covered', 'compression']
    metrics = {k: [r[k] for r in res['metrics']] for k in keys}
    branches = []
    for b in BRANCH_ORDER:
        if b in R.net.branches:
            branches.append([b, R.net.branches[b]])
    inv = res['invariants']
    invs = {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in inv.items()}
    invs['I5_golden_rule_ok'] = sum(1 for x in inv['I5_golden_rule'] if x[3])
    phase_of = {r: v[1] for r, v in engine.RULES.items()}
    data = dict(
        meta=dict(nodes=len(N), edges=len(R.E), events=len(res['events']), generated='2026-12-06',
                  layers=dict(Counter(f"{n['layer']}{n['tier']}" for n in N.values()))),
        branches=branches, nodes=nodes, edges=edges, tests=tests, metrics=metrics,
        rules=res['rules'], phases=engine.PHASES, phase_of=phase_of,
        census={k: v for k, v in res['census'].items()},
        discovery=res['disc'], invariants=invs,
        motivation_gaps=inv['I7_models_without_recorded_motivation'],
        golden_rule=inv['I5_golden_rule'])
    return data


def main():
    R, res = engine.run(os.path.join(HERE, '..', 'data'), os.path.join(HERE, '..', 'out'))
    out = os.path.join(HERE, '..', 'out', 'page')
    os.makedirs(out, exist_ok=True)
    data = build(R, res)
    with open(os.path.join(out, 'data.json'), 'w') as f:
        json.dump(data, f, separators=(',', ':'), default=str)
    return data


if __name__ == '__main__':
    main()
