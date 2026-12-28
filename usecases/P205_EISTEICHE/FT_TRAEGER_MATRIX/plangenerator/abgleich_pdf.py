"""Abgleichbericht A3: Deckbilder Vorgabe (grau) gegen CAD-Ausgabe (rot) und Pruftabelle."""
import io,numpy as np,pymupdf
from PIL import Image
FB={'OK':'#0b6e2e','BEWUSST':'#1c4e9c','ENTSCHIEDEN':'#5a3d9a','KLÄREN':'#b36b00','ABWEICHUNG':'#b3261e'}
def deck(soll,ist,y0s,y0i,x0s,x0i,CM,ob,un):
    """beide Streifen auf gleichen Nullpunkt (Achse F, Unterkante FT) legen; Masse in cm"""
    def cut(a,x,y): return a[int(y-ob*CM):int(y+un*CM),int(x-40*CM):int(x+1800*CM)]
    s=cut(soll,x0s,y0s).min(2); i=cut(ist,x0i,y0i).min(2); h=min(s.shape[0],i.shape[0]); w=min(s.shape[1],i.shape[1]); s,i=s[:h,:w],i[:h,:w]
    ds=np.clip((255-s)/255*1.3,0,1); di=np.clip((255-i)/255*1.3,0,1); di=np.where(i>215,0,di); ds=np.where(s>200,0,ds)
    o=np.full((h,w,3),255.); o-=ds[:,:,None]*np.array([95,95,95]); o=o*(1-di[:,:,None]*.75)+di[:,:,None]*.75*np.array([215,30,30])
    b=io.BytesIO(); Image.fromarray(o.clip(0,255).astype('uint8')).save(b,'PNG'); return b.getvalue(),w,h
def bericht(R,cnt,bm,v,VX,VU,ras,DPI,MM,CM):
    c=ras('cad.pdf'); s=ras('../skizze6.pdf'); hd=ras('hand.pdf'); cx=74*MM; cy=lambda py:(420-py)*MM; k=DPI/72
    sx=175.35*k; dk=(s[:,int(sx+400*CM):int(sx+1500*CM)].min(2)<110).mean(1); sy=[y for y in range(int(840*k),int(860*k)) if dk[y]>.6][-1]-2
    sch=(s[:,int(sx+400*CM):int(sx+1500*CM)].min(2)<110).mean(1); sy1=[y for y in range(int(265*k),int(295*k)) if sch[y]>.6][-1]-2
    vy1=[y for y in range(1400,1520) if (v[y,int(VX+400*CM):int(VX+1500*CM)].max(1)<90).mean()>.6][-1]-1
    B=[('Schalung: Vorlage 01 (grau) und CAD-Ausgabe (rot)',deck(v,c,vy1,cy(318),VX,cx,CM,60,8)),('Schalung: Skizze (6) (grau) und CAD-Ausgabe (rot)',deck(s,c,sy1,cy(318),sx,cx,CM,60,8)),
       ('Bügel: Vorlage 01 (grau) und CAD-Ausgabe (rot)',deck(v,c,VU,cy(164),VX,cx,CM,72,8)),('Bügel: Skizze (6) (grau) und CAD-Ausgabe (rot)',deck(s,c,sy,cy(164),sx,cx,CM,72,8)),
       ('Bügel: Handschrift-Ausgabe (grau) und CAD-Ausgabe (rot)',deck(hd,c,cy(164),cy(164),cx,cx,CM,72,8))]
    d=pymupdf.open(); W,H=1190.55,841.89; p=d.new_page(width=W,height=H)
    zeile=''.join(f'<tr><td>{r["quelle"]}</td><td>{r["pruefung"]}</td><td>{r["soll"]}</td><td>{r["handschrift"]}</td><td>{r["cad"]}</td><td style="color:{FB[r["ergebnis"]]}"><b>{r["ergebnis"]}</b></td><td>{r["bemerkung"]}</td></tr>'.replace(',0 cm',' cm') for r in R)
    css='*{font-family:sans-serif;font-size:9.5px;color:#111}h1{font-size:18px;margin:0 0 4px}table{border-collapse:collapse;width:100%}td,th{border-bottom:.5px solid #bbb;padding:3px 6px;text-align:left;vertical-align:top}th{background-color:#eee}'
    p.insert_htmlbox(pymupdf.Rect(34,28,W-34,H-28),f'<h1>Abgleich mit den Vorgaben: {bm.cfg["marke"]}, Entwurf P6</h1><p>Quellen: Skizze (6), Regelblatt 01, Vorlage 01, Excel S2a-R (SHA-256 {bm.sha[:12]}…). Ergebnis: {cnt["OK"]} stimmen, {cnt["BEWUSST"]} bewusst anders, {cnt["ENTSCHIEDEN"]} von ID01 entschieden, {cnt["KLÄREN"]} zu klären, {cnt["ABWEICHUNG"]} unerklärte Abweichungen. Automatischer Selbsttest, keine technische Freigabe.</p><table><tr><th>Quelle</th><th>Prüfung</th><th>Vorgabe</th><th>Handschrift</th><th>CAD</th><th>Ergebnis</th><th>Bemerkung</th></tr>{zeile}</table>',css=css)
    p=d.new_page(width=W,height=H); y=30; p.insert_htmlbox(pymupdf.Rect(34,y,W-34,y+44),'<h1>Deckbilder</h1><p>Nullpunkt ist jeweils Achse F und Unterkante Fertigteil. Alle Streifen im gleichen Maßstab. Grau ohne Rot: nur in der Vorgabe. Rot ohne Grau: nur in der Ausgabe.</p>',css=css); y=84
    for t,(png,w,h) in B:
        p.insert_htmlbox(pymupdf.Rect(34,y,W-34,y+16),f'<b>{t}</b>',css=css); ww=W-68; hh=ww*h/w; p.insert_image(pymupdf.Rect(34,y+16,34+ww,y+16+hh),stream=png); y+=hh+34
    d.save('abgleich.pdf',garbage=4,deflate=True); print('Seiten',len(d),'letzte y',round(y))
