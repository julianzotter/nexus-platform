import warnings,sys,pickle; warnings.filterwarnings('ignore')
from model import load; from scene import build,LAY,z; from cfg_4OG_2_003 import CFG; import out_hand
META=dict(index='P6',datum='27.12.2026',titel='P205 FT-Träger BT/4OG/2/003, Schalung und Bewehrung, Vorabzug P6',
 offen=['1  KONSOLE LINKS: PUNKTSYMMETRIE BESTÄTIGEN','2  S1 IN DB-NACHWEIS ANGERECHNET (POS. 3)','3  F2 / F2.2 IN AK, AN, AT: ZUGKRAFTDECKUNG','4  BT04/B3/L1: BÜGEL 20 ODER 30 cm (VRd)','5  BETON, STAHL, EXPOSITION, PLAN-NR.','6  DB1 POS. 4: 3,7 cm2 BEI GEWÄHLTER STEIFIGKEIT (Z. 231)','7  DORN d26: DRUCKSTREBE NACHWEISEN, SONST d30'],
 delta=['F2.2 ERGÄNZT: OHNE ZULAGE FELD G-H 210/172 = 1,22','D1 = 16 STATT 14: DB2 BRAUCHT 6d10 (ERF 3,7 cm2)','STOSSFUGE 2 cm LAUT SCHALPLAN, SKIZZE 1 cm','S2 / F3 AUS EXCEL NICHT NÖTIG: S1 0,97 / F2 1,00','ID01 16.12.: VERANKERUNG 30xd (d16 = 48), FUGE bi = 24 cm'])
S=dict()
def fmt(i):
    """Masstext aus Papierstrecke und Massstab der Ansicht zurueckgerechnet (cm)."""
    s=S[i['v']].s; v=(i['b']-i['a'])*s/10; return z(round(v*2)/2)
if __name__=='__main__':
    try: bm=pickle.load(open('/tmp/bm.pkl','rb')) if '--cache' in sys.argv else None
    except Exception: bm=None
    if bm is None:
        if '--dorn30' in sys.argv: CFG['druckstrebe_ok']=False                              # Druckstrebe nicht nachweisbar -> d30
        bm=load(next((a.split('=')[1] for a in sys.argv if a.startswith('--excel=')),'/home/claude/p205/S2aR.xlsx'),CFG); pickle.dump(bm,open('/tmp/bm.pkl','wb'))
    sc=build(bm,META); S.update(sc.views); print(len(sc.it),{k:len(v) for k,v in bm.st.items()},round(sum(t[6] for t in bm.liste),1))
    stil=next((a.split('=')[1] for a in sys.argv if a.startswith('--stil=')),'beide')          # hand | cad | beide, ein Modell
    if stil!='cad': out_hand.render(sc,'../glyph_raw.pkl','hand.pdf',fmt,LAY,META)
    if stil!='hand': import out_dxf; out_dxf.write(sc,'cad.dxf','cad.pdf',fmt,LAY,META)
    if stil=='beide':                                                                        # Pflichtpruefung nach jedem Lauf
        import subprocess; q=[subprocess.run([sys.executable,p]).returncode for p in('qa.py','abgleich.py')]; sys.exit(max(q))
