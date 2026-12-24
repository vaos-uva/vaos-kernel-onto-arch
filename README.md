# Two-Realm specification package

This package accompanies the [upgraded manuscript](../two_realm_ontology_revised_manuscript.md). It now has an explicit symbolic language, a signature-closed abstract kernel, a structured computation controller, and four distinct bridge contracts.

**Notation:** UTF-8 Unicode, not LaTeX.  
**Versions:** architecture contract 1.1.0; TRAL kernel 1.0.0; optional vector exchange profile 1.0.0.  
**Schema dialect:** JSON Schema Draft 2020-12, not an unspecified “draft 12.”

## Separated scientific documents

| Document | Responsibility |
|---|---|
| [Scientific presentation and abstract](../two_realm_ontology_revised_manuscript.md) | Compact scientific question, contribution, evidence, references |
| [Formal kernel](formal-kernel.md) | Implementation-independent symbolic definitions, judgments, invariants, bridges |
| [Self-definition](self-definition.md) | Explicit metalevel/language contract; no claim of self-verification |
| [Implementation profile](implementation.md) | Concrete formats, vector profile, controller, tools, and evidence limits |
| [Content map](content-map.yaml) | Every preceding manuscript content block routed to current document anchors |

The partition leaves the existing executable specifications, grammar, fixtures, and two checkers unchanged. All original symbolic blocks and bibliography entries are retained verbatim; the exact preceding manuscript is preserved in committed `source-manuscript` Git-note history rather than a loose duplicate draft. The content map records the fixed revision and recovery command.

Audit this separation with `PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py`. It checks source-unit coverage, exact retained blocks/references, unchanged artifact fingerprints, links, and document boundaries. It also requires the local Git history and `refs/notes/source-manuscript`; copying Markdown alone does not carry the source-recovery history. This is not a proof of natural-language semantic equivalence.

## Start here

| File | Role |
|---|---|
| [symbolic-language.ebnf](symbolic-language.ebnf) | Complete executable EBNF, including declarations, computational expressions, and contract logic |
| [vector.symbolic.tral](vector.symbolic.tral) | Canonical parseable source: kernel signatures/definitions, vector candidates, and four bridge requirements |
| [closed-model.yaml](closed-model.yaml) · [closed-model.json](closed-model.json) | Same typed kernel data tree: symbols, definitions, guards/effects, stage judgments, and bridge ASTs |
| [closed-model.schema.json](closed-model.schema.json) | Draft 2020-12 structural schema for the new kernel model |
| [architecture.spec.yaml](architecture.spec.yaml) · [architecture.spec.json](architecture.spec.json) | Same architecture-level contract, semantic requirements, scope, and trust boundaries |
| [artifact-bundle.schema.json](artifact-bundle.schema.json) | Existing optional vector-profile candidate-bundle schema |
| [vector.bundle.yaml](vector.bundle.yaml) · [vector.bundle.json](vector.bundle.json) | Same candidate vector declarations and illustrative interpretation metadata |
| [check_spec.py](check_spec.py) | Runs the vector-profile checks, then the new kernel checks |
| [check_model.py](check_model.py) | Independently runnable kernel parser/type/closure/controller checks |

The two model layers have different roles, not duplicated versions of the same project. The generic kernel permits declared opaque abstract sorts. The older Float64 vector format remains one optional realization profile with its own restricted carrier catalog. All files continue in this original git project.

## Run the checks

From this directory:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_spec.py
```

To inspect only the new kernel:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_model.py
```

Dependencies are Python 3, PyYAML, jsonschema, and Lark; they were available in this workspace. The tools make no network requests, create no registry objects, and write no reports. Tests operate on in-memory mutations. The repository commit records the executed summary.

The artifact-bundle schema applies to `vector.bundle.*`. The kernel schema applies to `closed-model.*`. Both schemas are checked against the Draft 2020-12 metaschema. The architecture-contract documents are parsed and compared as a YAML/JSON pair; they do not have a separate metaschema in this package.

## What “closed” and “agnostic” mean

The model is **closed relative to declared syntax and signatures**:

- Every logical function/predicate has an explicit sorted signature.
- Every formula variable is scoped; definitions are nonrecursive.
- Every type and AST constructor belongs to the declared grammar/schema.
- Every controller field, verdict, effect, and host judgment is declared.
- No arbitrary embedded code, hidden primitive selection, or unknown AST fallback is allowed.

The kernel is **domain-, representation-, and worldview-agnostic within those choices**. It does not select Float64, a particular application ontology, a measurement referent, or a metaphysical position. Declared abstract sorts remain abstract until an interpretation is supplied. The generic type checker includes an opaque-carrier test independently of the vector profile.

