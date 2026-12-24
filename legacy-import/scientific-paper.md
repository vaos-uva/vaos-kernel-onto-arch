# A Two-Realm, Four-Category Ontology Architecture for Staged Specification and Materialization

**Manuscript type:** conceptual methods paper  
**Status:** reusable draft; no implementation, benchmark, or machine-checked proof is reported  
**Authors and affiliations:** to be supplied by the authors

## Abstract

A reusable modeling architecture must distinguish a domain description from a selected representation and from the values that inhabit that representation. This paper specifies a two-realm architecture with four artifact categories: abstract templates (`Ω‡`), named abstract specializations (`Ω†`), concrete schemas (`β‡`), and validated materialized instances (`β†`). Construction follows a mandatory specialization–binding–instantiation path. Phase transitions, provenance, and instance conformance are defined as different relations rather than a single subtype hierarchy. Type variables are separated from value parameters, whose modes determine whether binding is required at schema construction or instance construction. Constraint processing preserves each inherited predicate as either a discharged static obligation or an executable residual validator. Concrete bindings identify representation profiles and operation implementations, while immutable artifact versions make dependency histories explicit. A three-dimensional vector example illustrates the architecture under a declared floating-point interpretation without assuming exact real arithmetic. Conditional preservation arguments explain which properties follow from the construction rules and which depend on trusted implementations. The contribution is a reusable specification discipline and associated conformance requirements. Performance, usability, interoperability, and implementation correctness remain matters for evaluation.

**Keywords:** ontology architecture; staged modeling; specialization; schema binding; constraint validation; provenance

## 1. Introduction

Consider a vector described independently of a storage format. Its template may declare an element type, a dimension parameter, and a relation between that dimension and its coordinates. A specialization may fix the dimension while leaving the element type unresolved. A concrete schema must select that type and a representation. An instance must then supply coordinates that satisfy the resulting requirements. Treating these artifacts as interchangeable obscures when a decision becomes binding and where a failed obligation should be reported.

This paper addresses that design problem through two distinctions. The first separates abstract descriptions from concrete representations. The second separates models from objects within each realm. Their combination yields four categories, but it does not imply four consecutive levels of classification. A transformation between categories is not itself an instance-of relation or a subtype relation.

The terminology is informed by ontology engineering, where Gruber describes a representational vocabulary for a shared domain of discourse and addresses portability across representation systems [1]. The present architecture is narrower than a complete domain ontology: it specifies how descriptions are specialized, interpreted, and materialized. It does not determine which domain concepts an application should adopt or how a digital object corresponds to an external entity.

The question examined here is: **what explicit construction and validation rules allow the four categories to be reused without conflating symbolic parameters, representation decisions, and runtime values?** The answer is a strict-staging core with typed parameters, mandatory provenance, and a constraint lifecycle that does not discard obligations at phase boundaries.

In this paper, we define the artifact categories and their construction rules, present an illustrative vector realization, and derive limited preservation properties relative to stated assumptions. We also specify the evidence needed before stronger claims about an implementation would be justified. The architecture is offered as a design proposal; priority over existing modeling systems and empirical superiority are not claimed.

## 2. Related foundations and scope

### 2.1 Ontology portability and modeling levels

Gruber’s translation approach connects a shared ontology specification with specialized knowledge-representation systems while addressing preservation of declarative content [1]. That work motivates a separation between a shared description and its particular representation. The architecture developed here adopts this separation as a construction boundary, with an explicit specialization artifact between a reusable template and a concrete schema.

Atkinson and Kühne examine how metamodel levels are created and related and develop principles for multilevel metamodeling [2]. Their treatment is relevant to the need for precise modeling relations. The present proposal does not identify its four categories with a conventional four-level metamodeling stack. Its principal edges describe specialization, representation binding, and instance construction. A separate classification hierarchy could be added, but is not supplied by the phase ordering.

### 2.2 Specialization, contracts, and provenance

Partial evaluation produces a residual program from a program and some known inputs, leaving the remaining inputs for later execution [3]. The abstract-object stage uses a related idea: a specialization records known substitutions and identifies what remains unresolved. This is a design analogy, not a claim that the proposed notation implements a general partial evaluator or inherits a particular evaluator’s correctness result.

