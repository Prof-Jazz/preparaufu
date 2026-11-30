import json,re
from xml.sax.saxutils import escape as e
P0='<w:pPr><w:keepLines/><w:spacing w:after="40" w:before="0" w:line="269" w:lineRule="auto"/>%s<w:jc w:val="%s"/></w:pPr>'
def par(txt,jc='both',ind=''):
    return '<w:p>'+(P0%(ind,jc))+''.join('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>'%('<w:rPr><w:b/></w:rPr>' if b else '',e(t)) for t,b in txt)+'</w:p>'
def mr(t,p=False): return '<m:r>%s<m:t xml:space="preserve">%s</m:t></m:r>'%('<m:rPr><m:sty m:val="p"/></m:rPr>' if p else '',e(t))
def frac(n,d): return '<m:f><m:fPr><m:type m:val="bar"/></m:fPr><m:num>%s</m:num><m:den>%s</m:den></m:f>'%(n,d)
def sub(b,s): return '<m:sSub><m:e>%s</m:e><m:sub>%s</m:sub></m:sSub>'%(mr(b),mr(s,True))
def eq(*partes): return '<w:p>'+(P0%('<w:ind w:left="283"/>','left'))+'<m:oMathPara><m:oMathParaPr><m:jc m:val="left"/></m:oMathParaPr><m:oMath>'+''.join(partes)+'</m:oMath></m:oMathPara></w:p>'
T=lambda s:mr(s,True)

r1=par([('Alternativa C',True)],'left')+\
par([('O calor Q fornecido ao álcool (massa m, aquecido em 40 °C) é:',False)])+\
eq(T('Q = '),mr('m'),T(' ⋅ 0,60 ⋅ 40 = 24 '),mr('m'))+\
par([('A massa de gelo é ',False),('m/4',False),('. Primeiro, o gelo precisa ser aquecido de –20 °C a 0 °C e, depois, fundido:',False)])+\
eq(sub('Q','aquecimento'),T(' = '),frac(mr('m'),T('4')),T(' ⋅ 0,50 ⋅ 20 = 2,5 '),mr('m'))+\
eq(sub('Q','fusão'),T(' = '),frac(mr('m'),T('4')),T(' ⋅ 80 = 20 '),mr('m'))+\
par([('Até a fusão completa são necessários 2,5m + 20m = 22,5m, menos que os 24m disponíveis: todo o gelo se funde, e sobram 24m – 22,5m = 1,5m para aquecer a água resultante, de massa m/4:',False)])+\
eq(T('1,5 '),mr('m'),T(' = '),frac(mr('m'),T('4')),T(' ⋅ 1,0 ⋅ Δ'),mr('θ'),T('  ⇒  Δ'),mr('θ'),T(' = 6,0 °C'))+\
par([('Assim, todo o gelo se funde e a água resultante fica a 6,0 °C.',False)])+\
par([('Desprezar o aquecimento do gelo até 0 °C deixa 4m para a água e leva a 16 °C (A). Usar 1,0 cal/(g·°C) também para o gelo eleva o aquecimento para 5m, e o calor restante (19m) fundiria apenas 95% do gelo (B). Dividir o calor restante pela massa m, e não pela massa de água m/4, leva a 1,5 °C (D).',False)])

r2=par([('Alternativa B',True)],'left')+\
par([('Com volume constante e o gás ideal, a pressão é proporcional à quantidade de gás e à temperatura absoluta (pV = nRT). As temperaturas em kelvins são 27 °C = 300 K e 87 °C = 360 K. Sem a válvula, a pressão a 360 K seria:',False)])+\
eq(sub('p','360'),T(' = 3,6 ⋅ '),frac(T('360'),T('300')),T(' ≈ 4,3 atm'))+\
par([('Como esse valor passa de 4,0 atm, a válvula se abre e deixa escapar gás até que a pressão volte a 4,0 atm, a 360 K. A fração da quantidade inicial de gás que permanece na lata é:',False)])+\
eq(frac(sub('n','final'),sub('n','inicial')),T(' = '),frac(frac(T('4,0'),T('360')),frac(T('3,6'),T('300'))),T(' ≈ 0,926'))+\
par([('Portanto, escapam cerca de 7% do gás. À noite, a lata volta a 300 K com essa quantidade reduzida de gás, e a válvula permanece fechada (a pressão fica abaixo de 4,0 atm):',False)])+\
eq(T('p = 4,0 ⋅ '),frac(T('300'),T('360')),T(' ≈ 3,3 atm'))+\
par([('Comparar só as pressões, sem considerar a mudança de temperatura (1 – 3,6/4,0), leva a 10% (A e D). Supor que a pressão volte ao valor inicial de 3,6 atm (C e D) ignora que parte do gás escapou.',False)])

Q=json.load(open('q.json'))
for x in Q:
    if x['i']=='I-FIS1-02-13':x['r']=r1;x['img']={k:v for k,v in x['img'].items() if not k.startswith('R')};x['rtxt']='(reescrita)'
    if x['i']=='I-FIS1-04-01':x['r']=r2;x['img']={k:v for k,v in x['img'].items() if not k.startswith('R')};x['rtxt']='(reescrita)'
json.dump(Q,open('q.json','w'),ensure_ascii=False)
print('ok')
