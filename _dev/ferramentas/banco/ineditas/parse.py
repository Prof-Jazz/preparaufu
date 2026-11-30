import zipfile,re,sys,json,glob,os
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS={'w':W}
def T(el): return ''.join(el.itertext()) if False else ''.join(t.text or '' for t in el.iter('{%s}t'%W))
def parse(path):
    z=zipfile.ZipFile(path);doc=etree.fromstring(z.read('word/document.xml'))
    body=doc.find('w:body',NS)
    chap=None;qs=[];sec='q';gab={};res={};chaps=[];curres=None
    for el in body:
        tag=etree.QName(el).localname
        if tag=='p':
            t=T(el).strip()
            if re.match(r'^GABARITO\s*$',t):sec='g';continue
            if re.match(r'^RESOLU[ÇC][ÕO]ES\s*$',t):sec='r';continue
            m=re.match(r'^CAP[ÍI]TULO\s+(\d+)\s*[–-]\s*(.+)$',t,re.I) or (re.match(r'^Cap[íi]tulo\s+(\d+)\s*[–-]\s*(.+)$',t))
            if m:
                chap=int(m.group(1))
                if sec=='q':chaps.append((chap,m.group(2).strip()))
                curres=None;continue
            if sec=='g' and chap:
                for n,l in re.findall(r'(\d+)\s*[-–]\s*([A-E])\b',t):gab[(chap,int(n))]=l
            if sec=='r' and chap:
                m=re.match(r'^Quest[ãa]o\s+(\d+)\s*[–-]\s*Gabarito:?\s*([A-E])',t)
                if m:curres=(chap,int(m.group(1)));res[curres]={'g':m.group(2),'p':[el]}
                elif curres and t:res[curres]['p'].append(el)
                elif curres and not t: pass
        elif tag=='tbl' and sec=='q':
            t=T(el)
            for m in re.finditer(r'QUEST[ÃA]O\s+(\d+)(\s*\(([^)]*)\))?',t):
                pass
            m=re.search(r'QUEST[ÃA]O\s+(\d+)(\s*\((UFU[^)]*)\))?',t)
            if m: qs.append({'chap':chap,'n':int(m.group(1)),'ufu':m.group(3),'tbl':el,'txt':t})
    return z,chaps,qs,gab,res
if __name__=='__main__':
    tot=0
    for f in sorted(glob.glob('/home/claude/ined/src/*.docx')):
        z,chaps,qs,gab,res=parse(f)
        ufu=[q for q in qs if q['ufu']];
        miss=[(q['chap'],q['n']) for q in qs if (q['chap'],q['n']) not in gab]
        mres=[(q['chap'],q['n']) for q in qs if not q['ufu'] and (q['chap'],q['n']) not in res]
        dif=[(k,gab.get(k),res[k]['g']) for k in res if gab.get(k)!=res[k]['g']]
        multi=[(q['chap'],q['n']) for q in qs if len(re.findall(r'QUEST[ÃA]O\s+\d+',q['txt']))>1]
        tot+=len(qs)-len(ufu)
        print(os.path.basename(f)[:40],'caps',len(chaps),'q',len(qs),'ufu',len(ufu),'gab',len(gab),'res',len(res),'semgab',miss[:3],'semres',mres[:3],'gab!=res',dif[:3],'multi',multi[:3])
    print('ineditas',tot)
