#!/usr/bin/env python3
"""Limited specification/fixture inspector, not an artifact construction engine."""
from pathlib import Path
import copy
import json
import math
import re
import sys
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent

class SpecError(ValueError):
    pass

class StrictLoader(yaml.SafeLoader):
    pass

# Restrict implicit scalar recognition to JSON-compatible spellings (YAML 1.2 subset).
StrictLoader.yaml_implicit_resolvers = {}
for tag, pattern, starts in [
    ('bool', r'^(?:true|false)$', list('tf')),
    ('null', r'^null$', ['n']),
    ('int', r'^-?(?:0|[1-9][0-9]*)$', list('-0123456789')),
    ('float', r'^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+(?:[eE][+-]?[0-9]+)?|[eE][+-]?[0-9]+)$', list('-0123456789')),
]:
    StrictLoader.add_implicit_resolver('tag:yaml.org,2002:' + tag, re.compile(pattern), starts)

def unique_mapping(loader, node, deep=False):
    out = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str) or key == '<<' or key in out:
            raise SpecError('Duplicate, non-string, or merge mapping key')
        out[key] = loader.construct_object(value_node, deep=deep)
    return out

StrictLoader.add_constructor('tag:yaml.org,2002:map', unique_mapping)

def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise SpecError('Duplicate JSON key: ' + k)
        out[k] = v
    return out

def json_data(value):
    if isinstance(value, dict):
        if any(not isinstance(k, str) for k in value):
            raise SpecError('Non-string object key')
        for v in value.values(): json_data(v)
    elif isinstance(value, list):
        for v in value: json_data(v)
    elif isinstance(value, float):
        if not math.isfinite(value): raise SpecError('Non-finite native number')
    elif value is not None and type(value) not in (str, bool, int):
        raise SpecError('Non-JSON scalar')
    return value

def parse_text(text, kind):
    if kind == 'json':
        def bad_constant(token): raise SpecError('Non-JSON numeric token ' + token)
        value = json.loads(text, object_pairs_hook=unique_pairs, parse_constant=bad_constant)
    else:
        for token in yaml.scan(text):
            if isinstance(token, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken, yaml.tokens.TagToken)):
                raise SpecError('YAML aliases, anchors, and explicit tags are unsupported')
        value = yaml.load(text, Loader=StrictLoader)
    return json_data(value)

def load(path):
    return parse_text(path.read_text(encoding='utf-8'), 'json' if path.suffix == '.json' else 'yaml')

def check(condition, message):
    if not condition: raise SpecError(message)

def key(r): return (r['id'], r['version'])
def ntype(n): return {'name': n}
def seq(t): return {'seq': t}

def subst(t, bindings):
    if 'var' in t: return bindings.get(t['var'], t)
    if 'seq' in t: return seq(subst(t['seq'], bindings))
    return t

def valid_type(t, variables=(), concrete=False):
    if 'var' in t:
        check(t['var'] in variables, 'S02/S07 undeclared or unresolved type variable')
    elif 'seq' in t:
        valid_type(t['seq'], variables, concrete)
    else:
        allowed = {'Bool','Nat','Int'} | ({'Float64'} if concrete else set())
        check(t['name'] in allowed, 'S02/S26 unsupported or concrete type in abstract context')

def inhabits(tv, variables=(), concrete=False):
    t, v = tv['type'], tv['value']
    valid_type(t, variables, concrete)
    if 'seq' in t:
        check(isinstance(v, list), 'S06/S16 sequence payload must be an array')
        for z in v: inhabits({'type':t['seq'],'value':z}, variables, concrete)
    elif 'var' in t:
        raise SpecError('S26 cannot inspect an inhabited unresolved carrier')
    elif t['name'] == 'Bool': check(type(v) is bool, 'S06/S16 invalid Bool')
    elif t['name'] == 'Nat': check(isinstance(v,str) and re.fullmatch(r'0|[1-9][0-9]*',v), 'S06/S16 invalid canonical Nat')
    elif t['name'] == 'Int': check(isinstance(v,str) and re.fullmatch(r'0|-?[1-9][0-9]*',v), 'S06/S16 invalid canonical Int')
    elif t['name'] == 'Float64':
        check(isinstance(v,dict) and set(v)=={'bits'} and re.fullmatch('[0-9a-f]{16}',v['bits']), 'S06/S16 invalid binary64 payload')
        b = int(v['bits'],16)
        isnan = ((b >> 52) & 2047) == 2047 and b & ((1 << 52)-1) != 0
        check(not isnan or v['bits']=='7ff8000000000000', 'S06 noncanonical NaN')

