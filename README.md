# Two-Realm formal specification — version 1.0.0

This is the companion specification for the revised manuscript. All document notation is UTF-8 Unicode, not LaTeX. **JSON Schema 12 is interpreted as JSON Schema Draft 2020-12.** The schema declares `https://json-schema.org/draft/2020-12/schema`.

The package supplies a self-defined semantic contract, a structural schema, candidate vector records, and a limited inspector. It does **not** supply a construction engine, proof assistant formalization, certified numerical library, or external-reference validator.

## Files

| File | Purpose |
|---|---|
| [architecture.spec.yaml](architecture.spec.yaml) | Normative self-defined contract: grammar, semantic rules S01–S27, staged computation, and interpretation obligations |
| [architecture.spec.json](architecture.spec.json) | The same specification data tree in JSON |
| [artifact-bundle.schema.json](artifact-bundle.schema.json) | Closed JSON Schema Draft 2020-12 syntax for candidate bundles |
| [vector.bundle.yaml](vector.bundle.yaml) | Vector template, specialization, schema candidate, instance fixture, evidence declarations, and conditional bridges |
| [vector.bundle.json](vector.bundle.json) | The same vector bundle data tree in JSON |
| [check_spec.py](check_spec.py) | Limited strict parser, structural validator, selected semantic inspector, and negative tests |

The specification and its JSON mirror are specification documents, **not** artifact bundles. Apply `artifact-bundle.schema.json` to `vector.bundle.*`, not to `architecture.spec.*`. The structural schema is checked against its declared metaschema. The semantic-specification documents are parsed and compared for equality; this package does not supply a separate metaschema for those two documents.

## Run the supplied checks

