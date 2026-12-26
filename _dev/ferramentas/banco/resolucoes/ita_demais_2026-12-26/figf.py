import sys;sys.path.insert(0,'/home/claude/ita/work')
from figr import *
import figr;FIG.clear()
VD='#1b7f4b'
def S(ax,p,v,c=V,t=None,d=(0,0),lw=1.8,fs=13):
    q=(p[0]+v[0],p[1]+v[1]);ax.annotate('',q,p,arrowprops=dict(arrowstyle='-|>',color=c,lw=lw,shrinkA=0,shrinkB=0,mutation_scale=12),zorder=7)
    if t:T(ax,q,t,d,c,fs)
def cota(ax,p,q,t,d,c=G,fs=12):
    ax.annotate('',q,p,arrowprops=dict(arrowstyle='<|-|>',color=c,lw=1,shrinkA=0,shrinkB=0,mutation_scale=8),zorder=5);T(ax,((p[0]+q[0])/2,(p[1]+q[1])/2),t,d,c,fs)
def solo(ax,x0,x1,y=0): 
    L(ax,(x0,y),(x1,y),c=K,lw=1.6);ax.axhspan(y-.0,y,0,0)
@fig('T2027_14')
def _():
    ax=nova(-2.6,4.9,-1.75,4.15,4.0);solo(ax,-1.6,4.8);C(ax,(0,1),1,K,1.6,fc=FA);C(ax,(2*s(2),2),2,K,1.6);c=np.array([0,1]);u=np.array([2*s(2),1])/3;p=c+u;n=np.array([-u[1],u[0]])
    L(ax,c,(2*s(2),2),c=G,ls='--',lw=1);S(ax,(-s(.75)-1.25,1.5),(1.25,0),V,'$F$',(-34,9));S(ax,c,(0,-1.55),A,'$mg$',(-15,3),A and 1.8);S(ax,(0,0),(0,.8),VD,'$N_1$',(-12,-1));S(ax,(0,0),(.95,0),VD,'$f_1$',(3,-10));S(ax,p,-u*1.0,VD);S(ax,p,n*.95,VD,'$f_2$',(-9,4));T(ax,p-u*.62,'$N_2$',(6,-11),VD);D(ax,c,(2*s(2),2))
@fig('T2027_17')
def _():
    ax=nova(-1.5,11.1,-1.5,1.5,5.0);C(ax,(0,0),1,A,1.6,fc=FA);C(ax,(10,0),.42,G,1.6,fc='#e6e8eb');L(ax,(1,0),(9.58,0),c=G,ls='--',lw=1);S(ax,(1,0),(1.5,0),V,'$v_0$',(-3,10));D(ax,(9,0),c=V);T(ax,(9,0),'equilíbrio',(-20,13),V,10);T(ax,(0,0),'Terra',fs=11);T(ax,(10,0),'Lua',(0,17),fs=11)
    cota(ax,(0,-1.25),(9,-1.25),r'$\frac{9D}{10}$',(0,12));cota(ax,(9,-1.25),(10,-1.25),r'$\frac{D}{10}$',(2,13))
@fig('T2027_18')
def _():
    ax=nova(-1.5,2.3,-1.75,1.35,2.9);C(ax,(0,0),1);L(ax,(0,-1.4),(0,1.3),c=G,ls='--',lw=1);t=np.radians(50);p=np.array([np.sin(t),-np.cos(t)]);L(ax,(0,0),p,c=K,lw=1.1);D(ax,(0,0));m=ang(ax,(0,0),(0,-1),p,.3);T(ax,m*.3,r'$\theta$',(5,-11));S(ax,p,-p*.62,VD,'$N$',(9,4));S(ax,p,(0,-.62),A,'$mg$',(-14,-3));S(ax,p,(.8,0),V,r'$m\Omega^2R\,\mathrm{sen}\,\theta$',(-2,11),fs=11);D(ax,p,ms=7)
@fig('T2027_20')
def _():
    ax=nova(-9,50,-7,45,3.0);solo(ax,-5,45);pg(ax,[(30,0),(42,0),(42,40),(30,40)],'#eef0f2');h=22;L(ax,(-3,h),(30,h),c=G,ls='--',lw=1);L(ax,(0,0),(30,40),c=V,lw=1.8);D(ax,(0,0),(30,40),c=V);cota(ax,(47,0),(47,40),'$H$',(-9,0));T(ax,(9.2,h),'$T_2$',(-12,13),A);T(ax,(3,9),'$T_1$',(-12,13),A);cota(ax,(24,0),(24,h),'$h$',(8,-14));T(ax,(15,0),'$30$ m',(-6,-10),fs=11);T(ax,(17.5,29),'$50$ m',(-19,8),V,11)
