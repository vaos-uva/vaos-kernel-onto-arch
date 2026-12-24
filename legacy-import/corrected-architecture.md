# Two-layer ontology architecture
## Revised specification — strict-staging core

**Status:** design specification, not an implemented or mechanically verified language.

This revision preserves the abstract/concrete realms and model/object quadrants. It replaces the subtype chain with explicit transformation relations, makes abstract specialization mandatory, and separates static obligations from instance validation.

## 1. Realms and categories

| Realm | Model (`‡`) | Object (`†`) |
|---|---|---|
| Abstract (`Ω`) | `Ω‡` — reusable template | `Ω†` — named, possibly partial specialization of a template |
| Concrete (`β`) | `β‡` — fully bound concrete schema | `β†` — validated materialized instance of a concrete schema |

“Concrete” concerns representation and execution, not mathematical real numbers or necessarily physical entities. An abstract object is a symbolic specialization artifact, not a runtime instance.

The four markers identify **categories**, not types in a subtype hierarchy.

```text
                       ABSTRACT REALM                 CONCRETE REALM

MODEL                 Ω‡ Template  ···provenance···  β‡ Schema
                           │                             ▲ │
                     specialize                         │ │ instantiate
                           ▼                             │ ▼
OBJECT                Ω† Specialization ── bind ────────┘ β† Instance

Required construction path: Ω‡ → Ω† → β‡ → β†
```

The dotted template-to-schema relation records provenance only. There is no direct construction from `Ω‡` to `β‡`, or from `Ω†` to `β†`. A completely generic specialization is allowed, but it must still be explicit.

## 2. Distinct relations

| Notation | Meaning |
|---|---|
| `A →phase B` | An allowed construction step between categories |
| `P of M` | Abstract specialization `P` originates from template `M` |
| `S :: M` | Schema `S` records template `M` as its provenance root |
| `S specializes P` | Schema `S` is bound from abstract specialization `P` |
| `o := S(values)` | Attempt to validate and materialize an instance of `S` |
| `o : S` | Published instance `o` conforms to schema `S` |

`<:` is reserved for a future, separately specified subtyping system. The core defines no cross-category subtyping and no implicit schema subtyping.

## 3. Names, variables, and parameter modes

### 3.1 Type variables — `Δ`

Each type variable has kind `Type`, for example `T : Type`. A type variable may remain symbolic in `Ω‡` and `Ω†`. Every type variable must be concretely bound before publishing `β‡`.

Template identifiers and schema identifiers are not automatically admissible type arguments. Model-valued parameters and higher-kinded parameters are outside this core.

### 3.2 Value parameters — `θ`

Every value parameter is declared in `Ω‡` with a type and one of two modes:

- **`schema`**: must have a concrete value at `β‡`; may affect layout or representation.
- **`instance`**: may remain open at `β‡`; must have a value at `β†`.

`θ_name` denotes an unbound value slot. It is not a type variable, constraint, or runtime value. A parameter can be fixed earlier than its mode requires.

Example declarations:

```text
schema   dim: Nat
instance coords: Seq<T>
```

An abstract specialization may fix `dim = 3` while retaining `coords = θ_coords`. Concrete binding may select `T = Float64`, but it may not change that `dim` to `4`.

### 3.3 Identity and immutability

Each artifact has an immutable identity and version. Its parent references identify exact versions. A displayed short name is an alias for an identity/version, not sufficient provenance by itself.

Specialization cannot introduce undeclared parameters or override an existing fixed binding. A different binding requires a new sibling specialization from the template. General specialization chains and template extension are outside this core.

## 4. Abstract vocabulary boundary

Abstract definitions may refer only to:

- abstract types and interfaces;
- previously declared abstract templates;
- type variables and declared value parameters;
- typed literals, finite sequences, pure expressions, and predicates from the abstract language.

They may not refer to `β‡`, `β†`, concrete runtime types, machine addresses, or concrete implementations.

`Nat`, `Bool`, and `Seq<T>` denote abstract structures. `Float64` and a runtime array layout belong to the concrete binding environment. Abstract numeric interfaces do not silently imply exact real arithmetic.

