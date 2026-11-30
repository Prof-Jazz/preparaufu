import json,asyncio,glob,os,io
from playwright.async_api import async_playwright
from PIL import Image
os.makedirs('out/q',exist_ok=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch();pg=await br.new_page(viewport={'width':680,'height':900},device_scale_factor=1.5)
        await pg.goto('file:///home/claude/ined/render.html');n=0
        for f in sorted(glob.glob('out/docx/*.json')):
            for i,fr in json.load(open(f)).items():
                dst='out/q/%s.jpg'%i
                if os.path.exists(dst):continue
                await pg.evaluate('fr=>rend(fr)',{'x':fr['x'],'img':fr['img']})
                await pg.evaluate('()=>Promise.all([...document.images].map(im=>im.complete?1:new Promise(r=>{im.onload=im.onerror=r})))')
                png=await pg.locator('#box').screenshot()
                im=Image.open(io.BytesIO(png)).convert('RGB')
                bg=Image.new('RGB',(im.width+30,im.height+30),'white');bg.paste(im,(15,15))
                bg.save(dst,'JPEG',quality=72,optimize=True);n+=1
        print('feitas',n)
        await br.close()
asyncio.run(main())