def names_unique(items, field, label):
    ns = [v[field] for v in items]
    check(len(ns)==len(set(ns)), 'S03 duplicate ' + label)
    return ns

def free(e, bound=frozenset()):
    op=e['op']
    if op=='literal': return set()
    if op=='ref': return set() if e['name'] in bound else {e['name']}
    if op=='call': return set().union(*(free(a,bound) for a in e['args']))
    if op=='sequence': return set().union(*(free(a,bound) for a in e['items']))
    if op=='map': return free(e['sequence'],bound) | free(e['body'],bound | {e['binder']})
    if op=='fold': return free(e['initial'],bound) | free(e['sequence'],bound)
    if op=='if': return free(e['condition'],bound) | free(e['then'],bound) | free(e['else'],bound)
    raise SpecError('S26 unsupported AST operation')

def equality_type(t):
    return equality_type(t['seq']) if 'seq' in t else t.get('name') in {'Bool','Nat','Int'}

def signature(name, args, operations):
    if name=='size':
        check(len(args)==1 and 'seq' in args[0], 'S07 size signature'); return ntype('Nat')
    if name=='all':
        check(args==[seq(ntype('Bool'))], 'S07 all signature'); return ntype('Bool')
    if name=='gt':
        check(len(args)==2 and args[0]==args[1] and args[0].get('name') in {'Nat','Int'}, 'S07 gt signature'); return ntype('Bool')
    if name=='eq':
        check(len(args)==2 and args[0]==args[1] and equality_type(args[0]), 'S07 eq signature'); return ntype('Bool')
    check(name in operations, 'S07 unknown primitive ' + name)
    sig=operations[name]
    check(args==sig['arguments'], 'S07 primitive argument types for ' + name)
    return sig['result']

def infer(e, env, operations, variables):
    op=e['op']
    if op=='literal': inhabits(e['literal'],variables); return e['literal']['type']
    if op=='ref':
        check(e['name'] in env, 'S07 unscoped value ' + e['name']); return env[e['name']]
    if op=='call': return signature(e['name'],[infer(a,env,operations,variables) for a in e['args']],operations)
    if op=='sequence':
        valid_type(e['element_type'],variables)
        check(all(infer(a,env,operations,variables)==e['element_type'] for a in e['items']), 'S07 sequence element type')
        return seq(e['element_type'])
    if op=='map':
        st=infer(e['sequence'],env,operations,variables)
        check('seq' in st and e['binder'] not in env, 'S07 map carrier or binder shadowing')
        return seq(infer(e['body'],{**env,e['binder']:st['seq']},operations,variables))
    if op=='fold':
        it=infer(e['initial'],env,operations,variables); st=infer(e['sequence'],env,operations,variables)
        check('seq' in st, 'S07 fold sequence')
        check(signature(e['primitive'],[it,st['seq']],operations)==it, 'S07 fold result type')
        return it
    if op=='if':
        check(infer(e['condition'],env,operations,variables)==ntype('Bool'), 'S07 non-Boolean condition')
        a=infer(e['then'],env,operations,variables)
        check(a==infer(e['else'],env,operations,variables), 'S07 branch mismatch'); return a
    raise SpecError('S26 unsupported expression')