From this directory:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_spec.py
```

Dependencies are Python 3, PyYAML, and jsonschema. They are available in the workspace used for this revision. No network requests are required. The helper reads the companion files, tests in-memory mutations, and prints a summary. It writes no reports and publishes no artifacts.

The repository commit records the actual validation summary. The tests can be rerun from the committed files; no generated build output is needed.

## Conformance is layered

| Level | Meaning | This package |
|---|---|---|
| L0 | UTF-8 and restricted JSON-compatible YAML/JSON parsing | Supplied parser rejects duplicate keys, non-string mapping keys, native nonfinite numbers, YAML aliases, anchors, merge keys, and explicit tags |
| L1 | JSON Schema Draft 2020-12 shape | Metaschema validation and candidate-record validation supplied |
| L2 | Cross-record and expression inspection | The subset below is supplied |
| L3 | Construction, evidence-content verification, and numerical execution | Not supplied |
| L4 | Ontology-transfer and metaphysical-model certification | Not supplied |
| L5 | Actual-world applicability and external reference | Not supplied |

Passing L0–L2 does not imply L3–L5. Even within L2, the helper checks the stated subset rather than every semantic obligation.

### Implemented inspection subset

- Unique exact identity/version pairs, reference resolution, and expected referenced kinds.
- Abstract/concrete type separation for the restricted builtin type language.
- Expression scoping and typing, including primitive arity, map binding, fold signatures, and Bool predicates.
- Parameter/derived name separation and acyclic derived definitions.
- Declared specialization substitutions and exact remaining-slot lists.
- Closure of schema types, constants/input partitioning, and preservation of already fixed values.
- Required interface and selected profile agreement, including selected operation names and type bindings.
- Canonical decimal and binary64 payload shapes, including rejection of noncanonical NaNs.
- One obligation per inherited predicate, exact syntactic open-input dependencies, static/residual classification, and unchanged residual ASTs.
- Complete derived plans and residual-check schedules, including dependency-before-use.
- Fixed-array declarations for sequence inputs, with declared element type and fixed dimension, plus the corresponding fixture input lengths.
- Exact instance input names/types and the types/names of expected derived fixture values.
- Trust-policy reference allowlists; conditional bridge/profile labels and declared source symbols.
- Refusal to certify construction, ontology transfer, checked metaphysical consistency, or external reference with this inspector.

### Not checked or certified

- Whether a primitive implementation exists or satisfies F64StrictV1.
- Whether a static predicate is true; the static evidence record remains `not_checked`.
- Whether `expected_derived` matches an actual numerical execution.
- Evidence subject-to-proof-content correspondence, certificate replay, authorization authenticity, or trusted-code correctness.
- Full logical syntax, typing, satisfiability, or truth of ontology and metaphysical statements.
- A complete proof-dependency graph or formal model witness.
- Atomic publication, memory safety, persistence integrity, concurrency, or immutability enforcement.
- Empirical validity of a referent designation or an external-reference assertion.

Fields named `formula`, `axioms`, `definition`, `statement`, `admissibility`, and similar explanatory fields are documentary text in this version. They are not parsed proof objects. A schema-valid formula string cannot promote a bridge to certified status.

## Gaps resolved in the manuscript and contract

| Previous gap | Resolution |
|---|---|
| Template publication had no rule | A template must pass scope, typing, abstract-closure, and acyclicity checks before publication |
| Static predicates could depend on unevaluated derived members | Binding evaluates schema-only derived prerequisites first |
| Dependency annotations could move difficult static checks to runtime | The exchange profile requires exactly computed syntactic dependency sets; padding and erasure are rejected |
| A record could declare itself satisfied | Evidence admission is separate from the result label; the inspector cannot publish or certify |
| Float64 values were not losslessly specified in JSON | Values use exact 16-digit bit payloads, with one canonical NaN encoding |
| YAML and JSON could differ through coercion | A restricted YAML 1.2 JSON-compatible scalar profile and same-tree checks are explicit |
| Candidate β† metadata looked like a validated object | `kind` denotes the intended category; `purpose: conformance_fixture` and `validation.result: not_executed` make the candidate status explicit |
| Ontology or metaphysical labels implied too much | Conditional transfer, consistency, and external-reference obligations remain separate |

## Normative exchange choices

### Restricted types and interfaces

Type expressions are exactly `{name: …}`, `{var: …}`, and `{seq: …}`. Abstract named types in this profile are Bool, Nat, and Int. Concrete bindings may additionally select Float64. Abstract type substitutions are closed. This deliberately narrow exchange profile does not implement alias chains, arbitrary domain type constructors, model-valued parameters, or higher-kinded types.

A template has exactly one required interface and a schema selects exactly one operation profile. A larger domain may declare a combined interface. Multiple independent profiles need an explicit extension. The core architectural proposal is not restricted to this exchange-profile choice.

### Typed values and numerical encoding

```yaml
type: {name: Nat}
value: '3'
```

```json
{"type":{"name":"Float64"},"value":{"bits":"3ff0000000000000"}}
```

Nat/Int values are canonical decimal strings. Float64 values are bit encodings, not JSON decimal approximations. Their byte order is most-significant-byte first. Both signed zeros and infinities can be encoded. Only `7ff8000000000000` represents NaN in this profile. A well-formed Float64 payload may still fail a domain predicate such as isFinite during construction.

The YAML reader preserves unquoted `yes`, `on`, and date-looking tokens as strings; it recognizes only JSON-compatible boolean/null/numeric spellings as those native scalar types. It does not enable YAML 1.1 boolean or timestamp coercions.

### Predicate identity and dependencies

A predicate is identified by its exact template reference plus local identifier. A residual validator retains the inherited AST under the selected schema interpretation. Names alone do not establish semantic equivalence.

```text
depₛ(c) = expandDerived(fv(c)) ∩ Uₛ
static(c) ⇔ depₛ(c) = ∅
residual(c) ⇔ depₛ(c) ≠ ∅
```

This is syntactic dependence, not a semantic-independence solver. For example, an expression that mentions an input but always returns true can remain residual. Unproved changes to its dependency record are not allowed. A future certified simplifier would need a versioned transformation contract.

### Candidate instance and evidence status

The vector record uses intended kind β† but is not asserted to be published. Its expected derived values are fixture metadata and cannot be supplied as runtime constructor arguments.

- `PositiveDimension3` is marked `not_checked`; it cannot discharge static publication.
- `TrustF64StrictV1` is an allowlisted declared contract, not tested implementation evidence.
- `IdentityTransfer` is an unproved assumption supporting a conditional bridge.
- `Float3OperationalBridge` is conditional, not certified.
- `InformationArtifactProfile` has conditional consistency and makes no actual-world claim.
- No external-reference assertion is supplied.

This is intentional: the records describe what a later engine would need to establish without falsely reporting that such an engine was run.

## Boundaries of the self-defined specification

The Unicode rules in `architecture.spec.*` define the proposed judgments and obligations. The JSON Schema defines the shape of their candidate artifact records. The inspector demonstrates selected mechanically checkable invariants, not a sound-and-complete decision procedure for the entire contract.

To extend the package toward a reference implementation, define an executable construction engine, an evidence checker interface with proof payloads and subject binding, a formal logic for bridge statements, and a registry publication protocol. Those extensions must preserve existing predicate identities and make any stronger guarantee explicit.
