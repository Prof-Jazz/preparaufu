import numpy as np, matplotlib, sys
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Circle,Ellipse,Arc
plt.rcParams.update({'mathtext.fontset':'cm','font.family':'serif','font.serif':['Latin Modern Roman','DejaVu Serif'],'font.size':12})
K='#222';A='#1f5fa8';V='#c0392b';G='#8a8f96';FA='#dbe8f6';FV='#f9e0dc';OUT='/home/claude/ita/figr/'
FIG={};s=np.sqrt
def fig(n):
    def d(f): FIG[n]=f; return f
    return d
def nova(x0,x1,y0,y1,w=3.4,eq=True,h=None):
    if eq:h=w*(y1-y0)/(x1-x0)
    f=plt.figure(figsize=(w,h));ax=f.add_axes([0,0,1,1]);ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.axis('off')
    return ax
def L(ax,*P,c=K,lw=1.4,ls='-',z=3):
    P=np.array(P,float);ax.plot(P[:,0],P[:,1],color=c,lw=lw,ls=ls,zorder=z,solid_capstyle='round',solid_joinstyle='round')
def pg(ax,P,fc='none',ec=K,lw=1.4,a=1,z=2): ax.add_patch(Polygon(P,closed=True,fc=fc,ec=ec,lw=lw,alpha=a,zorder=z,joinstyle='round'))
def T(ax,p,t,d=(0,0),c=K,fs=13,ha='center',va='center'): ax.annotate(t,p,xytext=d,textcoords='offset points',ha=ha,va=va,color=c,fontsize=fs,zorder=9)
def D(ax,*P,c=K,ms=4.5):
    for p in P:ax.plot(*p,'o',color=c,ms=ms,zorder=6)
def C(ax,p,r,c=K,lw=1.4,ls='-',fc='none'): ax.add_patch(Circle(p,r,fc=fc,ec=c,lw=lw,ls=ls,zorder=2))
def eixos(ax,x0,x1,y0,y1,lx='$x$',ly='$y$',dx=(-2,-11),dy=(-10,-4)):
    for a,b in(((x0,0),(x1,0)),((0,y0),(0,y1))):ax.annotate('',b,a,arrowprops=dict(arrowstyle='-|>',color=G,lw=1,shrinkA=0,shrinkB=0,mutation_scale=10),zorder=1)
    T(ax,(x1,0),lx,dx,G,12);T(ax,(0,y1),ly,dy,G,12)
def reto(ax,p,u,v,t,c=K):
    p,u,v=map(lambda q:np.array(q,float),(p,u,v));u=u/np.hypot(*u)*t;v=v/np.hypot(*v)*t;L(ax,p+u,p+u+v,p+v,c=c,lw=1)
def ang(ax,p,q1,q2,r,c=K,lw=1.2):
    a=np.degrees(np.arctan2(q1[1]-p[1],q1[0]-p[0]));b=np.degrees(np.arctan2(q2[1]-p[1],q2[0]-p[0]))
    if (b-a)%360>180:a,b=b,a
    ax.add_patch(Arc(p,2*r,2*r,theta1=a,theta2=b,color=c,lw=lw,zorder=3))
    m=np.radians(a+((b-a)%360)/2);return np.array([np.cos(m),np.sin(m)])

@fig('T2027_01')
def _():
    c=1;a1=s(8/5);b1=s(a1**2-1);ax=nova(-3,3,-2.75,2.75,3.0)
    ax.add_patch(Ellipse((0,0),4*a1,6*b1,fc='none',ec=A,lw=1.6));ax.add_patch(Ellipse((0,0),2*a1,2*b1,fc=FV,ec=V,lw=1.6))
    L(ax,(-2*a1,0),(2*a1,0),c=G,lw=.9,ls='--');D(ax,(-1,0),(1,0));T(ax,(-1,0),'$F$',(5,-11));T(ax,(1,0),"$F'$",(-3,-11));T(ax,(0,b1),'$E_1$',(0,-13),V);T(ax,(0,3*b1),'$E_2$',(0,-14),A)
@fig('T2027_02')
def _():
    ax=nova(-1.3,12,-1.7,11.3,2.9);a,b,c,d=(0,0),(10,0),(10,10),(0,10);t=5*(2-s(2));e=(10-t,0);f=(10,t);r=t-t/s(2);pg(ax,[a,b,c,d]);pg(ax,[e,b,f],FA,A)
    L(ax,a,c);q=np.array([6.2,6.2]);w=np.array([1,-1])*5/s(2);L(ax,q,q+w,c=V,lw=1.1,ls='--');u=np.array([1,1])/s(2);L(ax,np.array(e)-u*1.2,np.array(f)+u*1.6,c=A);reto(ax,q,(1,-1),(-1,-1),.55,V);
    T(ax,q+w/2,'$5$',(8,6),V);C(ax,(10-r,r),r,V)
    for p,n,o in((a,'$A$',(-8,-8)),(b,'$B$',(9,-8)),(c,'$C$',(9,7)),(d,'$D$',(-8,7)),(e,'$E$',(4,-10)),(f,'$F$',(11,-3))):T(ax,p,n,o)
    T(ax,np.array(f)+u*1.6,'$r$',(5,6),A);T(ax,(0,5),'$10$',(-10,0))