def inspect(bundle, schema):
    errors=list(Draft202012Validator(schema).iter_errors(bundle))
    if errors: return 'L1', str(errors[0].message)
    try:
        records=bundle['artifacts']; registry={key(a):a for a in records}
        check(len(records)==len(registry), 'S01 duplicate artifact identity/version')
        def resolve(r, kind=None):
            check(key(r) in registry, 'S01 unresolved exact reference ' + str(r))
            a=registry[key(r)]
            check(kind is None or a['kind']==kind, 'S01 wrong referenced kind')
            return a
        # All syntactic exact references are local, including trust-policy entries.
        def walk(v):
            if isinstance(v,dict):
                if set(v)=={'id','version'}: resolve(v)
                else:
                    for z in v.values(): walk(z)
            elif isinstance(v,list):
                for z in v: walk(z)
        walk(bundle)
        allow={key(r) for r in bundle['trust_policy']['allowed_trusted_evidence']}
        for r in bundle['trust_policy']['allowed_trusted_evidence']:
            check(resolve(r,'evidence')['method']=='trusted_contract', 'S18 allowlist must name a trusted contract')
        def evidence_refs(refs):
            for r in refs:
                e=resolve(r,'evidence')
                if e['method']=='trusted_contract': check(key(e) in allow,'S18 trusted contract not allowlisted')
        def ctx(m):
            tv=m['type_parameters']; params=m['parameters']; dv=m['derived']
            pn=names_unique(params,'name','parameter'); dn=names_unique(dv,'name','derived'); names_unique(m['predicates'],'id','predicate')
            check(not set(pn)&set(dn),'S03 parameter and derived namespaces overlap')
            check(len(m['requires'])==1,'S26 exchange profile supports exactly one required interface')
            interface=resolve(m['requires'][0],'interface')
            check(set(interface['type_parameters'])<=set(tv),'S13 unresolved interface variables')
            names_unique(interface['operations'],'name','interface operation')
            operations={v['name']:v for v in interface['operations']}
            check(not set(operations)&{'size','all','gt','eq'},'S13 interface shadows builtin')
            for signature_ in operations.values():
                for ty in signature_['arguments']+[signature_['result']]: valid_type(ty,tv)
            env={d['name']:d['type'] for d in params+dv}
            for ty in env.values(): valid_type(ty,tv)
            for d in dv: check(infer(d['expr'],env,operations,tv)==d['type'],'S07 derived result type')
            for c in m['predicates']: check(infer(c['expr'],env,operations,tv)==ntype('Bool'),'S07 predicate not Bool')
            deriv={d['name']:d for d in dv}
            def expand(ns, visiting=frozenset()):
                result=set()
                for n in ns:
                    check(n not in visiting,'S07 cyclic derived definition')
                    if n in deriv: result |= expand(free(deriv[n]['expr']),visiting|{n})
                    else: result.add(n)
                return result
            for n in deriv: expand({n})
            return env, operations, expand
        for a in records:
            k=a['kind']
            if k=='Ω‡': ctx(a)
            elif k=='Ω†':
                m=resolve(a['template'],'Ω‡'); ctx(m)
                check(set(a['type_substitutions'])<=set(m['type_parameters']),'S04 undeclared type substitution')
                for t in a['type_substitutions'].values(): valid_type(t)
                ps={d['name']:d for d in m['parameters']}
                check(set(a['value_substitutions'])<=set(ps),'S04 undeclared value substitution')
                for n,v in a['value_substitutions'].items():
                    inhabits(v,m['type_parameters']); check(v['type']==subst(ps[n]['type'],a['type_substitutions']),'S06 substitution value type')
                check(set(a['remaining_types'])==set(m['type_parameters'])-set(a['type_substitutions']),'S04 wrong remaining types')
                check(set(a['remaining_values'])==set(ps)-set(a['value_substitutions']),'S04 wrong remaining values')
            elif k=='operation_profile':
                i=resolve(a['interface'],'interface')
                check(set(a['type_bindings'])==set(i['type_parameters']),'S13 profile type bindings')
                for t in a['type_bindings'].values(): valid_type(t,concrete=True)
                check(set(a['implementations'])=={v['name'] for v in i['operations']},'S13 missing or extra implementation')
                evidence_refs(a['evidence'])
            elif k=='β‡':
                p=resolve(a['specialization'],'Ω†'); m=resolve(a['template'],'Ω‡')
                check(p['template']==a['template'],'S01 wrong template root')
                env,operations,expand=ctx(m)
                check(set(a['type_bindings'])==set(p['remaining_types']),'S08 incomplete or extra type bindings')
                bindings={**p['type_substitutions'],**a['type_bindings']}
                for t in bindings.values(): valid_type(t,concrete=True)
                ps={d['name']:d for d in m['parameters']}; ins=names_unique(a['inputs'],'name','schema input')
                check(not set(ins)&set(a['constants']) and set(ins)|set(a['constants'])==set(ps),'S08 inputs/constants partition')
                check(all(n in a['constants'] for n,d in ps.items() if d['mode']=='schema'),'S08 unresolved schema parameter')
                for n,v in p['value_substitutions'].items(): check(a['constants'].get(n)==v,'S06 changed fixed commitment')
                for n,v in a['constants'].items():
                    inhabits(v,concrete=True); check(v['type']==subst(ps[n]['type'],bindings),'S06 schema constant type')
                for d in a['inputs']:
                    check(d['type']==subst(ps[d['name']]['type'],bindings),'S08 schema input type'); valid_type(d['type'],concrete=True)
                profile=resolve(a['operation_profile'],'operation_profile')
                check(profile['interface']==m['requires'][0],'S13 wrong operation interface')
                check(profile['type_bindings']=={n:bindings[n] for n in profile['type_bindings']},'S13 selected profile carrier mismatch')
                predicates={c['id']:c for c in m['predicates']}
                on=names_unique(a['obligations'],'predicate_id','obligation')
                check(set(on)==set(predicates),'S10 lost or extra inherited predicate')
                for o in a['obligations']:
                    actual=expand(free(predicates[o['predicate_id']]['expr'])) & set(ins)
                    check(actual==set(o['depends_on']),'S09/S10 inaccurate syntactic input dependencies')
                    expected='residual' if o['depends_on'] else 'static'
                    check(o['classification']==expected,'S11 wrong constraint classification')
                    if expected=='residual': check(o['validator']==predicates[o['predicate_id']]['expr'],'S11 validator changed predicate')
                    evidence_refs(o['evidence'])
                names_unique(a['binding_obligations'],'id','binding obligation')
                for obligation in a['binding_obligations']: evidence_refs(obligation['evidence'])
                rnames=names_unique(a['representations'],'parameter','representation')
                expected_seq={d['name'] for d in a['inputs'] if 'seq' in d['type']}
                check(set(rnames)==expected_seq,'S14 missing or extra sequence representation')
                for r in a['representations']:
                    check(r['element_type']==subst(ps[r['parameter']]['type'],bindings)['seq'],'S14 representation carrier')
                    check(a['constants'].get('dim')=={'type':ntype('Nat'),'value':r['length']},'S14 array length differs from fixed dim')
                derived={d['name']:d for d in m['derived']}
                check(set(a['derived_plan'])==set(derived),'S15 derived plan incomplete')
                ready=set(ps)
                for n in a['derived_plan']:
                    check(free(derived[n]['expr'])<=ready,'S15 derived dependency order'); ready.add(n)
                residual={o['predicate_id'] for o in a['obligations'] if o['classification']=='residual'}
                expected_steps={'derive:'+n for n in derived}|{'check:'+n for n in residual}
                check(set(a['schedule'])==expected_steps,'S15 incomplete or extra schedule steps')
                ready=set(ps)
                for step in a['schedule']:
                    action,n=step.split(':',1)
                    expression=derived[n]['expr'] if action=='derive' else predicates[n]['expr']
                    check(free(expression)<=ready,'S15 use before derivation')
                    if action=='derive': ready.add(n)
            elif k=='β†':
                s=resolve(a['schema'],'β‡'); m=resolve(s['template'],'Ω‡'); p=resolve(s['specialization'],'Ω†')
                binding={**p['type_substitutions'],**s['type_bindings']}
                ins={d['name']:d['type'] for d in s['inputs']}
                check(set(a['inputs'])==set(ins),'S16 wrong instance input names')
                for n,v in a['inputs'].items(): inhabits(v,concrete=True); check(v['type']==ins[n],'S16 wrong instance input type')
                for representation in s['representations']:
                    payload=a['inputs'][representation['parameter']]['value']
                    check(len(payload)==int(representation['length']),'S14/S16 fixture fixed-array input length')
                ds={d['name']:subst(d['type'],binding) for d in m['derived']}
                check(set(a['expected_derived'])==set(ds),'S16 wrong expected derived names')
                for n,v in a['expected_derived'].items(): inhabits(v,concrete=True); check(v['type']==ds[n],'S16 wrong expected derived type')
                check(a['validation']['result']=='not_executed','S17/S26 this inspector cannot certify construction')
                evidence_refs(a['validation']['evidence'])
            elif k=='ontology_bridge':
                s=resolve(a['schema'],'β‡'); m=resolve(s['template'],'Ω‡')
                inherited={c['id'] for c in m['predicates']}
                names_unique(a['claims'],'predicate_id','bridge claim')
                check(set(a['ontology']['predicates'])==inherited,'S20 exchange ontology predicate vocabulary')
                for claim in a['claims']:
                    check(claim['predicate_id'] in inherited,'S20 undeclared claim'); evidence_refs(claim['evidence'])
                check(a['status']=='conditional','S21/S26 this inspector cannot certify ontology transfer')
                check(bool(a['assumptions']),'S20 conditional bridge must state assumptions')
            elif k=='metaphysical_profile':
                bridge=resolve(a['bridge'],'ontology_bridge')
                symbols=set(bridge['ontology']['sorts'])|set(bridge['ontology']['predicates'])
                names_unique(a['translations'],'source_symbol','metaphysical translation')
                check(all(t['source_symbol'] in symbols for t in a['translations']),'S22 undeclared translation source')
                check(a['consistency']['status']!='checked','S23/S26 model witness verification is not implemented')
                if a['consistency']['status']=='conditional': check(bool(a['assumptions']),'S23 missing conditional assumption')
                evidence_refs(a['consistency']['evidence'])
            elif k=='reference_assertion':
                resolve(a['instance'],'β†'); resolve(a['bridge'],'ontology_bridge'); resolve(a['profile'],'metaphysical_profile')
                check(bool(a['evidence']),'S24 external-reference assertion lacks evidence'); evidence_refs(a['evidence'])
                raise SpecError('S24/S26 external-reference certification is outside this inspector')
        return 'ok', 'L0–L2 fixture inspection only; execution and proof obligations remain open.'
    except (SpecError, KeyError) as exc:
        return 'L2', str(exc)

