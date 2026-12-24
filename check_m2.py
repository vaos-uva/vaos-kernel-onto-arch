#!/usr/bin/env python3
"""M2/M1 conformance, local closure, guarded references and finite witnesses.

No runtime, remote resolution, theorem prover, registry, or embedded host code.
The declared rule names are interpreted by this explicit bootstrap checker.
"""
from pathlib import Path
import copy
import json
import math
import re
import sys
import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from lark import Lark
from lark.exceptions import LarkError

ROOT=Path(__file__).resolve().parent
DIALECT='https://json-schema.org/draft/2020-12/schema'
RULES=['draft2020-12','meta-conformance','local-references','guarded-recursion','explicit-object-fields','declared-required-fields','witnessed-concepts','local-bridge-sources']
POINTER=re.compile(r'#(?:/\$defs/[A-Za-z_][A-Za-z0-9_]*)?\Z')
NAME=re.compile(r'[A-Za-z_][A-Za-z0-9_]*\Z')
ROOT_ONLY={'$schema','$id','$defs','x-name','x-layer','x-meta','x-bridges','x-validation','x-grammar'}
KEYWORDS=set(('$schema $id $ref $defs title description type properties additionalProperties required items '
              'minItems maxItems minLength maxLength minimum maximum pattern uniqueItems enum const allOf anyOf '
              'x-name x-layer x-meta x-witness x-bridges x-grammar x-validation').split())

class M2Error(ValueError): pass

def require(value,message):
    if not value: raise M2Error(message)

class Loader(yaml.SafeLoader): pass
Loader.yaml_implicit_resolvers={}
for tag,pattern,initial in [
 ('bool',r'^(?:true|false)$','tf'),('null',r'^null$','n'),
 ('int',r'^-?(?:0|[1-9][0-9]*)$','-0123456789'),
 ('float',r'^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+(?:[eE][+-]?[0-9]+)?|[eE][+-]?[0-9]+)$','-0123456789')]:
    Loader.add_implicit_resolver('tag:yaml.org,2002:'+tag,re.compile(pattern),list(initial))

def pairs(values):
    result={}
    for key,value in values:
        require(isinstance(key,str) and key!='<<' and key not in result,'duplicate, non-string, or merge key')
        result[key]=value
    return result

def mapping(loader,node,deep=False):
    return pairs((loader.construct_object(k,deep=deep),loader.construct_object(v,deep=deep)) for k,v in node.value)
Loader.add_constructor('tag:yaml.org,2002:map',mapping)

def json_tree(value):
    if isinstance(value,dict):
        for key,item in value.items():
            require(isinstance(key,str),'non-string key');json_tree(key);json_tree(item)
    elif isinstance(value,list):
        for item in value: json_tree(item)
    elif isinstance(value,str):
        require(not any(0xd800<=ord(c)<=0xdfff for c in value),'non-scalar Unicode character')
    elif isinstance(value,float): require(math.isfinite(value),'nonfinite number')
    else: require(value is None or type(value) in (bool,int),'non-JSON value')
    return value

def parse(text,kind='yaml'):
    try:
        if kind=='json':
            def bad(token): raise M2Error('non-JSON number '+token)
            value=json.loads(text,object_pairs_hook=pairs,parse_constant=bad)
        else:
            require(not any(isinstance(t,(yaml.tokens.AliasToken,yaml.tokens.AnchorToken,yaml.tokens.TagToken)) for t in yaml.scan(text)),'YAML alias, anchor or tag')
            value=yaml.load(text,Loader=Loader)
        return json_tree(value)
    except (yaml.YAMLError,json.JSONDecodeError) as exc: raise M2Error(str(exc)) from exc

def load(name): return parse((ROOT/name).read_text(encoding='utf-8'),'json' if name.endswith('.json') else 'yaml')

def esc(key): return key.replace('~','~0').replace('/','~1')

