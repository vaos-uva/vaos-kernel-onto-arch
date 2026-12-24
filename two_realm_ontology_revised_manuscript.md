# Two-layer Ontology Architecture for Staged Specification

**Goal:** self-defined, self-validated M₂; agnostic, closed, witnessed-consistent declarative M₁ satisfying M₂.  
**Stack 2.0.0:** Unicode UTF-8 / ASCII-safe notation · POSIX ERE lexical profile · RFC 5234 ABNF · YAML → AJSON · JSON Schema · JSON-LD / SHACL / RDF–OWL / PROV-O.  
**Status:** executable structural core; semantic graph processing declared, not executed. Authors/affiliations to be supplied.

## Abstract

M₂ is a meta-model declaring a symbolic grammar, closed concept-description vocabulary and validation policy. M₁ is a declarative artefact conforming to M₂. YAML is the representation and Abstract JSON (AJSON) is the load target; no printable JSON body is used. Unicode notation has an ASCII-safe sublanguage. RFC 5234 ABNF defines symbolic scalars, while a selected POSIX ERE profile handles identifiers. JSON Schema Draft 2020-12 supplies structural constraints. JSON-LD contexts, SHACL shapes and an RDF/OWL vocabulary specify a separate semantic mapping/constraint layer, with PROV-O terms for provenance. The same core predicate checks M₂ against itself and M₁ against M₂. Local closure, guarded references and concrete witnesses give executable acceptance conditions. Three optional interpretation ports connect M₁ to ontology, computation and metaphysics. Self-validation does not prove validator correctness; witnessed consistency does not establish external semantic truth.

## 1 · Two levels; one conformance relation

```text
M₂ : self-defined meta-model
M₁ : declarative artefact

SelfDefined(M₂) ∧ VΓ₀(M₂,M₂) = pass
VΓ₀(M₁,M₂) = pass ⇔ M₁ ⊨ M₂

define M₂ → validate M₂ → declare M₁ → validate M₁ → interpret M₁
```

These are modelling levels, not the earlier abstract/concrete realms or four-category runtime. A witness is validation data. Standards processors belong to the explicit bootstrap Γ₀, not another modelling level. No runtime materialization engine is required.

## 2 · Representation, grammar and validation

[m2.meta.yaml](formal-specification/m2.meta.yaml) is the executable meta-artefact. Its block YAML loads to finite AJSON maps/arrays/scalars with unique string keys, Unicode-scalar strings and exact finite decimal numbers. The restricted profile excludes aliases, explicit tags and nonempty flow collections; it is not unrestricted YAML.

[m2-language.abnf](formal-specification/m2-language.abnf) mirrors the embedded RFC 5234 grammar for the YAML `x-notation` scalar. The grammar does not redefine YAML or enclose a printable body. Examples are `M₂ M2 ≔ self` and `M₁ Pair ⊨ M2`; safe aliases are `M2 M2 := self` and `M1 Pair |= M2`. Alias normalization affects only this typed field. ASCII-escaped YAML can also preserve the original AJSON tree exactly.

Self-defined means M₂ declares its grammar, supported constructors, rules and stack. Self-validated means the checker evaluates VΓ₀(M₂,M₂), rather than trusting a validity label. The schema/closure/witness rules are applied equally to M₁. Agnosticism excludes a built-in application ontology, runtime realization or metaphysical commitment. Closure admits declared fields/references and explicit external ports.

POSIX ERE, JSON Schema's ECMA-262 `pattern` semantics and SHACL's SPARQL regex semantics are distinct. The bootstrap supports only its stated lexical and schema-pattern profiles. [standards-stack.md](formal-specification/standards-stack.md) pins primary standards and implementation limits.

## 3 · Semantic layer and three M₁ ports

JSON Schema is the structural foundation over loaded AJSON. JSON-LD supplies an explicit metadata projection; its `@json` payload retains the complete original object at the pre-RDF stage. The YAML-serialized SHACL shapes target projected M₂/M₁ and bridge metadata. The RDF/OWL resource defines the vocabulary; PROV-O terms permit lineage descriptions without authenticating them. This metadata representation does not add a domain-interpretation bridge from M₂.

| Port | Direction | Declared meaning |
|---|---|---|
| B_O | M₁ → ontology | Denotation/interpretation |
| B_C | M₁ → computation | Computational realization |
| B_H | M₁ → metaphysics | Metaphysical interpretation |

