"""Junta as resoluções aprovadas (work/aprovadas.json = lista de ids) nos pacotes docx e gera out/.
Saída: out/docx/<b>.json (pacote inteiro com o campo r) e out/resolvidas.json (todos os ids com resolução, incluindo os já publicados)."""
import json,glob,os,sys
sys.path.insert(0,'/home/claude/res/work')
from rlib import build, blocos
B='/home/claude/res'
D=json.load(open('/mnt/user-data/uploads/Downloads/ufu_banco_resol.json'))
S=json.load(open(f'{B}/work/sel.json'))
R={}
for f in sorted(glob.glob(f'{B}/rev/res/res_*.json')): R.update(json.load(open(f)))
ap=json.load(open(f'{B}/work/aprovadas.json'))
prev=json.load(open(f'{B}/work/resolvidas_prev.json')) if os.path.exists(f'{B}/work/resolvidas_prev.json') else []
os.makedirs(f'{B}/out/docx',exist_ok=True)
pk={}
for i in ap:
    b=S[i]['b']; pk.setdefault(b,D['pk'][b])
    assert R[i]['resp']==S[i]['g'] and R[i]['r']
    pk[b][i]['r']=build(blocos(R[i]))
# correções de enunciado apontadas pela auditoria (14/12/2026)
import mathx
def fixx(i,old,new):
    b=S[i]['b']; pk.setdefault(b,D['pk'][b]); x=pk[b][i]['x']; assert x.count(old)==1,(i,old); pk[b][i]['x']=x.replace(old,new)
fixx('2016-2D2_44','<w:b/><w:sz w:val="16"/><w:szCs w:val="16"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">\\it{Welcome to the International Union of Pure and Applied Chemistry}','<w:b/><w:i/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">Welcome to the International Union of Pure and Applied Chemistry')
fixx('2016-2D2_38','representado pelo segmento , em dois','representado pelo segmento </w:t></w:r>'+mathx.omml(r'\overline{AD}')+'<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr><w:t xml:space="preserve">, em dois')
for b,v in pk.items(): json.dump(v,open(f'{B}/out/docx/{b}.json','w'),ensure_ascii=False,separators=(',',':'))
todos=sorted(set(prev)|set(ap))
json.dump(todos,open(f'{B}/out/resolvidas.json','w'))
print('resoluções',len(ap),'pacotes',len(pk),'resolvidas.json',len(todos))
