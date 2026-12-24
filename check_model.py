#!/usr/bin/env python3
"""Check TRAL grammar, closed signatures, typed contracts, and finite dispatch.

This is not a compiler, construction engine, proof checker, or empirical validator.
"""
from pathlib import Path
import copy
import itertools
import json
from lark import Lark, Transformer, Tree, UnexpectedInput
from jsonschema import Draft202012Validator
from check_spec import SpecError, check, load, signature, inhabits

ROOT = Path(__file__).resolve().parent

class Lower(Transformer):
    """Lower computational expressions and contract formulas, not full bundles."""
    def bool_type(self, _): return {'name':'Bool'}
    def nat_type(self, _): return {'name':'Nat'}
    def int_type(self, _): return {'name':'Int'}
    def named_type(self, a): return {'name':str(a[0])}
    def variable_type(self, a): return {'var':str(a[0])}
    def sequence_type(self, a): return {'seq':a[0]}
    def string_value(self, a): return str(a[0])[1:-1]
    def true_value(self, _): return True
    def false_value(self, _): return False
    def bits_value(self, a): return {'bits':str(a[0])[1:-1]}
    def value_list(self, a): return list(a)
    def sequence_value(self, a): return a[0] if a else []
    def literal_expression(self, a): return {'op':'literal','literal':{'type':a[0],'value':a[1]}}
    def reference_expression(self, a): return {'op':'ref','name':str(a[0])}
    def call_expression(self, a): return {'op':'call','name':str(a[0]),'args':list(a[1:])}
    def sequence_expression(self, a): return {'op':'sequence','element_type':a[0],'items':list(a[1:])}
    def map_expression(self, a): return {'op':'map','binder':str(a[0]),'body':a[1],'sequence':a[2]}
    def fold_expression(self, a): return {'op':'fold','primitive':str(a[0]),'initial':a[1],'sequence':a[2]}
    def conditional_expression(self, a): return {'op':'if','condition':a[0],'then':a[1],'else':a[2]}
    def variable_term(self, a): return {'node':'var','name':str(a[0])}
    def application_term(self, a): return {'node':'app','symbol':str(a[0]),'args':list(a[1:])}
    def true_formula(self, _): return {'node':'true'}
    def false_formula(self, _): return {'node':'false'}
    def atomic_formula(self, a): return {'node':'atom','symbol':str(a[0]),'args':list(a[1:])}
    def equality_formula(self, a): return {'node':'eq','left':a[0],'right':a[1]}
    def negation_formula(self, a): return {'node':'not','body':a[0]}
    def conjunction_formula(self, a): return {'node':'and','left':a[0],'right':a[1]}
    def disjunction_formula(self, a): return {'node':'or','left':a[0],'right':a[1]}
    def implication_formula(self, a): return {'node':'implies','left':a[0],'right':a[1]}
    def universal_formula(self, a): return {'node':'forall','variable':{'name':str(a[0]),'sort':str(a[1])},'body':a[2]}
    def existential_formula(self, a): return {'node':'exists','variable':{'name':str(a[0]),'sort':str(a[1])},'body':a[2]}
    def artifact_ref(self, a): return {'id':str(a[0]),'version':str(a[1])}
    def name_list(self, a): return [str(x) for x in a]
    def type_parameters(self, a): return a[0] if a else []
    def type_list(self, a): return list(a)
    def operation_decl(self, a): return {'entry':'operation','name':str(a[0]),'arguments':a[1] if len(a)==3 else [],'result':a[-1]}
    def parameter_decl(self, a): return {'entry':'parameter','mode':str(a[0]),'name':str(a[1]),'type':a[2]}
    def interface_decl(self, a): return {'entry':'interface',**a[0],'type_parameters':a[1],'operations':list(a[2:])}
    def template_decl(self, a): return {'entry':'template',**a[0],'type_parameters':a[1],'requires':a[2],'members':list(a[3:])}
    def bridge_decl(self, a):
        rest=list(a[4:]); heads=[str(x) for x in rest if not isinstance(x,dict)]
        requirements=[x for x in rest if isinstance(x,dict)]
        return {'entry':'bridge','kind':str(a[0]),**a[1],'source_sort':str(a[2]),'target_sort':str(a[3]),'context_sort':heads[0] if len(heads)==2 else None,'relation':heads[-1],'obligations':requirements}
    def derived_decl(self, a): return {'entry':'derived','name':str(a[0]),'type':a[1],'expr':a[2]}
    def constraint_decl(self, a): return {'entry':'predicate','id':str(a[0]),'expr':a[1]}
    def requirement_decl(self, a): return {'entry':'requirement','id':str(a[0]),'formula':a[1]}
    def logical_parameter(self, a): return {'name':str(a[0]),'sort':str(a[1])}
    def logical_parameter_list(self, a): return list(a)
    def definition_decl(self, a): return {'entry':'definition','symbol':str(a[0]),'parameters':a[1] if len(a)==3 else [],'body':a[-1]}
    def sort_list(self, a): return [str(x) for x in a]
    def sort_decl(self, a): return {'entry':'sort','name':str(a[0]),'role':str(a[1])}
    def function_decl(self, a):
        return {'entry':'function','name':str(a[0]),'arguments':a[1] if len(a)==3 else [],'result':str(a[-1])}
    def predicate_decl(self, a): return {'entry':'logical_predicate','name':str(a[0]),'arguments':a[1] if len(a)==2 else []}

