import re,sys,json
def parse(path):
    out=[];disc=None;pend=None
    for line in open(path,encoding='utf-8'):
        m=re.match(r'^\s*([A-Za-zÀ-ú][A-Za-zÀ-ú\. ]+?)\s{2,}\d',line)
        lab=re.match(r'^\s*([A-ZÀ-Úa-zà-ú][A-Za-zÀ-ú\. ]+?)\s*$',line)
        pairs=re.findall(r'(?<!\S)(\d{1,2})\s+(\*?[A-DN]\*?)(?!\S)',line)
        if pairs:
            q,a=pairs[0]; out.append([int(q),a])
        elif re.match(r'^\s*(\*?[A-DN]\*?)\s{3,}\*?[A-DN]',line):  # letras numa linha, número na seguinte
            pend=line.split()[0]
        elif pend and re.match(r'^\s*\d{1,2}\s{3,}\d',line):
            out.append([int(line.split()[0]),pend]);pend=None
    return out
if __name__=="__main__":
  for p in sys.argv[1:]:
    r=parse(p); print(p.split('/')[-1], len(r)); print(' '.join(f"{q}{a}" for q,a in r))
