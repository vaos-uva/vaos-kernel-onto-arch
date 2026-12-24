#!/usr/bin/env python3
"""Audit corrected M2/M1 core and explicitly retained historical source.

The previous partition's routes refer to its fixed Git revision, not to the
rewritten active prose. No natural-language semantic-equivalence proof is claimed.
"""
from pathlib import Path
from decimal import Decimal
import hashlib
import re
import subprocess
import sys
import copy
import yaml
from urllib.parse import unquote
from check_m2 import Core, M2Error, Loader, ajson_key, ajson_tree, dump, forbidden_extension, load, parse, require

ROOT=Path(__file__).resolve().parent

def sha(data):return hashlib.sha256(data).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def note(ref,commit):return git('notes','--ref='+ref,'show',commit)
def references(text):return text.split('## References\n\n',1)[1].split('\n## ',1)[0].split('<a id="S08"></a>',1)[0].strip()

def links(path):
    text=path.read_text(encoding='utf-8')
    for target in re.findall(r'\]\(([^)]+)\)',text):
        if target.startswith(('https:','http:','mailto:')):continue
        file,sep,anchor=unquote(target).partition('#')
        destination=path.parent/file if file else path
        require(destination.is_file(),'missing linked file '+file)
        if sep:require(f'id="{anchor}"' in destination.read_text(encoding='utf-8'),'missing linked anchor '+anchor)

def historical_value(blob):
    # Fixed, hash-audited Git snapshots can use legacy flow presentation.
    # Decode in memory only; never restore a prohibited filename to the tree.
    return ajson_tree(yaml.load(blob.decode('utf-8'),Loader=Loader))

def migrate_architecture(value):
    result=copy.deepcopy(value);spec=result['specification']
    spec['status']='historical_supplement_yaml_only'
    spec['structural_schema']='artifact-bundle.schema.yaml'
    spec['kernel_layer'].pop('model_json')
    spec['kernel_layer']['model_schema']='closed-model.schema.yaml'
    spec.pop('json_mirror');spec.pop('mirror_rule')
    spec['precedence']=[
      'Historical TRAL supplement only; the active M2/M1 meta-model takes precedence.',
      'Legacy grammar, YAML schemas and fixtures are checked by check_spec.py.',
      'The legacy four-port contract is not imposed on active M1 artefacts.'
    ]
    result['serialization'].pop('json')
    result['serialization']['yaml']['profile']='YAML_1_2_restricted_block_to_AJSON'
    result['serialization']['yaml']['numeric_lexemes']='AJSON_exact_finite_decimal_profile'
    result['serialization']['yaml']['rule']='Load block YAML to AJSON; quoted strings and date/legacy-boolean spellings are not coerced. Nat and Int carrier payloads remain quoted decimal strings.'
    result['staged_machine'].pop('mirrored_definition')
    return result

def extension_policy(paths):
    bad=[str(path) for path in paths if forbidden_extension(path)]
    require(not bad,'prohibited .json extension: '+', '.join(bad))

def unique_ajson(entries):
    seen={}
    for name,value in entries:
        key=ajson_key(value)
        require(key not in seen,'duplicate whole AJSON artefacts: '+str(seen.get(key))+' / '+str(name))
        seen[key]=name

