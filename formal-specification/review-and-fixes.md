# Review, gap fixes and deduplication

**Reviewed baseline:** Git `f4d39d38142bbda8d5c33d526bdbe3012a4f7186`.

**Scope:** manuscript, M₂/M₁ validators, semantic resources, supplementary formats and filename policy.

**Result:** fixes applied and regression-tested; no `.json` files remain in the delivered tree. The core remains 2.0.0; the revised semantic envelope is separately versioned 3.0.0.

## 0 · Current project-file reconciliation

The current project has **27 visible files**, **2 hidden configuration files**, and **1 related manuscript outside the code-project directory**. Of the 27 visible files, 18 are current core/semantic/documentation/audit files and 9 are retained historical-supplement files that still physically exist. No new file was added for this reconciliation.

The former manifest mixed current paths with deleted-path recovery records. Those historical records are now read only from the fixed `d6355d7622538c27a6c7b123b8ac5adbf6ca96f6` Git manifest. The working [content-map.yaml](content-map.yaml) lists existing files only, and [README.md](README.md) provides the complete, checked live list with each file's role and review outcome. Existing legacy files are explicitly labelled retained, not deleted.

The audit now requires exact agreement between disk, manifest, counts and README links. It rejects phantom entries, omitted files, wrong counts, unknown roles and missing hidden-configuration entries. Review covers all Python modules, YAML resources, schema syntax, document links and the executable regression suites; it is not a proof of arbitrary program or graph semantics.

A saved UI tab or cached sidebar is a separate surface. The available file tools cannot unregister such entries; refresh that surface and identify any exact name that still appears. No UI-cache removal is claimed.

## 1 · Findings and applied fixes

All findings below have **high confidence**, based on file inspection or reproduced behavior. Quotes refer to the reviewed baseline, not the corrected text.

### F1 · Major — retained formats violated the filename rule

> Old sources remain unchanged in retired files and Git history; old identities are not silently accepted.

Preserving history is valid, but retaining five JSON-named working files did not meet the user's folder-wide rule. Two were the only serialized copies of supplementary schemas; three were redundant mirrors of YAML records.

**Applied fix:** convert the schemas to [artifact-bundle.schema.yaml](artifact-bundle.schema.yaml) and [closed-model.schema.yaml](closed-model.schema.yaml), remove the three redundant mirrors, and audit the whole delivered tree. Replace physical retired copies with fixed Git recovery records. The guard rejects uppercase, hidden and compound JSON suffixes; files are not merely hidden by an ignore rule.

### F2 · Major — Decimal coverage missed valid number forms

> Unicode/ASCII notation, YAML/AJSON round-trips and exact decimals pass.

The original fixtures passed, but coverage was incomplete. Round-tripping `Decimal('1')`, `Decimal('1E+3')` or `Decimal('1E-30')` failed: the writer introduced an explicit float tag that the loader correctly prohibited.

**Applied fix:** rewrite the Decimal representer to emit a dotted mantissa without an explicit tag, and add integral/exponent/signed-zero round-trips. Reject nonfinite emission and cyclic host containers with controlled errors; keep acyclic shared values valid by writing repeated tree values.

### F3 · Major — envelope class and layer could disagree

> The additional semantic-envelope schema satisfies M₂. Its explicit AJSON projection preserves original payloads, and six malformed envelopes are rejected.

The six original cases did not cover an M₁ node labelled `tl:MetaModel`; that mutation was structurally accepted. Envelope conformance also did not establish arbitrary source/payload equality or unique projected node identity.

**Applied fix:** add correlated layer/class constraints, require the proper class plus `prov:Entity`, and keep the two type identifiers unordered. Add a separate exact projection predicate and identity check. The candidate SHACL condition now accounts for `tl:MetaModel` being a subclass of `tl:Artefact`; this is a declaration, not an executed SHACL result.

### F4 · Minor — malformed schemas escaped controlled rejection

Baseline code in `Core.validate`:

```python
nodes=inspect(doc);check_schema(doc)
```

