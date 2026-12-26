from base import *
from rdkit import Chem
from rdkit.Chem.Draw import rdMolDraw2D
from PIL import Image,ImageChops
import io
def graf(w,h,xl,yl,x,y):
    f,ax=plt.subplots(figsize=(w,h));ax.set_xlim(*x);ax.set_ylim(*y);ax.set_xlabel(xl);ax.set_ylabel(yl);ax.spines[['top','right']].set_visible(False);f.subplots_adjust(.16,.19,.97,.95);return ax
CR=(.98,.80,.76);CA=(.78,.87,.97);CV=(.80,.93,.84);CY=(.99,.91,.68)
def mol(smi,hl=(),esc=38,rot=0,ast=None,w=1100,h=800,me=True):
    m=Chem.MolFromSmiles(smi);d=rdMolDraw2D.MolDraw2DCairo(w,h);o=d.drawOptions();o.useBWAtomPalette();o.fixedBondLength=esc;o.bondLineWidth=2;o.minFontSize=18;o.maxFontSize=20;o.explicitMethyl=me;o.dummiesAreAttachments=True;o.highlightRadius=.32;o.rotate=rot;o.annotationFontScale=1.1;o.setAnnotationColour((.75,.22,.17))
    for a in m.GetAtoms():
        if a.GetSymbol()=='N' and a.GetTotalNumHs()==1 and a.GetDegree()==2:o.atomLabels[a.GetIdx()]='NH'
    at={};bo={}
    for sm,c in hl:
        for t in m.GetSubstructMatches(Chem.MolFromSmarts(sm)):
            for i in t:at[i]=c
            for b in m.GetBonds():
                if b.GetBeginAtomIdx() in t and b.GetEndAtomIdx() in t:bo[b.GetIdx()]=c
    if ast:
        for t in m.GetSubstructMatches(Chem.MolFromSmarts(ast)):m.GetAtomWithIdx(t[0]).SetProp('atomNote','*')
    rdMolDraw2D.PrepareAndDrawMolecule(d,m,highlightAtoms=list(at),highlightAtomColors=at,highlightBonds=list(bo),highlightBondColors=bo);d.FinishDrawing()
    im=Image.open(io.BytesIO(d.GetDrawingText())).convert('RGB');b=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox();return im.crop((b[0]-6,b[1]-6,b[2]+6,b[3]+6))
def linha(itens,legs=None,cores=None,dpi=105,gap=26,lin=1):
    px=[i.width if not isinstance(i,str) else 46 for i in itens];tot=sum(px)+gap*(len(itens)-1)
    if legs:tot=max(tot,0)
    alt=max(i.height for i in itens if not isinstance(i,str));bot=(24*lin+6) if legs else 4;H=alt+bot+6;f=plt.figure(figsize=(tot/dpi,H/dpi));x=0
    for k,i in enumerate(itens):
        if isinstance(i,str):f.text((x+px[k]/2)/tot,(bot+alt/2)/H,i,ha='center',va='center',fontsize=15)
        else:a=f.add_axes([x/tot,(bot+(alt-i.height)/2)/H,i.width/tot,i.height/H]);a.imshow(i,interpolation='lanczos');a.axis('off')
        if legs and legs[k]:f.text((x+px[k]/2)/tot,bot*.5/H,legs[k],ha='center',va='center',fontsize=11,color=(cores or {}).get(k,A))
        x+=px[k]+gap
def chaves(it):
    """legenda colorida abaixo da figura atual"""
    f=plt.gcf();n=len(it)
    for k,(c,t) in enumerate(it):f.text((k+.5)/n,-.06,'■',color=c,ha='right',va='center',fontsize=15,fontfamily='DejaVu Sans');f.text((k+.5)/n,-.06,'  '+t,ha='left',va='center',fontsize=11)
@fig('2021-2M_75')
def _():
    ax=nova(-1,9.6,-.9,6.3,3.9);S(ax,(0,0),(0,6),G,lw=1);S(ax,(0,0),(9.2,0),G,lw=1);T(ax,(0,6),'energia',(27,-2),G,11);T(ax,(9.2,0),'caminho da reação',(-48,-9),G,11);x=np.linspace(0,1,200);sm=lambda t:t*t*(3-2*t)
    for h,c,l in((5.3,V,'-'),(3.7,A,'-')):
        y=np.where(x<.5,2.4+(h-2.4)*sm(np.clip((x-.08)/.42,0,1)),.9+(h-.9)*sm(np.clip((.92-x)/.42,0,1)));ax.plot(.6+8*x,y,color=c,lw=1.9)
    L(ax,(1.2,2.4),(8.8,2.4),c=G,ls='--',lw=.9);cota(ax,(4.6,2.4),(4.6,3.7),'',(0,0),A);cota(ax,(5.55,2.4),(5.55,4.62),'',(0,0),V) if 0 else None
    T(ax,(4.6,3),'$E_a$',(12,-3),A,12);T(ax,(4.6,5.3),'sem catalisador',(0,9),V,11);T(ax,(4.6,3.7),'com catalase',(0,8),A,10);T(ax,(1.1,2.4),'$\\mathrm{2\\,H_2O_2}$',(2,-11),fs=11);T(ax,(8.2,.9),'$\\mathrm{2\\,H_2O+O_2}$',(-2,-10),fs=11)