Meyer’s account of design by contract gives assertions an explicit role in software construction [4]. Here, predicates and interface obligations form the acceptance conditions for artifacts. A predicate depending on instance data must survive concrete binding unless a justified transformation discharges it.

PROV-DM provides concepts for entities, activities, and derivations [5]. Artifact versions and construction activities could be exported using those concepts. However, the architecture’s specialization relation is not automatically PROV’s `specializationOf` relation: the latter has its own semantics. Any mapping must distinguish a construction dependency from a more specific description of the same thing. Provenance records in this proposal are separate from the evidence that a binding satisfies its contracts.

### 2.3 Contribution boundary

The contribution is the explicit combination of four artifact roles with a mandatory construction path, mode-sensitive binding, and obligation preservation. The paper does not introduce an unrestricted theorem prover, a memory-safety discipline, or a general subtyping calculus. Its formalization is an abstract specification with conditional arguments, not a mechanized language metatheory. The five references provide selected foundations rather than a systematic coverage of related systems.

## 3. Architecture and notation

### 3.1 Two realms and four artifact categories

Table 1 defines the categories. “Concrete” means committed to a representation and execution interpretation; it does not mean a mathematical real number or necessarily a physical object.

**Table 1. Artifact categories.**

| Realm | Model category | Object category |
|---|---|---|
| Abstract (`Ω`) | `Ω‡`: reusable template | `Ω†`: named, possibly partial specialization |
| Concrete (`β`) | `β‡`: bound concrete schema | `β†`: validated materialized instance |

The required construction path is

\[
\Omega^{\ddagger}
\xrightarrow{\mathrm{specialize}}
\Omega^{\dagger}
\xrightarrow{\mathrm{bind}}
\beta^{\ddagger}
\xrightarrow{\mathrm{instantiate}}
\beta^{\dagger}.
\tag{1}
\]

The Unicode notation in examples and the mathematical superscripts identify the same categories. Equation (1) orders construction operations; it is not a subtype chain.

Every concrete schema identifies a source abstract specialization and that specialization’s template. Direct template-to-schema construction is excluded. A tool may create an identity specialization automatically when no abstract values are fixed, provided that specialization remains an explicit artifact in the provenance record.

### 3.2 Relations with separate meanings

The expression `P of M` identifies the template of an abstract specialization. `S :: M` records a concrete schema’s template root, and `S specializes P` identifies its immediate specialization source. Neither relation asserts subtyping. The expression `o := S(v)` requests construction; `o : S` asserts that a published object conforms to a particular schema version.

The notation `<:` is reserved for a separate subtyping extension. Similar field layouts or a common abstract origin do not establish substitutability. One abstract specialization may support several concrete schemas, but each binding must independently meet the applicable obligations.

### 3.3 Abstract closure and artifact identity

Abstract artifacts may use declared abstract types, interfaces, and previously defined abstract templates. They may also use typed literals and the restricted expression language defined below. They may not reference concrete schemas, materialized instances, machine addresses, or concrete runtime types.

Each artifact has an immutable identity and version, and every dependency identifies an exact version. Human-readable names may be mutable aliases; they are not substitutes for versioned references. Abstract artifacts may occupy metadata storage. The abstract/concrete boundary concerns domain materialization rather than whether a modeling tool allocates memory.

## 4. Formal specification

### 4.1 Templates and parameter modes

A template is described by the record

\[
M=(\mathrm{id},\Delta,P_s,P_i,I,C,D),
\tag{2}
\]

where `Δ` is a finite family of type variables of kind `Type`; `P_s` and `P_i` are disjoint families of typed value parameters with schema and instance modes, respectively; `I` contains abstract interface requirements; `C` contains named Boolean predicates; and `D` contains typed derived expressions. All names are unique within their respective declared namespaces, and references resolve unambiguously.

Type variables may remain symbolic in abstract artifacts but must be concretely bound before publishing a schema. Schema-mode parameters must also be fixed by that point because they may affect representation. Instance-mode parameters may remain open until object construction. Either mode may be bound earlier. A derived member is computed and cannot be supplied as an input parameter.

The symbol `θ_p` denotes an unresolved value slot for declared parameter `p`. It is distinct from a type variable, a predicate, and a concrete value. Template identifiers are not automatically admissible type arguments. Model-valued and higher-kinded parameters are outside this core.

