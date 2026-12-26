from base import *
W=matplotlib.patches.Wedge;FN='#e9edf2'
def graf(w,h,xl,yl,x,y):
    f,ax=plt.subplots(figsize=(w,h));ax.set_xlim(*x);ax.set_ylim(*y);ax.set_xlabel(xl);ax.set_ylabel(yl);ax.spines[['top','right']].set_visible(False);ax.grid(color='#e3e6ea',lw=.8);ax.set_axisbelow(True);f.subplots_adjust(.16,.19,.97,.95);return ax
def dentro(ax,p,r=.12,c=G):
    C(ax,p,r,c,1);k=r*.68;L(ax,(p[0]-k,p[1]-k),(p[0]+k,p[1]+k),c=c,lw=1);L(ax,(p[0]-k,p[1]+k),(p[0]+k,p[1]-k),c=c,lw=1)
def fora(ax,p,r=.12,c=G):C(ax,p,r,c,1);D(ax,p,c=c,ms=3)
def meio(ax,p,q,c,f=.55,lw=1.5,ls='-'):
    p,q=np.array(p,float),np.array(q,float);L(ax,p,q,c=c,lw=lw,ls=ls);ax.annotate('',p+(q-p)*(f+.02),p+(q-p)*(f-.02),arrowprops=dict(arrowstyle='-|>',color=c,lw=lw,mutation_scale=12),zorder=7)
@fig('2020-2_22')
def _():
    ax=nova(-1.2,9,-3.6,3.6,4.2,False,2.9);t=np.linspace(0,8,801);y=np.where(t%4<2,1-abs(t%2-1),-(1-abs(t%2-1)))
    for y0,f,n,c in((2,y,'$U_{fonte}$',A),(-2,np.maximum(y,0),'$U_R$ (voltímetro)',V)):
        for a,b in(((-.2,y0),(8.8,y0)),((0,y0-1.3),(0,y0+1.5))):S(ax,a,(b[0]-a[0],b[1]-a[1]),G,lw=1)
        ax.plot(t,f+y0,color=c,lw=2,zorder=8);T(ax,(0,y0+1.4),n,(8,3),c,12,'left');T(ax,(8.8,y0),'$t$',(0,-9),G)
    for k in(2,4,6,8):L(ax,(k,-3.2),(k,3),c=G,ls=':',lw=.9)
    T(ax,(3,-2),'diodo bloqueia',(0,-10),fs=7.5);T(ax,(7,-2),'diodo bloqueia',(0,-10),fs=7.5)
@fig('2019-2D1_14')
def _():
    ax=nova(-3,6.6,-1.9,1.9,4.2);ax.add_patch(Ellipse((-1.3,0),2.7,3.1,fc=FA,ec=A,lw=1.5));
    for p in((-.35,.7),(-.2,.25),(-.2,-.25),(-.35,-.7),(-1,1),(-1,-1),(-2,0),(-1.4,.3)):T(ax,p,'$-$',c=A)
    L(ax,(.4,-1.6),(.65,1.6),c=G,lw=1.6);T(ax,(.65,1.6),'copo',(6,7),G,10);pg(ax,[(2.5,-.27),(5.9,-.27),(5.9,.27),(2.5,.27)],'#f6ead2');T(ax,(2.75,0),'$+$',c=V);T(ax,(3.1,0),'$+$',c=V);T(ax,(5.3,0),'$-$',c=A);T(ax,(5.65,0),'$-$',c=A);S(ax,(2.5,0),(-.85,0),V,'$F$ (atração)',(10,15),fs=11);T(ax,(4.2,-.27),'palito neutro, polarizado',(4,-10),fs=10);T(ax,(-1.3,-1.55),'balão eletrizado',(0,-7),A,10)
@fig('2025-2_24')
def _():
    ax=nova(-1.9,3.6,-1.9,2.1,3.4)
    for y in(-1.4,-.7,.7,1.4):
        for x in(.6,1.4,2.2,3):dentro(ax,(x,y))
        for x in(-.6,-1.4):fora(ax,(x,y))
    L(ax,(0,-1.8),(0,1.9),lw=2.6);S(ax,(-.22,-.35),(0,.7),K,'$i$',(-8,-8));p=(2.2,0);S(ax,(2.04,0),(-.95,0),A,'$v$',(3,10));S(ax,(2.2,-.16),(0,-1.0),V,'$F$',(11,5));C(ax,p,.16,K,fc='w');T(ax,p,'+',fs=11);T(ax,(3,1.4),'$B$',(0,15),G);T(ax,(-1.4,1.4),'$B$',(0,15),G)
@fig('2023-2_21')
def _():
    ax=nova(-3.6,1.9,-1.9,2.1,3.4)
    for y in(-1.4,-.7,.7,1.4):
        for x in(-.6,-1.4,-2.2,-3):fora(ax,(x,y))
        for x in(.6,1.4):dentro(ax,(x,y))
    L(ax,(0,-1.8),(0,1.9),lw=2.6);S(ax,(.22,-.35),(0,.7),K,'$i$',(8,-8));p=(-2.2,0);S(ax,(-2.04,0),(.95,0),A,'$v$',(-3,10));S(ax,(-2.2,.16),(0,1.0),V,'$F$',(-11,-5));C(ax,p,.16,K,fc='w');T(ax,p,'$-$',fs=11);T(ax,(-3,1.4),'$B$',(0,15),G);T(ax,(1.4,1.4),'$B$',(0,15),G)
@fig('2021-2M_24')
def _():
    ax=nova(-2.9,2.9,-2.7,2.3,3.2);ax.add_patch(Polygon([(-2,-2.6),(2,-2.6),(2,-1.6),(-2,-1.6)],fc=FA,ec='none',zorder=0));L(ax,(-2,-1.6),(2,-1.6),c=A,lw=1);C(ax,(0,0),2,K,1.6);D(ax,(0,0));T(ax,(0,0),'$E$',(9,6))
    for x in(-.95,-.45,.45,.95):
        for y in(-.65,-1.15):dentro(ax,(x,y),.13)
    S(ax,(0,-1.75),(0,1.6),A,'$i$',(9,-8));S(ax,(0,-.9),(-1.6,0),V,'$F$',(-3,10));T(ax,(.95,-.65),'$B$',(15,4),G);t=np.linspace(60,20,30);ax.plot(2.3*np.cos(rad(t)),2.3*np.sin(rad(t)),color=VD,lw=1.6);S(ax,P_(23,2.3),P_(18,2.3)-P_(23,2.3),VD);T(ax,P_(42,2.3),'giro',(14,8),VD,11)
