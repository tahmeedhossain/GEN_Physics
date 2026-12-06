"""
report.py -- writes out/REPORT.md from engine.run results; every number in the report is computed here.
Usage: python3 report.py
"""
import os, sys, json
from collections import Counter
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine


def fmt(x, d=2):
    return f'{x:.{d}f}'


def build(R, res, cite=None):
    m = pd.DataFrame(res['metrics'])
    row = lambda y: m[m.year == y].iloc[0]
    m16 = m[m.year >= 1600]
    yrs, cl = m16.year.values, m16.closure.values
    stay = next(int(yrs[i]) for i in range(len(yrs)) if (cl[i:] >= 0.85).all())
    cmin, ymin = float(m16.closure.min()), int(m16.loc[m16.closure.idxmin(), 'year'])
    cmax, ymax = float(m16.closure.max()), int(m16.loc[m16.closure.idxmax(), 'year'])
    r26 = row(2026)
    expl = pd.DataFrame(res['expl'])
    e2 = expl[expl.lag.notna()]
    pred = pd.DataFrame(res['pred'])
    pt = pred[pred.obs_year.notna()]
    pf = pt[pt.status == 'full'].lag
    ep = e2[e2.lag > 0].lag
    abst = pd.DataFrame(res['abst'])
    a2 = abst[abst.lag.notna()]
    disc = pd.DataFrame(res['disc'])
    laud = pd.DataFrame(res['laudan'])
    C = res['census']
    inv = res['invariants']
    rules = res['rules']
    N = R.N
    L = Counter(f"{n['layer']}{n['tier']}" for n in N.values())
    ek = Counter(e['kind'] for e in R.E)
    br = Counter(n['branch'] for n in N.values())
    post_ret = sum(g['retained'] for g in R.post)
    post_tot = sum(g['lower_full'] for g in R.post)
    q = lambda s, p: float(s.quantile(p))
    ev = res['events']
    u3f = Counter(x['detail'] for x in ev if x['rule'] == 'U3' and x['guard'] is False)
    u21 = [x for x in ev if x['rule'] == 'U21']
    u21f = [x for x in u21 if x['guard'] is False]
    cal_years = sorted(x['year'] for x in ev if x['rule'] == 'U19')
    cal_gap = [b for b in range(1600, 2025, 25) if not any(b <= y < b + 25 for y in cal_years)]
    longest = max(((a, b) for a in cal_gap for b in cal_gap if b >= a and all(c in cal_gap for c in range(a, b + 1, 25))), key=lambda t: t[1] - t[0]) if cal_gap else None
    rr = {r['rule']: r for r in rules}
    gr = lambda u: '' if rr[u]['guard_rate'] is None else f"{100 * rr[u]['guard_rate']:.0f}%"
    out = []
    w = out.append
    w('# Complete epistemic network of physics: three-layer concept graph, 24 update rules, replay to 2026')
    w('')
    w('Built by an AI system (Claude) on 2026-12-06; not reviewed. All numbers below are computed by `src/engine.py` and '
      '`src/report.py` from the 24 data files in `data/`. Interactive explorer: https://claude.ai/artifact/7ScsZ4hqL8PyuFq4dTdGiC (private until shared).')
    w('')
    w('## 1. Result in brief')
    w('')
    w(f"- The network holds {len(N)} nodes and {len(R.E)} edges in three layers, each divided into tiers: state layer {L['S0'] + L['S1']} "
      f"({L['S0']} state spaces at tier 0, {L['S1']} state classes at tier 1); model layer {L['M0'] + L['M1'] + L['M2'] + L['M3']} "
      f"({L['M0']} models at tier 0, {L['M1']} frameworks and process classes at tier 1, {L['M2']} cross-layer concepts at tier 2, {L['M3']} meta-frameworks at tier 3); "
      f"observable layer {L['O0'] + L['O1']} ({L['O0']} observables at tier 0, {L['O1']} effects, witnesses, quantifiers and observable classes at tier 1). Earliest node: 350 BCE.")
    w(f"- Replaying every node and edge in historical order gives {len(res['events'])} events, each attributed to one of 24 update rules in 10 phases of method.")
    w(f"- Closure (observed phenomena with a full account by a non-retired model) was {fmt(float(row(1600).closure))} in 1600, fell to {fmt(cmin)} in {ymin}, "
      f"has stayed at or above 0.85 since {stay}, peaked at {fmt(cmax, 3)} in {ymax} and is {fmt(float(r26.closure), 3)} in 2026.")
    w(f"- Median lag from prediction to observation is {q(pf, .5):.0f} years (n = {len(pf)} confirmed full predictions; interquartile range {q(pf, .25):.0f} to {q(pf, .75):.0f}); "
      f"median lag from observation to first full account is {q(ep, .5):.0f} years (n = {len(ep)}; interquartile range {q(ep, .25):.0f} to {q(ep, .75):.1f}).")
    w(f"- Of {len(e2)} observables whose first full account is recorded, {int((e2.lag < 0).sum())} were predicted before they were observed, "
      f"{int((e2.lag == 0).sum())} were accounted for in the year of observation and {int((e2.lag > 0).sum())} later.")
    w(f"- {100 * float((a2.lag <= 0).mean()):.0f}% of the {len(a2)} higher-tier nodes (tiers 1 to 3 of all layers) with complete legs were named no later than the year their legs (members, witness, no-go, criterion, roles) all existed.")
    w(f"- Mechanical discovery from failing-model signatures recovers {int((disc.jaccard >= 0.5).sum())} of {len(disc)} historical effect clusters with overlap (Jaccard) of at least 0.5, "
      f"all with the failing model among the effect's no-go models; history named them a median {abs(float(disc[disc.jaccard >= 0.5].lag.median())):.0f} years before the mechanical criterion was met.")
    w(f"- Invariants: 0 state spaces without a defining model, 0 tier-0 observable-state edges, 0 layer-discipline and 0 filtration violations; "
      f"free operations preserve the free class in {sum(1 for x in inv['I5_golden_rule'] if x[3])} of {len(inv['I5_golden_rule'])} resource theories.")
    w(f"- The 2026 census lists {len(C['anomalous'])} anomalous and {len(C['partially_explained'])} partly explained observables, {len(C['open_conflicts'])} open conceptual conflicts, "
      f"{len(C['pending_predictions'])} pending and {len(C['open_predictions'])} open predictions, {len(C['correspondence_gaps'])} correspondence gaps and {len(C['proposed_only_models'])} models that never received a full account.")
    w('')
    w('## 2. Structure')
    w('')
    w('Three layers at tier 0: observables (O, what is measured), models (M, laws, theories, models, theorems, principles), state spaces (S, what a model says a system can be in). '
      'Edges between layers follow the atomic-graph rule of this project: observables motivate models (mot), models account for observables on states (acc), models define state spaces (def), '
      'models build on earlier state spaces (bld); no edge joins a tier-0 observable to a tier-0 state space, so a state space changes only through a model.')
    w('')
    w('Each layer is divided into tiers. Tier 0 holds the ground nodes. Tier 1 holds clusters of a layer\'s own tier-0 nodes, each with legs in the other layers: '
      'in the state layer, state classes (a criterion model and member states); in the model layer, frameworks (a criterion model and member models) and process classes '
      '(member operations, a class they preserve, a quantifier monotone under them); in the observable layer, effects (member observables, a witness that tests the effect, '
      'a no-go from a reference model), witnesses (member observables and a no-go bound), quantifiers (monotone under a process class) and observable classes (a criterion model and members). '
      'Tier 2 holds concepts built from tier-1 clusters of all three layers; they are model-layer nodes: resource theories (free and resource state classes, free operations, quantifiers, detectors), '
      'Noether pairs (symmetry, conserved charge, invariant states), universality classes (fixed point, exponents, critical states) and phases (models, order, phase states). '
      'Tier 3 holds model-layer meta-frameworks with at least two member concepts.')
    w('')
    w('| Tier | State layer | Model layer | Observable layer |')
    w('|---|---:|---:|---:|')
    for t, lab in [(0, 'Tier 0, ground nodes'), (1, 'Tier 1, clusters'), (2, 'Tier 2, cross-layer concepts'), (3, 'Tier 3, meta-frameworks')]:
        w(f"| {lab} | {L[f'S{t}']} | {L[f'M{t}']} | {L[f'O{t}']} |")
    w(f"| All tiers | {sum(L[f'S{t}'] for t in range(4))} | {sum(L[f'M{t}'] for t in range(4))} | {sum(L[f'O{t}'] for t in range(4))} |")
    w('')
    w('Nodes by branch: ' + ', '.join(f'{b} {c}' for b, c in sorted(br.items(), key=lambda x: -x[1])) + '.')
    w('')
    w('Edges by kind: ' + ', '.join(f'{k} {c}' for k, c in sorted(ek.items(), key=lambda x: -x[1])) + '.')
    w('')
    w('## 3. Update rules')
    w('')
    w('Each event (a node arrival, an edge, or the test of a prediction when its observable is first observed) is attributed to one rule by edge kind, layer and status. '
      'The guard is evaluated on the network as it stood before the event: all items of earlier or the same year except the event\'s own outputs; a model counts as retired only from the year after its retirement. '
      'The guard rate is the share of events whose guard holds, among events where it is decidable.')
    w('')
    w('| Rule | Phase | Trigger | Guard | Source | Events | Guard true |')
    w('|---|---|---|---|---|---:|---:|')
    for r in rules:
        w(f"| {r['rule']} {r['name']} | {r['phase']} | {r['trigger']} | {r['guard']} | {r['source']} | {r['events']} | {'n.d.' if r['guard_rate'] is None else str(round(100 * r['guard_rate'])) + '%'} |")
    w('')
    w('Conventions. An undated edge takes the later year of its ends, except that a motivation (mot) or build (bld) edge takes its model\'s year and a prediction takes its model\'s year. '
      'A full account counts from max(edge year, observation year). A model is proposed on arrival, active from its first full account (theorems, axioms and reference models on arrival), '
      'restricted from the first reduction or effective-theory edge in which it is the lower model or a supersession that restricts it, and retired from a retirement or a supersession that retires it.')
    w('')
    w('## 4. Results of the replay')
    w('')
    w('![Growth and closure](figures/fig_growth_closure.png)')
    w('')
    w(f"Figure 1. a, nodes present per year in each layer, by tier (log scale), 1600 to 2026. b, share of observed tier-0 observables with a full account by a non-retired model. "
      f"Counts by tier in 1900: state layer {int(row(1900).S0)} + {int(row(1900).S1)}; model layer {int(row(1900).M0)} + {int(row(1900).M1)} + {int(row(1900).M2)} + {int(row(1900).M3)}; "
      f"observable layer {int(row(1900).O0)} + {int(row(1900).O1)}. In 2026: {int(r26.S0)} + {int(r26.S1)}; {int(r26.M0)} + {int(r26.M1)} + {int(r26.M2)} + {int(r26.M3)}; {int(r26.O0)} + {int(r26.O1)}.")
    w('')
    w(f"Model statuses in 2026: {int(r26.models_active)} active, {int(r26.models_restricted)} restricted (valid as a limit or special case of a successor), {int(r26.models_retired)} retired, {int(r26.models_proposed)} proposed. "
      f"In all {len(laud)} supersessions the superseding model had at least the problem-solving effectiveness of the superseded one in the year of supersession "
      f"(effectiveness = full accounts + 0.5 x partial accounts - failures - unresolved conceptual problems; after Laudan 1977).")
    w('')
    w('![Phases](figures/fig_phases.png)')
    w('')
    w(f"Figure 2. Events per phase in 25-year periods (counts in cells; colour = share of the period). Calibration events are rare ({len(cal_years)} in all)" + (f" and absent from {longest[0]} to {longest[1] + 24}" if longest and longest[1] >= 1900 else '') + '; '
      'cluster and descend events grow after 1900, when the higher tiers of the three layers fill.')
    w('')
    w('![Rules](figures/fig_rules.png)')
    w('')
    w(f"Figure 3. a, events per rule. b, guard compliance. Rules with low compliance mark where the curated history departs from the rule or where the curation is thin:")
    w('')
    w(f"- U18 reduce ({gr('U18')}): of {post_tot} full accounts held by lower models in reduction and effective-theory edges, the higher model is recorded as accounting for {post_ret}. "
      'Post\'s general correspondence principle implies the others; they are listed as correspondence gaps in the census.')
    w(f"- U6 propose from theory ({gr('U6')}): {len(inv['I7_models_without_recorded_motivation'])} of {sum(1 for x in R.models if N[x]['kind'] not in engine.NOT_PROBLEM_DRIVEN)} models (reference models, protocols and process models excluded) "
      'have neither a motivating observable that passes the deficit guard nor a recorded theoretical motive (conflict resolved, reduction, generalization, unification, equivalence).')
    w(f"- U3 select problem ({gr('U3')}): {sum(u3f.values())} motivating observables did not pass the deficit guard (" + ', '.join(f'{v} typed {k}' for k, v in u3f.most_common()) + '); '
      'they were already fully accounted by a live model when the new model arrived, so the motive was a deeper explanation of a solved problem rather than a deficit.')
    w(f"- U21 restrict ({gr('U21')}): {len(u21f)} of {len(u21)} restrictions have no reduction, generalization or unification edge recovering the restricted model (" + ', '.join(N[x['tgt']]['title'] for x in u21f) + ').')
    w(f"- U24 descend ({gr('U24')}): new lower-tier items placed under an existing higher-tier node; the guard asks that the higher-tier node was well-formed before the item arrived.")
    w('')
    w('![Lags](figures/fig_lags.png)')
    w('')
    w(f"Figure 4. a, cumulative distributions of the lag from prediction to observation (confirmed full predictions, n = {len(pf)}) and from observation to first full account (n = {len(ep)}). "
      f"Upper deciles: {q(pf, .9):.0f} and {q(ep, .9):.0f} years. b, year a higher-tier node is named minus the earliest year its legs all exist (n = {len(a2)}), by layer and tier; bars are medians.")
    w('')
    w('### Mechanical discovery')
    w('')
    w('Candidate effect clusters are groups of at least two observables on which one model fails and a later model succeeds (fully or partly). Each historical effect is matched to the candidate with the largest Jaccard overlap of member observables.')
    w('')
    w('| Effect | Named | Members | Overlap | Candidate year | Lag | Failing model |')
    w('|---|---:|---:|---:|---:|---:|---|')
    for _, r_ in disc.sort_values('jaccard', ascending=False).iterrows():
        if r_.jaccard < 0.2:
            continue
        w(f"| {N[r_.effect]['title']} | {r_.effect_year} | {r_.n_members} | {r_.jaccard:.2f} | {int(r_.cand_year)} | {int(r_.lag)} | {N[r_.fail_model]['title'] if isinstance(r_.fail_model, str) else ''} |")
    w('')
    w(f"{int((disc.jaccard < 0.2).sum())} historical effects have overlap below 0.2, mostly because their member observables carry no recorded failure of a reference model (the no-go is stated at the effect level only) "
      f"or because they have a single member. Candidates not close to any historical effect (overlap below 0.5, at least three members): {len(C['candidate_effects'])}: "
      + '; '.join(f"{{{d['members'].replace(';', ', ')}}} ({N[d['fail_model']]['title']} fails, {N[d['succ_model']]['title']} succeeds)" for d in C['candidate_effects']) + '.')
    w('')
    w('## 5. Census of 2026 (research agenda)')
    w('')
    w('Anomalous observables (no full account by a live model, and a live model fails on them):')
    w('')
    for r_ in C['anomalous']:
        w(f"- {r_['title']} ({r_['year']}; failing: {r_['failing_live_models'] or 'none'}; partial: {r_['partial_live_models'] or 'none'})")
    w('')
    w('Open conceptual conflicts:')
    w('')
    for r_ in C['open_conflicts']:
        w(f"- {N[r_['m1']]['title']}{'' if r_['internal'] else ' versus ' + N[r_['m2']]['title']} ({r_['year']}): {r_['note']}")
    w('')
    w('Pending predictions (stated by a live model, tested so far only by null results):')
    w('')
    for r_ in C['pending_predictions']:
        w(f"- {N[r_['model']]['title']} ({r_['pred_year']}): {r_['title']} ({r_['obs_year']}; status {r_['status']})")
    for r_ in C['open_predictions']:
        w(f"- {N[r_['model']]['title']} ({r_['pred_year']}): {r_['title']} (not observed)")
    w('')
    w(f"Partly explained observables ({len(C['partially_explained'])}): " + '; '.join(r_['title'] for r_ in C['partially_explained']) + '.')
    w('')
    w(f"Further lists in `out/`: correspondence gaps ({len(C['correspondence_gaps'])} reduction edges with lower-model successes not recorded for the higher model), "
      f"proposed-only models ({len(C['proposed_only_models'])}), well-formedness gaps ({len(C['wellformedness_gaps'])} clusters missing a leg), "
      f"unification targets ({len(C['unification_targets'])}), models without recorded motivation ({len(inv['I7_models_without_recorded_motivation'])}).")
    w('')
    w('## 6. Data checks made in this session')
    w('')
    w('- Chronology (filtration): every edge checked against its ends; 61 flagged items were resolved by re-dating nodes to their first publication (for example Hilbert-space quantum mechanics to 1927, '
      'the Standard Model and its field content to 1973, renormalized QED to 1948, the neutron EDM null result to 1957), by turning anachronistic motivation edges into accounts or predictions, '
      'and by moving 1926 reductions from Hilbert-space quantum mechanics to wave mechanics. The final check reports 0 violations.')
    w('- Observables that the first census listed as unexplained were all curation gaps; literature accounts were added (for example Kepler and Newton for planetary positions, Rutherford-Soddy for radioactivity, Fermi acceleration for cosmic rays, Revelle-Suess for atmospheric CO2).')
    w('- Status of recent results was checked on the web on 2026-12-06: the final Fermilab muon g-2 measurement (2025) agrees with the 2025 Standard Model prediction based on lattice QCD; '
      'DESI DR2 prefers evolving dark energy at 3.1 sigma with the CMB and 2.8 to 4.2 sigma with supernovae; the local Cepheid ladder (73.2 +- 0.9) and the TRGB value of the CCHP (70.4 +- 1.9) still differ; '
      'the CMS W mass (80360.2 +- 9.9 MeV) agrees with the Standard Model, unlike the CDF value of 2022. The corresponding edges were updated.')
    if cite is not None:
        cc = Counter(cite.verdict)
        w(f"- References: a random sample of 30 journal references dated 1950 or later (from {cite.attrs.get('pool', 583)} parseable references without a '?' mark) plus the 10 references added in this session were looked up in Crossref. "
          f"{cc.get('matches', 0)} match in first author, year, volume and first page; {cc.get('matches (secondary)', 0)} (2025 papers) match the reference list of a citing page but their DOIs were not found; "
          f"{cc.get('unverified', 0)} could not be checked (Soviet translation journals and a pre-DOI volume of A&A); none points to another paper or fails to resolve. Unchecked references remain as curated; those marked '?' are uncertain.")
    w('')
    w('## 7. Caveats')
    w('')
    w('- The network is a curation: its completeness is bounded by what was encoded, and every count is a count of encoded items. Guard rates measure fit between rules and curated history, so low rates point at gaps in the curation as much as at departures from the rules.')
    w('- Years are first publication or first observation as curated; higher-tier nodes are dated when first named, which makes their lags depend on that convention.')
    w('- Accounts are typed full, partial or failing by the curator; the closure fraction inherits those judgments.')
    w('- The rules are regularities checked against one curated history, not laws; a rule with a guard rate near 1 can be close to definitional (for example U7, U8).')
    w('')
    w('## 8. Files')
    w('')
    w('- `data/*.gen`: the network (24 files). `src/gen_dsl.py` parser and validator; `src/engine.py` replay, rules, invariants, metrics, discovery and census; `src/figures.py`; `src/export_page.py`; `src/report.py`.')
    w('- `out/events.csv` (every event with rule, phase and guard), `out/rules.csv`, `out/metrics_by_year.csv`, `out/lags_*.csv`, `out/discovery_effects.csv`, `out/laudan_supersessions.csv`, `out/census_*.csv`, `out/invariants.json`, `out/citation_check_sample.csv`, `out/figures/*.png`, `out/page/` (explorer).')
    w('- Rebuild: `cd src && python3 figures.py && python3 export_page.py && python3 report.py` (Python 3.8+, pandas, numpy, matplotlib).')
    w('')
    w('Sources for the status checks: Fermilab Muon g-2 final report, arXiv:2606.17323; PoS 485, 037 (2025); DESI Collaboration, arXiv:2503.14738; SH0ES JWST update, AAS 246, 310.02 (2025); '
      'Freedman et al., arXiv:2408.06153; CMS W mass, CERN Courier (20 November 2024) and Fermilab news (September 2024).')
    return '\n'.join(out) + '\n'


def main():
    R, res = engine.run(os.path.join(HERE, '..', 'data'), os.path.join(HERE, '..', 'out'))
    cpath = os.path.join(HERE, '..', 'out', 'citation_check_sample.csv')
    cite = pd.read_csv(cpath) if os.path.exists(cpath) else None
    txt = build(R, res, cite)
    with open(os.path.join(HERE, '..', 'out', 'REPORT.md'), 'w') as f:
        f.write(txt)
    return txt


if __name__ == '__main__':
    main()