@fig('T2027_21')
def _():
    ax=nova(-1.1,2.1,-.62,.75,4.4);ax.axvspan(0,1,color='#e9eef5',zorder=0);L(ax,(0,-.6),(0,.6));L(ax,(1,-.6),(1,.6));L(ax,(-1,0),(2,0),c=G,lw=1);k=.4
    for g,c in((1,A),(-1,V)):L(ax,(-.75,0),(0,g*.75*k),(.75,0),(1,-g*.25*k),(1.25,0),(1.8,g*.55*k),c=c,lw=1.6)
    D(ax,(-.75,0),(.75,0),(1.25,0));T(ax,(-.75,0),'$S$',(-3,11));T(ax,(.5,.6),'$n=-1$',(0,8),G,11);cota(ax,(0,-.45),(.75,-.45),r'$\frac{3d}{4}$',(0,13));cota(ax,(1,-.45),(1.25,-.45),r'$\frac{d}{4}$',(4,13))
@fig('T2027_23')
def _():
    ax=nova(-1.5,1.9,-1.35,.25,3.4);a,b=np.radians(20),np.radians(48);L(ax,(-.35,0),(.35,0),lw=2);L(ax,(0,0),(0,-1.25),c=G,ls='--',lw=1)
    for g in(1,-1):
        p=(g*np.sin(b),-np.cos(b));q=(g*np.sin(a),-np.cos(a));L(ax,(0,0),p);L(ax,(0,0),q,c=A,ls='--');D(ax,p,ms=8);D(ax,q,c=A,ms=8)
    m=ang(ax,(0,0),(0,-1),(np.sin(a),-np.cos(a)),.62,A);T(ax,m*.62,r'$\alpha$',(1,-9),A);m=ang(ax,(0,0),(0,-1),(np.sin(b),-np.cos(b)),.3);T(ax,(np.sin(.61)*.74,-np.cos(.61)*.74),r'$\beta/2$',fs=10)
    S(ax,(1.55,-.35),(0,-.6),V,'$mg+QE$',(-6,-10),fs=11)
@fig('T2026_14')
def _():
    ax=nova(-1.4,7.2,-1.1,5.6,3.4);solo(ax,-.6,6.8);h,H,Dx=1.2,5,5.5;L(ax,(0,h),(Dx,H),c=G,ls='--',lw=1.2);t=np.linspace(0,1,60);ax.plot(Dx*t,h+(H-h)*t-H*t*t,color=V,lw=1.7);L(ax,(Dx,H),(Dx,0),c=A,ls='--',lw=1.3);L(ax,(0,0),(0,h));L(ax,(0,h),(Dx,h),c=G,lw=.8,ls=':');u=np.array([Dx,H-h]);u/=np.hypot(*u);S(ax,(0,h),u*1.7,V,'$v$',(-9,8));D(ax,(0,h));D(ax,(Dx,H),c=A,ms=7);D(ax,(Dx,0),ms=7);m=ang(ax,(0,h),(1,h),(Dx,H),.95);T(ax,np.array([0,h])+m*.95,r'$\theta$',(9,1));cota(ax,(6.5,0),(6.5,H),'$H$',(9,0));T(ax,(0,h/2),'$h$',(-9,0));T(ax,(Dx/2,0),'$D$',(0,-10));T(ax,(2.7,3.1),'$vt$',(-9,9),G)
@fig('T2026_16')
def _():
    ax=nova(-1.45,1.45,-1.25,1.45,2.9);C(ax,(0,0),1,G,1,'--');P=[np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]) for a in(90,210,330)];pg(ax,P,'none',G,1);D(ax,*P,ms=9);D(ax,(0,0),c=A,ms=13);T(ax,(0,0),'$M$',(15,-3),A);p=P[0];S(ax,p,(0,-.62),A);[S(ax,p,(q-p)/s(3)*.45,V) for q in P[1:]];T(ax,p,'$m$',(0,12));T(ax,P[1],'$m$',(-11,-6));T(ax,P[2],'$m$',(11,-6));T(ax,(P[1]+P[2])/2,'$a$',(0,-9));m=ang(ax,p,(0,0),P[2],.62);T(ax,p+m*.62,'$30^\\circ$',(9,-9),fs=10)