def collect(tree, entry):
    found=[]
    def visit(v):
        if isinstance(v, Tree):
            for x in v.children: visit(x)
        elif isinstance(v, dict):
            if v.get('entry')==entry: found.append(v)
            for x in v.values(): visit(x)
        elif isinstance(v,list):
            for x in v: visit(x)
    visit(tree)
    return found

def unique(records, field, label):
    vals=[x[field] for x in records]
    check(len(vals)==len(set(vals)), 'duplicate '+label)
    return {x[field]:x for x in records}

def kernel_type(t, sorts, variables):
    if 'seq' in t: kernel_type(t['seq'],sorts,variables)
    elif 'var' in t: check(t['var'] in variables,'undeclared abstract type variable')
    else: check(t['name'] in set(sorts)|{'Bool','Nat','Int'},'undeclared or concrete abstract carrier')

def kernel_literal(tv, sorts, variables):
    kernel_type(tv['type'],sorts,variables)
    def payload(t,v):
        if 'seq' in t:
            check(isinstance(v,list),'abstract sequence literal payload')
            for a in v: payload(t['seq'],a)
        else:
            check(t.get('name') in {'Bool','Nat','Int'},'opaque abstract carrier has no builtin literal decoder')
            inhabits({'type':t,'value':v})
    payload(tv['type'],tv['value'])

def infer_kernel(e, env, operations, sorts, variables):
    """Signature-parametric type checking, not interpretation or execution."""
    op=e['op']
    if op=='literal': kernel_literal(e['literal'],sorts,variables); return e['literal']['type']
    if op=='ref':
        check(e['name'] in env,'unscoped abstract value'); return env[e['name']]
    if op=='call':
        return signature(e['name'],[infer_kernel(a,env,operations,sorts,variables) for a in e['args']],operations)
    if op=='sequence':
        kernel_type(e['element_type'],sorts,variables)
        check(all(infer_kernel(a,env,operations,sorts,variables)==e['element_type'] for a in e['items']),'abstract sequence element type')
        return {'seq':e['element_type']}
    if op=='map':
        st=infer_kernel(e['sequence'],env,operations,sorts,variables)
        check('seq' in st and e['binder'] not in env,'abstract map carrier or binder')
        result=infer_kernel(e['body'],{**env,e['binder']:st['seq']},operations,sorts,variables)
        return {'seq':result}
    if op=='fold':
        initial=infer_kernel(e['initial'],env,operations,sorts,variables)
        st=infer_kernel(e['sequence'],env,operations,sorts,variables)
        check('seq' in st,'abstract fold sequence')
        check(signature(e['primitive'],[initial,st['seq']],operations)==initial,'abstract fold result type')
        return initial
    if op=='if':
        check(infer_kernel(e['condition'],env,operations,sorts,variables)=={'name':'Bool'},'abstract conditional guard')
        ty=infer_kernel(e['then'],env,operations,sorts,variables)
        check(ty==infer_kernel(e['else'],env,operations,sorts,variables),'abstract conditional branch mismatch')
        return ty
    raise SpecError('unknown abstract expression constructor')

def term_sort(term, env, functions):
    if term['node']=='var':
        check(term['name'] in env, 'free logical variable '+term['name'])
        return env[term['name']]
    check(term['symbol'] in functions, 'undeclared function '+term['symbol'])
    sig=functions[term['symbol']]
    actual=[term_sort(a,env,functions) for a in term['args']]
    check(actual==sig['arguments'], 'function arity or sort mismatch')
    return sig['result']

