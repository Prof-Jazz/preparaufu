import json,pymupdf as f,sys
B='/home/claude/enem/'
M=json.load(open(B+'work/pref.json')); P="/mnt/user-data/uploads/PROVAS ENEM/"
by={}
for k,p in M.items(): by.setdefault(p,[]).append(k)
for p,ks in by.items():
    if len(sys.argv)>1 and p not in sys.argv[1:]: continue
    ks.sort(key=lambda k: ('D2' in k or 'D6' in k))
    out=f.open(); Q={}
    for k in ks:
        off=len(out); src=f.open(P+k.replace(k[:5],k[:5]+'PV_',1)+'.pdf'); out.insert_pdf(src)
        q=json.load(open(B+f'work/q/{k}.json'))
        for n,v in q.items():
            v['reg']={f"{int(a.split('|')[0])+off}|{a.split('|')[1]}":b for a,b in v['reg'].items()}
            v['src']=k; Q[n]=v
    out.save(B+f'pdf/{p}.pdf'); json.dump(Q,open(B+f'work/q{p}.json','w'),ensure_ascii=False); print(p,len(Q),len(out))
