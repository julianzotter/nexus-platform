"""Planaufbau A2 in Papier-mm. Jede Ansicht ist ein View (Massstab, Nullpunkt); DXF rechnet daraus 1:1-Modellmasse zurueck."""
from __future__ import annotations
from dataclasses import dataclass
from model import Beam,LBD,LBD_K1_OBEN,LBD_K1_UNTEN,LBD_K3
LAY={'KONTUR':(7,.5),'KONTUR_FEIN':(7,.25),'ACHSE':(1,.18),'RASTER':(9,.13),'MASS':(7,.13),'TEXT':(7,.18),'TEXT_ROT':(1,.18),'EISEN':(5,.35),'BUE1':(1,.25),'BUE2':(5,.25),'BUE3':(200,.25),'DB_EISEN':(96,.3),'KONSOLE':(30,.3),'EINBAU':(7,.18),'FUELLUNG':(254,0),'RAHMEN':(7,.35),'OFFEN':(30,.18)}
@dataclass
class View:
    name:str; s:float; px:float; py:float; rect:tuple      # rect = Fenster im Papier (x0,y0,x1,y1)
    def P(self,x,y): return (self.px+x*10/self.s,self.py+y*10/self.s)
class Scene:
    def __init__(s): s.it=[]; s.views={}; s.v=None
    def view(s,*a): s.v=View(*a) if a and a[0] else None; 
    def use(s,v): s.v=v; s.views[v.name]=v if v else None; return v
    def sheet(s): s.v=None
    def _a(s,k,lay,**kw): s.it.append(dict(k=k,lay=lay,v=s.v.name if s.v else None,**kw))
    def line(s,lay,*p,w=None,dash=None,over=0): s._a('line',lay,p=list(p),w=w,dash=dash,over=over)
    def rect(s,lay,x0,y0,x1,y1,w=None,fill=False,over=0): s._a('rect',lay,p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],w=w,over=over,fill=fill)
    def poly(s,lay,p,w=None,fill=None,over=0,closed=True): s._a('poly',lay,p=p,w=w,fill=fill,over=over,closed=closed)
    def circ(s,lay,x,y,r,fill=False,w=None): s._a('circ',lay,c=(x,y),r=r,fill=fill,w=w)
    def text(s,x,y,t,h=2.2,lay='TEXT',al='l',rot=0,maxw=None): s._a('text',lay,c=(x,y),t=t,h=h,al=al,rot=rot,maxw=maxw)
    def dim(s,x0,x1,y,t=None,ext=None,vert=False): s._a('dim','MASS',a=x0,b=x1,y=y,t=t,ext=ext,vert=vert)
    def pos(s,x,y,t,r=3.1,lay='TEXT'): s._a('pos',lay,c=(x,y),r=r,t=t)
    def chain(s,xs,y,txt=None,ext=None):
        for i in range(len(xs)-1): s.dim(xs[i],xs[i+1],y,txt[i] if txt else None,ext)
def z(v): return f'{v:.1f}'.rstrip('0').rstrip('.').replace('.',',')
def mtag(s,x,y,t,w=15): s.rect('TEXT',x,y-1.1,x+w,y+3.6); s.text(x+w/2,y,t,2.4,al='c')
def umriss(bm,v):
    c=bm.cfg; a,e=c['x_ft']; a2,e2=c['x_steg']; nh=c['nib_h']; H=bm.f[1]['h']-bm.f[1]['h1']
    return [v.P(*q) for q in((a,H),(e2,H),(e2,nh),(e,nh),(e,0),(a2,0),(a2,H-nh),(a,H-nh))]
def traeger(s,bm,v,holes=True):
    c=bm.cfg; f=bm.f[1]; H=f['h']-f['h1']; L=len(bm.f)*135
    s.poly('FUELLUNG',umriss(bm,v),fill=True)
    fok=(c['fok']-c['ukft'])*100
    s.line('ACHSE',v.P(-110,fok),v.P(L+25,fok),dash='lang',w=.25); s.line('KONTUR_FEIN',v.P(67.5,f['h']),v.P(L-67.5,f['h']),dash='kurz',w=.18)
    for d in bm.db: s.rect('FUELLUNG',*v.P(d['l'],d['hu']),*v.P(d['r'],d['hu']+d['h']),fill='weiss'); s.rect('KONTUR',*v.P(d['l'],d['hu']),*v.P(d['r'],d['hu']+d['h']),w=.35)
    s.poly('KONTUR',umriss(bm,v),over=1.0)
    if holes:
        for x in loch(bm):
            for dx in(-2.2,2.2): s.circ('EINBAU',*v.P(x+dx,H-12),.4)
def loch(bm):
    """Lochpaare lt. Regelblatt/Vorlage: B2/B3 ohne Durchbruch 4 Stationen, B1 nur auflagerferne 2."""
    X=[]; a,e=bm.cfg['x_steg']
    for k,f in enumerate(bm.f):
        if f['bd']: continue
        if f['B']=='B1': r=(82.5,102.5) if k%6==0 else (32.5,52.5)
        else: r=(32.5,52.5,82.5,102.5)
        X+=[k*135+q for q in r if a<k*135+q<e-3]
    return X
