# Complete epistemic network of physics: three-layer concept graph, 24 update rules, replay to 2026

Built by an AI system (Claude) on 2026-12-06; not reviewed. All numbers below are computed by `src/engine.py` and `src/report.py` from the 24 data files in `data/`. Interactive explorer: https://claude.ai/artifact/7ScsZ4hqL8PyuFq4dTdGiC (private until shared).

## 1. Result in brief

- The network holds 1413 nodes and 3325 edges in three layers, each divided into tiers: state layer 330 (278 state spaces at tier 0, 52 state classes at tier 1); model layer 490 (413 models at tier 0, 44 frameworks and process classes at tier 1, 28 cross-layer concepts at tier 2, 5 meta-frameworks at tier 3); observable layer 593 (482 observables at tier 0, 111 effects, witnesses, quantifiers and observable classes at tier 1). Earliest node: 350 BCE.
- Replaying every node and edge in historical order gives 4968 events, each attributed to one of 24 update rules in 10 phases of method.
- Closure (observed phenomena with a full account by a non-retired model) was 0.60 in 1600, fell to 0.50 in 1686, has stayed at or above 0.85 since 1928, peaked at 0.945 in 1983 and is 0.919 in 2026.
- Median lag from prediction to observation is 17 years (n = 207 confirmed full predictions; interquartile range 4 to 36); median lag from observation to first full account is 17 years (n = 151; interquartile range 6 to 50.5).
- Of 442 observables whose first full account is recorded, 184 were predicted before they were observed, 107 were accounted for in the year of observation and 151 later.
- 82% of the 214 higher-tier nodes (tiers 1 to 3 of all layers) with complete legs were named no later than the year their legs (members, witness, no-go, criterion, roles) all existed.
- Mechanical discovery from failing-model signatures recovers 12 of 35 historical effect clusters with overlap (Jaccard) of at least 0.5, all with the failing model among the effect's no-go models; history named them a median 19 years before the mechanical criterion was met.
- Invariants: 0 state spaces without a defining model, 0 tier-0 observable-state edges, 0 layer-discipline and 0 filtration violations; free operations preserve the free class in 13 of 13 resource theories.
- The 2026 census lists 7 anomalous and 32 partly explained observables, 7 open conceptual conflicts, 5 pending and 1 open predictions, 60 correspondence gaps and 59 models that never received a full account.

## 2. Structure

Three layers at tier 0: observables (O, what is measured), models (M, laws, theories, models, theorems, principles), state spaces (S, what a model says a system can be in). Edges between layers follow the atomic-graph rule of this project: observables motivate models (mot), models account for observables on states (acc), models define state spaces (def), models build on earlier state spaces (bld); no edge joins a tier-0 observable to a tier-0 state space, so a state space changes only through a model.

Each layer is divided into tiers. Tier 0 holds the ground nodes. Tier 1 holds clusters of a layer's own tier-0 nodes, each with legs in the other layers: in the state layer, state classes (a criterion model and member states); in the model layer, frameworks (a criterion model and member models) and process classes (member operations, a class they preserve, a quantifier monotone under them); in the observable layer, effects (member observables, a witness that tests the effect, a no-go from a reference model), witnesses (member observables and a no-go bound), quantifiers (monotone under a process class) and observable classes (a criterion model and members). Tier 2 holds concepts built from tier-1 clusters of all three layers; they are model-layer nodes: resource theories (free and resource state classes, free operations, quantifiers, detectors), Noether pairs (symmetry, conserved charge, invariant states), universality classes (fixed point, exponents, critical states) and phases (models, order, phase states). Tier 3 holds model-layer meta-frameworks with at least two member concepts.

| Tier | State layer | Model layer | Observable layer |
|---|---:|---:|---:|
| Tier 0, ground nodes | 278 | 413 | 482 |
| Tier 1, clusters | 52 | 44 | 111 |
| Tier 2, cross-layer concepts | 0 | 28 | 0 |
| Tier 3, meta-frameworks | 0 | 5 | 0 |
| All tiers | 330 | 490 | 593 |

Nodes by branch: ABS 240, QIF 123, CMP 113, HEP 100, STAT 86, QM 66, OPT 60, MECH 58, CONT 55, AMO 54, COSMO 54, ASTRO 51, NUC 44, NLD 40, EM 40, THERMO 36, GR 35, SOFT 33, PLASMA 31, GEO 27, QG 25, SR 19, STRUCT 17, METRO 6.

