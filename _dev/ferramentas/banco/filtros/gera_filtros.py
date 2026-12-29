# Gera /js/filtros.js (divisões novas de Sociologia e Filosofia + questões que aparecem em mais de um filtro) e atualiza /js/taxonomia.js.
# Rodar na raiz do repositório: python3 _dev/ferramentas/banco/filtros/gera_filtros.py
import json,re
# segundo filtro: 'Disciplina|Tópico|Subtópico' (nome novo) -> ids
def ser(p,nums,suf=''):return ' '.join(f'{p}{n}{suf}' for n in nums.split())
E={
'Matemática|Funções|Função afim':'T2027_08 I-MAT1-03-13',
'Matemática|Sequências|Progressão aritmética':'C2027_21 T2026_03 T2023_39 C2022_19 T2022_47 C2021_27 C2021_29 2015-2D2_32 I-MAT1-04-05 I-MAT1-04-06 I-MAT1-04-07 I-MAT1-04-11 I-MAT1-04-13 I-MAT3-04-02 I-MAT3-05-10',
'Matemática|Sequências|Progressão geométrica':'T2024_42 T2024_43 T2020_43 2015-2D2_34',
'Matemática|Funções|Função modular':'2022-2_72',
'Matemática|Funções|Função composta e inversa':'2021-2M_69 2019-2D2_40',
'Matemática|Trigonometria|Adição e arco duplo':'T2025_08 T2026_10 2021-2M_67',
'Matemática|Matemática financeira|Juros compostos':'J2020B_30 E2018_165 X2021_165',
'Matemática|Probabilidade|Eventos independentes':'R2026_73 I-MAT1-09-23',
'Matemática|Estatística|Medidas de dispersão':'E2025_157 2021-2M_71',
'História|História medieval|Crise do século XIV':'2018-2D2_15 2019-2D2_13',
'História|História contemporânea|Crise de 1929':'D2020_86 X2019_78',
'História|Brasil República|Nova República':'R2022_28',
'História|Brasil Colônia|Período joanino':'E2026_49',
'História|América|América pré-colombiana':'X2019_84 U2026M_35 E2018_49 U2023_33',
'Geografia|Questões ambientais|Resíduos sólidos':'I-GEO1-08-05 I-GEO1-08-14',
'Geografia|Questões ambientais|Legislação ambiental':'I-GEO2-15-04 I-GEO1-08-05 I-GEO1-08-14',
'Geografia|Geografia agrária e social|Trabalho no campo':'I-GEO1-04-12 I-GEO1-12-06 I-GEO1-13-13',
'Biologia|Genética e evolução|Cariótipo e número cromossômico':ser('I-BIO3-04-','21 23 35 36 37 38 39 40 42 43 44 46 47'),
'Biologia|Fisiologia humana|Sistema reprodutor':'2023-2_07 E2023_100',
'Biologia|Microbiologia e saúde|Fungos e líquens':'2012-2D1_04 X2019_105 2026-2_32 C2026_38 E2022_135 U2023_67 X2024_102 E2025_131 L5-FGV2022-01 L4-FCMMG2022-02 L5-FGV2014-01 L4-UEMG2013-01 L5-UNESP2011-01 L5-ENEM2009-01',
'Biologia|Citologia e bioquímica|Membrana e transporte':'L5-FUVEST1996-01 2022-2_04 2024-2_01 I-BIO4-02-07 C2027_44 E2022_135',
'Biologia|Histologia|Histologia animal':'C2027_48 J2022_26',
'Física|Termologia|Dilatação térmica':'C2025_12 J2022_35 E2021_93 T2024_06 T2020_08 U2026_82 I-FIS1-01-01 '+ser('I-FIS1-03-','01 02 03 04 05 06 07 09 10 11 12 13 14 15 16 17 18 19 20 21'),
'Física|Eletromagnetismo|Ímãs e campo magnético':'U2026M_82 T2023_11 T2026_22 2021-2M_24 2020-2_24',
'Física|Física moderna e astronomia|Espectros e LEDs':'2021-2M_19 2011-1D1_20 U2024_80 U2024M_80 E2026_121 E2021_115 2011-2D1_18 X2025_135 E2024_109 2023-2_17 R2026_69',
'Física|Termologia|Mudanças de estado':'R2027_65 M2025_39 R2023_66 2022-2C_17 U2022_79 F2027_75 T2027_19 I-FIS1-01-12',
'Física|Mecânica|Grandezas e análise dimensional':'T2026_13 J2024_41 J2020B_36 F2026_60 F2022_72 2018-2D1_17',
'Física|Física moderna e astronomia|Astronomia e cosmologia':'I-FIS1-16-02 I-FIS2-13-12 F2026_60',
'Química|Química geral|Alotropia':'E2018_97 2011-2D2_44 I-QUI13-02-36 I-QUI2-04-59 I-QUI2-05-91',
'Química|Química geral|Leis ponderais':'F2027_40 I-QUI13-15-306 R2022_51 I-QUI2-01-08 I-QUI2-01-13',
'Química|Química ambiental|Ciclos biogeoquímicos':'2024-2_76 E2024_122 E2022_100 E2018_132',
'Química|Química ambiental|Poluição por mineração e metais':'I-QSO-01-29 I-QUI2-07-121 I-QUI13-05-100',
'Química|Eletroquímica|Eletrólise':'I-QUI2-06-94R I-QUI2-06-97 I-QUI2-06-100R I-QUI2-06-102R I-QUI2-06-103 I-QUI2-06-104R I-QUI2-06-111R I-QUI2-06-112 I-QUI2-06-114R I-QUI13-15-307 X2021_113',
'Química|Estequiometria|Balanceamento de equações':'U2026_71 X2018_116 I-QUI13-15-311 I-QUI13-15-312 I-QUI13-15-313 I-QUI13-15-315 I-QUI13-14-282 I-QUI13-14-294 F2022_70 T2021_66',
'Química|Química geral|Mudanças de estado':'U2025_70 2017-2_64 I-QUI13-02-45 I-QUI13-13-258 I-QUI2-07-127R I-QUI2-07-131R',
}
E['Biologia|Citologia e bioquímica|Bioquímica']='L4-UERJ2025-01 L5-UEMA2020-01 L5-FGV2017-01 L5-FUVEST2013-01 L5-ENEM2012-01'
E['Biologia|Ecologia|Relações ecológicas']='L4-FCMMG2022-02 L5-FUVEST2018-01 L5-UNESP2018-01'
E['Biologia|Genética e evolução|Evolução']='L5-UNESP2010-01'
# lista temática Termos da oração (28/12/2026)
for k,v in {'Língua Portuguesa|Gramática em contexto|Termos da oração': 'L4-FCMMG2024-01 L5-PROVAO2023-02 F2021_65', 'Língua Portuguesa|Gramática em contexto|Período composto': 'L5-PROVAO2024-01', 'Língua Portuguesa|Gramática em contexto|Vozes verbais': 'L4-FCMMG2022-04', 'Língua Portuguesa|Coesão e coerência|Coesão referencial': 'L5-FUVEST2019-01'}.items(): E[k]=(E.get(k,'')+' '+v).strip()
extra={}
for k,v in E.items():
    d,t,s=k.split('|')
    for i in v.split(): extra.setdefault(i,[]).append([d,t,s])