def schemas(doc,path='#'):
    require(isinstance(doc,dict),'schema node is not an object at '+path)
    yield path,doc
    for key in ('$defs','properties'):
        if key in doc:
            require(isinstance(doc[key],dict),'invalid schema map at '+path)
            for name,child in doc[key].items():
                if key=='$defs': require(NAME.fullmatch(name),'invalid concept name '+name)
                yield from schemas(child,path+'/'+key+'/'+esc(name))
    for key in ('items','additionalProperties'):
        if isinstance(doc.get(key),dict): yield from schemas(doc[key],path+'/'+key)
    for key in ('allOf','anyOf'):
        if key in doc:
            require(isinstance(doc[key],list),'invalid schema alternatives')
            for index,child in enumerate(doc[key]): yield from schemas(child,path+'/'+key+'/'+str(index))

def inspect(doc):
    json_tree(doc)
    nodes=dict(schemas(doc));graph={p:[] for p in nodes}
    def resolve(ref):
        require(isinstance(ref,str) and POINTER.fullmatch(ref),'nonlocal or unsupported reference '+str(ref))
        require(ref in nodes,'unresolved reference '+ref)
        return ref
    for path,node in nodes.items():
        require(set(node)<=KEYWORDS,'undeclared schema constructor at '+path)
        if path!='#': require(not ROOT_ONLY.intersection(node),'root-only declaration inside '+path)
        if '$ref' in node: graph[path].append(resolve(node['$ref']))
        for key in ('allOf','anyOf'):
            graph[path].extend(path+'/'+key+'/'+str(i) for i in range(len(node.get(key,[]))))
        if 'additionalProperties' in node:
            ap=node['additionalProperties']
            require(ap is False or isinstance(ap,dict),'untyped open object fields at '+path)
    # Non-consuming edges preserve the instance being checked. Properties/items
    # consume a finite child value and therefore do not form edges in this graph.
    grey=set();black=set()
    def visit(path):
        require(path not in grey,'unguarded schema recursion at '+path)
        if path in black:return
        grey.add(path)
        for target in graph[path]: visit(target)
        grey.remove(path);black.add(path)
    for path in nodes:visit(path)
    def fields(path):
        node=nodes[path];result=set(node.get('properties',{}))
        for target in graph[path]:result.update(fields(target))
        return result
    def closed(path):
        node=nodes[path]
        if 'additionalProperties' in node:return True
        if '$ref' in node and closed(node['$ref']):return True
        if any(closed(path+'/allOf/'+str(i)) for i in range(len(node.get('allOf',[])))):return True
        return bool(node.get('anyOf')) and all(closed(path+'/anyOf/'+str(i)) for i in range(len(node['anyOf'])))
    for path,node in nodes.items():
        if node.get('type')=='object' or {'properties','required','additionalProperties'}.intersection(node):
            require(closed(path),'object fields lack a closure/index signature at '+path)
        require(set(node.get('required',[]))<=fields(path),'required field has no declaration at '+path)
    for bridge in doc.get('x-bridges',{}).values():
        require(isinstance(bridge,dict) and 'source' in bridge,'bridge lacks a source')
        resolve(bridge['source'])
    return nodes

def check_schema(doc):
    try: Draft202012Validator.check_schema(doc)
    except SchemaError as exc: raise M2Error('invalid Draft 2020-12 schema: '+exc.message[:180]) from exc

def accepts(validator,value,label):
    error=next(validator.iter_errors(value),None)
    require(error is None,label+(': '+error.message[:180] if error else ''))

