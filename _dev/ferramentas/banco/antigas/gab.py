import sys,re,subprocess
def le(path):
    t=subprocess.run(['pdftotext','-layout',path,'-'],capture_output=True,text=True).stdout
    g={}
    for ln in t.split('\n'):
        P=re.findall(r'(?<![\d])(\d{1,2})\s+(N\*|[A-D])(?![a-zà-ú])',ln)
        if len(P)>=3 and len({p[0] for p in P})==1:
            g.setdefault(int(P[0][0]),'N' if P[0][1].startswith('N') else P[0][1])
    return g
if __name__=='__main__':
    for p in sys.argv[1:]:
        g=le(p);ks=sorted(g)
        print(p.split('/')[-1][:45].ljust(45),len(g),(ks[0],ks[-1]) if ks else '-','faltam',[k for k in range(ks[0],ks[-1]+1) if k not in g] if ks else '-','anuladas',[k for k,v in g.items() if v=='N'])
