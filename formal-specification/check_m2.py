#!/usr/bin/env python3
"""M2/M1 2.0: block YAML -> exact AJSON; RFC 5234 scalar notation.

Explicit bootstrap: restricted YAML loader, ABNF profile recognizer, POSIX ERE
lexical checks and JSON Schema Draft 2020-12. No RDF/SHACL/OWL engine or runtime.
"""
from pathlib import Path
from decimal import Decimal, DecimalException
import copy
import os
import re
import subprocess
import sys
import yaml
from jsonschema import Draft202012Validator, validators
from jsonschema.exceptions import SchemaError
from abnf_core import ABNF, ABNFError

ROOT=Path(__file__).resolve().parent
DIALECT='https://json-schema.org/draft/2020-12/schema'
META_ID='urn:two-layer:m2:2.0.0'
RULES=['draft2020-12','meta-conformance','local-references','guarded-recursion','explicit-object-fields','declared-required-fields','witnessed-concepts','local-bridge-sources','abnf-notation','posix-lexical-profile','yaml-ajson-profile']
STACK={
 'profile_version':'2.0.0',
 'encoding':{'primary':'UTF-8','safe_sublanguage':'ASCII','normalization':'typed-notation-only'},
 'lexical':{'standard':'IEEE Std 1003.1-2024','dialect':'POSIX ERE','locale':'C','scope':'ASCII identifiers; whole value'},
 'grammar':{'standard':'RFC 5234','resource':'m2-language.abnf','scope':'x-notation scalar; numeric UTF-8 octets'},
 'serialization':{'language':'YAML 1.2.2 restricted profile','target':'AJSON','style':'block; empty flow collections only','numbers':'exact finite decimal'},
 'schemas':{'dialect':'JSON Schema Draft 2020-12','entry_point':'m2.meta.yaml'},
 'semantic':{'mapping':'JSON-LD 1.1','context':'semantic-context.yaml','constraints':'SHACL 2017','shapes':'semantic-shapes.yaml','definitions':'RDF 1.1 / OWL 2','ontology':'semantic-ontology.yaml','provenance':'PROV-O','query':'SPARQL 1.1','execution':'not_executed'}
}
POINTER=re.compile(r'#(?:/\$defs/[A-Za-z_][A-Za-z0-9_]*)?\Z')
SCHEMA_PATTERNS={r'^[A-Za-z_][A-Za-z0-9_]*$',r'^#(?:/\$defs/[A-Za-z_][A-Za-z0-9_]*)?$'}
ROOT_ONLY={'$schema','$id','$defs','x-name','x-layer','x-meta','x-bridges','x-validation','x-grammar','x-notation','x-stack'}
KEYWORDS=set(('$schema $id $ref $defs title description type properties additionalProperties required items '
              'minItems maxItems minLength maxLength minimum maximum pattern uniqueItems enum const allOf anyOf '
              'x-name x-layer x-meta x-witness x-bridges x-grammar x-validation x-notation x-stack').split())

class M2Error(ValueError): pass

def require(value,message):
    if not value:raise M2Error(message)

def is_integer(checker,value):
    return type(value) is int or (isinstance(value,Decimal) and value.is_finite() and value==value.to_integral_value())
# Register this host-number adapter for the standard dialect too: jsonschema's
# evolve/$ref paths otherwise select the stock class and lose Decimal integers.
# This changes the host representation, not JSON Schema's integer semantics.
Validator=validators.extend(Draft202012Validator,type_checker=Draft202012Validator.TYPE_CHECKER.redefine('integer',is_integer),version='draft2020-12-ajson')

class Loader(yaml.SafeLoader):pass
Loader.yaml_implicit_resolvers={}
for tag,pattern,initial in [
 ('bool',r'^(?:true|false)$','tf'),('null',r'^null$','n'),
 ('int',r'^-?(?:0|[1-9][0-9]*)$','-0123456789'),
 ('float',r'^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+(?:[eE][+-]?[0-9]+)?|[eE][+-]?[0-9]+)$','-0123456789')]:
    Loader.add_implicit_resolver('tag:yaml.org,2002:'+tag,re.compile(pattern),list(initial))
Loader.add_constructor('tag:yaml.org,2002:float',lambda loader,node:Decimal(loader.construct_scalar(node)))