A template is well formed when its declarations are scoped and typed, its abstract references are permitted, and its derived-member dependency graph is acyclic. Acceptance does not assert that its predicates have a satisfying assignment.

### 4.2 Abstract specializations

An abstract specialization is a record

\[
P=(\mathrm{id},M,\sigma),
\tag{3}
\]

where `σ` is a kind- and type-correct partial substitution over the template’s declared variables and value parameters. Type substitutions remain within the abstract vocabulary. Unassigned parameters remain explicit slots. Substitution is capture avoiding, and references to the template identify its exact version.

A specialization may not introduce fields, alter parameter modes, weaken predicates, or replace derived expressions. Its predicates and computations are inherited under substitution. Once a binding is fixed, downstream construction cannot override it. A different abstract choice requires a new sibling specialization from the template. General specialization chains are not included in the core.

These restrictions make an abstract object a named description with recorded commitments. It need not be a runtime object and need not retain any unresolved variable.

### 4.3 Concrete binding

Concrete binding takes a specialization and a binding environment:

\[
\operatorname{bind}(P,B)\Downarrow S
\quad\text{or}\quad
\operatorname{bind}(P,B)\Downarrow \operatorname{error}(e).
\tag{4}
\]

The environment `B` supplies the remaining concrete type choices, schema values, representation adapters, selected operation implementations, and obligation evidence. Together with `σ`, it defines a concrete interpretation `μ` that must preserve the specialization’s existing commitments. Binding evidence must justify any conversion of a fixed abstract value into its representation.

A published schema `S` records its source specialization, template root, concrete types, constants, open instance inputs, derived-member plan, validators, and evidence references. All type variables and schema-mode parameters are resolved. Every abstract operation has one unambiguously selected, versioned implementation. An instance parameter already fixed in the specialization is a constant; an unfixed instance parameter remains a required input. Implementations are selected at schema construction, not through unresolved runtime dispatch.

Binding may refine representation but may not add application fields or weaken inherited requirements. A representation adapter may impose structural checks needed to realize an abstract type, provided these checks do not silently exclude abstractly admitted values unless the declared binding contract permits that restriction. A bounded or partial representation therefore needs an explicit admissibility or refinement contract.

### 4.4 Constraint classification

After substitution and interpretation, every inherited predicate retains its identity. Let `U_S` be the set of open instance inputs. Let `dep(c)` be a conservative dependency set for predicate `c`, expanded transitively through derived members. Predicates are classified as

\[
C_s=\{c\mid \operatorname{dep}(c)\cap U_S=\varnothing\},
\qquad
C_r=\{c\mid \operatorname{dep}(c)\cap U_S\ne\varnothing\}.
\tag{5}
\]

Each predicate appears in exactly one class, and their union is the interpreted inherited predicate family. Additional interface and representation obligations are tracked separately; they cannot be hidden by partitioning `C`.

Every static predicate in `C_s` must be discharged before schema publication. Every residual predicate in `C_r` must have a faithful executable validator. Dependency analysis may conservatively retain a predicate that could be simplified, but it may not omit a dependency and thereby discharge an instance-dependent requirement without valid evidence.

A checker may return `satisfied`, `violated`, or `unknown/unsupported`. Only `satisfied` discharges an obligation. Unknown static obligations prevent publication. A requirement does not become a runtime check merely because static proof is difficult. It can be residual only when its actual dependency and validator justify that treatment.

### 4.5 Expression and evidence model

The core expression language contains typed pure primitives, finite sequences, bounded folds, and acyclic derived expressions. It excludes unbounded recursion and arbitrary user code. Primitive contracts specify total, deterministic behavior over their carriers; resource exhaustion remains an implementation failure rather than a semantic value.

Evidence records distinguish mechanically checked facts, checked certificates, and explicitly trusted primitive contracts. A declaration that an implementation is trusted does not prove its code correct. Likewise, a concrete operation named `add` does not satisfy exact real addition unless the abstract contract requires that interpretation and the binding supplies the necessary evidence.

The architecture does not require a complete satisfiability procedure. A schema with no valid instances may pass the available static checks if no failed obligation is admitted and all remaining predicates are retained. This is different from accepting an invalid instance.

### 4.6 Instance construction

For schema `S` and input map `v`, instance construction has the judgment

\[
\operatorname{instantiate}(S,v)\Downarrow o:S
\quad\text{or}\quad
\operatorname{instantiate}(S,v)\Downarrow\operatorname{error}(e).
\tag{6}
\]

