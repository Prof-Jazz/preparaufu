import sys;sys.path.insert(0,'/home/claude/ita/work')
from figr import *
import figr
from figf import S,cota,solo,VD
FIG.clear();R3=s(3)
rad=np.radians
def P_(a,r=1,o=(0,0)):return np.array([o[0]+r*np.cos(rad(a)),o[1]+r*np.sin(rad(a))])
def roda(f):
    import os
    for n in (sys.argv[1:] or list(FIG)):
        plt.close('all')
        try:FIG[n]();plt.gcf().savefig(f'out/{n}.png',dpi=200,bbox_inches='tight',pad_inches=.05,facecolor='white')
        except Exception as e:print('ERRO',n,repr(e))
    os.system('cd out; mogrify -colors 64 -strip *.png');print(len(FIG))
def folha(ns,out,n=5,W=380,H=330):
    from PIL import Image,ImageDraw
    r=(len(ns)+n-1)//n;S_=Image.new('RGB',(W*n,H*r),'white')
    for j,i in enumerate(ns):
        im=Image.open(f'out/{i}.png').convert('RGB');im.thumbnail((W-10,H-25));x,y=W*(j%n),H*(j//n);S_.paste(im,(x+5,y+18));ImageDraw.Draw(S_).text((x+5,y+3),i,fill='red')
    S_.save(out)