@fig('2020-2_24')
def _():
    ax=nova(-2.7,2.7,-2.5,2,3.0)
    for x in(-2,-1,0,1,2):S(ax,(x,-1.75),(0,3.4),'#c4c9cf',lw=1)
    pg(ax,[(-1.5,-2.35),(1.5,-2.35),(1.5,-1.85),(-1.5,-1.85)],'#dfe3e8');T(ax,(0,-2.1),'ímã',fs=11);T(ax,(2,1.65),'$B$',(9,-4),G);u=P_(60,1.15);L(ax,-u,u,lw=2.4);D(ax,(0,0));T(ax,(0,0),'eixo',(-20,3),fs=10)
    for p,g in((u,-1),(-u,1)):
        S(ax,p,(1.15*g,0),V,'$F$',(0,10));ax.add_patch(Circle(p,.17,fc='w',ec=A,lw=1.4,zorder=8));
        if g<0:ax.plot(*p,'o',color=A,ms=4,zorder=9)
        else:T(ax,p,'×',c=A,fs=12)
@fig('2018-2D1_14')
def _():
    ax=nova(-1.6,3,-3.4,2.1,2.9)
    for y in(-2.9,-2,-1.1,1.7):
        for x in((.4,1.2,2.05,2.7) if y>1 else (2.05,2.7)):dentro(ax,(x,y),.1,'#b9bec5')
    L(ax,(0,.15),(0,2));L(ax,(0,-.15),(0,-3.3));t=np.linspace(90,-90,80)
    for r in(1,1.5):ax.plot(r*np.cos(rad(t)),r*np.sin(rad(t))-r,color=A,lw=1.6)
    ax.plot(1.2*np.cos(rad(np.linspace(-90,-20,40))),1.2+1.2*np.sin(rad(np.linspace(-90,-20,40))),color=G,ls='--',lw=1.3);T(ax,(1.13,.79),'se fosse $+$',(30,6),G,10);L(ax,(-1.5,0),(0,0),c=G);S(ax,(0,0),(1.25,0),K,'$v$',(5,-9));S(ax,(0,0),(0,-.95),V,'$F$',(-11,2));D(ax,(0,0),c=A,ms=8);T(ax,(.42,-1.4),'$q<0$',(0,0),A,11);T(ax,(2.7,1.7),'$B$',(0,14),G)
@fig('2011-2D1_19')
def _():
    ax=nova(-1.6,2.6,-2.75,.95,2.9)
    for y in(-2.5,-1.7,-.9,.55):
        for x in((.35,1.55,2.25) if y>0 else (1.55,2.25)):dentro(ax,(x,y),.09,'#b9bec5')
    L(ax,(0,-2.7),(0,.9),lw=1.8);t=np.linspace(90,-90,80);ax.plot(np.cos(rad(t)),np.sin(rad(t))-1,color=A,lw=1.7);S(ax,(-1.4,0),(1.0,0),K,'$v$',(-10,9));D(ax,(0,0),(0,-2),(0,-1));T(ax,(0,0),'$A$',(-8,9));T(ax,(0,-2),'$B$',(-9,0));p=P_(35,1,(0,-1));S(ax,p,(np.array([0,-1])-p)*.75,V,'$F$',(8,-3));D(ax,p,c=A,ms=7);cota(ax,(-.35,0),(-.35,-1),'$R$',(-9,0));T(ax,(2.25,.55),'$B$',(0,11),G,12)
@fig('2012-2D1_16')
def _():
    ax=nova(-1.3,9.6,-1.75,1.75,4.6)
    for y in(-1.2,-.6,0,.6,1.2):S(ax,(-1.2,y),(10.5,0),'#b4bac2',lw=1)
    for x,a,n,t in((.6,90,'a','a: $\\Phi=0$'),(4,0,'b','b: $\\Phi$ máximo'),(7.4,-45,'c','c: $\\Phi$ intermediário')):
        o=np.array([x,0]);v=P_(a+90,1);y0=.0 if n!='a' else .3;o=np.array([x,y0]);L(ax,o-v,o+v,c=A,lw=4);S(ax,o,P_(a,.95),V,'$v$',{'a':(9,-9),'b':(-3,9),'c':(-3,-10)}[n]);T(ax,(x,-1.2),t,(0,-13),fs=11)
@fig('2015-2D1_16')
def _():
    ax=nova(-.4,13.4,-1.1,1.5,4.8);L(ax,(-.2,-.62),(13.2,-.62),c=G,lw=2)
    for x,(a,p),(b,q) in((0,('2','S'),('1','N')),(4.9,('6','N'),('5','S')),(9.8,('3','S'),('4','S'))):
        pg(ax,[(x,-.2),(x+3.3,-.2),(x+3.3,.5),(x,.5)],'#eef0f2');[C(ax,(x+k,-.4),.2,K,fc='w') for k in(.8,2.5)]
        for u,n,pl in((x,a,p),(x+2.4,b,q)):pg(ax,[(u,-.2),(u+.9,-.2),(u+.9,.5),(u,.5)],FV if pl=='N' else FA,K,1.2);T(ax,(u+.45,.15),pl,c=V if pl=='N' else A,fs=12);T(ax,(u+.45,.5),n,(0,9),fs=11)
    for x in(3.3,8.2):S(ax,(x+.8,.15),(-.7,0),VD,lw=1.5);S(ax,(x+.8,.15),(.7,0),VD,lw=1.5);T(ax,(x+.8,-.62),'repulsão',(0,-9),VD,9)
@fig('2015-2D1_13')
def _():
    ax=nova(-3.9,3.9,-1.9,1.9,4.4)
    for x,n,c in((-.6,'A',A),(.6,'B',V)):
        C(ax,(x,0),1.05,G,1.1,'--')
        for g,ap in((1,''),(-1,"'")):
            p=(x,1.05*g);S(ax,p,(-.75*g,0),c);D(ax,p,c=c,ms=8);T(ax,p,f"${n}{ap}$",(0,12*g),c)
    D(ax,(0,0));T(ax,(0,0),'$P$',(0,-10),fs=11)
    for x,n in((-3.4,'$O_1$'),(3.4,'$O_2$')):D(ax,(x,0),ms=6);T(ax,(x,0),n,(0,11))
@fig('2023-2_17')
def _():
    ax=nova(-.4,10.4,-.9,4.1,4.2);im=np.linspace(0,1,300)[None,:]
    from matplotlib.colors import LinearSegmentedColormap as M;m=M.from_list('e',['#6a3fb5','#2b62d9','#19a7c4','#35a845','#e8d32a','#ef8b23','#cc2a22'])
    for y,d,n in((2.4,0,'referência (laboratório)'),(.3,.9,'')):
        ax.imshow(im,extent=(0,10,y,y+.95),cmap=m,aspect='auto',alpha=.75,zorder=1)
        for x in(1.6,3.4,5.6,7.4):L(ax,(x+d,y),(x+d,y+.95),c='#111',lw=2.2)
        T(ax,(0,y+.95),n,(0,8),fs=11,ha='left')
    for x in(1.6,3.4,5.6,7.4):S(ax,(x,2.35),(.9,-1.05),K,lw=1)
    T(ax,(5,.3),'galáxia que se afasta',(0,-9),fs=11);T(ax,(10,.3),r'maior $\lambda$',(0,-9),fs=11,ha='right');T(ax,(0,.3),r'menor $\lambda$',(0,-9),fs=11,ha='left')
