import csv,json,collections,re,subprocess
sel={ # prefixo: (ano,{area:co_prova})
'E2018':(2018,dict(CH='452',CN='448',LC='456',MT='460')),'X2018':(2018,dict(CH='492',CN='487',LC='496',MT='499')),
'E2019':(2019,dict(CH='508',CN='504',LC='512',MT='516')),'X2019':(2019,dict(CH='548',CN='543',LC='552',MT='555')),
'E2020':(2020,dict(CH='568',CN='598',LC='578',MT='588')),'X2020':(2020,dict(CH='648',CN='678',LC='658',MT='668')),'D2020':(2020,dict(CH='688',CN='700',LC='692',MT='696')),
'E2021':(2021,dict(CH='880',CN='910',LC='890',MT='900')),'D2021':(2021,dict(CH='1000',CN='1012',LC='1004',MT='1008')),'X2021':(2021,dict(CH='960',CN='990',LC='970',MT='980')),
'E2022':(2022,dict(CH='1056',CN='1086',LC='1066',MT='1076')),'D2022':(2022,dict(CH='1176',CN='1188',LC='1180',MT='1184')),'X2022':(2022,dict(CH='1096',CN='1126',LC='1106',MT='1116'))}
C=dict(MT=[579.9,659.9,739.9,819.9],CN=[559.9,619.9,679.9,739.9],CH=[529.9,589.9,649.9,709.9],LC=[489.9,549.9,629.9,689.9])
FX=['Muito fácil','Fácil','Mediano','Difícil','Muito difícil'];NV='FFMDD'
T={}
for p,(a,m) in sel.items():
    for r in csv.DictReader(open(f'micro/ITENS_PROVA_{a}.csv',encoding='latin-1'),delimiter=';'):
        if m[r['SG_AREA']]!=r['CO_PROVA']: continue
        n=int(r['CO_POSICAO']); L=r['TP_LINGUA'].strip(); L=L.split('.')[0]
        if L=='1' and n<=5: n+=200
        b=r['NU_PARAM_B'].replace(',','.').strip(); ab=r['IN_ITEM_ABAN'].startswith('1') or r['TX_GABARITO']=='X'
        e=dict(item=r['CO_ITEM'],area=r['SG_AREA'],g=r['TX_GABARITO'],h=int(float(r['CO_HABILIDADE'] or 0)),ab=ab,mot=r['TX_MOTIVO_ABAN'],vd=r.get('TP_VERSAO_DIGITAL') or '')
        if b:
            be=500+100*float(b); k=sum(be>c for c in C[r['SG_AREA']]); e.update(b=round(be,1),faixa=FX[k],n=NV[k])
        old=T.setdefault(p,{}).get(n)
        if old and old['item']!=e['item']: print('CONFLITO',p,n,old,e)
        T[p][n]=e
json.dump({f'{p}_{n:02d}':v for p,q in T.items() for n,v in sorted(q.items())},open('work/nivel_inep.json','w'),indent=0,ensure_ascii=False)
for a in (2021,2022):
    print(a,'digital = impresso?',all(T[f'E{a}'][n]['item']==T[f'D{a}'][n]['item'] for n in T[f'E{a}']),len(T[f'D{a}']))
I=collections.defaultdict(list)
for p,q in T.items():
    if p in('D2021','D2022'):continue
    for n,v in q.items(): I[v['item']].append(f'{p}_{n}')
print('itens repetidos',[v for v in I.values() if len(v)>1])
for p,q in T.items(): print(p,len(q),'anul',[n for n,v in q.items() if v['ab']],'sem b',[n for n,v in q.items() if 'b' not in v and not v['ab']],collections.Counter(v.get('n') for v in q.values()))