class Core:
    def __init__(self,meta):
        inspect(meta);check_schema(meta)
        require(meta.get('x-layer')=='M2' and meta.get('x-meta')==meta.get('$id'),'M2 does not name itself as its meta-model')
        require(meta.get('$schema')==DIALECT,'wrong schema dialect')
        require(meta.get('x-validation')==RULES,'unsupported or incomplete validation policy')
        vocabulary=meta.get('$defs',{}).get('node',{}).get('properties',{})
        require(set(vocabulary)==KEYWORDS,'declared constructor vocabulary differs from the bootstrap')
        require(isinstance(meta.get('x-grammar'),str),'M2 lacks its grammar')
        try:self.parser=Lark(meta['x-grammar'],parser='lalr',start='start',propagate_positions=True)
        except LarkError as exc:raise M2Error('invalid M2 grammar') from exc
        self.meta=meta
    def validate(self,doc):
        nodes=inspect(doc);check_schema(doc)
        accepts(Draft202012Validator(self.meta),doc,'M2 conformance failed')
        require(doc['x-meta']==self.meta['$id'],'wrong meta-model')
        if doc['x-layer']=='M2':require(doc==self.meta,'M2 identity differs from the supplied meta-artefact')
        else:require(doc['$id']!=self.meta['$id'],'M1/M2 identity collision')
        validator=Draft202012Validator(doc)
        concepts=['#']+['#/$defs/'+name for name in doc.get('$defs',{})]
        for path in concepts:
            node=nodes[path]
            require('x-witness' in node,'named concept lacks a witness at '+path)
            accepts(validator.evolve(schema=node),node['x-witness'],'concept witness failed at '+path)
        return len(concepts)
    def source(self,text):
        try: tree=self.parser.parse(text).children[0]
        except LarkError as exc:raise M2Error('invalid symbolic declaration') from exc
        body=tree.children[-1]
        doc=parse(text[body.meta.start_pos:body.meta.end_pos],'json')
        name=str(tree.children[0])
        require(name==doc.get('x-name'),'symbolic name does not match the artefact')
        if tree.data=='meta':require(doc.get('x-layer')=='M2','M2 header/layer mismatch')
        else:
            require(doc.get('x-layer')=='M1','M1 header/layer mismatch')
            require(str(tree.children[1])==self.meta['x-name'],'symbolic meta-model name mismatch')
        self.validate(doc)
        return doc