@fig('2012-2D1_15')
def _():
    ax=nova(-4.4,7,-1.4,8,3.9);b=np.array([0,5]);a=b+P_(150,4);L(ax,a,b,lw=3);L(ax,(-3.6,5),(0,5),c=G,ls='--',lw=1);L(ax,(0,5),(0,0),lw=1.8);solo(ax,-1,6.8);v=s(40);vx,vy=v*R3/2,v/2;t=np.linspace(0,.73,60);ax.plot(vx*t,5-vy*t-5*t*t,color=V,lw=1.9);S(ax,b,P_(-30,1.7),A,'$v$',(8,3));D(ax,a,b);xf=vx*.73;D(ax,(xf,0),c=V);D(ax,(5,0));T(ax,(5,0),'$C$',(4,11));T(ax,a,'$A$',(0,10));T(ax,b,'$B$',(4,11));T(ax,(-1.7,6),'$4$ m',(9,9),fs=11);cota(ax,(-.5,0),(-.5,5),'$5$ m',(-14,0));cota(ax,(0,-.55),(xf,-.55),r'$\approx 4$ m',(0,-9),V);T(ax,(0,5),'$30^\\circ$',(-46,8),fs=10)
@fig('2019-2D1_19')
def _():
    ax=nova(-.6,9.6,-1.2,7.6,3.7);L(ax,(0,0),(9.2,9.2*np.tan(rad(30))),lw=2);L(ax,(0,0),(9.2,0),c=G,ls='--',lw=1);T(ax,(0,0),'$30^\\circ$',(66,9),fs=10);u,n=P_(30),P_(120);w,h=1.5,2.05
    for k,(d,cx,cy,l,ok) in enumerate(((1.7,.13,1.0,'a',0),(4.7,.75,.8,'b',1),(7.7,1.38,1.6,'c',1))):
        o=u*d;pg(ax,[o,o+u*w,o+u*w+n*h,o+n*h],'#eef0f2');g=o+u*cx+n*cy;y=g[0]*np.tan(rad(30));cc=VD if ok else V;S(ax,g,(0,y-g[1]-.75),cc,lw=1.6);D(ax,g);T(ax,g,f'${l}$',(-7,4) if l!='a' else (7,4));T(ax,o+n*h+u*w/2,f'({k+1})',(-4,9),fs=11)
    T(ax,(.9,-.2),'vertical fora\nda base: tomba',(16,-13),V,9)
@fig('2015-2D1_11')
def _():
    ax=nova(-1.6,7.4,-1.5,4.2,3.9)
    for x,d in((.4,0),(5.2,1)):
        pg(ax,[(x-.7,0),(x+.7,0),(x+.7,1),(x-.7,1)],'#eef0f2');S(ax,(x,.5),(0,-1.6),A,'$P=1700$ N',(0,-8),fs=11)
        for q in((x-.6,x+.6) if d else (x,)):L(ax,(q,1),(q,3.4),c=G,lw=1.4);S(ax,(q,1),(0,1.4),V)
        T(ax,(x,2.2),'$T$',(-10,0),V) if not d else (T(ax,(x-.6,2.2),'$T$',(-10,0),V),T(ax,(x+.6,2.2),'$T$',(10,0),V));T(ax,(x,3.6),'$T=1700$ N' if not d else '$2T=1700$ N',(0,3),fs=12)
@fig('2025-2_17')
def _():
    ax=nova(-3.6,3.6,-3.5,3.5,2.9);ax.add_patch(Ellipse((0,0),4,5.4,fc='none',ec=G,ls='--',lw=1.2));c=(0,-1.81);C(ax,c,.36,K,fc='#444');T(ax,c,'$C$',(16,0));D(ax,(0,-2.7),(0,2.7),c=A,ms=8);S(ax,(0,-2.7),(2.0,0),V,'$v_1$ (maior)',(4,-10),fs=11);S(ax,(0,2.7),(-.75,0),V,'$v_3$ (menor)',(-14,11),fs=11);L(ax,c,(0,2.7),c=A,lw=1.2);T(ax,(0,.5),'$r_3$',(9,0),A);T(ax,(0,-2.7),'1',(-10,-8));T(ax,(0,2.7),'3',(9,7));D(ax,(2,0),(-2,0),c=A,ms=5);T(ax,(2,0),'2',(9,0));T(ax,(-2,0),'4',(-9,0))
@fig('2024-2_17')
def _():
    ax=nova(-2.9,5.2,-3.9,3,3.6);L(ax,(-2.6,0),(3,0),(3,-3.7),lw=1.7);pg(ax,[(-1,0),(1,0),(1,1.5),(-1,1.5)],'#eef0f2');L(ax,(1,.95),(3.35,.95),c=G);C(ax,(3.35,.6),.35,K,fc='w');L(ax,(3.7,.6),(3.7,-1.6),c=G);pg(ax,[(3.25,-2.4),(4.15,-2.4),(4.15,-1.6),(3.25,-1.6)],'#d5dae0');T(ax,(0,.95),'$200$ kg',(0,8),fs=11);S(ax,(1,.95),(1.3,0),V,'$T$',(-6,10));S(ax,(-1,.2),(-1.2,0),VD,'$f=200$ N',(8,11),fs=11);S(ax,(3.7,-1.6),(0,1.2),V,'$T$',(10,-5));S(ax,(3.7,-2.4),(0,-1.2),A,'$500$ N',(24,4),fs=11);T(ax,(4.15,-2),'$50$ kg',(20,0),fs=11);S(ax,(-.2,2.1),(1.1,0),K,'$a$',(6,5),1.3)
@fig('2023-2_18')
def _():
    ax=nova(-2.9,10.9,-1.6,3.2,4.7);solo(ax,-2.6,10.6)
    for x,w,h,n,m in((0,2.6,2,'1','$400$ kg'),(2.6,1.5,1.1,'2',''),(4.1,4.4,1.7,'3','$700$ kg')):pg(ax,[(x,0),(x+w,0),(x+w,h),(x,h)],'#eef0f2' if n!='2' else '#d5dae0');T(ax,(x+w/2,h),n+(': '+m if m else ''),(0,9),fs=11)
    S(ax,(-2.1,.5),(2.1,0),V,'$1200$ N',(-32,10),fs=11);S(ax,(2.6,.55),(1.1,0),V);S(ax,(4.1,.55),(1.4,0),VD);T(ax,(3.1,0),'$F_{12}=800$ N',(-14,-13),V,11);T(ax,(5.5,0),'$F_{23}=700$ N',(18,-13),VD,11);S(ax,(9.2,.9),(1.4,0),K,'$a$',(-16,9),1.3)
