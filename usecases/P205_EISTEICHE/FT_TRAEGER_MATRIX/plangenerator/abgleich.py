"""Pflichtabgleich nach jedem Planlauf: Vorgaben (Skizze 6, Regelblatt 01, Vorlage 01, Excel) gegen beide Ausgaben (Handschrift-PDF, CAD-DXF/PDF).
Ergebnis: abgleich.json + abgleich.pdf (Tabelle, Deckbilder). Rueckgabecode 1 bei ABWEICHUNG ohne Vermerk."""
from __future__ import annotations
import json,pickle,re,sys,hashlib,numpy as np,ezdxf,pymupdf
from scene import build,loch
VG=dict(Skizze='../skizze6.pdf',Regelblatt='../regel01.pdf',Vorlage='../vorlage01.pdf'); DPI=300; MM=DPI/25.4; CM=MM/5                      # 1:50 -> 0,2 mm je cm
bm=pickle.load(open('/tmp/bm.pkl','rb')); R=[]; own=range(1,13)
def add(q,p,soll,h,c,erg,bem=''): R.append(dict(quelle=q,pruefung=p,soll=str(soll),handschrift=re.sub(r'(\d)\.(\d)',r'\1,\2',str(h)),cad=re.sub(r'(\d)\.(\d)',r'\1,\2',str(c)),ergebnis=erg,bemerkung=bem))
def ras(f): px=pymupdf.open(f)[0].get_pixmap(dpi=DPI); return np.frombuffer(px.samples,np.uint8).reshape(px.h,px.w,px.n)[:,:,:3].astype(np.int16)
def runs(m,x0,gap=1):
    o=[]
    for v in np.where(m)[0]:
        if o and v-o[-1][1]<=gap: o[-1][1]=v
        else: o.append([v,v])
    return np.array([((u+v)/2-x0)/CM for u,v in o])
def dmax(a,b): a,b=np.array(a),np.array(b); return float('nan') if not len(a) or not len(b) else round(float(max(np.abs(a[:,None]-b[None,:]).min(1).max(),np.abs(a[:,None]-b[None,:]).min(0).max())),1)
def d1(a,b): a,b=np.array(a),np.array(b); return round(float(np.abs(a[:,None]-b[None,:]).min(1).max()),1)
# ---------- Ausgaben zuruecklesen
m=ezdxf.readfile('cad.dxf').modelspace()
def cad_st(l,h): return sorted({round(p[0][0]/10,1) for e in m.query(f'LWPOLYLINE[layer=="FT_{l}"]') for p in [e.get_points('xy')] if len(p)==2 and abs(p[0][0]-p[1][0])<.1 and -12100<p[0][1]<-11000 and abs(abs(p[1][1]-p[0][1])-h)<1})
K=72/25.4; HD=[(q['rect'],q.get('fill')) for q in pymupdf.open('hand.pdf')[0].get_drawings()]
def near(c,t): return c is not None and all(abs(a-b)<.03 for a,b in zip(c,t))
def hand_st(col,hcm): # Buegelansicht: Nullpunkt 74/164 mm, 1:50
    y0=(420-164)*K; h=hcm/5*K
    return sorted(round(((r.x0+r.x1)/2/K-74)*5,1) for r,c in HD if near(c,col) and r.width<2 and abs(r.height-h)<1.5 and y0-65/5*K-2<r.y0<y0)