Construction first verifies that `v` supplies exactly the open instance inputs. Types and structural conditions are checked before any computation that relies on them. Constants come from the schema; callers may not replace constants or derived members. The core has no implicit coercions, extension fields, or defaults.

Derived members are evaluated in dependency order. Every residual predicate must then evaluate to `true`, with earlier validation permitted when its prerequisites are available. Evaluation failure, unsupported validation, and resource exhaustion cause rejection. A successful object is published only after these conditions hold. Provisional storage is permitted, but failed construction must not expose an object as valid.

Published objects are immutable. This restriction makes conformance stable relative to the selected schema and operation versions. Mutation would require a separate revalidation protocol.

## 5. Conditional preservation properties

The following propositions state consequences of the specified acceptance rules. They are paper-level arguments, not machine-checked proofs of a compiler or runtime.

**Proposition 1: provenance-path completeness.** Every published concrete instance has a recorded path to an abstract specialization and an abstract template.

*Argument.* Instance construction requires a published schema. Schema publication requires an exact source specialization and a matching template root. Specialization publication requires an exact template reference. Following those mandatory references supplies the path. This does not establish the truth of a dishonest or corrupted provenance record; implementations must enforce the record invariants.

**Proposition 2: closure of required bindings.** A published concrete schema has no unresolved type variables or schema-mode slots, and a published instance has no unresolved required value slots.

*Argument.* These are explicit acceptance premises of binding and instantiation. Provided the checker correctly enumerates declarations and substitutions, an unresolved required binding prevents publication at the corresponding stage.

**Proposition 3: conditional predicate preservation.** Suppose substitution and dependency analysis are correct, static evidence is sound relative to its stated trust assumptions, runtime validators implement their predicates faithfully, and construction does not bypass validation. Then every successfully published instance satisfies all inherited predicates under the concrete interpretation.

*Argument.* Equation (5) partitions the inherited predicates. Every predicate in `C_s` holds by accepted static evidence. Every predicate in `C_r` holds because successful construction requires its validator to return `true`. Their union is the complete inherited family. Immutability and versioned dependencies prevent later replacement of values or operations from silently changing that interpretation.

This proposition concerns the binding’s declared interpretation. It does not imply that a floating-point calculation equals an ideal real-valued expression. It also does not establish memory safety, real-world validity, or termination under finite resources.

**Proposition 4: preservation of fixed commitments.** A valid concrete binding cannot reinterpret an already fixed parameter as an unrelated choice.

*Argument.* The binding interpretation is required to extend the specialization compatibly, with evidence for representation conversion. An incompatible assignment fails the binding rule. The conclusion depends on the adequacy of the interpretation contract, not on textual equality alone.

These arguments identify where an implementation needs verification. They do not establish the consistency of every possible template or the correctness of a future solver.

## 6. Illustrative realization: a three-dimensional vector

### 6.1 Abstract specification

The vector example separates abstract operation requirements from arithmetic laws. Its interface declares `zero`, binary `add`, binary `multiply`, unary `sqrt`, and `isFinite`. Operations must be pure, deterministic, and total over their selected carrier. The interface does not assert associativity, distributivity, or exact real arithmetic.

```text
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

Ω† Vec3<T : Type> of Ω‡ Vector<T> (
  dim = 3,
  coords = θ_coords
)
```

The names `squared_length` and `length` identify computations. A claim that they implement a mathematical norm requires a stronger interface or refinement argument. The example does not assume such a claim from the names.

### 6.2 Concrete schema and numerical interpretation

```text
β‡ Float3Vector :: Ω‡ Vector
  specializes Ω† Vec3
  binds T = Float64
  preserves dim = 3
  selects VectorArithmetic<Float64> = F64StrictV1
  represents coords as Array<Float64, 3>
```

`F64StrictV1` is a specified profile, not a tested implementation supplied with this paper. Its carrier contains binary64 values, infinities, and a canonical quiet NaN. Its arithmetic operations use round-to-nearest, ties-to-even, with correctly rounded results. Invalid operations produce canonical NaN, overflow produces infinity, and floating-point exceptions do not trap. The profile excludes reassociation, fused-operation substitution, extended-precision intermediates, and flushing subnormal values to zero. `isFinite` rejects infinities and NaN. The fold evaluates in coordinate order from left to right.