def raster(s,bm,v,y0,y1):
    for k in range(2*len(bm.f)+1): s.line('RASTER',(v.P(k*67.5,0)[0],y0),(v.P(k*67.5,0)[0],y1),w=.18 if k%4==0 else .1)
    for n,x in bm.cfg['achsen']: s.line('ACHSE',(v.P(x,0)[0],y0),(v.P(x,0)[0],y1),w=.25)
def codes(s,bm,v,y,key,own=True,h=3.2):
    for k,f in enumerate(bm.f):
        if not own or 1<=k<=12: s.text(v.P(k*135+67.5,0)[0],y,f[key],h,'TEXT_ROT','c')
def schalung(s,bm):
    c=bm.cfg; v=s.use(View('SCHALUNG',50,74,318,(16,284,456,396))); L=len(bm.f)*135; Y=lambda u:v.P(0,u)[1]; X=lambda u:v.P(u,0)[0]
    raster(s,bm,v,286,384)
    for n,x in c['achsen']: s.pos(X(x),388,n,3.4)
    ax=[x for _,x in c['achsen']]; s.chain([X(x) for x in ax],377.5); s.chain([X(k*270) for k in range(len(bm.f)//2+1)],371.5); s.chain([X(k*135) for k in range(len(bm.f)+1)],365.5)
    codes(s,bm,v,356.5,'B',False); traeger(s,bm,v)
    s.pos(28,Y(83),c['achse'],3.4)
    for m in(20,19): y=Y((m-c['ukft'])*100); s.line('MASS',(36,y),(52,y)); s.text(38,y+.7,f'+{m},00m',1.9)
    grp={}
    for x in loch(bm): grp.setdefault(int(x//135),[]).append(x)
    for k,xs in grp.items():
        tx=X(k*135+67.5); s.text(tx-6,349.5,'2 x ø 4 cm',1.9); s.text(tx-6,346.3,'e = 20 cm',1.9)
        for x in(xs[0]+10,xs[-1]-10)[:1 if len(xs)==2 else 2]: s.line('MASS',(tx-6.5,348.5),(X(x),Y(41)))
    lo=loch(bm); s.chain([X(x) for x in sorted(set(ax+lo))],312.5)
    xs=[0]
    for d in bm.db: xs+=[d['l'],d['r']]
    xs=sorted(set(xs+ax+[c['x_ft'][1]])); s.chain([X(x) for x in xs],306.5)
    a,e=c['x_ft'];a2,e2=c['x_steg']; s.chain([X(q) for q in(0,a,a2,e2,e)],300.5); s.dim(X(a),X(e),294.5)
    H=50; s.dim(Y(0),Y(H),X(a)-11,vert=True); s.dim(Y(0),Y(H-c['nib_h']),X(a)-4.5,vert=True); s.dim(Y(H-c['nib_h']),Y(H),X(a)-4.5,vert=True)
    s.dim(Y(0),Y(c['nib_h']),X(e)+4.5,vert=True); s.dim(Y(c['nib_h']),Y(H),X(e)+4.5,vert=True)
    d=bm.db[0]; uk=c['ukft']+d['hu']/100
    s.text(X(125),289,f'DURCHBRÜCHE: b x h = {d["b"]}/{d["h"]} cm, OK {H-d["hu"]-d["h"]} cm UNTER OK FT, UK +{uk:.2f}m'.replace('.',','),2.1)
    s.text(X(1000),289,f'LOCHPAARE: ACHSE 12 cm UNTER OK FT, UK +{c["okft"]-.14:.2f}m'.replace('.',','),2.1)
def laengs(s,bm):
    c=bm.cfg; v=s.use(View('LAENGS',50,74,234,(16,198,456,283))); X=lambda u:v.P(u,0)[0]; Y=lambda u:v.P(0,u)[1]
    raster(s,bm,v,199,283); s.text(17,277.5,'BEREICH',2.6,'TEXT_ROT'); s.text(17,271.5,'STÜTZMOMENTLAYOUT',2.6,'TEXT_ROT'); s.text(17,200.5,'FELDMOMENTLAYOUT',2.6,'TEXT_ROT')
    codes(s,bm,v,277.2,'B',False,2.8); codes(s,bm,v,271.2,'S',h=2.8); codes(s,bm,v,200.2,'F',h=2.8); traeger(s,bm,v)
    yl={'R1':(264,60),'S1':(257,44),'F1':(206,5.5),'F2':(212,9),'F2.2':(212,9)}
    for p in bm.lng:
        y,yi=yl[p['pos']]; lay='OFFEN' if p.get('erg') else 'EISEN'; x0,x1=p['x0'],p['x0']+p['L']
        s.line(lay,(X(x0),y),(X(x1),y),w=.5); s.line(lay,v.P(x0,yi),v.P(x1,yi),w=.35)
        if p['pos']=='R1': s.line(lay,v.P(x0,53),v.P(x1,53),w=.35)
        bx=X((x0+x1)/2)-(16 if p['pos']=='F2.2' else 12); bx={'S1':X(1000),'R1':X(700),'F1':X(745)}.get(p['pos'],bx); s.pos(bx-5,y+(0 if p['pos'] in('R1','S1','F1') else 0)+2.9,p['pos'],2.6 if len(p['pos'])<3 else 3.2); s.text(bx-.5,y+1.2,p['txt'],2.2,'OFFEN' if p.get('erg') else 'TEXT_ROT')
    for p in bm.lng:
        if p['pos'].startswith('F2'):
            a=p['x0']; s.chain([X(a),X(a+70),X(a+340),X(a+410)],227.5); s.dim(X(a),X(a+410),222.5)
def buegel(s,bm):
    v=s.use(View('BUEGEL',50,74,164,(16,139,456,197.5))); X=lambda u:v.P(u,0)[0]; Y=lambda u:v.P(0,u)[1]; S=bm.st; c=bm.cfg
    raster(s,bm,v,140,197.5); s.text(17,186.5,'BÜGELLAYOUT',2.6,'TEXT_ROT'); codes(s,bm,v,192,'B',False,2.8); codes(s,bm,v,186.5,'L',h=2.8); traeger(s,bm,v)
    ind=lambda x:any(d['l']<x<d['r'] for d in bm.db)
    for t,lay in(('BÜ1','BUE1'),('BÜ2','BUE2'),('BÜ3','BUE3'),('D1','DB_EISEN')):
        last=None
        for x in S[t]:
            xx=x+(1.6 if t=='BÜ1' and (x in S['BÜ2'] or x in S['BÜ3']) else 0); 
            if last is not None and abs(xx-last)<.1: xx+=2.4
            last=xx; s.line(lay,v.P(xx,4),v.P(xx,46 if t=='BÜ1' else 62),w=.25)
    for d in bm.db:
        for x in d['bued']:
            for lay,dx,yo in(('BUE3',0,62),('BUE1',1.6,46)): s.line(lay,v.P(x+dx,35),v.P(x+dx,yo),w=.25); s.line(lay,v.P(x+dx,4),v.P(x+dx,12.5),w=.25)
    a,e=c['x_ft'];a2,e2=c['x_steg']
    for x in(4.3,10.3): s.line('KONSOLE',v.P(a2+x,4),v.P(a2+x,46)); s.line('KONSOLE',v.P(e2-x,4),v.P(e2-x,46))
    for q in(2,7,12,20): s.line('KONSOLE',v.P(e2+q,4),v.P(e2+q,21)); s.line('KONSOLE',v.P(a2-q,29),v.P(a2-q,46))
    for x,t in((425,'BÜ3'),(810,'BÜ2'),(1215,'BÜ3'),(1600,'BÜ2')): s.pos(X(x),182.3,t,2.9); s.line('MASS',(X(x),179.4),(X(x)+2,Y(58)))
    for x in(540,1372): s.pos(X(x),158.5,'BÜ1',2.9); s.line('MASS',(X(x),161.4),(X(x)+.6,Y(8)))
    for d in bm.db: s.text(X((d['l']+d['r'])/2),180.6,'D1, BÜD1-4',2.0,al='c'); s.line('MASS',(X((d['l']+d['r'])/2),180),(X((d['l']+d['r'])/2),Y(34)))
    for x,al in((a-25,'c'),(e+25,'c')): s.text(X(x),180.6,'DETAIL K',2.0,al='c'); 
    xs=sorted(set(round(x,1) for x in S['BÜ2']+S['BÜ3']+[x for d in bm.db for x in d['bued']]+[q for d in bm.db for q in((d['l']-7.5,d['r']+7.5) if d['L']=='L1' else (d['l']-17.5,d['l']-7.5,d['r']+7.5,d['r']+17.5))])); xs=[135]+xs+[1755]; i=0
    s.line('MASS',(X(135),150),(X(1755),150))
    while i<len(xs)-1:
        j=i+1; st=round(xs[j]-xs[i],1)
        while j<len(xs)-1 and abs(xs[j+1]-xs[j]-st)<.6: j+=1
        n=j-i; m=X((xs[i]+xs[j])/2)
        for q in(xs[i],xs[j]): s.line('MASS',(X(q)-.5,149.5),(X(q)+.5,150.5)); s.line('RASTER',(X(q),149),(X(q),153))
        if n>=3: s.text(m,151,f'{n}x{z(st)}',1.9,al='c')
        else:
            for q in range(i,j): s.text(X((xs[q]+xs[q+1])/2)+.65,143.6 if (q%2) else 146.6-.1+0*q,z(xs[q+1]-xs[q]),1.35,rot=90,al='l') if False else s.text(X((xs[q]+xs[q+1])/2)+.6,151.2,z(xs[q+1]-xs[q]),1.3,rot=90)
            for q in range(i+1,j): s.line('MASS',(X(xs[q])-.5,149.5),(X(xs[q])+.5,150.5))
        i=j
    s.chain([X(k*135) for k in range(1,len(bm.f))],143.5); s.text(X(13.1*135),142.6,'RASTER 1,35m',1.9)
def bruch(s,v,x,y0,y1):
    m=(y0+y1)/2; s.line('KONTUR_FEIN',v.P(x,y0),v.P(x,m-3),v.P(x-2.5,m-1),v.P(x+2.5,m+1),v.P(x,m+3),v.P(x,y1),w=.18)
def det_db(s,bm,d,idx,py,titel,ox=122):
    """Durchbruchdetail 1:20 mit Schnitt; Stabe aus bm.st."""
    win=83 if d['k']!=2 else 0; x0=(d['l']+d['r'])/2-win if win else bm.cfg['x_ft'][0]-1; W=166; v=s.use(View(f'DB{idx}',20,ox-x0/2,py,(ox-9,py-17,ox+150,py+48))); X=lambda u:v.P(u,0)[0]; Y=lambda u:v.P(0,u)[1]; x1=x0+W
    c=bm.cfg; st0=c['x_steg'][0]; s.text(ox-8,py+43.5,titel,2.7); mtag(s,ox+75,py+43.5,'M 1:20')
    if win: p=[(x0,0),(x1,0),(x1,50),(x0,50)]
    else: p=[(st0,0),(x1,0),(x1,50),(x0+1,50),(x0+1,25.5),(st0,25.5)]
    s.poly('FUELLUNG',[v.P(*q) for q in p],fill=True); s.rect('FUELLUNG',*v.P(d['l'],d['hu']),*v.P(d['r'],d['hu']+d['h']),fill='weiss')
    s.line('KONTUR',v.P(x0,50),v.P(x1,50),w=.5,over=.8); s.line('KONTUR',v.P(x0 if win else st0,0),v.P(x1,0),w=.5,over=.8); s.line('KONTUR_FEIN',v.P(x0,65),v.P(x1,65),w=.18)
    if not win: s.line('KONTUR',v.P(x0+1,50),v.P(x0+1,25.5),v.P(st0,25.5),v.P(st0,0),w=.5,over=.8)
    else: bruch(s,v,x0,-2,67)
    bruch(s,v,x1,-2,67); s.rect('KONTUR',*v.P(d['l'],d['hu']),*v.P(d['r'],d['hu']+d['h']),w=.5,over=.8)
    for y in(60,53): s.line('EISEN',v.P(x0,y),v.P(x1,y),w=.3)
    s.line('EISEN',v.P(max(x0,125),44),v.P(x1,44),w=.35); s.line('EISEN',v.P(max(x0,155),6),v.P(x1,6),w=.35)
    S=bm.st
    for t,lay,yo in(('BÜ1','BUE1',46),('BÜ2','BUE2',62),('BÜ3','BUE3',62),('D1','DB_EISEN',62)):
        last=None
        for x in S[t]:
            if x0+1<x<x1-1:
                xx=x+(1.3 if t=='BÜ1' and (x in S['BÜ2'] or x in S['BÜ3']) else 0)
                if last is not None and abs(xx-last)<.1: xx+=2.2
                last=xx; s.line(lay,v.P(xx,4),v.P(xx,yo),w=.3 if t=='D1' else .25)
    if not win:
        for q in(4.3,10.3): s.line('KONSOLE',v.P(st0+q,4),v.P(st0+q,46),w=.3); s.line('KONSOLE',v.P(st0+q+1.2,4),v.P(st0+q+1.2,46),w=.3)
        for q in(2,7,12,20): s.line('KONSOLE',v.P(st0-q,29),v.P(st0-q,46),w=.2)
    for x in d['bued']:
        for lay,dx,yo in(('BUE3',0,62),('BUE1',1.3,46)): s.line(lay,v.P(x+dx,34.5),v.P(x+dx,yo),w=.25); s.line(lay,v.P(x+dx,4),v.P(x+dx,12.5),w=.25)
    n3,d3=d['d3']; n4,d4=d['d4']; a3=10+3*d3; a4=10+3*d4
    s.line('DB_EISEN',v.P(max(d['l']-a3,x0+1),35.6),v.P(min(d['r']+a3,x1),35.6),w=.4)
    if d['d4form']=='-': s.line('DB_EISEN',v.P(d['l']-a4,11.5),v.P(d['r']+a4,11.5),w=.4)
    else: s.line('DB_EISEN',v.P(d['l']-25,32.5),v.P(d['l']-25,11.5),v.P(d['r']+a4,11.5),w=.4)
    l,r=d['l'],d['r']; s.chain([X(q) for q in(l-17.5,l-7.5,l,r,r+7.5,r+17.5)],py+36.2)
    s.chain([X(q) for q in((l-a4 if d['d4form']=='-' else l-25),l-10,l,r,r+10,r+a4)],py-4.5,[f'{LBD}xd' if d['d4form']=='-' else '15',None,None,None,f'{LBD}xd'])
    xb=ox+92
    s.pos(X(l-22 if win else l-38),py-12.5,'D1',2.8); [s.line('MASS',(X(l-22 if win else l-38)+2.8,py-12.5),(X(q),Y(3))) for q in sorted(set(d['d1'][:len(d['d1'])//2]))]
    s.pos(X(r+6),py-12.5,'D5',2.8); [s.line('MASS',(X(r+6)-2.8,py-12.5),(X(q),Y(3))) for q in d['bued']]
    s.pos(X(r+33),py+40.5,'D2',2.8); [s.line('MASS',(X(r+33)-2.8,py+40.5),(X(q),Y(62))) for q in d['bued'][-2:]]
    s.pos(X(x1)+6,Y(40),'D3',2.8); s.line('MASS',(X(x1)+3.2,Y(40)),(X(min(d['r']+a3,x1)-4),Y(35.6))); s.pos(X(x1)+6,Y(14),'D4',2.8); s.line('MASS',(X(x1)+3.2,Y(14)),(X(d['r']+a4-3),Y(11.5)))
    schnitt_db(s,bm,d,v,x1+51)
    if idx==2: s.text(X(r+14),py-13.3,'FELD 11: D1 NUR 2 JE SEITE',1.6)
def schnitt_db(s,bm,d,v,x0):
    P=lambda x,y:v.P(x0+x,y); T=lambda x,y,t,h=2.0,**k:s.text(*P(x,y),t,h,**k); hu,h=d['hu'],d['h']; o=hu+h
    T(20,77,'SCHNITT IM DURCHBRUCH',2.2,al='c')
    for a,b in((0,hu),(o,50)): s.rect('FUELLUNG',*P(0,a),*P(40,b),fill=True); s.rect('KONTUR',*P(0,a),*P(40,b),w=.5,over=.8)
    s.line('KONTUR_FEIN',P(-8,65),P(48,65),w=.18)
    s.rect('BUE1',*P(4,34.5),*P(36,46.5),w=.3); s.line('BUE3',P(16,62),P(11,62),P(11,34),P(29,34),P(29,62),P(24,62),w=.3)
    s.rect('BUE1',*P(4,3.5),*P(36,12.5),w=.3); s.rect('BUE3',*P(11,3.8),*P(29,12.2),w=.3)
    for x,y in((12.5,60),(27.5,60),(12.5,53),(27.5,53),(6,44.5),(34,44.5),(6,5.5),(34,5.5)): s.circ('EISEN',*P(x,y),.42,fill=True)
    if any(p['pos'].startswith('F2') and p['x0']<=d['r'] and p['x0']+p['L']>=d['l'] for p in bm.lng):
        for x in(13,27): s.circ('EISEN',*P(x,5.8),.42,fill=True)
    for x,y in((6,36.5),(34,36.5),(6,10.5),(34,10.5)): s.circ('DB_EISEN',*P(x,y),.42,fill=True)
    for t,x,y,tx,ty in(('BÜD2',-19,62,11,57),('BÜD1',-19,44,4,42),('BÜD3',-19,15,4,9),('BÜD4',-19,0,11,5)): s.pos(*P(x,y),t,3.5); s.line('MASS',(P(x,y)[0]+3.5,P(x,y)[1]),P(tx,ty))
    for t,y,ty in(('D3',36,36.5),('D4',10,10.5)): s.pos(*P(62,y),t,2.6); s.line('MASS',(P(62,y)[0]-2.6,P(62,y)[1]),P(34.6,ty))
    for q,t in(((50+o)/2,50-o),(o-h/2,h),(hu/2,hu)): T(43.5,q-2,z(t),2.0)
    s.dim(P(0,0)[0],P(40,0)[0],P(0,-9)[1])
def det_k(s,bm,ox,py,links):
    """Konsole 1:20; links = Punktspiegelung am FT-Schwerpunkt der Konsole (x->-x, y->50-y)."""
    v=s.use(View('K_LINKS' if links else 'K_RECHTS',20,ox,py,(ox-(47 if links else 39),py-(24 if links else 62),ox+53,py+52)))
    q=(lambda x,y:v.P(-x+(0),50-y)) if links else (lambda x,y:v.P(x,y)); sh=0
    s.text(ox-38,py+47,'DETAIL KONSOLE '+('LINKS' if links else 'RECHTS'),2.7); mtag(s,ox+30,py+47,'M 1:20'); s.text(ox-38,py+43,'PUNKTSYMM. ZU RECHTS, LAGERFUGE 1, STOSSFUGE 2 cm' if links else 'SYMM. BEWEHRT, LAGERFUGE 1, STOSSFUGE 2 cm',1.9,'OFFEN')
    nh=bm.cfg['nib_h']; A=[(-74,0),(30,0),(30,nh),(0,nh),(0,50),(-74,50)]; N=[(32,0),(66,0),(66,50),(2,50),(2,nh+1),(32,nh+1)]
    for p in(A,N): s.poly('FUELLUNG',[q(*u) for u in p],fill=True)
    s.line('KONTUR',*[q(*u) for u in A],w=.5,over=.8); s.line('KONTUR',q(32,0),q(66,0),w=.5,over=.8); s.line('KONTUR',q(66,50),q(2,50),q(2,nh+1),q(32,nh+1),q(32,0),w=.5,over=.8)
    s.line('KONTUR_FEIN',v.P(-74 if not links else -66,65),v.P(66 if not links else 74,65),w=.18); bruch(s,v,-74 if not links else 74,-2,67); bruch(s,v,66 if not links else -66,-2,67)
    for x in(-61.5,-41.5,-21.5,54): s.line('BUE2' if links is False else 'BUE3',q(x,4) if not links else v.P(-x,4),q(x,62) if not links else v.P(-x,62),w=.25); s.line('BUE1',q(x+1.5,4),q(x+1.5,46),w=.25)
    s.line('EISEN',q(-74,44),q(-4,44),w=.35); s.line('EISEN',q(6,44),q(66,44),w=.35); s.line('EISEN',q(-74,6),q(26,6),w=.35); s.line('EISEN',q(37,6),q(66,6),w=.35)
    for x in(-10.6,-4.6,36,42): [s.line('KONSOLE',q(x+dx,4),q(x+dx,46),w=.3) for dx in(-.6,.7)]
    s.line('KONSOLE',q(-58,19.5),q(25,19.5),q(25,7.5),q(-34,7.5),w=.5)
    for y in(10.5,13.5,16.5): s.line('KONSOLE',q(-35,y),q(26,y),w=.25)
    for x in(2,7,12,20): s.line('KONSOLE',q(x,4),q(x,21),w=.25)
    s.rect('EINBAU',*q(14.7,4),*q(17.3,46),w=.18); [s.line('EINBAU',q(x,nh+1),q(x,50),dash='kurz',w=.15) for x in(12.5,19.5)]
    X=lambda u:q(u,0)[0]; Y=lambda u:v.P(0,u)[1]; m=-1 if links else 1; D=lambda a,b,y,t=None:s.dim(min(X(a),X(b)),max(X(a),X(b)),y,t)
    yt,yb=(py+38.5,py-9.5) if not links else (py-9.5,py+38.5); yt2,yb2=(py+35,py-5) if not links else (py-5,py+35)
    D(-58,-10,yt,f'{LBD_K1_OBEN}xd'); D(-10,0,yt); D(-34,-10,yt2,f'{LBD_K1_UNTEN}xd'); D(-35,-10,yb2,f'{LBD_K3}xd'); D(0,30,yb2 if not links else yb2)
    s.text(X(16)+(2 if not links else -2),(py+40) if not links else py-14,f'DORN d{bm.dorn}',2.0,al='l' if not links else 'r'); s.line('MASS',(X(16)+(1.5 if not links else -1.5),(py+40.5) if not links else py-13),q(16,46))
    def lab(t,x,y,*ziel): 
        c=(ox+m*x/2,py+(y/2 if not links else 25-y/2)); s.pos(*c,t,2.8); [s.line('MASS',(c[0]+(2.8 if (q(*u)[0]>c[0]) else -2.8),c[1]),q(*u)) for u in ziel]
    lab('K1',-68,-22,(-50,19.5),(-30,7.5)); lab('K4',80,70 if not links else 66,(36,42),(42,42)); lab('K3',84,-8,(26.3,10.5),(26.3,13.5),(26.3,16.5)); lab('K2',58,-26,(2,4),(7,4),(12,4),(20,4))
    if not links: drauf(s,bm,v,ox,py)
def drauf(s,bm,v,ox,py):
    P=lambda x,y:v.P(x-74+6,y-88); s.text(*P(0,48),'DRAUFSICHT',2.4); s.poly('FUELLUNG',[P(0,0),P(88,0),P(88,40),P(0,40)],fill=True)
    for a,b in(((0,0),(88,0)),((0,40),(88,40)),((88,0),(88,40))): s.line('KONTUR',P(*a),P(*b),w=.5,over=.8)
    s.line('KONTUR',P(58,0),P(58,40),w=.35); s.line('KONTUR_FEIN',P(0,-2),P(0,17),P(-2.5,19),P(2.5,21),P(0,23),P(0,42),w=.18)
    for y in(6.5,12.5,27.5,33.5): s.line('KONSOLE',P(0,y),P(83,y),w=.45)
    s.line('KONSOLE',P(23,8.5),P(84,8.5),P(84,31.5),P(23,31.5),w=.25); s.circ('EINBAU',*P(74,20),.65)
    for x in(60,65,70,78): [s.circ('KONSOLE',*P(x,y),.25,fill=True) for y in(4,11,29,36)]
    Q=lambda x,y:P(x+106,y+8); s.text(*Q(0,40),'SCHNITT',2.4); s.rect('FUELLUNG',*Q(0,0),*Q(40,24.5),fill=True); s.rect('KONTUR',*Q(0,0),*Q(40,24.5),w=.5,over=.8)
    s.rect('KONSOLE',*Q(4,4),*Q(36,21),w=.3); s.rect('KONSOLE',*Q(11,4),*Q(29,21),w=.3); [s.line('KONSOLE',Q(8,y),Q(32,y),w=.25) for y in(10.5,13.5,16.5)]; [s.line('KONSOLE',Q(x,7.5),Q(x,19.5),w=.45) for x in(6.5,13,27,33.5)]
    for x in(6.5,33.5): s.circ('EISEN',*Q(x,6),.42,fill=True)
    s.text(*Q(42.5,10),'24,5',2.0); s.dim(Q(0,0)[0],Q(40,0)[0],Q(0,-7)[1])
    for t,x,y,*zz in(('K1',12,-13,(20,6.5),(24,12.5)),('K3',38,-13,(46,8.5)),('K2',68,-13,(60,4),(65,4),(70,4),(78,4))): s.pos(*P(x,y),t,2.8); [s.line('MASS',(P(x,y)[0],P(x,y)[1]+2.8),P(*u)) for u in zz]
def spalte(s,bm):
    """rechte Spalte: Querschnitt, Buegelformen, Stueckliste, Schriftfeld."""
    c=bm.cfg; f=bm.f[1]; v=s.use(View('QS',20,512,346,(460,336,584,412))); P=v.P; s.text(*P(20,121),f'QUERSCHNITT {c["typ"]}',3.4,al='c'); mtag(s,P(20,0)[0]-7.5,P(0,108)[1],'M 1:20')
    s.rect('FUELLUNG',*P(0,0),*P(40,50),fill=True); s.rect('KONTUR',*P(0,0),*P(40,50),w=.6,over=1); s.line('ACHSE',P(-28,83),P(68,83),dash='lang',w=.25); s.text(*P(36,85),'FOK',2.0); s.line('RASTER',P(20,-4),P(20,95),w=.13)
    for a,b in(((-28,65),(68,65)),((42,50),(68,50)),((32,50),(32,65)),((42,50),(42,15)),((42,15),(68,15)),((-28,47.5),(-2,47.5)),((-28,42.5),(-2,42.5)),((-2,42.5),(-2,47.5))): s.line('KONTUR_FEIN',P(*a),P(*b),w=.2)
    s.rect('BUE1',*P(4,4),*P(36,46),w=.35); s.line('BUE3',P(16,62),P(11,62),P(11,4.4),P(29,4.4),P(29,62),P(24,62),w=.35)
    for x,y in((12.5,60),(27.5,60),(12.5,53),(27.5,53),(6.3,44),(33.7,44),(6.3,6),(33.7,6),(13.2,6.2),(26.8,6.2)): s.circ('EISEN',*P(x,y),.5,fill=True)
    for t,x,y,z_ in(('R1',-44,86,((12.5,60),(27.5,60),(12.5,53),(27.5,53))),('S1',-44,60,((6.3,44),(33.7,44))),('BÜ1',-44,25,((4,25),)),('F1',-30,-8,((6.3,6),(33.7,6))),('F2',62,-4,((13.2,6.2),(26.8,6.2))),('BÜ3',88,84,((29,58),))):
        s.pos(*P(x,y),t,3.1); [s.line('MASS',(P(x,y)[0]+(3.1 if x<20 else -3.1),P(x,y)[1]),P(*u)) for u in z_]
    s.dim(P(0,0)[0],P(40,0)[0],P(0,-11)[1]); s.dim(P(0,0)[1],P(0,50)[1],P(78,0)[0],vert=True); s.dim(P(0,50)[1],P(0,65)[1],P(78,0)[0],vert=True); s.dim(P(0,0)[1],P(0,65)[1],P(90,0)[0],vert=True)
    v=s.use(View('FORMEN',20,468,296,(460,279,584,335))); P=v.P; s.text(496,329.5,'BÜGELFORMEN',3.0); mtag(s,536,329.5,'M 1:20'); G={t[0]:t for t in bm.liste}
    for i,(t,lay) in enumerate((('BÜ1','BUE1'),('BÜ2','BUE2'),('BÜ3','BUE3'))):
        o=i*82; s.rect('KONTUR_FEIN',*P(o,0),*P(o+40,50),w=.25); s.line('KONTUR_FEIN',P(o-2,65),P(o+42,65),dash='kurz',w=.18); a,b=G[t][3].split('/')
        if i==0: s.rect(lay,*P(o+4,4),*P(o+36,46),w=.4)
        elif i==1: s.rect(lay,*P(o+11,4),*P(o+29,62),w=.4)
        else: s.line(lay,P(o+16,62),P(o+11,62),P(o+11,4),P(o+29,4),P(o+29,62),P(o+24,62),w=.4); s.text(*P(o+12.2,55),'5',1.8); s.text(*P(o+25,55),'5',1.8)
        s.text(*P(o+20,6.5),a,2.1,al='c'); s.text(*P(o+(10 if i==0 else 17),20),b,2.1,rot=90); s.pos(*P(o+20,-9),t,3.1); s.text(*P(o+20,-24),f'L={G[t][4]}cm',2.2,al='c'); s.text(*P(o+20,-31),'INKL. 2 x 10 cm' if i<2 else '',1.6,al='c')
    s.sheet(); X=[460,478,489,499,525,541,559,584]; y=274.5; s.text(460,y+1.2,'STÜCKLISTE',3.0); rh=4.35; n=len(bm.liste)+2; s.rect('RAHMEN',X[0],y-rh*n,X[-1],y,w=.3)
    for x in X[1:-1]: s.line('RAHMEN',(x,y),(x,y-rh*(n-1)),w=.15)
    for j,t in enumerate(('POS','STK','d mm','FORM cm','L cm','GES. m','GEW. KG')): s.text((X[j]+X[j+1])/2,y-rh+1.2,t,1.9,al='c',maxw=X[j+1]-X[j]-1.5)
    for i,t in enumerate(bm.liste):
        yy=y-rh*(i+2); s.line('RAHMEN',(X[0],yy+rh),(X[-1],yy+rh),w=.15); lay='OFFEN' if t[7] else 'TEXT'
        for j,q in enumerate((t[0],t[1],t[2],t[3],t[4],f'{t[5]:.2f}'.replace('.',','),f'{t[6]:.1f}'.replace('.',','))): s.text((X[j]+X[j+1])/2 if j<5 else X[j+1]-1.5,yy+1.15,str(q),2.1,lay,al='c' if j<5 else 'r',maxw=X[j+1]-X[j]-1.5)
    yy=y-rh*n; s.line('RAHMEN',(X[0],yy+rh),(X[-1],yy+rh),w=.3); G=sum(t[6] for t in bm.liste); s.text(X[0]+1.5,yy+1.15,'SUMME STAHL',2.2); s.text(X[-1]-1.5,yy+1.15,f'{G:.1f}'.replace('.',','),2.2,al='r')
    s.text(460,yy-4,f'TONNAGE: {G/1000:.2f} t'.replace('.',','),2.8); s.text(514,yy-3.8,'(SKIZZE 6: 546,7 KG)',1.9)
    for i,t in enumerate(('ANNAHME SKIZZE: BÜGEL, K2-K4, D1, BÜD = d10mm','D2 = BÜD1 + BÜD2, D5 = BÜD3 + BÜD4','ENDEN, DURCHBRÜCHE, LOCHPAARE GEPRÜFT AM SCHALPLAN 2008 (10.12.2026)')): s.text(460,yy-8-i*3.4,t,1.8)
    return yy-13
def tabellen(s,bm,y_frei):
    s.sheet(); x0,y0=368,134; s.text(x0,y0,'KONTROLLE GEZEICHNET / EXCEL',2.7); y=y0-5
    for t,u,n,g in bm.chk:
        ok=n<=g+1e-9; s.text(x0,y,t,1.75,maxw=32); s.text(x0+33.5,y,u,1.75,maxw=45); s.text(x0+87,y,f'{n:.2f}'.replace('.',','),1.9,'TEXT' if ok else 'TEXT_ROT',al='r'); y-=3.75
    s.text(x0,y-.4,'GRENZEN: FELD + DB 1,00 / SONST 1,05',1.75); y-=6; return y
def offen(s,bm,x,y,w,titel,L):
    s.sheet(); s.text(x,y,titel,2.6,'OFFEN'); y-=4.4
    for t in L: s.text(x,y,t,1.75,'OFFEN' ,maxw=w); y-=3.6
def schriftfeld(s,bm,meta):
    s.sheet(); s.rect('RAHMEN',14,10,584,412,w=.35); x0,x1,y1=460,584,62; s.rect('RAHMEN',x0,10,x1,y1,w=.35)
    for y in(49,40,31,20.5): s.line('RAHMEN',(x0,y),(x1,y),w=.18)
    c=bm.cfg; s.text(x0+2,56,'P205 CAMPUS EISTEICHE',3.2); s.text(x0+2,51,'BAUTEIL WEST, TRAGWERKSPLANUNG',2.0)
    s.text(x0+2,43,f'FT-TRÄGER {c["marke"]}',3.2); s.text(x0+2,34,f'SCHALUNG + BEWEHRUNG, {c["typ"]} 40/65 cm',2.4)
    s.text(x0+2,27,f'M 1:50 / 1:20    A2    INDEX {meta["index"]}    {meta["datum"]}',2.2); s.text(x0+2,22.3,'PLAN-NR. OFFEN    MASSE IN cm, d IN mm, KOTEN IN m',1.9)
    s.text(x0+2,15.3,'VORABZUG, KEINE FREIGABE',3.0,'OFFEN'); s.text(x0+2,11.8,f'EXCEL S2a-R {bm.sha[:8].upper()} / SKIZZE (6) / REGELBLATT 01',1.6)
    s.text(60,400,f'FT-TRÄGER:  {c["marke"]}',6.5)
def build(bm,meta)->Scene:
    s=Scene(); schriftfeld(s,bm,meta); schalung(s,bm); laengs(s,bm); buegel(s,bm)
    det_k(s,bm,62,82,True); det_db(s,bm,bm.db[0],1,91,'DURCHBRUCH L2 (FELD 2)',ox=128); det_db(s,bm,bm.db[1],2,26.5,'DURCHBRUCH L1 (FELD 5, 11)',ox=128); det_k(s,bm,315,82,False)
    y=spalte(s,bm); tabellen(s,bm,y); offen(s,bm,17,44,92,'OFFENE PUNKTE',meta['offen']); offen(s,bm,368,42,88,'ABWEICHUNG ZU SKIZZE (6)',meta['delta']); s.sheet(); offen(s,bm,460,y-1,122,'',[])
    return s