Setting `required` to a number raised `TypeError` during inspection instead of the expected domain error. Similar malformed structures needed admission checks before shape-dependent operations.

**Applied fix:** perform AJSON/meta-schema admission before inspection, validate Draft keyword shapes before traversing them, and add rejection tests for malformed required fields, schema children, definition maps and bridge collections.

### F5 · Minor — independent copies increased drift risk

Full context definitions occurred six times. The saved semantic view and ASCII example were generated data, while the large envelope witness repeated the full M₂/M₁ view. The historical checker also maintained a second, weaker loader.

**Applied fix:** keep one context definition with an offline catalog reference, derive views/ASCII fixtures in memory, replace the large witness with a small valid null-model projection, and share one YAML/AJSON codec and abstract-value key. Add a whole-file AJSON duplicate guard; map key order is ignored, array order is preserved, and booleans are distinct from numbers.

## 2 · Deduplication measured

| Measure | Before | After |
|---|---:|---:|
| Working files with `.json` extension | 5 | 0 |
| Full JSON-LD context definitions | 6 | 1 |
| Semantic-envelope schema lines | 574 | 143 |
| Semantic-envelope schema bytes | 15,607 | 3,423 |
| Persisted derived ASCII/view snapshots | 2 | 0 |
| Physical retired surface copies | 2 | 0 |

The envelope is **78.1% smaller by bytes**. These measurements concern resource duplication, not scientific novelty or semantic equivalence of arbitrary prose.

**Intentional repetition retained:** the M₂ root witness equals the readable M₁ example; the embedded ABNF equals its readable mirror. These are checked contract/witness data, not independent authorities. Removing them would remove self-conformance evidence or the requested readable grammar.

## 3 · Executed verification

| Check | Result |
|---|---|
| M₂ self-conformance / M₁ conformance | Pass |
| Base root/named-concept witnesses | 4 checked |
| Exact current inventory | 27 visible + 2 hidden project files; 1 related manuscript |
| Inconsistent inventory cases | 5 rejected |
| Static project review | 6 Python modules, 12 YAML resources, including 5 schemas |
| Core rejection cases | 64 rejected |
| Malformed semantic envelopes | 12 rejected |
| Inconsistent source/projection relations | 3 rejected |
| Off-catalog context references | 3 rejected |
| Extension-policy bypasses | 7 rejected |
| Whole-file AJSON duplicate cases | 2 rejected |
| Historical supplementary mutation/parser tests | 75 pass |
| Historical finite dispatch cases | 400 checked |
| Original source recovery | 192 units, 22 fenced blocks, 7 unchanged references |
| Original supplementary history | All 12 original files verified in Git |
| Supplementary schema conversion / mirror migration | 2 / 3 audited |

Commands are in [implementation.md](implementation.md). The archive audit compares historical hashes with historical bytes, and migration results with current YAML; it does not claim changed working files are byte-identical to the old formats.

## 4 · Preservation and remaining limits

The two converted schemas preserve their abstract values and model identifiers. The supplementary architecture record also updates resource pointers, removes mirror declarations and marks its scope explicitly historical. The older four-port TRAL contract is not promoted into the active three-port M₁ core.

Removed representations remain recoverable from the baseline above; manifests and source notes preserve exact recovery records. The empty retired directory was removed only after its tracked files were preserved in Git. No uncommitted user content was discarded.

JSON Schema and JSON-LD remain the names of standards; `@json` remains a datatype mapping. None authorizes a JSON-named output file or a printable JSON artefact body.

**Still not executed:** JSON-LD expansion/to-RDF, arbitrary IRI/RDF validation, SHACL focus-node/conformance checks, OWL inference/consistency/profile checks, SPARQL and provenance authentication. Local context lookup and AJSON validation are not substitutes. Qualified semantic processors and numeric/canonicalization round-trip evidence remain required.

The manuscript's author/affiliation and venue-specific disclosures still require the author. No novelty claim, regulatory certification or proof of the bootstrap's correctness was added. Stack roles and proposed extensions are maintained once in [standards-stack.md](standards-stack.md); the manuscript and operational documents link there rather than repeating the roadmap.
