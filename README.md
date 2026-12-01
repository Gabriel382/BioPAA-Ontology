# BioPAA Ontology

A modular semantic representation of biological experimental protocols for **BioPAA**, an AI-powered research assistant for cell biology. Initial domain: immunohistochemistry (IHC). The ontology supports evidence-grounded protocol design, adaptation, verification and traceable revision.

**Status:** v0.1.0 experimental ontology; public design-review draft. Not a validated biomedical standard or an approved laboratory protocol. External alignment, full OWL/SHACL validation and expert review remain pending.

## Start here

**Ontology reviewer:** read [D7 — Expert Design Decisions (PDF)](docs/D7-Decisions/BioPAA_D7_Expert_Design_Decisions.pdf), then consult the [conceptual models](docs/D4-Models/BioPAA_D4_Conceptual_Models.pdf) or open [`ontology/biopaa.owl`](ontology/biopaa.owl) in Protégé. For each of the eight D7 decisions, select **A** (recommended), **B** (alternative) or **D** (discuss). No response is treated as approval. A single issue or annotated [Word document](docs/D7-Decisions/BioPAA_D7_Expert_Design_Decisions.docx) is sufficient.

## Engineering methodology

We adopt **LOT** for the ontology lifecycle, **eXtreme Design** for incremental ontology-design-pattern reuse, **MOMo** for modular modelling, and **OBO Foundry principles** as interoperability guidance. We follow a reuse-first, competency-question-driven process (not a claim of OBO compliance).

| Step | Method / deliverable | Artifact |
|---|---|---|
| 1. Specify | 12 functional requirements, 22 competency questions | [D1 — Specification](docs/D1-Requirements/BioPAA_D1_Ontology_Design_Specification.pdf) |
| 2. Investigate | Literature coverage and reuse/compose/extend decisions for 70 conceptual requirements | [D2 — Coverage matrix](docs/D2-Coverage/BioPAA_D2_Literature_Coverage_Matrix.xlsx) |
| 3. Select patterns | 16 candidate patterns and adaptations | [D3 — Pattern catalogue](docs/D3-Patterns/BioPAA_D3_Ontology_Design_Pattern_Catalogue.pdf) |
| 4. Model | Eight conceptual modules, interfaces and traceability | [D4 — Diagrams](docs/D4-Models/) |
| 5. Formalize | Modular OWL, RDF, SHACL profiles and SPARQL queries | [D5 — Implementation](docs/D5-Implementation.md) |
| 6. Instantiate & test | Documentary IHC fragments and synthetic positive/negative revision cases | [D6 — Examples](examples/ihc/) |
| 7. Review & maintain | Eight consolidated decisions; update models, tests and versions after feedback | [D7 — Decisions](docs/D7-Decisions/) |

## Architecture

![Conceptual module overview](docs/D4-Models/diagrams/Overview.svg)

| Module | Scope |
|---|---|
| M01 | Experimental knowledge: objectives, templates, plan versions, step descriptions |
| M02 | Biological entities: material identity, contextual participation and roles |
| M03 | Time, space and quantities: duration, units, dilution and operational location |
| M04 | Experimental workflow: ordering, dependencies, state descriptions and transitions |
| M05 | Constraints and resources: requirements, preferences, applicability and feasibility |
| M06 | Evidence and provenance: source passages, claims, extraction and uncertainty |
| M07 | Revision and validation: findings, patch scope, impact and preservation |
| M08 | Execution and evaluation: runs, observations, deviations and estimates |

OWL handles semantics, SHACL checks operational completeness, SPARQL retrieves and compares graph content, and PROV-O traces evidence and revision. The current schema uses declaration-only external signatures (PROV-O, QUDT, OWL-Time, Web Annotation, P-Plan, SHACL); OBI, EXACT2, SMART Protocols, LabOP and domain vocabularies remain reuse/alignment candidates. No full upstream imports are claimed. Scientific applicability requires expert judgment. The correction engine belongs in BioPAA-Repair, not the ontology.

## Open and test

Open `ontology/biopaa.owl` in Protégé for the merged, offline view; `ontology/biopaa-modular.owl` and its local XML catalog support modular editing. Run the existing regression suites with Python 3 and RDFLib:

```bash
python -m pip install -r requirements.txt
python tests/run_tests.py
python examples/ihc/tests/run.py
```

The archived checks matched 13/13 D5 regression cases and 26/26 D6 profile outcomes; nine competency-query smoke tests returned rows. These use a restricted local checker, **not** a standards-conformant SHACL engine. Run `python -m pip install pyshacl` and repeat both commands with `--shacl` for full-engine checks; use HermiT in Protégé for OWL DL classification. See [D5 implementation notes](docs/D5-Implementation.md) for the build command, exact dependencies and limitations.

## Next steps

Resolve D7; confirm institutional namespace and pinned external mappings/imports; run OWL DL and full SHACL validation; expand to all 22 competency questions with expected outputs; obtain biological review. See [methodology and provenance](docs/REVIEW_GUIDE.md) and [license status](LICENSE-STATUS.md). Publication of this review draft does not grant an open-source or open-data license.