# Divisões novas (sociologia.py, filosofia.py). padrao: subtópico antigo -> filtro; padx: segundos filtros do padrão; prim: filtro principal da questão
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import sociologia,filosofia
DIV={'Sociologia':sociologia,'Filosofia':filosofia};padrao={};padx={};prim={}
for d,D in DIV.items():
    P={k:v if isinstance(v,list) else [v] for k,v in D.PADRAO.items()}
    padrao[d]={k:list(D.F[v[0]]) for k,v in P.items()};padx[d]={k:[list(D.F[x]) for x in v[1:]] for k,v in P.items() if v[1:]}
    for i,c in D.Q.items():
        prim[i]=[d,*D.F[c[0]]]
        if c[1:]: extra.setdefault(i,[]).extend([d,*D.F[x]] for x in c[1:])
padrao['Língua Portuguesa']={'Concordância verbal':['Gramática em contexto','Concordância verbal e nominal'],'Concordância nominal':['Gramática em contexto','Concordância verbal e nominal'],'Termos da oração e topicalização':['Gramática em contexto','Termos da oração']}
padrao['Biologia']={'Fungos':['Microbiologia e saúde','Fungos e líquens']}
# Palavras-chave da busca do Banco (assunto específico demais para virar filtro): palavras -> ids
PAL={'para-raios pararraios raios relâmpagos descarga atmosférica descargas atmosféricas':'E2020_112 X2018_111 2018-2D1_12 F2023_53 M2026_40 J2024_37 2021-2G_21'}
palavras={}
for k,v in PAL.items():
    for i in v.split(): palavras[i]=(palavras.get(i,'')+' '+k).strip()
open('js/filtros.js','w').write('/* Gerado por _dev/ferramentas/banco/filtros/gera_filtros.py. padrao: subtópico antigo -> filtro novo; prim: filtro principal; extra: demais filtros da questão. */\nwindow.FILTROS='+json.dumps({'palavras':palavras,'padrao':padrao,'padx':padx,'prim':prim,'extra':extra},ensure_ascii=False,separators=(',',':'))+';\n')
x=open('js/taxonomia.js').read();m=re.search(r'window\.TAXO=(\{.*\})',x,re.S);T=json.loads(m.group(1))
for d,D in DIV.items():
    T[d]={}
    for t,s in D.F.values(): T[d].setdefault(t,[]).append(s)
T['Biologia']['Microbiologia e saúde']=sorted({'Fungos e líquens' if z=='Fungos' else z for z in T['Biologia']['Microbiologia e saúde']},key=str.casefold)
T['Língua Portuguesa']['Gramática em contexto']=sorted({'Concordância verbal e nominal' if z.startswith('Concordância') else z for z in T['Língua Portuguesa']['Gramática em contexto'] if z!='Termos da oração e topicalização'},key=str.casefold)
falta=[k for k in E if k.split('|')[2] not in T[k.split('|')[0]].get(k.split('|')[1],[])]
assert not falta,falta
open('js/taxonomia.js','w').write(x[:m.start(1)]+json.dumps(T,ensure_ascii=False,separators=(',',':'))+x[m.end(1):])
print(len(extra),'questões com segundo filtro próprio')
