"""Traegermodell: liest FT-Matrix (Excel, nur Cachewerte) + Traegerkonfiguration und leitet Bewehrung aus Regelblatt 01 ab. Einheiten: cm, mm bei d."""
from __future__ import annotations
import math, openpyxl, hashlib
from dataclasses import dataclass, field
from openpyxl.utils import get_column_letter as CL, column_index_from_string as CI
# Regelblatt 01 (B=40 cm): Stationen je 135er-Feld, gemessen aus 300-dpi-Plan, gerundet 0,5 cm
A=[7.5,20,37.5,57.5,77.5,97.5,117.5,135]; B=[17.5,37.5,57.5,77.5,97.5,115,127.5]          # L1, erstes / zweites Feld eines 270er-Paars
A2=[14,27.5,47.5,67.5,87.5,107.5,127.5]; B2=[7.5,27.5,47.5,67.5,87.5,107.5,121]             # Zusatz L2/L3
KG={8:.395,10:.617,12:.888,14:1.208,16:1.578,20:2.466,26:4.168}
# Vorgaben ID01 16.12.2026 (v0.6): Verankerung strikt laut Plan TWP-05-04, Dorn i.d.R. d26, d30 nur bei nicht nachweisbarer Druckstrebe, Vergussfuge BT04/BT04a 24 cm
LBD=30                                                                                       # Durchbruch Pos.3/4: 30 x d je Seite (d16 = 48 cm), Achse 10 cm neben Oeffnung
LBD_K1_OBEN,LBD_K1_UNTEN,LBD_K3=30,15,25                                                     # Konsole Pos.1 oben/unten, Pos.3 (x d)
DORN_REGEL,DORN_ERHOEHT=26,30                                                                # mm
BI_SOLL={'BT04':24,'BT04a':24}                                                               # cm, Schalungsplaene 10.12.2026 + Excel MRd Z14
def dorn_d(cfg:dict)->int:
    """Dorn: d26; d30 nur wenn cfg['druckstrebe_ok'] ausdruecklich False (Nachweis nicht erbracht)."""
    return DORN_ERHOEHT if cfg.get('druckstrebe_ok',True) is False else DORN_REGEL
def area(n:int,d:int)->float: return n*math.pi*d*d/400
def bars(s:str)->tuple[int,int]: n,d=str(s).split('/')[0].split('d'); return int(n),int(d)
@dataclass
class Beam:
    cfg:dict; f:list=field(default_factory=list); mrd:dict=field(default_factory=dict); sha:str=''
    st:dict=field(default_factory=dict); dorn:int=DORN_REGEL; db:list=field(default_factory=list); lng:list=field(default_factory=list); liste:list=field(default_factory=list); chk:list=field(default_factory=list); note:list=field(default_factory=list)
def load(path:str,cfg:dict)->Beam:
    bm=Beam(cfg); bm.sha=hashlib.sha256(open(path,'rb').read()).hexdigest()
    wb=openpyxl.load_workbook(path,data_only=True,read_only=False); w=wb[cfg['blatt']]; m=wb['MRd']; i0=CI(cfg['spalte_feld1'])
    R=dict(x=10,achse=12,kons=15,b=16,h=17,h1=18,bd=19,hd=20,hu=21,B=27,L=30,nV=34,nF=57,S=62,nMm=66,F=68,MEm=65,MEp=71,p1=161,p2=163,p3=165,p4=167,p5=169,a1=177,a3=182,a4=184,a2=179,a5=186,eta=252,kg=112)
    for k in range(cfg['n_felder']):
        c=CL(i0+k); r={n:w[f'{c}{z}'].value for n,z in R.items()}; r['sp']=c; bm.f.append(r)
    c=cfg['mrd_spalte']; assert m[c+'9'].value==cfg['typ'],m[c+'9'].value
    bm.mrd={k:abs(m[f'{c}{z}'].value) for k,z in dict(S1=26,S2=27,F1=31,F2=32,F3=33).items()}; bm.mrd.update(c=m[c+'15'].value,dbue=m[c+'16'].value,bi=m[c+'14'].value,S1t=m[c+'105'].value,R1t=m[c+'104'].value,F1t=m[c+'145'].value,F2t=m[c+'154'].value,F3t=m[c+'163'].value)
    derive(bm); return bm
