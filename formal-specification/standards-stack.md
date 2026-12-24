# Standards stack — version 2.0.0

**Architecture:** M₂ ⊨ M₂; M₁ ⊨ M₂. Exactly three interpretation ports from M₁: ontology, computation, metaphysics. Standards processors belong to the explicit bootstrap; they do not introduce M₃.

**Representation contract:** YAML → AJSON. JSON means the abstract data model, not a printable artefact language. Schemas, contexts, graph profiles and projected data are supplied as YAML.

## 1 · Stack and evidence boundary

| Layer | Selected standard/profile | Role | Current evidence |
|---|---|---|---|
| Symbols | Unicode scalar values, UTF-8; ASCII-safe sublanguage | Encoding and safe aliases | UTF-8 loading; Unicode/ASCII fixtures and round-trips checked |
| Formal language | Alphabets, languages and recognition | Distinguish syntax from acceptance/interpretation | Explicit in the formal kernel |
| Lexical recognition | IEEE Std 1003.1-2024, POSIX ERE; ASCII; locale C | Whole-value identifier recognition | `grep -E -x` tests; no claim to implement all POSIX regex features |
| Grammar definition | RFC 5234 ABNF only | Symbolic `x-notation` grammar | Embedded grammar and readable mirror agree; profile recognizer tested |
| Serialization | YAML 1.2.2 restricted block profile | Human-readable representation | Strict loader; invalid-profile inputs rejected |
| Load target | AJSON | Finite abstract maps/arrays/scalars | Exact decimal and Unicode-scalar checks |
| Structural foundation | JSON Schema Draft 2020-12 | Meta-schema and declarative schema constraints over AJSON | M₂ self-conformance, M₁ conformance, witnesses and envelope checks |
| Semantic mapping | JSON-LD 1.1 context | Explicit projection of metadata into RDF terms | AJSON projection/envelope checked; JSON-LD processing **not executed** |
| Graph constraints | SHACL, W3C Recommendation 2017 | Constraints on the mapped RDF graph | Shape resource declared; SHACL **not executed** |
| Semantic definitions | RDF 1.1 and OWL 2 | Vocabulary and model-theoretic interpretation | Ontology resource declared; graph conversion/reasoning **not executed** |
| Provenance | W3C PROV-O | Entity/activity/agent and derivation vocabulary | Entity typing and context terms supplied; lineage verification **not executed** |
| Query | SPARQL 1.1 | Queries against a resulting RDF dataset | Proposed integration; **not executed** |

JSON Schema is the foundation for structural validation; SHACL is not its replacement. JSON-LD mapping does not itself impose constraints. OWL inference does not turn open-world semantics into the core's closed-record validation.

## 2 · Symbols, regex and grammar are different contracts

Let Σ_U be Unicode scalar values and Σ_A the ASCII subset. UTF-8 maps symbol sequences to octets. The notation language has an ASCII-safe sublanguage; `M2`, `M1`, `:=`, `|=` are typed aliases for `M₂`, `M₁`, `≔`, `⊨`.

Two distinct operations are tested:

1. ASCII-only YAML using Unicode escapes loads to the **same** AJSON tree.
2. Literal ASCII notation aliases produce a different `x-notation` string, but the **same normalized notation meaning**. Only that typed root field is normalized. Arbitrary descriptions, witnesses and user strings are untouched.

No global Unicode normalization or symbol substitution is assumed. Whole-tree equality, normalized notation equality and RDF graph equivalence are different relations.

[m2-language.abnf](m2-language.abnf) defines symbolic scalar values **inside** YAML. It does not redefine the YAML grammar, nor wrap a printable body. RFC 5234 quoted ASCII terminals are case-insensitive; numeric terminals are case-sensitive. The supplied grammar uses numeric octet sequences for the Unicode tokens and for case-sensitive `M1`/`M2`/`self`. Its standalone mirror is ASCII with CRLF line endings; YAML normalizes its embedded scalar to LF. The checker compares them after text line-ending normalization.

[abnf_core.py](abnf_core.py) directly recognizes the flat, nonrecursive RFC 5234 forms used here: references, alternation, concatenation, repetitions and quoted/numeric octet terminals. It is a profile recognizer, not an implementation of every RFC 5234 construct. Unused groups/options, incremental/prose forms and recursion are rejected. There is no active BNF/EBNF translation or Lark dependency.

**Regex dialects must stay separate:**