@fig('2019-2D2_49')
def _():
    ax=nova(-.9,10.6,-1,5.4,4.0);S(ax,(0,0),(0,5.2),G,lw=1);S(ax,(0,0),(10,0),G,lw=1);T(ax,(0,5.2),'volume de $\\mathrm{CO_2}$',(48,-2),G,11);T(ax,(10,0),'tempo',(-10,-9),G,11);x=np.linspace(0,9.6,300)
    for k,c,n,p in((1.6,V,'III (pó)',(.75,2.8)),(.62,VD,'II (pedaços)',(2.35,3.07)),(.27,A,'I (placa)',(4.6,2.85))):ax.plot(x,4*(1-np.exp(-(k*x)**1.25)),color=c,lw=1.8)
    L(ax,(0,4),(9.6,4),c=G,ls='--',lw=.9);T(ax,(0,4),'$V_f$',(-11,0));T(ax,(.75,3.0),'III',(-9,8),V,11);T(ax,(2.1,3.05),'II',(-1,-19),VD,11);T(ax,(5,2.9),'I',(6,-10),A,11);T(ax,(7.3,1.2),'I: placa\nII: pedaços\nIII: pó',fs=10)
def cuba(ax,x0,x1,h=3,n=2.2,c=FA):pg(ax,[(x0,0),(x1,0),(x1,n),(x0,n)],c,'none');L(ax,(x0,h),(x0,0),(x1,0),(x1,h),lw=1.6)
@fig('2013-2D2_48')
def _():
    ax=nova(-1.2,7.8,-1.4,6.2,3.7);cuba(ax,0,6.6);L(ax,(1.5,2.42),(1.5,5),(2.9,5),lw=1.4);L(ax,(3.7,5),(5.1,5),(5.1,3),lw=1.4);C(ax,(1.5,1.7),.62,'#8a8f96',5);C(ax,(1.5,1.7),.72,'#d9a400',1.6);pg(ax,[(4.75,.5),(5.45,.5),(5.45,3),(4.75,3)],'#f1c84b');C(ax,(3.3,5),.42,K,fc='w');T(ax,(3.3,5),'ger.',fs=9);T(ax,(2.55,5),'$-$',(0,9),A);T(ax,(4.05,5),'$+$',(0,9),V);S(ax,(2.6,5),(-1.0,0),A,lw=1.5);T(ax,(1.5,5),'$e^-$',(-10,2),A,12);S(ax,(4.4,1.4),(-1.7,0),VD,'$\\mathrm{Au^{3+}}$',(26,10),1.5,11);T(ax,(1.5,0),'anel: cátodo\n(redução)',(-4,-15),fs=10);T(ax,(5.1,0),'placa de ouro: ânodo\n(oxidação)',(4,-15),fs=10)
@fig('2023-2_80')
def _():
    ax=nova(-1.4,9.6,-1.7,6.1,4.2);cuba(ax,0,3,2.8,2,'#e3efd9');cuba(ax,5.2,8.2,2.8,2,'#d6ead9')
    for x,c in((1.1,'#9aa1a9'),(7.1,'#c3c7cc')):pg(ax,[(x-.3,.5),(x+.3,.5),(x+.3,3.5),(x-.3,3.5)],c)
    L(ax,(1.1,3.5),(1.1,5),(3.7,5),lw=1.3);L(ax,(4.5,5),(7.1,5),(7.1,3.5),lw=1.3);C(ax,(4.1,5),.42,K,fc='w');T(ax,(4.1,5),'V',fs=11);S(ax,(1.7,5.35),(1.4,0),A,'$e^-$',(-14,8),1.5,12);ax.plot([2.3,2.3,5.9,5.9],[1.2,3.4,3.4,1.2],color='#c9b896',lw=7,solid_capstyle='butt',solid_joinstyle='round',zorder=4);T(ax,(4.1,3.4),'ponte salina',(0,-11),fs=9);T(ax,(1.1,2.9),'Fe',(-17,0),fs=12);T(ax,(7.1,2.9),'Ni',(18,0),fs=12);T(ax,(1.5,0),'ânodo $(-)$\n$\\mathrm{Fe\\rightarrow Fe^{2+}+2e^-}$',(0,-17),V,10);T(ax,(6.7,0),'cátodo $(+)$\n$\\mathrm{Ni^{2+}+2e^-\\rightarrow Ni}$',(0,-17),A,10)
