import json,glob,re,sys
from lxml import etree
M='{http://m}';W='{http://w}'
def f(e):
    t=e.tag
    if not isinstance(t,str):return ''
    n=t.split('}')[1]; k=lambda x:''.join(f(c) for c in e.findall(M+x))
    if t.startswith(M):
        if n=='t':return e.text or ''
        if n=='f':return '(('+k('num')+')/('+k('den')+'))'
        if n=='sSup':return k('e')+'^{'+k('sup')+'}'
        if n=='sSub':return k('e')+'_{'+k('sub')+'}'
        if n=='sSubSup':return k('e')+'_{'+k('sub')+'}^{'+k('sup')+'}'
        if n=='rad':return 'root['+k('deg')+']{'+k('e')+'}'
        if n=='nary':
            c=e.find('.//'+M+'chr');return (c.get(M+'val') if c is not None else 'INT')+'_{'+k('sub')+'}^{'+k('sup')+'}'+k('e')
        if n=='bar':return 'bar{'+k('e')+'}'
        if n=='acc':
            c=e.find('.//'+M+'chr');return 'acc'+(c.get(M+'val') if c is not None else '^')+'{'+k('e')+'}'
        if n=='d':
            p=e.find(M+'dPr');b='(';z=')'
            if p is not None:
                x=p.find(M+'begChr');y=p.find(M+'endChr');b=x.get(M+'val') if x is not None else b;z=y.get(M+'val') if y is not None else z
            return b+','.join(f(c) for c in e.findall(M+'e'))+z
        if n=='m':return ' ; '.join(' & '.join(f(c) for c in r.findall(M+'e')) for r in e.findall(M+'mr'))
        if n=='eqArr':return ' ; '.join(f(c) for c in e.findall(M+'e'))
        if n.endswith('Pr'):return ''
    if n=='t':return e.text or ''
    if n=='tab':return ' '
    if n=='tc':return ''.join(f(c) for c in e)+' | '
    s=''.join(f(c) for c in e)
    return s+('\n' if n in('p','tr') else '')
def lin(x):
    imgs=re.findall(r'\{\{IMG[^}]*\}\}',x)
    x=re.sub(r'<(/?)([a-z0-9]+):',lambda m:'<'+m[1]+m[2]+':',x)
    ns=set(re.findall(r'[<\s/]([a-z0-9]+):[a-zA-Z]',x))
    r=etree.fromstring(('<r '+' '.join(f'xmlns:{a}="http://{a}"' for a in (ns|{'w','m'})-{'xml'})+'>'+x+'</r>').encode())
    return ''.join(f(c) for c in r)
if __name__=='__main__':
    D=sys.argv[1]
    for a in sys.argv[2:]:
        P=json.load(open(f'out/docx/ita{a}_{D}.json'))
        for i in P:
            print('##',i);print(re.sub(r'\n+','\n',lin(P[i]['x'])).strip())
