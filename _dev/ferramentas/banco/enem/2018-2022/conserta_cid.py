"""Fontes Type0 'Nome-Identity-H' não embutidas e sem ToUnicode (2018 2º dia e outras): o código é o índice do glifo na fonte TrueType. Cria o ToUnicode."""
import sys;A=sys.argv;sys.argv=['x','go'];sys.path.insert(0,'tools')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import conserta_fontes as C
import pymupdf as f,glob,os
def m(base,i):
    b=base.replace('-Identity-H','')
    if 'Symbol' in b:
        return C.EXP['SymbolMT'].get(i) or (C.SYM.get(i) if hasattr(C,'SYM') else None) or (chr(i+29) if i<=97 else None)
    e=C.EXP['ArialMT'].get(i)
    if i>=258: return e
    return e or (C.MACU(i+1) if i>=172 else C.MACU(i))
for fn in sorted(glob.glob('src/*.pdf')):
    d=f.open(fn);S=set();k=0
    for p in d:
        for x in p.get_fonts():
            if x[2]=='Type0' and x[0] not in S:
                S.add(x[0])
                if d.xref_get_key(x[0],'ToUnicode')[0]!='null' : continue
                if not x[3].endswith('Identity-H'): print(fn,'?',x);continue
                L=[(i,m(x[3],i)) for i in range(3,4300)]
                L=[f'<{i:04x}> <{u.encode("utf-16-be").hex()}>' for i,u in L if u]
                cm='/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CMapName /X def /CMapType 2 def\n1 begincodespacerange <0000> <ffff> endcodespacerange\n'
                for i in range(0,len(L),90): cm+=f'{len(L[i:i+90])} beginbfchar\n'+'\n'.join(L[i:i+90])+'\nendbfchar\n'
                cm+='endcmap CMapName currentdict /CMap defineresource pop end end'
                nx=d.get_new_xref();d.update_object(nx,'<<>>');d.update_stream(nx,cm.encode());d.xref_set_key(x[0],'ToUnicode',f'{nx} 0 R');k+=1;print(fn,x[3])
    if k: d.save(fn+'.new');d.close();os.replace(fn+'.new',fn)
