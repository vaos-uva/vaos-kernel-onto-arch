# Isolated filesystem contexts

## Contract and ownership

The authoritative filesystem declaration is [project-root-registry.yaml](../project-root-registry.yaml), version **2.0.0**. Its contracts are in [filesystem-contexts.schema.yaml](filesystem-contexts.schema.yaml), using JSON Schema Draft 2020-12 serialized as YAML. No network access is required for validation.

| Context | Responsibility |
|---|---|
| `root` | Immediate root files, registry and manuscript |
| `specification` | Existing M₂/M₁ artefacts, scientific documentation and local validators |
| `operations` | Reusable procedures, filesystem contracts, validator and tests |
| `execution` | Individual invocations, logs and intermediate files |
| `results` | Output records, acceptance decisions and their artefacts |
| `repository` | Opaque `.git/` implementation state; never imported or exported |

Every immediate root directory has exactly one context. Nested directories remain owned by their enclosing context; they do not silently introduce another modelling context. Root vocabulary is not inherited by child contexts. The root registry inventories immediate root entries, not every private file of every context; the specification retains its own complete inventory.

Exports name existing regular files using context-relative canonical POSIX paths. Cross-context references name a context and one of its exports; the source context must explicitly import that export. No wildcard, transitive or implicit imports exist. Reciprocal references are allowed because these are namespace references, not execution dependencies. `resolve_reference()` implements this rule for callers using an already validated registry and tree. Simple inline Markdown file links are checked against the same ownership and import rules. Arbitrary Python dependencies, reference-style Markdown links and other embedded languages are **not** scanned.

## Validate

Dependencies: Python 3.10+, PyYAML, and `jsonschema` with RFC 3339 date-time format support. The checker fails closed if that format support is unavailable; it does not silently omit timestamp validation.

From the project root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 operations/check_root_registry.py --self-test
```

The default root is anchored to the checker location, not the shell working directory. An explicit `--root PATH` supports testing another tree. The registry and schema are data; their commands are never executed by loading or validating them. Run the existing scientific checks separately from `formal-specification/`.

The checker is read-only. Tests construct and remove fixtures in the system temporary directory; no fixture, test log, fabricated run record or accepted result is left in the project. The checker and its adjacent schema are the trusted implementation, not self-authenticating artefacts.

## Filesystem checks

- Closed immediate root inventory; unique directory ownership and export targets.
- Closed, typed registry/record schemas; unsupported policy changes fail rather than silently weakening checks.
- Explicit import/export resolution and existing exported files.
- Canonical local paths; no absolute/drive paths, parent escape, control characters or ambiguous components.
- NFC filenames and rejection of case-insensitive sibling name collisions.
- No symlinks, hard-linked regular files, FIFOs, sockets or device files in delivered content. `.git/` itself must be a real directory; its contents are not traversed. Git worktree pointer files are intentionally not supported by this profile.
- No case-insensitive `.json` filename components, including hidden or compound suffixes, in files **or directories** outside `.git/`.
- An iterative tree walk, capped at 50,000 entries and 64 directory levels; repository internals are excluded.
- Safe YAML with string mapping keys, duplicate-key rejection, no aliases/anchors/explicit tags, no timestamp coercion, finite numeric values, and limits of 1 MiB, 100,000 tokens and 64 collection levels per registry/record/schema document. This loader is separate from the scientific YAML→AJSON codec; it does not change that codec.

## Execution and result contracts

The schema also defines `$defs/execution_record` and `$defs/result_record` (record version 1.0.0). They are checked whenever records are present, not asserted to exist by the registry.

An execution record belongs under `execution/`, ends in `.execution.yaml`, and declares a unique ID, operation reference, input references, environment, state, start/finish timestamps, exit code and context-relative artefact paths. Its operation must be one of the explicitly defined validation commands and imported by the execution context. Inputs must also resolve through explicit imports. Planned/running/terminal state fields must agree; success means exit code zero; finish cannot precede start. Cancellation may occur before starting.

A result record belongs under `results/`, ends in `.result.yaml`, and declares a unique ID, exported source-execution reference, output artefacts, state and acceptance record. To reference a run, explicitly export its record from `execution` and import that export in `results`. Candidate decisions are pending. Accepted/rejected decisions require a criterion, actor and timestamp. Acceptance requires a succeeded source execution and a decision timestamp no earlier than completion. The decision is recorded, **not authenticated**, and does not prove scientific validity, reproducibility or byte-for-byte derivation of an output.

Within each lifecycle context, every regular file must be a record, a uniquely claimed record artefact, or an empty `.gitkeep`. Artefact paths cannot escape their context or designate another record. This prevents undocumented run files or candidate outputs from silently becoming accepted results. There is no execution runner or automatic promotion operation in this change.

## Limits and maintenance

These are static namespace and filesystem checks, **not an operating-system security boundary**. Validate a quiescent tree: concurrent writers can invalidate observations after they are checked. The implementation does not claim race-safe file access, process containment, mount isolation, data authenticity or semantic inference.

To add an ordinary context, create its root directory, register its root item and context with kind `support`, and define its imports/exports. The built-in root/specification/operations/execution/results/repository kinds have unique reserved owners; aliasing a lifecycle kind is rejected. Adding a different specialised kind requires a deliberate schema/implementation revision. To change a supported policy, update the schema, implementation, tests and documentation together. Version 2.0.0 replaces prose-only rules with fixed machine-checked policy values and adds typed lifecycle contracts. The prior 1.0.0 form remains in Git history.