@fig('T2026_20')
def _():
    ax=nova(-3.2,4.2,-2.6,2.7,3.8);ax.axhspan(-1.4,0,color='#fbeecb',zorder=0);ax.axhspan(-2.6,-1.4,color='#d6e9f8',zorder=0);L(ax,(-3.2,0),(4.2,0),lw=1.2);L(ax,(-3.2,-1.4),(4.2,-1.4),lw=1.2);r=np.arcsin(s(2)/3);e=1.4*np.tan(r)
    S(ax,(-2,2),(2,-2),A);S(ax,(0,0),(2,2),V);L(ax,(0,0),(e,-1.4),c=A,lw=1.6);L(ax,(e,-1.4),(2*e,0),c=V,lw=1.6);S(ax,(2*e,0),(2,2),V);L(ax,(0,-1.4),(0,1.6),c=G,ls='--',lw=1);T(ax,(0,0),'$45^\\circ$',(-10,24),fs=11);T(ax,(0,0),'$r$',(6,-20));T(ax,(-2.6,.0),'ar',(0,10),fs=11);T(ax,(-2.5,-.7),'óleo',fs=11);T(ax,(-2.5,-2),'água',fs=11);cota(ax,(3.4,-1.4),(3.4,0),'$e$',(8,0));T(ax,(0,0),'com inversão',(-46,-9),V,9);T(ax,(e,-1.4),'sem inversão',(0,-10),V,9)
@fig('T2025_13')
def _():
    ax=nova(-.6,3.0,-.62,2.6,3.0);eixos(ax,-.2,2.9,-.15,2.5,'$t$','$x$');t=np.linspace(0,2.6,100);ax.plot(t,s(1+(t-1)**2),color=A,lw=1.8,zorder=4);r=s(2)
    for x,y in((1,1),(2,r)):L(ax,(x,0),(x,y),c=G,ls='--',lw=1)
    L(ax,(0,r),(2,r),c=G,ls='--',lw=1);L(ax,(0,1),(1,1),c=G,ls='--',lw=1);D(ax,(0,r),(1,1),(2,r),c=V);T(ax,(0,r),r'$\sqrt{2}D$',(-21,2),fs=12);T(ax,(0,1),'$D$',(-10,0),fs=12);T(ax,(1,0),r'$\frac{D}{V}$',(0,-15));T(ax,(2,0),r'$\frac{2D}{V}$',(0,-15))
@fig('T2025_17')
def _():
    ax=nova(-.9,8.6,-4.9,1.2,4.4)
    for x0,al,y,ob in((0,18,.25,0),(4.6,43,.6464,1)):
        u=np.array([np.cos(np.radians(al)),-np.sin(np.radians(al))]);l=3.4;o=np.array([x0,0]);e=o+u*l;w=(o+u*l*(1-y))[1];ax.add_patch(Polygon([(x0-.4,-3.6),(x0+3.6,-3.6),(x0+3.6,w),(x0-.4,w)],fc='#d6e9f8',ec='none',zorder=0));L(ax,(x0-.4,w),(x0+3.6,w),c=A,lw=1);L(ax,o,e,lw=3.4);D(ax,o,ms=6);S(ax,o+u*l/2,(0,-1.05),VD,'$P$',(-9,3));c=o+u*l*(1-y/2);S(ax,c,(0,1.05),V,'$E$',(9,-2));T(ax,(x0+1.6,-4.2),'(b)' if ob else '(a)',fs=12)
        if ob:D(ax,e,ms=9);S(ax,e,(0,-.85),VD,r'$\frac{P}{2}$',(11,5))
@fig('T2025_24')
def _():
    ax=nova(0,8.4,-.7,3.6,4.2)
    for x0,sob in((.3,0),(4.7,1)):
        for y,n in((.4,'0'),(1.0,'1')):L(ax,(x0,y),(x0+3.1,y));T(ax,(x0,y),f'$n={n}$',(16,-8),G,10)
        a,b=(1.0,.4) if not sob else (.4,1.0);L(ax,(x0+.9,3.0),(x0+3.0,3.0),c=G,ls='--',lw=1);S(ax,(x0+1.45,a),(0,3.0-a),A);S(ax,(x0+2.4,3.0),(0,b-3.0),V);T(ax,(x0+1.45,2.2),'$E_i$',(-10,0),A);T(ax,(x0+2.4,2.2),'$E_f$',(11,0),V);T(ax,(x0+1.75,-.35),'próximo de 0 K' if sob else 'temperatura ambiente',fs=11)