- The selected lexical checker is POSIX **ERE**, not BRE; identifiers use `[A-Za-z_][A-Za-z0-9_]*`, matched as a whole in locale C.
- JSON Schema `pattern` has **ECMA-262** semantics, not POSIX semantics. The installed Python evaluator uses Python regex internally. This bootstrap therefore admits only the two portable name/local-pointer patterns in `SCHEMA_PATTERNS`; other patterns fail pending a qualified adapter. It does not claim full ECMA-262 support.
- SHACL `sh:pattern` uses **SPARQL REGEX**, not POSIX ERE. No such constraint is asserted to have run here.

A regular lexical language is not the full YAML language or the entire conformance predicate.

## 3 · YAML is the representation; AJSON is the target

AJSON is a finite tree of null, booleans, Unicode-scalar strings, finite decimal numbers, ordered arrays and unordered maps with unique string keys. The implementation uses Python integers and exact `Decimal` values, avoiding a binary64 round-trip. Integral decimals satisfy JSON Schema's `integer` type. Practical memory/implementation limits still apply; unbounded numeric capacity is not claimed.

The chosen loader is narrower than general YAML:

- one UTF-8 document; block mappings/sequences; empty `{}` and `[]` remain valid YAML collection literals;
- no nonempty flow collections or separate printable JSON parser/body;
- no duplicate/non-string/merge keys, aliases, anchors or explicit tags;
- only the declared null/boolean/decimal scalar resolution; dates and legacy boolean spellings stay strings;
- `.nan`/`.inf` spellings stay strings, not numeric values; native nonfinite numbers and non-scalar Unicode values are outside AJSON;
- no timestamps, binary objects, cycles or sharing in the load target.

Thus unrestricted YAML is **not** claimed to load into AJSON safely. The `.json` filename component is prohibited throughout the delivered tree, including historical supplements and uppercase/hidden/compound forms. Superseded printable bodies and JSON-named files exist only in fixed Git history, not under alternative current filenames. Markdown and the readable `.abnf` definition are documentation/grammar resources, not serialized artefact bodies; the grammar is also an AJSON string in M₂.

## 4 · Semantic resources and explicit projection

| YAML resource | Loaded role |
|---|---|
| [semantic-context.yaml](semantic-context.yaml) | JSON-LD 1.1 context, including PROV-O derivation terms |
| [semantic-shapes.yaml](semantic-shapes.yaml) | Candidate SHACL shapes graph, expressed through JSON-LD in AJSON |
| [semantic-ontology.yaml](semantic-ontology.yaml) | Candidate RDF/OWL vocabulary, expressed through JSON-LD in AJSON |
| [semantic-envelope.schema.yaml](semantic-envelope.schema.yaml) | M₂-conformant M₁ schema for the projection envelope, profile 3.0.0 |

Semantic views are derived in memory by `check_semantic_profile.py`; there is no duplicate view file. The shapes, ontology and envelope reference `urn:two-layer:context:2.0.0`, mapped by the explicit offline catalog to the sole context definition. Unknown catalog references fail; there is no remote fallback. Context lookup loads AJSON only. A future JSON-LD processor needs a corresponding document-loader adapter.

The projection emits identity, level, conformance target and bridge records. It preserves the **complete original AJSON object** under `payload`, whose context definition uses JSON-LD `@type: @json`. The payload is structured data, not a string containing a printable body. Applying a context indiscriminately to every schema keyword could drop unmapped content; this profile does not do that.

Array order in AJSON is preserved in the payload. Outside it, RDF multivalued properties are not automatically ordered; ordered RDF values require an explicit `@list` mapping. SHACL `sh:in` choices in the supplied resource use `@list`.

The shapes target both `tl:MetaModel` and `tl:Artefact`, and separately `tl:Bridge`; the planned graph test must demonstrate nonempty target/focus-node sets, not report vacuous success. The candidate includes a class/layer condition that accounts for MetaModel being a subclass of Artefact. This declaration has not been executed. The AJSON envelope already rejects M₁/M₂ class mismatches and requires `prov:Entity`; exact payload/source equality is a separate checked predicate. These constraints cover projected metadata, not every assertion hidden in the payload. Core closure and witnessed consistency remain separate conditions.

