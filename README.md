# BioPAA-Ontology

Modular OWL ontology, SHACL constraints, competency questions and design patterns for verifiable biological experimental protocols.

**Status:** 0.1.0-dev — private research starter; no validated scientific results or production implementation are claimed.

## About BioPAA

BioPAA aims to develop and evaluate an AI-powered research assistant that helps scientists design experimental protocols in cell biology. The first target domain is immunohistochemistry (IHC). Research spans representation, extraction, planning and evaluation, with traceable evidence and explicit scientific review.

**Research axis:** Representation

## Scope

Maintain the authoritative semantic contract for the other BioPAA components: protocol descriptions, materials, quantities, workflow, constraints, evidence, revision and execution.

## Repository structure

| Path | Responsibility |
| --- | --- |
| `docs/D1-Requirements/` | Ontology design specification and requirements. |
| `docs/D2-Coverage/` | Literature coverage matrix. |
| `docs/D3-Patterns/` | Ontology design pattern catalogue. |
| `docs/D4-Models/` | Conceptual diagrams and editable source. |
| `docs/D7-Decisions/` | Consolidated expert decision register. |
| `ontology/modules/` | Eight source OWL modules; import D5 rather than inventing a replacement. |
| `ontology/imports/` | Pinned external ontology modules and license/provenance manifests. |
| `shapes/` | SHACL draft and ready profiles. |
| `mappings/` | External IRI mappings, alignment decisions and versions. |
| `examples/` | Small non-sensitive ontology fixtures, not the production KG. |
| `queries/` | Competency questions and SPARQL tests. |
| `metadata/` | Traceability from D1–D4 to implementation. |

## Getting started

Prerequisites: Git, Git LFS and Python 3.10+ for the local starter checks. Install Git LFS before staging binary files (`git lfs install`).

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
python -m unittest discover -s tests -v
```

The ZIP includes a harmless local `.env` and a tracked `.env.example` template. Copy the template if needed and fill real values only on your machine. `.env` is ignored. For browser deployments, any public configuration must be explicitly exposed at build/deploy time; `.env` is never a static-site asset. Variables are reserved for future integration and are not consumed by an unimplemented service.

## Related repositories

No required sibling repository at starter stage.

Sibling URLs assume the proposed `Gabriel382` namespace and will become usable only after those repositories exist. Use pinned releases or commits for integration; do not depend on unversioned main branches.

## Initial roadmap

- [ ] Import D1–D7 and preserve their version identifiers.
- [ ] Consolidate Valentin’s eight review decisions in D7.
- [ ] Pin the institutional namespace and external vocabulary releases.
- [ ] Run an OWL DL reasoner, full pySHACL and all competency-question tests before a release.

## Existing work

See [migration notes](docs/import-existing-work.md). Starter folders are not a replacement for existing deliverables, datasets or application source code.

## Project coordination and reproducibility

Track work in the central **BioPAA** GitHub Project. Use repository issues for actionable tasks and record component versions, configurations and evidence in each experiment. CI checks the starter repository contract, not the scientific method. Structural validation, expert approval and empirical biological outcomes are distinct.

## License and contribution

See [license status](LICENSE-STATUS.md), [contribution guide](CONTRIBUTING.md) and [security guidance](SECURITY.md). Keep this repository private until release and redistribution permissions are agreed. See `CITATION.cff` for provisional citation metadata; final authorship and citation information require approval.
