import json,re,sys
for y in sys.argv[1:]:
    Q=json.load(open(f'work/q{y}.json'));bad=[]
    for n,v in sorted(Q.items(),key=lambda a:int(a[0])):
        x=v['x']
        alts=re.findall(r'<w:t xml:space="preserve">([A-E])\)\t?</w:t>',x)
        alts+= re.findall(r'<w:t xml:space="preserve">([A-E])\)<',x)
        tab=re.findall(r'<w:t xml:space="preserve">\(([A-E])\)\s*</w:t>',x)
        L=sorted(set(alts)) or sorted(set(tab))
        if L!=list('ABCDE'): bad.append((n,'alts',''.join(L) or '-',''.join(alts),''.join(tab)))
        if len(v['txt'])<40: bad.append((n,'curto',v['txt'][:60]))
    print(y,len(Q),'problemas:',len(bad));[print('  ',b) for b in bad]
