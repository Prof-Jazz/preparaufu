import zipfile,glob,re,collections
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';NS={'w':W}
for f in sorted(glob.glob('src/*.docx')):
    d=etree.fromstring(zipfile.ZipFile(f).read('word/document.xml'))
    c=collections.Counter();ex={}
    for p in d.iter('{%s}p'%W):
        st=p.find('w:pPr/w:pStyle',NS);s=st.get('{%s}val'%W) if st is not None else '-'
        t=''.join(x.text or '' for x in p.iter('{%s}t'%W)).strip()
        if s!='-' :
            c[s]+=1; ex.setdefault(s,[]).append(t[:50])
    print(f[4:30],{k:(v,ex[k][:3]) for k,v in c.items()})
