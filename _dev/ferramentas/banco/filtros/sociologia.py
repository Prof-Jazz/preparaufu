# Divisão de Sociologia aprovada pelo Prof. Jazz em 28/12/2026: 6 blocos, 25 filtros.
# PADRAO: subtópico antigo -> filtro; Q: questão -> filtros (o primeiro é o principal). Questão nova sem entrada em Q usa o PADRAO.
F={'T1':('Teoria sociológica','Surgimento da Sociologia e positivismo'),'DU':('Teoria sociológica','Durkheim'),'MA':('Teoria sociológica','Marx'),'WE':('Teoria sociológica','Weber'),'CO':('Teoria sociológica','Sociologia contemporânea'),
'SO':('Socialização e instituições','Processo de socialização, costumes e normas'),'FA':('Socialização e instituições','Família'),'ED':('Socialização e instituições','Educação e escola'),'RE':('Socialização e instituições','Religião'),
'DC':('Cultura e identidade','Diversidade cultural e etnocentrismo'),'MI':('Cultura e identidade','Mídia e indústria cultural'),'JU':('Cultura e identidade','Juventude, gerações e redes'),'IN':('Cultura e identidade','Povos indígenas'),
'CL':('Desigualdades','Classes e estratificação social'),'RA':('Desigualdades','Questão racial'),'GE':('Desigualdades','Gênero e sexualidade'),'MG':('Desigualdades','Migrações'),
'ES':('Poder, Estado e política','Estado, poderes e sistema de governo'),'DE':('Poder, Estado e política','Democracia e participação'),'CI':('Poder, Estado e política','Cidadania e direitos'),'BR':('Poder, Estado e política','Política e sociologia brasileira'),'VI':('Poder, Estado e política','Violência e criminalidade'),'MS':('Poder, Estado e política','Movimentos sociais'),
'TR':('Trabalho e economia','Trabalho, modelos de produção e precarização'),'CA':('Trabalho e economia','Capitalismo, globalização e neoliberalismo')}
PADRAO={'Bourdieu':'CL','Categorias políticas brasileiras':'BR','Cidadania e direitos':'CI','Comissão Nacional da Verdade':'CI','Corpo e padrões de beleza':'SO','Cultura, etnocentrismo e alteridade':'DC','Democracia e participação':'DE','Desigualdade e estratificação':'CL','Durkheim':'DU','Esporte e sociedade':'RE','Fascismo':'ES','Futebol e identidade social':'MI','Gênero e sexualidade':'GE','Ideologias políticas':'ES','Juventude e cultura digital':'JU','Marx':'MA','Memória e apagamento histórico':'DC','Mercantilização da cultura':'MI','Migrações':'MG','Modernidade e aceleração social':'CO','Montesquieu':'ES','Movimentos sociais':'MS','Neoliberalismo':'CA','Norbert Elias':'SO','Os parceiros do Rio Bonito':'BR','Parentesco e família':'FA','Povos indígenas':'IN','Racismo e relações étnico-raciais':'RA','Simmel':'CO','Sistema político e partidos':'ES','Soberania estatal e OMS na pandemia':'ES','Socialização e imaginação sociológica':'SO','Sociedade em rede':'JU','Surgimento da Sociologia e positivismo':'T1','Trabalho e precarização':'TR','Violência e controle social':'VI','Weber':'WE'}
_Q='''
C2026_22 CL CO;2021-2G_88 ED CL;S06-18 CL CO
S08-12 BR WE;S08-25 BR WE;2013-2D1_56 BR WE
X2025_78 CI MI;C2024_49 CI RA;2023-2_88 ED CL;E2023_90 GE VI CI;2022-2C_87 CI DE;E2022_76 CI MG;E2022_88 ES CI;2021-2M_84 CI TR;2020-2_86 CI BR;E2020_51 CI ED;E2019_47 CI SO;X2018_76 CI TR;S06-05 CL ED;S07-15 CI CA;S11-03 CI BR;S11-05 DE CI;S11-07 CI DE;S11-09 CI BR;S11-13 CI GE;S11-14 CI SO;C2025_33 CI DE
2012-2D1_60 DE MS;E2019_66 MI SO;X2022_82 SO DC
F2026_10 DC RA;C2025_24 IN DC;X2025_82 DC GE;E2024_52 CO DC CA;X2024_50 RE DC;2023-2_82 IN DC;E2023_48 RE DC;2022-2C_88 IN DC;X2022_78 RA DC;R2021_33 MG DC;X2021_56 DC RA;U2020_44 DC RA;2018-2D1_59 RE DC;2017-2_77 RA MG;2015-2D1_54 IN DC;S07-10 DC BR
X2025_57 DE ES;2023-2_84 DE MI;X2023_46 DE MI;2013-2D1_59 ES DE;S10-04 DE MI;S10-05 MI DE;S12-02 DE ES;S12-08 ES;S12-09 ES DE;S12-14 DE ES;S12-18 DE JU;D2020_58 DE JU;2021-2M_81 DE JU
U2026_41 VI CL;C2024_50 CL RA GE;E2022_87 RA GE CL;E2022_66 ED CL;S01-20 CA CL;S06-01 CL WE;S06-03 CL WE MA;2010-2D1_54 CL MA WE;S06-27 CI CL;S07-08 ED CO CL;X2025_76 CL BR;E2021_88 CL CA;J2021_54 CL CA
F2026_09 DU ED;C2024_48 DU SO;2018-2D1_53 DU WE MA;2011-1D1_53 ES WE;2011-1D1_54 DU WE;2011-2D1_58 DU WE;2010-2D1_60 DU SO;2010-2D1_57 DU SO;2009_14 DU VI;S02-01 DU SO;S02-02 DU SO;S02-16 DU ED;S02-20 DU ED;S02-08 DU SO;2024-2_84 DU SO;2016-2D1_52 DU CA;S02-21 DU VI;S07-11 DU TR;S02-07 DU CL;2011-1D1_58 DU VI
E2025_58 RE DC
F2027_78 GE VI;C2026_24 GE JU;G2026A_44 GE VI;E2025_80 GE VI;X2025_54 GE VI MS;2024-2_81 GE MS;2024-2_87 GE TR;2023-2_83 GE VI;E2023_50 GE VI;E2026_87 GE DE MS;F2023_39 GE DE;F2024_14 GE TR;F2022_64 GE TR;E2020_70 GE TR;2015-2D1_51 GE TR;X2018_67 GE VI;2013-2D1_58 GE MS;C2025_32 GE CA FA;G2026B_44 GE RA;S06-11 GE VI;S06-16 GE RA;S06-24 CL;S13-03 GE MS;S13-13 FA GE;S13-14 MS GE;X2022_87 GE MS;X2019_72 GE MS;2020-2_83 GE FA
C2026_26 ES DE;F2022_89 ES DE;S01-01 T1 ED
F2027_11 MA TR;E2024_72 MA TR;2022-2_85 MA TR;X2022_58 MA CL;X2020_62 MA CL;2016-2D1_57 MA CL;2013-2D1_57 MA CL;J2021_49 CA;X2021_90 MA TR;X2020_67 MA TR;2012-2D1_59 MA ES TR;S04-01 MA CL;S04-02 MA TR;S04-03 MA TR;S04-10 MA TR;S04-13 MA ES;S04-14 MA TR;S07-01 CO MA;E2021_70 MA CL
E2024_67 RE DC;2019-2D1_52 DC RA
F2025_10 MI JU;X2024_56 MI JU;U2023_43 CO MI;X2021_50 MI JU;X2020_78 MI RA;2015-2D1_60 MI CA;S10-08 CO MI;S10-12 MI JU;S10-13 CO MS
S01-21 MG BR;X2019_59 CO DC
U2027_56 MS JU RA;X2025_51 RA MS;E2024_63 MS RA;2023-2_87 MS JU;2022-2C_86 MS CL;E2022_52 MS CI;2016-2D1_54 MS GE;2016-2D1_59 JU MS;2010-2D1_51 MS CA;2010-2D1_59 MS RA;S12-06 RE ES;S12-13 ES DE;S13-06 MS CI;S13-09 MS JU;S13-12 MS MA;S13-17 MS JU;C2022_56 MS GE;2025-2_84 MS DE
U2026M_45 CA TR
E2023_49 SO CL;2022-2C_82 CO SO;U2022_11 SO CO;2019-2D1_56 SO CO
X2022_51 BR DC;2021-2M_83 BR DC;S09-12 DC
E2026_72 IN ED;X2025_86 IN RE;X2021_60 IN MS;2020-2_88 IN MS;E2021_59 IN MS;2020-2_81 IN DC;2022-2_81 IN VI;E2018_59 IN ES;2009_20 IN MS;S08-20 BR DC;S09-02 DC IN;S09-04 DC CA;S09-06 IN VI;S09-15 DC GE;S09-19 IN DC RE;S13-05 MS DE IN;S13-16 IN MS;S01-17 IN ED
U2026_60 RA JU;2025-2_85 RA RE;E2025_89 RE RA;2024-2_86 RA VI;2023-2_86 RA VI;F2023_43 RA GE TR;X2023_61 RA ED;2022-2_82 RA RE;X2022_55 RA ED;X2022_67 RA VI MS;2021-2G_83 RA BR;2021-2G_85 RA GE;X2020_47 RA BR;2019-2D1_60 MS RA;E2019_57 RE RA;X2018_63 RA ED;2015-2D1_53 RA BR;2009_18 RA BR MG;S01-24 IN DC;S01-25 DC;S06-08 RA ED;S06-09 RA RE;S06-12 MG;S06-19 RA BR;S06-20 GE TR;S06-26 CL WE BR;S07-02 RA ED;S07-05 RA VI;S08-01 RA BR;S08-02 RA VI BR;S08-03 BR;S08-04 BR RA;S08-06 BR RA;S08-07 RA BR;S08-10 RA BR MG;S08-24 BR;S09-10 DC IN;S11-01 CI RA;S11-11 CI RA VI;S13-02 MS RA DE;X2025_68 RA MI GE;F2024_23 RA DC
2024-2_85 ES DE;2022-2_87 ES DE;D2020_82 ES DE;2021-2M_82 ES BR;2021-2M_86 ES BR;S12-17 ES BR;2021-2M_85 ES CA
2022-2C_81 DC;E2021_53 BR;2016-2D1_60 CL JU;2015-2D1_58 T1 CI;2012-2D1_54 T1;S01-03 T1;S01-04 T1;S01-05 T1;S01-06 T1;S01-09 T1 VI;S01-13 T1;S01-14 T1;S01-18 CO;S01-26 CO;S07-03 CO;S07-04 DC;S07-13 CO CL SO
U2026_42 MS JU;F2025_09 MI JU;F2025_12 CA JU;J2020A_56 JU DE;2018-2D1_58 JU CA;S07-16 JU RA;S10-02 MI;S10-03 CO JU;S10-09 MI JU;S10-10 SO JU
F2026_17 TR JU;G2026B_42 TR RA GE;F2023_77 TR CA;2022-2C_84 TR MA;X2022_69 MS CA TR;E2019_67 TR CA;X2021_68 TR CO;U2020_45 TR MG;2020-2_85 TR MS;2015-2D1_59 TR MA;S01-11 TR T1;S05-04 TR MA;S05-05 CA TR;S05-08 WE TR;S05-10 TR MA;S05-11 TR MA;S05-13 TR MA;S05-15 TR MG;S05-16 TR MA;S05-20 CA TR MA;S05-21 DU TR;S05-22 TR CA;S05-23 TR CI;S05-25 TR MS;S05-26 TR MA;S05-27 TR CI;S05-29 CO TR;S07-09 MS;S08-11 BR RA;S08-16 BR ES;S08-23 MG BR
U2025M_46 VI CI;E2021_57 VI JU;D2020_60 JU;2013-2D1_55 DU VI;2012-2D1_52 DU VI;S07-07 VI WE;S11-15 VI CI
2025-2_86 WE ES;F2025_80 WE RE CA;F2023_45 WE VI ES;2021-2M_87 WE RE;D2020_78 WE RE;E2020_66 WE RE TR;2019-2D1_55 WE RE;2022-2_86 WE DE;2017-2_73 WE MS;S03-06 WE ES;S03-08 WE RE;S03-09 WE VI;S03-20 WE VI;S07-14 ES MI DE;2010-2D1_55 WE ES;2011-2D1_59 WE RE;S03-16 WE RE;S03-19 WE RE
'''
import re
Q={}
for it in _Q.replace('\n',';').split(';'):
    p=it.split()
    if not p:continue
    i=re.sub(r'^S(?=\d\d-)','I-SOC-',p[0]);assert i not in Q,i;assert all(c in F for c in p[1:]),it;Q[i]=p[1:]