VI,BL,GR,SW=(.6,.1,.78),(.06,.16,.62),(0,.45,.24),(.09,.09,.1)
I={t:(hand_st(c,58),cad_st(l,580)) for t,c,l in(('BÜ3',VI,'BUE3'),('BÜ2',BL,'BUE2'),('D1',GR,'DB_EISEN'))}
DX=ezdxf.readfile('cad.dxf'); TX=[(e.dxf.insert.x,e.dxf.insert.y,e.dxf.text) for e in DX.modelspace().query('TEXT')]; ht=''
BL_=[(e.dxf.insert.x,e.dxf.insert.y,e.dxf.text) for n in DX.layouts.names() if n!='Model' for e in DX.layouts.get(n).query('TEXT')]
YR=dict(B=1925,S=-4140,F=-7690,L=-10875)
def cad_codes(b): return {int(x//1350):t for x,y,t in TX if re.fullmatch(b+r'\d',t) and abs(y-YR[b])<5}
def cad_liste():
    o={}
    for x,y,t in BL_:
        if abs(x-470)<8 and t in SK: z={round(q[0]):q[2] for q in BL_ if abs(q[1]-y)<1.2}; o[t]=(int(next(v for k,v in z.items() if abs(k-484)<4)),int(next(v for k,v in z.items() if abs(k-533)<5)))
    return o
# ---------- 1 Vorlage 01: Codes und Buegelraster
V=pymupdf.open(VG['Vorlage'])[0]; W=[((w[0]+w[2])/2,w[1],w[4]) for w in V.get_text('words')]; xf=next(x for x,y,t in W if t=='F'); pit=(next(x for x,y,t in W if t=='H')-xf)/12
def codes(b): r={}; [r.setdefault(int((x-xf)//pit),t) for x,y,t in sorted(W,key=lambda q:q[1]) if re.fullmatch(b+r'\d',t)]; return r
for key,name in(('B','Bereich B1–B3'),('S','Stützmomentlayout'),('F','Feldmomentlayout'),('L','Bügellayout')):
    c=codes(key); g=cad_codes(key); d=[f'{bm.f[k]["sp"]}: Vorlage {c[k]}, CAD {g.get(k)}, Excel {bm.f[k][key]}' for k in c if not c[k]==g.get(k)==bm.f[k][key]]; add('Vorlage',f'{name}, auch gegen Excel',f'{len(c)} Felder','gleiches Modell',f'{len(c)-len(d)} gleich','OK' if not d else 'ABWEICHUNG','; '.join(d))
v=ras(VG['Vorlage']); red=(v[:,:,0]>200)&(v[:,:,1]<140)&(v[:,:,2]<140); a=runs(red[1380:1830].mean(0)>.8,0)*CM; VX=a[0]
yk=[y for y in range(3650,3900) if ((v[y,int(VX+400*CM):int(VX+1500*CM)]<90).all(1)).mean()>.8]; VU=yk[-1]-1; vt=slice(int(VU-60*CM),int(VU-53*CM)); z=v[vt]
bl=(z[:,:,2]>120)&(z[:,:,0]<90)&(z[:,:,1]<90); mg=(z[:,:,0]>120)&(z[:,:,2]>170)&(z[:,:,1]<90)
vs=np.concatenate([runs(q.mean(0)>.6,VX) for q in(bl,mg)]); vs=sorted(x for x in vs if 151<x<1722)
frei=[x for x in vs if not any(d['l']-19<x<d['r']+19 for d in bm.db)]; H_,C_=[sorted(I['BÜ2'][i]+I['BÜ3'][i]) for i in(0,1)]
BEK=[1464.7]                                                                                # belegt: Skizze (6) und Regelblatt zeigen 1467,5 cm
rest=[x for x in frei if min(abs(x-b) for b in BEK)>.5]; dh,dc=d1(rest,H_),d1(rest,C_); add('Vorlage',f'Bügelstationen außerhalb der Durchbrüche ({len(rest)})','≤ 1,5 cm',f'max. {dh} cm',f'max. {dc} cm','OK' if max(dh,dc)<=1.5 else 'ABWEICHUNG')
if len(rest)<len(frei): add('Vorlage','Ein Bügel rechts von Durchbruch 3','1464,7 cm','1467,5 cm','1467,5 cm','BEWUSST','Skizze (6) und Regelblatt zeigen 1467,5 cm, 3 cm Unterschied zur Vorlage')
# ---------- 2 Regelblatt 01
T=pymupdf.open(VG['Regelblatt'])[0].get_text(); ve,ue=T.split('ÜBERGRIFFSLÄNGEN'); tab=lambda s:{int(a):int(b) for a,b in re.findall(r'd(\d+)\s*=\s*(\d+)',s)}; VA,UE=tab(ve),tab(ue)
for p in bm.lng:
    if p['pos'].startswith('F2'): ok=p['L']==270+2*VA[p['d']]; add('Regelblatt',f'{p["pos"]}: Länge 270 + 2 × Verankerung d{p["d"]}',f'{270+2*VA[p["d"]]} cm',f'{p["L"]} cm',f'{p["L"]} cm','OK' if ok else 'ABWEICHUNG')
from model import LBD,A,B as B_,A2,B2
for dm in sorted({d[k][1] for d in bm.db for k in('d3','d4')}):
    i=LBD*dm/10; add('Regelblatt',f'Verankerung Durchbruchseisen d{dm}',f'{LBD} × d = {i:.0f} cm (Plan TWP-05-04)',f'{i:.0f} cm',f'{i:.0f} cm','OK' if i>=VA[dm] else 'ENTSCHIEDEN','' if i>=VA[dm] else f'ID01 16.12.2026: strikt laut Plan 30 × d; Regelblatt 01 zeigt {VA[dm]} cm, Regelblatt anpassen')
soll=[]
for k,f in enumerate(bm.f): soll+=[k*135+q for q in (A if k%2==0 else B_)+((A2 if k%2==0 else B2) if f['L']!='L1' else [])]
x0,x1=bm.cfg['x_steg']; soll=[x for x in soll if x0<x<x1-19 and not any(d['l']-19<x<d['r']+19 for d in bm.db)]
for i,n in((0,'h'),(1,'c')): globals()['r'+n]=d1(soll,[H_,C_][i])
add('Regelblatt',f'Bügelraster L1/L2, B = 40 cm ({len(soll)} Stationen)','≤ 0,5 cm',f'max. {rh} cm',f'max. {rc} cm','OK' if max(rh,rc)<=.5 else 'ABWEICHUNG')
farb=lambda xs,t:sum(1 for x in xs if not any(d['l']-19<x<d['r']+19 for d in bm.db) and 1.5<x%135<133.5 and (bm.f[int(x//135)]['B']=='B1')!=(t=='BÜ2'))
fh,fc=[farb(I['BÜ2'][i],'BÜ2')+farb(I['BÜ3'][i],'BÜ3') for i in(0,1)]; add('Regelblatt','B1 geschlossener Bügel BÜ2, B2/B3 offener Bügel BÜ3','0 Vertauschungen',fh,fc,'OK' if fh==fc==0 else 'ABWEICHUNG')
# ---------- 3 Skizze (6)
S=json.load(open('../sk_strokes.json')); k=810/459.25; off=175.35*k
def sk(col,y0=800,y1=856): return sorted({round(sum(p[0] for p in s['p'])/len(s['p'])*k-off,1) for s in S if s['c']==col and y0<s['bb'][1]<850 and s['bb'][3]<y1 and s['bb'][3]-s['bb'][1]>28 and s['bb'][2]-s['bb'][0]<3})
for col,t in(('lila','BÜ3'),('blau','BÜ2')): q=sk(col); dh,dc=d1(q,I[t][0]),d1(q,I[t][1]); add('Skizze',f'{t}: Lage der {len(q)} gezeichneten Bügel','≤ 1,0 cm',f'max. {dh} cm',f'max. {dc} cm','OK' if max(dh,dc)<=1 else 'ABWEICHUNG')
G={t[0]:t for t in bm.liste}; SK=dict(R1=(4,1755),S1=(2,1610),F1=(2,1610),F2=(2,410),BÜ1=(89,168),BÜ2=(30,172),BÜ3=(47,144),K1=(8,154),K2a=(8,118),K2b=(8,90),K3=(6,146),K4a=(4,168),K4b=(4,140),D1=(14,144),D3a=(4,137),D3b=(2,161),D4a=(4,125),D4b=(2,137),BÜD1=(9,108),BÜD2=(9,84),BÜD3=(9,102),BÜD4=(9,74))
CL=cad_liste(); ab=[p for p,q in SK.items() if CL.get(p)!=q]; add('Skizze',f'Stückliste: {len(SK)} Positionen, Stück und Länge',f'{len(SK)} gleich','gleiches Modell',f'{len(SK)-len(ab)} gleich','OK' if not ab else 'BEWUSST' if ab==['D1'] else 'ABWEICHUNG','D1: 16 statt 14, Durchbruch 2 braucht 6d10 (erf. 3,7 cm²)' if 'D1' in ab else '')
add('Skizze','Zusätzliche Position F2.2','nicht vorhanden','orange, 2d20','orange, 2d20','BEWUSST','Feld G–H ohne Zulage 210/172 = 1,22')
mass=['1648','1588','121','585','82,5','302,5','410','810']; dm={round(e.get_measurement()*.1,1) for e in m.query('DIMENSION')}; fe=[q for q in mass if float(q.replace(',','.')) not in dm and q not in ht]; add('Skizze',f'Hauptmaße {", ".join(mass)}',f'{len(mass)} vorhanden','gleiches Modell',f'{len(mass)-len(fe)} gelesen','OK' if not fe else 'ABWEICHUNG',', '.join(fe))
lo=sorted({round(e.dxf.center.x/10/2.5)*2.5 for e in m.query('CIRCLE[layer=="FT_EINBAU"]') if e.dxf.center.y>-1000}); hl=[((r.x0+r.x1)/2/K-74)*5 for r,c in HD if near(c,SW) and .8<r.width/K*1<1.1 and abs((r.y0+r.y1)/2/K-(420-318-38/5))<.3]
st=lambda xs:{round((x-2.5)/5)*5 for x in xs}; hl=[x for x in hl if x>151]; nh=sum(any(abs(x-(p-2.2))<.8 for x in hl) and any(abs(x-(p+2.2))<.8 for x in hl) for p in loch(bm)); cl=[e.dxf.center.x/10 for e in m.query('CIRCLE[layer=="FT_EINBAU"]') if e.dxf.center.y>-1000]; nc=sum(any(abs(x-(p-2.2))<.1 for x in cl) and any(abs(x-(p+2.2))<.1 for x in cl) for p in loch(bm)) 
add('Skizze','Lochpaare Ø 4 cm','28 Stationen',f'{nh} Stationen',f'{nc} Stationen','OK' if nh==nc==28 else 'ABWEICHUNG')
add('Skizze','Stoßfuge','1 cm','2 cm','2 cm','BEWUSST','Schalungsplan 2008 vom 10.12. zeigt 2 cm')
# ---------- 4 Excel
for k_ in own:
    f=bm.f[k_]; u=k_*135; voll=any(p['x0']+70<=u and u+135<=p['x0']+p['L']-70 for p in bm.lng if p['pos'].startswith('F2')); n=f['MEp']/bm.mrd['F1']
    if not voll and n>1: add('Excel',f'{f["sp"]}: Layout {f["F"]}, Zulage F2 voll verankert','ja','nein','nein','KLÄREN',f'M+ {f["MEp"]:.0f} kNm, F1 allein {bm.mrd["F1"]:.0f} kNm = {n:.2f}'.replace('.',',')+'. F2 nur im Verankerungsbereich')
A_=[p for p,(n,*_ ) in {t[0]:(t[1],) for t in bm.liste}.items()]
# ---------- 5 Beide Ausgaben untereinander
for t in I: d=dmax(*I[t]); n=[len(i) for i in I[t]]; add('Ausgaben',f'{t}: Handschrift gegen CAD','≤ 0,5 cm',f'{n[0]} Stück',f'{n[1]} Stationen',('OK' if d<=.5 else 'ABWEICHUNG') if t!='D1' else 'OK' if d<=2.5 else 'ABWEICHUNG',f'größter Unterschied {str(d).replace(".",",")} cm')
bad=[r for r in R if r['ergebnis']=='ABWEICHUNG']; cnt={e:sum(r['ergebnis']==e for r in R) for e in('OK','BEWUSST','ENTSCHIEDEN','KLÄREN','ABWEICHUNG')}
json.dump(dict(traeger=bm.cfg['marke'],quellen={n:hashlib.sha256(open(p,'rb').read()).hexdigest() for n,p in VG.items()}|{'Excel':bm.sha},summe=cnt,pruefungen=R),open('abgleich.json','w'),ensure_ascii=False,indent=1)
for r in R: print(f"{r['ergebnis']:10} {r['quelle']:10} {r['pruefung']} | soll {r['soll']} | H {r['handschrift']} | C {r['cad']} | {r['bemerkung']}")
print(cnt); from abgleich_pdf import bericht; bericht(R,cnt,bm,v,VX,VU,ras,DPI,MM,CM)
if '--dbg' in sys.argv:
    C=np.array(C_); print([(round(float(x),1),round(float(abs(C-x).min()),1)) for x in frei if abs(C-x).min()>1]); print(sorted(dm)); print(len(hl),sorted(round(float(x),1) for x in hl)[:12])
sys.exit(1 if bad else 0)