@fig('T2027_03')
def _():
    ax=nova(-.9,7.2,-2.9,4.9,3.2);eixos(ax,-.7,7,-2.7,4.8);a,b,o=(0,0),(2,4),(4,0);n=np.array([2,-1])/s(5);h=np.array(o)-n*8/s(5);c=np.array(o)+2*n
    L(ax,(-.45,-.9),(2.35,4.7),c=G,lw=1);pg(ax,[a,b,c],FA);C(ax,o,2,A);L(ax,h,c,c=V,ls='--');reto(ax,h,(1,2),n,.28,V);D(ax,a,b,c,o)
    T(ax,a,'$A$',(-9,7));T(ax,b,'$B$',(11,3));T(ax,c,'$C$',(10,-6));T(ax,o,'$(4,\\,0)$',(3,13),fs=11)
@fig('T2027_11')
def _():
    pr=lambda p:np.array([p[0]*1.0+p[1]*.55,p[2]*1.35+p[1]*.42-p[0]*.12]);A_,B_,C_,D_=[pr(p) for p in((-1,0,0),(1,0,0),(0,-1,1),(0,1,1))];M=pr((0,0,0))
    A_,B_,M=[pr(p) for p in((-1,0,1),(1,0,1),(0,0,1))];C_,D_=pr((0,-1,0)),pr((0,1,0));ax=nova(-1.45,1.5,-.95,1.85,2.8)
    pg(ax,[C_,D_,M],FA,'none');L(ax,A_,B_,c=V,lw=1.8);L(ax,C_,D_,c=V,ls='--');
    for p,q in((A_,C_),(B_,C_),(B_,D_)):L(ax,p,q)
    L(ax,A_,D_,ls='--');L(ax,C_,M,c=A);L(ax,D_,M,c=A,ls='--');D(ax,A_,B_,C_,D_,M)
    T(ax,A_,'$A$',(-9,4));T(ax,B_,'$B$',(9,3));T(ax,C_,'$C$',(-4,-11));T(ax,D_,'$D$',(11,-5));T(ax,M,'$M$',(2,11))
@fig('T2026_04')
def _():
    ax=nova(-3.4,3.4,-2.6,2.9,3.4);eixos(ax,-2.5,2.8,-2.4,2.8,'Re','Im',(-6,-10),(-12,-4));P=[(0,2),(-s(3),-1),(s(3),-1)];pg(ax,P,FA,A);C(ax,(0,0),2,G,1,'--');D(ax,*P,c=A)
    T(ax,P[0],'$2i$',(12,9));T(ax,P[1],'$-\\sqrt{3}-i$',(-28,-3),fs=11);T(ax,P[2],'$\\sqrt{3}-i$',(24,-3),fs=11)
@fig('T2026_05')
def _():
    ax=nova(-1.3,1.3,-1.3,1.3,2.8);an=np.radians(90+60*np.arange(6));P=np.c_[np.cos(an),np.sin(an)];q=np.radians(60*np.arange(6));H=np.c_[np.cos(q),np.sin(q)]/s(3)
    for k in range(6):
        i=[(k+1)%6,(k+2)%6];pg(ax,[P[k],H[i[0]],H[i[1]]],FA,A)
    pg(ax,H,'#fff',A)
    for h in H:L(ax,(0,0),h,c=A,lw=1)
    C(ax,(0,0),1);L(ax,(0,0),P[0],c=V,lw=1.8);D(ax,(0,0),c=V)
    T(ax,(0,.44),'$R$',(9,0),V)
    for k,n in enumerate('ABCDEF'):T(ax,P[k]*1.15,f'${n}$')
@fig('T2026_09')
def _():
    ax=nova(-8,5.3,-7.5,23,3.2,False,3.5);eixos(ax,-7.8,5,-7,22.5);x=np.linspace(-4.75,3.7,200);ax.plot(x,x*x+x+6,color=A,lw=1.6,zorder=4);x=np.array([-7.6,4.3]);ax.plot(x,(-15-3*x)/4,color=K,lw=1.3);x=np.array([-4.55,-.45]);ax.plot(x,-7*x-10,color=V,lw=1.3)
    a,b,v=(-4,18),(-1,-3),(-.5,5.75);pg(ax,[a,b,v],FA,K,1.2);D(ax,a,b,v);T(ax,a,'$A$',(-11,0));T(ax,b,'$B$',(-9,-9));T(ax,v,'$V$',(12,-8));T(ax,(3.7,23.4),'$P$',(8,-16),A);T(ax,(4.3,-7),'$r$',(6,8));T(ax,(-4.55,21.85),'$t$',(-11,-2),V)
