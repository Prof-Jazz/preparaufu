import json,sys,asyncio,io
from playwright.async_api import async_playwright
from PIL import Image
import glob
C={}
for f in glob.glob('docx/*.json'): C.update(json.load(open(f)))
ids=sys.argv[1:] or list(C)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=await br.new_page(viewport={'width':680,'height':900},device_scale_factor=1.5)
        await pg.goto('file:///home/claude/ined/render.html')
        for i in ids:
            fr=C[i]
            await pg.evaluate('fr=>rend(fr)',{'x':fr['x'],'img':fr['img']})
            await pg.evaluate('()=>Promise.all([...document.images].map(im=>im.complete?1:new Promise(r=>{im.onload=im.onerror=r})))')
            await pg.wait_for_timeout(80)
            png=await pg.locator('#box').screenshot()
            a=Image.open(io.BytesIO(png)).convert('RGB');b=Image.open('out/%s.jpg'%i).convert('RGB')
            b=b.resize((a.width,int(b.height*a.width/b.width)))
            o=Image.new('RGB',(a.width*2+30,max(a.height,b.height)),'#888');o.paste(a,(0,0));o.paste(b,(a.width+30,0))
            o.save('fin/%s.jpg'%i,quality=80)
        await br.close()
asyncio.run(main())