Metadata representing an abstract artifact may occupy implementation memory. The boundary prohibits **domain-runtime materialization**, not metadata allocation.

## 5. Category definitions

### 5.1 Abstract model — `Ω‡`

```text
Ω‡ Template<Δ : Type ...>
  requires AbstractInterfaces
{
  schema parameters
  instance parameters
  ◊ predicates
  derived members
}
```

A template declares all parameter names, their modes and types, interface requirements, predicates, and derived expressions. Derived members are not input slots.

Accepting a template establishes that its declarations are well-scoped, well-kinded, and well-typed. It does not prove that every constraint set is satisfiable.

### 5.2 Abstract object — `Ω†`

```text
Ω† Prototype<remaining Δ> of Ω‡ Template<abstract type substitutions>
(
  declared parameter = abstract value or θ_slot,
  ...
)
```

An abstract object records:

1. Its exact template version.
2. Any abstract type substitutions and fixed values.
3. All remaining type variables and value slots.
4. The inherited predicates and derived expressions after substitution.

No new fields, constraints, or method contracts are introduced by specialization in this core. Alternatives are expressed as different templates or different bindings of declared parameters.

An abstract object may be fully bound or partial; it is not required to contain an unbound slot.

### 5.3 Concrete model — `β‡`

```text
β‡ Schema :: Ω‡ Template
  specializes Ω† Prototype
  binds remaining Δ to concrete types
  fixes remaining schema parameters
  selects representations and implementations
  records obligation evidence and retained predicates
```

A schema is publishable only when:

- Its provenance root equals the source specialization’s template.
- All type variables and schema-mode parameters are concretely bound.
- Fixed abstract bindings are preserved under the declared representation interpretation.
- Every abstract interface has one explicitly selected implementation.
- Every representation and derived member has a concrete type.
- Static obligations are discharged by an accepted rule or evidence mechanism.
- Every remaining instance predicate has an executable validator.

An instance parameter already fixed in `Ω†` becomes a schema constant. Otherwise it remains a required instance input. Binding cannot add fields or weaken inherited predicates.

### 5.4 Concrete object — `β†`

```text
β† Name := β‡ Schema(required instance inputs)
```

Construction validates inputs and evaluates required derived members before publishing the object. On failure, it returns a structured error and publishes no valid `β†` object. An implementation may allocate provisional storage during construction; failed construction must not expose it as a valid instance.

Published instances are immutable in this core. Mutation requires a separate transaction/revalidation protocol and is not implicitly permitted.

## 6. Constraints, expressions, and obligations

### 6.1 One role per operator

| Symbol/operator | Sole core role |
|---|---|
| `Δ` | Type-variable family |
| `θ` | Unbound value-slot family |
| `◊` | Predicate declaration |
| `↝` | Named transformation description; not executable by itself |
| `≀` | Symbolic substitution and simplification, not runtime dispatch |
| `::` | Concrete-schema provenance link to an abstract template |
| `⤓` | Constraint specialization/classification during concrete binding |
| `:=` | Validated instance-construction request |
| `⏚` | Optional runtime storage handle, not evidence of memory safety |

A derived formula uses `derived`, not `◊`. The realm marker `β` is never a constraint result.

### 6.2 Constraint lifecycle

After substitution, each predicate is classified as:

1. **Static:** depends only on bound types, schema constants, and selected implementation contracts. It must be discharged before publishing `β‡`.
2. **Residual:** depends on remaining instance inputs or their derived values. It is preserved as an executable instance validator.

Every published schema records its discharged obligations and retained validators. Classification must account for transitive dependencies through derived expressions.

A predicate cannot be erased merely because it is difficult to check. An unresolved static obligation is not converted into a runtime predicate unless it genuinely depends on runtime inputs and a faithful validator exists.

### 6.3 Checking limits

The expression language admits typed pure primitives, finite-sequence operations, bounded folds, and an acyclic graph of derived members. Unbounded recursion and arbitrary user code are excluded from the core.

Primitive operations require explicit contracts. Logical predicates return `Bool` under the selected interpretation; they are not untyped mathematical assertions that acquire an implementation automatically.

