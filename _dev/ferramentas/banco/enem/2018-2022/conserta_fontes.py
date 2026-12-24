"""Provas de 2021 (e 2018-2022 em geral): ToUnicode incompleto; glifos '/gNN' (NN = índice na Arial). Refaz o ToUnicode.
Referência: contorno dos glifos com nome (A, a, eacute...) em todas as fontes Arial de todas as provas."""
import pymupdf as f,io,re,glob,sys,json,collections
from fontTools.cffLib import CFFFontSet
from fontTools.pens.recordingPen import RecordingPen
from fontTools.agl import toUnicode
from fontTools.ttLib.standardGlyphOrder import standardGlyphOrder as MAC
def fam(n): 
    n=n.split('+')[-1]; return n
def glyphs(d,xref):
    fd=d.xref_get_key(xref,'FontDescriptor')
    if fd[0]!='xref': return {}
    k=d.xref_get_key(int(fd[1].split()[0]),'FontFile3')
    if k[0]!='xref': return {}
    b=d.xref_stream(int(k[1].split()[0]))
    try: c=CFFFontSet();c.decompile(io.BytesIO(b),None)
    except Exception as e: return {}
    out={}
    try: t=c[0];cs=t.CharStrings
    except Exception: return {}
    for n in cs.keys():
        p=RecordingPen()
        try: cs[n].draw(p)
        except Exception: continue
        pts=[tuple(round(v/4) for v in q) for op,a in p.value for q in a]
        out[n]=(json.dumps(pts),pts)
    return out
def fontes(d):
    s={}
    for p in d:
        for x in p.get_fonts():
            if x[2]=='Type1' and x[0] not in s: s[x[0]]=x[3]
    return s
def near(a,b): return len(a)==len(b) and all(abs(p[0]-q[0])<=1 and abs(p[1]-q[1])<=1 for p,q in zip(a,b))
REF=collections.defaultdict(dict)
files=sorted(glob.glob('src/*.pdf'))
cache={}
for fn in files:
    if 'D2020' in fn: continue
    d=f.open(fn)
    for x,n in fontes(d).items():
        g=glyphs(d,x);cache[(fn,x)]=(n,g)
        for k,(sig,pts) in g.items():
            if re.fullmatch(r'g\d+|\.notdef|uni.*|cid.*',k): continue
            u=toUnicode(k)
            if u and pts: REF[fam(n)].setdefault(k,(u,pts))
print({k:len(v) for k,v in REF.items()})
if __name__=='__main__':
    res=collections.defaultdict(set)
    for (fn,x),(n,g) in cache.items():
        for k,(sig,pts) in g.items():
            m=re.fullmatch(r'g(\d+)',k)
            if not m: continue
            i=int(m.group(1));cands={u for kk,(u,q) in REF[fam(n)].items() if near(pts,q)} if pts else {' '}
            mac=toUnicode(MAC[i]) if i<258 else None
            res[(fam(n),i)].add((tuple(sorted(cands)),mac,len(pts)))
    ok=0;amb=[]
    for k,v in sorted(res.items()):
        a=[x for x in v if x[0]]
        if a and all(x[1] in x[0] for x in a): ok+=1
        else: amb.append((k,sorted(v,key=str)))
    if "go" not in sys.argv: print('contorno=ordem Arial:',ok,'outros:',len(amb))
    if "go" not in sys.argv: [print(a) for a in amb]
EXP={'ArialMT':{181:'‘',182:'’',191:'ﬁ',192:'ﬂ',210:'Ú',237:'−',307:'φ',314:'→',540:'λ',3433:'8',3437:'2',3438:'3',4231:'ﬀ',3032:' '},'Arial-BoldMT':{191:'ﬁ',240:'²'},
'Arial-ItalicMT':{191:'ﬁ',408:'Ĉ',975:'ℰ',2476:'ℰ',2288:' '},'Arial':{1:'O'},'Cambria':{543:'Δ'},'CambriaMath':{521:'∙',543:'Δ',882:'0',885:'3',1488:'∈',1828:'B',1859:'g',2029:'υ',3397:'+',3398:'−',3404:'='},
'SymbolMT':{33:'>',38:'Χ',39:'Δ',58:'Ω',62:'[',64:']',84:'θ',90:'ω',94:'{',95:'|',96:'}',100:'≤',103:'ƒ',111:'→',113:'°',114:'±',116:'≥',117:'×',120:'•',143:'∈',152:'⋅',167:'⎛',168:'⎜',169:'⎝',173:'⎧',174:'⎨',175:'⎩',183:'⎞',184:'⎟',185:'⎠'}}
def uni(fa,k,pts):
    m=re.fullmatch(r'g(\d+)',k)
    if not m: return toUnicode(k) or None
    i=int(m.group(1))
    if i in EXP.get(fa,{}): return EXP[fa][i]
    if not pts: return ' '
    c={u for kk,(u,q) in REF[fa].items() if near(pts,q)}
    if c: return MACU(i) if MACU(i) in c else sorted(c)[0]
    if fa.startswith('Arial') and i<258: return MACU(i+1) if i>=172 else MACU(i)
    if fa.startswith('Symbol') and i<=97: return chr(i+29)
    print('SEM MAPA',fa,k); return '\ufffd'
def MACU(i): return toUnicode(MAC[i]) if i<258 else None
def conserta(fn):
    d=f.open(fn);nf=0
    for x,n in fontes(d).items():
        e=d.xref_get_key(x,'Encoding')
        if e[0]!='xref': continue
        obj=d.xref_object(int(e[1].split()[0]))
        if not re.search(r'/g\d+\b',obj): continue
        _,g=cache.get((fn,x),(n,{}))
        code=0;M={}
        for t in re.findall(r'/([^\s/\[\]<>]+)|(\d+)',obj[obj.index('/Differences')+12:]):
            if t[1]: code=int(t[1]);continue
            u=uni(fam(n),t[0],g.get(t[0],('',[]))[1])
            if u: M[code]=u
            code+=1
        L=[f'<{c:02x}> <{u.encode("utf-16-be").hex()}>' for c,u in sorted(M.items())]
        cm='/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CMapName /X def /CMapType 2 def\n1 begincodespacerange <00> <ff> endcodespacerange\n'
        for i in range(0,len(L),90): cm+=f'{len(L[i:i+90])} beginbfchar\n'+'\n'.join(L[i:i+90])+'\nendbfchar\n'
        cm+='endcmap CMapName currentdict /CMap defineresource pop end end'
        nx=d.get_new_xref();d.update_object(nx,'<<>>');d.update_stream(nx,cm.encode());d.xref_set_key(x,'ToUnicode',f'{nx} 0 R');nf+=1
    if nf: d.save(fn+'.new');d.close();import os;os.replace(fn+'.new',fn)
    print(fn,nf,'fontes corrigidas')
if __name__=='__main__' and 'go' in sys.argv:
    for fn in files: conserta(fn)
