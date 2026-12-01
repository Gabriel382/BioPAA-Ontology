# Review and source guide

The original D1–D7 v0.1 documents and D5 v0.1.0 / D6 v0.1 machine-readable artifacts are retained here. The repository integration does not change their scientific content or imply approval. D1 records the status at the time it was authored; subsequent deliverables now exist. D2 contains a P-Plan spelling issue corrected in D3 (`isPreceededBy`); the original workbook is unchanged.

## Method references

See D1 §6 and §8.2, and D3 §11, for the selection rationale and bibliography. The methodological choices are [LOT](https://lot.linkeddata.es/) (lifecycle), [eXtreme Design](https://ceur-ws.org/Vol-516/) (pattern-based incremental modelling), MOMo (modular modelling; citation in D1), and [OBO Foundry principles](https://obofoundry.org/principles/fp-000-summary.html) (reuse and interoperability guidance). The source literature map is Medeiros, *From Natural Language to Verifiable Experimental Knowledge: A Semantic Web Survey of Ontologies, Knowledge Graphs, and Neuro-Symbolic Laboratory Protocols*. Its 150 candidate records have not undergone full systematic screening. The full unpublished manuscript is not redistributed here.

## Review contract

- Use the eight R01–R08 questions in D7; mark A, B, D or leave pending. Link one issue to the BioPAA Project. The team owns implementation, reasoning tests and biological review.
- D5 is the active schema in `ontology/`; `examples/ihc/` preserves D6 as a self-contained snapshot against D5. Do not edit the duplicated snapshot as the authoritative ontology. Each D6 graph is an independent fixture; do not merge them into one production knowledge graph.
- The namespace `https://example.org/biopaa/ontology#` is provisional; the external signatures are declarations only. Use `metadata/external_signatures.csv` and `metadata/traceability.csv` for decisions. The 70 conceptual requirements are not 70 new OWL classes.
- Draft/ready profile acceptance is a structural review signal, not scientific approval. D6 contains three manually mapped documentary fragments and ten synthetic cases. The numeric mock changes are not laboratory settings. Source offsets refer to local excerpt snapshots; the source URLs and locators are in `examples/ihc/metadata/source_register.csv`.
- For a reproducible update, edit the model inputs and generator together, then run `python scripts/build.py`, `python tests/run_tests.py`; regenerate and revalidate the D6 snapshot explicitly if the schema changes. The original D5 generator uses D4 source snapshots. Do not manually edit both serializations and assume they are equivalent.

## Publication boundary

The owner has made the repository public to allow expert review. This package deliberately excludes `.env`, credentials, restricted laboratory data, the full survey manuscript and unlicensed upstream ontology dumps. The team must confirm consortium and third-party redistribution rights (including short D6 documentary excerpts) before pushing. No license or authorship change has been imposed. See the [license status](../LICENSE-STATUS.md).