def sacr(m,n,t,meio,cor):
    ax=nova(-.6,9.6,-2.9,2.4,4.1);ax.add_patch(Polygon([(-.5,-1.6),(9.5,-1.6),(9.5,.5),(-.5,.5)],fc=cor,ec='none',zorder=0));pg(ax,[(.2,.5),(8.8,.5),(8.8,1.4),(.2,1.4)],'#b9bfc6');T(ax,(6.35,.95),t+': cátodo (protegido)',(0,0),fs=9);pg(ax,[(1.2,-.35),(3.2,-.35),(3.2,.5),(1.2,.5)] ,'#e8e2c8');T(ax,(2.2,.08),m,fs=12)
    S(ax,(2.2,.62),(1.5,.0),A,lw=0) if 0 else None;ax.annotate('',(3.9,1.05),(2.3,.4),arrowprops=dict(arrowstyle='-|>',color=A,lw=1.6,connectionstyle='arc3,rad=-.35',mutation_scale=12),zorder=8);T(ax,(2.6,1.05),'$e^-$',(-4,3),A,11);S(ax,(1.6,-.4),(-.5,-.65),V,lw=1.4);T(ax,(1.1,-1.05),n,(-2,-8),V,11);T(ax,(6.2,-.7),meio,fs=10);T(ax,(3.9,-2.2),'ânodo: $\\mathrm{'+m+'\\rightarrow '+m+'^{2+}+2e^-}$ (sacrifício)',fs=11)
@fig('2021-2M_79')
def _():sacr('Zn','$\\mathrm{Zn^{2+}}$','casco de aço','água do mar',FA)
@fig('2012-2D2_45')
def _():
    ax=nova(-.6,9.6,-2.9,2.7,4.1);ax.add_patch(Polygon([(-.5,-2),(9.5,-2),(9.5,2.2),(-.5,2.2)],fc='#efe4d3',ec='none',zorder=0));pg(ax,[(.0,.7),(9,.7),(9,1.5),(0,1.5)],'#b9bfc6');T(ax,(4.5,1.1),'encanamento de ferro: cátodo (protegido)',fs=10);pg(ax,[(3,-1.5),(5.2,-1.5),(5.2,-.7),(3,-.7)],'#e8e8ee');T(ax,(4.1,-1.1),'Mg',fs=12);L(ax,(5.2,-1.1),(6.8,-1.1),(6.8,.7),c=K,lw=1.5);S(ax,(7.15,-.9),(0,1.2),A,'$e^-$',(15,-10),1.6,12);S(ax,(2.9,-1.1),(-1.2,0),V,'$\\mathrm{Mg^{2+}}$',(-17,1),1.4,11);T(ax,(4.5,-2),'ânodo: $\\mathrm{Mg\\rightarrow Mg^{2+}+2e^-}$ (metal de sacrifício)',(0,-10),fs=11);T(ax,(8.7,1.9),'solo',fs=10)
def hidro(e1,ef,e3,un):
    ax=nova(-.4,11.6,-1.0,6.6,4.6);k=5.2/e3;S(ax,(0,0),(0,6.3),G,lw=1);T(ax,(0,6.3),'energia',(24,-2),G,11);L(ax,(.3,0),(9.4,0),c=K,lw=2);T(ax,(5,0),'ciclo-hexano',(0,-9),fs=11)
    for x,e,n,c,l in((.6,e1,'ciclo-hexeno\n(1 dupla)',A,'-'),(3.6,e3,'“trieno” previsto\n(3 duplas isoladas)',G,'--'),(6.7,ef,'benzeno real',V,'-')):
        y=e*k;L(ax,(x,y),(x+2.3,y),c=c,lw=2.2,ls=l);S(ax,(x+.7,y),(0,-y+.06),c,lw=1.5);T(ax,(x+.7,y/2),f'${str(e).replace(".","{,}")}$',(17,0),c,12);T(ax,(x+(1.15 if x<6 else .95),y),n,(0,15 if '\n' in n else 9),c,10)
    cota(ax,(8.85,ef*k),(8.85,5.2),'',(0,0),VD);L(ax,(5.9,5.2),(9.1,5.2),c=G,ls=':',lw=1);T(ax,(8.85,(ef*k+5.2)/2),f'ressonância\n$\\approx {e3-ef:.0f}$ {un}',(33,0),VD,10)