def formula_check(f, env, sorts, functions, predicates):
    n=f['node']
    if n in ('true','false'): return
    if n=='atom':
        check(f['symbol'] in predicates, 'undeclared predicate '+f['symbol'])
        actual=[term_sort(a,env,functions) for a in f['args']]
        check(actual==predicates[f['symbol']]['arguments'], 'predicate arity or sort mismatch')
    elif n=='eq':
        check(term_sort(f['left'],env,functions)==term_sort(f['right'],env,functions), 'equality sort mismatch')
    elif n=='not': formula_check(f['body'],env,sorts,functions,predicates)
    elif n in ('and','or','implies'):
        formula_check(f['left'],env,sorts,functions,predicates)
        formula_check(f['right'],env,sorts,functions,predicates)
    else:
        variable=f['variable']
        check(variable['sort'] in sorts, 'undeclared quantified sort')
        check(variable['name'] not in env, 'logical binder shadowing')
        formula_check(f['body'],{**env,variable['name']:variable['sort']},sorts,functions,predicates)

def formula_predicates(f):
    n=f['node']
    if n=='atom': return {f['symbol']}
    if n in ('true','false','eq'): return set()
    if n in ('not','forall','exists'): return formula_predicates(f['body'])
    return formula_predicates(f['left']) | formula_predicates(f['right'])

def substitute_term(t, binding):
    if t['node']=='var': return binding.get(t['name'],t)
    return {**t,'args':[substitute_term(a,binding) for a in t['args']]}

def positive_conjuncts(f, definitions, binding=None, stack=frozenset()):
    """Expand only positive conjunctive definitions, preserving argument identity."""
    binding={} if binding is None else binding
    if f['node']=='and':
        return positive_conjuncts(f['left'],definitions,binding,stack) | positive_conjuncts(f['right'],definitions,binding,stack)
    if f['node']!='atom': return set()
    args=[substitute_term(a,binding) for a in f['args']]
    symbol=f['symbol']
    if symbol in definitions:
        check(symbol not in stack, 'recursive logical definition')
        d=definitions[symbol]
        b={p['name']:a for p,a in zip(d['parameters'],args)}
        return positive_conjuncts(d['body'],definitions,b,stack|{symbol})
    return {(symbol,json.dumps(args,sort_keys=True))}

def guard_value(g, values):
    if g['node']=='test': return values[g['test']['field']]==g['test']['equals']
    if g['node']=='not': return not guard_value(g['body'],values)
    if g['node']=='and': return guard_value(g['left'],values) and guard_value(g['right'],values)
    return guard_value(g['left'],values) or guard_value(g['right'],values)

def check_dispatch(machine):
    transitions=machine['transitions']
    unique(transitions,'id','transition id')
    checks=unique(machine['host_checks'],'id','host check')
    assigned=set()
    for phase,guards in machine['stage_guards'].items():
        check(bool(guards), 'empty phase admission rule')
        check(set(guards)<=set(checks), 'unresolved host judgment')
        assigned.update(guards)
    check(assigned==set(checks), 'unassigned host judgment')
    fields=list(machine['input_domains'])
    count=0
    for values in itertools.product(*(machine['input_domains'][k] for k in fields)):
        values=dict(zip(fields,values))
        for state in machine['states']:
            enabled=[t for t in transitions if t['from']==state and guard_value(t['when'],values)]
            if state in machine['terminal']: check(not enabled,'terminal state has outgoing transitions')
            else: check(len(enabled)==1,'machine dispatch is overlapping or incomplete')
            for t in enabled:
                fx=set(t['effects'])
                if t['to']=='published':
                    check(state=='ready' and values['step_result']=='satisfied' and values['admission_result']=='satisfied' and values['plan_complete'] and values['fresh'], 'publication bypasses an admission guard')
                    check(fx=={'publish_candidate'},'publication has an invalid effect set')
                else:
                    check('publish_candidate' not in fx and 'leave_registry_unchanged' in fx,'nonpublication transition changes registry')
                if t['to']=='rejected': check('emit_error' in fx,'rejection has no diagnostic')
            count+=1
    return count

