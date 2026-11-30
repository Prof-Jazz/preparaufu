import json,sys,asyncio
from playwright.async_api import async_playwright
ids=sys.argv[1:]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch();pg=await br.new_page(viewport={'width':660,'height':900},device_scale_factor=1)
        await pg.goto('file:///home/claude/ined/render.html')
        for spec in ids:
            i,kind=spec.split(':')
            b='ined_'+'_'.join(i.split('-')[1:3])
            dd=json.load(open('out/docx/%s.json'%b)); i=i if i in dd else list(dd)[0]; fr=dd[i]
            await pg.evaluate('fr=>rend(fr)',{'x':fr['x'] if kind=='q' else fr['r'],'img':fr['img']})
            await pg.wait_for_timeout(150)
            await pg.locator('#box').screenshot(path='shots/%s_%s.png'%(i,kind))
        await br.close()
asyncio.run(main())
