# Two-layer ontology architecture: consistency review

## Overall assessment

The abstract/concrete × model/object decomposition is coherent as a **staged modeling architecture**. The current specification is not yet a consistent formal type system: it mixes phase transitions with subtyping, gives incompatible accounts of specialization dependencies, and leaves several parameter and constraint rules undefined.

These issues are repairable without abandoning the four quadrants. The most important decision is whether every concrete schema must pass through an explicit abstract-object specialization.

This review evaluates the supplied version only. The stated improvements over a previous version cannot be verified without that version.

## 1. Phase ordering is not subtyping — critical

**Affected rule:** `Ω‡ <: Ω† <: β‡ <: β†`.

A template, a partially bound specialization, a concrete schema, and an instance are different categories of entity. Their order in a development process does not establish a substitutability relation. In particular, an instance is not ordinarily a supertype of its schema.

**Recommended repair:** separate three relations:

- `A →phase B`: an allowed transformation between stages.
- `x : S`: an instance conforms to a schema or specification.
- `S₁ <: S₂`: genuine schema/type subtyping, if the language supports it.

Retain `Ω‡ →phase Ω† →phase β‡ →phase β†` as a workflow rule, not a subtype chain. The rule “every β‡ has an Ω‡ parent” is a provenance requirement; it does not by itself define subtyping.

## 2. Mandatory staging conflicts with the binding definitions — critical

The pipeline requires `Ω‡ → Ω† → β‡ → β†`, but the definition and examples of `β‡` bind directly to `Ω‡`. No input from a particular `Ω†` is identified. The quadrant diagram also labels `Ω† → β†` with `:=`, bypassing schema selection.

There are two coherent policies:

1. **Strict staging:** every `β‡` is produced from a named `Ω†` specialization and retains provenance to its originating `Ω‡`.
2. **Optional specialization:** `β‡` may bind directly to `Ω‡`; `Ω†` is an optional partial-binding artifact.

**Recommendation:** use strict staging to preserve the stated phase-locked design. Define concrete binding as an operation that consumes both the abstract specialization and the remaining type/static bindings. Keep `::` as a link to the originating template, but do not treat that link as the complete binding input.

In the quadrant diagram, label the lower horizontal relation “materializes through a selected β‡,” not simply `:=`. A provenance relation may skip intermediate nodes visually; an executable transition must not silently do so.

## 3. Type arguments and value parameters are conflated — high

The declaration `Ω† [Model]<Δ=Ω‡> (θParams)` suggests that type variables are assigned abstract model definitions. That is valid only if the system explicitly gives model definitions a type/kind that can be used as a type argument. No such rule is supplied.

Similarly, `Shape<T=Circle>` and `Shape<T=Float>` appear to use the same parameter for shape identity and coordinate representation. This is not necessarily contradictory, but its intended kind is unclear. `T=θ Numeric` more directly mixes a type variable, a value-slot marker, and an apparent numeric constraint.

**Recommended repair:**

- Give each `Δ` variable an explicit kind, such as `T : Type`.
- Give each `θ` slot an explicit value type.
- Use a separate declaration for bounds, such as `requires Numeric<T>`.
- If model-valued parameters are needed, introduce their kind and admissible arguments explicitly.

Use `Circle` as a model identifier and `Float64` as a representation type unless the specification deliberately defines another interpretation.

## 4. The examples violate parameter provenance — high

Axiom 3 permits an abstract object to use only parameter slots declared by its abstract model. However:

- `Shape<T> { area: ◊Formula }` does not declare `radius`, which the abstract object introduces.
- `Vector<T>` declares `coordinates`, while the abstract and concrete objects use `coords`.
- `dim` appears inside `◊dim` without an explicit parameter declaration.
- `θ_i` is used in the length formula without a declared relationship to the coordinate field.

These are substantive under a closed-schema interpretation, not merely cosmetic notation differences.