It is not neutral among all logics: its contract language uses classical many-sorted first-order logic, and its computational expressions use a finite pure language. Closure does not mean closed-world truth, logical completeness, consistency, a model of all reality, or verified external reference. All implementation/interpretation ports remain explicit assumptions or open obligations until independently justified.

## Symbolic language

`symbolic-language.ebnf` is executable EBNF in the Lark dialect. It defines its own lexical tokens and imports no grammar modules. It supports:

- Abstract/concrete sort declarations and logical function/predicate signatures.
- Typed logical definitions and closed axioms.
- Interfaces and explicit operation profiles.
- Ω‡ templates, Ω† specializations, β‡ schemas, and candidate β† declarations.
- Four bridge kinds: computation, ontology, empirical, and metaphysical.
- Typed computational literals/references/calls, sequences, bounded map/fold, and conditionals.
- Sorted logical variables, function application, equality, connectives, and quantifiers.

Identifiers are ASCII; mathematical punctuation is Unicode. Raw strings have no escape syntax and cannot contain quotation, backslash, or controls. Concrete representation literals are not a source-code escape.

The parser lowers **expressions and formulas**, not complete artifact programs into a runtime. Checks compare the example’s source signatures, definitions, vector expression ASTs, and bridge-obligation ASTs with their YAML/JSON records. This is not a full elaborator, source-to-runtime compiler, or compiler-correctness result.

The computational expression language and contract logic are separate. Quantified first-order obligations do not become executable validators. Unknown evidence is an assessment status, not a third logical truth value.

## Machine-readable computation controller

The kernel model is more than prose serialized as YAML. Its controller uses closed guard/effect ASTs.

- **Subject:** one construction session, producing one new artifact.
- **Phases:** template, specialization, binding, instantiation.
- **States:** checking, ready, published, rejected.
- **Verdicts:** satisfied, violated, unknown, unsupported, resource_failure.
- **Inputs:** step_result, admission_result, plan_complete, fresh.
- **Effects:** advance_cursor, publish_candidate, leave_registry_unchanged, emit_error.

Publication requires ready control, a complete plan, a successful last step, admitted stage judgments, and fresh identity. Failure transitions cannot publish. Terminal states have no outgoing transitions. The inspector exhaustively checks the finite state/input dispatch domain, including effect restrictions.

That check is for a finite control projection. It does not verify arbitrary data states, cursor bounds, consistency of host-reported completion with the real plan, liveness, primitive implementations, evidence checkers, concurrent atomicity, or registry integrity. Host judgments are declared contracts, not solved by naming them. A wrong host can still supply an unsound satisfied result; actual construction must enforce the premises independently.

## Four bridge contracts

| Bridge | Relation | Open obligations and boundaries |
|---|---|---|
| **B_C: computation** | MapsC(model, runtime) | Explicit realization domain, representation adequacy, acceptance soundness, forward simulation, and non-vacuity witness; no runtime implementation/proof supplied |
| **B_O: ontology** | MapsO(model, denotation) | Mapping domain and preservation of declared domain assertions; no automatic exact-real or subtype claim |
| **B_E: empirical** | MapsE(model, observation, context) | Provenance, applicable protocol, calibration, units/frame, uncertainty, and declared comparison rule; no observations supplied |
| **B_H: metaphysical** | MapsH(model, profile) | Typed profile interpretation, consistency, applicability, and relevant axiom-transfer evidence; no actual-world truth inferred |

All four are conditional records with `evidence_status: not_supplied`. The logic ASTs are structurally checked and sorted. They are **not proved** by the package. Bridge composition requires matching domains, contexts, and assumptions. No bridge can silently substitute for another.

### Empirical bridge

The kernel definitions require the same model, observation, and context in all empirical gates:

```text
EmpiricalReady(a,o,k) ≔
  HasProvenance(o,k) ∧ ProtocolApplicable(a,o,k)
  ∧ CalibrationAccepted(o,k) ∧ UnitFrameCompatible(a,o,k)
  ∧ UncertaintySpecified(o,k) ∧ CriterionDeclared(a,k)

EmpiricalSupports(a,o,k) ≔
  MapsE(a,o,k) ∧ ModelAdmitted(a)
  ∧ EmpiricalReady(a,o,k) ∧ WithinCriterion(a,o,k)
```

