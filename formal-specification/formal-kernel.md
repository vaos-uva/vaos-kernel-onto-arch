# Formal kernel — M₂/M₁, stack 2.0.0

**Title:** Two-layer Ontology Architecture for Staged Specification.  
**Core:** self-defined, self-validated M₂; agnostic, closed, witnessed-consistent declarative M₁.

## K1 · Representation and languages

```text
Σ_A ⊂ Σ_U                 ASCII ⊂ Unicode scalar alphabet
UTF8 : Σ_U* → Octet*      encoding
L_N ⊆ Σ_U*               symbolic notation, defined by RFC 5234 ABNF
Y_A ──load──→ AJSON       restricted YAML representation

AJSON ≔ Null ⊎ Bool ⊎ Num₁₀ ⊎ String_U ⊎ Seq_f(AJSON) ⊎ Map_f(String_U,AJSON)
```

Num₁₀ contains exact finite decimal numbers; maps have unique keys. This is an abstract value domain, not a printable grammar. General YAML graphs are excluded. Serialized artefacts use YAML filenames; any `.json` suffix component is prohibited, case-insensitively, throughout the delivered tree. Filename legality is an additional source condition, not a change to AJSON value semantics. The selected POSIX ERE language handles ASCII identifiers only. The [ABNF](m2-language.abnf) handles `x-notation` scalars; YAML handles the surrounding serialization.

Typed notation examples are `M₂ M2 ≔ self` and `M₁ Pair ⊨ M2`; ASCII aliases are `M2 M2 := self` and `M1 Pair |= M2`. N changes only the root `x-notation` to its common ASCII token form. YAML escaping can preserve a tree exactly; aliases instead give equality after N. Arbitrary strings are not normalized.

## K2 · Meta-artefact and validation

```text
M₂ ≔ (G_N, K, R, S, P)
G_N = declared RFC 5234 notation grammar
K   = closed concept-description vocabulary
R   = finite validation-rule selection
S   = versioned standards/representation profile
P   = {ontology, computation, metaphysics}

M₁ ⊨ M₂ ⇔ VΓ₀(M₁,M₂) = pass
```

Let BΓ₀(M₂) check the dialect, self identity, supported constructors/rules/profile and recognized ABNF. For a loaded schema artefact A:

```text
VΓ₀(A,M₂)=pass ⇔ BΓ₀(M₂) ∧ WF₂₀₂₀₋₁₂(A) ∧ AcceptSchema(M₂,A)
  ∧ Identity(A,M₂) ∧ Notation(A,G_N) ∧ Lexical(A)
  ∧ LocalRefs(A) ∧ Guarded(A) ∧ ExplicitFields(A)
  ∧ RequiredDeclared(A) ∧ Witnessed(A) ∧ LocalBridgeSources(A)
```

Identity requires the selected M₂ target. M₂ identity is equal up to typed root notation normalization; other model content cannot change unnoticed. A source additionally has to load under the YAML→AJSON profile. The self and M₁ cases use the same predicate.

| Rule | Acceptance condition |
|---|---|
| draft2020-12 | A is a schema in the selected supported dialect/fragment |
| meta-conformance | A satisfies M₂ as an AJSON instance |
| local-references | Every schema `$ref` resolves to `#` or a declared root `$defs/name` |
| guarded-recursion | Non-consuming `$ref`/`allOf`/`anyOf` edges are acyclic; properties/items consume finite child data |
| explicit-object-fields | Object constraints declare/inherit `additionalProperties: false` or an explicit index schema; alternatives cannot bypass closure |
| declared-required-fields | Required names occur in the declared/reference/composition field vocabulary |
| witnessed-concepts | Root and every root `$defs` concept have an accepted `x-witness` |
| local-bridge-sources | Each port source resolves locally |
| abnf-notation | Symbolic scalar parses and matches declared names/layer/target |
| posix-lexical-profile | Concept identifiers pass the selected whole-value ASCII ERE |
| yaml-ajson-profile | Source loads as a finite, exact AJSON tree under the restricted loader |

Schema identity/profile declarations are root-scoped. Unsupported constructors, regex forms, rules and extensions fail. Resource exhaustion is not success. The limited regex and ABNF support is explicit in [standards-stack.md](standards-stack.md).

## K3 · Self-definition and consistency

```text
SelfDefined(M₂) ≔ Declared(G_N,K,R,S,P)
SelfValidated(M₂) ≔ VΓ₀(M₂,M₂) = pass

C(A) ≔ {root(A)} ∪ rootDefs(A)
Witnessed(A) ≔ ∀c ∈ C(A), recorded w_c ∈ ⟦c⟧_A
Consistent_w(A) ≔ Witnessed(A)
```

This is constructive non-emptiness under the bootstrap schema evaluator, not a proof of Γ₀ soundness or arbitrary ontology consistency. A witness is data, not a third modelling level. See [self-definition.md](self-definition.md).

## K4 · Semantic stack and ports

```text
π : AJSON_artefact → AJSON_JSON-LD-view
planned: π(A) ──JSON-LD──→ RDF graph ──SHACL──→ constraint report
                                   └─OWL──→ selected semantic consequences

B_O : M₁ → ontology
B_C : M₁ → computation
B_H : M₁ → metaphysics
```

Only π, its exact source/payload relation, the offline context lookup and its AJSON envelope are checked here. Derived views are not maintained as duplicate files. RDF conversion, SHACL, OWL and SPARQL execution are not demonstrated. SHACL constraints and OWL semantics are not additional modelling levels or bridge kinds. RDF open-world interpretation does not imply closed-record validation, and core witnesses do not establish external semantic consistency.

Port records contain a local source, external target, relation and `status: declared`. These are explicit external interpretations, not unresolved internal schema references. They do not prove target truth, computational preservation or metaphysical applicability. M₂ chooses no application ontology or runtime realization.