The static predicate `dim > 0` is discharged by `3 > 0`. The coordinate-shape predicate is retained in the input adapter before a sequence is treated as a fixed-size array. Finiteness predicates remain instance-dependent. A runtime that cannot meet the numerical profile must reject the binding or supply a different, explicitly named compatible interpretation.

### 6.3 Instance construction and expected rejection behavior

```text
β† MyVector := β‡ Float3Vector(
  coords = [1.0, 2.0, 3.0]
)
```

Under the declared operations, the squared-length computation yields `14.0`. The derived length is the profile’s rounded square root, approximately `3.7416573867739413`. These are analytically specified outcomes, not recorded execution results.

**Table 2. Conformance cases implied by the specification; not an executed test suite.**

| Case | Required outcome | Governing rule |
|---|---|---|
| Three finite coordinates `[1.0, 2.0, 3.0]` | Accept under a conforming profile | Exact inputs and true residual predicates |
| Two coordinates | Reject before fixed-array use | Shape validation |
| A NaN coordinate | Reject | Coordinate finiteness |
| Coordinates including `1.0e308`, whose square overflows in the profile | Reject | Derived-result finiteness |
| Caller supplies `length` | Reject | Derived members are not inputs |
| Binding changes `Vec3` dimension to four | Reject schema binding | Fixed commitments cannot be overridden |
| Binding leaves `T` unresolved | Reject schema publication | Complete type binding |
| Schema omits its abstract specialization | Reject schema publication | Mandatory provenance |
| Static obligation returns `unknown` | Reject schema publication | Unknown is not satisfaction |

One admitted object shows that the illustrative specification is not intended to be an empty schema. It is not an empirical demonstration of implementability across runtimes.

## 7. Reuse, branching, and evolution

### 7.1 Reuse across representations

Reuse occurs first through the template and then through named specializations. A specialization can support multiple schemas when each binding supplies a compatible interpretation and representation adapter. The common source records which commitments those realizations share. It does not make their instances interchangeable or their numerical outputs equivalent.

To adapt the architecture to another domain, the modeler declares the domain’s abstract interfaces, assigns schema or instance mode to every value parameter, and states predicates independently of concrete implementations. A specialization fixes selected abstract choices. Each concrete binding then documents its representation, selected operations, and obligation evidence. This procedure is the reusable contribution; generalization to additional domains is not established by the vector example alone.

### 7.2 Versioning and migration

Editing a template or schema creates a new version. Existing descendants continue to refer to their original versions and are not silently reinterpreted. A mutable alias such as “current template” may mark downstream artifacts as stale relative to its new target. Adopting that target requires successor artifacts and revalidation.

An instance moves to a successor schema only through an explicit migration followed by target-schema validation. Failure leaves the original object unchanged. This policy distinguishes dependency tracking from automatic regeneration and avoids asserting that an arbitrary schema change has a valid data migration.

### 7.3 Ontological interpretation

A template denotes a family of admissible descriptions under interface assumptions. A specialization restricts that family through substitutions. A schema selects a concrete interpretation and defines admissible states within it. An instance is one admitted immutable state.

These denotations concern modeled descriptions and states. Conceptual identity, runtime identity, and external reference remain different matters. If a materialized vector describes a measured displacement, the association with that measurement must be supplied by an application mapping. The architecture does not infer the association from the data layout.

## 8. Evaluation requirements and limitations

The current evidence consists of a specification, conditional preservation arguments, and an illustrative derivation. No parser, reference validator, interoperability exercise, usability study, or benchmark is reported. Table 2 is a proposed conformance suite rather than measured evidence.

An initial implementation evaluation should encode the artifact records and enforce their allowed transitions. It should exercise both acceptance and rejection cases, including omitted predicates, undeclared parameters, conflicting substitutions, unsupported obligations, and false provenance roots. Tests should inspect the published records as well as returned outcomes so that a passing value cannot conceal a missing dependency or validator.

Numerical-profile conformance needs its own evaluation. Agreement on the worked input alone would not establish rounding behavior, NaN treatment, or preservation of evaluation order. Domain reuse should be assessed using at least one structurally different application, with attention to which interfaces and predicates require extensions. Such studies could measure failure-detection stage, retained-obligation completeness, migration behavior, and validation cost. This paragraph proposes work; it reports none of those measurements.

