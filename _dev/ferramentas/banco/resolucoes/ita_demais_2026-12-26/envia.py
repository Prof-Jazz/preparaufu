"""Uso: python3 work/envia.py FIS  -> cifra {pacote:{id:{r,img}}} e sobe no ramo tmp-envio; imprime o sha."""
import json,sys,os,subprocess
sys.path.insert(0,'/home/claude/ita/work')
from rlib import build,blocos,imagens
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
P={};R={}
for D in sys.argv[1:]:
  for i,v in json.load(open(f'work/R_{D}.json')).items():R[i]=v;P.setdefault(f'ita{i[1:5]}_{D}',{})[i]={'r':build(blocos(v)),'img':imagens(v)}
b=json.dumps(P,ensure_ascii=False).encode();k=bytes.fromhex(open('/home/claude/une/chave.hex').read().strip());n=os.urandom(12)
open('/tmp/envio3/r.bin','wb').write(n+AESGCM(k).encrypt(n,b,None))
c=lambda *a:subprocess.run(a,cwd='/tmp/envio3',check=True,capture_output=True,text=True).stdout
c('git','add','-A');c('git','-c','user.name=Prof-Jazz','commit','-m','envio');c('git','push','-f','origin','HEAD:tmp-envio')
print(len(R),len(b),{p:len(x) for p,x in P.items()},c('git','rev-parse','HEAD'))
