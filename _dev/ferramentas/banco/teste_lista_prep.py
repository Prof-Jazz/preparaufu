import json,glob,base64,re,os
from PIL import Image,ImageDraw
from docx import Document
from docx.shared import Cm
P={}
for f in glob.glob('/home/claude/res/out/docx/*.json')+glob.glob('/home/claude/ita/out/docx/*.json'):
    for i,v in json.load(open(f)).items():P[i]=(os.path.basename(f)[:-5],v)
cand=[i for i,(p,v) in P.items() if v.get('r')]
tb=[i for i in cand if '<w:tbl' in P[i][1]['r']][:2];lg=sorted(cand,key=lambda i:-P[i][1]['r'].count('<m:oMathPara'))[:2]
ids=[x for x in '2026-2_24 2017-2_57 2024-2_17 2023-2_76 2019-2D2_50 2025-2_24'.split() if x in P and P[x][1].get('r')]+tb+lg
print(ids,len(cand));out={};B=[]
for i in ids:
    pk,v=P[i];v=dict(v);png=f'/home/claude/ufud/out/{i}.png'
    if os.path.exists(png):
        w,h=Image.open(png).size;k=v['r'].rfind('<w:p>');v['r']=v['r'][:k]+f'<w:p><w:pPr><w:jc w:val="center"/></w:pPr>{{{{IMG:res1:{int(w/200*914400)}:{int(h/200*914400)}}}}}</w:p>'+v['r'][k:];v['img']={**(v.get('img') or {}),'res1':'data:image/png;base64,'+base64.b64encode(open(png,'rb').read()).decode()}
    out.setdefault(pk,{})[i]=v;D={'MAT':'Matemática','FIS':'Física','QUI':'Química'}.get(pk[-3:],'Outra');B.append(dict(i=i,b=pk,p=pk.rsplit('_',1)[0],q=int(re.findall(r'\d+$',i)[0]),d=D,t='Tópico de teste',s='Subtópico',g='A',n='M',a=2024,rs=1,bc='U',x=''))
B.append(dict(i='semres',b='x',p='2024-2',q=99,d='Física',t='Sem resolução',s='',g='C',n='F',a=2024,bc='U',x=''))
for pk,v in out.items():json.dump(v,open(f'/tmp/lt/docx/{pk}.json','w'))
json.dump(B,open('/tmp/lt/B.json','w'))
im=Image.new('RGB',(1300,420),'white');ImageDraw.Draw(im).rectangle((20,20,1280,400),outline='gray');im.save('/tmp/lt/q.jpg')
d=Document();s=d.sections[0];s.page_width,s.page_height=Cm(21),Cm(29.7);s.left_margin=s.right_margin=Cm(2);d.add_paragraph('{{BODY}}');d.save('/tmp/lt/m.docx');json.dump({'docx':base64.b64encode(open('/tmp/lt/m.docx','rb').read()).decode()},open('/tmp/lt/modelo.json','w'))
