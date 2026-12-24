# Implementation — M₂/M₁ stack 2.0.0

## I1 · Active contract

| File | Purpose |
|---|---|
| [m2.meta.yaml](m2.meta.yaml) | Self-describing meta-schema, ABNF string, stack, rules and witnesses |
| [m1.example.yaml](m1.example.yaml) | Unicode-notation Pair concept; exactly M₂'s root witness |
| [m1.ascii.yaml](m1.ascii.yaml) | ASCII-alias version with equal normalized meaning |
| [m2-language.abnf](m2-language.abnf) | ASCII/CRLF readable grammar mirror |
| [abnf_core.py](abnf_core.py) | Direct recognizer for the used RFC 5234 subset |
| [check_m2.py](check_m2.py) | YAML→AJSON loader, conformance and regression tests |
| [check_semantic_profile.py](check_semantic_profile.py) | AJSON projection/envelope checks only |
| [check_documents.py](check_documents.py) | Current alignment, links and exact history audit |
| [standards-stack.md](standards-stack.md) | Roles, standard sources, limits and recommendations |

The semantic context, shapes, ontology, envelope schema and view are linked in [standards-stack.md](standards-stack.md). All five are YAML/AJSON resources. No new printable JSON, JSON-LD-text or Turtle artefacts are required.

Run from this directory:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_m2.py
PYTHONDONTWRITEBYTECODE=1 python3 check_semantic_profile.py
PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py
```

Dependencies: Python 3, PyYAML, jsonschema, a POSIX-compatible `grep`; Git for the history audit. No active Lark dependency. No remote schema/context resolution, registry publication or user-supplied host-code execution occurs.

## I2 · Executed checks

- M₂⊨M₂ and M₁⊨M₂; four base root/named-concept witnesses.
- 53 negative core cases: malformed/old declarations, unknown constructors, references, recursion, witnesses, closure, fourth ports, unsupported regex and YAML/profile errors, including control characters in identifiers.
- ASCII aliases for both levels; ASCII-escaped YAML tree preservation; RFC 5234 case rules; exact decimal YAML round-trips and integral-decimal schema validation.
- Scalar, exact numeric and guarded recursive positive concepts.
- Semantic-envelope schema satisfies M₂ and validates its constructive witness.
- Explicit metadata projection preserves both original AJSON payloads; six malformed envelopes rejected.
- Context/shape/ontology resources load to AJSON; declared graph targets/classes are inventoried. This is not graph validation.

The local number representation is exact for admitted finite decimals; resource limits remain. Plain `.nan` is a string, never a numeric NaN. The loader does not expose unrestricted YAML graph/tag behavior. `Validator` registers its Decimal integer adapter so `$schema`/reference evolution cannot accidentally fall back to the stock host-number test.

The ABNF compiler supports the forms used by the profile and rejects unsupported forms. The lexical processor runs `grep -E -x` without a shell in locale C. Schema `pattern` is not sent to POSIX; only the two qualified name/local-pointer patterns are admitted by this bootstrap.

## I3 · Not executed

JSON-LD expansion/to-RDF; general IRI validation; RDF graph well-formedness; SHACL validation/focus-node reports; OWL reasoning/consistency/profile checks; SPARQL; authenticated provenance; IDE/code generation. RDF/SHACL engines are not installed. These require explicit adapters and integration tests, not status-label promotion.

The JSON-LD projection's `payload` is an AJSON object typed `@json`, not a printable string. Losslessness is established only for this pre-RDF AJSON projection. Any semantic processor must separately demonstrate number handling, canonicalization and round-trip behavior on its admitted profile.

SHACL shapes cover projected metadata and target both modelling roles plus bridge nodes. They do not replace the full core acceptance predicate. The three external example port targets remain illustrative and `declared`.

## I4 · Breaking evolution and retained work

The 1.0 core is preserved at the revision in [content-map.yaml](content-map.yaml). Its two old surface files now live unchanged under [retired/m2-language.ebnf](retired/m2-language.ebnf) and [retired/m1.example.symbolic](retired/m1.example.symbolic). They are historical, not active grammar/artefact syntax. A 1.0 model must be explicitly migrated and revalidated for 2.0; no automatic migration tool is supplied.

The earlier TRAL/staging/controller/vector/fourth-port machine files remain byte-identical supplementary work. Their separate historical regression command is `python3 check_spec.py`. Passing it does not make those older formats part of the active stack.

Previous prose, the 192-unit source map, 22 original fenced blocks and seven references remain exactly recoverable through Git revisions/notes. The audit also checks unchanged hashes for all 12 supplementary machine files. Keep the repository **and** `refs/notes/source-manuscript`; Markdown copies alone do not preserve that evidence.
