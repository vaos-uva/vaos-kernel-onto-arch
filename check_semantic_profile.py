#!/usr/bin/env python3
"""Check the AJSON envelope/projection, not JSON-LD, RDF, SHACL or OWL execution."""
import copy
import sys
from check_m2 import Core, M2Error, Validator, accepts, load, require

def project(doc):
    """Explicit metadata projection; original AJSON remains an @json payload.

    ID expansion, RDF conversion and graph constraints belong to a qualified
    semantic processor. This function does not certify arbitrary target IRIs.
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

def view(meta,example,context):
    return {'@context':copy.deepcopy(context),'@graph':[project(meta),project(example)]}

def main():
    meta=load('m2.meta.yaml');example=load('m1.example.yaml');core=Core(meta)
    context=load('semantic-context.yaml')['@context']
    require(context['payload']=={'@id':'tl:payload','@type':'@json'},'payload mapping is not opaque AJSON')
    require(context['wasDerivedFrom']['@id']=='prov:wasDerivedFrom','PROV-O mapping absent')
    for filename in ('semantic-shapes.yaml','semantic-ontology.yaml'):
        resource=load(filename)
        require(resource['@context']==context and isinstance(resource['@graph'],list),'resource AJSON envelope differs')
    shapes=load('semantic-shapes.yaml')['@graph']
    targets=shapes[0]['sh:targetClass']
    require({t['@id'] for t in targets}=={'tl:MetaModel','tl:Artefact'},'M2/M1 graph targets are absent')
    require(shapes[1]['sh:targetClass']=={'@id':'tl:Bridge'},'bridge graph target absent')
    ontology=load('semantic-ontology.yaml')['@graph']
    require({'tl:MetaModel','tl:Artefact','tl:Bridge'}<={n['@id'] for n in ontology if n['@type']=='owl:Class'},'ontology classes absent')
    schema=load('semantic-envelope.schema.yaml');core.validate(schema)
    actual=load('semantic-view.yaml');expected=view(meta,example,context)
    require(actual==expected,'stored semantic view differs from explicit projection')
    validator=Validator(schema);accepts(validator,actual,'semantic AJSON envelope failed')
    require([n['payload'] for n in actual['@graph']]==[meta,example],'projection lost original AJSON')
    rejected=0
    for mutate in (
      lambda d:d.pop('@context'),
      lambda d:d.update(unknown=True),
      lambda d:d['@graph'][1].update(layer='M3'),
      lambda d:d['@graph'][1].update(payload='printable body'),
      lambda d:d['@graph'][1]['bridges'][0].update(kind='empirical'),
      lambda d:d['@graph'][1]['bridges'][0].update(status='proved')
    ):
        bad=copy.deepcopy(actual);mutate(bad)
        require(not validator.is_valid(bad),'malformed AJSON envelope accepted');rejected+=1
    print(f'Semantic profile: YAML/AJSON resources, explicit lossless payload projection and envelope schema PASS; {rejected} malformed envelopes rejected.')
    print('Semantic-envelope schema also satisfies M2; this is structural validation only.')
    print('NOT EXECUTED: JSON-LD expansion/to-RDF, RDF graph checks, SHACL, OWL inference, SPARQL, provenance verification.')

if __name__=='__main__':
    try:main()
    except (M2Error,KeyError,TypeError) as exc:
        print('FAILED: '+str(exc),file=sys.stderr);sys.exit(1)