@fig('2016-2D2_49')
def _():hidro(120,208,360,'kJ')
@fig('2013-2D2_50')
def _():hidro(28.6,49.8,85.8,'kcal')
def pv(sol):
    ax=nova(-1.6,9.6,-1.3,6,3.9);S(ax,(0,0),(0,5.7),G,lw=1);S(ax,(0,0),(9.3,0),G,lw=1);T(ax,(0,5.7),'pressão de vapor',(46,-2),G,11);T(ax,(9.3,0),'temperatura',(-26,-9),G,11);x=np.linspace(0,8.8,100);f=lambda x:.45*np.exp(x/3.55);ax.plot(x[x<8.7],f(x[x<8.7]),color=A,lw=1.9);ax.plot(x,.68*f(x),color=V,lw=1.9);return ax,f
@fig('2013-2D2_44')
def _():
    ax,f=pv(0);t=6;L(ax,(t,0),(t,f(t)),c=G,ls='--',lw=1);L(ax,(t,f(t)),(0,f(t)),c=A,ls='--',lw=1);L(ax,(t,.68*f(t)),(0,.68*f(t)),c=V,ls='--',lw=1);D(ax,(t,f(t)),c=A);D(ax,(t,.68*f(t)),c=V);T(ax,(0,f(t)),'$p_{doce}$',(-17,2),A,11);T(ax,(0,.68*f(t)),'$p_{salgada}$',(-22,-2),V,11);T(ax,(t,0),'$T$',(0,-9));T(ax,(8,f(8)),'água doce',(-37,8),A,11);T(ax,(8,.68*f(8)),'água salgada',(16,-26),V,11)
@fig('2012-2D2_49')
def _():
    ax=nova(-.4,11.6,-1.2,4.2,4.4)
    for x,h,n,c in((0,1.3,'formol','#efe3c2'),(3.4,2.0,'água',FA),(6.8,2.6,'soro fisiológico','#d9efe2')):cuba(ax,x,x+2.2,3.6,h,c);L(ax,(x,3.1),(x+2.2,3.1),c=G,ls='--',lw=1);L(ax,(x,h),(x+2.2,h),c=A,lw=1.2);S(ax,(x+1.1,h+.03),(0,3.05-h),V,lw=1.3) if 0 else None;T(ax,(x+1.1,0),n,(0,-9),fs=11);cota(ax,(x+1.1,h),(x+1.1,3.1),'',(0,0),V)
    T(ax,(9.0,3.1),'nível inicial',(34,0),G,10);T(ax,(1.1,3.6),'mais volátil',(0,8),fs=10)
def faixa(n1,itens,x0,x1,un='°C'):pass
@fig('2023-2_79')
def _():
    ax=nova(-3.4,10.4,-1.5,2.9,4.6)
    for y,a,b,n,l1,l2 in((1.5,1.2,6.2,'água pura','$0\\,^\\circ$C','$100\\,^\\circ$C'),(0,0,7.6,'água +\netilenoglicol','abaixo\nde $0\\,^\\circ$C','acima\nde $100\\,^\\circ$C')):
        for p,q,c in((-1.2,a,'#bcd8f1'),(a,b,FA),(b,9.6,FV)):pg(ax,[(p,y),(q,y),(q,y+.75),(p,y+.75)],c,K,1)
        T(ax,(-1.2,y+.37),n,(-32,0),fs=10);T(ax,((a+b)/2,y+.37),'líquido',fs=11)
        T(ax,(a,y+(.75 if y else 0)),l1,(0,9 if y else -14),fs=10);T(ax,(b,y+(.75 if y else 0)),l2,(0,9 if y else -14),fs=10)
        if y:T(ax,((a-1.2)/2,y+.37),'sólido',fs=10)
        T(ax,((b+9.6)/2,y+.37),'vapor',fs=10)
@fig('2025-2_79')
def _():
    ax=graf(4.1,2.8,'tempo (resfriamento)','temperatura (°C)',(0,10),(-14,12));ax.plot([0,2.5,6,8.6],[10,0,0,-10],color=A,lw=2);x=np.linspace(4.2,7.4,40);ax.plot([0,4.2],[10,-5.6],color=V,lw=2);ax.plot([4.2,7.6,9.4],[-5.6,-8,-13],color=V,lw=2);L(ax,(0,0),(10,0),c=G,ls='--',lw=.9);T(ax,(4.6,0),'água pura congela a 0 °C',(24,9),A,10);T(ax,(3.4,-9.8),'água com sal:\ncongela abaixo de 0 °C',(-14,-3),V,10);ax.set_xticks([])