def inspect_model(model, schema):
    errors=list(Draft202012Validator(schema).iter_errors(model))
    if errors: return 'L1', errors[0].message, 0
    try:
        sig=model['signature']; sorts=set(sig['sorts'])
        functions=unique(sig['functions'],'name','function symbol')
        predicates=unique(sig['predicates'],'name','predicate symbol')
        check(not set(functions)&set(predicates),'function/predicate namespace collision')
        for f in functions.values(): check(set(f['arguments']+[f['result']])<=sorts,'undeclared function sort')
        for p in predicates.values(): check(set(p['arguments'])<=sorts,'undeclared predicate sort')
        definitions=unique(model['definitions'],'symbol','definition')
        for symbol,d in definitions.items():
            check(symbol in predicates,'definition has no declared predicate')
            unique(d['parameters'],'name','definition parameter')
            check([v['sort'] for v in d['parameters']]==predicates[symbol]['arguments'],'definition signature mismatch')
            formula_check(d['body'],{p['name']:p['sort'] for p in d['parameters']},sorts,functions,predicates)
        def cycle(symbol, visiting=frozenset()):
            check(symbol not in visiting,'recursive logical definition')
            for n in formula_predicates(definitions[symbol]['body']) & set(definitions): cycle(n,visiting|{symbol})
        for n in definitions: cycle(n)
        all_items=list(model['axioms'])
        bridges=unique(model['bridges'],'kind','bridge kind')
        unique(model['bridges'],'id','bridge id')
        check(set(bridges)=={'computation','ontology','empirical','metaphysical'},'four distinct bridges required')
        for b in bridges.values():
            check(b['source_sort'] in sorts and b['target_sort'] in sorts,'unknown bridge sort')
            expected=[b['source_sort'],b['target_sort']]
            if b['kind']=='empirical':
                check(b['context_sort'] in sorts,'empirical bridge needs a declared context sort'); expected.append(b['context_sort'])
            else: check(b['context_sort'] is None,'unexpected bridge context sort')
            check(b['relation'] in predicates and predicates[b['relation']]['arguments']==expected,'bridge relation signature mismatch')
            check(bool(b['obligations']),'bridge has no obligations')
            all_items.extend(b['obligations'])
        unique(all_items,'id','axiom/obligation id')
        for f in all_items: formula_check(f['formula'],{},sorts,functions,predicates)
        # Require the declared empirical gates positively, on the same arguments.
        check('EmpiricalSupports' in definitions,'missing empirical support definition')
        support=definitions['EmpiricalSupports']
        by_sort={p['sort']:{'node':'var','name':p['name']} for p in support['parameters']}
        check(len(by_sort)==len(support['parameters']),'ambiguous empirical parameter sorts')
        empirical=bridges['empirical']
        check([p['sort'] for p in support['parameters']]==[empirical['source_sort'],empirical['target_sort'],empirical['context_sort']],'empirical support relation has wrong context signature')
        actual=positive_conjuncts(support['body'],definitions)
        for gate in model['empirical_protocol_requirements']+[empirical['relation'],'ModelAdmitted']:
            check(gate in predicates,'undeclared empirical gate')
            check(set(predicates[gate]['arguments'])<=set(by_sort),'empirical gate arguments outside support context')
            expected=(gate,json.dumps([by_sort[s] for s in predicates[gate]['arguments']],sort_keys=True))
            check(expected in actual,'missing, negated, or mismatched empirical prerequisite '+gate)
        cases=check_dispatch(model['computation'])
        return 'ok','Closed signatures, typed contract ASTs, and finite dispatch checks only.',cases
    except SpecError as exc:
        return 'L2',str(exc),0

