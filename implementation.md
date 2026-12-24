# Implementation — minimal M₂/M₁ core

## I1 · Active files

| File | Purpose |
|---|---|
| [m2.meta.yaml](m2.meta.yaml) | Self-describing Draft 2020-12 meta-schema, grammar, rule selection and witnesses |
| [m1.example.yaml](m1.example.yaml) | Pair concept conforming to M₂; exactly the M₂ root witness |
| [m1.example.symbolic](m1.example.symbolic) | The same concept as a parsed Unicode declaration with compact JSON body |
| [m2-language.ebnf](m2-language.ebnf) | Readable exact mirror of M₂'s embedded grammar |
| [check_m2.py](check_m2.py) | Standalone parser, self/conformance checker and tests |
| [check_documents.py](check_documents.py) | Active-document and historical-content audit |

Run from this directory:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_m2.py
PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py
```

Dependencies: Python 3, PyYAML, jsonschema, Lark; Git for history checks. No runtime compilation, network resolution, registry publication, or host-code evaluation occurs. JSON conversion and symbolic source generation are tested in memory; compact YAML is the authoritative on-disk data representation.

## I2 · Checked results

M₂⊨M₂ and M₁⊨M₂ pass. Four root/named-concept witnesses pass. The checker rejects 29 negative cases, including unresolved/external references, unguarded recursion, unknown constructors, invalid witnesses, undeclared required fields, unclosed objects, a fourth bridge, unsupported certification labels, and malformed serializations/headers. A scalar concept and a guarded recursive concept provide additional positive checks. JSON/YAML and Unicode symbolic round-trips agree for the supplied fixtures.

The three example bridge targets are illustrative named external ports. Their status remains declared; no external interpretation/proof is supplied. Consistency is witnessed non-emptiness in this schema fragment, not a theorem about the checker or arbitrary theories.

## I3 · Prior work is supplementary, not the core

The earlier TRAL language, Ω‡/Ω†/β‡/β† staging model, finite controller, vector profile, and empirical bridge remain recoverable and their existing machine files are unchanged. They do not define M₂/M₁ or add a required bridge. Their older checks remain runnable with check_spec.py; they are separate evidence from check_m2.py.

The four previous scientific documents and their original coverage map are preserved at the revision recorded in [content-map.yaml](content-map.yaml); manuscripts outside the Git tree have byte-exact Git notes. Recovery needs the repository plus refs/notes/source-manuscript, not Markdown copies alone.
