import json,glob,os,io,re,base64,sys
sys.path.insert(0,'/home/claude/re2/work')
from rlib import build,blocos
from PIL import Image
R={}
for k in range(1,7):
    l=json.load(open(f'/home/claude/re2/rev/listas/lista_{k:02d}.json'));r=json.load(open(f'/home/claude/re2/rev/res/res_{k:02d}.json'));R.update({i:r[i] for i in l})
bad=[]
for f in sorted(glob.glob('/home/claude/re2/rev/aud2010/V_*.json')):
    for i,v in json.load(open(f)).items():
        if i[0]=='_':continue
        for a,b in v.get('troca',[]):
            c=0
            for k,x in enumerate(R[i]['r']):
                if isinstance(x,str) and a in x:R[i]['r'][k]=x.replace(a,b,1);c+=1
                elif not isinstance(x,str) and isinstance(x[1],str) and a in x[1]:R[i]['r'][k]=[x[0],x[1].replace(a,b,1)];c+=1
            if c!=1:bad.append((i,c,a[:60]))
        if 'nota' in v:R[i]['nota']=v['nota']
O=json.load(open('novas.json'));ids={o['i']:o for o in O};R={i:R[i] for i in ids}
POS={'2010-2D1_20':3,'2010-2D1_12':2,'2011-1D1_11':1,'2011-1D1_19':6,'2010-2D2_34':2,'2010-2D2_38':5,'2010-2D2_40':9,'2011-1D1_17':2}
P={}
for f in glob.glob('docx/20*.json'): P[os.path.basename(f)[:-5]]=json.load(open(f))
for i,o in ids.items():
    v=R[i];assert v['resp']==o['g'] and v['r'],i
    b=blocos(v);q=P[o['b']][i]
    if i in POS:
        k=POS[i]+1;p=f'/home/claude/ufud/out/{i}.png';w,h=Image.open(p).size
        x=build(b[:k])+f'<w:p><w:pPr><w:keepLines/><w:spacing w:after="100"/><w:jc w:val="center"/></w:pPr>{{{{IMG:res1:{int(w/200*914400)}:{int(h/200*914400)}}}}}</w:p>'+build(b[k:])
        q['img']['res1']='data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
    else: x=build(b)
    q['r']=x
json.dump(P,open('final.json','w'),separators=(',',':'),ensure_ascii=False)
json.dump(R,open('resolucoes_2010.json','w'),ensure_ascii=False,indent=1)
print('questoes',len(O),'pacotes',len(P),sum(map(len,P.values())),'notas',sum(bool(v.get('nota')) for v in R.values()),'falhas',bad, len(json.dumps(P))/1e6)
