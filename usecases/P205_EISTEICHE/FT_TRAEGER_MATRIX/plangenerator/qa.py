"""Ruecklese-QA: DXF neu oeffnen, Modellmasse und Stueckzahlen gegen Traegermodell, Skizze (6) und PDF pruefen."""
import ezdxf,json,pickle,pymupdf,sys,hashlib
from collections import Counter
bm=pickle.load(open('/tmp/bm.pkl','rb')); d=ezdxf.readfile('cad.dxf'); m=d.modelspace(); R=[]
def c(n,i,s,tol=.6): ok=abs(i-s)<=tol if isinstance(s,(int,float)) else i==s; R.append(dict(pruefung=n,ist=i,soll=s,ok=bool(ok)))
au=d.audit(); c('DXF-Audit Fehler',len(au.errors),0,0)
W={'SCHALUNG':0,'LAENGS':-6000,'BUEGEL':-12000}
inv=lambda e,y:y-200<min(p[1] for p in e.get_points('xy'))<y+1200
K=[e for e in m.query('LWPOLYLINE[layer=="FT_KONTUR"]')]
um=[e for e in K if len(e)==8]; X=[p[0] for p in um[0].get_points('xy')]; Y=[p[1] for p in um[0].get_points('xy')]
c('FT-Länge mm',max(X)-min(X),16480); c('FT-Spitze links ab F mm',min(X),1210); c('FT-Höhe mm',max(Y)-min(Y),500)
c('Trägerumrisse',len(um),3,0); c('DB-Konturen Längsansichten',sum(len(e)==4 and abs(e.get_points('xy')[1][0]-e.get_points('xy')[0][0]-450)<1 and e.get_points('xy')[0][1]>-12500 for e in K),9,0)
c('Lochkreise Schalung',sum(e.dxf.center.y>-1000 for e in m.query('CIRCLE[layer=="FT_EINBAU"]')),56,0)
def st(l,h): 
    s=set()
    for e in m.query(f'LWPOLYLINE[layer=="FT_{l}"]'):
        p=e.get_points('xy')
        if len(p)==2 and abs(p[0][0]-p[1][0])<.1 and -12100<p[0][1]<-11000 and abs(abs(p[1][1]-p[0][1])-h)<1: s.add(round(p[0][0]/10,1))
    return s
G={t[0]:t for t in bm.liste}
c('BÜ1 gezeichnet = Stückliste',len(st('BUE1',420)),G['BÜ1'][1],0); c('BÜ2',len(st('BUE2',580)),G['BÜ2'][1],0); c('BÜ3',len(st('BUE3',580)),G['BÜ3'][1],0); c('D1',len(st('DB_EISEN',580)),G['D1'][1],0)
c('Stückliste Skizze ohne Zusatz [kg]',round(sum(t[6] for t in bm.liste)-20.2-G['D1'][6]+12.4,1),546.7,.11)
S=json.load(open('../sk_strokes.json')); k=810/459.25
def sk(col): return sorted({round(sum(p[0] for p in s['p'])/len(s['p'])*k-175.35*k,1) for s in S if s['c']==col and 800<s['bb'][1]<850 and s['bb'][3]<856 and s['bb'][3]-s['bb'][1]>28 and s['bb'][2]-s['bb'][0]<3})
for col,t in(('lila','BÜ3'),('blau','BÜ2')):
    a=sk(col); dmax=max(min(abs(x-y) for y in bm.st[t]) for x in a); c(f'{t}: größte Abweichung zur Skizze [cm]',round(dmax,1),0,1.0)
for f in('cad.pdf','hand.pdf'):
    p=pymupdf.open(f)[0]; c(f'{f} Breite mm',round(p.rect.width/72*25.4,1),594.0,.4); c(f'{f} Höhe mm',round(p.rect.height/72*25.4,1),420.0,.4); c(f'{f} Rasterbilder',len(p.get_images()),0,0)
ax=[]
for q in pymupdf.open('cad.pdf')[0].get_drawings():
    r=q['rect']; col=q.get('color') or q.get('fill')
    if col and col[0]>.9 and col[1]<.1 and r.height>200 and r.width<2: ax.append(round(r.x0/72*25.4,2))
ax=sorted(set(ax)); c('PDF: F–G bei 1:50 [mm]',round(ax[1]-ax[0],2) if len(ax)>1 else None,162.0,.1)
dm=Counter(round(e.get_measurement()*.1,1) for e in m.query('DIMENSION')); c('Maß 1648 vorhanden',dm.get(1648.0,0)>0,True)
json.dump(dict(status='VORABZUG',quelle_sha256=bm.sha,alle_ok=all(r['ok'] for r in R),pruefungen=R),open('qa.json','w'),ensure_ascii=False,indent=1,default=float); [print('OK ' if r['ok'] else 'XX ',r['pruefung'],r['ist'],'/',r['soll']) for r in R]
