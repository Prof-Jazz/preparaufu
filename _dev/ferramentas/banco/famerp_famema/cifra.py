import os,json,glob,secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
key=bytes.fromhex(open('/home/claude/une/chave.hex').read().strip());aes=AESGCM(key)
P='/home/claude/fuv/env/push'
for f in glob.glob(P+'/*'): os.remove(f)
arqs=[('famerp.json','out/famerp.json','application/json'),('famema.json','out/famema.json','application/json')]
arqs+=[('docx/'+os.path.basename(f),f,'application/json') for f in sorted(glob.glob('out/docx/*.json'))]
arqs+=[('q/'+os.path.basename(f),f,'image/jpeg') for f in sorted(glob.glob('out/q/*.jpg'))]
idx=[];buf=b'';lst=[];n=0
def fecha():
    global buf,lst,n
    if not lst:return
    nm='b%03d.bin'%n;nonce=secrets.token_bytes(12)
    open(P+'/'+nm,'wb').write(nonce+aes.encrypt(nonce,buf,None));idx.append({'bloco':nm,'arquivos':lst});n+=1;buf=b'';lst=[]
for dst,src,tp in arqs:
    b=open(src,'rb').read()
    if len(buf)+len(b)>20_000_000:fecha()
    lst.append([dst,len(buf),len(b),tp]);buf+=b
fecha();json.dump(idx,open(P+'/indice.json','w'))
print(n,'blocos',sum(len(x['arquivos']) for x in idx),'arquivos')