@fig('2013-2D1_11')
def _():
    ax=nova(-1.8,7.6,-2.8,3.1,3.7)
    for x,n,p,h,g in((.4,'caixa: $300$ kg','$3000$ N',1.3,1),(4.8,'contrapeso: $500$ kg','$5000$ N',2,-1)):
        pg(ax,[(x-.6,-.45),(x+.6,-.45),(x+.6,.45),(x-.6,.45)],'#eef0f2');S(ax,(x,.45),(0,1.55),V,'$T$',(10,-4));S(ax,(x,-.45),(0,-h),A,p,(26,5),fs=11);S(ax,(x-1.15,-.5*g),(0,1.0*g),K,'$a$',(-8,-5*g),1.3);T(ax,(x,2.6),n,fs=11)
@fig('2021-2G_17')
def _():
    ax=nova(-4.6,3.2,-1.9,2.9,3.6);solo(ax,-4.4,3);pg(ax,[(-1,.35),(1,.35),(1,1),(.65,1.6),(-.65,1.6),(-1,1)],'#eef0f2');[pg(ax,[(x,0),(x+.35,0),(x+.35,.4),(x,.4)],'#444') for x in(-.95,.6)];S(ax,(0,.9),(0,-1.7),A,'$P=mg$',(26,2),fs=12);S(ax,(0,.9),(0,1.7),VD,'$N$',(10,-2));S(ax,(-.95,.05),(-1.7,0),V,'$f_{at}$',(2,11));T(ax,(-4.2,.05),'centro\nda curva',(8,19),G,10);S(ax,(-2.9,-.7),(-1.3,0),G,'$R=30$ m',(38,-10),1,11)
@fig('2020-2_17')
def _():
    ax=nova(-1.3,4.5,-.5,4.5,3.0);t=np.linspace(-5,95,80)
    for r in(2.6,3.8):ax.plot(r*np.cos(rad(t)),r*np.sin(rad(t)),color=G,lw=1.4)
    ax.fill(np.r_[2.6*np.cos(rad(t)),3.8*np.cos(rad(t[::-1]))],np.r_[2.6*np.sin(rad(t)),3.8*np.sin(rad(t[::-1]))],color='#eceff2');p=P_(45,3.2);S(ax,p,-P_(45,1.9),V,'$F\\approx 6{,}5\\,mg$',(-44,6),fs=12);S(ax,p,P_(135,1.35),A,'$v$',(3,9));D(ax,p,ms=10);D(ax,(0,0));T(ax,(0,0),'centro da curva',(34,-10),fs=10);L(ax,(0,0),P_(45,1.3),c=G,ls='--',lw=1)
@fig('2018-2D1_20')
def _():
    ax=nova(-1.55,1.85,-1.35,1.35,3.0);C(ax,(0,0),1.13,K,1.5,fc='#dfe3e8');C(ax,(0,0),1,K,1.5,fc='w');D(ax,(0,0));L(ax,(0,0),(1,0),c=G,ls='--',lw=1);T(ax,(.5,0),'$R=1000$ m',(0,9),G,10)
    for a in(270,):
        p=P_(a);q=P_(a,.72);L(ax,p,q,c=K,lw=2.4);D(ax,P_(a,.67),ms=8);S(ax,(p[0]+.0,p[1]+.02),(0,.78),V,'$N$ (sensação de peso)',(0,4),lw=1.6,fs=10) if 0 else S(ax,(p[0]+.12,p[1]),(0,.6),V,'$N$',(9,-4))
    t=np.linspace(110,160,30);ax.plot(1.25*np.cos(rad(t)),1.25*np.sin(rad(t)),color=A,lw=1.6);S(ax,P_(157,1.25),P_(163,1.25)-P_(157,1.25),A);T(ax,P_(135,1.25),r'$\omega$',(-9,7),A)
@fig('2017-2_15')
def _():
    ax=nova(-1.6,2.3,-1.45,1.45,3.1);C(ax,(0,0),1,K,1.4,fc='#eef4fb');L(ax,(0,-1.35),(0,1.35),c=G,ls='--',lw=1.2);L(ax,(-1,0),(1,0),c=G,lw=1);T(ax,(-1,0),'equador',(-21,0),G,9)
    for a,n,c,t in((45,'A',V,'$r_A$'),(10,'B',A,'$r_B$')):
        p=P_(a);L(ax,(0,p[1]),p,c=c,lw=2);D(ax,p,c=c,ms=7);T(ax,(p[0]/2,p[1]),t,(0,9),c);T(ax,p,{'A':'$A$ (Ottawa, $45^\\circ$)','B':'$B$ (Caracas, $10^\\circ$)'}[n],(48,3),c,10)
    T(ax,(0,1.35),r'$\omega$',(10,-4),G)
@fig('2024-2_19')
def _():
    ax=nova(-.3,10.3,-2.6,2.2,4.4);g=lambda x,c,h:h*np.exp(-((x-c)/.55)**2)
    for y,t in((1,0),(-1.4,1)):
        x=np.linspace(0,5,200);ax.plot(x,y+(g(x,2.6,-.55) if t else g(x,2.6,.75)),color=A,lw=1.5);x=np.linspace(5,10,200);ax.plot(x,y+(g(x,7,.6) if t else 0*x),color='#6b7280',lw=4);D(ax,(5,y),ms=6)
        if not t:S(ax,(2,2.0),(1.2,0),K,lw=1.3)
        else:S(ax,(3.1,-.95),(-1.2,0),K,lw=1.3);S(ax,(6.4,-.5),(1.2,0),K,lw=1.3);T(ax,(2.6,-2.0),'refletido, invertido',(0,-10),fs=10);T(ax,(7.6,-1.4),'transmitido, sem inversão',(0,-12),fs=10)
        T(ax,(10,y),'antes' if not t else 'depois',(-14,13),G,10)
@fig('2022-2_18')
def _():
    ax=nova(-3.2,3.6,-2.6,2.4,3.6);[pg(ax,[(-.12,a),(.12,a),(.12,b),(-.12,b)],'#9aa1a9',K,1) for a,b in((.5,2.3),(-2.5,-.5))]
    for x in(-2.4,-1.8,-1.2,-.6):L(ax,(x,-1.5),(x,1.5),c=A,lw=1.1)
    t=np.linspace(-88,88,60)
    for r in(.6,1.2,1.8,2.4):ax.plot(.12+r*np.cos(rad(t)),r*np.sin(rad(t))*.97,color=A,lw=1.1)
    for y in(-.35,.35):S(ax,(-2.9,y),(6.1,0),V,lw=1.5)
    T(ax,(3.2,.0),'luz',(2,0),V,11);T(ax,(-1.5,1.5),'som',(0,9),A,11);D(ax,(1.1,2.1),ms=8);T(ax,(1.1,2.1),'ouve, mas não vê',(50,2),fs=10)