def pairs(values):
    result={}
    for key,value in values:
        require(isinstance(key,str) and key!='<<' and key not in result,'duplicate, non-string, or merge key')
        result[key]=value
    return result

def mapping(loader,node,deep=False):
    return pairs((loader.construct_object(k,deep=deep),loader.construct_object(v,deep=deep)) for k,v in node.value)
Loader.add_constructor('tag:yaml.org,2002:map',mapping)

def ajson_tree(value,_active=None):
    active=set() if _active is None else _active
    if isinstance(value,(dict,list)):
        require(id(value) not in active,'cyclic host container is not an AJSON tree')
        active.add(id(value))
        try:
            if isinstance(value,dict):
                for key,item in value.items():
                    require(isinstance(key,str),'non-string key');ajson_tree(key,active);ajson_tree(item,active)
            else:
                for item in value:ajson_tree(item,active)
        finally:active.remove(id(value))
    elif isinstance(value,str):
        require(not any(0xd800<=ord(c)<=0xdfff for c in value),'non-scalar Unicode character')
    elif isinstance(value,Decimal):require(value.is_finite(),'nonfinite number')
    else:require(value is None or type(value) in (bool,int),'value outside exact AJSON profile')
    return value

def ajson_key(value):
    """Hashable abstract-value key; maps unordered, arrays ordered, bool != number."""
    ajson_tree(value)
    def key(v):
        if isinstance(v,dict):return ('object',frozenset((k,key(x)) for k,x in v.items()))
        if isinstance(v,list):return ('array',tuple(key(x) for x in v))
        if v is None:return ('null',)
        if type(v) is bool:return ('boolean',v)
        if isinstance(v,(int,Decimal)):return ('number',v)
        return ('string',v)
    return key(value)

def parse(text):
    """Load one restricted YAML document, never a separate printable JSON body.

    Plain .nan/.inf/on/dates remain strings under this resolver, not native
    floats/bools/dates. Explicit tags and graph aliasing are rejected. Empty
    YAML collections {} and [] remain available; nonempty flow syntax is not.
    """
    try:
        tokens=list(yaml.scan(text))
        for i,t in enumerate(tokens):
            require(not isinstance(t,(yaml.tokens.AliasToken,yaml.tokens.AnchorToken,yaml.tokens.TagToken)),'YAML alias, anchor or tag')
            if isinstance(t,(yaml.tokens.FlowMappingStartToken,yaml.tokens.FlowSequenceStartToken)):
                end=yaml.tokens.FlowMappingEndToken if isinstance(t,yaml.tokens.FlowMappingStartToken) else yaml.tokens.FlowSequenceEndToken
                require(i+1<len(tokens) and isinstance(tokens[i+1],end),'nonempty flow collection; use block YAML, not a printable JSON body')
        return ajson_tree(yaml.load(text,Loader=Loader))
    except (yaml.YAMLError,UnicodeError,ValueError,DecimalException) as exc:
        if isinstance(exc,M2Error):raise
        raise M2Error(str(exc)) from exc

def forbidden_extension(name):
    return 'json' in Path(name).name.lower().split('.')[1:]

def load(name):
    path=Path(name)
    require(not forbidden_extension(path) and path.suffix.lower() in ('.yaml','.yml'),'YAML-only artefacts; .json extensions are prohibited')
    try:return parse((ROOT/path).read_text(encoding='utf-8',errors='strict'))
    except UnicodeError as exc:raise M2Error('invalid UTF-8') from exc

class Dumper(yaml.SafeDumper):
    def ignore_aliases(self,data):return True
def decimal_scalar(dumper,value):
    require(value.is_finite(),'nonfinite number cannot be serialized')
    mantissa,separator,exponent=str(value).lower().partition('e')
    if '.' not in mantissa:mantissa+='.0'
    token=mantissa+(separator+exponent if separator else '')
    return dumper.represent_scalar('tag:yaml.org,2002:float',token)
Dumper.add_representer(Decimal,decimal_scalar)
Dumper.add_representer(str,lambda dumper,value:dumper.represent_scalar('tag:yaml.org,2002:str',value,style='|' if '\n' in value else None))
def dump(doc,ascii_only=False):
    ajson_tree(doc)
    return yaml.dump(doc,Dumper=Dumper,allow_unicode=not ascii_only,sort_keys=False,default_flow_style=False,width=110)

