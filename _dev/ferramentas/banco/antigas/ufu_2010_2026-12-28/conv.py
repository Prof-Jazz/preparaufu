import sys,json,re,collections
sys.path.insert(0,'/home/claude/ufu')
import extract as E
seg=json.load(open('segs_antigas.json'));E.SEG.update(seg)
RESP=re.compile(r'<w:p>(?:(?!</w:p>).)*?(?:respond\w*\s+(?:à|a)s?\s+quest(?:õ|o)es|orienta\w*\s+as\s+quest(?:õ|o)es\s+de\s+n)(?:(?!</w:p>).)*?</w:p>',re.S|re.I)
docs={};res={};mm=[]
only=sys.argv[1:]
for i in seg:
    if only and i not in only: continue
    try:
        x,imgs,m=E.convert(i,docs)
    except Exception as e:
        print('ERRO',i,repr(e));x,imgs,m=None,{},True
    if x:
        x=RESP.sub('',x)
        x=re.sub(r'(<w:t xml:space="preserve">\t</w:t></w:r><w:r><w:rPr>(?:(?!</w:rPr>).)*</w:rPr><w:t xml:space="preserve">) +',r'\1',x)
    res[i]={'x':x,'img':imgs,'m':bool(m) or x is None}
    if res[i]['m']: mm.append(i)
old=json.load(open('conv.json')) if only else {}
old.update(res);json.dump(old,open('conv.json','w'))
print('convertidas',len(res),'precisam de conversão manual',len(mm));print(collections.Counter(i.split('_')[0] for i in mm));print(mm)
print('UNCOV',E.UNCOV[:20])
