"""Handschrift-Glyphen aus Skizze (6) (gefuellte Konturen), normiert auf Versalhoehe 1, Grundlinie 0."""
from __future__ import annotations
import pickle, statistics as st, random
LINES = {142:"F T - T R A ¯ G E R :",153:"B T / 4 O G / 2 / 0 0 3",185:"R O S T : 4 × d 1 6 m m L = 1 7 5 5 cm",204:"2 × d 2 0 m m L = 1 6 1 0 cm",
404:"B E R E I CH",410:"F E L D M O M E N T L A Y O U T",426:"S T U ¯ T Z M O M E N T L A Y O U T",444:"B U ¯ G E L L A Y O U T",
558:"1 5 8 8",564:"1 6 4 8",568:"b × h = 4 5 / 1 5 cm",578:"U K + 1 9 , 3 3 m",625:"2 × ø 4 cm",630:"e = 2 0 cm",
715:"D U R CH B R U ¯ CH E : O K 1 9 cm U N T E R O K F T",740:"L O CH P A A R E : A C H S E 1 2 cm U N T E R O K F T / U K + 1 9 , 5 3 m",
959:"Q U E R S CH N I T T B T 0 4",973:"M 1 : 2 0",999:"B U ¯ G E L F O R M E N",1042:"L = 1 7 2 cm",1050:"I N K L . 2 × 1 0 cm",1085:"P O S S T K",1101:"G E S .",1106:"G E W .",1110:"K G",
1578:"S U M M E S T A H L",1588:"5 4 6 , 7",1593:"T O N N A G E : 0 , 5 5 t",1606:"A N N A H M E : B U ¯ G E L , K 2 , K 4 , D 1 , B U ¯ D = d 1 0 m m",
1640:"G E S C H L O S S E N E B U ¯ G E L I N K L . 2 × 1 0 cm",1668:"D 2 = B U ¯ D 1 + B U ¯ D 2 , D 5 = B U ¯ D 3 + B U ¯ D 4",
1697:"D E T A I L K O N S O L E",1715:"S Y M M E T R I S CH B E W E H R T , F U G E 1 cm",1739:"3 0 × d",1745:"1 5 × d",1749:"2 5 × d 1 0",1766:"D O R N d 2 6",1773:"D R A U F S I CH T",1804:"D U R CH B R U CH L 1 ( 2 × )"}
GAP: dict[str, list] = {}
CAP = set("ABCDEFGHIKLMNOPQRSTUWYZ0123456789")
def build(raw: str) -> dict[str, list]:
    F = pickle.load(open(raw,'rb')); G: dict[str, list] = {}; raus={163,208,977,1601,1666,1754,1606,1609,1585}
    for i0, s in LINES.items():
        ch = s.split(); gl = [F[i0+k] for k in range(len(ch))]
        caps = [g for c, g in zip(ch, gl) if c in CAP]
        base = st.median(g['bb'][3] for g in caps); H = st.median(g['bb'][3]-g['bb'][1] for g in caps)
        for k,(c, g) in enumerate(zip(ch, gl)):
            if k+1<len(ch) and c!='¯' and ch[k+1]!='¯':
                gap=(gl[k+1]['bb'][0]-g['bb'][2])/H
                if gap<.3: GAP.setdefault(c,[]).append(gap); GAP.setdefault('<'+ch[k+1],[]).append(gap)
            if i0+k in raus: continue
            b = g['bb']; f = lambda q: ((q[0]-b[0])/H, (base-q[1])/H)
            G.setdefault(c, []).append(dict(w=(b[2]-b[0])/H, it=[(t[0],)+tuple(f(q) for q in t[1:]) for t in g['items']], y0=(base-b[3])/H, y1=(base-b[1])/H))
    def stroke(*pl, w=.095):
        it=[]; W=max(max(p[0] for p in q) for q in pl)
        for q in pl:
            L=[];R=[]
            for k,p in enumerate(q):
                a=q[max(k-1,0)];b=q[min(k+1,len(q)-1)];dx,dy=b[0]-a[0],b[1]-a[1];n=(dx*dx+dy*dy)**.5 or 1
                L.append((p[0]-dy/n*w/2,p[1]+dx/n*w/2));R.append((p[0]+dy/n*w/2,p[1]-dx/n*w/2))
            P=L+R[::-1]; it+=[('l',P[k],P[(k+1)%len(P)]) for k in range(len(P))]
        return [dict(w=W,it=it,y0=0,y1=1)]
    G['V']=stroke([(0,1),(.12,.6),(.3,0),(.46,.55),(.66,1.04)]); G['J']=stroke([(.42,1),(.4,.4),(.34,.08),(.18,-.02),(.02,.14)])
    G['X']=stroke([(0,1),(.3,.5),(.62,0)],[(.6,1.02),(.3,.5),(0,0)]); G['η']=stroke([(0,.62),(.06,.3),(.06,0)],[(.06,.4),(.2,.62),(.34,.5),(.34,-.25)])
    G['≤']=stroke([(.5,.75),(0,.48),(.5,.22)],[(0,.02),(.5,.02)],w=.08); G['>']=stroke([(0,.75),(.5,.45),(0,.15)],w=.08); G['→']=stroke([(0,.45),(.4,.45),(.8,.45)],[(.55,.65),(.8,.45),(.55,.25)],w=.08)
    G['%']=stroke([(0,0),(.3,.5),(.6,1)],[(.05,.95),(.2,.95),(.2,.75),(.05,.75),(.05,.95)],[(.42,.25),(.58,.25),(.58,.05),(.42,.05),(.42,.25)],w=.07)
    G['a']=stroke([(.42,.58),(.2,.62),(.03,.36),(.1,.06),(.28,.06),(.4,.3),(.43,.6),(.44,.2),(.52,.02)]); G['a'][0]['y1']=.62
    G['Ø']=G['ø']; G['*']=G['×']; G['–']=G['-']; G[';']=G[':']
    return G
def layout(G: dict, s: str, h: float, rnd: random.Random) -> tuple[list, float]:
    """liefert Liste (glyph, x, dy) in mm und Gesamtbreite."""
    s = s.replace('ß','SS').replace('x','×'); out=[]; x=0.; i=0
    while i < len(s):
        c=s[i]; uml=False
        if s[i:i+2] in('cm','CH') : c=s[i:i+2]; i+=1
        i+=1
        if c==' ': x+=.42*h; continue
        if c in 'ÄÖÜäöü': uml=True; c={'ä':'Ä','ö':'Ö','ü':'Ü'}.get(c,c); c={'Ä':'A','Ö':'O','Ü':'U'}[c]
        if c not in G: c=c.upper()
        if c not in G: raise KeyError(f'Glyphe fehlt: {c!r} in {s!r}')
        g=rnd.choice(G[c]); out.append((g,x,0.))
        if uml: b=rnd.choice(G['¯']); out.append((b,x+(g['w']-b['w']*.8)/2*h,0.)) 
        nx=s[i:i+2] if s[i:i+2] in('cm','CH') else s[i:i+1]; nx={'Ä':'A','Ö':'O','Ü':'U'}.get(nx,nx)
        gp=lambda q:st.median(GAP[q]) if q in GAP else .1
        x+=(g['w']+max(.09 if c.isdigit() and (nx.isdigit() or nx in('/',',')) else -.34,min(.16,(gp(c)+gp('<'+nx))/2+.015)))*h
    return out, x