def posix_name(value):
    require(isinstance(value,str) and value.isascii() and all(0x20<=ord(c)<0x7f for c in value),'identifier is outside printable ASCII lexical profile')
    result=subprocess.run(['grep','-E','-x','--','[A-Za-z_][A-Za-z0-9_]*'],input=value+'\n',text=True,capture_output=True,env={**os.environ,'LC_ALL':'C'},timeout=5)
    require(result.returncode in (0,1),'POSIX ERE processor failed')
    require(result.returncode==0,'invalid POSIX identifier '+value)

def esc(key):return key.replace('~','~0').replace('/','~1')

def schemas(doc,path='#'):
    require(isinstance(doc,dict),'schema node is not an object at '+path)
    yield path,doc
    for key in ('$defs','properties'):
        if key in doc:
            require(isinstance(doc[key],dict),'invalid schema map at '+path)
            for name,child in doc[key].items():
                if key=='$defs':posix_name(name)
                yield from schemas(child,path+'/'+key+'/'+esc(name))
    for key in ('items','additionalProperties'):
        if isinstance(doc.get(key),dict):yield from schemas(doc[key],path+'/'+key)
    for key in ('allOf','anyOf'):
        if key in doc:
            require(isinstance(doc[key],list),'invalid schema alternatives')
            for index,child in enumerate(doc[key]):yield from schemas(child,path+'/'+key+'/'+str(index))

def inspect(doc):
    ajson_tree(doc);check_schema(doc)
    nodes=dict(schemas(doc));graph={p:[] for p in nodes}
    def resolve(ref):
        require(isinstance(ref,str) and POINTER.fullmatch(ref),'nonlocal or unsupported reference '+str(ref))
        require(ref in nodes,'unresolved reference '+ref)
        return ref
    for path,node in nodes.items():
        require(set(node)<=KEYWORDS,'undeclared schema constructor at '+path)
        if path!='#':require(not ROOT_ONLY.intersection(node),'root-only declaration inside '+path)
        if 'pattern' in node:require(isinstance(node['pattern'],str) and node['pattern'] in SCHEMA_PATTERNS,'pattern outside tested ECMA-262/Python intersection')
        if '$ref' in node:graph[path].append(resolve(node['$ref']))
        for key in ('allOf','anyOf'):
            graph[path].extend(path+'/'+key+'/'+str(i) for i in range(len(node.get(key,[]))))
        if 'additionalProperties' in node:
            ap=node['additionalProperties']
            require(ap is False or isinstance(ap,dict),'untyped open object fields at '+path)
    # Non-consuming edges preserve the instance. Properties/items consume a
    # finite child value and do not form edges in this guardedness graph.
    grey=set();black=set()
    def visit(path):
        require(path not in grey,'unguarded schema recursion at '+path)
        if path in black:return
        grey.add(path)
        for target in graph[path]:visit(target)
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
    require(isinstance(doc.get('x-bridges',{}),dict),'bridge collection is not an object')
    for bridge in doc.get('x-bridges',{}).values():
        require(isinstance(bridge,dict) and 'source' in bridge,'bridge lacks a source')
        resolve(bridge['source'])
    return nodes

def check_schema(doc):
    try:Validator.check_schema(doc)
    except SchemaError as exc:raise M2Error('invalid Draft 2020-12 schema: '+exc.message[:180]) from exc

def accepts(validator,value,label):
    error=next(validator.iter_errors(value),None)
    require(error is None,label+(': '+error.message[:180] if error else ''))