@fig('2021-2G_24')
def _():
    ax=nova(-.3,14.6,-3.4,2.6,4.8);x=np.linspace(0,4,300)
    for x0,h in((0,.45),(5,.45),(10.2,.95)):ax.plot(x0+x,1.2+h*np.sin(2*np.pi*x/1.33),color=A,lw=1.6);L(ax,(x0,1.2),(x0+4,1.2),c='#c4c9cf',lw=.8)
    for x0,k in((0,1),(5,-1),(10.2,0)):
        d=.5+.45*k*np.cos(2*np.pi*x/1.33);ax.imshow(1-d[None,:]*.75,extent=(x0,x0+4,-2,-.9),cmap='gray',vmin=0,vmax=1,aspect='auto');pg(ax,[(x0,-2),(x0+4,-2),(x0+4,-.9),(x0,-.9)],'none',K,1)
    for y in(1.2,-1.45):T(ax,(4.5,y),'+');T(ax,(9.6,y),'=')
    T(ax,(7,-.2),'em fase: interferência construtiva',(0,0),A,10);T(ax,(7,-2.6),'compressão + rarefação: interferência destrutiva',fs=10);ax.set_xlim(-.3,14.6);ax.set_ylim(-3,2.4)
@fig('2019-2D1_17')
def _():
    ax=nova(-1.4,7.6,-2.1,1.7,3.9);pg(ax,[(6.4,-1.2),(6.9,-1.2),(6.9,1.5),(6.4,1.5)],'#9aa1a9');S(ax,(0,.4),(6.3,0),A,'emissão',(-90,9),fs=11);S(ax,(6.3,-.25),(-6.2,0),V,'eco',(92,-9),fs=11);D(ax,(-.2,.08),ms=9);T(ax,(-.2,.08),'morcego',(-4,16),fs=10);cota(ax,(-.2,-1.35),(6.4,-1.35),'$d$',(0,-9))
@fig('2016-2D1_11')
def _():
    ax=graf(4.2,2.9,'tempo desde o terremoto (s)','distância (km)',(0,260),(0,1300));tp,ts,d=128.6,228.6,1029;ax.plot([0,150],[0,1200],color=A,lw=2);ax.plot([0,258],[0,1161],color=V,lw=2);L(ax,(0,d),(ts,d),c=G,ls='--',lw=1);L(ax,(tp,d),(tp,0),c=G,ls='--',lw=1);L(ax,(ts,d),(ts,0),c=G,ls='--',lw=1);D(ax,(tp,d),(ts,d));cota(ax,(tp,250),(ts,250),r'$\Delta t=100$ s',(0,9),K,11);T(ax,(75,600),'primária\n8,0 km/s',(-28,14),A,10);T(ax,(180,810),'secundária\n4,5 km/s',(24,-26),V,10);T(ax,(0,d),r'$d\approx 1030$',(32,8),fs=11)
def espelho(ax,f,p,h,Y):
    t=np.linspace(-Y,Y,60);ax.plot(-t*t/(4*f)*.6,t,color=K,lw=2.2)
    for y in np.linspace(-Y,Y,9):x=-y*y/(4*f)*.6;L(ax,(x,y),(x+.18*Y/2.6,y+.18*Y/2.6),c=G,lw=.9)
def conc(ax,f,p,h,Y,lab):
    q=p*f/(f-p);H=h*q/p;espelho(ax,f,p,h,Y);S(ax,(-p,0),(0,h),A,lw=2.4);S(ax,(q,0),(0,H),V,lw=2.4);L(ax,(-p,h),(0,h),c=VD,lw=1.3);u=np.array([-f,-h]);S(ax,(0,h),u*.78,VD,lw=1.3);L(ax,(0,h),(q,H),c=VD,ls='--',lw=1.1)
    w=np.array([-p,h]);S(ax,(0,0),np.array([-p,-h])*1.25,'#8a5a00',lw=1.3);L(ax,(-p,h),(0,0),c='#8a5a00',lw=1.3);L(ax,(0,0),(q,H),c='#8a5a00',ls='--',lw=1.1);D(ax,(-f,0));T(ax,(-f,0),'$F$',(-2,-10));return q,H
@fig('2019-2D1_20')
def _():
    ax=nova(-7.6,7.2,-2.9,4.2,4.4);L(ax,(-7.4,0),(7,0),c=G,lw=1);q,H=conc(ax,6,3,1.7,2.7,0);T(ax,(-3,1.7),'objeto',(0,9),A,10);T(ax,(q,H),'imagem virtual,\ndireita e maior',(-10,19),V,10)
@fig('2012-2D1_11')
def _():
    ax=nova(-7.6,6.2,-3.1,4,4.4);L(ax,(-7.4,0),(6,0),c=G,lw=1);q,H=conc(ax,6,2.6,1.6,2.6,0);T(ax,(-2.6,0),'$4$ cm',(-3,-9),A,10);T(ax,(q,H/2),'$4{,}8$ cm',(23,0),V,10);cota(ax,(-2.6,-2.55),(0,-2.55),'$10$ cm',(0,-9),A,10);cota(ax,(0,-2.55),(q,-2.55),'$12$ cm',(0,-9),V,10);T(ax,(-6,-1.6),'fora de escala',(6,-18),G,9)
@fig('2017-2_17')
def _():
    ax=nova(-2.3,2.5,-2.1,2.1,2.9);C(ax,(0,0),1.3*s(2),G,1,'--');L(ax,(0,0),(0,2),lw=2.6);L(ax,(0,0),(2.2,0),lw=2.6);q=1.3;P=[(q,q),(-q,q),(-q,-q),(q,-q)];pg(ax,P,'none',A,1.1);D(ax,P[0],ms=8);D(ax,*P[1:],c=V,ms=8);T(ax,P[0],'$J$',(9,6));T(ax,P[1],'$I_1$',(-10,6),V);T(ax,P[3],'$I_2$',(11,-5),V);T(ax,P[2],'$I_3$',(-10,-7),V);L(ax,P[0],P[2],c=G,ls=':',lw=1)
@fig('2013-2D1_14')
def _():
    ax=nova(-1.2,5.5,-.9,5.4,3.0);i=38;t=np.tan(rad(i));p=(5,2.6);q=(5-2.6/t,0);a=(p[0]-2.2,p[1]+2.2*t);b=(q[0]-1.7,1.7*t);pg(ax,[p,q,(5,0)],FA,'none');L(ax,(5,0),(5,5.2),lw=2.6);L(ax,(-1,0),(5,0),lw=2.6);meio(ax,a,p,V);meio(ax,p,q,V);meio(ax,q,b,V,.6);L(ax,p,(2.6,p[1]),c=G,ls='--',lw=1);L(ax,q,(q[0],2.3),c=G,ls='--',lw=1);reto(ax,(5,0),(-1,0),(0,1),.25)
    ang(ax,p,(0,p[1]),a,.8);ang(ax,p,(0,p[1]),q,.95);T(ax,p,'$i$',(-34,11));T(ax,p,'$i$',(-39,-12));ang(ax,q,p,(5,0),.6);T(ax,q,'$i$',(26,8));ang(ax,q,(q[0],3),p,.95);T(ax,q,'$90^\\circ-i$',(26,46),fs=10);ang(ax,q,(q[0],3),b,.75);T(ax,q,'$r$',(-12,29));T(ax,(5,5.2),'(1)',(-12,-3),fs=10);T(ax,(-1,0),'(2)',(4,-9),fs=10)
