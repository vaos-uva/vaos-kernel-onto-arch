# Two-layer Ontology Architecture for Staged Specification

**Goal:** self-defined, self-validated M₂; agnostic, closed, consistent declarative M₁ satisfying M₂.

```text
M₂ ⊨ M₂       M₁ ⊨ M₂
M₁ → ontology | computation | metaphysics
```

## Start here

- [m2.meta.yaml](m2.meta.yaml): the actual meta-artefact, not a runtime architecture.
- [m1.example.yaml](m1.example.yaml) · [m1.example.symbolic](m1.example.symbolic): the same validated declarative concept in YAML and symbolic form.
- [m2-language.ebnf](m2-language.ebnf): Unicode BNF/EBNF surface grammar, also embedded in M₂.
- [Scientific presentation](../two_realm_ontology_revised_manuscript.md), [formal kernel](formal-kernel.md), [self-definition](self-definition.md), [implementation](implementation.md).

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_m2.py
PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py
```

JSON Schema means Draft 2020-12, serialized as compact JSON-compatible YAML. The same conformance/closure/witness predicate is applied to M₂ and M₁. Consistency means explicit root/named-concept witnesses, not a general theorem of ontology consistency. The codecs, schema evaluator, and finite rule interpreter are the stated trusted bootstrap, not proved by self-validation.

## Retained supplementary work

The existing architecture.spec.*, closed-model.*, symbolic-language.ebnf, vector.symbolic.tral, artifact-bundle.schema.json, vector.bundle.*, check_spec.py, and check_model.py remain unchanged. They contain the earlier four-category/controller/vector/empirical extensions and are not the active two-level core. Their checks are still available with `python3 check_spec.py`.

[content-map.yaml](content-map.yaml) records fixed Git revisions and source-note hashes. The prior documents, 192-unit map, all original symbolic blocks, and references remain recoverable. Keep the repository and refs/notes/source-manuscript when exporting; copying the active Markdown alone does not copy its history.