class Core:
    def __init__(self,meta):
        inspect(meta)
        require(meta.get('x-layer')=='M2' and meta.get('x-meta')==meta.get('$id')==META_ID,'M2 identity/version mismatch')
        require(meta.get('$schema')==DIALECT,'wrong schema dialect')
        require(meta.get('x-validation')==RULES,'unsupported or incomplete validation policy')
        require(meta.get('x-stack')==STACK,'unsupported standards profile')
        vocabulary=meta.get('$defs',{}).get('node',{}).get('properties',{})
        require(set(vocabulary)==KEYWORDS,'declared constructor vocabulary differs from the bootstrap')
        require(isinstance(meta.get('x-grammar'),str),'M2 lacks its grammar')
        try:self.parser=ABNF(meta['x-grammar'])
        except ABNFError as exc:raise M2Error('invalid/unsupported ABNF profile') from exc
        require('notation' in self.parser.rules,'ABNF notation entry rule absent')
        self.meta=meta
    def notation(self,doc):
        text=doc.get('x-notation')
        require(isinstance(text,str) and self.parser.accepts('notation',text),'invalid ABNF notation')
        tokens=text.replace('M₂','M2').replace('M₁','M1').replace('≔',':=').replace('⊨','|=').split(' ')
        tokens=[t for t in tokens if t]
        posix_name(doc['x-name'])
        if doc['x-layer']=='M2':expected=['M2',doc['x-name'],':=','self']
        else:expected=['M1',doc['x-name'],'|=',self.meta['x-name']]
        require(tokens==expected,'notation name/layer/meta-model differs')
        return ' '.join(tokens)
    def validate(self,doc):
        ajson_tree(doc)
        accepts(Validator(self.meta),doc,'M2 conformance failed')
        nodes=inspect(doc)
        require(doc['x-meta']==self.meta['$id'],'wrong meta-model')
        if doc['x-layer']=='M2':require(self.normalized(doc)==self.normalized(self.meta),'M2 identity differs from supplied meta-artefact')
        else:require(doc['$id']!=self.meta['$id'],'M1/M2 identity collision')
        self.notation(doc)
        validator=Validator(doc)
        concepts=['#']+['#/$defs/'+name for name in doc.get('$defs',{})]
        for path in concepts:
            node=nodes[path]
            require('x-witness' in node,'named concept lacks a witness at '+path)
            accepts(validator.evolve(schema=node),node['x-witness'],'concept witness failed at '+path)
        return len(concepts)
    def source(self,text):
        doc=parse(text);self.validate(doc);return doc
    def normalized(self,doc):
        # Alias rewriting is confined to the typed root notation; strings in
        # concepts, witnesses, mappings and human descriptions are unchanged.
        result=copy.deepcopy(doc);result['x-notation']=self.notation(doc);return result