Edges by kind: acc 898, mem 604, bld 483, def 278, mot 238, leg 120, crit 103, ext 80, test 80, nogo 78, red 60, uni 42, sup 40, eft 34, cut 30, conf 24, mono 23, eqv 19, sub 18, rel 16, ret 15, cal 14, comp 14, pres 14.

## 3. Update rules

Each event (a node arrival, an edge, or the test of a prediction when its observable is first observed) is attributed to one rule by edge kind, layer and status. The guard is evaluated on the network as it stood before the event: all items of earlier or the same year except the event's own outputs; a model counts as retired only from the year after its retirement. The guard rate is the share of events whose guard holds, among events where it is decidable.

| Rule | Phase | Trigger | Guard | Source | Events | Guard true |
|---|---|---|---|---|---:|---:|
| U1 Record observation | observe | tier-0 observable arrives | none | Herschel 1830, A Preliminary Discourse on the Study of Natural Philosophy | 481 | 100% |
| U2 Colligate observables | observe | fam edge in the observable layer | both ends present | Whewell 1840, The Philosophy of the Inductive Sciences (colligation) | 0 | n.d. |
| U3 Select problem | deficit | mot edge O > M | unsolved: O has no full account by a non-retired model; anomaly: as unsolved, or a non-retired model fails or partly fails on O; data: O observed no later than M; unify: O already accounted by another model | Laudan 1977, Progress and Its Problems (empirical problems) | 238 | 87% |
| U4 Register conceptual problem | deficit | conf edge | both models present and not retired | Laudan 1977 (conceptual problems) | 24 | 100% |
| U5 Abduce model from a deficit | hypothesize | model arrives with an observational mot edge | at least one of its mot edges passes the U3 guard | Peirce, Collected Papers 5.189 (abduction) | 168 | 95% |
| U6 Propose model from theory | hypothesize | model arrives without an observational mot edge | resolves a conceptual problem, or reduces, generalizes, unifies or is an effective theory of an older model (red/ext/uni/eft, any date), or is equivalent to one at arrival, or is motivated by unification, or is a theorem/axiom/principle | Laudan 1977; Post 1971, Stud. Hist. Phil. Sci. 2, 213 (heuristics) | 245 | 55% |
| U7 Construct state space | hypothesize | def M > S NEW (and the arrival of S) | the defining model is not later than the state space | atomic-graph rule of this project | 288 | 100% |
| U8 Build on a state space | hypothesize | bld S > M | state space present | Kuhn 1962, The Structure of Scientific Revolutions (retention of exemplars) | 483 | 100% |
| U9 Restructure state space | restructure | def M > S with EXTEND/RESTRICT/MERGE/REPLACE/REFINE/SPLIT/RELABEL/COMPOSE | the model also builds on, or defines, an earlier state space | Kuhn 1962; atomic-graph rule | 268 | 100% |
| U10 Generalize | restructure | ext Mnew > Mold (and fam in the M or S layer) | Mold not later than Mnew | Nagel 1961, The Structure of Science | 80 | 98% |
| U11 Unify | restructure | uni M* > M | unified model present | Whewell 1840 (consilience); Friedman 1974, J. Phil. 71, 5; Kitcher 1981, Phil. Sci. 48, 507 | 42 | 100% |
| U12 Identify equivalent formulations | restructure | eqv | both present | Duhem 1906, La theorie physique | 19 | 100% |
| U13 Predict | predict | acc M > O with '!' | O not observed before the prediction; M not retired | Popper 1959, The Logic of Scientific Discovery; Lakatos 1970 (novel facts) | 232 | 100% |
| U14 Explain or accommodate | predict | acc M > O full or partial, no '!' | O observed; M not retired | Hempel and Oppenheim 1948, Phil. Sci. 15, 135 | 494 | 99% |
| U15 Corroborate | falsify | observable arrives that an earlier prediction (+ or ~) concerned | predicting model not retired before the observation | Popper 1959 (corroboration) | 221 | 100% |
| U16 Refute | falsify | acc M > O fails (x); or a failed prediction tested at observation | M not retired before the event (a live model) | Popper 1959 | 166 | 95% |
| U17 Subsume under a principle | reduce | acc from a theorem, principle or axioms model to an observable not younger than it, or tag #U17 | the observable is not younger than the principle (retrodictive derivation) | Hempel and Oppenheim 1948; Nagel 1961 | 16 | 100% |
| U18 Reduce (correspondence) | reduce | red Mhi > Mlo; eft Mlo > Mhi | the higher model accounts for at least one observable that the lower model accounts for fully | Bohr 1920, Z. Phys. 2, 423; Post 1971; Nagel 1961 | 94 | 40% |
| U19 Calibrate | calibrate | cal O > M | O observed and M present | Kuhn 1961, Isis 52, 161 (function of measurement) | 14 | 100% |
| U20 Retire | falsify | ret M; sup Mnew > Mold retire | the retired model has a recorded failure or an unresolved conceptual problem by then | Popper 1959; Lakatos 1970 | 46 | 91% |
| U21 Restrict domain | reduce | sup Mnew > Mold restrict | a red, eft, ext or uni edge recovers Mold as a limit, special case or component of some model | Post 1971 (general correspondence principle) | 9 | 56% |
| U22 Form cluster | cluster | tier-1 node (effect, witness, quantifier, class, framework, process class) and its legs | node: three-leg well-formedness at its year; leg: ends present | Whewell 1840 (colligation); Carnap 1950 (explication) | 734 | 84% |
| U23 Form or relate cross-layer concept | cluster | tier-2/3 node and its legs; sub, rel, comp, disj | node: all role legs present at its year; relation: ends present | Whewell 1840 (consilience of inductions) | 206 | 93% |
| U24 Descend | descend | edge joining a higher-tier node to a lower-tier node that arrives no earlier than it | the higher-tier node was well-formed before the new item arrived | Lakatos 1970 (positive heuristic) | 400 | 64% |

