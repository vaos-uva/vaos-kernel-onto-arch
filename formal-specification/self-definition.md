# M₂ — self-definition and self-validation

## D1 · Declared content

[m2.meta.yaml](m2.meta.yaml) is both the meta-model definition and the subject of its self-check. It is block YAML loaded to AJSON, not a printable JSON body.

| Component | Field |
|---|---|
| Identity and level | `$id`, `x-name`, `x-layer: M2` |
| Own meta-model | `x-meta` equals `$id` |
| Constraint dialect | `$schema`: JSON Schema Draft 2020-12 |
| Own symbolic declaration | `x-notation`: `M₂ M2 ≔ self` |
| Notation grammar | `x-grammar`: RFC 5234 ABNF; readable mirror [m2-language.abnf](m2-language.abnf) |
| Closed constructor vocabulary | `$defs/node/properties` |
| Port definition | `$defs/bridge`; only three `x-bridges` keys |
| Validation policy | `x-validation`: supported finite rule selection |
| Encoding/serialization/semantic stack | `x-stack`: pinned resources, versions and execution status |
| Constructive consistency data | Root/named-concept `x-witness` |

The M₁ declaration is a YAML field such as `x-notation: M₁ Pair ⊨ M2`; its other fields are ordinary YAML mappings. There is no symbolic prefix followed by an embedded printable body. The ABNF defines this scalar language, while the YAML specification defines serialization.

ASCII aliases are available at the typed notation field. YAML Unicode escapes also permit ASCII-only serialization without changing loaded strings. These mechanisms are distinguished and tested; no global replacement touches application values.

## D2 · Explicit bootstrap

```text
Γ₀ ⊢ V(M₂,M₂) = pass
Γ₀ ⊢ V(M₁,M₂) = pass
```

Γ₀ consists of UTF-8 decoding, the restricted YAML→AJSON loader, a recognizer for the used RFC 5234 ABNF subset, a POSIX ERE processor for the selected lexical profile, the Draft 2020-12 evaluator and the finite closure/guard/witness rule interpreter. It is not M₃.

[check_m2.py](check_m2.py) implements the rule meanings in [formal-kernel.md](formal-kernel.md). Rules and constraints are declarations, not embedded host-code strings. The declared vocabulary, rule list and stack must match bootstrap support. Unknown extensions are not silently accepted.

Exact decimals use a host-number adapter preserving the standard meaning of JSON Schema `integer` across validator/reference dispatch. The two admitted schema regex patterns lie in a tested ECMA-262/Python intersection; POSIX ERE remains a separate identifier check. These implementation limits are part of Γ₀, not hidden standard-equivalence assumptions.

The prototype is self-describing and self-conformant relative to Γ₀. It is not self-hosted and does not prove Γ₀ correct. JSON-LD, RDF, SHACL, OWL and SPARQL processors are **not** in the executed bootstrap. Their declared resources do not become executed checks merely because M₂ lists them.

## D3 · Constructive witness and semantic boundary

The M₂ root witness is exactly [m1.example.yaml](m1.example.yaml); the M₁ root witness is an admitted pair value. Both named M₂ helper concepts also have witnesses. Acceptance checks values rather than trusting a `self_validated` or `consistent` label.

The semantic-envelope schema is another admitted M₁ concept with a small witness projecting a valid null-valued model. Shared context lookup and derived views avoid independent copies. Its structural envelope check and exact projection check are not SHACL validation. Ontology, computation and metaphysics remain optional declared M₁ ports; no external interpretation is certified by self-validation.
