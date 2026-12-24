# Self-definition of 𝕂

**Role:** metalevel specification, separate from the [formal kernel](formal-kernel.md) and [implementation](implementation.md). This document defines what it means to describe the system explicitly; it does not assert self-verification.

<a id="D01"></a>
## D01 · Metalevel separation

| Level | Object | Judgment |
|---|---|---|
| Definition | Grammar, signatures, constructors, rules, invariants, ports | Explicitly specified / unresolved |
| Formal system | Typed declarations, Expr, Form, derivations | Well formed / ill formed; consequence relative to assumptions |
| Representation | Source text and tagged AST records | Parsed / sorted / structurally valid |
| Implementation | Parser, inspector, runtime, evidence checker, registry | Checked behavior under an explicit trusted base |

No level certifies the next by naming it. In particular: `wellSorted(φ) ⇏ proved(φ)`; `parsed(source) ⇏ compilerCorrect`; `unknown(E,φ) ⇏ ¬φ`. Classical many-sorted truth and epistemic verdicts remain distinct. Quantified contract formulas are not unrestricted runtime code.

<a id="D02"></a>
## D02 · Self-definition criterion

For the kernel tuple in [K01](formal-kernel.md#K01), define the descriptive criterion:

```text
SelfDefined(𝕂) ≔
  specified(Σ,Ty,Expr,Form,Decl,J,R,I,Ports)
  ∧ resolvedNames ∧ closedConstructors ∧ scopedVariables
  ∧ acyclicDefinitions ∧ explicitInterpretationBoundaries
```

The criterion requires explicit descriptions, not a proof of their truth. A finite signature may declare uninterpreted sorts/operations; interpretations must satisfy their contracts before use. The kernel therefore remains application-, representation-, and worldview-agnostic within its selected logic and expression discipline. It is not neutral among all logics.

Closure is relative to the declared module, not a closed-world assumption. Hidden evaluators, implicit conversions, undeclared references, and arbitrary runtime fallback are excluded. A supplied contract is a named boundary, not a solved obligation.

<a id="D03"></a>
## D03 · Language definition

[symbolic-language.ebnf](symbolic-language.ebnf) is the complete executable TRAL 1.0 grammar in Lark EBNF. `:` introduces productions; `|` selects alternatives; `*` repeats; `?` has the dialect's optional/inlining role according to position. Quoted terminals and lexical regular expressions are explicit; no grammar imports or embedded semantic callbacks are used. The excerpts below retain the preceding manuscript's syntax descriptions; the complete file is authoritative.

```text
?declaration: sort_decl | function_decl | predicate_decl | axiom_decl | definition_decl
            | interface_decl | profile_decl | template_decl | specialization_decl
            | schema_decl | instance_decl | bridge_decl

?type: "Bool"                          -> bool_type
     | "Nat"                           -> nat_type
     | "Int"                           -> int_type
     | "sort" "(" NAME ")"            -> named_type
     | "var" "(" NAME ")"             -> variable_type
     | "Seq" "⟨" type "⟩"             -> sequence_type

?expression: "lit" "(" type "," value ")"                      -> literal_expression
           | "ref" "(" NAME ")"                               -> reference_expression
           | "call" "(" NAME ("," expression)* ")"            -> call_expression
           | "seq" "(" type ("," expression)* ")"             -> sequence_expression
           | "map" "(" NAME "↦" expression "," expression ")" -> map_expression
           | "fold" "(" NAME "," expression "," expression ")" -> fold_expression
           | "if" "(" expression "," expression "," expression ")" -> conditional_expression
```

```text
?term: "v" "(" NAME ")"                   -> variable_term
     | "f" "(" NAME ("," term)* ")"      -> application_term

?formula: "⊤"                              -> true_formula
        | "⊥"                              -> false_formula
        | "p" "(" NAME ("," term)* ")"   -> atomic_formula
        | "eq" "(" term "," term ")"    -> equality_formula
        | "¬" "(" formula ")"            -> negation_formula
        | "(" formula "∧" formula ")"   -> conjunction_formula
        | "(" formula "∨" formula ")"   -> disjunction_formula
        | "(" formula "⇒" formula ")"   -> implication_formula
        | "∀" NAME ":" NAME "." formula  -> universal_formula
        | "∃" NAME ":" NAME "." formula  -> existential_formula
```

The complete grammar also covers sort/signature declarations, definitions/axioms, interfaces/profiles, all four artifact categories, and bridge declarations. NAME is ASCII; architectural/logical punctuation is Unicode. Versions contain three canonical decimal components. Raw quoted strings have no escapes and exclude quotation, backslash, and controls. Concrete bit payloads are restricted by declaration role and representation checks, not treated as source-code escapes.

Parsing precedes scope/closure/typing. A parsed undeclared primitive or concrete type in an abstract context remains invalid. Function/predicate signatures control sorts/arity; equal terms have equal sorts; binders are scoped/non-shadowing; closed axioms/obligations have no free variables; typed definitions are acyclic.

<a id="D04"></a>
## D04 · Representation and self-description

```text
text ──parse──▶ syntax tree ──scoped lowering──▶ typed AST
AST ──encode──▶ record;  decode(encode(AST)) = AST is a representation obligation
```

The equation states the required preservation property, not an implemented universal round-trip theorem. Kernel records expose signatures, definitions, guard/effect constructors, and bridge obligations as data. New typed ASTs are not opaque formula strings. Older profile commentary remains documentary and is not thereby certified.

The supplied lowering covers expressions/formulas and selected example declaration checks, not complete elaboration or source-to-runtime compilation. [I01–I06](implementation.md#I01) identifies the actual tools, schemas, projections, and limits.

<a id="D05"></a>
## D05 · Non-implications

| Self-definition/closure does not establish | Additional requirement |
|---|---|
| Consistency or completeness | Separate formal argument/model/evidence |
| Correct checker/compiler or self-hosting | Explicit implementation and correctness evidence |
| True primitive contracts or authentic records | Admissible checks, certificates, trust policy, integrity mechanisms |
| Complete reality or closed-world truth | Not a claim of this proposal |
| Correct domain interpretation | B_O transfer evidence |
| Empirical support or an external referent | B_E protocol/data and independent reference evidence |
| Universally correct metaphysics | B_H applicability/consistency/translation argument |

Two realms ≠ two substances; four artifact roles ≠ an exhaustive four-category metaphysics or automatic universal/particular classification. Allocation, contract satisfaction, and logical nonempty domains do not assert actual-world entities.

<a id="D06"></a>
## D06 · Extension discipline

New sorts, constructors, rules, effects, protocols, or translations require explicit successor contracts and rechecking. Existing references retain exact versions. Unsupported features are rejected/reported unknown, not coerced through fallback behavior. Identity specializations remain explicit; general specialization chains and subtyping require extensions. A production elaborator, runtime, proof interface, or registry is an implementation extension, not a new meaning for a passing structural check.