@fig('2019-2D2_50')
def _():
    ax=nova(-.6,12,-1.4,5.8,4.6)
    for x0,Y,n,c in((0,(0,1.4,1.4,3.6,3.6,4.8),'substância pura',A),(6.3,(0,1.1,1.6,3.2,3.7,4.8),'mistura comum (liga)',V)):
        X=[.2,1,2.3,3.3,4.6,5.1];S(ax,(x0,0),(0,5.4),G,lw=1);S(ax,(x0,0),(5.5,0),G,lw=1);L(ax,*[(x0+a,b) for a,b in zip(X,Y)],c=c,lw=2);T(ax,(x0+2.6,0),n,(0,-20),c,11);T(ax,(x0+5.2,0),'tempo',(-8,-8),G,9);T(ax,(x0,5.4),'$T$',(9,-3),G)
        for i,j,l in((1,2,'fusão'),(3,4,'ebulição')):
            for k in{Y[i],Y[j]}:L(ax,(x0,k),(x0+X[i if k==Y[i] else j],k),c=G,ls='--',lw=.8)
            T(ax,(x0+(X[i]+X[j])/2,Y[i]),l,(12,-9),fs=9)
@fig('2021-2G_80')
def _():
    ax=graf(4.2,2.9,'tempo (anos)','atividade (%)',(0,26000),(0,106));t=np.linspace(0,26000,200);ax.plot(t,100*2**(-t/5730),color=A,lw=2);
    for k in range(5):
        x,y=5730*k,100/2**k;D(ax,(x,y),c=V,ms=6);L(ax,(x,0),(x,y),(0,y),c=G,ls='--',lw=.8);T(ax,(x,y),{0:'100%',1:'50%',2:'25%',3:'12,5%',4:'6,25%'}[k],(18,7),fs=10)
    ax.set_xticks([5730*k for k in range(5)]);ax.set_xticklabels(['0','5 730','11 460','17 190','22 920'],fontsize=9);ax.set_yticks([0,25,50,100])
@fig('2019-2D2_47')
def _():
    ax=nova(-3.6,8.6,-3,3,4.4)
    def nuc(o,r,t,c,e):ax.add_patch(Circle(o,r,fc=c,ec=e,lw=1.5,zorder=4));T(ax,o,t,fs=12)
    D(ax,(-3.2,0),ms=8);S(ax,(-2.95,0),(1.5,0),K,lw=1.4);T(ax,(-3.2,0),'nêutron',(8,12),fs=10);nuc((0,0),1.25,'$\\mathrm{^{235}U}$',FA,A);S(ax,(1.4,.35),(1.6,.85),V,lw=1.6);S(ax,(1.4,-.35),(1.6,-.85),V,lw=1.6);nuc((4.05,1.75),1.0,'$\\mathrm{^{141}Ba}$',FV,V);nuc((4.0,-1.7),.85,'$\\mathrm{^{92}Kr}$','#ddf0e4',VD)
    for y in(.55,0,-.55):S(ax,(1.5+1.7,y*.6),(2.1,y*.55),K,lw=1.1);D(ax,(5.55,y*1.2),ms=8)
    T(ax,(5.6,0),'3 nêutrons',(38,0),fs=10);T(ax,(7,2.2),'+ energia',(0,0),V,12)
@fig('2026-2_44')
def _():
    ax=nova(-4.6,4.6,-2.3,2.5,3.9);pg(ax,[(-4.5,-2.2),(4.5,-2.2),(4.5,2.2),(-4.5,2.2)],'#fdeeea','none');rng=np.random.RandomState(4);ax.add_patch(Ellipse((0,0),4.2,2.9,fc=FA,ec=A,lw=1.8,zorder=3));T(ax,(0,.15),'célula',fs=12);T(ax,(0,-.5),'(menos concentrada)',fs=9)
    for a in(25,155,205,335):p=np.array([2.0*np.cos(rad(a)),1.4*np.sin(rad(a))]);S(ax,p,p*.55,A,lw=2)
    for p in((-3.9,1.6),(-2.9,1.9),(-1.4,1.85),(1.5,1.85),(3.7,1.6),(4.1,.2),(-4.1,.1),(3.8,-1.5),(1.3,-1.85),(-1.4,-1.85),(-3.9,-1.6)):T(ax,p,'$\\mathrm{Na^+}$',c=V,fs=10)
    T(ax,(-3.35,.82),'água',(0,0),A,10)