@fig('T2025_20')
def _():
    ax=nova(-3.2,2.0,-2.7,1.5,3.4);C(ax,(0,0),1,G,1.4,fc='#eaf4fb');b=.86;i=np.arcsin(b);P0=np.array([-np.cos(i),b])
    for n,c,k in((1.29,V,0),(1.40,A,0)):
        r=np.arcsin(b/n);a0=np.pi-i;a1=a0-(np.pi-2*r);a2=a1-(np.pi-2*r);p1=np.array([np.cos(a1),np.sin(a1)]);p2=np.array([np.cos(a2),np.sin(a2)]);d=np.pi+2*i-4*r;v=np.array([np.cos(-d),np.sin(-d)]);L(ax,P0,p1,p2,c=c,lw=1.5);S(ax,p2,v*1.7,c,lw=1.5)
    S(ax,(-3.0,b),(3.0+P0[0],0),K);T(ax,(-2.4,b),'luz do Sol',(0,10),fs=11);T(ax,P0,'refração',(6,14),G,10);T(ax,(1,0),'reflexão',(26,16),G,10);T(ax,(.1,-1),'refração',(42,-8),G,10)
@fig('T2024_02')
def _():
    ax=nova(-.7,3.5,-.42,2.65,3.6);solo(ax,0,3.3);L(ax,(0,0),(0,2.5),lw=1.8);h=.8;y=1.0;L(ax,(2,0),(2,h),lw=4);L(ax,(3,2.4),(3,0),c=G,ls='--',lw=1);L(ax,(3,y),(0,3*h-2*y),c=V);D(ax,(3,y),c=V,ms=7);T(ax,(3,y),'$y$',(11,2),V);T(ax,(0,3*h-2*y),'$s$',(-9,1),V);T(ax,(2,h),'$h$',(-8,-14));cota(ax,(0,-.18),(2,-.18),'$2a$',(0,-8));cota(ax,(2,-.18),(3,-.18),'$a$',(0,-8));S(ax,(3,2.3),(0,-.55),A,'$v$',(9,5));S(ax,(0,3*h-2*y),(0,1.1),A,'$2v$',(12,-5))
@fig('T2024_03')
def _():
    ax=nova(-1.5,1.9,-1.25,1.25,2.8);C(ax,(0,0),1,K,1.6,fc='#d9dde2');C(ax,(0,.5),.5,K,1.4,fc='#fff');D(ax,(0,0));D(ax,(0,-.12),c=V,ms=6);T(ax,(0,0),'$O$',(-13,-10));L(ax,(0,-.12),(1.15,-.45),c=V,lw=.9);T(ax,(1.15,-.45),'CM',(14,-2),V,12);T(ax,(0,.5),r'$\frac{R}{2}$',(0,0));cota(ax,(-1.3,-1),(-1.3,0),'$R$',(-8,0));T(ax,(0,-.62),r'$d=\frac{R}{14}$',(0,-4),V,12)
@fig('T2024_05')
def _():
    ax=nova(-1.95,1.95,-1.75,1.6,3.2);C(ax,(0,0),1,A,1.2);C(ax,(0,0),1.45,V,1.2);D(ax,(0,0),c='#e0a100',ms=13);D(ax,(1,0),c=A,ms=7);D(ax,(1.45,0),(-1.45,0),c=V,ms=7);T(ax,(0,0),'Sol',(0,14),fs=11);T(ax,(1,0),'Terra',(-18,10),A,11);T(ax,(1.45,0),'$M_1$',(14,0),V,11);T(ax,(-1.45,0),'$M_2$',(-15,0),V,11);cota(ax,(1,-.28),(1.45,-.28),'$d_{min}$',(-2,-9),fs=9);cota(ax,(-1.45,-1.62),(1,-1.62),'$d_{max}$',(60,9),fs=11);L(ax,(-1.45,0),(-1.45,-1.7),c=G,lw=.7,ls=':');L(ax,(1,0),(1,-1.7),c=G,lw=.7,ls=':')
@fig('T2024_07')
def _():
    ax=nova(-1.3,7.0,-1.5,1.6,4.6,False,1.9);L(ax,(-1.2,0),(6.9,0),c=G,lw=1)
    for x,h,n in((0,1.05,'objetiva'),(5.4,1.25,'ocular')):
        for g in(1,-1):S(ax,(x,0),(0,g*h),K,lw=1.4)
        T(ax,(x,h),n,(0,9),fs=11)
    S(ax,(-.8,0),(0,.3),A);S(ax,(3.7,0),(0,-.85),V);T(ax,(-.8,0),'objeto',(-1,-9),A,10);T(ax,(3.7,-.85),'1ª imagem',(0,-9),V,10);cota(ax,(0,.55),(3.7,.55),'130 mm',(0,9),fs=10);cota(ax,(3.7,.55),(5.4,.55),'60 mm',(0,9),fs=10)
