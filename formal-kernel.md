# Formal kernel 𝕂

**Role:** implementation-independent specification. **Reading:** [scientific presentation](../two_realm_ontology_revised_manuscript.md) · [self-definition](self-definition.md) · [implementation](implementation.md).  
**Convention:** definitions/rules specify acceptance; propositions remain conditional. Symbols are UTF-8; metavariables are locally scoped.

<a id="K01"></a>
## K01 · Carrier and closure

```text
𝕂 = (Σ, Ty, Expr, Form, Decl, J, R, I, Ports)
```

| Component | Meaning |
|---|---|
| Σ | Finite declared type/operation/predicate/reference signature |
| Ty, Expr, Form | Inductively generated types, computational expressions, contract formulas |
| Decl, J, R | Artifact declarations, judgments, construction rules |
| I, Ports | Required invariants; explicit implementation/interpretation boundaries |

`Closed(𝕂) ≔ resolved(Σ) ∧ closedConstructors ∧ scopedVariables ∧ acyclicDefinitions ∧ explicitPorts`.

Uninterpreted sorts/operations are parameters constrained by contracts, not unresolved names. No hidden evaluator, implicit conversion, or unspecified dispatch is admitted. Closure ≠ consistency, completeness, closed-world truth, or an exhaustive model of reality. Domain/representation/worldview agnosticism is relative to the selected expression discipline and classical many-sorted contract logic.

<a id="K02"></a>
## K02 · Realms and categories

| Realm | Model | Object |
|---|---|---|
| Ω | Ω‡ template | Ω† named specialization |
| β | β‡ bound schema | β† validated immutable instance |

```text
Ω‡ ──specialize──▶ Ω† ──bind──▶ β‡ ──instantiate──▶ β†
```

Edges create distinct artifacts, not successive identities of one object. Every schema records its exact specialization and matching template root. Direct Ω‡→β‡ is forbidden; an identity specialization may be generated but remains explicit. Concrete ≔ representation/execution committed; concrete ⇏ physical, independently existing, or exact-real. Object-role ⇏ metaphysical particular.

<a id="K03"></a>
## K03 · Relation and identity separation

| Form | Meaning | Not implied |
|---|---|---|
| P of M | Specialization source | Subtype |
| S specializes P; S :: M | Binding source; template root | Domain membership |
| o ≔ S(v) | Request | Successful publication |
| o:S | Accepted conformance | External existence |
| MapsC(a,c) | Model/runtime correspondence | Correct compiler |
| MapsO(a,d) | Model/domain correspondence | Measurement |
| MapsE(a,o,k) | Contextual model/observation correspondence | Empirical support |
| MapsH(a,h) | Model/profile correspondence | Actual-world truth |

`artifact identity ≠ value equality ≠ external-referent identity`. Dependencies select immutable identity/version pairs; mutable aliases cannot replace them. Shared roots/layouts do not establish substitutability. `<:` is reserved for an extension.

<a id="K04"></a>
## K04 · Computational typing

`Γ; Δ; Π ⊢ e:τ`; Γ = signatures/references, Δ = Type-kinded variables, Π = value declarations. A value slot θₚ is not a type variable. Types include declared abstract sorts and finite Seq⟨τ⟩; an implementation interpretation is required before primitive execution.

```text
Π(x) = τ
──────────────
Π ⊢ ref(x) : τ

f : τ₁ × … × τₙ → τ     ∀i, Π ⊢ eᵢ : τᵢ
────────────────────────────────────────────
Π ⊢ call(f, e₁,…,eₙ) : τ

Π ⊢ s : Seq⟨τ⟩     Π, x:τ ⊢ body : υ
───────────────────────────────────────────
Π ⊢ map(x ↦ body, s) : Seq⟨υ⟩

Π ⊢ z : τ     Π ⊢ s : Seq⟨υ⟩     f : τ × υ → τ
────────────────────────────────────────────────
Π ⊢ fold(f, z, s) : τ
```

Conditional: Bool guard; equal branch types. Binders: scoped, non-shadowing. Expressions: finite sequences, bounded map/fold, pure selected primitives; no unbounded recursion, mutable state, general function values, or implicit coercions. Every primitive is total/deterministic on its declared carrier as a contract assumption. Opaque sorts gain no literal decoder merely by declaration: values enter through parameters/declared operations; concrete decoding requires a representation contract.

<a id="K05"></a>
## K05 · Logic and epistemic status