@fig('T2026_12')
def _():
    m=2;q=((s(5)+1)/2)**2;ax=nova(-1.1,5.6,-.9,8.4,2.6);eixos(ax,-.5,5.4,-.6,8.2);L(ax,(0,0),(3.95,7.9),c=G,lw=1,ls='--');T(ax,(3.95,7.9),'$y=mx$',(23,-3),G,11)
    for r,n in((1,'k'),(q,'k+1')):
        C(ax,(r,m*r),r,A);D(ax,(r,m*r))
    c1=np.array([1,2]);c2=np.array([q,2*q]);u=np.array([1,2])/s(5);t=c1+u;D(ax,t,c=V);L(ax,c1,c2,c=V,lw=1.6);T(ax,(c1+t)/2,'$r_k$',(11,-5),V);T(ax,(c2+t)/2,'$r_{k+1}$',(17,-6),V)
@fig('T2025_02')
def _():
    ax=nova(-1.7,1.8,-1.4,2.0,2.7);a,c,b,p,q=(-1.45,-.55),(.25,-1.15),(1.55,-.2),(0,1.75),(-.38,.02)
    pg(ax,[a,q,c],'#c9dcf0','none');pg(ax,[a,p,q],FA,'none');pg(ax,[q,p,c],'#b5cde6','none');pg(ax,[p,c,b],FA,'none');L(ax,a,p,b,c,a);L(ax,p,c);L(ax,a,b,c=G,ls='--',lw=1)
    for x in(a,p,c):L(ax,q,x,c=V)
    D(ax,a,b,c,p);D(ax,q,c=V)
@fig('T2025_08')
def _():
    pi=np.pi;ax=nova(-3.9,7.2,-1.25,1.05,5.2);ax.annotate('',(7.0,0),(-3.6,0),arrowprops=dict(arrowstyle='-|>',color=G,lw=1,shrinkA=0,shrinkB=0))
    for a,b,c,ab in((-pi,-2*pi/3,A,0),(pi/6,pi/2,A,0),(pi/2,2*pi/3,A,0),(5*pi/6,4*pi/3,V,0)):L(ax,(a,0),(b,0),c=c,lw=5,z=4)
    ax.plot(pi/2,0,'o',mfc='w',mec=A,ms=7,zorder=7)
    for x,t in((-pi,r'$-\pi$'),(-2*pi/3,r'$-\frac{2\pi}{3}$'),(pi/6,r'$\frac{\pi}{6}$'),(pi/2,r'$\frac{\pi}{2}$'),(2*pi/3,r'$\frac{2\pi}{3}$'),(5*pi/6,r'$\frac{5\pi}{6}$'),(4*pi/3,r'$\frac{4\pi}{3}$'),(2*pi,r'$2\pi$')):
        L(ax,(x,-.12),(x,.12),c=K,lw=1);T(ax,(x,0),t,(0,-19),fs=13)
    T(ax,(13*pi/12,0),'maior intervalo',(0,15),V,11)
@fig('T2025_11')
def _():
    ax=nova(-3.1,3.1,-1.9,1.9,5.2);eixos(ax,-3,3,-1.8,1.8);ax.add_patch(Ellipse((0,0),4,2,fc='none',ec=A,lw=1.6));a=1.5;b=s(3-a*a);t=np.linspace(-1.22,1.22,100)
    for g in(1,-1):ax.plot(g*a*np.cosh(t),b*np.sinh(t),color=V,lw=1.5)
    p=(s(3),.5);f,g=(-s(3),0),(s(3),0);L(ax,f,p,c=K,lw=1.1);L(ax,g,p,c=K,lw=1.1);D(ax,f,g,p);T(ax,p,'$P$',(5,12));T(ax,f,'$F_1$',(1,-13));T(ax,g,'$F_2$',(1,-13));T(ax,(0,1),'$E$',(-14,8),A);T(ax,(2.75,1.33),'$H$',(9,-4),V)
@fig('T2024_39')
def _():
    ax=nova(-.9,3.9,-.8,4.6,2.0);a,b,c=(0,0),(3,0),(3,4);pg(ax,[a,b,c],FA);reto(ax,b,(-1,0),(0,1),.28);ang(ax,a,b,c,.62);T(ax,(.62,.3),r'$\theta$',(9,2));T(ax,(1.5,0),'$3$',(0,-10));T(ax,(3,2),'$4$',(9,0));T(ax,(1.5,2),'$5$',(-9,6))
