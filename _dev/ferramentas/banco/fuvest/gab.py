import re,json,subprocess
V={2021:'V',2022:'V',2023:'K',2024:'K',2025:'V1',2026:'V1'}
out={}
for y,v in V.items():
    t=subprocess.run(['pdftotext','-f','1','-l','1','-layout',f'pdf/fuvest{y}_1fase_gabarito.pdf','-'],capture_output=True,text=True).stdout
    lines=t.splitlines()
    hdr=[l for l in lines if 'PROVA' in l and ('V' in l)][-1]
    names=re.findall(r'PROVA (\w+)',hdr)
    idx=names.index(v)
    g={}
    for l in lines:
        toks=re.findall(r'(\d{1,2})\s+([A-E\*X]|AN\w*)',l)
        if len(toks)>=2*len(names)-1:
            # tokens alternate: for each prova: q1 g1 q2 g2
            for k in range(len(names)):
                if k!=idx: continue
                for (q,a) in toks[2*k:2*k+2]: g[int(q)]=a
    assert len(g)==90,(y,len(g))
    out[y]=g
json.dump(out,open('work/gab.json','w'))
for y in out: print(y,''.join(out[y][i] for i in range(1,91)))
