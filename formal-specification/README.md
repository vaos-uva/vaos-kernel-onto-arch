# Two-layer Ontology Architecture for Staged Specification

**Core:** M₂ ⊨ M₂; M₁ ⊨ M₂. Three M₁ ports: ontology, computation, metaphysics.

**Current count:** 27 visible files in this specification context, plus 2 hidden configuration files. The manuscript is one level above and is counted separately. The filesystem registry and other isolated root contexts are outside this specification inventory.

The lists below contain **existing files only**. Historical deleted-path records are stored in the archived Git manifest referenced by [content-map.yaml](content-map.yaml), not in its live inventory. This list is checked against both the manifest and the filesystem.

**File policy:** YAML → AJSON; no `.json` filename components, including uppercase/hidden/compound forms. Standards names and the `@json` datatype do not authorize JSON-named output files.

## Existing project files

### Documentation — 6 files

- [README.md](README.md) — Current live-file navigation; checked against the manifest and disk.
- [formal-kernel.md](formal-kernel.md) — Formal acceptance relation; local links and notation checked.
- [self-definition.md](self-definition.md) — Explicit bootstrap and self-conformance scope; links checked.
- [implementation.md](implementation.md) — Reproduction, canonical resources and version boundaries; links checked.
- [review-and-fixes.md](review-and-fixes.md) — Applied-fix evidence, current inventory review and remaining limits.
- [standards-stack.md](standards-stack.md) — Standards roles and unexecuted semantics clearly separated; links checked.

### Active core — 5 files

- [m2.meta.yaml](m2.meta.yaml) — M2 self-conformance, witnesses, stack and grammar agreement pass.
- [m1.example.yaml](m1.example.yaml) — M1 conformance and equality to the required M2 root witness pass.
- [m2-language.abnf](m2-language.abnf) — Active RFC 5234 grammar; readable/embedded mirror and recognition tests pass.
- [abnf_core.py](abnf_core.py) — Active ABNF profile recognizer; syntax and grammar regression tests pass.
- [check_m2.py](check_m2.py) — Shared AJSON codec and core validator; core regression suite passes.

### Semantic profiles/checker — 5 files

- [semantic-context.yaml](semantic-context.yaml) — Sole context definition; AJSON and offline catalog checks pass.
- [semantic-shapes.yaml](semantic-shapes.yaml) — Candidate SHACL resource; AJSON/catalog checks only, not SHACL execution.
- [semantic-ontology.yaml](semantic-ontology.yaml) — Candidate RDF/OWL resource; AJSON/catalog checks only, not inference.
- [semantic-envelope.schema.yaml](semantic-envelope.schema.yaml) — Envelope profile 3.0.0; M2 conformance, small witness and rejection tests pass.
- [check_semantic_profile.py](check_semantic_profile.py) — Projection, catalog and envelope tests pass; no graph-processing claim.

### Current inventory/audit — 2 files

- [content-map.yaml](content-map.yaml) — Current existing-file inventory only; historical manifest referenced in Git.
- [check_documents.py](check_documents.py) — Exact inventory, links, schema/module syntax and Git recovery audit.

### Retained historical supplement — 9 files (not deleted)

- [architecture.spec.yaml](architecture.spec.yaml) — Retained legacy TRAL scope record; migration and AJSON checks pass.
- [artifact-bundle.schema.yaml](artifact-bundle.schema.yaml) — Retained legacy bundle schema; AJSON-preserving migration and fixtures pass.
- [closed-model.schema.yaml](closed-model.schema.yaml) — Retained legacy model schema; migration and Draft 2020-12 checks pass.
- [closed-model.yaml](closed-model.yaml) — Retained legacy controller/contracts; typed-AST and finite dispatch checks pass.
- [vector.bundle.yaml](vector.bundle.yaml) — Retained legacy fixture; structural and semantic inspection passes.
- [symbolic-language.ebnf](symbolic-language.ebnf) — Retained legacy TRAL grammar, not the active M2 grammar; parser tests pass.
- [vector.symbolic.tral](vector.symbolic.tral) — Retained legacy source; source/AST agreement checks pass.
- [check_spec.py](check_spec.py) — Retained supplementary inspector; uses the shared YAML/AJSON codec.
- [check_model.py](check_model.py) — Retained supplementary AST/controller inspector; finite regression checks pass.

The nine supplementary files above still exist by design; they are not stale entries and do not define the active M₂/M₁ grammar or a fourth core port. Their presence explains why the current count is not just the active-core count.

## Outside the visible project-file count

- [two_realm_ontology_revised_manuscript.md](../two_realm_ontology_revised_manuscript.md) — current manuscript, one directory above.
- `.gitattributes`, `.gitignore` — two hidden configuration files; the project-root `.git/` is isolated repository metadata, not an artefact-file count.

Filesystem ownership, explicit imports/exports and the separate operations, execution and results contexts are defined in [project-root-registry.yaml](../project-root-registry.yaml). These are filesystem concerns, not additional M₂/M₁ levels. Run `PYTHONDONTWRITEBYTECODE=1 python3 operations/check_root_registry.py --self-test` from the project root to check them. The [filesystem-context guide](../operations/README.md) defines the typed execution/result records and explicit acceptance gate. Validation checks present records and declared/inline-link references; it does not execute commands, provide an OS sandbox, scan arbitrary code dependencies or authenticate acceptance decisions.

## Reproduce the review

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_m2.py
PYTHONDONTWRITEBYTECODE=1 python3 check_semantic_profile.py
PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py
# Retained historical supplement:
PYTHONDONTWRITEBYTECODE=1 python3 check_spec.py
```

ASCII examples and semantic views are derived in memory. Semantic graph conversion, SHACL validation and OWL/SPARQL execution remain **not executed**.

## If the UI still shows a deleted name

The checked list above describes the filesystem, not saved chat tabs or a cached sidebar. A deleted name in those surfaces is not evidence that the file exists. Refresh that surface; if it persists, identify the exact filename. The available file tools cannot unregister saved UI entries. Keep the repository and `refs/notes/source-manuscript` when exporting historical evidence.