def run_checks():
    schema=load(ROOT/'closed-model.schema.json'); Draft202012Validator.check_schema(schema)
    model=load(ROOT/'closed-model.json')
    check(model==load(ROOT/'closed-model.yaml'),'closed-model YAML/JSON differ')
    layer,detail,dispatch=inspect_model(model,schema); check(layer=='ok',detail)
    grammar=(ROOT/'symbolic-language.ebnf').read_text(encoding='utf-8')
    parser=Lark(grammar,parser='lalr',start=['start','expression','formula'],maybe_placeholders=False)
    source=(ROOT/'vector.symbolic.tral').read_text(encoding='utf-8')
    tree=Lower().transform(parser.parse(source,start='start'))
    fixture=load(ROOT/'vector.bundle.json'); template=next(a for a in fixture['artifacts'] if a['kind']=='Ω‡')
    derived=[{k:v for k,v in d.items() if k!='entry'} for d in collect(tree,'derived')]
    predicates=[{k:v for k,v in d.items() if k!='entry'} for d in collect(tree,'predicate')]
    check(derived==template['derived'],'source-derived ASTs differ from the candidate bundle')
    check(predicates==template['predicates'],'source-predicate ASTs differ from the candidate bundle')
    required={o['id']:o['formula'] for b in model['bridges'] for o in b['obligations']}
    lowered={o['id']:o['formula'] for o in collect(tree,'requirement')}
    check(required==lowered,'symbolic bridge obligations differ from model ASTs')
    source_bridges={b['kind']:b for b in collect(tree,'bridge')}
    for b in model['bridges']:
        source_bridge=source_bridges[b['kind']]
        for k in ['id','source_sort','target_sort','context_sort','relation']:
            check(source_bridge[k]==b[k],'symbolic bridge header mismatch: '+k)
    definitions=[{k:v for k,v in d.items() if k!='entry'} for d in collect(tree,'definition')]
    check(definitions==model['definitions'],'symbolic definitions differ from model ASTs')
    logical_preds=[{k:v for k,v in p.items() if k!='entry'} for p in collect(tree,'logical_predicate')]
    functions=[{k:v for k,v in p.items() if k!='entry'} for p in collect(tree,'function')]
    sorts=[s['name'] for s in collect(tree,'sort') if s['role']=='abstract']
    check(logical_preds==model['signature']['predicates'] and functions==model['signature']['functions'] and sorts==model['signature']['sorts'],'symbolic and JSON signatures differ')
    interface=next(a for a in fixture['artifacts'] if a['kind']=='interface')
    source_interface=collect(tree,'interface')[0]
    source_template=collect(tree,'template')[0]
    for k in ['id','version','type_parameters']:
        check(source_interface[k]==interface[k] and source_template[k]==template[k],'symbolic abstract declaration header mismatch')
    source_ops=[{k:v for k,v in o.items() if k!='entry'} for o in collect(source_interface,'operation')]
    source_parameters=[{k:v for k,v in p.items() if k!='entry'} for p in collect(source_template,'parameter')]
    check(source_ops==interface['operations'] and source_parameters==template['parameters'] and [source_template['requires']]==template['requires'],'source interface/parameter declarations differ from fixture')
    operations={o['name']:o for o in source_ops}
    env={d['name']:d['type'] for d in template['parameters']+template['derived']}
    for ty in env.values(): kernel_type(ty,sorts,template['type_parameters'])
    for o in operations.values():
        for ty in o['arguments']+[o['result']]: kernel_type(ty,sorts,template['type_parameters'])
    for d in derived:
        check(infer_kernel(d['expr'],env,operations,sorts,template['type_parameters'])==d['type'],'abstract vector result type')
    for c in predicates:
        check(infer_kernel(c['expr'],env,operations,sorts,template['type_parameters'])=={'name':'Bool'},'abstract vector predicate type')
    tests=[]
    def case(name,expected,change):
        changed=copy.deepcopy(model);change(changed)
        actual,message,_=inspect_model(changed,schema)
        check(actual==expected,f'{name}: expected {expected}, got {actual}: {message}')
        tests.append(name)
    def first_formula(m):return m['bridges'][0]['obligations'][0]
    case('unknown field','L1',lambda m:m.update(unregistered=True))
    case('unknown formula node','L1',lambda m:first_formula(m).update(formula={'node':'eval_python'}))
    case('duplicate symbol','L2',lambda m:m['signature']['predicates'].append(copy.deepcopy(m['signature']['predicates'][0])))
    case('undeclared predicate sort','L2',lambda m:m['signature']['predicates'][0].update(arguments=['UnregisteredSort']))
    case('free variable','L2',lambda m:first_formula(m).update(formula={'node':'atom','symbol':'ModelAdmitted','args':[{'node':'var','name':'free'}]}))
    case('predicate arity','L2',lambda m:first_formula(m).update(formula={'node':'atom','symbol':'ModelAdmitted','args':[]}))
    case('undeclared predicate','L2',lambda m:first_formula(m).update(formula={'node':'atom','symbol':'Undeclared','args':[]}))
    case('wrong equality sorts','L2',lambda m:first_formula(m).update(formula={'node':'forall','variable':{'name':'a','sort':'ModelState'},'body':{'node':'forall','variable':{'name':'c','sort':'RuntimeState'},'body':{'node':'eq','left':{'node':'var','name':'a'},'right':{'node':'var','name':'c'}}}}))
    case('recursive definition','L2',lambda m:m['definitions'][0].update(body={'node':'atom','symbol':'EmpiricalReady','args':[{'node':'var','name':n} for n in ['a','o','k']]}))
    case('bridge kind duplication','L2',lambda m:m['bridges'][1].update(kind='computation'))
    case('missing empirical context','L2',lambda m:m['bridges'][2].update(context_sort=None))
    case('bridge relation signature','L2',lambda m:m['bridges'][2].update(relation='MapsO'))
    case('empirical gate omitted','L2',lambda m:m['definitions'][0]['body'].update(right={'node':'true'}))
    case('mandatory empirical gate catalog weakened','L1',lambda m:m.update(empirical_protocol_requirements=[]))
    case('model admission omitted from empirical support','L2',lambda m:m['definitions'][1]['body']['left']['left'].update(right={'node':'true'}))
    case('false bridge certification','L1',lambda m:m['bridges'][0].update(claim_status='certified'))
    case('undeclared host check','L2',lambda m:m['computation']['stage_guards']['binding'].append('invoke_hidden_solver'))
    case('unknown machine field','L1',lambda m:m['computation']['transitions'][0].update(when={'node':'test','test':{'field':'world_is_true','equals':True}}))
    case('unknown machine effect','L1',lambda m:m['computation']['transitions'][0].update(effects=['silently_publish']))
    case('dispatch overlap','L2',lambda m:m['computation']['transitions'].append({**copy.deepcopy(m['computation']['transitions'][0]),'id':'duplicate_guard'}))
    case('dispatch gap','L2',lambda m:m['computation']['transitions'].pop(0))
    case('publication guard bypass','L2',lambda m:m['computation']['transitions'][2].update(to='published',effects=['publish_candidate']))
    case('failed step accepted at publication','L2',lambda m:m['computation']['transitions'][3]['when'].update(right={'node':'test','test':{'field':'plan_complete','equals':True}}))
    case('registry modified on failure','L2',lambda m:m['computation']['transitions'][0].update(effects=['publish_candidate','emit_error']))
    case('terminal outgoing transition','L2',lambda m:m['computation']['transitions'].append({**copy.deepcopy(m['computation']['transitions'][0]),'id':'terminal_escape','from':'published'}))
    for bad,start in [('Ω‡ Broken@01.0.0⟨⟩ requires I@1.0.0 {}','start'),('call(add, ref(x)','expression'),('exec("code")','expression'),('lit(Nat, "bad\\escape")','expression'),('bridge scientific B@1.0.0 : A → B { relation R; }','start'),('(⊤ ⇒ )','formula')]:
        try: parser.parse(bad,start=start)
        except UnexpectedInput: tests.append('syntax rejection')
        else: raise SpecError('invalid symbolic input was accepted: '+bad)
    # Extra positive AST cases exercise constructors not used in vector constraints.
    for source_,expected in [('if(lit(Bool, true), lit(Nat, "1"), lit(Nat, "0"))','if'),('seq(Nat, lit(Nat, "1"))','sequence')]:
        ast=Lower().transform(parser.parse(source_,start='expression'))
        check(ast['op']==expected,'expression lowering error');tests.append('extra expression constructor')
    formula=Lower().transform(parser.parse('∀o:Observation. eq(f(contextOf, v(o)), f(contextOf, v(o)))',start='formula'))
    sig=model['signature']
    formula_check(formula,{},set(sig['sorts']),{x['name']:x for x in sig['functions']},{x['name']:x for x in sig['predicates']})
    tests.append('typed function term')
    opaque={'name':'SampleKind'}
    op={'echo':{'name':'echo','arguments':[opaque],'result':opaque}}
    expr=Lower().transform(parser.parse('call(echo, ref(x))',start='expression'))
    check(infer_kernel(expr,{'x':opaque},op,{'SampleKind'},[])==opaque,'signature-parametric carrier failed')
    tests.append('domain-agnostic opaque carrier')
    for ty,declared in [({'name':'HiddenSort'},set()),({'name':'Float64'},set())]:
        try: kernel_type(ty,declared,[])
        except SpecError: tests.append('undeclared/concrete carrier rejection')
        else: raise SpecError('abstract kernel accepted an undeclared carrier')
    print(f'TRAL EBNF parses; source signatures, vector expression ASTs, and {len(required)} bridge obligation ASTs agree.')
    print(f'{dispatch} finite machine state/input combinations checked; {len(tests)} additional mutation/parser/AST tests passed.')
    print('No runtime compilation, theorem discharge, measured observations, or actual-world claims are certified.')
    return len(tests),dispatch

if __name__=='__main__':
    run_checks()
