# Implementation profile and evidence boundary

**Role:** concrete realization, artifacts, reproducibility, and limitations; not the [abstract kernel](formal-kernel.md) or its [self-definition](self-definition.md).  
**Status:** parser/inspectors and candidate fixtures supplied; no certified runtime, machine-checked metatheory, or measured observations.  
**Versions:** architecture contract 1.1.0; TRAL kernel 1.0.0; optional vector exchange profile 1.0.0; JSON Schema Draft 2020-12. All files remain in the original formal-specification Git project.

<a id="I01"></a>
## I01 · Components and reproduction

| Layer | Artifacts |
|---|---|
| Architecture contract | architecture.spec.yaml; architecture.spec.json |
| Language/example | symbolic-language.ebnf; vector.symbolic.tral |
| Typed kernel/controller/bridge records | closed-model.yaml; closed-model.json |
| Kernel structural schema | closed-model.schema.json |
| Optional candidate vector profile | artifact-bundle.schema.json; vector.bundle.yaml; vector.bundle.json |
| Inspection | check_spec.py; check_model.py |
| Navigation | README.md; the four linked scientific documents; content-map.yaml |

From this directory: `PYTHONDONTWRITEBYTECODE=1 python3 check_spec.py`; kernel only: `PYTHONDONTWRITEBYTECODE=1 python3 check_model.py`. Dependencies: Python 3, PyYAML, jsonschema, Lark, available in the workspace. No network, publication, or generated reports; mutations are in memory. Executed summaries belong to Git commits.

The grammar imports no rules. Parser lowering covers expressions/formulas plus selected example signature/definition/header checks, not complete declaration elaboration or compilation. Source signatures, empirical definitions, vector expressions, and ten bridge-obligation ASTs are compared with the records. The abstract checker also types an uninterpreted SampleKind independently of the vector carrier. The generic kernel admits declared opaque sorts; the optional vector inspector's restricted catalog is only a realization-profile choice.

<a id="I02"></a>
## I02 · Vector candidate and numerical profile

```text
Ω‡ Vector@1.0.0⟨T⟩ requires VectorArithmetic@1.0.0 {
  schema dim : Nat;
  instance coords : Seq⟨var(T)⟩;
  derived squared_length : var(T) ≔
    fold(add, call(zero), map(x ↦ call(multiply, ref(x), ref(x)), ref(coords)));
  derived length : var(T) ≔ call(sqrt, ref(squared_length));
  ◊ positive_dimension : call(gt, ref(dim), lit(Nat, "0"));
  ◊ matching_dimension : call(eq, call(size, ref(coords)), ref(dim));
  ◊ finite_coordinates : call(all, map(x ↦ call(isFinite, ref(x)), ref(coords)));
  ◊ finite_squared_length : call(isFinite, ref(squared_length));
  ◊ finite_length : call(isFinite, ref(length));
}
```

The source declares VectorArithmetic before use: zero, add, multiply, sqrt, isFinite are pure, total, deterministic contracts, not real-field/norm axioms. Vec3 fixes dim=3; Float3Vector binds Float64 and F64StrictV1. The profile uses exact typed-value preservation and one selected interface; neither choice restricts the generic kernel. Other carriers/domains require their own contracts; reuse permission is not demonstrated independent interoperability.

F64StrictV1 is specified, not certified. Carrier: finite binary64 values, infinities, one canonical quiet NaN. Arithmetic: correctly rounded, nearest/ties-to-even, nontrapping exceptions, gradual underflow. Reassociation, fused substitution, and extended-precision intermediates are forbidden. Fold order is coordinate order.

Static: positive_dimension. Residual: shape, coordinate finiteness, squared-result finiteness, length finiteness. Shape/structural adapters precede fixed-array use. Schedule: shape → coordinate finiteness → squared_length → its finiteness → length → its finiteness.

Input `[1.0,2.0,3.0]` has analytically specified squared_length `14.0`, rounded length approximately `3.7416573867739413`. These are expected_derived metadata, not executed outputs. The candidate β† record retains validation.result=not_executed; its kind denotes an intended category, not a published instance.

<a id="I03"></a>
## I03 · Concrete controller

Phases: template, specialization, binding, instantiation. Controls: checking, ready, published, rejected. Inputs: step_result, admission_result ∈ {satisfied, violated, unknown, unsupported, resource_failure}; plan_complete,fresh ∈ {false,true}. Guards are tagged Boolean ASTs; effects are the closed symbols advance_cursor, publish_candidate, leave_registry_unchanged, emit_error, not arbitrary source code.

```yaml
id: publish
from: ready
to: published
when:
  node: and
  left:
    node: and
    left:
      node: test
      test: {field: admission_result, equals: satisfied}
    right:
      node: test
      test: {field: fresh, equals: true}
  right:
    node: and
    left:
      node: test
      test: {field: plan_complete, equals: true}
    right:
      node: test
      test: {field: step_result, equals: satisfied}
effects: [publish_candidate]
```