Form is classical many-sorted first-order logic with sorted terms, equality, connectives, and quantifiers. Function/predicate arities and sorts must match; equality has same-sort operands. Logical binders are scoped/non-shadowing; axioms and obligations are closed. Definitions have typed parameters and an acyclic predicate-dependency graph.

`wellSorted(φ) ⇏ proved(φ)`; `unknown(E,φ) ⇏ ¬φ`. Unknown is an evidence outcome, not an added logical truth value. Quantified Form expressions are not unrestricted runtime validators: residual validators belong to Expr. Complete syntax and metalevel status: [D03–D04](self-definition.md#D03).

<a id="K06"></a>
## K06 · Template and specialization

`M=(identity, Δ, Pₛ, Pᵢ, I, C, D)`: schema-/instance-mode values Pₛ/Pᵢ; interfaces I; named Bool predicates C; typed derived members D.

```text
scoped(M) ∧ typed(M) ∧ abstractClosed(M) ∧ acyclic(D)
───────────────────────────────────────────────────
Γ ⊢ M wf

Γ ⊢ M wf ∧ fresh(identity(M), A)
────────────────────────────────
publishTemplate(M) ⇓ published(M)
```

Well-formedness does not certify satisfiability. All types/schema-mode values close before schema publication. Instance-mode values may remain open or be fixed earlier. Derived members are never caller inputs.

`P=(identity,M,σ)`; σ is a typed partial substitution.

```text
published(M) ∧ compatible(σ,M) ∧ typed(σ)
───────────────────────────────────────
specialize(M,σ) ⇓ P
```

`compatible` forbids added fields, mode changes, weakened predicates, and replaced derived definitions. Remaining slots are computed, not trusted caller lists. Fixed choices cannot be overridden. General specialization chains are outside the core.

<a id="K07"></a>
## K07 · Binding and obligation partition

B selects unresolved carriers, fixed values, representations, operations, and evidence; `(σ,B)↦μ`. S retains exact sources, constants Kₛ, open inputs Uₛ, derived plans, obligations, and evidence.

```text
published(P) ∧ requiredBindingsClosed(P,B)
∧ fixedCommitmentsPreserved(σ,μ)
∧ interfacesAdmissible(B) ∧ representationsAdmissible(B)
∧ staticDischarged(Cₛ) ∧ faithfulValidatorsAttached(Cᵣ)
─────────────────────────────────────────────────────
bind(P,B) ⇓ S
```

Partial representations declare their admitted subset. Representation existence, full-domain coverage, and exact-operation preservation are separate obligations.

```text
depₛ(c) = expandDerived(fv(c)) ∩ Uₛ
Cₛ = {c ∈ C ∣ depₛ(c) = ∅}
Cᵣ = {c ∈ C ∣ depₛ(c) ≠ ∅}
Cₛ ∩ Cᵣ = ∅; Cₛ ∪ Cᵣ = C under μ
```

`fv` removes local binders; `expandDerived` expands acyclic derived references. These are exact syntactic dependencies, not semantic independence. An algebraically constant expression mentioning an input remains residual. Padding/erasing dependency annotations is forbidden. Predicate identity = exact template reference + local identifier.

Static derived prerequisites evaluate before static discharge. False predicates, unknown evidence, or unsupported evaluation block schema publication. Every residual predicate retains its identity and faithful validator.

<a id="K08"></a>
## K08 · Instantiation, evidence, admissibility

`dom(v)=Uₛ`; `ρ₀=Kₛ⊎v`; `closeᴰ` follows derived dependencies.

```text
published(S) ∧ dom(v)=Uₛ ∧ InputsOKₛ(v)
∧ ρ = closeᴰ(Kₛ ⊎ v)
∧ ∀c ∈ Cᵣ, ⟨c,ρ⟩ ⇓μ true
──────────────────────────────────────
instantiate(S,v) ⇓ o:S
```

Carrier/structural checks precede dependent computations. Constants/derived values cannot be overridden. A dependency-respecting schedule computes required derived members and checks residual predicates. Only success publishes an immutable object; failed provisional storage is not valid.

`admitₚ(E,φ) ≔ SubjectMatch(E,φ) ∧ result(E)=satisfied ∧ (AcceptedCheckₚ(E,φ) ∨ VerifiedCertificateₚ(E,φ) ∨ AllowlistedTrustedContractₚ(E,φ))`.

The three method judgments require an accepted check, verified certificate, or exact-policy authorized trusted contract, not method labels alone. `label(satisfied) ⇏ admitₚ`; assumptions ⇒ conditional claims only; unknown/not_checked ⇒ no static discharge. Admission remains conditional on trust soundness and authentic evidence; declaration proves neither validator nor primitive correctness.

```text
⟦S⟧μ = {ρ ∣ ∃v:
  dom(v)=Uₛ ∧ InputsOKₛ(v)
  ∧ ρ=closeᴰ(Kₛ ⊎ v)
  ∧ ∀c ∈ Cₛ ∪ Cᵣ, ⟦c⟧μ,ρ=true}
```

Conditional success ⇒ `ρ∈⟦S⟧μ`. The set may be empty; binding closure, preservation, and non-emptiness are distinct.

<a id="K09"></a>
## K09 · Abstract construction session

```text
q = ⟨A, phase, control, payload, ρ, k⟩
```

A is the published registry; k is the schedule cursor. A session constructs one new artifact at its selected phase. Control ≠ category. Abstract publication requires completion, admitted stage premises, fresh identity, and prior successful checks. Failure ⇒ registry unchanged; success ⇒ atomic insertion. Terminal control has no successor.

A concrete controller is a finite projection, not the full payload semantics. Its fields/effects, host judgments, and finite-case evidence belong to [I03–I04](implementation.md#I03), not to an assumption that the kernel verifies its implementation.

<a id="K10"></a>
## K10 · Evaluation

`⟨e,ρ⟩⇓μw`: left-to-right arguments; selected branch only; ordered folds; dependency-respecting derived schedule.

`FiniteSeq ∧ DAG(D) ∧ PureTotalDeterministicPrimitives ⇒ TerminatingExpr ∧ UniqueSemanticValue`.

Construction determinacy is modulo fresh identities. The implication excludes evidence-search termination, finite-resource completion, and proof of primitive-code correctness.

<a id="K11"></a>
## K11 · B_C — computation

```text
∀a: ModelState.
  ModelAdmitted(a) ∧ InComputeDomain(a)
  ⇒ ∃c: RuntimeState. MapsC(a,c)

∀a: ModelState. ∀c: RuntimeState.
  MapsC(a,c) ∧ RuntimeAccepted(c) ⇒ ModelAdmitted(a)

∀a: ModelState. ∀c: RuntimeState. ∀d: RuntimeState.
  MapsC(a,c) ∧ RuntimeStep(c,d)
  ⇒ ∃b: ModelState. ModelSteps(a,b) ∧ MapsC(b,d)
```

Additionally: `∃a:ModelState. ModelAdmitted(a) ∧ InComputeDomain(a)` is the non-vacuity obligation. ModelSteps denotes permitted source-step closure, allowing binding-justified stuttering. Simulation is forward, not bisimulation. Adequacy gives a representation on the declared domain, not execution termination or acceptance-completeness. A bounded realization need not cover all abstract values.

Bindings must identify actual encoders, operations, validators, and state relations. A readable/typed model does not prove a correct implementation. Parser/AST agreement is weaker than full compilation.

<a id="K12"></a>
## K12 · B_O — ontology

Declare `(Σₒ,Tₒ,𝔇,ηₛ,claimDomain)` and adequacy where claimed.

```text
ModelAdmitted(a) ∧ MapsO(a,d) ⇒ DomainAdmissible(d)
```

```text
ρ ∈ ⟦S⟧μ ∧ ⟦c⟧μ,ρ=true ⇒ 𝔇 ⊨ ĉ(ηₛ(ρ))
```

Supply ĉ and its transfer evidence; additional assertions need additional evidence. A named Tₒ is not proof that `𝔇⊨Tₒ`. Exact operation transfer may require `η(μ(f)(x₁,…,xₙ))=fᴰ(η(x₁),…,η(xₙ))`. Approximation requires a stated relation/error specification and preservation for the actual conclusions; no generic approximation theorem is supplied.

`Member(ηₛ(ρ),K)` needs its domain predicate/contract, not provenance alone. Shared origin gives neither injectivity nor surjectivity.

<a id="K13"></a>
## K13 · B_E — empirical

`MapsE(a,o,k)` binds model, observation, and context. A protocol declares prediction, observation normalization, comparison criterion, applicability, and uncertainty meaning before assessment. Logical ontology satisfaction supplies none of these correspondences.

```text
EmpiricalReady(a,o,k) ≔
  HasProvenance(o,k)
  ∧ ProtocolApplicable(a,o,k)
  ∧ CalibrationAccepted(o,k)
  ∧ UnitFrameCompatible(a,o,k)
  ∧ UncertaintySpecified(o,k)
  ∧ CriterionDeclared(a,k)

EmpiricalSupports(a,o,k) ≔
  MapsE(a,o,k) ∧ ModelAdmitted(a)
  ∧ EmpiricalReady(a,o,k) ∧ WithinCriterion(a,o,k)
```

All gates concern the same a,o,k. CriterionDeclared excludes choosing the rule from its assessment result. WithinCriterion must have declared inputs, normalization, and pass/fail meaning; it is not a universal hidden metric. Gate names alone supply no empirical evidence. Calibration/unit/frame non-applicability requires explicit protocol justification, never an automatic true default. No instrument, uncertainty distribution, or statistical test is selected by the kernel; tolerance alone does not define uncertainty.

<a id="K14"></a>
## K14 · Empirical assessment statuses

| Justified condition | Status |
|---|---|
| Readiness + criterion pass | supported_under_protocol |
| Readiness + criterion failure | challenged_under_protocol |
| Missing correspondence/calibration or unsupported uncertainty evaluation | unknown |
| Outside protocol applicability | not_applicable |

These are epistemic outcomes, not Form truth values. Absent observations entail neither positive nor negative empirical facts. A failure challenges the prediction/correspondence/protocol combination, not automatically every associated ontology or metaphysics. Concrete records and current absence of measurements: [I07](implementation.md#I07).

<a id="K15"></a>
## K15 · B_H — metaphysical

`ℋ=(Σₕ,Tₕ,κ,ℰₕ)` declares categories/relations, axioms, partial typed interpretation, and assumptions. No profile is selected as universally correct.

```text
ModelAdmitted(a) ∧ MapsH(a,h)
∧ ProfileConsistent(h) ∧ ProfileApplicable(h)
⇒ ProfileAdmissible(h)
```

κ must preserve relevant source axioms; this relational interface does not implement/prove arbitrary theory translation.

```text
Tₕ ∪ κ(Fₒ) ∪ Eₒ ⊨ χ
```

Compatibility requires a model witness or an explicit conditional consistency assumption to avoid vacuity. Conditional ≠ checked consistency. Nonempty logical sort domains do not designate actual external entities. Actual-world use additionally requires applicability and justified premises.

```text
o:S ⇏ ∃w Represents(o,w,t)
```

Represents requires referent designation and contextual evidence; allocation and formal satisfaction do not supply it.

<a id="K16"></a>
## K16 · Bridge independence

```text
                         B_C ──▶ runtime interpretation
                        /
abstract kernel 𝕂 ─────┼── B_O ──▶ domain interpretation
                        ├── B_E ──▶ observation + protocol + context
                        └── B_H ──▶ metaphysical profile
```

Composition requires matched source/target types, contexts, and assumptions. Computation cannot bypass empirical correspondence; empirical agreement cannot establish an unrestricted metaphysics. Omit a bridge when making no corresponding claim. Bridge labels do not establish their open obligations.

<a id="K17"></a>
## K17 · Conditional propositions

| Proposition | Required premises | Argument/boundary |
|---|---|---|
| Signature closure | Closed constructors + scoped, sorted finite AST checks + acyclic definitions | Inspection excludes undeclared symbols/free variables, not inconsistency or false formulas |
| Staged provenance/closure | Enforced predecessor/version and binding premises | Required references give Ω‡→Ω†→β‡→β†; freshness/registry integrity remain assumed |
| Predicate preservation | Correct substitution/dependencies; sound admitted evidence; faithful validators | Static ∪ residual is inherited C; both hold on success; immutability prevents silent replacement |
| Bridge transfer | Relevant mapping/domain/preservation evidence | Each target requires its own obligations; source/AST agreement is insufficient |

These are paper-level conditional arguments, not machine-checked metatheory. Predicate preservation under μ is not exact-real arithmetic or scientific adequacy. The distinct finite-controller claim and its check evidence remain in [I04](implementation.md#I04).

<a id="K18"></a>
## K18 · Evolution

`change ⇒ successorVersion`; `descendant ⇒ exactDependencies`; `migration ≔ validateTarget ∘ constructTarget` with failure leaving the original intact. Changed correspondence/profile ⇒ renewed evidence even for unchanged bytes. Stronger guarantees require bridge evidence, not relabeling synthetic examples or conditional profiles.