@fig('2026-2_39')
def _():
    ax=nova(-7.4,4,-2.6,3.4,4.2);L(ax,(-7.2,0),(3.8,0),c=G,lw=1);h=2.1;L(ax,(0,-2.2),(0,2.8),lw=1.6);[L(ax,(-.35,y+.35*g),(0,y),(.35,y+.35*g),lw=1.6) for y,g in((2.8,1),(-2.2,-1))];p,f=6,4;q=2.4;H=.84;S(ax,(-p,0),(0,h),A,lw=2.4);S(ax,(-q,0),(0,H),V,lw=2.4);L(ax,(-p,h),(0,h),c=VD,lw=1.3);S(ax,(0,h),(2.1,2.1*h/f),VD,lw=1.3);L(ax,(0,h),(-f,0),c=VD,ls='--',lw=1.1);L(ax,(-p,h),(0,0),c='#8a5a00',lw=1.3);S(ax,(0,0),(3,-1.05),'#8a5a00',lw=1.3);D(ax,(-f,0));T(ax,(-f,0),'$F$',(0,-10));T(ax,(-p,h),'objeto',(0,9),A,10);T(ax,(-q,0),'imagem virtual,\ndireita e menor',(0,-31),V,10)
@fig('2021-2G_20')
def _():
    ax=nova(-3.4,10.8,-6,1.4,4.8)
    for r,(n,f0) in enumerate((('miopia',.35),('hipermetropia',2.3))):
        for c in(0,1):
            o=np.array([c*7.2,-r*3.9]);R=1.15;ax.add_patch(Circle(o,R,fc='#f6f8fa',ec=K,lw=1.4));ax.add_patch(Ellipse(o-[1.0,0],.3,1.1,fc=FA,ec=A,lw=1.2,zorder=4));xe=o[0]-1.0;xf=o[0]+(R if c else f0);h=.42
            for g in(1,-1):
                if c:
                    h2=.5*g if r==0 else .36*g;hl=.36*g if r==0 else .5*g;L(ax,(o[0]-3,o[1]+hl),(o[0]-2,o[1]+hl),(xe,o[1]+h2),(xf,o[1]),c=V,lw=1.2)
                else:
                    L(ax,(o[0]-3,o[1]+h*g),(xe,o[1]+h*g),(min(xf,o[0]+R*.97),o[1]+h*g*(1-(min(xf,o[0]+R*.97)-xe)/(xf-xe))),c=V,lw=1.2)
                    if f0>R:L(ax,(o[0]+R*.97,o[1]+h*g*(1-(o[0]+R*.97-xe)/(xf-xe))),(xf,o[1]),c=V,lw=1.1,ls='--')
            D(ax,(xf,o[1]),c=V)
            if c:
                x=o[0]-2;t=np.linspace(-.75,.75,30);b=(.06+.25*(t/.75)**2) if r==0 else (.28*(1-(t/.75)**2)+.01);ax.fill(np.r_[x-b,(x+b)[::-1]],np.r_[o[1]+t,o[1]+t[::-1]],fc=FA,ec=A,lw=1.1,zorder=4)
            T(ax,o-[0,1.15],(n if not c else 'com lente '+('divergente' if r==0 else 'convergente')),(0,-10),fs=10)
@fig('2024-2_20')
def _():
    ax=nova(-.8,11.4,-2.7,3.5,4.5);R,h,xo=1.7,.75,5;ax.add_patch(Circle((0,0),R,fc='#fde9a9',ec='#d9a400',lw=1.3,zorder=1));L(ax,(xo,-h),(xo,h),lw=3.4);X=10.9
    f=lambda y0,y1,x:y0+(y1-y0)*x/xo
    pg(ax,[(xo,h),(X,f(-R,h,X)),(X,f(R,-h,X)),(xo,-h)],'#dfe3e8','none');xc=xo*R/(R-h);xx=min(X,xc);pg(ax,[(xo,h),(xx,f(R,h,xx)),(xx,f(-R,-h,xx)),(xo,-h)],'#555c66','none')
    for g in(1,-1):L(ax,(0,g*R),(xx,f(g*R,g*h,xx)),c=G,lw=.9);L(ax,(0,-g*R),(X,f(-g*R,g*h,X)),c=G,lw=.9)
    for x,n in((6.7,'parede perto'),(8.5,'parede longe')):L(ax,(x,-2.3),(x,2.6),c=V,lw=1.6);T(ax,(x,2.6),n,(-6 if x<7 else 8,8 if x<7 else 20),V,9)
    T(ax,(0,0),'Sol',fs=11);T(ax,(xo,-h),'pessoa',(-8,-10),fs=10);T(ax,(9.8,1.5),'penumbra',(0,8),fs=10) if 0 else T(ax,(9.9,0),'penumbra',fs=10);T(ax,(5.85,0),'sombra',c='w',fs=9)
@fig('2018-2D1_19')
def _():
    ax=nova(-1.6,10.8,-1.9,2.1,4.7);ax.add_patch(Circle((0,0),1.5,fc='#fde9a9',ec='#d9a400',lw=1.3));xe,r=6,.8;f=lambda g,x:g*(1.5+(r-1.5)*x/xe);X=10.4;pg(ax,[(xe,r),(X,f(1,X)),(X,f(-1,X)),(xe,-r)],'#555c66','none');[L(ax,(0,g*1.5),(X,f(g,X)),c=G,lw=.9) for g in(1,-1)];ax.add_patch(Circle((xe,0),r,fc='#cfe3f7',ec=A,lw=1.4,zorder=5));ax.add_patch(Circle((9,0),.24,fc='#e8e8e8',ec=K,lw=1.1,zorder=5));T(ax,(0,0),'Sol',fs=11);T(ax,(xe,0),'Terra',fs=11);T(ax,(9,0),'Lua',(0,26),fs=11);T(ax,(9.2,-1),'sombra da Terra',(-6,-8),fs=10);S(ax,(8.75,0),(-.95,0),'#ffd24d',lw=1.4)
