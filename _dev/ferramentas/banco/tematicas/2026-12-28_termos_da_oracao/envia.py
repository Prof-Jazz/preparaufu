"""Cifra o lote (questões, lista e prints) e sobe no ramo tmp-envio; imprime o sha."""
import json,os,base64,subprocess
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
L=[{k:v for k,v in o.items() if k[0]!='_'} for o in json.load(open('L.json'))];R4=json.load(open('R4.json'));Q=json.load(open('Q.json'))
assert len({o['i'] for o in L})==len(Q)==16
J={i:base64.b64encode(open(f'../rv/q/{i}.jpg','rb').read()).decode() for i in Q}
b=json.dumps({'L':L,'Q':Q,'J':J,'R4':R4},ensure_ascii=False).encode();k=bytes.fromhex(open('/home/claude/une/chave.hex').read().strip());n=os.urandom(12)
open('/tmp/envio3/r.bin','wb').write(n+AESGCM(k).encrypt(n,b,None))
c=lambda *a:subprocess.run(a,cwd='/tmp/envio3',check=True,capture_output=True,text=True).stdout
c('git','add','-A');c('git','-c','user.name=Prof-Jazz','commit','-m','envio');c('git','push','-f','origin','HEAD:tmp-envio');print(len(b),c('git','rev-parse','HEAD'))