def stations(bm:Beam)->None:
    """Regelblatt -> Buegelstationen; Durchbrueche verdraengen Regelbuegel."""
    cf=bm.cfg; x0,x1=cf['x_steg']; S={'BÜ1':[],'BÜ2':[],'BÜ3':[],'D1':[],'BÜD':[]}
    for k,f in enumerate(bm.f):
        a=k*135; erst=(k%2==0); base=A if erst else B; add=A2 if erst else B2
        xs=[a+v for v in base]+([a+v for v in add] if f['L']in('L2','L3') else [])
        typ='BÜ2' if f['B']=='B1' or (f['L']=='L3' and f['B']=='B2') else 'BÜ3'
        for x in xs:
            t=typ
            if x==a+135 and typ=='BÜ3' and k+1<len(bm.f) and bm.f[k+1]['B']=='B1': t='BÜ2'
            if x0<x<x1-1.5-cf.get('rand_re',0): S[t].append(x)
    for d in bm.db:
        l,r=d['l'],d['r']; n=d['n1']//2                                                   # 2-schnittig, n/2 Buegel je Seite
        d['bued']=[x for t in('BÜ2','BÜ3') for x in S[t] if l<x<r]
        weg=(lambda x:l<x<r or any(abs(x-y)<.1 for y in(l-17.5,l-7.5,r+7.5,r+17.5)))
        for t in('BÜ2','BÜ3'): S[t]=[x for x in S[t] if not weg(x)]
        d['d1']=sorted([l-17.5,r+17.5]+[l-7.5]*(n-1)+[r+7.5]*(n-1)); S['D1']+=d['d1']; S['BÜD']+=d['bued']
        S['BÜ1']+=[l-12,l-3,r+3,r+12]
    S['BÜ1']+=S['BÜ2']+S['BÜ3']
    for t in S: S[t].sort()
    bm.st=S
def laengs(bm:Beam)->None:
    cf=bm.cfg; L=[]
    for p in cf['laengs']: L.append(dict(p))
    bm.lng=L
def derive(bm:Beam)->None:
    cf=bm.cfg
    for k,f in enumerate(bm.f):
        if f['bd']:
            xm=k*135+67.5; e=cf['d34'][f['sp']]
            bm.db.append(dict(k=k+1,sp=f['sp'],l=xm-f['bd']/2,r=xm+f['bd']/2,b=f['bd'],h=f['hd'],hu=f['hu'],L=f['L'],n1=bars(f['p1'])[0],p=[f[q] for q in('p1','p2','p3','p4','p5')],f=f,d3=e['d3'],d4=e['d4'],d4form=e.get('form','-'),eta=f['eta']))
    bm.dorn=dorn_d(cf); stations(bm); laengs(bm); stueck(bm); check(bm)