@fig('2020-2_74')
def _():
    ax=nova(-.8,13,-1.2,3.6,4.6)
    for x0,d in((0,0),(7.3,1)):
        for r in range(3):
            for k in range(4):
                o=(x0+k*1.25+(d*1.25 if r==2 else 0)*.5+(r%2)*.0,r*1.15);ax.add_patch(Circle(o,.42,fc=FA,ec=A,lw=1.3,zorder=4));T(ax,o,'$+$',c=A,fs=11)
        rng=np.random.RandomState(2)
        for r in range(2):
            for k in range(7):D(ax,(x0-.1+k*.66,r*1.15+.58),c=V,ms=3)
    S(ax,(5.0,1.15),(1.4,0),K,'golpe',(-20,10),1.6,11);S(ax,(9.0,3.15),(1.7,0),K,lw=1.5);T(ax,(3.4,-.5),'cátions ● mar de elétrons',fs=1) if 0 else None;T(ax,(5.7,-.1),'elétrons livres\n(em vermelho)',(0,0),V,8);T(ax,(1.9,0),'antes',(0,-19),fs=11);T(ax,(9.3,0),'camadas deslizam, sem quebrar',(0,-19),fs=11)
@fig('2018-2D2_41')
def _():
    ax=nova(-.6,10.4,-.9,3.4,4.2)
    for x0 in(0,5.6):L(ax,(x0,0),(x0+3.8,0),lw=2);L(ax,(x0,2.4),(x0+3.8,2.4),lw=2)
    S(ax,(2.3,.1),(0,2.2),A,lw=1.8);S(ax,(7.6,2.3),(0,-2.2),V,lw=1.8);D(ax,(2.3,0),c=A,ms=8);D(ax,(7.6,2.4),c=V,ms=8);x=np.linspace(0,1.4,150);ax.plot(.5+x,1.2+.12*np.sin(2*np.pi*x/.3),color='#c98a00',lw=1.3);S(ax,(1.9,1.2),(.3,0),'#c98a00');ax.plot(7.8+x,1.2+.12*np.sin(2*np.pi*x/.3),color='#8a2be2',lw=1.3);S(ax,(9.2,1.2),(.35,0),'#8a2be2');T(ax,(1.2,1.2),'luz do farol',(-3,-12),'#c98a00',10);T(ax,(8.6,1.2),'luz emitida',(2,-12),'#8a2be2',10);T(ax,(1.9,0),'absorção (excitação)',(0,-10),A,11);T(ax,(7.5,0),'retorno: $E=h\\nu$',(0,-10),V,11);T(ax,(1.9,2.4),'nível mais energético',(0,9),fs=10);T(ax,(7.5,2.4),'nível mais energético',(0,9),fs=10)
@fig('2017-2_65')
def _():
    ax=nova(-2.4,8.6,-2.9,2.4,4.2);t=np.linspace(0,2*np.pi*3.2,500);r=2*(1-t/t[-1]*.86);ax.plot(r*np.cos(t),r*np.sin(t),color=V,lw=1.4);D(ax,(2,0),c=A,ms=7);D(ax,(0,0),c=K,ms=10)
    for q in(1,1.9):C(ax,(6.2,0),q,A,1.3,'--')
    D(ax,(6.2,0),c=K,ms=10);D(ax,P_(40,1.9,(6.2,0)),c=A,ms=7);S(ax,P_(40,1.9,(6.2,0)),(P_(40,1.05)-P_(40,1.9)),V,lw=1.6);T(ax,P_(40,1.4,(6.2,0)),'$h\\nu$',(-4,11),V,12);T(ax,(0,-2.2),'Rutherford + física clássica:\no elétron espiralaria',(0,-14),fs=10);T(ax,(6.2,-2.2),'Bohr: órbitas estacionárias;\nemissão só no salto',(0,-14),fs=10)
HER='CC(=O)O[C@H]1C=C[C@H]2[C@H]3CC4=C5[C@]2([C@H]1OC5=C(C=C4)OC(=O)C)CCN3C'
@fig('2023-2_76')
def _():linha([mol(HER,[('[CX3](=O)[OX2][#6]',CR),('[c][OX2;R][CX4]',CV),('[NX3]([#6])([#6])[#6]',CA)],44)]);chaves([(CR,'éster'),(CV,'éter'),(CA,'amina')])
NIC='CN1CCCC1c1cccnc1'
@fig('2019-2D2_48')
def _():linha([mol(NIC,[('[NX3](C)(C)C',CR),('[n]',CA)],46)]);chaves([(CR,'amina terciária'),(CA,'N do anel aromático')])
@fig('2015-2D2_44')
def _():
    linha([mol(NIC,[('n1ccccc1',CA),('N1CCCC1',CR)],46)]);chaves([(CA,'5 C e 4 H'),(CR,'4 C e 7 H')]);plt.gcf().text(.5,-.17,'+ grupo CH$_3$  (1 C e 3 H)',ha='center',va='center',fontsize=11)