Conventions. An undated edge takes the later year of its ends, except that a motivation (mot) or build (bld) edge takes its model's year and a prediction takes its model's year. A full account counts from max(edge year, observation year). A model is proposed on arrival, active from its first full account (theorems, axioms and reference models on arrival), restricted from the first reduction or effective-theory edge in which it is the lower model or a supersession that restricts it, and retired from a retirement or a supersession that retires it.

## 4. Results of the replay

![Growth and closure](figures/fig_growth_closure.png)

Figure 1. a, nodes present per year in each layer, by tier (log scale), 1600 to 2026. b, share of observed tier-0 observables with a full account by a non-retired model. Counts by tier in 1900: state layer 63 + 0; model layer 85 + 4 + 0 + 0; observable layer 129 + 8. In 2026: 278 + 52; 413 + 44 + 28 + 5; 481 + 111.

Model statuses in 2026: 200 active, 90 restricted (valid as a limit or special case of a successor), 46 retired, 77 proposed. In all 40 supersessions the superseding model had at least the problem-solving effectiveness of the superseded one in the year of supersession (effectiveness = full accounts + 0.5 x partial accounts - failures - unresolved conceptual problems; after Laudan 1977).

![Phases](figures/fig_phases.png)

Figure 2. Events per phase in 25-year periods (counts in cells; colour = share of the period). Calibration events are rare (14 in all); cluster and descend events grow after 1900, when the higher tiers of the three layers fill.

![Rules](figures/fig_rules.png)

Figure 3. a, events per rule. b, guard compliance. Rules with low compliance mark where the curated history departs from the rule or where the curation is thin:

- U18 reduce (40%): of 225 full accounts held by lower models in reduction and effective-theory edges, the higher model is recorded as accounting for 44. Post's general correspondence principle implies the others; they are listed as correspondence gaps in the census.
- U6 propose from theory (55%): 103 of 378 models (reference models, protocols and process models excluded) have neither a motivating observable that passes the deficit guard nor a recorded theoretical motive (conflict resolved, reduction, generalization, unification, equivalence).
- U3 select problem (87%): 30 motivating observables did not pass the deficit guard (24 typed unsolved, 5 typed anomaly, 1 typed unify); they were already fully accounted by a live model when the new model arrived, so the motive was a deeper explanation of a solved problem rather than a deficit.
- U21 restrict (56%): 4 of 9 restrictions have no reduction, generalization or unification edge recovering the restricted model ('Big Galaxy' hypothesis (spiral nebulae inside the Milky Way), Bohm diffusion (anomalous cross-field transport), In-situ core-accretion formation of giant planets beyond the snow line, Horndeski scalar-tensor theories (incl. models with c_gw != c)).
- U24 descend (64%): new lower-tier items placed under an existing higher-tier node; the guard asks that the higher-tier node was well-formed before the item arrived.

