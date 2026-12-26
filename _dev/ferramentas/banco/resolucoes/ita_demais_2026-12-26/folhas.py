import json,sys
from PIL import Image,ImageDraw
R=list(json.load(open(f'/home/claude/ita/work/R_{sys.argv[1]}.json')))
W,H=1500,1950;pg=[];S=Image.new('RGB',(W,H),'#999');x=y=0;cw=W//3
for i in R:
    im=Image.open(f'/home/claude/ita/rv/r/{i}.jpg').convert('RGB');im=im.resize((cw-6,int(im.height*(cw-6)/im.width)))
    if y+im.height+14>H and y>0:
        x+=cw;y=0
        if x+cw>W:pg.append(S);S=Image.new('RGB',(W,H),'#999');x=0
    ImageDraw.Draw(S).text((x+4,y),i,fill='#ff0');S.paste(im,(x+3,y+12));y+=im.height+16
pg.append(S)
for k,s in enumerate(pg):s.save(f'/tmp/v{k}.jpg',quality=85)
print(len(pg))
