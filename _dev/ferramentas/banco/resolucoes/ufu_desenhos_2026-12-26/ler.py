import json,glob,re,sys
sys.argv
P={}
for f in glob.glob('/home/claude/res/out/docx/*_*.json'):
    if f[-8:-5] in('FIS','QUI','MAT'):P.update(json.load(open(f)))
qx=json.load(open('/home/claude/re2/work/qx.json'))
sel=json.load(open('/home/claude/re2/work/sel.json'));RF=json.load(open('/home/claude/re2/work/R_final.json'))
def lin(x):
    x=re.sub(r'\{\{IMG:(\w+)[^}]*\}\}',r'[IMG \1]',x)
    x=re.sub(r'<m:f>.*?<m:num>(.*?)</m:num><m:den>(.*?)</m:den></m:f>',lambda m:'('+re.sub('<[^>]+>','',m[1])+')/('+re.sub('<[^>]+>','',m[2])+')',x)
    x=re.sub(r'<m:rad>','√(',x);x=x.replace('</m:rad>',')');x=re.sub(r'<m:sup>','^',x)
    x=re.sub(r'</w:p>','\n',x);x=re.sub(r'<[^>]+>','',x);return re.sub(r'\n+','\n',x).strip()
if __name__=='__main__':
    for i in sys.argv[1:]:
        v=P.get(i)
        if v is None or not v.get('r'):
            v2=RF.get(i);q=qx.get('pk',{}).get(i) if isinstance(qx.get('pk'),dict) else None
            en=sel[i]['x'] if i in sel else '?';r='\n'.join(b if isinstance(b,str) else '= '+str(b[1]) for b in v2['r']) if v2 else 'SEM R'
        else:
            k=[x for x in v if x not in('r','img')];en=lin(' '.join(str(v[x]) for x in k if isinstance(v[x],str) and '<w' in v[x]));r=lin(v['r'])
        print('##',i,'|',en[:900].replace('\n',' '));print('R>',r.replace('\n',' / '))
