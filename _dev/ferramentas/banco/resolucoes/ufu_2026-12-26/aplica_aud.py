import json,glob
R={}
for n in range(1,50):R.update(json.load(open(f'/home/claude/re2/rev/res/res_{n:02d}.json')))
bad=[]
for f in sorted(glob.glob('/home/claude/re2/rev/aud/V_*.json'))+sorted(glob.glob('/home/claude/re2/rev/fix/*.json')):
    for i,v in json.load(open(f)).items():
        if i[0]=='_':continue
        for a,b in v.get('troca',[]):
            c=0
            for k,x in enumerate(R[i]['r']):
                if isinstance(x,str) and a in x:R[i]['r'][k]=x.replace(a,b,1);c+=1
                elif not isinstance(x,str) and isinstance(x[1],str) and a in x[1]:R[i]['r'][k]=[x[0],x[1].replace(a,b,1)];c+=1
            if c!=1:bad.append((i,c,a[:60]))
        if 'nota' in v:R[i]['nota']=v['nota']
print('falhas',bad,'notas',sum(bool(v['nota']) for v in R.values()))
json.dump(R,open('/home/claude/re2/work/R_final.json','w'),ensure_ascii=False)