@fig('T2024_08')
def _():
    ax=nova(-1.1,5.0,-1.6,2.0,3.8);a=.7;L(ax,(0,-1.5),(0,-a-.12));L(ax,(0,-a+.12),(0,a-.12));L(ax,(0,a+.12),(0,1.8));L(ax,(4.5,-1.5),(4.5,1.8),lw=1.8);L(ax,(0,0),(4.5,0),c=G,ls='--',lw=1);ax.add_patch(matplotlib.patches.Wedge((0,a),.36,-90,90,fc='#cfe2f5',ec=A,lw=1.3,zorder=2));p=(4.5,1.35);L(ax,(0,a),p,c=V);L(ax,(0,-a),p,c=V);D(ax,p,c=V);T(ax,p,'$x$',(9,0),V);cota(ax,(-.5,-a),(-.5,a),'$a$',(-8,0));T(ax,(2.2,0),'$L$',(0,-9),G);T(ax,(.2,a),'lente $(n)$',(18,20),A,11)
@fig('T2024_09')
def _():
    ax=nova(-1.3,1.3,-1.3,1.3,2.8);C(ax,(0,0),1.16,K,1.3,fc='#d9dde2');C(ax,(0,0),1,K,1.3,fc='#fff');q=np.array([0,.5]);m=np.array([0,2.])
    for g in (0,35,-35,72,-72,140,-140,180):
        a=np.radians(90+g);p=q+.07*np.array([np.cos(a),np.sin(a)]);H=[p]
        while p@p<1 and len(H)<4000:
            e=(p-q)/np.hypot(*(p-q))**3-2*(p-m)/np.hypot(*(p-m))**3;p=p+e/np.hypot(*e)*.004;H.append(p)
        H=np.array(H);L(ax,*H,c=A,lw=1);k=int(len(H)*(.8 if g==0 else .6));ax.annotate('',H[k+3],H[k],arrowprops=dict(arrowstyle='-|>',color=A,lw=1,shrinkA=0,shrinkB=0,mutation_scale=10),zorder=5);u=H[-1];T(ax,u*1.08,'$-$',(0,0),V,11)
    D(ax,q,c=V,ms=8);T(ax,q,'$Q$',(-14,-9),V);D(ax,(0,.75),(0,.25),ms=5);T(ax,(0,.75),'1',(6,1),fs=10);T(ax,(0,.25),'2',(8,-1),fs=10)
@fig('T2023_02')
def _():
    ax=nova(-.35,3.6,-1.25,1.35,3.6);o=np.array([2.2,0]);R=1;l=2.2;L(ax,(0,-.9),(0,1.1),lw=2);C(ax,o,1,K,1.4,fc='#eef0f2');f=np.arccos(R/2/l);p=o+np.array([-np.cos(f),np.sin(f)]);L(ax,(0,0),p,c=V,lw=1.8);L(ax,(0,0),o,c=G,ls='--',lw=1);L(ax,o,p);D(ax,(0,0),o,p,(1.2,0),(3.2,0));m=ang(ax,o,(1.2,0),p,.25);T(ax,o+m*.25,r'$\varphi$',(-6,5));T(ax,(1.2,0),'$A$',(-8,-9));T(ax,(3.2,0),'$B$',(9,0));T(ax,o,'$O$',(8,-8));T(ax,p/2,'$L$',(-4,10),V);T(ax,(o+p)/2,'$R$',(10,2));cota(ax,(0,-1.1),(2.2,-1.1),'$L$',(-28,9));L(ax,o,(2.2,-1.12),c=G,lw=.8,ls=':')
