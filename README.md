# Two-layer Ontology Architecture for Staged Specification

**Core:** M₂ ⊨ M₂; M₁ ⊨ M₂. Three M₁ ports: ontology, computation, metaphysics.

**File policy:** YAML → AJSON. The `.json` filename component is prohibited throughout the delivered tree, including supplements and uppercase/hidden/compound forms. JSON Schema, JSON-LD and the `@json` datatype are standards/data-model terms, not permission to create such files.

## Read

- [review-and-fixes.md](review-and-fixes.md) — review findings, applied fixes, deduplication and current test results.
- [m2.meta.yaml](m2.meta.yaml) · [m1.example.yaml](m1.example.yaml) — self-conformant meta-model and declarative example.
- [m2-language.abnf](m2-language.abnf) — RFC 5234 grammar for the YAML notation scalar.
- [Scientific manuscript](../two_realm_ontology_revised_manuscript.md).
- [standards-stack.md](standards-stack.md) — authoritative stack roles, standards links, limitations and recommendations.
- [formal-kernel.md](formal-kernel.md) · [self-definition.md](self-definition.md) — acceptance relation and explicit bootstrap.
- [implementation.md](implementation.md) — reproduction and resource layout.

## Run

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_m2.py
PYTHONDONTWRITEBYTECODE=1 python3 check_semantic_profile.py
PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py
```

ASCII fixtures and semantic views are derived in memory, not stored as redundant snapshots. The semantic context has one definition in [semantic-context.yaml](semantic-context.yaml); graph resources use its offline catalog identifier. Semantic graph processing remains **not executed**.

## Historical supplement

The optional older TRAL supplement uses YAML-only data/schema files and shares the AJSON codec. Its separate regression command is `python3 check_spec.py`. It is not the active M₂/M₁ grammar or a fourth core port.

Superseded representations are recoverable from Git, not copied into a retired working folder. [content-map.yaml](content-map.yaml) audits migrations and historical hashes. Keep the repository and `refs/notes/source-manuscript` when exporting history.
