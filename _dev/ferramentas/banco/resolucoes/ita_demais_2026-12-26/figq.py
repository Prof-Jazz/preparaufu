import sys;sys.path.insert(0,'/home/claude/ita/work')
from figr import *
import figr;FIG.clear()
from rdkit import Chem
from rdkit.Chem.Draw import rdMolDraw2D
from PIL import Image
import io
VD='#1b7f4b'
MOL={}
def mol(smi,hl=None,w=520,h=300,esc=34,H=False):
    m=Chem.MolFromSmiles(smi);
    if H:m=Chem.AddHs(m)
    d=rdMolDraw2D.MolDraw2DCairo(w,h);o=d.drawOptions();o.useBWAtomPalette();o.fixedBondLength=esc;o.bondLineWidth=2;o.minFontSize=18;o.maxFontSize=20;o.explicitMethyl=True;o.setHighlightColour((.98,.80,.76))
    o.dummiesAreAttachments=True
    for a in m.GetAtoms():
        if a.GetSymbol()=='N' and a.GetTotalNumHs()==1 and a.GetDegree()==2:o.atomLabels[a.GetIdx()]='NH'
    at=[];
    if hl:at=[a for t in m.GetSubstructMatches(Chem.MolFromSmarts(hl)) for a in t]
    rdMolDraw2D.PrepareAndDrawMolecule(d,m,highlightAtoms=at,highlightBonds=[b.GetIdx() for b in m.GetBonds() if b.GetBeginAtomIdx() in at and b.GetEndAtomIdx() in at]);d.FinishDrawing()
    im=Image.open(io.BytesIO(d.GetDrawingText())).convert('RGB');from PIL import ImageChops
    b=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox();return im.crop((b[0]-6,b[1]-6,b[2]+6,b[3]+6))
def linha(n,itens,legs=None,W=6.4,h=None):
    """itens: PIL ou texto; desenha em linha, com legenda"""
    f=plt.figure();px=[i.width if not isinstance(i,str) else 50 for i in itens];gap=22;tot=sum(px)+gap*(len(itens)-1);fk=max(1,tot/110/6.3);alt=max(i.height for i in itens if not isinstance(i,str));bot=34*max(1,(sum(px))/110/6.3) if legs else 4
    f.set_size_inches(tot/110,(alt+bot+6)/110);x=0
    for k,i in enumerate(itens):
        if isinstance(i,str):f.text((x+px[k]/2)/tot,(bot+alt/2)/(alt+bot+6),i,ha='center',va='center',fontsize=15*fk)
        else:
            a=f.add_axes([x/tot,(bot+(alt-i.height)/2)/(alt+bot+6),i.width/tot,i.height/(alt+bot+6)]);a.imshow(i,interpolation='lanczos');a.axis('off')
        if legs and legs[k]:f.text((x+px[k]/2)/tot,bot*.35/(alt+bot+6),legs[k],ha='center',va='center',fontsize=11*fk,color=A)
        x+=px[k]+gap
def graf(w,h,xl,yl,x,y):
    f,ax=plt.subplots(figsize=(w,h));ax.set_xlim(*x);ax.set_ylim(*y);ax.set_xlabel(xl);ax.set_ylabel(yl);ax.spines[['top','right']].set_visible(False);ax.grid(color='#e3e6ea',lw=.8);ax.set_axisbelow(True);f.subplots_adjust(.16,.19,.97,.95);return ax
def cunha(ax,a,b,c=K):
    a,b=np.array(a,float),np.array(b,float);u=(b-a)/np.hypot(*(b-a));n=np.array([-u[1],u[0]])*.07;ax.add_patch(Polygon([a,b+n,b-n],fc=c,ec=c,zorder=3))
def trac(ax,a,b,c=K):
    a,b=np.array(a,float),np.array(b,float);u=(b-a)/np.hypot(*(b-a));n=np.array([-u[1],u[0]])*.08
    for t in np.linspace(.12,1,7):p=a+(b-a)*t;L(ax,p-n*t,p+n*t,c=c,lw=1.3)
@fig('T2027_25')
def _():
    ax=graf(4.3,2.8,'temperatura (°C)','densidade (g/mL)',(0,100),(.4,2.2));ax.plot([10,90],[1.2,2.0],color=A,lw=2);ax.plot([10,90],[1.4,.6],color=V,lw=2);ax.plot([20,20],[.4,1.3],color=G,ls='--',lw=1);D(ax,(20,1.3),ms=6);ax.set_xticks([10,20,30,50,70,90]);T(ax,(68,1.78),'água + X',(-16,14),A,12);T(ax,(68,.82),'óleo',(12,11),V,12)
@fig('T2027_27')
def _(): linha('',[mol('CC1(C)SC2C(NC(=O)C(N)c3ccc(O)cc3)C(=O)N2C1C(=O)O','[#6][SX2][#6]',760,420,44)],['tioéter (S entre dois carbonos)'])
def tetra(ax,o,cen,lig,par=False):
    o=np.array(o,float);T(ax,o,cen,fs=15);r=lambda a,k=1:o+k*np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
    return r