![Lags](figures/fig_lags.png)

Figure 4. a, cumulative distributions of the lag from prediction to observation (confirmed full predictions, n = 207) and from observation to first full account (n = 151). Upper deciles: 59 and 98 years. b, year a higher-tier node is named minus the earliest year its legs all exist (n = 214), by layer and tier; bars are medians.

### Mechanical discovery

Candidate effect clusters are groups of at least two observables on which one model fails and a later model succeeds (fully or partly). Each historical effect is matched to the candidate with the largest Jaccard overlap of member observables.

| Effect | Named | Members | Overlap | Candidate year | Lag | Failing model |
|---|---:|---:|---:|---:|---:|---|
| Wigner negativity | 1974 | 3 | 1.00 | 2001 | -27 | Positive phase-space (classical) descriptions of quantum states |
| Bell nonlocality | 1964 | 10 | 1.00 | 1982 | -18 | Local hidden-variable (local realist) models |
| Nonclassical light (beyond classical stochastic fields) | 1963 | 5 | 1.00 | 1983 | -20 | Semiclassical radiation theory (quantized matter, classical stochastic field) |
| EPR steering | 2007 | 3 | 1.00 | 2012 | -5 | Local hidden-state models |
| Kochen-Specker contextuality | 1967 | 6 | 1.00 | 2009 | -42 | Kochen-Specker noncontextual hidden-variable models |
| Neutrino flavour change | 1998 | 5 | 0.80 | 1998 | 0 | Standard Model SU(3)xSU(2)xU(1) with three generations and a Higgs field |
| Quantum tunnelling | 1928 | 3 | 0.67 | 1928 | 0 | Newtonian mechanics (laws of motion; absolute space and time) |
| Parity violation | 1956 | 3 | 0.67 | 1957 | -1 | Parity-conserving weak-interaction models (pre-1956 Fermi-type couplings) |
| Non-mean-field critical behaviour | 1945 | 5 | 0.60 | 1972 | -27 | Mean-field (Weiss) and Landau theory of phase transitions |
| Gravitational evidence for unseen mass | 1933 | 5 | 0.60 | 1982 | -49 | Gravitational dynamics of luminous matter only |
| Matter-wave interference | 1924 | 5 | 0.60 | 1961 | -37 | Newtonian mechanics (laws of motion; absolute space and time) |
| QED radiative corrections | 1947 | 4 | 0.50 | 1949 | -2 | Dirac equation (relativistic electron, spin, g = 2) |
| Post-Newtonian gravitational effects | 1915 | 10 | 0.40 | 1920 | -5 | Universal gravitation (inverse-square law) |
| Interference and diffraction of light | 1802 | 4 | 0.40 | 1819 | -17 | Newton's corpuscular theory of light |
| Energy quantization (beyond equipartition and classical electrodynamics) | 1900 | 7 | 0.29 | 1927 | -27 | Maxwell-Lorentz classical electrodynamics of fields and point charges (Lorentz force, Larmor radiation) |
| Relativistic kinematic effects | 1905 | 8 | 0.25 | 1904 | 1 | Stationary luminiferous aether (Fresnel drag) |
| Accelerating cosmic expansion | 1998 | 3 | 0.25 | 2006 | -8 | Modified Newtonian dynamics |

