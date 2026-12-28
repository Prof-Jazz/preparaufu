# Gera /js/filtros.js (nomes novos de filtros + questões que aparecem em mais de um filtro) e atualiza /js/taxonomia.js.
# Rodar na raiz do repositório: python3 _dev/ferramentas/banco/filtros/gera_filtros.py
import json,re
# ATIVA_NOMES=False enquanto o Prof. Jazz não escolher a nova divisão de Sociologia (28/12/2026)
ATIVA_NOMES=False
# renomeações: (disciplina, nome antigo) -> nome novo
NOMES={'Sociologia':{
 'Norbert Elias':'Costumes, normas sociais e autocontrole',
 'Bourdieu':'Gosto, classe social e educação',
 'Montesquieu':'Separação dos três poderes',
 'Simmel':'Vida moderna: pressa, consumo e identidade',
 'Modernidade e aceleração social':'Vida moderna: pressa, consumo e identidade'}}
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
'Sociologia|Sociologia clássica e conceitos|Costumes, normas sociais e autocontrole':'C2024_48 I-SOC-02-01 I-SOC-02-02 2010-2D1_60 2011-1D1_58 2024-2_84',
'Sociologia|Desigualdade e estratificação|Gosto, classe social e educação':'E2023_49 2023-2_88 I-SOC-07-08 2022-2_88 I-SOC-07-13 I-SOC-06-05 2010-2D1_58',
'Sociologia|Ciência política|Separação dos três poderes':'J2024_57 I-SOC-12-17 2021-2M_82 I-SOC-12-14',
'Sociologia|Sociologia clássica e conceitos|Vida moderna: pressa, consumo e identidade':'U2023_43 X2021_68 I-SOC-01-26 I-SOC-07-03 I-SOC-07-13 I-SOC-10-08 E2024_52',
'Sociologia|Violência e segurança|Violência e controle social':'2024-2_86 I-SOC-07-05 F2023_45 I-SOC-03-09 I-SOC-03-20 2023-2_83 G2026A_44 E2023_50 I-SOC-06-11 X2025_54 E2025_80 F2027_78 I-SOC-11-11 2023-2_86 I-SOC-08-02',
'Sociologia|Ciência política|Sistema político e partidos':'I-SOC-12-09 I-SOC-08-16 I-SOC-07-14',
'Sociologia|Ciência política|Categorias políticas brasileiras':'I-SOC-08-16 I-SOC-08-24',
'Sociologia|Antropologia e cultura|Migrações':'E2022_76 R2021_33 U2020_45 2017-2_77 I-SOC-05-15 I-SOC-06-12 I-SOC-08-23 I-SOC-08-10',
'Sociologia|Trabalho e economia|Neoliberalismo':'C2025_32 F2023_77 2016-2D1_52 I-SOC-05-05 I-SOC-05-22',
'Sociologia|Trabalho e economia|Sociedade em rede':'I-SOC-13-09 I-SOC-13-17 U2027_56',
'Sociologia|Antropologia e cultura|Juventude e cultura digital':'F2026_17 I-SOC-10-10 X2024_56',
'Filosofia|Filosofia moderna|Rousseau':'E2026_60 2018-2D2_07 E2018_67 I-FIL-09-06',
'Filosofia|Filosofia moderna|Contratualistas':'I-FIL-09-06',
'Filosofia|Filosofia antiga|Sócrates e os sofistas':'I-FIL-01-18',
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
'Biologia|Microbiologia e saúde|Fungos':'2012-2D1_04 X2019_105 2026-2_32 C2026_38 E2022_135',
'Biologia|Citologia e bioquímica|Membrana e transporte':'2022-2_04 2024-2_01 I-BIO4-02-07 C2027_44 E2022_135',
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
if not ATIVA_NOMES:
    novos={x for m in NOMES.values() for x in m.values()}
    E={k:v for k,v in E.items() if k.split('|')[2] not in novos};NOMES={}
extra={}
for k,v in E.items():
    d,t,s=k.split('|')
    for i in v.split(): extra.setdefault(i,[]).append([d,t,s])
open('js/filtros.js','w').write('/* Gerado por _dev/ferramentas/banco/filtros/gera_filtros.py. nomes: filtros renomeados; extra: segundo filtro da questão (id: [[disciplina,tópico,subtópico]]). */\nwindow.FILTROS='+json.dumps({'nomes':NOMES,'extra':extra},ensure_ascii=False,separators=(',',':'))+';\n')
x=open('js/taxonomia.js').read();m=re.search(r'window\.TAXO=(\{.*\})',x,re.S);T=json.loads(m.group(1))
for d,mp in NOMES.items():
    for t in T[d]: T[d][t]=sorted({mp.get(s,s) for s in T[d][t]},key=str.casefold)
falta=[k for k in E if k.split('|')[2] not in T[k.split('|')[0]].get(k.split('|')[1],[])]
assert not falta,falta
open('js/taxonomia.js','w').write(x[:m.start(1)]+json.dumps(T,ensure_ascii=False,separators=(',',':'))+x[m.end(1):])
print(len(extra),'questões;',sum(map(len,extra.values())),'filtros extras')
