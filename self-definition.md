# M₂ — self-definition and self-validation

## D1 · What the meta-artefact contains

[m2.meta.yaml](m2.meta.yaml) is both the M₂ definition and the subject of its self-validation.

| M₂ component | Field |
|---|---|
| Own identity and modelling level | $id, x-name, x-layer=M2 |
| Own meta-model | x-meta=$id |
| Constraint dialect (not another ontology level) | $schema=JSON Schema Draft 2020-12 |
| Symbolic grammar | x-grammar; exact mirror in m2-language.ebnf |
| Closed constructor vocabulary | $defs/node/properties; unknown keywords forbidden |
| Bridge-record definition | $defs/bridge; three allowed x-bridges keys |
| Validation program | x-validation; finite declared rule selection |
| Constructive consistency data | x-witness on the root and named concepts |

The BNF-form productions execute in the Lark EBNF dialect. The symbolic body is JSON; block YAML is another serialization of its data tree, not a claim that the JSON grammar parses arbitrary YAML.

Schematic surface form:

```text
M₂ M2 ≔ {…}
M₁ Pair ⊨ M2 ≔ {…}
```

The parser checks header names/levels against the body. JSON strings permit standard escapes and Unicode scalar values; identifiers use the declared ASCII token. Raw YAML is restricted to JSON-compatible values; duplicate keys, aliases/tags/merges and native nonfinite numbers fail.

## D2 · The actual self-check

```text
Γ₀ ⊢ V(M₂,M₂) = pass
Γ₀ ⊢ V(M₁,M₂) = pass
```

Γ₀ is the explicit bootstrap: UTF-8/JSON/YAML codecs, a grammar parser, a Draft 2020-12 evaluator, and the finite closure/witness rule interpreter. Rule names have the meanings in [formal-kernel.md](formal-kernel.md); they are implemented by [check_m2.py](check_m2.py), not arbitrary executable strings. Γ₀ is not a third ontology level.

M₂ declares the syntax and validation contract; the bootstrap executes it. The declared constructor vocabulary and rule list must match the supported bootstrap; unsupported extensions fail. The prototype is self-describing and self-conformant relative to Γ₀. It is not self-hosted and does not prove Γ₀ sound.

## D3 · Consistency witness

The M₂ root witness is exactly the supplied M₁ example; the M₁ root witness is a small admitted pair value. Named M₂ helper concepts have their own witnesses. Acceptance checks these values, rather than trusting a “self_validated” or “consistent” label. This establishes the bounded non-emptiness criterion, not external ontological/metaphysical truth.