@fig('T2024_44')
def _():
    k=s(2)-1;P=[]
    for i in range(3):
        for a in(-1,1):
            for b in(-1,1):
                for c in(-1,1):
                    q=[a,b];q.insert(i,c*k);P.append(q)
    P=np.array(P);n=np.array([.50,-.80,.42]);n/=np.linalg.norm(n);r=np.cross([0,0,1],n);r/=np.linalg.norm(r);u=np.cross(n,r);X=np.c_[P@r,P@u];F=[]
    for i in range(3):
        for g in(-1,1):e=np.zeros(3);e[i]=g;F.append((e,[j for j in range(24) if abs(P[j][i]-g)<1e-6]))
    for a in(-1,1):
        for b in(-1,1):
            for c in(-1,1):e=np.array([a,b,c]);F.append((e/s(3),[j for j in range(24) if P[j]@e>1.99+k-.01]))
    ax=nova(-1.75,1.75,-1.75,1.75,2.5)
    def ordena(e,J):
        m=P[J].mean(0);a=P[J[0]]-m;a/=np.linalg.norm(a);b=np.cross(e,a);return sorted(J,key=lambda j:np.arctan2((P[j]-m)@b,(P[j]-m)@a))
    for e,J in F:
        J=ordena(e,J)
        if e@n>0:pg(ax,X[J],FV if len(J)==3 else FA,K,1.4,z=4)
        else:pg(ax,X[J],'none',G,.9,z=5);ax.patches[-1].set_linestyle((0,(3,3)))
    for e,J in F:
        if e@n>0:pg(ax,X[ordena(e,J)],'none',K,1.6,z=7)
@fig('T2024_45')
def _():
    a,b,c=np.array([0,5.]),np.array([-1.6,1.6]),np.array([4.2,1.6]);r=2*b-a;q=a+(c-a)*1.5;m=(b+c)/2;S=a+(c-a)*2/3;p=a+(b-a)*.75;ax=nova(-4.4,7.4,-2.7,5.8,3.7)
    pg(ax,[a,p,m,S],FA,'none');L(ax,a,b,c,a);L(ax,b,r,c=G);L(ax,c,q,c=G);L(ax,r,S,c=V);L(ax,q,p,c=A);D(ax,a,b,c,r,q,m,S,p)
    for x,n,o in((a,'$A$',(0,10)),(b,'$B$',(-10,2)),(c,'$C$',(9,7)),(r,'$R$',(-9,-4)),(q,'$Q$',(9,-4)),(m,'$M$',(2,-12)),(S,'$S$',(9,6)),(p,'$P$',(-10,3))):T(ax,x,n,o)
@fig('T2024_47')
def _():
    a,b,c=np.array([0,0]),np.array([s(2),s(3)]),np.array([2.5*s(2),0]);ax=nova(-.7,4.2,-.65,2.75,3.4);eixos(ax,-.55,4.1,-.5,2.7,dx=(-2,9));pg(ax,[a,b,c],FA);u=(a-b)/np.linalg.norm(a-b);v=(c-b)/np.linalg.norm(c-b);w=(u+v)/np.linalg.norm(u+v);n=np.array([-w[1],w[0]]);
    L(ax,b,b+w*(-b[1]/w[1]),c=G,ls='--',lw=1.2);L(ax,b-n*1.6,b+n*1.6,c=V,lw=1.6);reto(ax,b,u,v,.2);D(ax,a,b,c);T(ax,a,'$A$',(-9,-9));T(ax,b,'$B$',(-3,13));T(ax,c,'$C$',(3,-11));T(ax,b+w*1.0,'bissetriz',(27,-2),G,10);T(ax,b-n*1.6 if n[0]<0 else b+n*1.6,'reta pedida',(-26,9),V,10)
@fig('T2024_48')
def _():
    ax=nova(-2.4,6.6,.9,9.3,3.7);ax.add_patch(Ellipse((2,5),2*s(13),6,fc='none',ec=A,lw=1.6));C(ax,(2,6),2,V,1.6,fc=FV);L(ax,(2,2),(2,8),c=G,lw=1,ls='--');D(ax,(2,5));D(ax,(2,6),c=V);D(ax,(2,8));T(ax,(2,5),'$(2,\\,5)$',(22,-5),fs=11);T(ax,(2,6),'$(2,\\,6)$',(22,4),V,11);T(ax,(2,8),'$(2,\\,8)$',(0,12),fs=11);T(ax,(2,3.4),'$b=3$',(18,0),G,11)