The model schema fixes the required gate catalog. The inspector unfolds positive conjunctions and checks that the gates apply to the correct argument tuple, not another observation or a negated/disjunctive substitute. It does not inspect actual calibration evidence or decide a numerical tolerance criterion.

An application protocol must instantiate the prediction, observation normalization, uncertainty meaning, and comparison procedure. CalibrationAccepted may include an explicitly justified non-applicability finding, and unit/frame compatibility may cover dimensionless or nonspatial data. These are documented applicability judgments, not automatic exemptions. A justified passing comparison may support the declared claim under that protocol. A justified failure may challenge it. Missing evidence yields unknown rather than a positive or negative conclusion. An inapplicable protocol yields not_applicable.

`observation_records` is empty. No measured values, calibration events, timestamps, or empirical support have been invented. The vector fixture remains synthetic candidate data.

## Checks supplied

### Original optional vector profile

The baseline inspector checks selected invariants including:

- Strict JSON/YAML parsing, exact references and kinds, unique identities.
- Abstract/concrete type separation in the restricted vector catalog.
- Substitution remainders, expression typing, derived cycles, and Bool predicates.
- Required binding closure, fixed commitments, and constants/input partitioning.
- Complete predicate coverage, exact syntactic dependencies, unchanged residual ASTs.
- Derived/check schedules, declared fixed-array types, and fixture coordinate lengths.
- Typed carrier payloads and canonical NaN encoding.
- Trust-policy references and refusal of unsupported construction/bridge certification.

### New kernel

The kernel inspector adds:

- Kernel metaschema validation and kernel YAML/JSON equality.
- EBNF compilation and parsing of the canonical source.
- Source/AST agreement for signatures, definitions, vector expressions, and bridge obligations.
- Signature-parametric abstract expression typing, including an uninterpreted carrier.
- Logical sort/arity checking, free-variable rejection, binder hygiene, and definition acyclicity.
- Four distinct bridge kinds and correct typed relation/context signatures.
- Required empirical gates positively applied to the same arguments.
- Resolution of phase-specific host checks.
- Exhaustive dispatch and registry-effect checks for the declared finite controller.
- Negative tests for syntax, weakened empirical gates, hidden effects, unsafe publication, and unsupported certification.

### Not supplied or certified

- A complete symbolic declaration elaborator or artifact-to-runtime compiler.
- A reference construction engine or executed F64StrictV1 vector.
- Primitive rounding/NaN behavior, numerical error bounds, or runtime resource guarantees.
- Truth of static predicates from merely declared evidence records.
- Evidence-content verification, proof-object replay, authorization authenticity, or trusted-code correctness.
- Proof of bridge obligations, theory consistency, or arbitrary logical consequence.
- Complete formal typing/preservation metatheory in a proof assistant.
- Observation authenticity, calibration validity, empirical adequacy, or actual-world metaphysical truth.
- Independent interoperability or performance comparison.

Finite dispatch coverage is not whole-system verification. Source-to-AST agreement is not runtime equivalence. A well-sorted formula can be false or unsupported.

## Serialization and candidate status

The three YAML/JSON pairs must denote identical JSON-compatible data trees. Duplicate keys, non-string mapping keys, native nonfinite numbers, aliases, anchors, merge keys, and explicit YAML tags are rejected. The YAML reader does not coerce `yes`, `on`, or date-looking strings under YAML 1.1 rules.

The vector profile encodes Nat/Int payloads as canonical decimal strings. Float64 uses exact 16-digit lowercase hexadecimal bit patterns in most-significant-byte-first order; only `7ff8000000000000` encodes NaN. These rules preserve signed zero and exceptional values without nonstandard JSON numbers. A well-formed carrier value can still fail a construction predicate.

All vector records are candidate descriptions. Their kind names the intended category; schema validation cannot publish them. `validation.result` remains `not_executed`, `expected_derived` remains fixture metadata, and the selected F64 implementation is a declared trust assumption rather than tested numerical evidence.

Documentary strings retained in the optional vector profile remain commentary. The kernel’s formal bridge formulas are now separate typed ASTs in `closed-model.*`; those ASTs do not retroactively certify documentary strings.

## Extension discipline

New sorts, carriers, grammar constructors, machine effects, protocols, and profile translations require declared successor contracts and rechecking. Existing artifact references remain exact. Unsupported constructs must be rejected or reported unknown, not passed through permissive fallback behavior.

A production implementation would need an elaborator, concrete operation library, evidence/checker interfaces, an atomic registry protocol, and proof/evaluation records appropriate to each claim. Stronger guarantees must name those additions and their trusted base rather than enlarging the meaning of a passing structural check.
