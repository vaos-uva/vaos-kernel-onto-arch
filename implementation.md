# Implementation — reviewed YAML/AJSON stack

## I1 · Reproduce

Run from this directory:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_m2.py
PYTHONDONTWRITEBYTECODE=1 python3 check_semantic_profile.py
PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py
# Optional historical TRAL regression:
PYTHONDONTWRITEBYTECODE=1 python3 check_spec.py
```

Current test counts and review evidence have one home: [review-and-fixes.md](review-and-fixes.md). The exact current-file inventory is [content-map.yaml](content-map.yaml), with a checked readable projection in [README.md](README.md). Historical deleted-path lists are read from its referenced Git manifest, not mixed into the current file list. The stack/standard definitions and proposed capabilities have one home: [standards-stack.md](standards-stack.md).

Dependencies: Python 3, PyYAML, jsonschema, POSIX-compatible `grep`; Git for historical checks. The optional historical TRAL parser also requires Lark. No RDF/SHACL engine is installed; there is no network fallback for context or schema resolution.

## I2 · Canonical resources

| Resource | Responsibility |
|---|---|
| [m2.meta.yaml](m2.meta.yaml) | Meta-schema, notation grammar, supported stack/policy and constructive witnesses |
| [m1.example.yaml](m1.example.yaml) | Human-readable M₁ example, checked equal to the required M₂ root witness |
| [m2-language.abnf](m2-language.abnf) | Readable grammar mirror; checked after text newline normalization |
| [semantic-context.yaml](semantic-context.yaml) | Sole JSON-LD context definition |
| [semantic-shapes.yaml](semantic-shapes.yaml) | Candidate SHACL graph with shared context reference |
| [semantic-ontology.yaml](semantic-ontology.yaml) | Candidate RDF/OWL vocabulary with shared context reference |
| [semantic-envelope.schema.yaml](semantic-envelope.schema.yaml) | Envelope profile 3.0.0, role/class correlation and small constructive witness |

`check_m2.py` owns the shared YAML/AJSON codec and extension predicate. `check_spec.py` uses that same codec; it no longer has a second loader or text-JSON parser. `check_model.py` compares hashable, type-tagged AST structures rather than serializing them to text keys.

The Decimal writer emits a dotted mantissa even for integral/exponent forms, so PyYAML cannot introduce an explicit numeric tag rejected by the loader. Nonfinite emission and cyclic host containers fail with controlled errors. Acyclic shared host values are serialized as repeated tree values, without aliases.

## I3 · Derived data, not duplicate files

The ASCII-alias example is generated from the M₁ source during tests. `check_semantic_profile.py` constructs the M₂/M₁ metadata view in memory and verifies its exact source/payload relation. Neither derived view has an independently maintained snapshot file.

Both graph resources and the envelope refer to `urn:two-layer:context:2.0.0`. The offline catalog resolves that identifier to the context resource named by M₂; unknown references fail. This lookup loads AJSON only. A future JSON-LD processor must be given a matching document-loader adapter; expansion/to-RDF has not run.

The envelope correlates M₁/M₂ layers with their class plus `prov:Entity`, without imposing an array order on those two class identifiers. Structural validation alone cannot compare arbitrary fields with an opaque payload: a separate projection predicate checks exact source data and unique node identities. The SHACL candidate declares a matching class/layer condition, but its execution is not claimed.

M₂'s root witness, the separate readable M₁ example, and the embedded/readable grammar are intentional contract/witness mirrors with equality checks. Removing these would remove evidence or the requested readable definition. Arbitrary snapshots and copied contexts are not required evidence and have been removed.

## I4 · Historical migration and versions

[artifact-bundle.schema.yaml](artifact-bundle.schema.yaml) and [closed-model.schema.yaml](closed-model.schema.yaml) are AJSON-preserving conversions of the two older supplementary schemas. Their model identities/contracts were not relabelled as the current M₂/M₁ core. The three existing canonical supplementary YAML records replace their removed text mirrors; architecture metadata now explicitly says historical supplement and names YAML resources.

The core remains version 2.0.0. The semantic envelope is separately versioned **3.0.0** because its context representation changed from copied objects to a catalog identifier and invalid class combinations are now rejected. No compatibility with the former envelope representation is asserted.

Old JSON-named files, generated snapshots and retired surface copies are preserved only in the fixed Git revision recorded in [content-map.yaml](content-map.yaml). The audit verifies original history bytes and explicit migrations; it no longer falsely requires every migrated working file to remain byte-identical. Manuscript notes preserve the exact prose, including its unchanged seven research references.