@fig('T2023_42')
def _():
    ax=nova(-.25,2.0,-.22,1.18,3.1);b,a,c=(0,0),(s(3),0),(0,1);x=s(3)/4;d=(x,.75);e=(0,.75);f=(x,0);pg(ax,[a,b,c]);pg(ax,[b,f,d,e],FA,'none');L(ax,e,d,f,c=A);L(ax,e,f,c=V,lw=1.6);L(ax,b,d,c=V,ls='--');reto(ax,b,(1,0),(0,1),.06);ang(ax,a,b,c,.32)
    T(ax,(1.33,.0),'$30^\\circ$',(-9,9),fs=11);reto(ax,d,(-x,-.75),(s(3),-1),.055,V)
    for p,n,o in((b,'$B$',(-7,-8)),(a,'$A$',(6,-9)),(c,'$C$',(-7,6)),(d,'$D$',(8,7)),(e,'$E$',(-10,0)),(f,'$F$',(0,-11))):T(ax,p,n,o)
@fig('T2023_44')
def _():
    ax=nova(-4,4.3,-3.6,4.7,3.0);eixos(ax,-3.9,4.1,-3.4,4.5);t=np.linspace(-1.35,1.5,100);m=(3*s(5)+2)/2;x=(m-1)/s(5);y=2*s(x*x-1)
    for g in(1,-1):
        X=np.cosh(t);Y=2*np.sinh(t);k=(X<2.6)&(Y>-3.4);ax.plot(g*X[k],Y[k],color=A,lw=1.6)
    p=(x,y);f,g=(-s(5),0),(s(5),0);pg(ax,[p,f,g],FA,K,1.3,.75);D(ax,p,f,g);T(ax,p,'$P$',(11,2));T(ax,f,'$F_1$',(-2,-12));T(ax,g,'$F_2$',(8,-12));T(ax,(-.5,1.45),'$m$',(-4,10));T(ax,((x+s(5))/2,y/2),'$n$',(9,4))
@fig('T2023_46')
def _():
    ax=nova(-.9,10.9,-4.1,4.3,3.6);a,b,c=(0,0),(10,0),(1,3);d=(1,0);ax.add_patch(Ellipse((1,0),1.1,6,fc=FA,ec=G,lw=1,ls='--'));L(ax,a,(1,-3),b,c=G,lw=1.2);pg(ax,[a,b,c],FV,K,1.5,.8);L(ax,d,c,c=V);reto(ax,d,(1,0),(0,1),.35,V);D(ax,a,b,c)
    T(ax,(1,1.6),'$h$',(8,0),V);T(ax,(.5,1.6),'$b$',(-9,3));T(ax,(5.5,1.5),'$c$',(3,10));T(ax,(6,0),'$10$',(0,-10))
@fig('T2022_42')
def _():
    ax=nova(-3.2,29,-6.5,33,2.6);a,c=np.array([0,0]),np.array([26,0]);h=240/26;x=100/26;b=np.array([x,h]);m=np.array([13,0]);o=np.array([13,28]);pg(ax,[a,b,c],FA);L(ax,a,o,c,c=A);L(ax,o,m,c=V);reto(ax,m,(1,0),(0,1),1.3,V);reto(ax,b,a-b,c-b,1.3);D(ax,a,b,c,m,o)
    T(ax,a,'$A$',(-8,-8));T(ax,b,'$B$',(-3,12));T(ax,c,'$C$',(8,-8));T(ax,m,'$M$',(0,-11));T(ax,o,'$O$',(0,11));T(ax,(6.5,14),'$85$',(-11,8),A);T(ax,(6.5,0),'$13$',(0,-10));T(ax,(19.5,0),'$13$',(0,-10))
@fig('T2022_45')
def _():
    ax=nova(-1.1,4.1,-2.7,2.9,2.7);eixos(ax,-.8,4,-2.6,2.8,'Re','Im',(-6,-10),(-12,-4));P=[(0,1),(0,-1),(3,-2),(3,2)];pg(ax,P,FA,A);D(ax,*P);T(ax,P[0],'$i$',(-9,1));T(ax,P[1],'$-i$',(-12,-1));T(ax,P[2],'$3-2i$',(6,-12),fs=11);T(ax,P[3],'$3+2i$',(6,11),fs=11);L(ax,(3,-.09),(3,.09));T(ax,(3,0),'$3$',(8,-9))
