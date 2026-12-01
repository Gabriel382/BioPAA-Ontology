# D5 — BioPAA Ontology v0.1.0 (experimental)

**Status:** implementation candidate for ontology-engineering review, not a released biomedical standard. Prepared from D1 (requirements FR01–FR12 and CQ01–CQ22), D2 (C001–C070), D3 (P01–P16), and D4 (eight conceptual diagrams). No expert approval is implied.

## Open in Protégé

1. Extract the archive.
2. Open `ontology/biopaa.owl` in Protégé. This is the self-contained RDF/XML OWL file; it needs no network access. The equivalent Turtle serialization is `ontology/biopaa.ttl`.
3. For modular editing instead, open `ontology/biopaa-modular.owl` with `ontology/catalog-v001.xml` in the same folder. It imports the eight local modules and the declaration-only external signature module. If the editor does not resolve its XML catalog automatically, map each module ontology IRI to its local `.owl` file using Protégé's import resolution UI. All modules are intended to be used in the root closure, not independently.
4. Use **Reasoner > HermiT > Start reasoner** (if HermiT is installed) and inspect `owl:Nothing` for unsatisfiable named classes. Record consistency and classification results; they have not been obtained in this environment.
5. Keep SHACL shapes and instance data outside the TBox. Do not edit the flattened ontology and module files simultaneously: use the modules/build script as the source for regeneration.

## Package contents

| Path | Purpose |
|---|---|
| `ontology/biopaa.owl`, `.ttl` | Merged, offline ontology |
| `ontology/biopaa-modular.owl` | Import-based root |
| `ontology/M01`–`M08` (`.owl` and `.ttl`) | Module files |
| `ontology/external-signatures.*` | Referenced external term declarations only |
| `shapes/draft.ttl` | Structural checks for candidate graphs |
| `shapes/ready.ttl` | Draft checks plus missing-value/unresolved-field gates |
| `shapes/ready-additions.ttl` | Only the two extra ready-profile shapes |
| `tests/fixture.ttl`, test-case TTL files | Synthetic non-biological regression fixtures |
| `tests/run_tests.py`, `manifest.json`, `offline-report.json` | Executable tests and observed offline report |
| `queries/` | Nine executable CQ smoke-test queries |
| `metadata/traceability.csv` | All 70 D2 conceptual requirements mapped to implementation IRIs, FRs, CQs and D3 patterns |
| `metadata/external_signatures.csv` | Referenced external IRIs, sources and explicit import status |
| `metadata/module_inventory.csv` | Named local class count per module |
| `source_inputs/`, `scripts/build.py` | D4 DOT/CSV snapshots and reproducible generator |

## Architecture and modelling decisions

M01 Experimental Knowledge; M02 Biological Entities; M03 Time, Space & Quantities; M04 Experimental Workflow; M05 Constraints & Resources; M06 Evidence & Provenance; M07 Revision & Validation; M08 Execution & Evaluation.

* A plan/version/step specification is not a physical process, and a canonical type reference is not a physical item. References use `bp:externalIRI` (xsd:anyURI) rather than asserting external class equivalences.
* `bp:QualifiedAssessment` plus a controlled category represents contextual compatibility, incompatibility and substitution. Findings and requirement modality are also controlled categories rather than redundant subclasses. These are candidate decisions, not novelty claims.
* The direct precedence property is asymmetric and irreflexive, not transitive. The SHACL SPARQL rule rejects cycles in this direct precedence relation; actual loop execution semantics remain to be implemented through explicit control flow.
* OWL provides classification and semantic commitments. Missing data, required cardinalities and closed-world operational obligations are checked separately in SHACL. Domain/range restrictions are not closed-world validation. Generic relations used across several patterns have intentionally open domain/range; specific reused relations use union domains/ranges where appropriate.
* Recommendations are contextual records with claim-level evidence and precise source passage links. They are not universal scientific laws. No recommendation is accepted automatically just because a graph conforms.
* `draft` permits missing parameter values. `ready` adds gates for explicit value or dilution and unresolved fields. “Ready” means only that the implemented checks pass; it is not scientific approval, complete safety validation or execution readiness.
* A repair candidate identifies a base plan, patch, allowed scope, potential impact and preservation requirements. Patch text, digest, semantic preservation checks and transactional application are not an implemented repair engine. The scope test checks declared scope membership in the base plan, not actual patch operations. Impact query returns potential reachability only.
* D4 names with several meanings are normalized to separate records or controlled categories. Some supporting classes absent from the 70-row requirement inventory are necessary to connect the patterns. No one-to-one claim between requirements and OWL classes is made.

## Run the tests

Python 3 with RDFLib (tested with Python 3.13 and RDFLib 7.5.0):

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python tests/run_tests.py
```

The default runner performs syntax/serialization checks, basic class/property and disjointness checks, and a restricted evaluator for the exact SHACL constructs in this package, using RDFLib SPARQL. It is not a complete OWL reasoner or a standards-conformant SHACL engine. **13/13 expected results matched** (2 conforming cases, 11 nonconforming cases); nine SPARQL queries returned nonempty results on the synthetic fixture. These are smoke/regression tests, not complete CQ acceptance. The report is `tests/offline-report.json`.

For full SHACL validation, install pySHACL in a network-enabled environment:

```bash
pip install pyshacl
python tests/run_tests.py --shacl
```

This invokes pySHACL with the OWL schema as ontology graph and RDFS inference, and writes `tests/pyshacl-report.json`. The command was prepared but could not be executed here because pySHACL was not installed and package installation was unavailable. The same applies to a full OWL DL reasoner. Run these checks before claiming semantic consistency or SHACL conformance; correct any discrepancies before proceeding to D6.

Optional rebuild (recreates outputs from the included D4 source snapshots):

```bash
python scripts/build.py
python tests/run_tests.py
```

## External vocabulary policy and release blockers

The project namespace `https://example.org/biopaa/ontology#` is intentionally provisional. Replace it with an institution-approved persistent IRI before the first public release. The package references PROV-O, QUDT, OWL-Time, Web Annotation, P-Plan and SHACL by their vocabulary IRIs. It includes local **declaration-only signatures**, not actual imported upstream axioms or copied ontologies. No third-party release/version, full-license verification, external logical alignment or import closure has been established. OBI, EXACT2, SMART Protocols, LabOP, ECO and biological vocabularies remain reuse/alignment candidates; no false equivalences are asserted. See `metadata/external_signatures.csv` and the D2/D3 source registers. Use pinned upstream modules and check their license/entailment compatibility before release.

Before D6/D7: verify the full OWL import closure with a DL reasoner; run full pySHACL; settle the model and namespace decisions; expand the tests to all 22 CQs and exact source evidence; implement computational unit/dimension consistency, full workflow scheduling, resource availability and patch/commitment verification. IHC expert-curated fixtures belong to D6. All included numeric values, identifiers, patch texts and document snippets are artificial and are not laboratory instructions.