@fig('2017-2_70')
def _():linha([mol('[*]C(=O)O',[('[OX2H]',CR)],44),r'$\rightarrow$',mol('[*]C(=O)Cl',[('Cl',CV)],44),mol('ClC(=O)Cl',[('Cl',CV)],44)],['ácido carboxílico','','haleto de acila',r'fosgênio, COCl$_2$'],gap=52)
@fig('2016-2D2_43')
def _():
    linha([mol('CCC1CC2CC3C1N(C2)CCc1c3[nH]c2ccc(OC)cc12',[('[OX2][CH3]',CY),('[nH]',CV),('[NX3;R](C)(C)C',CR)],44)]);chaves([(CY,'éter'),(CV,'N–H do indol'),(CR,'amina terciária: caráter básico')])
@fig('2015-2D2_46')
def _():
    ax=nova(-3.1,3.9,-1.9,1.9,4.0);T(ax,(0,0),'C',fs=15);T(ax,(1.5,0),'C',fs=15);L(ax,(.25,0),(1.25,0))
    for a in(90,180,270):L(ax,P_(a,.25),P_(a,.85));T(ax,P_(a,1.1),'Cl',c=VD,fs=14);S(ax,P_(a,.35)+np.array([.16,0] if a!=180 else [0,.17]),P_(a,.5),V,lw=1.3)
    for g in(-.05,.05):L(ax,(1.62+g,.22+g*-.6),(2.02+g,.82+g*-.6))
    T(ax,(2.2,1.08),'O',fs=15);L(ax,(1.65,-.2),(2.0,-.75));T(ax,(2.2,-1.0),'O',fs=15);L(ax,(2.42,-1.0),(2.95,-1.0));T(ax,(3.17,-1.0),'H',c=A,fs=15);T(ax,(-1.4,1.3),'os Cl atraem elétrons\n(efeito $-I$)',(-14,4),V,10);T(ax,(2.75,-1),'ligação enfraquecida:\nmais ácido',(-8,-20),A,10)
@fig('2012-2D2_50')
def _():linha([mol('Cn1cnc2c1c(=O)n(C)c(=O)n2C',[('[c;R](=O)[n;r6]',CR)],48)]);chaves([(CR,'C=O ligado a N: amida')])
@fig('2022-2_76')
def _():
    ax=nova(-.6,6.6,-2.6,1.9,3.8);f=15
    for x,n in((2,'C'),(4,'C')):T(ax,(x,0),n,fs=f,c=V);T(ax,(x,0),'$*$',(9,7),V,13);L(ax,(x,.28),(x,.85));T(ax,(x,1.12),'OH',fs=f);L(ax,(x,-.28),(x,-.85));T(ax,(x,-1.12),'H',fs=f)
    L(ax,(2.28,0),(3.72,0));L(ax,(1.72,0),(1.2,0));T(ax,(.62,0),'HOOC',fs=f);L(ax,(4.28,0),(4.8,0));T(ax,(5.38,0),'COOH',fs=f);T(ax,(3,-2.1),'cada C* tem 4 ligantes diferentes: H, OH, COOH e o outro C*',fs=10)
