import re,subprocess,json,collections
P="/mnt/user-data/uploads/Provas ENEM/"; M="/mnt/user-data/uploads/Microdados ENEM/itens_extraidos/"
F={'E2018':['GAB_ENEM_2018_DIA_1_AMARELO','GAB_ENEM_2018_DIA_2_AMARELO'],'X2018':['GAB_ENEM_2018_DIA_1_P2_Amarelo','GAB_ENEM_2018_DIA_2_P2_Amarelo'],
'E2019':['gabarito_1_dia_caderno_2_amarelo_aplicacao_regular','gabarito_2_dia_caderno_5_amarelo_aplicacao_regular'],'X2019':['gabarito_1_dia_caderno_2_amarelo_2_aplicacao','gabarito_2_dia_caderno_5_amarelo_2_aplicacao'],
'D2020':['2020_GB_digital_D1_CD2_ingles','2020_GB_digital_D2_CD5'],'D2020E':['ENEM_2020_DIGITAL_GAB_02_DIA_1_AMARELO_ESPANHOL']}
for a in (2020,2021,2022):
    F[f'E{a}']=[f'{a}_GB_impresso_D1_CD2',f'{a}_GB_impresso_D2_CD5']; F[f'X{a}']=[f'{a}_GB_reaplicacao_PPL_D1_CD2',f'{a}_GB_reaplicacao_PPL_D2_CD5']
F['D2021']=['2021_GB_digital_D1_CD2_ingles','2021_GB_digital_D2_CD5'];F['D2022']=['2022_GB_digital_D1_CD2_espanhol','2022_GB_digital_D2_CD5']
import pymupdf as f
G={};notes={}
for p,fs in F.items():
    g={}
    for fn in fs:
        d=f.open((M if 'ESPANHOL' in fn else P)+fn+'.pdf'); W=d[0].get_text('words')
        W=[(w[0],(w[1]+w[3])/2,w[4]) for w in W]
        used=set()
        for x,y,t in W:
            if not re.fullmatch(r'\d{1,3}',t) or not 1<=int(t)<=180: continue
            # respostas à direita na mesma linha até o próximo número
            row=sorted((x2,t2) for x2,y2,t2 in W if abs(y2-y)<(9 if t2.startswith('*') and len(t2)==1 else 5) and x2>x)
            r=[]
            for x2,t2 in row:
                if re.fullmatch(r'\d{1,3}',t2): break
                if re.fullmatch(r'\*?[A-E]\*?|\*+|Anulad[ao]|X',t2): r.append(t2)
            n=int(t)
            if not r: continue
            if len(r)==2 and n<=5: g[n]=r[0]; g[n+200]=r[1]
            else: g[n]=' '.join(r) 
        tx=d[0].get_text(); i=[l for l in tx.splitlines() if ('*' in l and len(l)>6) or 'nulad' in l and len(l)>9]
        if i: notes[fn]=i
    G[p]=g
json.dump(G,open('work/gab_pdf.json','w'))
print(json.dumps(notes,ensure_ascii=False,indent=1))
T=json.load(open('work/nivel_inep.json'))
for p,g in G.items():
    if p=='D2020E': print(p,len(g),{n:g[n] for n in list(g)[:0]} ,[g.get(n) for n in range(1,6)]);continue
    miss=[n for n in list(range(1,181)) if n not in g]
    dif=[(n,v,T[f'{p}_{n:02d}']['g'],'TRI' if T[f'{p}_{n:02d}']['ab'] else '') for n,v in sorted(g.items()) if v!=T[f'{p}_{n:02d}']['g'] or T[f'{p}_{n:02d}']['ab']] if p!='D2020' else [(n,v,T[f'{p}_{n:02d}']['g']) for n,v in g.items() if n>45 and v!=T[f'{p}_{n:02d}']['g']]
    print(p,len(g),'faltam',miss,'dif',dif)