**Recommended repair:** declare every field and parameter at `Ω‡`; use one field name consistently; write the formula over that declared field. If extension is intended, define an explicit extension mechanism rather than silently introducing slots.

## 5. Constraint notation has several incompatible jobs — high

`◊` denotes constraint declaration, formula placeholders, virtual methods, and dimension expressions. These roles have different checking and execution semantics. The expression `◊→β` also treats the real-realm marker as though it were a constraint result or representation.

Furthermore, resolving **all** constraints at schema-binding time is generally incompatible with constraints that depend on values supplied only at `β†`.

**Recommended repair:** distinguish:

- **Well-formedness conditions:** checked when accepting a template or partial specialization.
- **Static obligations:** discharged when choosing concrete types, fixed dimensions, or implementations.
- **Residual predicates:** retained in `β‡` and checked against instance values.
- **Derived expressions/methods:** computations with their own typing, purity, and dispatch rules.

Do not describe a derived formula as a predicate unless it actually asserts a condition. Replace `◊→β` with a named resolution operation whose possible outcomes are defined: discharged, retained as a runtime predicate, or rejected/unsupported. An unresolved proof obligation must not silently count as satisfied.

## 6. Abstract purity needs a vocabulary boundary — medium

“No real-layer reference in abstract definitions” is compatible with abstract mathematics and abstract numeric interfaces. It becomes unclear when examples use `Float`, `Circle`, `Numeric`, square roots, and array notation without assigning them to a realm.

**Recommended repair:** define a permitted abstract vocabulary and a separate concrete binding environment. For example, `Numeric<T>` may be an abstract interface, whereas `Float64` is selected only during concrete binding. A name such as `Circle` is not intrinsically abstract or concrete; its declaration determines which it is.

Abstract types also need not coincide with machine arithmetic. If formulas express ideal real arithmetic but implementations use floating point, specify whether the binding promises exact interpretation, approximation, or a stated error contract.

## 7. “Abstract object” needs precise identity and semantics — medium

The description alternates between parameterized instances, prototypes, partial applications, and objects with virtual methods. These concepts overlap but are not interchangeable.

**Recommended repair:** define `Ω†` as a **named partial specialization of an Ω‡ template**, with:

- the originating template;
- substitutions already made;
- remaining type variables and value slots;
- inherited and specialized constraints;
- optional symbolic computations.

State whether substitutions may be overridden and whether specialization preserves an identity or creates a new artifact. In this interpretation, an abstract object need not be a runtime object, and “virtual application” need not imply runtime virtual dispatch.

## 8. Binding and dispatch require preservation conditions — medium

No supplied rule guarantees that a concrete binding preserves abstract constraints or that an implementation satisfies a declared method contract. “Concrete method dispatch” is currently a property label, not a defined operation.

**Recommended repair:** a valid binding must establish that the concrete representation and selected implementations meet the abstract obligations under the chosen semantic interpretation. Define implementation selection explicitly; require uniqueness or an ambiguity-resolution rule. If implementation bodies are postponed until `β†`, say so and revise the phase guarantees accordingly.

## 9. Several claimed benefits are implementation policies, not consequences — medium

| Claim | Consistency issue | Defensible replacement |
|---|---|---|
| Ω layers have no allocation | A tool representing symbolic artifacts normally allocates memory. | Ω entities have no *domain-runtime materialization*; their metadata may occupy memory. |
| β† provides memory safety | Complete substitution does not imply memory safety. | Memory safety depends on the runtime, representation, ownership rules, or another explicit mechanism. |
| Abstract exploration is risk-free | Symbolic execution or user-defined computations can diverge or have effects unless restricted. | Exploration avoids domain instantiation; termination and effect safety require separate restrictions. |
| Ω‡ changes automatically update β‡ | An edit can invalidate a binding. | Track dependencies, invalidate affected bindings, and revalidate before publishing replacements. |
| β‡ changes regenerate β† | Existing values may require migration, defaults, or rejection. | Use explicit versioning and migration policies; do not silently replace live objects. |