def tests(core,meta,example):
    count=0
    def rejected(fn,label):
        nonlocal count
        try:fn()
        except M2Error:count+=1;return
        raise M2Error('negative test accepted: '+label)
    def mutation(label,change):
        doc=copy.deepcopy(example);change(doc)
        rejected(lambda:core.validate(doc),label)
    mutation('unknown constructor',lambda d:d.update({'execute':'host code'}))
    mutation('wrong meta-model',lambda d:d.update({'x-meta':'urn:other'}))
    mutation('unresolved reference',lambda d:d.update({'$ref':'#/$defs/Missing'}))
    mutation('external reference',lambda d:d.update({'$ref':'https://example.invalid/model'}))
    mutation('missing witness',lambda d:d.pop('x-witness'))
    mutation('invalid witness',lambda d:d['x-witness'].update(left=3))
    mutation('unclosed object',lambda d:d.pop('additionalProperties'))
    mutation('implicit unclosed object',lambda d:(d.pop('type'),d.pop('additionalProperties')))
    mutation('unclosed alternative',lambda d:(d.pop('additionalProperties'),d.update(anyOf=[{}, {'additionalProperties':False}])))
    mutation('untyped fields',lambda d:d.update(additionalProperties=True))
    mutation('undeclared required field',lambda d:d['required'].append('missing'))
    mutation('fourth bridge in core',lambda d:d['x-bridges'].update(empirical=d['x-bridges']['ontology']))
    mutation('missing bridge target',lambda d:d['x-bridges']['ontology'].pop('target'))
    mutation('unresolved bridge source',lambda d:d['x-bridges']['ontology'].update(source='#/$defs/Missing'))
    mutation('unsupported certification',lambda d:d['x-bridges']['ontology'].update(status='proved'))
    mutation('nested identity',lambda d:d['properties']['left'].update({'$id':'urn:hidden'}))
    mutation('empty enum',lambda d:d['properties']['left'].update(enum=[]))
    mutation('inconsistent named concept',lambda d:d.update({'$defs':{'Bad':{'type':'string','x-witness':1}}}))
    mutation('unguarded recursion',lambda d:d.update({'$defs':{'Loop':{'$ref':'#/$defs/Loop','x-witness':None}}}))
    mutation('unguarded alternatives',lambda d:d.update({'$defs':{'Loop':{'anyOf':[{'$ref':'#/$defs/Loop'}],'x-witness':None}}}))
    badmeta=copy.deepcopy(meta);badmeta['self_validated']=True
    rejected(lambda:Core(badmeta).validate(badmeta),'self-certification label')
    rejected(lambda:parse('x: 1\nx: 2\n'),'duplicate YAML key')
    rejected(lambda:parse('x: &x 1\ny: *x\n'),'YAML alias')
    rejected(lambda:parse('{"x":1,"x":2}','json'),'duplicate JSON key')
    rejected(lambda:parse('{"x":NaN}','json'),'nonfinite number')
    rejected(lambda:parse('{"x":"\\ud800"}','json'),'non-scalar Unicode')
    rejected(lambda:core.source('M₃ Pair ≔ {}'),'third layer')
    rejected(lambda:core.source('M₁ Other ⊨ M2 ≔ '+json.dumps(example)),'symbolic artefact name mismatch')
    rejected(lambda:core.source('M₁ Pair ⊨ Other ≔ '+json.dumps(example)),'symbolic meta-name mismatch')
    # Domain agnosticism: an integer concept, not a record or numerical runtime.
    count_model={k:copy.deepcopy(example[k]) for k in ('$schema','x-layer','x-meta')}
    count_model.update({'$id':'urn:example:Count','x-name':'Count','type':'integer','minimum':0,'x-witness':0,'x-bridges':{}})
    core.validate(count_model)
    # A guarded recursive concept with a concrete finite witness and original-root refs.
    recursive=copy.deepcopy(example)
    recursive.update({'$id':'urn:example:Recursive','x-name':'Recursive','$ref':'#/$defs/List',
      '$defs':{'List':{'anyOf':[{'type':'null'},{'type':'array','items':{'$ref':'#/$defs/List'}}],'x-witness':[None]}},
      'x-witness':{'left':'a','right':'b'}})
    # Keep the record concept and test its referenced field rather than conjunctively
    # requiring that one value be both the original object and a recursive list.
    recursive.pop('$ref');recursive['x-bridges']={};recursive['properties']['tail']={'$ref':'#/$defs/List'}
    recursive['x-witness']['tail']=[None,[]]
    core.validate(recursive)
    for doc,prefix in [(meta,'M₂ M2 ≔ '),(example,'M₁ Pair ⊨ M2 ≔ ')]:
        encoded=json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False)
        require(core.source(prefix+encoded)==doc,'symbolic source round-trip differs')
        require(parse(encoded,'json')==doc,'JSON serialization changes the model')
    return count

def main():
    meta=load('m2.meta.yaml');example=load('m1.example.yaml')
    require(meta['x-grammar']==(ROOT/'m2-language.ebnf').read_text(encoding='utf-8'),'M2 embedded grammar differs from its readable file')
    core=Core(meta)
    witnesses=core.validate(meta)+core.validate(example)
    require(core.source((ROOT/'m1.example.symbolic').read_text(encoding='utf-8'))==example,'symbolic M1 fixture differs from its YAML tree')
    require(meta['x-witness']==example,'M1 example is not the M2 constructive witness')
    negative=tests(core,meta,example)
    print('M₂ ⊨ M₂: PASS; M₁ ⊨ M₂: PASS.')
    print(f'Base artefacts: {witnesses} root/named-concept witnesses checked; {negative} negative tests rejected.')
    print('BNF/EBNF symbolic sources parse; JSON/YAML trees agree; alternate and recursive concepts pass.')
    print('Three declared M1 bridge kinds only: ontology, computation, metaphysics.')
    print('Consistency here means witnessed non-emptiness, not a proof of an external ontology or of the checker.')

if __name__=='__main__':
    try:main()
    except (M2Error,RecursionError) as exc:
        print('FAILED: '+str(exc),file=sys.stderr);sys.exit(1)
