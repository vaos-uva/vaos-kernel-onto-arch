"""Small recognizer for this profile's nonrecursive RFC 5234 ABNF subset.

Supports rule references, concatenation, alternatives, repeats, ASCII quoted
case-insensitive terminals, and numeric octet values/ranges/sequences. No EBNF
translation. Incremental rules, groups/options/prose values and recursion are
not used by this profile and are rejected, not silently approximated.
"""
import re
from functools import lru_cache

class ABNFError(ValueError): pass

class ABNF:
    def __init__(self,text):
        self.rules={}
        # Normalize the stored CRLF file / YAML-normalized LF scalar for reading.
        text=text.replace('\r\n','\n')
        if not text.isascii() or any(ord(c)<32 and c not in '\n\t' for c in text):
            raise ABNFError('ABNF source is outside the ASCII/LF-or-CRLF profile')
        for raw in text.splitlines():
            if raw.startswith((' ','\t')) and raw.lstrip() and not raw.lstrip().startswith(';'):
                raise ABNFError('folded/indented rules are outside this flat profile')
            quoted=False;chars=[]
            for char in raw:
                if char=='"':quoted=not quoted
                if char==';' and not quoted:break
                chars.append(char)
            line=''.join(chars).strip()
            if not line:continue
            match=re.fullmatch(r'([A-Za-z][A-Za-z0-9-]*)[ \t]*=[ \t]*(.+)',line)
            if not match:raise ABNFError('unsupported ABNF rule form')
            name,body=match.groups();name=name.lower()
            if name in self.rules:raise ABNFError('duplicate ABNF rule')
            tokens=[];pos=0
            token=re.compile(r'[ \t]+|"[\x20-\x21\x23-\x7e]*"|%[xbd][0-9A-Fa-f]+(?:[.-][0-9A-Fa-f]+)*|(?:[0-9]*\*[0-9]*|[0-9]+)|[A-Za-z][A-Za-z0-9-]*|/',re.I)
            while pos<len(body):
                m=token.match(body,pos)
                if not m:raise ABNFError('unsupported ABNF syntax at '+body[pos:pos+20])
                value=m.group();pos=m.end()
                if not value.isspace():tokens.append((value,m.start(),m.end()))
            alternatives=[];sequence=[];i=0;previous_end=0
            while i<len(tokens):
                t,start,end=tokens[i];i+=1
                if t=='/':
                    if not sequence:raise ABNFError('empty ABNF alternative')
                    alternatives.append(tuple(sequence));sequence=[];continue
                if sequence and start==previous_end:raise ABNFError('concatenation requires whitespace')
                lo=hi=1
                if t[0].isdigit() or t.startswith('*'):
                    if '*' in t:
                        a,b=t.split('*');lo=int(a or 0);hi=int(b) if b else None
                    else:lo=hi=int(t)
                    if i==len(tokens):raise ABNFError('repeat lacks an element')
                    t,start,next_end=tokens[i];i+=1
                    if start!=end:raise ABNFError('repeat prefix must adjoin its element')
                    end=next_end
                    if hi is not None and hi<lo:raise ABNFError('invalid repeat bounds')
                if t.startswith('"'):element=('literal',t[1:-1].encode('ascii'),True)
                elif t.startswith('%'):
                    base={'x':16,'b':2,'d':10}[t[1].lower()];value=t[2:]
                    try:
                        if '-' in value:
                            if '.' in value or value.count('-')!=1:raise ValueError()
                            a,b=(int(v,base) for v in value.split('-'))
                            if not 0<=a<=b<=255:raise ValueError()
                            element=('range',a,b)
                        else:
                            values=[int(v,base) for v in value.split('.')]
                            if any(not 0<=v<=255 for v in values):raise ValueError()
                            element=('literal',bytes(values),False)
                    except ValueError as exc:raise ABNFError('invalid numeric octet terminal') from exc
                elif re.fullmatch(r'[A-Za-z][A-Za-z0-9-]*',t):element=('ref',t.lower())
                else:raise ABNFError('unsupported ABNF element')
                sequence.append((lo,hi,element));previous_end=end
            if not sequence:raise ABNFError('empty ABNF expression')
            alternatives.append(tuple(sequence));self.rules[name]=tuple(alternatives)
        if not self.rules:raise ABNFError('empty ABNF grammar')
        grey=set();black=set()
        def visit(name):
            if name not in self.rules:raise ABNFError('undefined ABNF rule '+name)
            if name in grey:raise ABNFError('recursive ABNF is outside this lexical profile')
            if name in black:return
            grey.add(name)
            for seq in self.rules[name]:
                for lo,hi,e in seq:
                    if e[0]=='ref':visit(e[1])
            grey.remove(name);black.add(name)
        for name in self.rules:visit(name)
    def accepts(self,rule,text):
        data=text.encode('utf-8') if isinstance(text,str) else text
        @lru_cache(None)
        def match(name,pos):
            endings=set()
            for seq in self.rules[name]:
                positions={pos}
                for lo,hi,e in seq:
                    result=set()
                    for start in positions:
                        current={start}
                        if lo==0:result.add(start)
                        limit=hi if hi is not None else len(data)+1
                        # Bound exact repeats too: consuming sequences cannot exceed
                        # the input; zero-width repeats are stopped at a fixed point.
                        for count in range(1,limit+1):
                            nxt=set()
                            for p in current:
                                if e[0]=='ref':nxt.update(match(e[1],p))
                                elif e[0]=='range':
                                    if p<len(data) and e[1]<=data[p]<=e[2]:nxt.add(p+1)
                                else:
                                    literal=e[1];part=data[p:p+len(literal)]
                                    matched=part.lower()==literal.lower() if e[2] else part==literal
                                    if matched:nxt.add(p+len(literal))
                            if count>=lo:result.update(nxt)
                            if not nxt:break
                            if nxt==current:
                                if hi is None or hi>=lo:result.update(nxt)
                                break
                            current=nxt
                    positions=result
                    if not positions:break
                endings.update(positions)
            return frozenset(endings)
        return len(data) in match(rule.lower(),0)
