import json,glob,os,collections
L={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob('lotes/*.json')}
dis=[];resumo=collections.Counter();conf=[]
for d,lote in L.items():
    A=json.load(open(f'resA/{d}.json')); B=json.load(open(f'resB/{d}.json')) if os.path.exists(f'resB/{d}.json') else {}
    for q in lote['questoes']:
        i=q['id'];a=A[i];b=B.get(i,{})
        flags=[]
        if a['status']=='excluir': flags.append('A-excl: '+a['motivo'][:90])
        if b and not b.get('gabarito_ok',True): flags.append('B-gab: '+str(b.get('minha_resposta'))+' '+b.get('obs','')[:80])
        if not a.get('gabarito_ok',True) and a['status']!='excluir': flags.append('A-gab')
        if b and b.get('desatualizada'): flags.append('B-desat: '+str(b['desatualizada'])[:80])
        if b and b.get('formatacao','ok')!='ok': flags.append('B-fmt: '+b['formatacao'][:80])
        if a['status']=='recortar': flags.append('A-rec: '+a['motivo'][:80])
        if b and a['n']!=b['n'] and a['status']!='excluir': dis.append((d,i,a['n'],b['n']))
        if flags and not (len(flags)==1 and flags[0].startswith('A-excl')): conf.append((i,flags))
for c in conf: print(c)
print('divergência de nível:',len(dis))
json.dump(dis,open('div_nivel.json','w'),ensure_ascii=False)
