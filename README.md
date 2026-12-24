# Two-layer Ontology Architecture for Staged Specification

**Goal:** self-defined, self-validated M₂; agnostic, closed, witnessed-consistent declarative M₁.

```text
M₂ ⊨ M₂       M₁ ⊨ M₂
M₁ → ontology | computation | metaphysics

Unicode UTF-8 / ASCII-safe notation
RFC 5234 ABNF + selected POSIX ERE lexical checks
YAML representation → AJSON load target
JSON Schema → structural validation
JSON-LD → RDF/OWL semantics; SHACL graph constraints; PROV-O provenance
```

**2.0.0 is a breaking update. No printable JSON body is active.** Semantic graph processing is declared, not executed.

## Start here

- [m2.meta.yaml](m2.meta.yaml): the actual self-conformant meta-artefact.
- [standards-stack.md](standards-stack.md): stack roles, execution status, primary standards and proposed extensions.
- [m1.example.yaml](m1.example.yaml) · [m1.ascii.yaml](m1.ascii.yaml): Unicode/ASCII-alias declarative concepts.
- [m2-language.abnf](m2-language.abnf): RFC 5234 grammar for the YAML `x-notation` scalar, also embedded in M₂.
- [Scientific presentation](../two_realm_ontology_revised_manuscript.md) · [formal kernel](formal-kernel.md) · [self-definition](self-definition.md) · [implementation](implementation.md).

## YAML/AJSON semantic resources

- [semantic-context.yaml](semantic-context.yaml): JSON-LD 1.1 mapping and PROV-O terms.
- [semantic-shapes.yaml](semantic-shapes.yaml): candidate SHACL graph constraints.
- [semantic-ontology.yaml](semantic-ontology.yaml): candidate RDF/OWL vocabulary.
- [semantic-envelope.schema.yaml](semantic-envelope.schema.yaml): another M₂-conformant M₁ schema, for the AJSON projection envelope.
- [semantic-view.yaml](semantic-view.yaml): explicit metadata projection retaining original payload objects.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_m2.py
PYTHONDONTWRITEBYTECODE=1 python3 check_semantic_profile.py
PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py
```

The first command checks actual self/conformance, closure and witnesses. The second checks AJSON structure and projection preservation, **not** JSON-LD/RDF/SHACL/OWL execution. The third checks document alignment and historical retention. The bootstrap is explicit; self-validation is not a proof of validator correctness. No runtime materialization engine or additional modelling level is required.

The five proposed metadata families, IDE/code generation, knowledge-graph/SPARQL services, governance and standards/regulatory compliance are recommendations with separate evidence requirements, not delivered capabilities.

## Retained history and supplements

[retired/m2-language.ebnf](retired/m2-language.ebnf) and [retired/m1.example.symbolic](retired/m1.example.symbolic) preserve the former surface syntax unchanged. The separate older architecture.spec.*, closed-model.*, symbolic-language.ebnf, vector.symbolic.tral, artifact-bundle.schema.json, vector.bundle.*, check_spec.py and check_model.py remain byte-identical supplementary work. They do not define the active grammar, serialization, levels or three ports. Their historical tests remain available with `python3 check_spec.py`.

[content-map.yaml](content-map.yaml) records exact Git recovery points and hashes. Keep the repository and `refs/notes/source-manuscript` when exporting; copying active Markdown alone does not copy its history.
