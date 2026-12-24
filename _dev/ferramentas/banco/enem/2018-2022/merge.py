import re,json,pymupdf as f,sys
B='/home/claude/en2/'
for p in ['E2018','X2018','E2019','X2019','E2020','X2020','D2020','E2021','X2021','E2022','X2022']:
    if len(sys.argv)>1 and p not in sys.argv[1:]: continue
    out=f.open();Q={}
    for k in [f'{p}_D1',f'{p}_D2']+(['D2020E_D1'] if p=='D2020' else []):
        off=len(out);src=f.open(B+f'src/{k}.pdf');out.insert_pdf(src);q=json.load(open(B+f'work/q/{k}.json'))
        for n,v in q.items():
            if k=='D2020E_D1':
                if int(n)>5: continue
                n=str(int(n)+200)
            v['reg']={f"{int(a.split('|')[0])+off}|{a.split('|')[1]}":b for a,b in v['reg'].items()};v['src']=k;v['x']=re.sub(r'[\x00-\x08\x0b-\x1f\x7f-\x9f]','',v['x']);v['txt']=re.sub(r'[\x00-\x08\x0b-\x1f\x7f-\x9f]','',v['txt']);Q[n]=v
    out.save(B+f'pdf/{p}.pdf');json.dump(Q,open(B+f'work/q{p}.json','w'),ensure_ascii=False);print(p,len(Q),len(out),'|',Q['201']['txt'][:50],'|',Q['1']['txt'][:50])