@fig('T2027_36')
def _():
    ax=nova(-1.5,1.5,-1.25,1.45,2.3);r=tetra(ax,(0,0),'C',4);L(ax,r(90,.2),r(90,.95));T(ax,r(90,1.17),'Cl',fs=14);L(ax,r(-20,.2),r(-20,.95));T(ax,r(-20,1.2),'Cl',fs=14);trac(ax,r(200,.2),r(200,.95));T(ax,r(200,1.2),'Cl',fs=14);cunha(ax,r(250,.2),r(250,.9));T(ax,r(250,1.13),'Cl',fs=14)
@fig('T2026_26')
def _():
    ax=nova(-1.7,5.2,-1.6,1.6,4.6);r=tetra(ax,(0,0),'C',3)
    for g in(-.05,.05):L(ax,(g,.22),(g,.85))
    T(ax,(0,1.08),'O',fs=15)
    for a in(210,330):L(ax,r(a,.2),r(a,.85));T(ax,r(a,1.05),'H',fs=15)
    ax.annotate('',(.55,1.05),(.55,-.05),arrowprops=dict(arrowstyle='-|>',color=V,lw=1.8));T(ax,(.55,.5),r'$\vec{\mu}\neq 0$',(26,0),V,12);T(ax,(0,-1.35),'polar',fs=12)
    r=tetra(ax,(3.7,0),'P',5)
    for a in(90,270):L(ax,r(a,.2),r(a,.8));T(ax,r(a,1.0),'Cl',fs=14)
    L(ax,r(0,.2),r(0,.8));T(ax,r(0,1.05),'Cl',fs=14);cunha(ax,r(215,.2),r(215,.85));T(ax,r(215,1.1),'Cl',fs=14);trac(ax,r(145,.2),r(145,.85));T(ax,r(145,1.1),'Cl',fs=14);T(ax,(3.7,-1.38),'apolar',fs=12)
@fig('T2026_35')
def _(): linha('',[mol('OC(=O)c1ccc(cc1)C(=O)O',None,500,300,38),'+',mol('OCCO',None,300,200,38),r'$\rightarrow$',mol('[*]OCCOC(=O)c1ccc(cc1)C([*])=O',None,620,300,38)],['ácido tereftálico','','etilenoglicol','','unidade repetitiva do PET'])
@fig('T2025_26')
def _(): linha('',[mol('CC/C=C\\CCCC',None,460,260,38),mol('CC/C=C/CCCC',None,460,260,38)],['cis-oct-3-eno','trans-oct-3-eno'])
@fig('T2025_32')
def _():
    ax=nova(-1.6,1.9,-1.45,1.45,2.7);r=tetra(ax,(0,0),'P',5)
    for a in(90,270):L(ax,r(a,.2),r(a,.8),c=V);D(ax,r(a,.98),c=V,ms=15);T(ax,r(a,.98),'ax',c='w',fs=9)
    L(ax,r(0,.2),r(0,.8),c=A);cunha(ax,r(215,.2),r(215,.85),A);trac(ax,r(145,.2),r(145,.85),A)
    for a,k in((0,.98),(215,1.05),(145,1.05)):D(ax,r(a,k),c=A,ms=15);T(ax,r(a,k),'eq',c='w',fs=9)
@fig('T2023_53')
def _(): linha('',[mol('[*]OCCC([*])=O',None,360,240,40),mol('[*]NCC([*])=O',None,360,240,40)],['poliéster (composto II)','poliamida (composto IV)'])
@fig('T2022_62')
def _():
    ax=graf(4.3,2.9,'% em massa de tensoativo','$\\Delta H$ (J/g)',(0,100),(0,360));a=lambda x:334-334/65*x;ax.plot([0,65],[a(0),a(65)],color=G,ls='--',lw=1.4);ax.plot([30,60],[a(30),a(60)],color=A,lw=2.4);D(ax,(0,334),(65,0),c=V,ms=7);T(ax,(0,334),'água pura: 334 J/g',(66,0),V,11);T(ax,(65,0),'35% de água:\nnenhuma transição',(36,32),V,11);ax.set_xticks(range(0,101,20))
    for l in ax.lines:l.set_clip_on(False)
@fig('T2022_66')
def _(): linha('',[mol('Cc1ccccc1[N+](=O)[O-]',None,400,320,36),mol('Cc1ccc(cc1)[N+](=O)[O-]',None,420,320,36),mol('Cc1ccc(O)c(c1)[N+](=O)[O-]',None,420,320,36),mol('OC(=O)c1cccc(c1)[N+](=O)[O-]',None,440,320,36)],['II (orto)','II (para)','IV','V (meta)'])
@fig('T2022_69')
def _():
    ax=nova(-1.6,1.6,-1.25,1.08,2.4);r=tetra(ax,(0,.2),'X',3);D(ax,(-.09,.72),(.09,.72),ms=4);ax.add_patch(Ellipse((0,.7),.5,.56,fc=FA,ec=A,lw=1,zorder=0));L(ax,r(-20,.2),r(-20,.95));T(ax,r(-20,1.18),'Cl',fs=14);trac(ax,r(200,.2),r(200,.95));T(ax,r(200,1.18),'Cl',fs=14);cunha(ax,r(265,.2),r(265,.95));T(ax,r(265,1.2),'Cl',fs=14);T(ax,(.0,.72),'par livre',(48,2),A,10)