def self_test(bundle, schema):
    def get(b,k): return next(a for a in b['artifacts'] if a['kind']==k)
    cases=[]
    def case(name,layer,change):
        b=copy.deepcopy(bundle); change(b); actual,detail=inspect(b,schema)
        check(actual==layer, f'test {name}: expected {layer}, got {actual}: {detail}')
        cases.append(name)
    case('unknown field','L1',lambda b:b.update(extra=True))
    case('wrong category','L1',lambda b:get(b,'β†').update(kind='object'))
    case('missing specialization field','L1',lambda b:get(b,'β‡').pop('specialization'))
    case('missing profile','L1',lambda b:get(b,'β‡').pop('operation_profile'))
    case('duplicate identity','L2',lambda b:b['artifacts'].append(copy.deepcopy(b['artifacts'][0])))
    case('unresolved version','L2',lambda b:get(b,'β‡')['specialization'].update(version='2.0.0'))
    case('wrong reference kind','L2',lambda b:get(b,'β‡').update(specialization={'id':'Vector','version':'1.0.0'}))
    case('abstract concrete leak','L2',lambda b:get(b,'Ω‡')['parameters'][0].update(type=ntype('Float64')))
    case('duplicate parameter','L2',lambda b:get(b,'Ω‡')['parameters'].append(copy.deepcopy(get(b,'Ω‡')['parameters'][0])))
    case('wrong remainder','L2',lambda b:get(b,'Ω†').update(remaining_values=[]))
    case('negative Nat','L2',lambda b:get(b,'Ω†')['value_substitutions']['dim'].update(value='-3'))
    case('non-Boolean predicate','L2',lambda b:get(b,'Ω‡')['predicates'][0].update(expr={'op':'literal','literal':{'type':ntype('Nat'),'value':'1'}}))
    case('derived cycle','L2',lambda b:get(b,'Ω‡')['derived'][0].update(expr={'op':'ref','name':'length'}))
    case('incomplete type binding','L2',lambda b:get(b,'β‡').update(type_bindings={}))
    case('fixed commitment override','L2',lambda b:get(b,'β‡')['constants']['dim'].update(value='4'))
    case('lost predicate','L2',lambda b:get(b,'β‡')['obligations'].pop())
    case('dependency erased','L2',lambda b:get(b,'β‡')['obligations'][1].update(depends_on=[]))
    case('static check laundered into residual','L2',lambda b:get(b,'β‡')['obligations'][0].update(classification='residual',depends_on=['coords'],validator=copy.deepcopy(get(b,'Ω‡')['predicates'][0]['expr'])))
    case('changed validator','L2',lambda b:get(b,'β‡')['obligations'][1].update(validator={'op':'literal','literal':{'type':ntype('Bool'),'value':True}}))
    case('implementation missing','L2',lambda b:get(b,'operation_profile')['implementations'].pop('sqrt'))
    case('untrusted contract','L2',lambda b:b['trust_policy'].update(allowed_trusted_evidence=[]))
    case('wrong array length','L2',lambda b:get(b,'β‡')['representations'][0].update(length='4'))
    case('schedule incomplete','L2',lambda b:get(b,'β‡')['schedule'].pop())
    case('schedule dependency order','L2',lambda b:get(b,'β‡')['schedule'].reverse())
    case('extra instance input','L2',lambda b:get(b,'β†')['inputs'].update(length={'type':ntype('Nat'),'value':'3'}))
    case('wrong fixture coordinate count','L2',lambda b:get(b,'β†')['inputs']['coords']['value'].pop())
    case('noncanonical NaN','L2',lambda b:get(b,'β†')['inputs']['coords']['value'].__setitem__(0,{'bits':'7ff0000000000001'}))
    case('false execution label','L2',lambda b:get(b,'β†')['validation'].update(result='satisfied'))
    case('unsupported bridge certification','L2',lambda b:get(b,'ontology_bridge').update(status='certified'))
    case('undeclared translation','L2',lambda b:get(b,'metaphysical_profile')['translations'][0].update(source_symbol='PhysicalDisplacement'))
    case('unsupported consistency certification','L2',lambda b:get(b,'metaphysical_profile')['consistency'].update(status='checked'))
    for kind,text in [('json','{"x":1,"x":2}'),('json','{"x":NaN}'),('yaml','x: 1\nx: 2'),('yaml','x: &a 1\ny: *a'),('yaml','x: !!str abc'),('yaml','? [a,b]\n: 1')]:
        try: parse_text(text,kind)
        except (SpecError,yaml.YAMLError,TypeError): cases.append('parser rejection')
        else: raise SpecError('unsafe parser input was accepted')
    check(parse_text('x: yes\ny: on\nz: 2026-12-24','yaml')=={'x':'yes','y':'on','z':'2026-12-24'}, 'YAML 1.2 string handling')
    cases.append('YAML scalar preservation')
    return len(cases)

def main():
    schema=load(ROOT/'artifact-bundle.schema.json')
    Draft202012Validator.check_schema(schema)
    for stem in ['architecture.spec','vector.bundle']:
        check(load(ROOT/(stem+'.json'))==load(ROOT/(stem+'.yaml')), 'YAML/JSON mirrors differ: '+stem)
    bundle=load(ROOT/'vector.bundle.json')
    layer,detail=inspect(bundle,schema)
    check(layer=='ok', detail)
    count=self_test(bundle,schema)
    print('Draft 2020-12 schema valid; both YAML/JSON pairs agree; positive fixture passes.')
    print(f'{count} negative/parser/scalar tests passed.')
    print(detail)
    print('No artifacts were constructed or published. No evidence content or numerical profile was certified.')
    from check_model import run_checks
    run_checks()

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print(f'FAILED: {exc}',file=sys.stderr)
        sys.exit(1)