@fig('T2022_49')
def _():
    pr=lambda p:np.array([p[0]+.42*p[1],p[2]+.30*p[1]]);ax=nova(-.22,1.66,-.2,1.5,2.9);Q=lambda *p:pr(p)
    for p,q,h in(((0,0,0),(1,0,0),0),((1,0,0),(1,1,0),0),((0,0,0),(0,1,0),1),((0,1,0),(1,1,0),1),((0,0,1),(1,0,1),0),((1,0,1),(1,1,1),0),((1,1,1),(0,1,1),0),((0,1,1),(0,0,1),0),((0,0,0),(0,0,1),0),((1,0,0),(1,0,1),0),((1,1,0),(1,1,1),0),((0,1,0),(0,1,1),1)):L(ax,Q(*p),Q(*q),ls='--' if h else '-',lw=1 if h else 1.4,c=G if h else K)
    v=Q(0,0,1);H=[(.5,0,0),(0,.5,0),(0,1,.5),(.5,1,1),(1,.5,1),(1,0,.5)];P=[Q(*h) for h in H];pg(ax,P,FA,A,1.5,.75,3);o=Q(.5,.5,.5)
    for p in P:L(ax,v,p,c=A,lw=.8,ls=':')
    L(ax,v,o,c=V,lw=1.6);D(ax,v,*P);D(ax,o,c=V);T(ax,v,'$V$',(-9,5));T(ax,o,'$O$',(9,9),V);T(ax,Q(0,0,.5),'$l$',(-9,0))
@fig('T2022_50')
def _():
    ax=nova(0,6,-.2,4.2,2.9)
    for y,n,c in((2.4,r'$\alpha$',A),(.2,r'$\beta$',G)):pg(ax,[(.4,y),(4.4,y),(5.6,y+1.5),(1.6,y+1.5)],FA if c==A else '#eef0f2',c);T(ax,(4.95,y+1.1),n,(-6,1),c)
    L(ax,(1.2,2.8),(4.3,3.6),c=V,lw=1.8);T(ax,(1.75,2.95),'$r$',(1,10),V)
@fig('T2022_55')
def _():
    b,c,a,o=(0,0),(6,0),(4.4,.8),(3,-4);ax=nova(-2.6,8.6,-9.5,1.9,2.8);C(ax,o,5,G,1.1);pg(ax,[a,b,c],FA);L(ax,o,b,c=V,ls='--',lw=1.1);D(ax,a,b,c);D(ax,o,c=V);T(ax,a,'$A$',(4,11));T(ax,b,'$B$',(-9,4));T(ax,c,'$C$',(9,4));T(ax,(1.5,-2),'$5$',(-8,-5),V);T(ax,(3.2,0),'$6$',(0,-10));T(ax,o,'$O$',(9,-5),V)
@fig('T2021_43')
def _():
    ax=nova(-.6,9.2,-3.7,4.2,3.4);eixos(ax,-.4,9,-3.5,4);o=np.array([5,0]);p,q=np.array([4,2*s(2)]),np.array([8,0]);m=(p+q)/2;r=np.array([5+s(3),s(6)]);C(ax,o,3,A);pg(ax,[p,q,r],FA);L(ax,o,r,c=V,ls='--');reto(ax,m,q-m,r-m,.28,V);D(ax,o,p,q,r);D(ax,m,c=V)
    T(ax,o,'$O$',(0,-11));T(ax,p,'$P$',(-6,10));T(ax,q,'$Q$',(9,-9));T(ax,r,'$R$',(8,7));T(ax,m,'$M$',(-17,-2),V)
@fig('T2021_44')
def _():
    ax=nova(-6.2,2.6,-7.2,1.6,2.9);eixos(ax,-6,2.4,-7,1.4,dy=(9,-4));ax.add_patch(Ellipse((-2,-3),4,6,fc=FA,ec=A,lw=1.6));C(ax,(-2,-3),s(13),V);pg(ax,[(0,0),(-4,0),(-4,-6),(0,-6)]);L(ax,(-2,-3),(0,0),c=V,ls='--');D(ax,(0,0),(-2,-3));T(ax,(0,0),'$P$',(9,8));T(ax,(-2,-3),'$(-2,\\,-3)$',(0,-12),fs=11);T(ax,(-1,-1.5),'$R$',(-8,5),V)
@fig('T2021_45')
def _():
    a,b,c=(0,0),(14,0),(9,12);h=(9,0);ax=nova(-1.6,15.6,-2.2,13.6,2.8);pg(ax,[a,b,c],FA);L(ax,c,h,c=V,ls='--');reto(ax,h,(-1,0),(0,1),.8,V);C(ax,(8,4),4,A);D(ax,a,b,c)
    T(ax,a,'$A$',(-8,-7));T(ax,b,'$B$',(8,-7));T(ax,c,'$C$',(0,11));T(ax,h,'$H$',(0,-10));T(ax,(4.5,6),'$15$',(-10,7));T(ax,(11.5,6),'$13$',(12,6));T(ax,(4.5,0),'$9$',(0,-10));T(ax,(11.5,0),'$5$',(0,-10));T(ax,(9,10),'$h$',(-6,-6),V)