def main():
    manifest=load('content-map.yaml')
    require(manifest['map_version']=='4.0.0','old preservation contract is still active')
    delivered=[p for p in ROOT.parent.rglob('*') if p.is_file() and '.git' not in p.relative_to(ROOT.parent).parts]
    extension_policy(delivered)
    for forbidden in ('probe.json','probe.JSON','probe.JsOn','probe.json.gz','probe.json.yaml','.json','.JSON.yaml'):
        try:extension_policy([Path(forbidden)])
        except M2Error:pass
        else:raise M2Error('extension-policy bypass '+forbidden)
    unique_ajson((str(path.relative_to(ROOT.parent)),load(path)) for path in delivered if path.suffix.lower() in ('.yaml','.yml'))
    for entries in ([('one',{'a':1}),('two',{'a':1})],[('one',{'a':1}),('two',{'a':Decimal('1.0')})]):
        try:unique_ajson(entries)
        except M2Error:pass
        else:raise M2Error('AJSON deduplication bypass')
    unique_ajson([('boolean',{'a':True}),('number',{'a':1})])
    title=manifest['title']
    main_path=ROOT/'../two_realm_ontology_revised_manuscript.md'
    current=main_path.read_text(encoding='utf-8')
    require(current.splitlines()[0]=='# '+title,'corrected title differs')
    require(manifest['levels']==['M2','M1'] and manifest['bridge_sources']=='M1','wrong core levels/source')
    require(manifest['bridge_kinds']==['ontology','computation','metaphysics'],'wrong bridge core')
    meta=load('m2.meta.yaml');example=load('m1.example.yaml');core=Core(meta)
    require(meta['title']==title,'meta-artefact and manuscript titles differ')
    require(meta['x-grammar']==(ROOT/'m2-language.abnf').read_text(encoding='ascii'),'ABNF mirror differs')
    require(meta['x-witness']==example,'M1 differs from the M2 witness')
    require(set(meta['$defs']['node']['properties']['x-bridges']['properties'])==set(manifest['bridge_kinds']),'schema bridge vocabulary differs')
    core.validate(meta);core.validate(example)
    ascii_example=core.normalized(example);core.validate(ascii_example)
    require(dump(ascii_example,ascii_only=True).isascii(),'derived ASCII fixture is not ASCII-safe')
    for name in manifest['active_documents']:
        path=ROOT/name;require(path.is_file(),'active document absent '+name);links(path)
        text=path.read_text(encoding='utf-8')
        require(text.count('```')%2==0,'unbalanced fences in '+name)
        require(not re.search(r'\\(?:\[|\]|\(|\)|Omega|Gamma|frac|mathrm|mathcal|begin|end|forall|vdash)',text),'LaTeX remains in '+name)
    for name in manifest['active_core']:require((ROOT/name).is_file(),'core file absent '+name)
    for name in manifest['semantic_resources']:load(name)
    prior=manifest['prior_core'];prior_note=note(prior['source_manuscript']['notes_ref'],prior['revision'])
    require(sha(prior_note)==prior['source_manuscript']['sha256_utf8'],'prior core manuscript differs')
    for old in prior['history_only_files']:
        require(bool(git('show',prior['revision']+':'+old)),'prior source is not recoverable '+old)
    history=manifest['historical_partition'];revision=history['revision']
    manuscript=history['source_manuscript']
    previous=note(manuscript['notes_ref'],manuscript['annotated_commit'])
    require(sha(previous)==manuscript['sha256_utf8'],'previous manuscript history differs')
    historical={name:(previous.decode('utf-8') if name.startswith('../') else git('show',revision+':'+name).decode('utf-8')) for name in history['documents']}
    oldmap_text=git('show',revision+':'+history['content_map_path']).decode('utf-8')
    oldmap=parse(oldmap_text)
    origin=manifest['earlier_unpartitioned_source'];origin_history=origin['history']
    original=note(origin_history['notes_ref'],origin_history['annotated_commit'])
    require(sha(original)==origin['sha256_utf8']==oldmap['source']['sha256_utf8'],'unpartitioned source bytes differ')
    source=original.decode('utf-8');source_lines=source.splitlines();covered=set();ids=set()
    for unit in oldmap['units']:
        require(unit['id'] not in ids,'duplicate historical unit');ids.add(unit['id'])
        first,last=unit['source_lines'];require(1<=first<=last<=len(source_lines),'bad historical line interval')
        indices=set(range(first,last+1));require(not covered&indices,'overlapping historical units');covered|=indices
        value='\n'.join(source_lines[first-1:last])
        require(sha(value.encode('utf-8'))==unit['source_sha256'],'historical unit bytes differ')
        require(bool(unit['destinations']),'historical unit has no route')
        for destination in unit['destinations']:
            filename,sep,anchor=destination.partition('#')
            body=oldmap_text if filename=='content-map.yaml' else historical[filename]
            if sep:require(f'id="{anchor}"' in body,'historical route anchor missing')
    require({i+1 for i,line in enumerate(source_lines) if line.strip()}<=covered,'historical source lines lost')
    require(len(ids)==history['source_units']==192,'historical unit count differs')
    blocks=re.findall(r'```[^\n]*\n.*?\n```',source,re.S)
    require(len(blocks)==len(oldmap['verbatim_fenced_blocks'])==history['verbatim_fenced_blocks']==22,'historical block count differs')
    for block,item in zip(blocks,oldmap['verbatim_fenced_blocks']):
        require(sha(block.encode('utf-8'))==item['source_sha256'],'historical block fingerprint differs')
        require(block in historical[item['exact_destination_document']],'historical symbolic block missing')
    original_refs=references(source)
    require(original_refs==references(previous.decode('utf-8'))==references(current),'reference entries changed')
    entries=[r.strip() for r in re.split(r'\n\s*\n',original_refs) if r.strip()]
    require(len(entries)==history['verbatim_references']==7,'reference count differs')
    require([sha(r.encode('utf-8')) for r in entries]==oldmap['reference_sha256'],'reference fingerprints differ')
    protected=manifest['historical_supplementary_artifact_sha256']
    require(protected==oldmap['protected_artifact_sha256'] and len(protected)==12,'historical supplementary inventory differs')
    for name,digest in protected.items():
        require(sha(git('show',history['revision']+':'+name))==digest,'historical supplementary bytes differ '+name)
    migration=manifest['yaml_migration'];baseline=migration['baseline_revision']
    for old,new in migration['schema_conversions'].items():
        require(historical_value(git('show',baseline+':'+old))==load(new),'schema conversion changed AJSON '+new)
    for old,new in migration['duplicate_mirrors'].items():
        original_value=historical_value(git('show',baseline+':'+old))
        expected=migrate_architecture(original_value) if new=='architecture.spec.yaml' else original_value
        require(expected==load(new),'YAML fixture migration differs '+new)
    for name in migration['unchanged_files']:
        require(sha((ROOT/name).read_bytes())==protected[name],'unchanged supplement differs '+name)
    for name,digest in manifest['deduplication']['history_only_files'].items():
        require(not (ROOT/name).exists(),'redundant file returned '+name)
        require(sha(git('show',baseline+':'+name))==digest,'removed source is not recoverable '+name)
    print('Active title, M2/M1 2.0 core, ABNF, ASCII aliases, three M1 ports and document links pass.')
    print('No .json extensions anywhere in the delivered tree; seven case/compound/hidden-name bypass tests rejected.')
    print('Whole-file AJSON duplicates rejected; two duplicate-value bypass tests pass.')
    print('Prior core manuscripts and superseded surface files remain recoverable from Git, not duplicate working files.')
    print('Historical preservation: 192 source units, 22 original fenced blocks, 7 unchanged references recovered.')
    print('All 12 original supplementary files verified in history; two schema conversions and three mirror migrations checked.')
    print('Previous prose/map retained at their declared Git revision; not represented as unchanged active prose.')

if __name__=='__main__':
    try:main()
    except (M2Error,KeyError,subprocess.CalledProcessError) as exc:
        print('FAILED: '+str(exc),file=sys.stderr);sys.exit(1)