A checker may report `satisfied`, `violated`, or `unknown/unsupported` for a proof obligation. Only `satisfied` discharges it. No complete solver for unrestricted logic is promised. Static acceptance may leave the existence of any valid runtime instance unproved; that is distinct from admitting an invalid instance.

Resource exhaustion or validator failure aborts construction; it never counts as predicate success.

## 7. Interpretation, methods, and conformance

### 7.1 Binding preservation

Each concrete binding supplies an interpretation of abstract types, values, predicates, and operations into the selected representation profile.

A valid binding preserves all obligations required by its abstract contracts. Explicit refinement obligations—for example, interpreting an operation as exact addition over mathematical reals—require corresponding evidence. They cannot be satisfied merely by selecting a similarly named machine operation.

The evidence policy must distinguish mechanically checked facts, checked certificates, and explicitly trusted primitive contracts. The specification does not turn a trusted contract into a proof of its implementation.

### 7.2 Method selection

All operation implementations are selected unambiguously at `β‡`. Derived-member evaluation at `β†` uses those exact versioned implementations. The core has no unresolved virtual methods, implicit overload search, or dynamic dispatch.

### 7.3 Exact conformance

For a schema `S`, construction requires:

- Exactly its open instance-input names: no missing or extra inputs.
- Inputs of the declared concrete types and shapes.
- No implicit numeric coercions; explicit conversions occur before construction.
- No caller-supplied replacements for schema constants or derived members.
- Successful evaluation of required derived members in dependency order.
- All retained predicates evaluating to `true`.

Schema constants are supplied from the schema, not repeated by the caller. There are no implicit defaults or extension fields in the core.

Two instances containing similar data but referring to different schema versions do not automatically have the same concrete type.

## 8. Worked example: three-dimensional vector

The abstract arithmetic interface below intentionally imposes **operational**, not exact-real or ring, semantics:

```text
interface VectorArithmetic<T> {
  zero: T
  add: (T, T) -> T
  multiply: (T, T) -> T
  sqrt: T -> T
  isFinite: T -> Bool
}
```

Its primitives are pure, deterministic, and total over their declared carrier. It imposes no associativity, distributivity, exactness, or real-number interpretation. Stronger mathematical interpretations require stronger interfaces and binding evidence.

```text
# 1. Abstract template
Ω‡ Vector<T : Type>
  requires VectorArithmetic<T>
{
  schema dim: Nat
  instance coords: Seq<T>

  ◊ positive_dimension: dim > 0
  ◊ matching_dimension: size(coords) = dim
  ◊ finite_coordinates: all(isFinite(x) for x in coords)

  derived squared_length: T =
    fold_left(add, zero, [multiply(x, x) for x in coords])

  derived length: T = sqrt(squared_length)

  ◊ finite_squared_length: isFinite(squared_length)
  ◊ finite_length: isFinite(length)
}

# 2. Named abstract specialization
Ω† Vec3<T : Type> of Ω‡ Vector<T> (
  dim = 3,
  coords = θ_coords
)

# 3. Concrete schema
β‡ Float3Vector :: Ω‡ Vector
  specializes Ω† Vec3
  binds T = Float64
  preserves dim = 3
  selects VectorArithmetic<Float64> = F64StrictV1
  represents coords as Array<Float64, 3>
  ⤓ positive_dimension: discharged by evaluating 3 > 0
  ⤓ matching_dimension: retained as an input-shape validator
  ⤓ finite_coordinates: retained
  ⤓ finite_squared_length: retained
  ⤓ finite_length: retained

# 4. Concrete instance
β† MyVector := β‡ Float3Vector(
  coords = [1.0, 2.0, 3.0]
)
```

### Concrete arithmetic profile: `F64StrictV1`

- Carrier: IEEE 754 binary64 values, including infinities and a canonical quiet NaN.
- `zero`: positive zero.
- `add`, `multiply`, and `sqrt`: binary64 operations with round-to-nearest, ties-to-even, and correctly rounded results under that profile.
- Invalid-operation results are canonical NaN; overflow produces the corresponding infinity; floating-point exceptions do not trap.
- No reassociation, fused-operation substitution, extended-precision intermediates, or flush-to-zero behavior is allowed.
- `isFinite` is true exactly for finite values.
- The fold proceeds left to right in coordinate order.