The local test checks AJSON structure and exact payload preservation **before** semantic processing. Any future processor must separately demonstrate exact-number handling, canonicalization and round-trip behavior for its admitted numeric profile. The metadata projection is a representation of declarations, not another domain-interpretation port from M₂. It does **not** certify JSON-LD expansion, IRI validity for arbitrary inputs, RDF graph well-formedness, SHACL conformance, OWL 2 profile membership/consistency or SPARQL results. Those require qualified processors and integration tests. No RDF/SHACL engine is installed in this environment.

PROV-O terms describe lineage; their presence does not authenticate it. No activity/agent history is invented for the examples. URI-based names are identifiers; dereferenceability, knowledge-graph publication and query endpoints are proposed integrations, not delivered services.

## 5 · Recommendations, not implemented claims

### Unified entry point and extensibility

Prefer **one versioned entry point over a modular schema set**, with shared identifiers/reference/version definitions. M₂ and its local definitions provide the minimal foundation; the envelope schema demonstrates another M₁ concept. This is not yet a schema library covering every organizational metadata type.

| Proposed family | Intended coverage | Status |
|---|---|---|
| Entity schemas | Entity identity, attributes and relationships | Proposed profile |
| Type system | Shared value/concept definitions and permitted compositions | Minimal core exists; broader profile proposed |
| API schemas | Interface contracts, request/response and error shapes | Proposed profile; no implementation generated |
| Event schemas | Event envelopes, payloads and schema versions | Proposed profile |
| Configuration schemas | Parameters and configuration constraints | Proposed profile |

Extensibility must use declared, versioned modules with witnesses/tests and explicit vocabulary support. An unrestricted unknown-key escape hatch would defeat the closed-language contract. Organization-specific meaning belongs in named M₁ concepts and interpretation ports, not an undeclared fourth bridge.

### Evolution and interoperability

The core's **breaking 2.0.0** introduced new identities, required notation, ABNF-only symbolic scalars, and YAML→AJSON in place of the old printable-body envelope. This review keeps that core version unchanged. The separate semantic-envelope profile is **3.0.0**: it replaces embedded contexts with a shared catalog reference and tightens layer/class constraints. Old 1.0 artefacts are not silently accepted. Migration must update identities/conformance targets and notation, remove the retired envelope, and revalidate witnesses. No automatic migration utility or backward-compatibility theorem is claimed.

For future releases, publish a change policy, migration functions and a compatibility test matrix. Backward compatibility is an explicit acceptance relation between versions, not a consequence of a version label. Interoperability requires common profiles and tested processor behavior, especially numbers, regex and graph mapping.

### Benefits and governance

Machine-readable declarations and local validation are demonstrated. Schema-aware IDE completion, code generation, semantic inference, knowledge-graph integration and SPARQL access are opportunities, not tested outputs of this prototype.

The proposed standards-compliance layer should record the **named standard/framework and version, applicable clauses, constraint mappings, evidence and review outcome**. Generic compatibility with “ISO”, “W3C”, data governance or regulation cannot be inferred from using these vocabularies. Draft 2020-12 is a JSON Schema specification, not an ISO standard or a W3C Recommendation.

| Principle | Concrete requirement |
|---|---|
| Comprehensiveness | Publish coverage/gap inventories for the selected metadata families |
| Flexibility | Admit explicit extension modules without weakening closure |
| Evolution | Version contracts; test migrations and compatibility |
| Openness | Use published formats; document profiles, licenses and conformance tests |
| Community governance | Publish contribution/review rules; do not claim a community already exists |
| Vendor neutrality | Keep normative contracts independent of a particular implementation |
| Documentation | State the trusted base, processor limits and execution status |

## 6 · Pinned primary sources

These normative links support the technical stack; they are separate from the manuscript's retained seven research references.

- [RFC 5234 — ABNF](https://www.rfc-editor.org/rfc/rfc5234.txt)
- [POSIX Issue 8 / IEEE Std 1003.1-2024 — regular expressions](https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap09.html)
- [YAML 1.2.2](https://yaml.org/spec/1.2.2/)
- [JSON Schema Draft 2020-12 validation](https://json-schema.org/draft/2020-12/json-schema-validation)
- [JSON-LD 1.1](https://www.w3.org/TR/json-ld11/)
- [SHACL Recommendation](https://www.w3.org/TR/shacl/)
- [RDF 1.1 concepts](https://www.w3.org/TR/rdf11-concepts/)
- [OWL 2 overview](https://www.w3.org/TR/owl2-overview/)
- [PROV-O](https://www.w3.org/TR/prov-o/)
- [SPARQL 1.1 query](https://www.w3.org/TR/sparql11-query/)
