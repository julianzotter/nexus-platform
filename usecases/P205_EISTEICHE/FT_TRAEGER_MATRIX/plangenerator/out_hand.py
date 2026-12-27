"""PDF im Handschrift-Stil (reine Vektoren)."""
from __future__ import annotations
import math, random, pymupdf
from hand import build as glyphs, layout
K=72/25.4; H=420
COL={1:(.78,.13,.13),5:(.06,.16,.62),7:(.09,.09,.1),9:(.62,.62,.64),30:(.85,.40,0),96:(0,.45,.24),200:(.6,.1,.78),254:(.88,.91,.92)}
class Hand:
    def __init__(s,raw,seed=205): s.G=glyphs(raw); s.r=random.Random(seed); s.doc=pymupdf.open(); s.pg=s.doc.new_page(width=594*K,height=420*K)
    def Q(s,x,y): return pymupdf.Point(x*K,(H-y)*K)
    def fill(s,pts,col): sh=s.pg.new_shape(); sh.draw_polyline([s.Q(*p) for p in pts]); sh.finish(fill=col,color=None,closePath=True); sh.commit()
    def stroke(s,a,b,w,col,over=0,amp=None):
        """ein Federstrich als gefuelltes Band mit leichter Welle und variabler Breite"""
        r=s.r; L=math.hypot(b[0]-a[0],b[1]-a[1]); 
        if L<1e-6: return
        ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; e0=over*(.5+r.random()*.7); e1=over*(.5+r.random()*.7); a=(a[0]-ux*e0,a[1]-uy*e0); L+=e0+e1
        n=max(3,min(60,int(L/5)+2)); amp=(min(.13,.02+L*.004) if amp is None else amp); ph=[r.uniform(0,6.28) for _ in range(3)]; f=[r.uniform(.6,1.4)*k for k in(1,2.3,5)]
        l=[];q=[]
        for i in range(n+1):
            t=i/n; o=amp*(math.sin(6.28*f[0]*t+ph[0])*.6+math.sin(6.28*f[1]*t+ph[1])*.3+math.sin(6.28*f[2]*t+ph[2])*.15); hw=w/2*(1+.22*math.sin(9*t+ph[1])+r.uniform(-.1,.1))*(1.15 if i in(0,n) else 1)
            x=a[0]+ux*L*t-uy*o; y=a[1]+uy*L*t+ux*o; l.append((x-uy*hw,y+ux*hw)); q.append((x+uy*hw,y-ux*hw))
        s.sh.draw_polyline([s.Q(*p) for p in l+q[::-1]]); s.sh.finish(fill=col,color=None,closePath=True)
    def seg(s,a,b,w,col,dash,over):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if dash and L>0:
            on,of=(9,3) if dash=='lang' else (2.2,1.2); t=0
            while t<L: e=min(L,t+on*s.r.uniform(.9,1.1)); s.stroke((a[0]+(b[0]-a[0])*t/L,a[1]+(b[1]-a[1])*t/L),(a[0]+(b[0]-a[0])*e/L,a[1]+(b[1]-a[1])*e/L),w,col); t=e+of
        else:
            s.stroke(a,b,w,col,over)
            if w>=.45: s.stroke((a[0]+.05,a[1]+.1),(b[0]-.05,b[1]+.08),w*.8,col,over*.7)
    def text(s,x,y,t,h,col,al,rot,maxw):
        h=h*1.12; gl,W=layout(s.G,t,h,s.r); f=min(1,maxw/W) if maxw and W else 1; ca,sa=math.cos(math.radians(rot)),math.sin(math.radians(rot)); x0={'l':0,'c':-W*f/2,'r':-W*f}[al]
        for g,gx,_ in gl:
            dy=s.r.uniform(-.03,.03)*h
            T=lambda p:(lambda u,v:s.Q(x+u*ca-v*sa,y+u*sa+v*ca))(x0+(gx+p[0]*h)*f,p[1]*h+dy)
            for it in g['it']:
                if it[0]=='l': s.sh.draw_line(T(it[1]),T(it[2]))
                else: s.sh.draw_bezier(T(it[1]),T(it[2]),T(it[3]),T(it[4]))
            s.sh.finish(fill=col,color=None,closePath=True)
    def circle(s,c,r,w,col,fill):
        n=28; 
        if fill: s.sh.draw_polyline([s.Q(c[0]+r*math.cos(6.283*i/10)*s.r.uniform(.9,1.1),c[1]+r*math.sin(6.283*i/10)*s.r.uniform(.9,1.1)) for i in range(10)]); s.sh.finish(fill=col,color=None,closePath=True); return
        p0=s.r.uniform(0,6.28); e=s.r.uniform(-.03,.03); P=[(c[0]+r*(1+e)*math.cos(p0+6.5*i/n),c[1]+r*(1-e)*math.sin(p0+6.5*i/n)) for i in range(n+1)]; o=[]; q=[]
        for i,p in enumerate(P): a=p0+6.5*i/n; hw=w/2*s.r.uniform(.85,1.15); o.append((p[0]+hw*math.cos(a),p[1]+hw*math.sin(a))); q.append((p[0]-hw*math.cos(a),p[1]-hw*math.sin(a)))
        s.sh.draw_polyline([s.Q(*p) for p in o+q[::-1]]); s.sh.finish(fill=col,color=None,closePath=True)
    def dim(s,i,col,fmt):
        a,b,y=i['a'],i['b'],i['y']; P=(lambda u,v:(v,u)) if i['vert'] else (lambda u,v:(u,v)); s.stroke(P(a-.9,y),P(b+.9,y),.13,col)
        for u in(a,b): s.stroke(P(u,y-1.1),P(u,y+1.1),.11,col); s.stroke(P(u-.75,y-.75),P(u+.75,y+.75),.24,col)
        t=i['t'] or fmt(i); w=b-a; h=2.0
        if i['vert']: s.text(y-.6,(a+b)/2,t,h if w>6 else 1.5,col,'c',90,max(w-1.3,2.4))
        else: s.text((a+b)/2,y+.6,t,h if w>3.6 else 1.7,col,'c',0,max(w-.3,1.5))
