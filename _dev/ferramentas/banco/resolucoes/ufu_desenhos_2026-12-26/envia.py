"""Cifra {pacote:{id:{pos,a,png,cx,cy}}} e sobe no ramo tmp-envio; imprime o sha."""
import json,sys,os,re,base64,subprocess
from monta import *
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
RESP=set('2012-2D2_40 2018-2D2_40 2022-2_72 2024-2_67 2021-2G_80 2019-2D2_47 2022-2_17 2016-2D2_49 2023-2_76 2022-2_76 2024-2_79 2024-2_80 2022-2_74 2019-2D1_20 2019-2D1_19 2015-2D1_16 2025-2_24 2023-2_21 2018-2D1_14 2024-2_77 2021-2M_80 2021-2G_78 2012-2D2_49 2023-2_79 2013-2D2_44 2026-2_44 2015-2D2_46 2021-2G_20 2024-2_19 2024-2_20 2025-2_20'.split())
D={}
for d,f in(('MAT','mat.py'),('FIS','fis.py'),('QUI','qui.py')):
    for i in re.findall(r"@fig\('([^']+)'\)",open(f).read()):D[i]=d
assert set(D)==set(ids),set(D)^set(ids)
E={}
for i in ids:
    k,p=escolhe(i);w,h=Image.open(f'out/{i}.png').size;a=''
    pos='resp' if i in RESP else 'top' if k==0 else 'anc'
    if pos=='anc':
        a=re.match(r"[^$*\\=⋅√(^_{0-9<>&]*",re.sub(r'^\*\*','',p[k])).group(0).strip()[:40]
        if i=='2013-2D2_42':a='Os ciclanos'
        elif len(a)<5 or sum(x.replace('*','').startswith(a) for x in p)!=1:print('ancora ruim',i,repr(a),p[k][:60])
    m=min(1,1150/w) # largura maxima 5,75 pol
    E.setdefault(i.rsplit('_',1)[0]+'_'+D[i],{})[i]=dict(pos=pos,a=a,png='data:image/png;base64,'+base64.b64encode(open(f'out/{i}.png','rb').read()).decode(),cx=int(w*m/200*914400),cy=int(h*m/200*914400))
b=json.dumps(E,ensure_ascii=False).encode();k=bytes.fromhex(open('/home/claude/une/chave.hex').read().strip());n=os.urandom(12)
print(len(E),sum(map(len,E.values())),{d:list(D.values()).count(d) for d in('MAT','FIS','QUI')},max(x['cx']/914400 for v in E.values() for x in v.values()))
if os.environ.get('GO'):
    open('/tmp/envio3/r.bin','wb').write(n+AESGCM(k).encrypt(n,b,None))
    c=lambda *a:subprocess.run(a,cwd='/tmp/envio3',check=True,capture_output=True,text=True).stdout
    c('git','add','-A');c('git','-c','user.name=Prof-Jazz','commit','-m','envio');c('git','push','-f','origin','HEAD:tmp-envio');print(c('git','rev-parse','HEAD'))