@fig('T2021_56')
def _():
    ax=nova(-1.75,5.35,-1.5,1.35,4.6)
    for x,tr in((0,0),(3.6,1)):
        for g in(-.06,.06):L(ax,(x-.28,g),(x+.28,g))
        T(ax,(x-.45,0),'C',fs=14);T(ax,(x+.45,0),'C',fs=14)
        for s1,s2,el in((-1,1,'Cl'),(-1,-1,'H'),(1,1,'H' if tr else 'Cl'),(1,-1,'Cl' if tr else 'H')):
            a=np.array([x+s1*.45,0]);b=np.array([x+s1*.95,s2*.8]);L(ax,a+(b-a)*.24,a+(b-a)*.78);T(ax,b,el,fs=14)
        T(ax,(x,-1.3),'trans (apolar)' if tr else 'cis (polar)',fs=11)
    ax.annotate('',(0,1.15),(0,.25),arrowprops=dict(arrowstyle='-|>',color=V,lw=1.8));T(ax,(0,.7),r'$\vec{\mu}$',(10,2),V,12)
@fig('T2021_58')
def _(): linha('',[mol('CCCC=C',None,300,220,38),mol('C1CCCC1',None,300,220,38),mol('CCCC',None,300,220,38),mol('C1CCC1',None,300,220,38)],['$\\mathrm{C_5H_{10}}$','$\\mathrm{C_5H_{10}}$','$\\mathrm{C_4H_{10}}$','$\\mathrm{C_4H_8}$'])
@fig('T2021_62')
def _():
    ax=graf(4.5,2.9,'temperatura (°C)','massa (%)',(0,1050),(30,112));x=np.linspace(20,1040,900);sg=lambda c,w:1/(1+np.exp(-(x-c)/w));ax.plot(x,100-12.3*sg(150,12)-19.2*sg(505,12)-30.1*sg(735,12),color=A,lw=2)
    for X,Y,t in((150,94),(505,79),(735,54)) and ((165,96,r'– $\mathrm{H_2O}$ (12%)'),(520,80,'– CO (19%)'),(750,56,r'– $\mathrm{CO_2}$ (30%)')):T(ax,(X,Y),t,(8,0),V,11,'left')
    T(ax,(880,38),'CaO',(0,-9),K,11)
@fig('T2021_68')
def _(): linha('',[mol('Nc1ccc(cc1)[N+](=O)[O-]',None,460,260,38),r'$\leftrightarrow$',mol('[NH2+]=C1C=CC(C=C1)=[N+]([O-])[O-]',None,460,260,38)])
@fig('T2021_69')
def _():
    ax=nova(-1.5,8.3,-1.75,1.5,5.0)
    for x,el,d,n,eq in((0,'Cl',2.5,'175°',1),(3.4,'S',3.5,'173°',2),(6.8,'Xe',9,r'$\approx$ 162°',1)):
        T(ax,(x,0),el,fs=15)
        for sg in(1,-1):
            a=np.radians(90-d) if sg>0 else np.radians(-90+d);u=np.array([np.cos(a),np.sin(a)]);L(ax,np.array([x,0])+u*.24,np.array([x,0])+u*.88,c=V);T(ax,np.array([x,0])+u*1.1,'F',c=V,fs=15)
        if eq==1:
            L(ax,(x+.3,0),(x+.85,0));T(ax,(x+1.03,0),'F',fs=15)
            for y in(.3,-.3):D(ax,(x-.42,y-.05),(x-.42,y+.07),ms=3)
        else:
            cunha(ax,(x+.2,-.1),(x+.72,-.38));T(ax,(x+.88,-.46),'F',fs=15);trac(ax,(x+.2,.1),(x+.72,.38));T(ax,(x+.88,.46),'F',fs=15);D(ax,(x-.42,-.06),(x-.42,.06),ms=3)
        T(ax,(x,-1.55),n,fs=12)
    T(ax,(7.75,1.15),'+',fs=13)
@fig('T2020_56')
def _(): linha('',[mol('CC(O)=C',None,300,260,42),r'$\rightleftharpoons$',mol('CC(C)=O',None,300,260,42)],['enol','','cetona'])
if __name__=='__main__':
    for n in(sys.argv[1:] or FIG):
        FIG[n]();plt.savefig(OUT+n+'.png',dpi=200,facecolor='w');plt.close('all')
    print(len(FIG))