@fig('2020-2_76')
def _():linha([mol('CN[C@]1(CCCCC1=O)c1ccccc1Cl',[('[CX4;$(C([NX3])(c))]',CR)],42),'|',mol('CN[C@@]1(CCCCC1=O)c1ccccc1Cl',[('[CX4;$(C([NX3])(c))]',CR)],42)],['desvia num sentido','','desvia no sentido oposto'],gap=30)
@fig('2018-2D2_46')
def _():linha([mol('Cn1cnc2c1c(=O)[nH]c(=O)n2C',[('[n][CH3]',CR),('[nH]',CA)],44),mol('Cn1c(=O)c2[nH]cnc2n(C)c1=O',[('[n][CH3]',CR),('[nH]',CA)],44)],['teobromina','teofilina'],{0:K,1:K},gap=60)
@fig('2011-2D2_46')
def _():linha([mol('CC1=CCC(CC1)C(C)=C',[('[CX4;H1](C)(C)C(C)=C',CA),('[CX4;H1]',CR)],46,ast='[CX4;H1]')],['C* ligado a: H, isopropenil e dois lados diferentes do anel'])
@fig('2019-2D2_45')
def _():linha([mol('[*]NC(=O)O[*]',[('[NX3]C(=O)O',CR)],54),r'$\rightarrow$','HCN'],['grupo uretano','','(tóxico)'],gap=40)
@fig('2024-2_77')
def _():linha([mol('OCC(O)C1OC(=O)C(O)=C1O',[('[OX2H]',CA)],46),mol('CC1=C(C(C)(C)CCC1)/C=C/C(C)=C/C=C/C(C)=C/CO',[('[OX2H]',CA),('[#6;!$([#6]O)]',CY)],32)],['vitamina C: 4 OH em molécula pequena','vitamina A: 1 OH e grande parte apolar'],gap=60,dpi=160)
@fig('2024-2_80')
def _():
    f=[mol(x,(),26,me=False) for x in('CCCCCCCCCC','C1CCCCCCCCC1','CC(C)CC(C)(C)C','CC(C)C(C)C')]
    ax=None;W=6.6;fg=plt.figure(figsize=(5.4,3.4));n=['ciclodecano','decano','2,2,4-trimetilpentano','2,3-dimetilbutano'];c=[r'$\mathrm{C_{10}H_{20}}$',r'$\mathrm{C_{10}H_{22}}$',r'$\mathrm{C_8H_{18}}$',r'$\mathrm{C_6H_{14}}$'];im=[f[1],f[0],f[2],f[3]]
    for k in range(4):
        y=.03+k*.245;i=im[k];s0=min(.2/(i.height/200/3.4),.95) ;w=i.width/200/5.4*1.25;h=i.height/200/3.4*1.25;q=min(1,.21/h);a=fg.add_axes([.06+(.33-w*q)/2,y+(.21-h*q)/2,w*q,h*q]);a.imshow(i);a.axis('off');fg.text(.46,y+.105,n[k]+'  ('+c[k]+')',va='center',fontsize=11)
    a=fg.add_axes([.9,.03,.08,.94]);a.axis('off');a.annotate('',(.5,1),(.5,0),arrowprops=dict(arrowstyle='-|>',color=V,lw=2));fg.text(.985,.5,'temperatura de ebulição diminui',rotation=90,va='center',fontsize=10,color=V)
@fig('2022-2_74')
def _():linha([mol('CCOCC',(),44),mol('ClC(Cl)Cl',(),44),mol('CO',(),44)],['éter dietílico\n($\\approx 35\\,^\\circ$C)','clorofórmio\n($\\approx 61\\,^\\circ$C)','metanol\n($\\approx 65\\,^\\circ$C)'],gap=70,lin=2)
@fig('2021-2M_80')
def _():linha([mol('COc1cc(/C=C/C(=O)CC(=O)/C=C/c2ccc(O)c(OC)c2)ccc1O',[('[#6;!$([#6]=O);!$([CH3])]',CY),('[OX2H]',CA),('[OX1]',CA),('[OX2]([CH3])',CA)],38)]);chaves([(CY,'esqueleto de C e H (apolar)'),(CA,'grupos polares')])
@fig('2024-2_79')
def _():linha([mol('CC(O)C(=O)O',[('C(=O)[OX2H]',CR),('[CX4][OX2H]',CA)],46),mol('[*]C(=O)N',[('C(=O)N',CR)],46),mol('[*]C(=O)O[*]',[('C(=O)O',CA)],46)],['ácido lático','carboxila → amida','hidroxila → éster'],{0:K,1:V},gap=56)
@fig('2021-2G_78')
def _():
    f=[mol(x,[('C=C',CR)],22) for x in('CCCCCCCC/C=C\\CCCCCCCC(=O)O','CCCCCCCC/C=C/CCCCCCCC(=O)O','CCCCCCCCCCCCCCCCCC(=O)O')];n=['cis (óleo)','trans','saturada'];w=max(i.width for i in f);h=sum(i.height for i in f)+70;fg=plt.figure(figsize=((w+130)/110,h/110));y=h
    for i,t in zip(f,n):y-=i.height+12;a=fg.add_axes([0,y/h,i.width/(w+130),i.height/h]);a.imshow(i);a.axis('off');fg.text((w+18)/(w+130),(y+i.height/2)/h,t,va='center',fontsize=12,color=A)
@fig('2013-2D2_42')
def _():linha([mol('C1CC1',(),46),mol('CC#C',(),46),mol('C=C=C',(),46)],[r'ciclano: $\mathrm{C_3H_6}$'+'\n'+r'$(C_nH_{2n})$',r'alcino: $\mathrm{C_3H_4}$'+'\n'+r'$(C_nH_{2n-2})$',r'alcadieno: $\mathrm{C_3H_4}$'+'\n'+r'$(C_nH_{2n-2})$'],gap=80,lin=2)
if __name__=='__main__':
    roda(0);l=[i for i in FIG];folha(l[:22],'/tmp/m1.png');folha(l[22:],'/tmp/m2.png');print(len(l),l)