@fig('2025-2_20')
def _():
    ax=nova(-3.1,3.6,-3.5,1.2,3.4);pg(ax,[(-2.4,-3.2),(0,-3.2),(0,.9),(-2.4,.9)],FA,'none');L(ax,(-2.4,1.1),(-2.4,-3.2),(0,-3.2),(0,-.17));L(ax,(0,.17),(0,1.1));t=np.linspace(0,3.05,80);k=.33;cur=lambda t,w:np.array([t,-k*t*t])+w*np.array([2*k*t,1])/s(1+4*k*k*t*t)
    a=np.array([cur(x,.17) for x in t]);b=np.array([cur(x,-.17) for x in t]);ax.fill(np.r_[a[:,0],b[::-1,0]],np.r_[a[:,1],b[::-1,1]],color=FA);ax.plot(*a.T,color=A,lw=1.5);ax.plot(*b.T,color=A,lw=1.5);w=.17
    P=np.array([-3.,.02]);d=np.array([1.,0]);pts=[P,np.array([0.,.02])];p=pts[-1].copy()
    def sd(q):
        T0=np.linspace(max(0,q[0]-.8),q[0]+.8,400);c=np.c_[T0,-k*T0*T0];i=np.argmin(np.hypot(*(c-q).T));n=np.array([2*k*T0[i],1])/s(1+4*k*k*T0[i]**2);return (q-c[i])@n,n,T0[i]
    for _ in range(6000):
        q=p+d*.004;v,n,tt=sd(q)
        if tt>3.02:break
        if abs(v)>w and (d@n)*np.sign(v)>0:pts.append(q.copy());d=d-2*(d@n)*n
        p=q
    pts.append(p);L(ax,*pts,c=V,lw=1.6);D(ax,*pts[2:-1],c=V,ms=3.5);T(ax,(-1.2,-1.6),'água',c=A,fs=11);T(ax,(.8,-2.2),'ar',fs=11);T(ax,pts[2],'reflexões\ntotais',(44,14),V,10);T(ax,(-3,0),'laser',(6,9),V,10)
@fig('2023-2_23')
def _():
    a=np.degrees(np.arctan(.5));ax=nova(-.5,6.6,-.7,5,3.5);u,n=P_(a),P_(a+90);pg(ax,[(0,0),(6.2,0),(6.2,3.1)],'#f1f3f5');o=u*3.6;pg(ax,[o-u*.7,o+u*.7,o+u*.7+n*.85,o-u*.7+n*.85],FA);g=o+n*.42;S(ax,g,(0,-1.75),A,'$mg$',(13,3));S(ax,g,n*1.75*np.cos(rad(a)),VD,'$N$',(-9,2));S(ax,g,u*1.6*.78,V,'$f_{at}$',(8,8));D(ax,g);S(ax,g-u*.75+n*.75,-u*1.1,K,'$v$ constante',(-22,11),1.3,11);T(ax,(0,0),r'$\theta$',(26,6))
@fig('2017-2_19')
def _():
    ax=nova(-2.4,5.4,-.9,5.7,2.6)
    for x,a,b,m,n,c in((0,'$2$','$27$','$h$','$h$ (cm)',A),(3,'$0$','$100$',r'$\theta$',r'$\theta$ ($^\circ$C)',V)):
        L(ax,(x,0),(x,4.6),c=c,lw=2.4);T(ax,(x,4.6),n,(0,12),c,12);
        for y,t in((.4,a),(4.1,b),(2.5,m)):D(ax,(x,y),c=c,ms=5);T(ax,(x,y),t,((-14 if x==0 else 16),0),c)
    for y in(.4,4.1,2.5):L(ax,(0,y),(3,y),c=G,ls='--',lw=1)
    T(ax,(1.5,.4),'fusão',(0,-8),fs=10);T(ax,(1.5,4.1),'ebulição',(0,8),fs=10)
@fig('2011-2D1_13')
def _():
    ax=nova(-3.4,5.2,-3.1,3.1,3.0);pg(ax,[(-1.8,2),(1.8,2),(1.8,2.9),(-1.8,2.9)],FV,V);pg(ax,[(-1.8,-2.9),(1.8,-2.9),(1.8,-2),(-1.8,-2)],FA,A);C(ax,(0,0),.85,K,1.6,fc='#f1f3f5');T(ax,(0,2.45),'caldeira',fs=11);T(ax,(0,-2.45),'ambiente',fs=11);T(ax,(0,0),'máquina',fs=10);S(ax,(0,2),(0,-1.12),V,'$Q_q=800$ J',(38,13),2.4,11);S(ax,(0,-.88),(0,-1.1),A,'$Q_f=200$ J',(38,13),2,11);S(ax,(.88,0),(1.6,0),VD,'$W=600$ J',(14,-12),2.4,11)
@fig('2017-2_20')
def _():
    ax=nova(-3,3.6,-3.2,3.3,2.8);pg(ax,[(-.35,-2.9),(.35,-2.9),(.35,2.9),(-.35,2.9)],'#d5dae0');[ax.add_patch(Ellipse((0,y),2.4,.5,fc='none',ec='#b5651d',lw=2.6,zorder=4)) for y in(-2.4,-2,-1.6,-1.2)];ax.add_patch(Ellipse((0,1.1),2.4,.55,fc='none',ec=K,lw=4,zorder=5));S(ax,(-1.9,-1.9),(0,1.7),A,r'$B$ variável',(-6,9),fs=11);S(ax,(1.2,1.1),(0,1.4),V,'$F$ (repulsão)',(33,2),fs=11);S(ax,(1.2,1.1),(0,-1.4),VD,'$P$',(11,2));T(ax,(1.2,-1.8),'bobina\n(corrente alternada)',(44,-4),fs=9);T(ax,(-1.2,1.1),'anel com\ncorrente induzida',(-28,24),fs=9)
@fig('2016-2D1_14')
def _():
    ax=nova(-1,8,-2.2,3,3.8);pg(ax,[(1,1),(5.5,1),(5.5,2.4),(1,2.4)],'#eef0f2');T(ax,(3.25,1.95),'trem',fs=11);pg(ax,[(2.3,.45),(4.2,.45),(4.2,1.35),(2.3,1.35)],FV,V);T(ax,(3.25,.9),'N',c=V);pg(ax,[(-.5,-1.9),(7.4,-1.9),(7.4,-1),(-.5,-1)],'#d5dae0');T(ax,(3.25,-1.2),'N',(0,-3),A);T(ax,(5.9,-1.45),'trilho condutor',fs=10);T(ax,(1.15,-1.45),'polo induzido',fs=10,c=A);S(ax,(2.0,.75),(0,1.45),V,'$F$',(-9,-5)) if 0 else S(ax,(3.25,-.75),(0,1.1),V,'$F$ (repulsão)',(44,-14),fs=11);S(ax,(5.6,1.7),(1.5,0),K,'$v$',(-6,10),1.4)
@fig('2022-2_17')
def _():
    ax=nova(-1.2,5.4,-1.1,4.2,2.9);eixos(ax,-.4,5.2,-.4,4,'$T$ (K)','$V$',(-14,-11));L(ax,(0,0),(4.8,3.6),c=A,lw=2);
    for k,n in((1.8,'T'),(3.6,'2T')):L(ax,(k,0),(k,k*.75),(0,k*.75),c=G,ls='--',lw=1);D(ax,(k,k*.75),c=A);T(ax,(k,0),f'${n}$',(0,-9));T(ax,(0,k*.75),f'${n.replace("T","V")}$',(-11,0))
    T(ax,(4.8,3.6),'pressão constante',(-46,8),A,10)
