#!/usr/bin/env python3
"""AJSON envelope/projection checks, not JSON-LD, RDF, SHACL or OWL execution."""
import copy
import sys
from check_m2 import Core, M2Error, Validator, accepts, load, require

CONTEXT_ID='urn:two-layer:context:2.0.0'

def resolve_context(reference,meta):
    """Explicit local catalog only; no URL/file fallback or JSON-LD expansion."""
    catalog={CONTEXT_ID:meta['x-stack']['semantic']['context']}
    require(isinstance(reference,str) and reference in catalog,'context is outside the offline catalog')
    return load(catalog[reference])['@context']

def project(doc):
    """Metadata projection with the complete original AJSON under @json.

    This does not certify arbitrary target IRIs or perform graph conversion.
    """
    return {
      '@id':doc['$id'],
      '@type':['tl:MetaModel' if doc['x-layer']=='M2' else 'tl:Artefact','prov:Entity'],
      'name':doc['x-name'],'layer':doc['x-layer'],'notation':doc['x-notation'],
      'meta':doc['x-meta'],'payload':copy.deepcopy(doc),
      'bridges':[
        {'@id':doc['$id']+':bridge:'+kind,'@type':['tl:Bridge'],
         'kind':kind,**copy.deepcopy(value)}
        for kind,value in doc.get('x-bridges',{}).items()
      ]
    }

def view(meta,example):
    return {'@context':CONTEXT_ID,'@graph':[project(meta),project(example)]}

def validate_projection(value,documents):
    roots=value['@graph']
    identifiers=[n['@id'] for n in roots]+[b['@id'] for n in roots for b in n['bridges']]
    require(len(identifiers)==len(set(identifiers)),'duplicate projected node identity')
    require(value=={'@context':CONTEXT_ID,'@graph':[project(d) for d in documents]},'projection differs from original AJSON documents')

def main():
    meta=load('m2.meta.yaml');example=load('m1.example.yaml');core=Core(meta)
    core.validate(meta);core.validate(example)
    context=resolve_context(CONTEXT_ID,meta)
    require(context['payload']=={'@id':'tl:payload','@type':'@json'},'payload mapping is not opaque AJSON')
    require(context['wasDerivedFrom']['@id']=='prov:wasDerivedFrom','PROV-O mapping absent')
    for filename in ('semantic-shapes.yaml','semantic-ontology.yaml'):
        resource=load(filename)
        require(resource['@context']==CONTEXT_ID and isinstance(resource['@graph'],list),'resource AJSON envelope differs')
        require(resolve_context(resource['@context'],meta)==context,'shared context differs')
    shapes=load('semantic-shapes.yaml')['@graph']
    require({t['@id'] for t in shapes[0]['sh:targetClass']}=={'tl:MetaModel','tl:Artefact'},'M2/M1 graph targets absent')
    require(shapes[1]['sh:targetClass']=={'@id':'tl:Bridge'},'bridge graph target absent')
    require('sh:or' in shapes[0],'class/layer correlation absent from declared shapes')
    ontology=load('semantic-ontology.yaml')['@graph']
    require({'tl:MetaModel','tl:Artefact','tl:Bridge'}<={n['@id'] for n in ontology if n['@type']=='owl:Class'},'ontology classes absent')
    schema=load('semantic-envelope.schema.yaml');core.validate(schema)
    witness=schema['x-witness'];minimal_model=witness['@graph'][0]['payload']
    core.validate(minimal_model);validate_projection(witness,[minimal_model])
    actual=view(meta,example);validator=Validator(schema)
    accepts(validator,actual,'semantic AJSON envelope failed')
    validate_projection(actual,[meta,example])
    rejected=0
    for mutate in (
      lambda d:d.pop('@context'),
      lambda d:d.update(unknown=True),
      lambda d:d['@graph'][1].update(layer='M3'),
      lambda d:d['@graph'][1].update(payload='printable body'),
      lambda d:d['@graph'][1]['bridges'][0].update(kind='empirical'),
      lambda d:d['@graph'][1]['bridges'][0].update(status='proved'),
      lambda d:d['@graph'][1].update({'@type':['tl:MetaModel','prov:Entity']}),
      lambda d:d['@graph'][0].update({'@type':['tl:Artefact','prov:Entity']}),
      lambda d:d['@graph'][1].update({'@type':['tl:Artefact']}),
      lambda d:d['@graph'][1].update({'@type':['prov:Entity','prov:Entity']}),
      lambda d:d.update({'@context':context}),
      lambda d:d.update({'@context':'urn:unknown:context'})
    ):
        bad=copy.deepcopy(actual);mutate(bad)
        require(not validator.is_valid(bad),'malformed AJSON envelope accepted');rejected+=1
    projection_rejected=0
    for mutate in (
      lambda d:d['@graph'][1]['payload']['x-witness'].update(left='changed'),
      lambda d:d['@graph'][1].update(name='Wrong'),
      lambda d:d['@graph'][1].update({'@id':d['@graph'][0]['@id']})
    ):
        bad=copy.deepcopy(actual);mutate(bad)
        require(validator.is_valid(bad),'projection test should be structurally admissible')
        try:validate_projection(bad,[meta,example])
        except M2Error:projection_rejected+=1
        else:raise M2Error('inconsistent source/projection relation accepted')
    for reference in ('https://invalid.example/context','file:///etc/passwd','urn:unknown:context'):
        try:resolve_context(reference,meta)
        except M2Error:pass
        else:raise M2Error('off-catalog context reference accepted')
    # Type-array order is not an RDF list requirement: both AJSON orders work.
    reordered=copy.deepcopy(actual);reordered['@graph'][1]['@type'].reverse()
    require(validator.is_valid(reordered),'envelope imposed an unintended class-array order')
    print(f'Semantic AJSON profile PASS: {rejected} malformed envelopes, {projection_rejected} inconsistent projections and 3 off-catalog contexts rejected.')
    print('One context source; views derived in memory; minimal envelope witness also satisfies M2.')
    print('NOT EXECUTED: JSON-LD expansion/to-RDF, RDF graph checks, SHACL, OWL inference, SPARQL, provenance verification.')

if __name__=='__main__':
    try:main()
    except (M2Error,KeyError,TypeError) as exc:
        print('FAILED: '+str(exc),file=sys.stderr);sys.exit(1)
