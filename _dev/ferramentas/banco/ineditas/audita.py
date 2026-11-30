import json,os,sys,asyncio,glob,collections
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch();pg=await br.new_page(viewport={'width':700,'height':900})
        await pg.goto('file:///home/claude/ined/render.html');res={};prob=collections.Counter();ex=collections.defaultdict(list)
        for f in sorted(glob.glob('out/docx/*.json')):
            d=json.load(open(f))
            for i,fr in d.items():
                for kind,frag in (('q',{'x':fr['x'],'img':fr['img']}),('r',{'x':fr['r'],'img':fr['img']})):
                    if kind=='r' and not fr['r']:continue
                    r=await pg.evaluate('fr=>rend(fr)',frag);res[i+kind]=r
                    for k in ('erro',):
                        if r.get(k):prob['erro_'+kind]+=1;ex['erro_'+kind].append(i)
                    for k in r.get('desc',[]):prob['desc:'+k]+=1;ex['desc:'+k].append(i)
                    if r.get('faltou'):prob['faltou_'+kind]+=1;ex['faltou_'+kind].append(i)
                    if r.get('ov'):prob['estouro_'+kind]+=1;ex['estouro_'+kind].append(i)
        json.dump(res,open('audit.json','w'))
        for k,v in prob.most_common():print(k,v,ex[k][:6])
        await br.close()
asyncio.run(main())
