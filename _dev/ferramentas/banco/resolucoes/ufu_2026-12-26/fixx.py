"""Correções de FORMATAÇÃO de enunciados (26/12/2026), conferidas com a prova original."""
import json,re
X=json.load(open('/home/claude/re2/work/qx.json'))
PR=r'<w:p[ >].*?</w:p>';RR=r'<w:r>.*?</w:r>';out={}
def ps(i):return re.findall(PR,X[i]['x'],re.S)
def par(rs,left=0,after=0,first=0,jc='left'):
    return f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="{after}"/><w:ind w:left="{left}" w:firstLine="{first}"/><w:jc w:val="{jc}"/></w:pPr>{"".join(rs)}</w:p>'
def sub(i,p,novos):
    x=out.get(i,X[i]['x']);velho=''.join(p);assert x.count(velho)==1,i;out[i]=x.replace(velho,''.join(novos))
def poema(i,a,b,rec={},fim=(),left=567):
    p=ps(i)[a:b];rs=[r for q in p for r in re.findall(RR,q,re.S)];n=len(rs)
    sub(i,p,[par([r],left+rec.get(k,0),200 if k in fim else 120 if k==n-1 else 0) for k,r in enumerate(rs)]);return n
print(poema('2019-2D1_46',1,16,{3:2600,10:3400,12:2700,16:2300},(),0))
print(poema('2023-2_63',1,12,{},(3,7),2800))
print(poema('2026-2_12',0,4)); print(poema('2026-2_15',0,6,{},(3,)))
# 2024-2_61: versos das alternativas, um por linha
p=ps('2024-2_61');novos=[]
grupos=[];
for q in p[1:-1]:
    if re.search(r'>[A-D]\)<',q):grupos.append([q])
    else:grupos[-1].append(q)
for g in grupos:
    rs=[r for q in g for r in re.findall(RR,q,re.S)];cab=re.match(r'<w:p>.*?</w:pPr>',g[0],re.S).group(0).replace('w:after="90"','w:after="0"')
    novos.append(cab+''.join(rs[:3])+'</w:p>');novos+=[par([r],397,120 if k==len(rs[3:])-1 else 0) for k,r in enumerate(rs[3:])]
sub('2024-2_61',p[1:-1],novos)
def tr(i,a,b,n=1):
    x=out.get(i,X[i]['x']);assert x.count(a)==n,(i,a,x.count(a));out[i]=x.replace(a,b)
tr('2018-2D2_17','era mantido, construções de valor histórico. visando à preservação das','era mantido, visando à preservação das construções de valor histórico.')
tr('2024-2_83',' uma definição de nepotismo. ','')
tr('2015-2D2_20','<w:vertAlign w:val="subscript"/>','',2)
tr('2018-2D2_27_esp','<w:vertAlign w:val="superscript"/>','<w:vertAlign w:val="subscript"/>',2)
def quebra(i,ini):
    p0=ps(i)[0];rs=re.findall(RR,p0,re.S);pp=re.search(r'<w:pPr>.*?</w:pPr>',p0,re.S).group(0);g=[[]]
    for r in rs:
        if any(s in r for s in ini):g.append([])
        g[-1].append(r)
    assert len(g)==len(ini)+1;sub(i,[p0],['<w:p>'+pp+''.join(q)+'</w:p>' for q in g])
quebra('2025-2_51',['>O medo de Katie']);quebra('2025-2_54',['>Em geral, são comboios','>Como um todo, a malha','>Reestabelecer'])
p=ps('2024-2_85');rs=re.findall(RR,p[0],re.S);k=[n for n,r in enumerate(rs) if '>SARTI' in r][0];sz=lambda r:re.sub(r'(w:szCs|w:sz) w:val="17"',r'\1 w:val="21"',r)
fim=re.findall(RR,p[1],re.S)[-1].replace('>20, p. 80','>v. 20, p. 80');fim=re.sub(r'(w:szCs|w:sz) w:val="21"',r'\1 w:val="17"',fim)
sub('2024-2_85',p[:2],['<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="100"/><w:ind w:firstLine="567"/><w:jc w:val="both"/></w:pPr>'+''.join(map(sz,rs[:k]))+'</w:p>',re.search(r'<w:p>.*?</w:pPr>',p[0],re.S).group(0)+''.join(rs[k:])+fim+'</w:p>'])
json.dump(out,open('/home/claude/re2/work/x_novo.json','w'),ensure_ascii=False);print(list(out))