def tests(core,meta,example):
    count=0
    def rejected(fn,label):
        nonlocal count
        try:fn()
        except (M2Error,ABNFError):count+=1;return
        raise M2Error('negative test accepted: '+label)
    def mutation(label,change):
        doc=copy.deepcopy(example);change(doc)
        rejected(lambda:core.validate(doc),label)
    mutation('unknown constructor',lambda d:d.update({'execute':'host code'}))
    mutation('malformed required keyword',lambda d:d.update(required=3))
    mutation('malformed schema child',lambda d:d['properties'].update(left=42))
    mutation('malformed definitions map',lambda d:d.update({'$defs':[]}))
    mutation('malformed bridge collection',lambda d:d.update({'x-bridges':[]}))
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
    mutation('fourth bridge',lambda d:d['x-bridges'].update(empirical=d['x-bridges']['ontology']))
    mutation('missing bridge target',lambda d:d['x-bridges']['ontology'].pop('target'))
    mutation('unresolved bridge source',lambda d:d['x-bridges']['ontology'].update(source='#/$defs/Missing'))
    mutation('unsupported certification',lambda d:d['x-bridges']['ontology'].update(status='proved'))
    mutation('nested identity',lambda d:d['properties']['left'].update({'$id':'urn:hidden'}))
    mutation('empty enum',lambda d:d['properties']['left'].update(enum=[]))
    mutation('unqualified regex',lambda d:d['properties']['left'].update(pattern='(?P<host>x)'))
    mutation('inconsistent named concept',lambda d:d.update({'$defs':{'Bad':{'type':'string','x-witness':1}}}))
    mutation('unguarded recursion',lambda d:d.update({'$defs':{'Loop':{'$ref':'#/$defs/Loop','x-witness':None}}}))
    mutation('unguarded alternatives',lambda d:d.update({'$defs':{'Loop':{'anyOf':[{'$ref':'#/$defs/Loop'}],'x-witness':None}}}))
    mutation('old 1.0 identity',lambda d:d.update({'x-meta':'urn:two-layer:m2:1.0.0'}))
    mutation('missing notation',lambda d:d.pop('x-notation'))
    mutation('third level',lambda d:d.update({'x-notation':'M₃ Pair ⊨ M2'}))
    mutation('wrong name',lambda d:d.update({'x-notation':'M₁ Other ⊨ M2'}))
    mutation('wrong symbolic meta',lambda d:d.update({'x-notation':'M₁ Pair ⊨ Other'}))
    mutation('case changed numeric terminal',lambda d:d.update({'x-notation':'m1 Pair |= M2'}))
    mutation('implicit whitespace',lambda d:d.update({'x-notation':'M₁ Pair⊨M2'}))
    mutation('non-ASCII identifier',lambda d:d.update({'x-name':'Päir','x-notation':'M₁ Päir ⊨ M2'}))
    badmeta=copy.deepcopy(meta);badmeta['self_validated']=True
    rejected(lambda:Core(badmeta).validate(badmeta),'self-certification label')
    for text,label in [('x: 1\nx: 2\n','duplicate key'),('x: &x 1\ny: *x\n','alias/anchor'),('1: value\n','non-string key'),('x: !!float .nan\n','explicit tag'),('x: "\\ud800"\n','non-scalar Unicode'),('x:\n  <<: value\n','merge key'),('x: [1, 2]\n','nonempty flow sequence'),('x: {a: 1}\n','nonempty flow map'),('---\nx: 1\n---\nx: 2\n','multiple documents')]:
        rejected(lambda text=text:parse(text),label)
    rejected(lambda:ajson_tree(Decimal('NaN')),'nonfinite AJSON number')
    rejected(lambda:load('old.json'),'printable JSON input path')
    rejected(lambda:load('old.JSON'),'uppercase JSON extension')
    rejected(lambda:load('old.json.yaml'),'concealed JSON extension')
    rejected(lambda:load('.json'),'hidden JSON basename')
    rejected(lambda:load('.JSON.yaml'),'hidden compound JSON extension')
    cyclic_list=[];cyclic_list.append(cyclic_list)
    cyclic_map={};cyclic_map['self']=cyclic_map
    rejected(lambda:ajson_tree(cyclic_list),'cyclic host list')
    rejected(lambda:ajson_tree(cyclic_map),'cyclic host map')
    rejected(lambda:dump(Decimal('Infinity')),'nonfinite YAML emission')
    rejected(lambda:ABNF('r = missing\r\n'),'undefined ABNF rule')
    rejected(lambda:ABNF('r = r\r\n'),'recursive ABNF outside profile')
    rejected(lambda:ABNF('r = ["a"]\r\n'),'unsupported ABNF option form')
    rejected(lambda:ABNF('r = "a""b"\r\n'),'ABNF concatenation without whitespace')
    rejected(lambda:ABNF('r = 2 "a"\r\n'),'ABNF separated repeat prefix')
    rejected(lambda:ABNF('r = "é"\r\n'),'non-ASCII ABNF terminal source')
    rejected(lambda:ABNF(''),'empty ABNF grammar')
    rejected(lambda:Core({**meta,'x-grammar':'r = "x"\r\n'}),'missing ABNF entry rule')
    for name in ('bad-name','A\nB','A\x00B','é'):
        rejected(lambda name=name:posix_name(name),'POSIX lexical rejection')
    # Exact numeric loading and non-coercing strings under the restricted profile.
    value=parse('fraction: 0.10000000000000000001\nwhole: 1.0\nlegacy_bool: on\ndate: 2026-12-24\nnonfinite_spelling: .nan\n')
    require(value['fraction']==Decimal('0.10000000000000000001') and value['whole']==Decimal(1),'decimal precision lost')
    require(value['legacy_bool']=='on' and value['date']=='2026-12-24' and value['nonfinite_spelling']=='.nan','unexpected YAML scalar coercion')
    require(parse(dump(value))==value,'exact decimal YAML round-trip failed')
    for spelling in ('1','-0','1E+3','1E-30','-2.50E+9'):
        decimal_value={'n':Decimal(spelling)}
        require(parse(dump(decimal_value))==decimal_value,'decimal mantissa/exponent round-trip failed: '+spelling)
    shared={'n':Decimal('1E+3')}
    require(parse(dump([shared,shared]))==[shared,shared],'acyclic host sharing should serialize as repeated tree values')
    require(ajson_key({'a':1,'b':2})==ajson_key({'b':Decimal('2.0'),'a':Decimal('1.0')}),'AJSON map/number equality changed')
    require(ajson_key(True)!=ajson_key(1) and ajson_key([1,2])!=ajson_key([2,1]),'AJSON key lost type or array order')
    count_model={k:copy.deepcopy(example[k]) for k in ('$schema','x-layer','x-meta')}
    count_model.update({'$id':'urn:example:Count:2.0.0','x-name':'Count','x-notation':'M1 Count |= M2','type':'integer','minimum':0,'x-witness':Decimal('1.0'),'x-bridges':{}})
    core.validate(count_model)
    numeric=copy.deepcopy(count_model);numeric.update(type='number',minimum=Decimal('0.10000000000000000001'),**{'x-witness':value['fraction']})
    core.validate(numeric)
    recursive=copy.deepcopy(example)
    recursive.update({'$id':'urn:example:Recursive:2.0.0','x-name':'Recursive','x-notation':'M1 Recursive |= M2',
      '$defs':{'List':{'anyOf':[{'type':'null'},{'type':'array','items':{'$ref':'#/$defs/List'}}],'x-witness':[None]}}})
    recursive['x-bridges']={};recursive['properties']['tail']={'$ref':'#/$defs/List'}
    recursive['x-witness']['tail']=[None,[]];core.validate(recursive)
    for doc in (meta,example):
        require(core.source(dump(doc))==doc,'YAML/AJSON source round-trip differs')
        require(core.source(dump(doc,ascii_only=True))==doc,'ASCII-escaped YAML/AJSON round-trip differs')
    ascii_meta=copy.deepcopy(meta);ascii_meta['x-notation']='M2 M2 := self'
    require(core.normalized(core.source(dump(ascii_meta,ascii_only=True)))==core.normalized(meta),'ASCII-safe M2 alias differs')
    quoted=ABNF('r = "Ab"\r\n');numeric_terminal=ABNF('r = %x41.62\r\n')
    require(quoted.accepts('R','aB') and not quoted.accepts('r','Abx'),'RFC 5234 quoted terminal semantics differ')
    require(numeric_terminal.accepts('r','Ab') and not numeric_terminal.accepts('r','ab'),'RFC 5234 numeric terminal semantics differ')
    require(ABNF('r = %X41.62\r\n').accepts('r','Ab'),'RFC 5234 numeric prefix case differs')
    require(ABNF('r = ";" ; comment with an unmatched quote "\r\n').accepts('r',';'),'ABNF quoted semicolon/comment handling differs')
    return count

