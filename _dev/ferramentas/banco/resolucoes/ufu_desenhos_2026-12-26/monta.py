import sys,json,re,glob,os,base64
sys.path.insert(0,'/tmp')
from ler import P,RF,lin
from PIL import Image
sys.argv=['x']
ids=[os.path.basename(f)[:-4] for f in glob.glob('out/*.png')]
def pars(i):
    v=P.get(i)
    if v and v.get('r'):
        r=re.sub(r'<w:tbl>.*?</w:tbl>','<w:p><w:t>[tabela]</w:t></w:p>',v['r'],flags=re.S);return [lin(x) for x in re.findall(r'<w:p[ >].*?</w:p>',r,flags=re.S)]
    return [b if isinstance(b,str) else '= '+str(b[1]) for b in RF[i]['r']]
def ini(s):
    s=re.split(r'[$*\\=⋅√(^_{]',s)[0] if not s.startswith(('$','*')) else '';return s
OUT={};
def escolhe(i):
    p=pars(i)
    for k in range(len(p)-1):
        if p[k].rstrip().endswith('.') and not p[k].startswith('=') and re.match(r'["“*]*[A-ZÀ-Ú]',p[k+1]) and not p[k+1].startswith('Resposta'):return k+1,p
        if k>=3:break
    return 0,p
if __name__=='__main__':
    for i in sorted(ids,key=lambda x:x):
        k,p=escolhe(i);print(i,k,'|',(p[k-1][-90:] if k else 'TOPO: '+p[0][:90]).replace('\n',' '),'>>',p[k][:45])
    print(len(ids))
