# Divisão de Filosofia (28/12/2026), a partir dos prints do Prof. Jazz: 5 blocos, 30 filtros.
# PADRAO: subtópico antigo -> filtros (o primeiro é o principal); Q: exceções questão a questão.
A,M,O,C,T='Filosofia antiga','Filosofia medieval','Filosofia moderna','Filosofia contemporânea','Temas da filosofia'
F={'OR':(A,'Origem da filosofia: mito, pólis e pré-socráticos'),'SO':(A,'Sócrates e os sofistas'),'PL':(A,'Platão'),'AR':(A,'Aristóteles'),'HE':(A,'Helenismo: estoicismo, epicurismo e ceticismo'),
'AG':(M,'Patrística: Agostinho'),'TO':(M,'Escolástica: Tomás de Aquino e os universais'),
'RC':(O,'Renascimento e ciência moderna'),'MQ':(O,'Maquiavel'),'DE':(O,'Descartes'),'HU':(O,'Empirismo: Hume e Locke'),'HB':(O,'Hobbes, Locke e o contrato social'),'RO':(O,'Rousseau e o Iluminismo'),'KA':(O,'Kant'),
'MA':(C,'Marx e Hegel'),'NI':(C,'Nietzsche'),'FR':(C,'Escola de Frankfurt'),'FE':(C,'Existencialismo e fenomenologia'),'BE':(C,'Beauvoir e filosofia feminista'),'AE':(C,'Hannah Arendt'),'FO':(C,'Foucault e pós-estruturalismo'),'MB':(C,'Mbembe e pensamento decolonial'),'SI':(C,'Peter Singer e utilitarismo'),
'ET':(T,'Ética'),'TE':(T,'Ética e tecnologia'),'PO':(T,'Filosofia política e justiça'),'CO':(T,'Teoria do conhecimento'),'CI':(T,'Filosofia da ciência'),'LI':(T,'Lógica, argumentação e linguagem'),'ES':(T,'Estética')}
PADRAO={k:v.split() for k,v in {'Aristóteles':'AR','Ceticismo':'HE CO','Cícero':'HE PO','Helenismo e estoicismo':'HE ET','Heráclito':'OR','Lógica e argumentação':'LI','Origem da filosofia':'OR','Parmênides':'OR','Platão':'PL','Sócrates':'SO','Sócrates e os sofistas':'SO','Arendt':'AE PO','Beauvoir':'BE','Camus':'FE','Deleuze e Guattari':'FO','Derrida':'FO','Dussel e filosofia da libertação':'MB','Escola de Frankfurt':'FR','Estética':'ES','Filosofia da ciência':'CI','Filosofia da linguagem':'LI','Filosofia da mente':'CO','Foucault':'FO PO','Hegel':'MA','Heidegger':'FE','Husserl':'FE','Lugar de fala':'MB','Marx':'MA','Mbembe':'MB','Merleau-Ponty':'FE','Nietzsche':'NI ET','Peter Singer':'SI ET','Rawls':'PO','Sartre':'FE','Ética':'ET','Ética e tecnologia':'TE ET','Agostinho':'AG','Fé e razão':'TO AG','Querela dos universais':'TO','Tomás de Aquino':'TO','Contratualistas':'HB RO PO','Descartes':'DE CO','Hobbes':'HB PO','Hume':'HU CO','Kant':'KA','Locke':'HU','Maquiavel':'MQ PO','Mary Wollstonecraft':'RO BE','Montaigne':'RC','Montesquieu':'RO PO','Revolução Científica':'RC CI','Rousseau':'RO PO','Utilitarismo':'SI ET PO'}.items()}
_G='''AR ET: E2026_66 2025-2_12 X2025_90 E2024_57 2022-2_12 2019-2D2_03 2011-2D2_04 I03-15 I03-16 I03-18 I03-19
AR HE ET: C2024_52
AR PO: E2025_56 X2023_69 X2020_71 X2019_50
AR ET PO: E2020_74
LI: F2025_07
AR LI: U2025_59 2019-2D2_04
LI AR: 2009_03
AR CO: F2023_20 2012-2D2_02
AR OR: 2021-2G_09 2015-2D2_05
LI CI: J2022_01
OR AR: 2026-2_57 I01-07
OR MB: U2025_58
OR LI: U2024M_59
PL ES: U2026M_55 U2022_56
PL CO: 2024-2_15 2023-2_09 C2025_22 2020-2_11 2018-2D2_03 2015-2D2_08 2011-2D2_02 I02-01 I02-02 I02-05 I02-07
PL PO: E2025_81 2021-2G_11 X2021_49 X2020_73 X2025_69 I02-10 I02-11
SO PL: 2025-2_11 2013-2D2_03 I01-13
PL AR ET: G2026A_45
PL SO CO: I01-14
SO ET: D2020_57 X2019_52 I01-11
SO CO: I01-18
SO OR: E2022_69
OR PL: I01-06
SO PO: I01-09
OR: I01-10
FE ES: F2026_44
FE DE CO: E2023_75
FE CO: E2020_52
ES FE: E2022_77
FE: X2022_62
PO ET: X2023_90 X2018_83 C2027_71
PO FO ET: E2025_47
ET FO: X2025_58 E2019_46
PO: C2024_53 C2020_30
ET MB: X2024_59
ET BE: U2025M_59
CO TE: U2024M_58
ET HE: E2025_62
ET TE: X2025_74
TE CO: U2023_56
CI CO: U2027_55 U2022_60
CI LI: E2024_75 X2024_88
CO CI: X2019_51
LI CO: E2024_49
FR ET: C2027_70
FO MB PO: U2025M_58
KA ET: G2026B_45 U2026M_57 E2024_77 2023-2_14 2022-2C_11 2021-2M_15 D2020_55 2019-2D2_07 E2019_70 2013-2D2_09 I07-11 I07-12 I07-13 I07-15 I07-16
KA CO: 2025-2_16 2024-2_09 2021-2G_12 2018-2D2_09 2015-2D2_02 2012-2D2_09 2011-2D2_09 2009_09 I07-01 I07-02 I07-03 I07-05 I07-06 I07-08 I07-09
KA RO: 2017-2_13
NI ES: 2017-2_14 I11-02
NI CO: 2021-2G_13 I11-04
NI: I11-01 I11-05
MB FO: I16-07 I16-08 I16-10
AG CO: 2026-2_58 2024-2_10 2021-2M_11 2012-2D2_03 2009_04 I04-06
AG ET: D2020_72 E2019_64 X2025_83
AG PL: 2018-2D2_06 2022-2C_14 I04-03
AG PL CO: I04-08 2010-2D2_04
TO CO: 2022-2_13 I04-01 I04-13
TO PO: X2019_85
TO LI: 2017-2_11
DE RC: U2023_57 E2019_81
DE CO TE: U2021_59
HB RO PO: I09-06
HB AR PO: X2021_64
HU LI: U2025_55
HB PO: 2016-2D2_01 2009_07 U2025M_57
PO HB: E2020_79
ES RO: X2019_86'''
import re
Q={}
for l in _G.split('\n'):
    c,ids=l.split(': ');c=c.split();assert all(x in F for x in c),l
    for i in ids.split():
        i=re.sub(r'^I(?=\d\d-)','I-FIL-',i);assert i not in Q,i;Q[i]=c
