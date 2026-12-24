import csv,json,collections,re
A={}
for a in range(2018,2023):
    R=list(csv.DictReader(open(f'micro/ITENS_PROVA_{a}.csv',encoding='latin-1'),delimiter=';'))
    G=collections.defaultdict(list)
    for r in R: G[(r['SG_AREA'],r['CO_PROVA'],r['TX_COR'],r.get('TP_VERSAO_DIGITAL') or '')].append(r)
    A[a]=G
    print(a)
    for k,v in sorted(G.items(),key=lambda x:(x[0][0],int(x[0][1]))):
        if k[2].upper().startswith('AMAREL'):
            v.sort(key=lambda r:(int(r['CO_POSICAO']),r['TP_LINGUA']))
            print(' ',k,len(v),v[0]['CO_POSICAO'],''.join(r['TX_GABARITO'] for r in v)[:60], sum(r['IN_ITEM_ABAN']=='1' for r in v))