@fig('T2023_04')
def _():
    ax=nova(-3.4,2.2,-.55,4.9,3.0);solo(ax,-3,0);L(ax,(-3,0),(0,0),lw=1.6);t=np.radians(np.linspace(-90,90,60));ax.plot(np.cos(t),1+np.sin(t),color=K,lw=1.6);L(ax,(0,2),(-2,2));t=np.radians(np.linspace(270,180,30));ax.plot(-2+.35*np.cos(t),2.35+.35*np.sin(t),color=K,lw=1.6);x=-2.35;L(ax,(x,2.35),(x,3.1));ax.add_patch(Polygon([(x-.5,3.1),(x+.5,3.1),(x+.5,4.6),(x-.5,4.6)],fc='#d6e9f8',ec=G,zorder=0));D(ax,(0,0),(x,3.1),(x,4.3),c=V,ms=6);S(ax,(0,0),(0,1.0),VD,'$F$',(-9,-2));S(ax,(0,0),(0,-.45),A,'$mg$',(14,3));S(ax,(-1.3,0),(.85,0),V,'$v_0$',(-12,12));cota(ax,(1.55,0),(1.55,2),'$2R$',(11,0));cota(ax,(-1.3,2),(-1.3,3.1),'$h$',(8,2));cota(ax,(-.6,2),(-.6,4.3),'$H$',(9,3));L(ax,(x,3.1),(-1.2,3.1),c=G,lw=.8,ls=':');L(ax,(x,4.3),(-.5,4.3),c=G,lw=.8,ls=':')
@fig('T2022_02')
def _():
    ax=nova(-.6,5.2,-1.6,1.9,3.2)
    for x,t,a,b in((1,'antes',-1.0,.5),(3.7,'depois',.95,-.28)):
        D(ax,(x,.45),c=A,ms=12);D(ax,(x,-.25),c=V,ms=15);S(ax,(x+.5,.45),(0,a if a>0 else a*.8),A);S(ax,(x-.5,-.25),(0,b),V);T(ax,(x,-1.35),t,fs=12)
    T(ax,(1.5,-.1),'$2v$',(13,3),A);T(ax,(.5,0),'$v$',(-9,0),V);T(ax,(4.2,.9),'$v_A$',(13,0),A);T(ax,(3.2,-.4),'$v_B$',(-14,0),V);T(ax,(1,.45),'$m$',(-16,6),A,12);T(ax,(1,-.25),'$3m$',(20,-9),V,12);T(ax,(3.7,.45),'$m$',(-16,6),A,12);T(ax,(3.7,-.25),'$3m$',(20,-9),V,12)
@fig('T2022_10')
def _():
    ax=nova(-1.2,10.4,-1.5,1.7,4.8);L(ax,(-.9,0),(9.2,0),c=G,lw=1);t=np.linspace(-1.2,1.2,40);ax.plot(-.25*t**2/1.44+0,t,color=K,lw=2)
    for g in(1,-1):S(ax,(8,0),(0,g*1.2),K,lw=1.4)
    L(ax,(3,0),(6,0),c=V,lw=5,z=4)
    for x in(2,3,6,8,0):L(ax,(x,-.1),(x,.1),lw=1);T(ax,(x,0),f'${x}$',(0 if x not in(8,0) else 7,-11),fs=11)
    T(ax,(0,1.2),'espelho',(6,9),fs=11);T(ax,(8,1.2),'lente',(0,9),fs=11);T(ax,(4.5,0),'posições possíveis',(0,12),V,11);T(ax,(9.2,0),'$x$ (cm)',(6,-11),G,10)
@fig('T2022_13')
def _():
    ax=nova(-.5,4.9,-1.75,1.75,3.3)
    def cap(p,q,n=None,d=(0,0),c=K):
        p,q=np.array(p,float),np.array(q,float);u=(q-p)/np.hypot(*(q-p));w=np.array([-u[1],u[0]]);m=(p+q)/2;L(ax,p,m-u*.05,c=c,lw=1.2);L(ax,m+u*.05,q,c=c,lw=1.2)
        for g in(-1,1):L(ax,m+g*u*.05-w*.15,m+g*u*.05+w*.15,c=c,lw=1.8)
        if n:T(ax,m,n,d,c,12)
    a,b=(0,0),(4.4,0);cap(a,b,'$C$',(0,12),V)
    for y in(1.5,.8,-.8,-1.5):cap(a,(2.2,y));cap((2.2,y),b);D(ax,(2.2,y),c=A)
    D(ax,a,b,ms=6);T(ax,a,'$A$',(-9,2));T(ax,b,'$B$',(9,2))