Each record names a local source, external target and relation, with status `declared`. A checked declaration does not prove meaning or preservation at the target. SHACL constraints are not OWL inference; neither establishes the core's witnessed non-emptiness automatically. No fourth port is required.

## 4 · Reproduction and evidence

Run the following from formal-specification/:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 check_m2.py
PYTHONDONTWRITEBYTECODE=1 python3 check_semantic_profile.py
PYTHONDONTWRITEBYTECODE=1 python3 check_documents.py
```

The supplied M₂ and M₁ pass self/conformance and root/named-concept witness checks. Derived ASCII notation, exact-decimal round-trips—including integral and exponent forms—and guarded recursive concepts pass. The additional semantic-envelope schema and its small witness satisfy M₂. Its constraints correlate modelling layer with class; a separate predicate checks exact source/payload preservation. Current regression counts and reproduced review findings are recorded in [review-and-fixes.md](formal-specification/review-and-fixes.md), rather than repeated across the documents.

JSON-LD expansion/to-RDF, graph well-formedness, SHACL execution, OWL reasoning, SPARQL and provenance verification have **not** run. No RDF/SHACL engine is installed here. The current semantic evidence is structural, not an inference or interoperability result. Exact-number preservation must also be tested through any future semantic processor.

The [formal kernel](formal-specification/formal-kernel.md), [self-definition](formal-specification/self-definition.md) and [implementation](formal-specification/implementation.md) specify Γ₀ and the acceptance fragment. Consistency means a checked inhabitant for the root and each named concept, not arbitrary logical or metaphysical consistency.

## 5 · Evolution and proposed extensions

The core remains version 2.0.0, which broke the old printable-body envelope and grammar profile. The `.json` filename component is now prohibited across the delivered tree, including supplements. Two older schemas were converted to YAML; redundant mirrors, generated snapshots and retired surface copies were removed from the working tree with exact recovery in Git. One shared context definition replaces copied contexts. The separately versioned semantic envelope is 3.0.0; no compatibility with its former inline-context representation is asserted. [content-map.yaml](formal-specification/content-map.yaml) audits history and the declared migrations.

The extension families, modular entry-point strategy and governance recommendations are defined once in [standards-stack.md](formal-specification/standards-stack.md). They remain proposals; neither code-generation services nor industry/regulatory compliance is established by the present results.

## References

[1] Gruber, T. R. (1993). A translation approach to portable ontology specifications. *Knowledge Acquisition, 5*(2), 199–220. https://doi.org/10.1006/knac.1993.1008

[2] Atkinson, C., & Kühne, T. (2001). The essence of multilevel metamodeling. In M. Gogolla & C. Kobryn (Eds.), *«UML» 2001—The Unified Modeling Language: Modeling Languages, Concepts, and Tools* (Lecture Notes in Computer Science, Vol. 2185, pp. 19–33). Springer. https://doi.org/10.1007/3-540-45441-1_3

[3] Jones, N. D., Gomard, C. K., & Sestoft, P. (1993). *Partial evaluation and automatic program generation*. Prentice Hall International. ISBN 0-13-020249-5. Author-maintained description: https://raspi.itu.dk/people/sestoft/pebook/

[4] Meyer, B. (1992). Applying “design by contract.” *Computer, 25*(10), 40–51. https://doi.org/10.1109/2.161279

[5] Moreau, L., & Missier, P. (Eds.). (2013). *PROV-DM: The PROV Data Model*. W3C Recommendation, 30 April 2013. https://www.w3.org/TR/2013/REC-prov-dm-20130430/

[6] Plotkin, G. D. (2004). A structural approach to operational semantics. *The Journal of Logic and Algebraic Programming, 60–61*, 17–139. https://doi.org/10.1016/j.jlap.2004.05.001

[7] Guarino, N. (1995). Formal ontology, conceptual analysis and knowledge representation. *International Journal of Human-Computer Studies, 43*(5–6), 625–640. https://doi.org/10.1006/ijhc.1995.1066

## Authorship and retained context

The stated M₂/M₁ goal governs this revision. References are retained unchanged: [1,2,7] provide the earlier ontology/modelling context; [3–6] also concern the retained staging, contracts, provenance, and operational extensions. They are not evidence that this checker is correct. The present results concern supplied files only. Author metadata and venue-specific disclosures remain to be completed.