def stueck(bm:Beam)->None:
    cf=bm.cfg; g=bm.f[1]; hFT=g['h']-g['h1']; S=bm.st; T=[]
    b1,h1=g['b']-8,hFT-8; b2,h2=18,g['h']-7
    add=lambda pos,n,d,form,L,erg=False:T.append([pos,n,d,form,round(L),n*round(L)/100,round(n*round(L)/100*KG[d],1),erg])
    for p in bm.lng: add(p['pos'],p['n'],p['d'],'-',p['L'],p.get('erg',False))
    add('BÜ1',len(S['BÜ1']),10,f'{b1}/{h1}',2*(b1+h1)+20); add('BÜ2',len(S['BÜ2']),10,f'{b2}/{h2}',2*(b2+h2)+20); add('BÜ3',len(S['BÜ3']),10,f'{b2}/{h2}',b2+2*h2+10)
    for pos,n,d,form,L in(('K1',8,16,'83/12/59',154),('K2a',8,10,'32/17',118),('K2b',8,10,'18/17',90),('K3',6,10,'61/24/61',146),('K4a',4,10,'32/42',168),('K4b',4,10,'18/42',140)): add(pos,n,d,form,L)
    add('D1',len(S['D1']),10,f'{b2}/{h2}',b2+2*h2+10)
    for key,pos in(('d3','D3'),('d4','D4')):
        gr={}
        for d in bm.db: n,dm=d[key]; gr.setdefault((dm,d['d4form'] if key=='d4' else '-',d['b']),[0])[0]+=n
        for j,((dm,fo,b),(n,)) in enumerate(sorted(gr.items())): add(pos+'ab'[j],n,dm,fo,b+20+2*LBD*dm/10)
    nb=len(S['BÜD']); d=bm.db[0]; ho=hFT-d['h']-d['hu']
    add('BÜD1',nb,10,f'{b1}/{ho-7}',2*(b1+ho-7)+20); add('BÜD2',nb,10,f'{b2}/{ho+9}',b2+2*(ho+9)+10); add('BÜD3',nb,10,f'{b1}/{d["hu"]-7}',2*(b1+d['hu']-7)+20); add('BÜD4',nb,10,f'{b2}/{d["hu"]-7}',2*(b2+d['hu']-7)+20)
    bm.liste=T
def check(bm:Beam)->None:
    C=bm.chk; f=bm.f; cf=bm.cfg; own=f[1:13]
    soll=BI_SOLL.get(cf['typ'])
    if soll: C.append((f'VERGUSSFUGE bi {cf["typ"]}',f'SOLL {soll} / EXCEL {bm.mrd["bi"]} cm',float(bm.mrd['bi'])/soll if bm.mrd['bi'] else 9.99,1.0))
    F2=[(p['x0'],p['x0']+p['L']) for p in bm.lng if p['pos'].startswith('F2')]
    for nm,ks in(('FELD F-G',range(1,6)),('FELD G-H',range(6,12))):
        M=max(f[k]['MEp'] for k in ks); k=max(ks,key=lambda q:f[q]['MEp']); ok=any(a<=k*135+67.5<=b for a,b in F2); C.append((f'{nm}: M+ {M:.0f} kNm',f'{"F1+F2" if ok else "F1"}: {bm.mrd["F2" if ok else "F1"]:.0f} kNm',M/bm.mrd['F2' if ok else 'F1'],1.0))
    for nm,ks in(('STÜTZE G',(5,6)),('STÜTZE H',(11,12))):
        M=max(abs(f[k]['MEm']) for k in ks); C.append((f'{nm}: M- {M:.0f} kNm',f'S1+R1: {bm.mrd["S1"]:.0f} kNm',M/bm.mrd['S1'],1.05))
    q=max(own,key=lambda r:r['nV']); C.append((f'QUERKRAFT, {q["sp"]}',f'LAYOUT {q["L"]}',q['nV'],1.05))
    q=max(own,key=lambda r:r['nF']); C.append((f'SCHUBFUGE, {q["sp"]}',f'LAYOUT {q["L"]}',q['nF'],1.05))
    for i,d in enumerate(bm.db,1):
        g=d['f']; nb=len(d['bued']); v=lambda e,a:(e,a,e/a)
        for nm,(e,a,n),u in((f'DB{i} D1 AUFHÄNGUNG',v(g['a1'],area(d['n1'],10)),'cm2'),(f'DB{i} BÜD1+2 OBEN',v(g['a2'],area(4*nb,10)/d['b']*100),'cm2/m'),(f'DB{i} D3+S1 OBEN',v(g['a3'],area(*d['d3'])+area(*bars(bm.mrd['S1t']))),'cm2'),(f'DB{i} D4 UNTEN',v(g['a4'],area(*d['d4'])),'cm2'),(f'DB{i} BÜD3+4 UNTEN',v(g['a5'],area(4*nb,10)/d['b']*100),'cm2/m')):
            C.append((f'{nm}',f'ERF {e:.1f} / VORH {a:.1f} {u}'.replace('.',','),n,1.0))