Failure ⇒ rejection/unchanged registry; terminal controls have no successor. Only ready + complete plan + satisfied last step/admission + fresh identity permits insertion. Host stage judgments explicitly include source resolution, binding closure, static-derived evaluation, admitted static evidence, representation contracts, and residual validation. admission_result means all required judgments are admissibly satisfied; declaring the judgment does not implement it.

The controller is a finite projection. Payload interpretation, cursor bounds, host completion reports, liveness, full-state reachability, primitive/checker correctness, and atomic concurrent insertion remain outside this dispatch check. A wrong host can supply an unsound satisfied result. A real registry must enforce integrity, freshness, exact references, immutability, and atomic publication.

<a id="I04"></a>
## I04 · Supplied checks and finite-controller claim

Two Draft 2020-12 schemas, three YAML/JSON mirror pairs, vector candidate invariants, EBNF parsing, abstract typing, logical sorting/definition closure, source/AST agreement, phase-judgment resolution, and finite guard/effect behavior are checked. The original 38 and kernel 37 tests total 75; all 400 declared controller state/input combinations, including terminals, are inspected. Ten bridge-obligation ASTs match the source; none is proved.

The vector subset includes exact references/kinds/identities; abstract/concrete separation; substitution remainders; type/Bool checks; derived cycles; binding closure and fixed choices; constants/inputs; full predicate coverage; exact syntactic dependencies and unchanged validators; dependency-ordered plans; fixed-array declarations/fixture lengths; carrier encodings; trust allowlists; refusal of unsupported certification.

The kernel subset adds closed constructors/signatures; logical scope/arity/sorts; typed nonrecursive definitions; generic opaque-carrier typing; four distinct bridge kinds and contextual relation signatures; positively required empirical gates on the same arguments; source/header/definition/expression/obligation agreement. Negative cases include undeclared symbols, syntax errors, gate weakening, hidden effects, unsafe publication, and invalid certification labels.

Finite-controller proposition: exactly one enabled transition per nonterminal input combination; none for terminal states; failure/unready cases cannot publish; nonpublication transitions preserve the registry. Argument: explicit finite enumeration plus effect checks, relative to the table/inspector. This is not full-state model checking, liveness, host soundness, whole-system verification, or runtime equivalence.

<a id="I05"></a>
## I05 · Serialization and schema scope

“JSON Schema 12” means Draft 2020-12; both schemas declare its standard dialect URI. artifact-bundle.schema.json applies to vector.bundle.*; closed-model.schema.json applies to closed-model.*. architecture.spec.* is parsed/compared but has no separate metaschema.

Three YAML/JSON pairs must denote the same JSON-compatible tree. UTF-8 required. Reject duplicate/non-string keys, aliases, anchors, merge keys, custom/explicit tags, and native nonfinite numbers. Exclude implicit YAML 1.1 boolean/timestamp coercions; yes/on/date-looking tokens remain strings. Nat/Int payloads are canonical decimal strings. Float64 uses 16 lowercase hexadecimal bit digits, most-significant-byte first; signed zero/infinities are preserved and only `7ff8000000000000` encodes NaN. Well-formed payload ⇏ passing domain predicates.

Kernel terms/formulas, symbol tables, definitions, guards, and bridge obligations are tagged data, not executable prose. The older vector profile's formula/axiom/mapping/evidence strings remain commentary; typed kernel ASTs do not certify those strings. Structural validity is not semantic publication or a proof.

<a id="I06"></a>
## I06 · Evidence and implementation limits

The bundle purpose is conformance_fixture; no parser/schema validator publishes objects. Expected outputs, satisfied labels, and conditional bridges are not self-authenticating. All four kernel bridges remain conditional, evidence_status=not_supplied. The selected arithmetic contract is a declared trust assumption, not tested numerical evidence.

Not supplied: full elaborator/compiler/construction engine; verified primitive/validator behavior, rounding/error/resource guarantees; static-truth verification from labels; evidence-content/certificate replay or authorization authenticity; trusted-code correctness evidence; proofs of bridge obligations, theory consistency, or arbitrary consequence; machine-checked typing/preservation metatheory; empirical-reference authenticity; independent interoperability or performance/usability/empirical-superiority results.

Expression termination is semantic and conditional, not an evidence-search or finite-resource guarantee. A well-sorted formula can be false or unsupported. Unknown never defaults to publication or an empirical negation.

<a id="I07"></a>
## I07 · Empirical records and protocol boundary

