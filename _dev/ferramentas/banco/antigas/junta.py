import re,subprocess,json,sys
def seq(path):
    t=subprocess.run(['pdftotext','-layout',path,'-'],capture_output=True,text=True).stdout
    out=[]
    for ln in t.split('\n'):
        P=re.findall(r'(?<![\d])(\d{1,2})\s+(N\*?|[A-D])(?![a-zà-úA-Z])',ln)
        if P: out.append((int(P[0][0]),'N' if P[0][1].startswith('N') else P[0][1]))
    return out
G="/mnt/user-data/uploads/Desktop/Provas UFU/";D="/mnt/user-data/uploads/Downloads/"
CFG={'2011-2D1':(D+'UFUQC_26931_gabarito.pdf',None),'2011-2D2':(D+'UFUQC_26932_gabarito.pdf',['esp','ing','fra']),
 '2012-2D1':(G+'Prova UFU 2012 - Cancelada/PS 2012-2_Fase1Dia1_GabaritoDefinitivo.pdf',None),
 '2012-2D2':(G+'Prova UFU 2012 - Cancelada/PS 2012-2_Fase1Dia2_GabaritoDefinitivo.pdf',['esp','fra','ing']),
 '2013-2D1':(G+'gabaritos-definitivos-1-fase-ufu-20132-51d2b86216e07/PS20132_Gabarito_Fase1_Dia1_definitivo.pdf',None),
 '2013-2D2':(G+'gabaritos-definitivos-1-fase-ufu-20132-51d2b86216e07/PS20132_Gabarito_Fase1_Dia2_definitivo.pdf',['esp','fra','ing'])}
for pre,(gp,ordem) in CFG.items():
    S=seq(gp); g={}; occ={}
    for n,a in S:
        if not 1<=n<=60: continue
        k=occ.get(n,0); occ[n]=k+1
        if ordem and 21<=n<=30: key=f'{n:02d}_{ordem[k]}' if k<len(ordem) else None
        else: key=f'{n:02d}' if k==0 else None
        if key and key not in g: g[key]=a
    M=json.load(open(f'out/{pre}.json')); falta=[]
    for m in M:
        m['g']=g.get(m['i'].split('_',1)[1]); 
        if not m['g']: falta.append(m['i'])
    json.dump(M,open(f'out/{pre}.json','w'),ensure_ascii=False)
    print(pre,'gab',len(g),'sem gab',falta,'anuladas',[m['i'] for m in M if m['g']=='N'])
