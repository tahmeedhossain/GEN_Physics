# gen_physics: complete epistemic network of physics (2026-12-06)

A three-layer concept graph of physics (state spaces S, models M, observables O), each layer divided into tiers:
tier 0 ground nodes; tier 1 clusters of a layer's own nodes (state classes in S; frameworks and process classes in M;
effects, witnesses, quantifiers and observable classes in O); tier 2 cross-layer concepts, which are model-layer nodes
built from tier-1 clusters of all three layers (resource theories, Noether pairs, universality classes, phases); tier 3
model-layer meta-frameworks. Replayed in historical order under 24 update rules (U1 to U24, ten phases of method).
Built by an AI system (Claude); not reviewed.

- `data/*.gen`: the network, 24 files, one statement per line (format in the docstring of `src/gen_dsl.py`).
- `src/gen_dsl.py`: parser and validator. `src/engine.py`: replay, rule attribution with guards, model status,
  invariants, metrics, lags, mechanical discovery, 2026 census. `src/figures.py`, `src/export_page.py`, `src/report.py`.
- `out/REPORT.md`: methods and results, every number computed by `src/report.py`. `out/*.csv`, `out/invariants.json`:
  machine-readable results. `out/figures/`: four figures. `out/page/`: the explorer page (index.html + data.json).

Rebuild (Python 3.8+, pandas, numpy, matplotlib):

    cd src
    python3 figures.py      # runs the engine, writes out/*.csv, out/invariants.json, out/figures/*.png
    python3 export_page.py  # writes out/page/data.json
    python3 report.py       # writes out/REPORT.md

Open the explorer locally with a web server (browsers block fetch from file://):

    cd out/page && python3 -m http.server 8000   # then open http://localhost:8000

## Story page: electromagnetism to QED, one update rule at a time

Live: https://tahmeedhossain.github.io/GEN_Physics/em-qed/

A replay of the electromagnetism-to-QED part of the network, year by year. Every node and edge changed in the shown
year carries a tag naming its update rule (red: the rule's guard is not met); a prediction stays dotted until it is
observed; a side panel lists the year's events by rule, with the ten phases, a rule lens, an overview of the whole graph,
a rule-by-year raster and the table of the 24 rules. Selection: the 18 models of the story and every node joined to one
of them by an edge, with all edges among these nodes (153 nodes, 354 edges, 529 rule events). The rule claims in the
22 chapter captions are checked against the record whenever the data are built.

- `src/export_story_em_qed.py` (standard library only) reads `out/page/data.json`, writes `out/stories/em_qed/data.json`
  and copies `src/story_em_qed.html` to `out/stories/em_qed/index.html`.

Rebuild, after `export_page.py`:

    cd src
    python3 export_story_em_qed.py   # writes out/stories/em_qed/

GitHub Pages serves the gh-pages branch: when the two files change on main, copy them to `em-qed/` on gh-pages.

References ending in " ?" are unverified; approximate years carry "~". A sampled Crossref check of 40 references is in
`out/citation_check_sample.csv`.