@fig('T2021_03')
def _():
    ax=nova(-.35,6.6,-.95,3.6,3.8);L(ax,(0,0),(0,3.4),lw=2);solo(ax,0,6.4);R=.75;r=.16;h=2.4;C(ax,(R,h),R,K,1.4,fc=FA);x=2*R+r;C(ax,(x,h),r,V,1.4,fc=FV);S(ax,(R,h),(.55,0),A,'$v$',(-7,9));S(ax,(x+r,h),(1.35,0),V,'$3v$',(-8,10));t=np.linspace(0,1,50);X=5.6;ax.plot(x+(X-x)*t,h-(h-r)*t*t,color=V,lw=1.2,ls='--');C(ax,(X,r),r,V,1.4,fc=FV);cota(ax,(x,-.0+.02),(x,h-r),'$h-r$',(-17,0));cota(ax,(x,-.28),(X,-.28),r'$\Delta S$',(0,-9))
@fig('T2021_04')
def _():
    ax=nova(-1.45,1.45,-1.15,1.45,2.8);C(ax,(0,0),1,G,1,'--');P=[np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]) for a in(90,210,330)];pg(ax,P,'none',G,1);D(ax,*P,ms=9);D(ax,(0,0));p=P[0];[S(ax,p,(q-p)/s(3)*.6,V) for q in P[1:]];S(ax,p,(0,-.82),A,'$F_R$',(12,3),fs=11) ;T(ax,p,'$m$',(0,12));T(ax,P[1],'$m$',(-11,-6));T(ax,P[2],'$m$',(11,-6));T(ax,(P[1]+P[2])/2,'$d$',(0,-9));T(ax,(0,0),'CM',(-13,-6),fs=11);S(ax,p,(-.62,0),VD,'$v$',(-2,9))