For this input, `squared_length = 14.0`; `length` is the profile’s rounded square root of `14.0`, approximately `3.7416573867739413`. No claim of exact real-valued length is made.

The representation adapter checks the input length before treating the sequence as a fixed array. NaN, infinite coordinates, and finite coordinates whose computed results overflow are rejected by the retained predicates. Derived members are evaluated only after prerequisite input and shape checks pass.

This is a precise implementation contract, not a claim that a runtime has already been tested against it. A runtime that cannot enforce the profile must reject this binding or select a separately named, compatible profile.

## 9. Validation and rejection rules

| Stage | Acceptance requirements | Representative rejection |
|---|---|---|
| `Ω‡` | Scoped declarations, correct kinds/types, abstract-only references, acyclic derived members | Template refers to a concrete schema |
| `Ω†` | Declared names only, valid substitutions, consistent fixed bindings | Specialization introduces an undeclared `radius` |
| `β‡` | Mandatory source specialization, complete static bindings, implementations selected, obligations handled | Binds `Vec3` with `dim = 4`, or leaves `T` unresolved |
| `β†` | Exact inputs/types/shapes, successful derived evaluation, all residual predicates true | Supplies two coordinates or a nonfinite value |

A direct `Ω‡ → β‡` construction is rejected even if all bindings are present. A binding tool may automatically create and record a generic `Ω†`, but it may not omit that artifact from provenance.

## 10. Branching, evolution, and runtime boundaries

### Multiple realizations

One `Ω†` may have several concrete schema bindings with different representations or implementation profiles. Each binding must independently satisfy the template’s contracts. Branching is **multiple realization**, not automatic subtype polymorphism or interchangeability.

### Change propagation

1. Editing an artifact creates a new version; existing versions remain immutable.
2. Existing artifacts remain attached to their original dependency versions.
3. Adopting a new upstream version requires constructing and validating successor artifacts.
4. A mutable “current” alias may mark its downstream targets stale; they cannot be presented as validated against the new upstream version without revalidation.
5. Moving an existing instance to a successor schema requires an explicit migration followed by complete target-schema validation. Failed migration leaves the original instance unchanged.

There is no silent regeneration of live objects.

### Memory and safety

`β†` materialization follows the selected runtime’s storage model. `⏚` may record a handle or persistent identifier, not necessarily a raw address. Type/constraint validation does not establish memory safety, isolation, resource bounds, or concurrency safety; these require separate runtime mechanisms.

## 11. Ontological interpretation

The four categories distinguish **descriptions**, not a claim that abstract entities and concrete runtime values inhabit a common subtype chain:

- `Ω‡` denotes a family of admissible descriptions under its interface assumptions.
- `Ω†` restricts that family through declared substitutions.
- `β‡` denotes a selected representation and its admissible concrete states, as defined by its constants, implementations, and validators.
- `β†` denotes one validated immutable state conforming to that schema version.

Binding relates an abstract description to a concrete interpretation; instantiation selects an admitted concrete state. Runtime identity, conceptual identity, and any external referent remain distinct. Claims that an instance represents a real-world entity require an explicit application mapping, outside this core.

## 12. Core invariants

1. **Category separation:** phase transitions are not subtype relations.
2. **Abstract closure:** abstract definitions contain no concrete references.
3. **Mandatory provenance:** every `β†` traces through `β‡` and `Ω†` to an exact `Ω‡` version.
4. **Declared parameters only:** specialization cannot invent inputs or override fixed values.
5. **Complete static binding:** no unresolved type variables or schema-mode slots exist in a published `β‡`.
6. **No lost predicates:** every inherited predicate is discharged or faithfully retained; unsupported obligations block publication.
7. **Complete instance binding:** a published `β†` contains no unbound slots and satisfies its schema’s validators.
8. **Explicit arithmetic:** implementation profiles do not silently acquire mathematical laws.
9. **Stable validity:** published instances and their dependency versions are immutable.
10. **Qualified guarantees:** runtime safety, proof completeness, and real-world correspondence are not inferred from the four-layer notation.