18 historical effects have overlap below 0.2, mostly because their member observables carry no recorded failure of a reference model (the no-go is stated at the effect level only) or because they have a single member. Candidates not close to any historical effect (overlap below 0.5, at least three members): 2: {o.binary_pulsar, o.light_deflection, o.mercury_perihelion, o.shapiro_delay} (Universal gravitation (inverse-square law) fails, General relativity (Einstein field equations) succeeds); {o.arago_spot, o.foucault_water, o.young_interference} (Newton's corpuscular theory of light fails, Fresnel wave optics (Huygens-Fresnel principle; transverse waves in an aether) succeeds).

## 5. Census of 2026 (research agenda)

Anomalous observables (no full account by a live model, and a live model fails on them):

- Precision gauge couplings do not unify in the Standard Model (1991; failing: m.standard_model; partial: m.mssm)
- High-temperature superconductivity in cuprates (1986; failing: m.bcs; partial: m.rvb_hubbard)
- d-wave pairing symmetry of cuprates (phase-sensitive tests) (1993; failing: m.bcs; partial: m.rvb_hubbard)
- Specific-heat exponent of the He-4 lambda point measured in orbit (1996; failing: m.mean_field; partial: m.rg_wilson)
- Matter-antimatter asymmetry of the universe (no antimatter domains) (1976; failing: m.standard_model; partial: m.sakharov;m.leptogenesis)
- Primordial lithium-7 a factor ~3 below big-bang nucleosynthesis predictions (1982; failing: m.hot_big_bang;m.lcdm; partial: none)
- H0 tension: local distance ladder (~73) versus CMB-inferred LCDM (~67) km/s/Mpc (2016; failing: m.lcdm;m.dynamical_de; partial: none)

Open conceptual conflicts:

- Hilbert-space quantum mechanics (states, observables, Born rule, unitary dynamics) (1932): measurement problem: unitary evolution versus definite outcomes (still debated)
- Standard Model SU(3)xSU(2)xU(1) with three generations and a Higgs field (1979): hierarchy (naturalness) problem of the Higgs mass (Susskind 1979, PRD 20, 2619)
- Quantum chromodynamics (asymptotically free SU(3) gauge theory) (1976): strong CP problem: theta term allowed but unobserved
- General relativity (Einstein field equations) versus Standard Model SU(3)xSU(2)xU(1) with three generations and a Higgs field (1989): cosmological constant problem: vacuum energy versus observed Lambda (Weinberg 1989, Rev. Mod. Phys. 61, 1)
- General relativity (Einstein field equations) versus Hilbert-space quantum mechanics (states, observables, Born rule, unitary dynamics) (1930): quantization of gravity: non-renormalizability, problem of time, singularities (Rosenfeld 1930; Bronstein 1936) -- open
- Quantum fields on black-hole backgrounds (Hawking radiation) versus Hilbert-space quantum mechanics (states, observables, Born rule, unitary dynamics) (1976): black-hole information paradox: evaporation versus unitarity (Hawking 1976, PRD 14, 2460) -- open
- Perturbative quantum gravity (non-renormalizable) (1986): two-loop divergence of pure gravity (Goroff and Sagnotti 1986) -- open

Pending predictions (stated by a live model, tested so far only by null results):

- Minimal supersymmetric Standard Model (1981): No superpartners observed at the LHC up to ~TeV masses (2018; status fail)
- Peccei-Quinn symmetry and the axion (1978): No axion dark matter found in microwave-cavity searches (ADMX range) (2018; status partial)
- Thermal-relic weakly interacting massive particles (1985): No WIMP signal in liquid-xenon direct detection (2023; status partial)
- Dirac magnetic monopole (explains charge quantization) (1931): No magnetic monopoles found in matter or cosmic-ray searches (1982; status partial)
- Cosmic inflation (Starobinsky; Guth; Linde; Albrecht-Steinhardt; Mukhanov-Chibisov) (1981): No primordial B-modes yet (r < 0.036); 2014 claim withdrawn (2021; status partial)
- Quantum fields on black-hole backgrounds (Hawking radiation) (1974): Hawking radiation from astrophysical black holes (not observed)

Partly explained observables (32): Nutation of Earth's axis; Periodic vortex shedding and aeolian tones behind cylinders; Spontaneous synchronization of pendulum clocks; Power-law avalanche statistics in a rice pile; Cooling of gases on throttled expansion; Critical point of CO2; continuity of liquid and gas; Quantized electric charge (oil drops); Three kinds of radiation (alpha, beta, gamma); No neutrinoless double beta decay (half-life > 10^26 yr); Ionizing radiation increasing with altitude (cosmic rays); Muon (penetrating cosmic-ray particle of ~200 electron masses); No WIMP signal in liquid-xenon direct detection; No axion dark matter found in microwave-cavity searches (ADMX range); No magnetic monopoles found in matter or cosmic-ray searches; Cusp in the susceptibility of dilute magnetic alloys (spin glass); Superconductivity in iron pnictides; Zero-bias conductance peaks in nanowires (contested Majorana signatures); Correlated insulators and superconductivity in magic-angle twisted bilayer graphene; Glass transition: super-Arrhenius slowing; Kauzmann entropy crisis; Three-dimensional structure of myoglobin; Kinesin moves in 8-nm steps; Electron diffusion region of magnetic reconnection observed in space; Astrophysical high-energy neutrinos; No primordial B-modes yet (r < 0.036); 2014 claim withdrawn; DESI BAO preference for evolving dark energy (w0 > -1, wa < 0; 3.1 sigma with CMB, 2.8-4.2 sigma adding supernovae); Reversed remanent magnetization in rocks; Thermal Hawking-like radiation from an analogue (BEC) horizon; Very small shear viscosity to entropy ratio of the quark-gluon plasma; Random-circuit sampling claimed beyond classical reach (Sycamore); Kibble-balance and silicon-sphere determinations of h agree (basis of the 2019 SI); Fine-structure constant from Cs (2018) and Rb (2020) atom recoil differ by more than 5 sigma; Measurements of G disagree beyond their stated uncertainties.

Further lists in `out/`: correspondence gaps (60 reduction edges with lower-model successes not recorded for the higher model), proposed-only models (59), well-formedness gaps (26 clusters missing a leg), unification targets (2), models without recorded motivation (103).

## 6. Data checks made in this session

- Chronology (filtration): every edge checked against its ends; 61 flagged items were resolved by re-dating nodes to their first publication (for example Hilbert-space quantum mechanics to 1927, the Standard Model and its field content to 1973, renormalized QED to 1948, the neutron EDM null result to 1957), by turning anachronistic motivation edges into accounts or predictions, and by moving 1926 reductions from Hilbert-space quantum mechanics to wave mechanics. The final check reports 0 violations.
- Observables that the first census listed as unexplained were all curation gaps; literature accounts were added (for example Kepler and Newton for planetary positions, Rutherford-Soddy for radioactivity, Fermi acceleration for cosmic rays, Revelle-Suess for atmospheric CO2).
- Status of recent results was checked on the web on 2026-12-06: the final Fermilab muon g-2 measurement (2025) agrees with the 2025 Standard Model prediction based on lattice QCD; DESI DR2 prefers evolving dark energy at 3.1 sigma with the CMB and 2.8 to 4.2 sigma with supernovae; the local Cepheid ladder (73.2 +- 0.9) and the TRGB value of the CCHP (70.4 +- 1.9) still differ; the CMS W mass (80360.2 +- 9.9 MeV) agrees with the Standard Model, unlike the CDF value of 2022. The corresponding edges were updated.
- References: a random sample of 30 journal references dated 1950 or later (from 583 parseable references without a '?' mark) plus the 10 references added in this session were looked up in Crossref. 34 match in first author, year, volume and first page; 2 (2025 papers) match the reference list of a citing page but their DOIs were not found; 4 could not be checked (Soviet translation journals and a pre-DOI volume of A&A); none points to another paper or fails to resolve. Unchecked references remain as curated; those marked '?' are uncertain.

## 7. Caveats

- The network is a curation: its completeness is bounded by what was encoded, and every count is a count of encoded items. Guard rates measure fit between rules and curated history, so low rates point at gaps in the curation as much as at departures from the rules.
- Years are first publication or first observation as curated; higher-tier nodes are dated when first named, which makes their lags depend on that convention.
- Accounts are typed full, partial or failing by the curator; the closure fraction inherits those judgments.
- The rules are regularities checked against one curated history, not laws; a rule with a guard rate near 1 can be close to definitional (for example U7, U8).

## 8. Files

- `data/*.gen`: the network (24 files). `src/gen_dsl.py` parser and validator; `src/engine.py` replay, rules, invariants, metrics, discovery and census; `src/figures.py`; `src/export_page.py`; `src/report.py`.
- `out/events.csv` (every event with rule, phase and guard), `out/rules.csv`, `out/metrics_by_year.csv`, `out/lags_*.csv`, `out/discovery_effects.csv`, `out/laudan_supersessions.csv`, `out/census_*.csv`, `out/invariants.json`, `out/citation_check_sample.csv`, `out/figures/*.png`, `out/page/` (explorer).
- Rebuild: `cd src && python3 figures.py && python3 export_page.py && python3 report.py` (Python 3.8+, pandas, numpy, matplotlib).

Sources for the status checks: Fermilab Muon g-2 final report, arXiv:2606.17323; PoS 485, 037 (2025); DESI Collaboration, arXiv:2503.14738; SH0ES JWST update, AAS 246, 310.02 (2025); Freedman et al., arXiv:2408.06153; CMS W mass, CERN Courier (20 November 2024) and Fermilab news (September 2024).