@fig('T2021_46')
def _():
    ax=nova(-.7,6.6,-1.6,5.6,3.8);eixos(ax,-.5,6.1,-1.4,5.4);x=np.linspace(0,2.42,100);ax.plot(x,2**x,color=A,lw=1.7);x=np.linspace(0,5.9,100);ax.plot(x,2**-x,color=K,lw=1.5);x=np.linspace(.36,5.9,200);ax.plot(x,np.log2(x),color=V,lw=1.7)
    ln=np.log(2);kf=np.e*ln;kh=1/kf;lo,hi=1.1,1.6
    for _ in range(60):
        m=(lo+hi)/2
        if 2**-m>np.log2(m):lo=m
        else:hi=m
    kt=np.log2(lo)/lo
    for k,X in((kf,2.75),(kh,5.9),(kt,5.9)):L(ax,(0,0),(X,k*X),c=G,lw=1.1,ls='--',z=1)
    D(ax,(1/ln,np.e),c=A);D(ax,(np.e,1/ln),c=V);D(ax,(lo,2**-lo));T(ax,(2.42,5.35),'$f$',(-9,-6),A);T(ax,(3.6,2**-3.6),'$g$',(0,11));T(ax,(5.9,2.56),'$h$',(9,-2),V);T(ax,(lo,2**-lo),'$T$',(3,-11));T(ax,(2.75,kf*2.75),'$k_f$',(10,-3),G);T(ax,(5.9,kh*5.9),'$k_h$',(-3,10),G)
@fig('T2021_50')
def _():
    ax=nova(-3.8,3.8,-2.4,3.2,2.9);a,b,c,d=(-2.2,-0),(2.2,0),(0,0),(0,0);o=np.array([0,.9]);A_,B_,C_,D_=o+[-2.7,-2.7],o+[2.7,-2.7],o+[1.5,1.5],o+[-1.5,1.5];pg(ax,[A_,B_,C_,D_],FA);L(ax,A_,C_,c=V);L(ax,B_,D_,c=V);reto(ax,o,(1,1),(-1,1),.28,V);D(ax,A_,B_,C_,D_)
    T(ax,A_,'$A$',(-8,-6));T(ax,B_,'$B$',(8,-6));T(ax,C_,'$C$',(8,6));T(ax,D_,'$D$',(-8,6));T(ax,o,'$O$',(0,-13))
@fig('T2021_51')
def _():
    ax=nova(0,6.4,0,3.0,3.0);pg(ax,[(.4,.4),(4.6,.4),(6,2.5),(1.8,2.5)],FA,A);T(ax,(5.4,2.15),r'$\alpha$',(-2,0),A)
    for x,n in((1.5,'$s$'),(3.2,'$t$')):L(ax,(x,.65),(x+1.05,2.22));T(ax,(x+1.05,2.22),n,(-8,-2))
    L(ax,(1.25,1.25),(4.75,1.25),c=V,lw=1.8);T(ax,(4.75,1.25),'$r$',(-6,8),V);reto(ax,(1.9,1.25),(1,0),(1.05,1.57),.2);reto(ax,(3.6,1.25),(1,0),(1.05,1.57),.2)
@fig('T2021_54')
def _():
    ax=nova(-1.2,5,-3.4,2,3.1);eixos(ax,-1,4.9,-3.2,1.9,'Re','Im',(-6,-10),(-12,-4));p,q,r=(4,0),(.5,s(3)/2),(1.5,-1.5*s(3));pg(ax,[p,q,r],FA,A);D(ax,p,q,r);a=ang(ax,p,q,r,.75,V);T(ax,(4+a[0]*.75,a[1]*.75),'$60^\\circ$',(-15,-5),V,11);T(ax,p,'$P=4$',(9,11),fs=12);T(ax,q,'$Q=z+2$',(14,10),fs=12);T(ax,r,'$R=z^2$',(26,-4),fs=12)
@fig('T2020_44')
def _():
    ax=nova(-1.6,11.4,-1.7,10,3.2);eixos(ax,-1,11.2,-1,9.8);t=2*s(3);p,q,r,S=(4,0),(10,0),(0,5+t),(0,5-t);pg(ax,[p,q,r,S],FA,A);D(ax,p,q,r,S);T(ax,p,'$P\\,(4,\\,0)$',(0,-12),fs=11);T(ax,q,'$Q\\,(10,\\,0)$',(-12,-12),fs=11);T(ax,r,'$R$',(-10,1));T(ax,S,'$S$',(-10,1));T(ax,(0,0),'$O$',(-8,-8),G)