MapsE binds prediction, observation, and context, not merely ontology classification. A concrete protocol supplies prediction and observation-normalization maps, criterion inputs/pass-fail meaning, applicability, and uncertainty meaning independently of assessment. Context identifies protocol, measured-quantity designation, and applicable units/frame. Records supply source/provenance, observation time, calibration references, measured payload, and uncertainty specification.

No instrument/distribution/statistical test is prescribed. A tolerance label does not define uncertainty. CalibrationAccepted may incorporate explicit protocol-justified non-applicability where instrument calibration is genuinely inapplicable; unit/frame compatibility may similarly cover dimensionless or nonspatial data. These are evidence-backed applicability findings, not exemptions for missing required calibration. Readiness/pass supports the declared claim under the protocol; readiness/failure challenges that prediction/correspondence/protocol combination; missing evidence is unknown; outside applicability is not_applicable.

The inspector unfolds positive definitions and verifies the same a,o,k in every required gate; it does not inspect calibration certificates, validate instruments, or decide a concrete comparison criterion. observation_records=[]; no observation, calibration event, measured displacement, or empirical support is supplied. The fixture is synthetic. Missing records entail neither positive nor negative empirical facts.

<a id="I08"></a>
## I08 · Interpretation evidence for the example

| Bridge | Completed application claim | Supplied evidence |
|---|---|---|
| B_C | Runtime realization of admitted symbolic computation | Source/AST and finite-controller checks, no runtime proof |
| B_O | Operational-vector meaning or separately justified mathematics | Conditional mapping, no automatic exact-real norm |
| B_E | Prediction/observation agreement under a protocol | No observations/support |
| B_H | Consequences in an information-artifact or other profile | Conditional profile, no actual-world truth |

`Member(ηₛ(ρ),Vector3)` requires its domain predicate and transfer contract, not the schema's Vec3 origin. Mapping coordinates into real numbers does not make a computed floating-point length an exact norm. A shared template does not establish inter-runtime equivalence or empirical reference.

<a id="I09"></a>
## I09 · Conformance and remaining evaluation

| Level | Meaning | Supplied status |
|---|---|---|
| L0 | Restricted UTF-8 JSON/YAML and TRAL lexical/syntax processing | Parsers/tests |
| L1 | Draft 2020-12 structure | Two schemas |
| L2 | Selected typing/closure/dependency/source-AST/controller checks | Explicit subset only |
| L3 | Full construction and evidence-content verification | Not supplied |
| L4 | Bridge proofs and profile-model certification | Not supplied |
| L5 | Actual-world applicability and empirical-reference assessment | Not supplied |

Next evaluation requires an elaborator/runtime, proof-object/certificate interfaces, numerical-profile checks, and publication with an explicit trusted base. Add a structurally different domain and independent implementation. Empirical claims require real data and a prospective protocol; metaphysical use requires a declared position and applicability argument. No performance/usability/empirical-superiority result is reported.

<a id="I10"></a>
## I10 · Requirement and content traceability

| Requirement | Current location | Boundary |
|---|---|---|
| Abstract symbolic EBNF | Self-definition D03; symbolic-language.ebnf | Parsing ≠ full elaboration |
| Agnostic closed model | Kernel K01–K05; self-definition D02 | Not closed-world truth/theory-free neutrality |
| Machine-readable computation | Kernel K09–K10; I03; closed-model.* | Host correctness remains assumed |
| Computation bridge | K11 | No compiler/runtime proof |
| Ontology bridge | K12 | No provenance-based membership |
| Empirical bridge | K13–K14; I07 | No observations/support |
| Metaphysical bridge | K15–K16 | No external existence from validation |
| Unicode/YAML/JSON | D03; I05; existing records/schemas | Serialization ≠ semantics |

[content-map.yaml](content-map.yaml) maps every preceding manuscript block to current anchors and retains original line ranges/fingerprints. All 22 fenced blocks and all seven references are preserved exactly; canonical machine-readable files/checkers remain unchanged. Semantic relocation is editorially mapped, not a machine proof of natural-language equivalence. The exact pre-edit source is recoverable from committed Git-note history; no loose earlier-draft copy is retained.

<a id="I11"></a>
## I11 · Authorship, evidence provenance, and reuse

The four-category design, parameter modes, and vector scenario originate in the author-supplied design. TRAL/kernel layers are proposed additions; successful limited checks are not independent implementation or empirical evaluation. References [1]–[7] remain in the [scientific presentation](../two_realm_ontology_revised_manuscript.md#S07), unchanged and not re-audited here. No new literature-dependent effectiveness claim is added.

Before submission: supply authors/affiliations/venue metadata; expand relevant-system comparisons; choose whether to instantiate empirical/metaphysical interfaces. A position-specific application needs its own axioms/literature; empirical claims need data/protocol evidence. Required disclosures must reflect the authors' circumstances and venue policy.
