"""Junta os arquivos em blocos (~20 MB), cifra cada bloco com AES-GCM e grava um índice.
Bloco = nonce(12) + AES-GCM(concatenação dos arquivos). Índice: [{bloco, arquivos:[[caminho_no_bucket, inicio, tamanho, tipo]]}]"""
import os,json,glob,secrets,sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
key=secrets.token_bytes(32);open('/home/claude/ined/chave.hex','w').write(key.hex())
aes=AESGCM(key);os.makedirs('blobs',exist_ok=True)
arqs=[('ineditas.json','out/ineditas.json','application/json')]
arqs+=[('docx/'+os.path.basename(f),f,'application/json') for f in sorted(glob.glob('out/docx/*.json'))]
#arqs+=[('q/'+os.path.basename(f),f,'image/jpeg') for f in sorted(glob.glob('out/q/*.jpg'))]
idx=[];buf=b'';lst=[];n=0
def fecha():
    global buf,lst,n
    if not lst:return
    nm='b%03d.bin'%n;nonce=secrets.token_bytes(12)
    open('blobs/'+nm,'wb').write(nonce+aes.encrypt(nonce,buf,None));idx.append({'bloco':nm,'arquivos':lst});n+=1;buf=b'';lst=[]
for dst,src,tp in arqs:
    b=open(src,'rb').read()
    if len(buf)+len(b)>20_000_000:fecha()
    lst.append([dst,len(buf),len(b),tp]);buf+=b
fecha()
json.dump(idx,open('blobs/indice.json','w'))
print(n,'blocos',sum(len(x['arquivos']) for x in idx),'arquivos')