def main():
    meta=load('m2.meta.yaml');example=load('m1.example.yaml')
    ascii_example=copy.deepcopy(example);ascii_example['x-notation']='M1 Pair |= M2'
    require(meta['x-grammar']==(ROOT/'m2-language.abnf').read_text(encoding='ascii'),'ABNF mirror differs after line-ending normalization')
    core=Core(meta);witnesses=core.validate(meta)+core.validate(example)
    core.validate(ascii_example)
    require(meta['x-witness']==example,'M1 example is not the M2 constructive witness')
    require(core.normalized(example)==core.normalized(ascii_example),'ASCII/Unicode semantic normalization differs')
    require(dump(ascii_example,ascii_only=True).isascii(),'generated ASCII fixture contains non-ASCII characters')
    negative=tests(core,meta,example)
    print('M₂ ⊨ M₂: PASS; M₁ ⊨ M₂: PASS (2.0.0).')
    print(f'Base artefacts: {witnesses} root/named-concept witnesses checked; {negative} negative tests rejected.')
    print('RFC 5234 notation, ASCII aliases, POSIX ERE identifiers, YAML -> exact AJSON and guarded concepts pass.')
    print('Three M1 bridge kinds: ontology, computation, metaphysics; declared, not externally certified.')
    print('RDF/JSON-LD conversion, SHACL execution, OWL reasoning and SPARQL queries: NOT EXECUTED.')

if __name__=='__main__':
    try:main()
    except (M2Error,ABNFError,RecursionError,subprocess.SubprocessError,OSError) as exc:
        print('FAILED: '+str(exc),file=sys.stderr);sys.exit(1)