The design also has costs. Mandatory specialization adds an artifact even when no abstract choice is fixed. Exact conformance excludes convenient implicit conversions. Immutability moves update logic into migration procedures. Restricting expressions makes evaluation more controlled but excludes some domain computations. These are explicit trade-offs rather than demonstrated advantages over alternative architectures.

Several guarantees remain outside the core. Trusted primitive contracts may be wrong. Resource limits may abort otherwise meaningful computations. Memory safety and concurrency control require runtime mechanisms. The architecture supplies no complete satisfiability solver, no automatic scientific validation of domain predicates, and no general proof that one concrete realization approximates another.

## 9. Conclusion

The proposed architecture separates reusable templates, abstract commitments, concrete representations, and materialized values into four artifact categories across two realms. Its construction rules require an explicit specialization stage and distinguish provenance from conformance. Parameter modes determine when bindings must be complete, while predicate classification preserves requirements across the abstract-to-concrete boundary.

The conditional arguments identify a limited but useful guarantee: if interpretations, evidence, and validators meet their stated contracts, successful construction preserves the inherited predicates under the selected concrete semantics. The vector example makes those semantics explicit without importing exact-real laws into floating-point arithmetic. The result is a reusable specification discipline and a basis for implementation testing, not an established performance improvement or a mechanically verified modeling language.

## References

[1] Gruber, T. R. (1993). A translation approach to portable ontology specifications. *Knowledge Acquisition, 5*(2), 199–220. https://doi.org/10.1006/knac.1993.1008

[2] Atkinson, C., & Kühne, T. (2001). The essence of multilevel metamodeling. In M. Gogolla & C. Kobryn (Eds.), *«UML» 2001—The Unified Modeling Language: Modeling Languages, Concepts, and Tools* (Lecture Notes in Computer Science, Vol. 2185, pp. 19–33). Springer. https://doi.org/10.1007/3-540-45441-1_3

[3] Jones, N. D., Gomard, C. K., & Sestoft, P. (1993). *Partial evaluation and automatic program generation*. Prentice Hall International. ISBN 0-13-020249-5. Author-maintained description: https://raspi.itu.dk/people/sestoft/pebook/

[4] Meyer, B. (1992). Applying “design by contract.” *Computer, 25*(10), 40–51. https://doi.org/10.1109/2.161279

[5] Moreau, L., & Missier, P. (Eds.). (2013). *PROV-DM: The PROV Data Model*. W3C Recommendation, 30 April 2013. https://www.w3.org/TR/2013/REC-prov-dm-20130430/

## Appendix A. Reusable artifact contract

An implementation-independent exchange record should preserve the following information. This table specifies required content, not a chosen serialization format.

| Artifact | Required record content |
|---|---|
| Template `Ω‡` | Identity/version; type variables; value declarations and modes; abstract interfaces; named predicates; typed derived expressions |
| Specialization `Ω†` | Identity/version; exact template reference; substitutions; explicit remaining variables and slots |
| Schema `β‡` | Identity/version; exact specialization and template references; compatible concrete bindings; representation adapters; operation-profile versions; constants; required inputs; discharged-obligation evidence; residual validators; derived-member plan |
| Instance `β†` | Identity/version; exact schema reference; immutable bound values and required derived state; successful construction record |

Validation failures should identify the stage, artifact version, offending declaration or predicate, and reason for rejection. A failed artifact is not published as a valid artifact of its target category. Implementations may retain diagnostic records without confusing them with accepted objects.

## Appendix B. Evidence and reuse notes

The architecture definitions and vector scenario are based on the author-supplied design and its corrected strict-staging specification. References [1]–[5] supply external background only. None of them validates the proposed architecture as a whole. Bibliographic metadata were cross-checked against scholarly records or primary publication pages; the related-work discussion is deliberately limited to the supported claims.

For reuse in a venue-specific submission, supply authorship and affiliation metadata, select the venue’s citation format, and expand the related-work comparison to the venue’s relevant systems. If an implementation is subsequently evaluated, replace the proposed conformance cases with the actual protocol and outcomes, preserving a distinction between tested behavior and trusted assumptions. Any funding, conflicts-of-interest, contribution, or AI-assistance declarations must reflect the authors’ circumstances and the venue’s policy rather than being inferred from this draft.
