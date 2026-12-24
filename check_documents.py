#!/usr/bin/env python3
"""Audit the manuscript partition; does not prove natural-language equivalence.

Reads the committed source note, content map, current documents, and protected
artifacts. Produces only a console summary; writes no files and makes no network calls.
"""
from pathlib import Path
import hashlib
import re
import subprocess
import sys
from urllib.parse import unquote
from check_spec import load, check, parse_text
from check_model import Lark, Lower, collect

ROOT=Path(__file__).resolve().parent

def digest(data):
    return hashlib.sha256(data).hexdigest()

def text_digest(text):
    return digest(text.encode('utf-8'))

def validate_links(path):
    text=path.read_text(encoding='utf-8')
    for target in re.findall(r'\]\(([^)]+)\)',text):
        if target.startswith(('http:','https:','mailto:')): continue
        target=unquote(target)
        filename,sep,anchor=target.partition('#')
        dest=(path.parent/filename) if filename else path
        check(dest.is_file(),'Missing local link target: '+str(dest))
        if sep:
            value=dest.read_text(encoding='utf-8')
            check(f'id="{anchor}"' in value,'Missing explicit anchor '+anchor+' in '+str(dest))

def main():
    manifest=load(ROOT/'content-map.yaml')
    history=manifest['source']['history']
    source_bytes=subprocess.check_output(['git','notes','--ref='+history['notes_ref'],'show',history['annotated_commit']],cwd=ROOT)
    check(digest(source_bytes)==manifest['source']['sha256_utf8'],'Source history does not match the recorded source bytes')
    source=source_bytes.decode('utf-8')
    source_lines=source.splitlines()
    docs={item['path']:(ROOT/item['path']).read_text(encoding='utf-8') for item in manifest['documents']}
    units=manifest['units']
    ids=[u['id'] for u in units]
    check(len(ids)==len(set(ids)),'Duplicate content unit identifiers')
    covered=set();units_by_id={u['id']:u for u in units}
    for u in units:
        first,last=u['source_lines']
        check(1<=first<=last<=len(source_lines),'Invalid source line interval')
        indexes=set(range(first,last+1))
        check(not covered&indexes,'Overlapping source content intervals')
        covered|=indexes
        content='\n'.join(source_lines[first-1:last])
        check(text_digest(content)==u['source_sha256'],'Changed source unit '+u['id'])
        check(bool(u['destinations']),'Unrouted source unit '+u['id'])
        for link in u['destinations']:
            file,sep,anchor=link.partition('#')
            dest=ROOT/file
            check(dest.is_file(),'Missing routed document '+file)
            if sep: check(f'id="{anchor}"' in dest.read_text(encoding='utf-8'),'Missing routed anchor '+link)
    nonblank={i+1 for i,line in enumerate(source_lines) if line.strip()}
    check(nonblank<=covered,'Uncovered nonblank source lines')
    check(len(nonblank)==manifest['source']['nonblank_line_count'],'Source line count differs')
    mapped_fences=manifest['verbatim_fenced_blocks']
    source_fences=re.findall(r'```[^\n]*\n.*?\n```',source,re.S)
    check(len(mapped_fences)==len(source_fences)==22,'Original fenced-block coverage differs')
    for item,original in zip(mapped_fences,source_fences):
        u=units_by_id[item['source_unit']]
        check(u['kind']=='fenced_block','Fence points to a non-fence source unit')
        first,last=u['source_lines']
        check('\n'.join(source_lines[first-1:last])==original,'Fence inventory order/content differs')
        check(text_digest(original)==item['source_sha256'],'Fence fingerprint differs')
        check(original in docs[item['exact_destination_document']],'Original symbolic block was altered or removed')
    source_refs=source.split('## References\n\n',1)[1].split('\n## Appendix A.',1)[0].strip()
    scientific=docs['../two_realm_ontology_revised_manuscript.md']
    current_refs=scientific.split('## References\n\n',1)[1].split('<a id="S08"></a>',1)[0].strip()
    check(source_refs==current_refs,'Bibliography was altered')
    refs=[x.strip() for x in re.split(r'\n\s*\n',source_refs) if x.strip()]
    check(len(refs)==7 and [text_digest(r) for r in refs]==manifest['reference_sha256'],'Reference fingerprint mismatch')
    for filename,expected in manifest['protected_artifact_sha256'].items():
        check(digest((ROOT/filename).read_bytes())==expected,'Protected machine-readable/source/checker file changed: '+filename)
    check(len(manifest['protected_artifact_sha256'])==12,'Protected artifact inventory differs')
    for filename,text in docs.items():
        check(text.count('```')%2==0,'Unbalanced fences in '+filename)
        check(not re.search(r'\\(?:\[|\]|\(|\)|Omega|Gamma|frac|tag|mathrm|mathcal|begin|end|forall|vdash)',text),'LaTeX remains in '+filename)
        validate_links(ROOT/filename)
    validate_links(ROOT/'README.md')
    implementation=docs['implementation.md']
    publication=re.search(r'```yaml\n(id: publish\n.*?)\n```',implementation,re.S).group(1)
    model=load(ROOT/'closed-model.json')
    check(parse_text(publication,'yaml')==next(t for t in model['computation']['transitions'] if t['id']=='publish'),'Relocated publication record differs from the machine contract')
    template_source=re.search(r'```text\n(Ω‡ Vector@1\.0\.0.*?\n})\n```',implementation,re.S).group(1)
    parser=Lark((ROOT/'symbolic-language.ebnf').read_text(encoding='utf-8'),parser='lalr',start='start',maybe_placeholders=False)
    template_tree=Lower().transform(parser.parse(template_source))
    template=next(a for a in load(ROOT/'vector.bundle.json')['artifacts'] if a['kind']=='Ω‡')
    for entry,field in [('derived','derived'),('predicate','predicates')]:
        actual=[{k:v for k,v in d.items() if k!='entry'} for d in collect(template_tree,entry)]
        check(actual==template[field],'Relocated vector source differs from candidate ASTs')
    kernel=docs['formal-kernel.md']
    for concrete in ['Float64','F64StrictV1','Python','Lark','check_spec.py','jsonschema']:
        check(concrete not in kernel,'Concrete implementation leaked into abstract kernel: '+concrete)
    check(scientific.splitlines()[0]==source.splitlines()[0],'Manuscript title changed')
    counts=manifest['narrative_word_counts']
    check(counts['original']==len(source.split()),'Original word count mismatch')
    for file,text in docs.items(): check(len(text.split())==counts['current_documents'][file],'Current word count mismatch: '+file)
    check(sum(counts['current_documents'].values())==counts['current_total'],'Total word count mismatch')
    check(counts['current_total']<counts['original'],'Separated scientific documents are not more compact')
    print(f'{len(units)} original content units routed; all nonblank source lines inventoried.')
    print('22 original fenced blocks and 7 reference entries retained verbatim; 12 protected files unchanged.')
    print('Exact pre-edit source recoverable from committed Git-note history; links, anchors, Unicode, and abstract-kernel boundary pass.')
    print(f"Scientific document: {counts['original']} → {counts['current_documents']['../two_realm_ontology_revised_manuscript.md']} words ({counts['scientific_reduction_percent']}% shorter).")
    print(f"Four-document total: {counts['current_total']} words ({counts['combined_reduction_percent']}% shorter than the original).")
    print('These are coverage/integrity checks, not a proof of natural-language semantic equivalence.')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print('FAILED: '+str(exc),file=sys.stderr)
        sys.exit(1)
