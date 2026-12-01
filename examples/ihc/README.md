# D6 — BioPAA IHC graph examples v0.1

Review candidate (2026-12-01), using the unmodified D5 v0.1.0 ontology and validation profiles. This is a set of **partial documentary graphs and synthetic regression fixtures**, not complete or approved laboratory protocols, not a clinical or wet-lab dataset, and not an automated extraction or repair system.

## Contents

- `graphs/01–03`: manually mapped fragments of two peer-reviewed IHC reviews and a supplier protocol; no values are extrapolated from missing information. `sources/` contains short exact excerpt snapshots, with source URLs and section locators in `metadata/source_register.csv`. The offsets are Unicode character offsets into the included excerpt files (half-open intervals), **not** offsets into the complete articles. `metadata/claim_mapping.csv` documents manual interpretations. The S01 direct precedence is adjacency among the selected overview stages, not proof that no intervening actions occur. S02 typical thickness is a reported value, not a biological limit. S03 duration-per-wash is a manual interpretation, context-specific; the control is a separate requirement, not an implemented control branch. Objective labels are curator summaries. All action/material references remain local, unresolved canonical mappings; unit and quantity-kind IRIs are candidates, not checked against full imported QUDT release.
- `graphs/04–13`: IHC-themed synthetic baseline, mutations, adaptation, revision, correction and simulated run. Numbers 7 and 9 are dimensionless mock test values and not biological settings. Separate graphs are independent test fixtures: do not merge them into a single asserted KG. Graph 10 alone intentionally contains both v1 and v2 plus repair metadata. Graph 12 is entirely simulated; no physical action occurred.
- `metadata/manifest.json`: expected pass/fail for the D5 draft and ready profiles. `repair_patch.json` changes one mock numeric value; `unit_repair_patch.json` restores a missing unit using known synthetic ground truth. Both patches target exact base graphs, checked by SHA-256 over sorted N-Triples-like lines (all fixture nodes are named; this is not general RDF canonicalization). Version-specific IRIs are distinct; normalization in the tests is only for checking equivalence of unchanged content across snapshots.
- `ontology/`, `shapes/`, `queries/`: copies from D5, unchanged. `tests/offline.py`: D5 restricted validation function, isolated for reuse. `tests/report.json`: observed test results. `build_examples.py`: reproducible manual fixture generator.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python build_examples.py
python tests/run.py
# optional standards engine (requires pySHACL):
pip install pyshacl
python tests/run.py --shacl
```

Open individual Turtle files in an RDF editor or import them into an isolated triplestore graph. For Protégé, load D5 and add a single example as instance data; avoid saving instance data into the TBox. For a query example, run `CQ10.rq` against `03_vendor_context.ttl` to retrieve parameter-to-passage evidence. Use `10_repair_record.ttl` for CQ16/CQ17. The PDF illustrates selected subgraphs, not every RDF triple.

## Observed results and limits

13 graphs / 1,431 triples summed across fixtures (not unique triples in one KG). 26/26 expected profile outcomes matched with the restricted offline checker; 7/7 local excerpt offsets verified; 9/9 D5 CQ smoke queries returned rows. Both graph patch checks passed, including exact normalized revision equivalence. The restricted checker is not a standards-conformant SHACL engine and does not infer a full OWL closure. pySHACL and HermiT were unavailable here. No scientific validation, expert annotation agreement, general repair search, context applicability checking, dimensional analysis, complete flow scheduling, empirical experiment or reproducibility assessment was performed. D5 import/alignment and institutional namespace blockers remain. The source excerpts are manually curated, not a gold standard; expert review is required. Ready profile pass means only the encoded checks passed.

## Review focus for D7

1. Is a partial source-derived `PlanVersion` appropriate, or should extracted fragments have a separate type before promotion into a plan?
2. How to represent reported values vs normative recommendations, quantity intervals and control branches?
3. Are local excerpt snapshots plus source locators sufficient, or should production capture full-document version identifiers and offsets?
4. Confirm version-local identity, protected commitments, actual patch scope and dependency propagation semantics.
5. Keep missing-field, structural validation, evidence applicability and expert approval distinct.