@fig('T2020_02')
def _():
    ax=nova(-.7,3.7,-.45,3.55,3.2);eixos(ax,-.2,3.6,-.2,3.45);y0,k,d=0,.62,3.0;p=np.array([d,0.]);a=np.array([0,0.]);H=[p.copy()]
    for _ in range(20000):
        u=a-p;n=np.hypot(*u)
        if n<.01:break
        p=p+u/n*.0004;a=a+np.array([0,k*.0004]);H.append(p.copy())
    H=np.array(H);ax.plot(H[:,0],H[:,1],color=A,lw=1.8,zorder=4);y1=d*k/s(1-k*k);S(ax,(d,0),(-d,y1),V);S(ax,(0,0),(0,.75),VD,'$v_a$',(-11,-5));D(ax,(d,0));D(ax,(0,y1),c=V);T(ax,(1.5,y1/2),'1',(9,9),V);T(ax,H[len(H)//3],'2',(-3,-9),A);T(ax,(d,0),'$d$',(0,-10))
@fig('T2020_03')
def _():
    ax=nova(-.4,6.2,-.4,4.9,3.2)
    def mola(x,y0,y1):
        n=9;Y=np.linspace(y0,y1,2*n+3);X=np.r_[x,x,[x+(.16 if i%2 else -.16) for i in range(2*n-1)],x,x];ax.plot(X,Y,color=K,lw=1.2)
    for x,b,t in((.9,3.0,'natural'),(2.7,2.2,'equilíbrio'),(4.5,.9,'ponto mais baixo')):
        L(ax,(x-.4,4.5),(x+.4,4.5),lw=2);mola(x,4.5,b);T(ax,(x,4.5),t,(0,9),fs=9)
        if b<3:pg(ax,[(x-.28,b-.45),(x+.28,b-.45),(x+.28,b),(x-.28,b)],FA)
    L(ax,(.5,3.0),(5.6,3.0),c=G,ls=':',lw=1);L(ax,(2.3,2.2),(5.6,2.2),c=G,ls=':',lw=1);cota(ax,(5.4,2.2),(5.4,3.0),'$x_0$',(10,0));cota(ax,(5.4,.9),(5.4,2.2),'$a$',(9,0));L(ax,(4.8,.9),(5.6,.9),c=G,ls=':',lw=1);S(ax,(2.7,1.75),(0,-.75),V,'$v$',(9,5))
@fig('T2020_10')
def _():
    t=np.radians(28);ax=nova(-1.9,2.3,-1.7,1.9,3.0);u=np.array([np.cos(t),-np.sin(t)]);n=np.array([np.sin(t),np.cos(t)]);c=np.array([0,.25]);A0=c-n;L(ax,A0-u*1.9,A0+u*2.2,lw=1.8);C(ax,c,1,K,1.5,fc='#eef0f2');L(ax,c-u,c+u,c=A,lw=2.4);S(ax,c,n*1.0,A,'$\\vec{m}$',(12,2));S(ax,c,(0,1.35),V,'$\\vec{B}$',(-11,-2));S(ax,c,(0,-1.45),VD,'$mg$',(-15,5));D(ax,c);D(ax,A0,c=V);T(ax,A0,'$A$',(-9,-8),V);L(ax,A0,(0,A0[1]),c=G,lw=1,ls='--');m=ang(ax,c,c+n,c+[0,1],.5);T(ax,c+m*.5,r'$\theta$',(3,10));q=A0+u*2.05;L(ax,q,q-[1.25,0],c=G,lw=1,ls='--');T(ax,q-[.62,0],r'$\theta$',(-4,7))
@fig('T2020_13')
def _():
    ax=nova(-1.25,3.4,-1.75,.3,4.4);P=np.array([0,0]);pr=lambda x,y,z:np.array([x+.3*y,z+.32*y]);R=.85;z=-1.15;v=[pr(R*np.cos(a),R*np.sin(a),z) for a in np.radians((0,120,240))];o=pr(0,0,z);pg(ax,v,FA,G,1);L(ax,P,o,c=G,ls='--',lw=1);[L(ax,P,q) for q in v];D(ax,*v,ms=8);D(ax,P);L(ax,o,v[0],c=V,lw=1.3);T(ax,P,'$P$',(0,10));T(ax,(o+v[0])/2,'$r$',(0,-8),V);m=ang(ax,P,o,v[0],.42);T(ax,m*.42,r'$\theta$',(4,-10));T(ax,v[0]/2,'$l$',(8,3))
    c=np.array([2.55,-.95]);w=[c+.62*np.array([np.cos(a),np.sin(a)]) for a in np.radians((0,120,240))];pg(ax,w,FA,G,1);D(ax,*w,ms=7)
    for q in w[1:]:S(ax,w[0],(w[0]-q)/1.074*.42,V,lw=1.5)
    L(ax,c,w[1],c=V,lw=1.1);T(ax,(c+w[1])/2,'$r$',(7,4),V);T(ax,(w[1]+w[2])/2,'$d$',(-8,0));T(ax,c+[0,.62],'vista de cima',(0,18),fs=10)
@fig('T2020_14')
def _():
    ax=nova(-.75,1.75,-1.35,1.45,3.2);y=1/s(3);l=1-y;ax.axvspan(l,1.75,color='#dfeaf5',zorder=0);L(ax,(l,-1.3),(l,1.3));L(ax,(-.7,0),(1.7,0),c=G,lw=1);
    for g in(1,-1):S(ax,(0,0),(0,g*1.25),K,lw=1.4);L(ax,(-.7,g),(0,g),(l,g*y),(l+1,0),c=V,lw=1.7);L(ax,(l,g*y),(1,0),c=G,ls='--',lw=1)
    D(ax,(l+1,0));T(ax,(l+1,0),'$P$',(0,-11));T(ax,(l,y),'$y$',(-9,-20));L(ax,(l,y),(l+.55,y),c=G,ls=':',lw=1);T(ax,(l,y),'$30^\circ$',(38,-8),fs=9);cota(ax,(0,-1.12),(l,-1.12),'$L$',(0,9));cota(ax,(l,-1.12),(l+1,-1.12),'1 mm',(0,9),fs=11);L(ax,(0,1),(l,1),c=G,ls=':',lw=1);T(ax,(0,1),'$45^\\circ$',(27,-9),fs=9);T(ax,(0,1.25),'lente',(0,8),fs=11)
@fig('T2020_15')
def _():
    ax=nova(-1.6,8.4,-1.9,1.2,5.0)
    for k,(x,w) in enumerate(((1,200),(3.5,150),(6,90))):C(ax,(x,0),.55,A,1.5,fc=FA);T(ax,(x,0),f'$M_{k+1}$');S(ax,(x,-.55),(0,-.75),V,f'{w} kJ',(0,-8),fs=11)
    for a,b,t in((-1.3,.45,'800 kJ'),(1.55,2.95,'600 kJ'),(4.05,5.45,'450 kJ'),(6.55,8.2,'360 kJ')):S(ax,(a,0),(b-a,0),K);T(ax,((a+b)/2,0),t,(0,10),fs=11)
    T(ax,(-.5,0),'300 K',(0,-10),G,10);T(ax,(7.4,0),'6 K',(0,-10),G,10)
if __name__=='__main__':
    for n in(sys.argv[1:] or FIG):
        FIG[n]();plt.savefig(OUT+n+'.png',dpi=200,facecolor='w');plt.close('all')
    print(len(FIG),*FIG)