@fig('2021-2M_23')
def _():
    ax=nova(-3.3,3.6,-3.6,3.4,2.7);C(ax,(0,.5),1.6,V,1.6,fc=FV);pg(ax,[(-.4,-2.4),(.4,-2.4),(.4,-1.9),(-.4,-1.9)],'#e2c79a');L(ax,(-.95,-.8),(-.35,-1.9),lw=1);L(ax,(.95,-.8),(.35,-1.9),lw=1);T(ax,(0,.55),'ar quente\n(menos denso)',(0,-16),fs=10);T(ax,(-2.5,-1.6),'ar frio\n(mais denso)',fs=10);S(ax,(0,.9),(0,2.3),A,'$E$',(11,-5),2.4);S(ax,(0,-2.4),(0,-1.0),VD,'$P$',(11,4),2.4);D(ax,(0,.9));T(ax,(2.6,2.6),'$E>P$',fs=13)
@fig('2013-2D1_16')
def _():
    ax=nova(-3.4,3.8,-3.6,1.9,3.0);ax.add_patch(Polygon([(-3.3,-3.5),(3.7,-3.5),(3.7,0),(-3.3,0)],fc=FA,ec='none',zorder=0));Q=[(-1.5,0),(-1.9,-1),(-1.2,-2.3),(0,-2.9),(1.2,-2.2),(1.8,-1),(1.3,0),(.7,.45),(.1,.85),(-.6,.4)];pg(ax,Q,'w',K,1.4);L(ax,(-3.3,0),(3.7,0),c=A,lw=1.5);T(ax,(2.4,.45),r'$\frac{1}{10}V$',(4,4));T(ax,(2.75,-1.7),r'$\frac{9}{10}V$',(3,0));S(ax,(0,-1.2),(0,-1.0),VD,'$P$',(10,6));S(ax,(0,-1.2),(0,1.0),V,'$E$',(10,-6));D(ax,(0,-1.2));T(ax,(-2.6,-3),'água',c=A,fs=11)
@fig('2013-2D1_17')
def _():
    ax=nova(-.9,6,-.9,2.9,3.4);v=5;o=(0,0);p2=P_(60,2.5);S(ax,o,(5,0),K,'$v_0=10$ m/s',(-8,-11),fs=12);S(ax,o,p2,V,'$v_2$',(-6,8));S(ax,p2,np.array([5,0])-p2,A);T(ax,(p2+np.array([5,0]))/2,'$v_1$',(8,8),A);reto(ax,p2,-p2,np.array([5,0])-p2,.28);ang(ax,o,(1,0),p2,.7);T(ax,o,'$60^\\circ$',(32,14),fs=10);T(ax,(5,0),'$30^\\circ$',(-50,9),fs=10)
@fig('2022-2_19')
def _():
    ax=nova(-.5,8.6,-1.9,1.9,4.2);L(ax,(0,-1.5),(0,1.5),lw=3);L(ax,(8,-1.5),(8,1.5),lw=3);x=np.linspace(0,8,300)
    for g,l in((1,'-'),(-1,'--')):ax.plot(x,g*np.sin(np.pi*x/2),color=A,lw=1.7,ls=l)
    L(ax,(0,0),(8,0),c='#c4c9cf',lw=.8);D(ax,(2,0),(4,0),(6,0),c=V);D(ax,(1,0),(3,0),(5,0),(7,0),c=VD);T(ax,(4,-1.2),'nós: aquece pouco',(-62,-14),V,10);T(ax,(4,-1.2),'ventres: aquece muito',(58,-14),VD,10);T(ax,(0,1.5),'parede metálica',(42,8),fs=10)
@fig('2019-2D1_15')
def _():
    ax=nova(-3.2,4.6,-3.5,-.6,3.5);L(ax,(-1,-1.28),(2,-1.28),c=K,lw=2.2);L(ax,(-1,-2.93),(2,-2.93),c=K,lw=2.2);T(ax,(-1,-1.28),'$E_2=-1{,}28$ eV',(-42,0),fs=11);T(ax,(-1,-2.93),'$E_1=-2{,}93$ eV',(-42,0),fs=11);S(ax,(0,-1.28),(0,-1.6),V,lw=2);D(ax,(0,-1.28),c=A,ms=8);x=np.linspace(0,1.5,200);ax.plot(1+x,-2.1+.13*np.sin(2*np.pi*x/.3),color='#8a2be2',lw=1.4);S(ax,(2.5,-2.1),(.35,0),'#8a2be2');T(ax,(3,-2.1),'fóton\n$1{,}65$ eV',(28,0),'#8a2be2',11)
@fig('2015-2D1_18')
def _():
    ax=nova(-3.6,5.2,-2.6,2.7,3.8);S(ax,(-3.4,0),(2.6,0),A,lw=1.5);T(ax,(-2.4,0),'elétrons',(0,10),A,10);[pg(ax,[(-.08,a),(.08,a),(.08,b),(-.08,b)],'#555',K,1) for a,b in((.62,2.4),(-.42,.42),(-2.4,-.62))];t=np.linspace(-75,75,50)
    for y in(.52,-.52):
        for r in(.5,1,1.5,2,2.5):m=(abs(y+r*np.sin(rad(t)))<2.35);ax.plot(np.where(m,.08+r*np.cos(rad(t)),np.nan),y+r*np.sin(rad(t)),color=G,lw=.8)
    y=np.linspace(-2.4,2.4,400);I=np.cos(np.pi*y/.8)**2*np.exp(-(y/2.0)**2);ax.imshow(1-I[::-1,None],extent=(3.0,3.6,-2.4,2.4),cmap='gray',vmin=0,vmax=1,aspect='auto');pg(ax,[(3,-2.4),(3.6,-2.4),(3.6,2.4),(3,2.4)],'none',K,1);ax.plot(3.75+1.2*I,y,color=V,lw=1.5);T(ax,(4.3,2.4),'elétrons\ndetectados',(4,14),V,9);ax.set_xlim(-3.6,5.2);ax.set_ylim(-2.6,3.1)
@fig('2012-2D1_20')
def _():
    ax=nova(-1.6,8.6,-2.9,2.6,4.2)
    for y,w,n,c in((1.3,(.06,.12),'laser','#e58b84'),(-1.2,(.25,1.35),'lanterna','#f3d98b')):
        pg(ax,[(0,y-w[0]),(7.2,y-w[1]),(7.2,y+w[1]),(0,y+w[0])],c,'none');pg(ax,[(-1.3,y-.3),(0,y-.3),(0,y+.3),(-1.3,y+.3)],'#444');T(ax,(-.65,y),n,(0,17),fs=11);L(ax,(7.2,y-1.4 if y<0 else y-.6),(7.2,y+(1.45 if y<0 else .8)),lw=2.4)
    T(ax,(7.2,1.3),'ponto\npequeno',(26,0),fs=9);T(ax,(7.2,-1.2),'mancha\nlarga',(24,0),fs=9)
if __name__=='__main__':
    roda(0);l=list(FIG);folha(l[:25],'/tmp/m1.png');folha(l[25:],'/tmp/m2.png');print(l)