@fig('T2020_46')
def _():
    r=1;o=np.array([0,0]);g=np.radians(10);a=np.array([-2*np.cos(g),0]);c=a+np.array([np.cos(g),np.sin(g)]);d=np.array([np.cos(np.radians(30)),.5]);b=np.array([1,0]);ax=nova(-2.3,1.35,-1.15,1.2,4.0);C(ax,o,1,G);L(ax,a,b);L(ax,a,d);L(ax,o,c,c=A);L(ax,o,d,c=A)
    ang(ax,a,b,d,.55,V);T(ax,a+[.55,.05],'$10^\\circ$',(14,0),V,10);m=ang(ax,o,b,d,.3,V);T(ax,o+m*.3,'$30^\\circ$',(14,1),V,10);D(ax,a,b,c,d,o)
    T(ax,a,'$A$',(-8,-6));T(ax,b,'$B$',(9,0));T(ax,c,'$C$',(-4,10));T(ax,d,'$D$',(8,7));T(ax,o,'$O$',(0,-11));T(ax,(a+c)/2,'$r$',(-3,9));pass
    ang(ax,c,o,d,.2,V);T(ax,c,'$20^\\circ$',(36,0),V,10)
@fig('T2020_51')
def _():
    k=6*s(2);b,c=np.array([1,1+k]),np.array([1+k,1]);m=(b+c)/2;u=np.array([1,1])/s(2);a=m+8*u;i=m+3*u;ax=nova(-1,12.8,-1,12.8,3.1);eixos(ax,-.7,12.5,-.7,12.5);L(ax,(0,0),a+u*.9,c=G,lw=1,ls='--');pg(ax,[a,b,c],FA);C(ax,i,3,A);L(ax,b,i,c=V,ls='--',lw=1.2);L(ax,m,i,c=V,lw=1.6);D(ax,a,b,c,m);D(ax,i,c=V)
    T(ax,a,'$A$',(-8,8));T(ax,b,'$B$',(-9,3));T(ax,c,'$C$',(3,-10));T(ax,m,'$M$',(-14,-2));T(ax,i,'$I$',(9,-5),V);T(ax,(m+i)/2,'$3$',(7,-5),V);T(ax,(2.6,2.6),'$y=x$',(21,-6),G,11)
@fig('T2020_53')
def _():
    pr=lambda p:np.array([p[0]+.38*p[1],p[2]*1.0+.42*p[1]]);ax=nova(-.4,6.0,-.5,3.1,3.2);h=.95
    o=[(0,0),(4,0),(4,4),(0,4)];i=[(1.1,1.1),(2.9,1.1),(2.9,2.9),(1.1,2.9)];t=lambda P,z:[pr((*p,z)) for p in P];O,I,Ob,Ib=t(o,h),t(i,h),t(o,0),t(i,0)
    pg(ax,[O[0],O[1],Ob[1],Ob[0]],'#c9dcf0');pg(ax,[O[1],O[2],Ob[2],Ob[1]],'#b5cde6')
    for k in range(4):pg(ax,[O[k],O[(k+1)%4],I[(k+1)%4],I[k]],FA)
    cp=Polygon(I,closed=True,transform=ax.transData);pg(ax,I,'#fff')
    for P,co in(([I[2],I[3],Ib[3],Ib[2]],'#c9dcf0'),([I[3],I[0],Ib[0],Ib[3]],'#b5cde6')):
        q=Polygon(P,closed=True,fc=co,ec=K,lw=1.4,zorder=4,joinstyle='round');ax.add_patch(q);q.set_clip_path(cp)
    pg(ax,I,'none',K,1.4,1,5)
@fig('T2020_54')
def _():
    ax=nova(0,6.6,-.1,5.3,3.0)
    for y,n,p,q,l in((3.5,'',(1.6,.35),(4.6,1.15),'$r$'),(1.8,r'$\alpha$',(1.2,.75),(4.55,.75),'$s$'),(.1,r'$\beta$',(2.2,1.3),(3.9,.2),'$t$')):
        pg(ax,[(.3,y),(4.7,y),(6.1,y+1.5),(1.7,y+1.5)],FA if n else '#eef0f2',A if n else G,1.1);L(ax,(p[0],y+p[1]),(q[0],y+q[1]),c=V,lw=1.8);T(ax,(q[0],y+q[1]),l,(9,1) if l!='$t$' else (9,3),V)
        if n:T(ax,(5.5,y+1.25),n,(-2,0),A)

if __name__=='__main__':
    for n in(sys.argv[1:] or FIG):
        FIG[n]();plt.savefig(OUT+n+'.png',dpi=200,facecolor='w');plt.close('all')
    print(len(FIG))