def render(sc,raw,out,fmt,lay,meta):
    H_=Hand(raw); H_.sh=H_.pg.new_shape(); order={'FUELLUNG':0,'RASTER':1}
    for i in sorted(sc.it,key=lambda q:order.get(q['lay'],2)):
        aci,lw=lay[i['lay']]; col=COL[aci]; w=i.get('w') or lw; k=i['k']
        if i['lay']=='FUELLUNG':
            H_.sh.draw_polyline([H_.Q(*p) for p in i['p']]); H_.sh.finish(fill=(1,1,1) if i['fill']=='weiss' else col,color=None,closePath=True)
        elif k in('line','rect','poly'):
            p=list(i['p']); p=p+[p[0]] if k=='rect' or (k=='poly' and i.get('closed')) else p
            for a,b in zip(p,p[1:]): H_.seg(a,b,w,col,i.get('dash'),i.get('over') or (.25 if k=='rect' else 0))
        elif k=='circ': H_.circle(i['c'],i['r'],w or .18,col,i['fill'])
        elif k=='pos': H_.circle(i['c'],i['r'],.3,col,False); t=i['t']; H_.text(i['c'][0],i['c'][1]-1.0,t,2.1,col,'c',0,i['r']*1.65)
        elif k=='text' and i['t']: H_.text(*i['c'],i['t'],i['h'],col,i['al'],i['rot'],i['maxw'])
        elif k=='dim': H_.dim(i,col,fmt)
    H_.sh.commit(); H_.doc.set_metadata({'title':meta['titel'],'author':'ID06','subject':'VORABZUG'}); H_.doc.save(out,garbage=4,deflate=True)
