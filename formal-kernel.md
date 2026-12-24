# Formal kernel — M₂/M₁

**Title:** Two-layer Ontology Architecture for Staged Specification.  
**Normative scope:** the two-level declarative core, independent of any runtime or chosen external ontology.

## K1 · Meta-artefact

```text
M₂ ≔ (L, Σ, R, P)
L = declared UTF-8 BNF/EBNF grammar
Σ = closed concept/keyword vocabulary
R = declared validation rules
P = {ontology, computation, metaphysics}

M₁ : L, Σ        M₁ ⊨ M₂ ⇔ V(M₁,M₂) = pass
```

The JSON-compatible record is the artefact; JSON/YAML are serializations. The symbolic envelope identifies M₂ or states M₁'s conformance target. Grammar recognition alone does not imply conformance.

## K2 · Validation

Let B(M₂) require a valid Draft 2020-12 schema, self-reference through x-meta, a compilable declared grammar, the supported constructor vocabulary, and the complete rule selection.

```text
V(A,M₂)=pass ⇔ B(M₂) ∧ WF₂₀₂₀₋₁₂(A) ∧ AcceptSchema(M₂,A)
               ∧ LocalRefs(A) ∧ Guarded(A) ∧ ExplicitFields(A)
               ∧ RequiredDeclared(A) ∧ Witnessed(A) ∧ LocalBridgeSources(A)
```

| Declared rule | Acceptance condition |
|---|---|
| draft2020-12 | A is a valid schema in the selected dialect |
| meta-conformance | A satisfies the schema carried by M₂; metadata identifies the correct level/meta-model |
| local-references | Every $ref resolves to # or a declared root $defs/name; no external schema fetch |
| guarded-recursion | The graph of $ref and same-instance allOf/anyOf edges is acyclic; properties/items consume finite child data |
| explicit-object-fields | Object-field constraints declare/inherit additionalProperties=false or a typed index schema; alternatives cannot bypass closure |
| declared-required-fields | Required names occur in the local/reference/composition field vocabulary |
| witnessed-concepts | The root and every root $defs concept have a passing x-witness |
| local-bridge-sources | Each bridge source resolves within A |

Schema identifiers/level declarations are root-scoped; no nested rebinding. Undeclared constructors and unsupported rules fail. Finite-resource exhaustion is not success.

## K3 · Self-definition and self-validation

```text
SelfDefined(M₂) ≔ Declared(L,Σ,R,P)
SelfValidated(M₂) ≔ V(M₂,M₂) = pass
Validated(M₁) ≔ V(M₁,M₂) = pass
```

Self-validation applies the same conformance/closure/witness rules; it does not certify the interpreter that implements them. The explicit bootstrap base is specified in [self-definition.md](self-definition.md).

## K4 · Closed and consistent concepts

```text
C(A) ≔ {root(A)} ∪ rootDefs(A)
Witnessed(A) ≔ ∀c ∈ C(A), ∃ recorded w_c : w_c ∈ ⟦c⟧_A
Consistent_w(A) ≔ Witnessed(A)
```

Thus each named concept has a concrete inhabitant under the declared schema interpretation. This is not a general ontology-consistency decision procedure. Bridge targets are explicit external ports, not unresolved internal references. Arbitrary application assertions are not silently treated as proved constraints.

## K5 · Three interpretation ports

```text
B_O : M₁ ↦ ontology
B_C : M₁ ↦ computation
B_H : M₁ ↦ metaphysics
```

A port record is (source, target, relation, status=declared). Its existence/type/source checks do not establish the target's truth, computation correctness, or metaphysical applicability. M₂ fixes no such target. No fourth bridge or runtime construction pipeline defines the core.