These stronger claims should be presented as design goals unless supporting mechanisms are specified.

## 10. Exact schema matching and polymorphism need scope — medium

“β† must match β‡ schema exactly” may prohibit extra fields, but it does not say whether it also prohibits subtype-valued fields, coercions, defaults, or derived fields. Meanwhile, projection to several schemas does not alone establish a polymorphic substitution rule.

**Recommended repair:** define conformance in terms of permitted fields, value types, predicates, defaults, and derived members. Define projections as named binding alternatives from the same `Ω†`, not as subtype relationships unless substitutability is separately established.

## Minimal consistent revision

The following is illustrative pseudonotation, not an executable language. It preserves strict staging and separates type bindings from value-slot bindings.

```text
Ω‡ Vector<T : Type>
  requires RealLike<T>
{
  dim: Nat
  coords: Seq<T>
  constraint dim > 0
  constraint size(coords) = dim
  derived length: T = sqrt(sum(x*x for x in coords))
}

Ω† Vec3<T> of Ω‡ Vector<T> (
  dim = 3,
  coords = θ_coords
)

β‡ Float3Vector :: Ω‡ Vector
  specializes Ω† Vec3
  binds T = Float64
  fixes dim = 3
  implements RealLike<Float64> under a declared arithmetic contract
  field coords: Array<Float64, 3>
  derived length: Float64

β† MyVector := β‡ Float3Vector(
  coords = [1.0, 2.0, 3.0]
)
```

Here `dim` and `coords` originate in the template. `Vec3` binds a declared value parameter and leaves a declared coordinate slot open. `Float3Vector` selects a representation and implementation. `MyVector` supplies the remaining value. The abstract arithmetic contract and floating-point interpretation still need explicit definitions; the notation does not establish their compatibility by assertion alone.

### Revised invariants

1. Abstract declarations refer only to the permitted abstract vocabulary.
2. Every `Ω†` identifies one originating `Ω‡` and uses only its declared variables and slots.
3. Every `β‡` identifies a source `Ω†` and its originating `Ω‡`; its binding evidence and substitutions are recorded.
4. A `β‡` has no unresolved type variables or representation-critical parameters. Remaining instance-value slots and their predicates are explicit.
5. A `β†` supplies or derives every required value and satisfies its schema’s retained predicates; it contains no unresolved symbolic slots.
6. Binding preserves the applicable abstract contracts under the declared interpretation.
7. Changes invalidate dependent artifacts until revalidated or explicitly migrated.

### Revised phase validation

| Stage | Required validation |
|---|---|
| `Ω‡` | Declarations are well-scoped and well-kinded; constraints and computations are well-typed; abstract-vocabulary restrictions hold. |
| `Ω†` | Substitutions have the right kinds/types; no undeclared slots are added; remaining obligations and variables are recorded. |
| `β‡` | Required type/static choices are complete; implementations are selected; static obligations are discharged or explicitly rejected; runtime predicates are retained. |
| `β†` | Required values are complete and schema-conformant; retained predicates pass; runtime-specific allocation and dispatch rules hold. |

“Verify constraint logic” should not promise automatic satisfiability checking for an unrestricted logic. Select a supported constraint language and define how unknown or unsupported cases are handled.

## Recommended disposition

**Keep:** the four-quadrant decomposition, distinct type/value parameters, provenance requirements, and staged validation.

**Revise first:** the subtype chain, mandatory specialization path, parameter declarations, and constraint lifecycle.

**Specify next:** arithmetic and method semantics, schema conformance, versioning/migration, and the runtime guarantees actually enforced.

With these revisions, the proposal can serve as a consistent architecture for staged modeling and materialization. Its designation as an ontology additionally calls for an explicit account of what entities and relations denote; that semantic account is not supplied by phase markers alone.
