"""F1/F2 re-attack: bad input probes against v0.3. Classify: REJECT(ModelError) / RAW(other exception) / ACCEPT(+result)."""
import sys, math, copy, json
sys.path.insert(0, "/home/claude/review_n5/fem2d-nexus/scripts")
import fem2d
L=6000.0
def base():
    return {"nodes":[{"id":"A","x":0,"y":0},{"id":"B","x":L,"y":0}],
     "materials":{"S":{"E":210000.0,"alpha":1.2e-5}},"sections":{"P":{"A":5380.0,"I":8.356e7,"h":300.0}},
     "elements":[{"id":"E1","i":"A","j":"B","mat":"S","sec":"P","release":[]}],
     "supports":[{"node":"A","dofs":["u","v"]},{"node":"B","dofs":["v"]}],
     "load_cases":{"G":{"member":[{"el":"E1","type":"dist","q1":-10.0}],"nodal":[]}}}
def go(tag, mut, expect=None):
    d=base(); mut(d)
    try:
        r=fem2d.run(d)["cases"]
        c=list(r.values())[0]
        out=f"ACCEPT RA={c['nodes']['A']['R'][1]:.6g} RB={c['nodes']['B']['R'][1]:.6g} Mmid={c['elements'][0]['stations'][5]['M']:.6g}"
        verdict="ACCEPT"
    except fem2d.ModelError as e: out=f"REJECT ModelError: {e}"; verdict="REJECT"
    except Exception as e: out=f"RAW {type(e).__name__}: {e}"; verdict="RAW"
    print(f"{tag:46s} {out}")
    return verdict
M=lambda d:d["load_cases"]["G"]["member"][0]
N=lambda d:d["load_cases"]["G"]["nodal"]
print("reference: expect RA=RB=30000 Mmid=4.5e7 for q=-10")
go("S1 q1 as string '-10'", lambda d:M(d).update(q1="-10"))
go("S2 q1 = NaN", lambda d:M(d).update(q1=float("nan")))
go("S3 q1 = inf", lambda d:M(d).update(q1=float("inf")))
go("S4 q1 = True (bool)", lambda d:M(d).update(q1=True))
go("S5 q1 = None", lambda d:M(d).update(q1=None))
go("S6 q1 = [1] list", lambda d:M(d).update(q1=[1.0]))
go("S7 dist a as string", lambda d:M(d).update(a="0",b=3000.0))
go("S8 E as string", lambda d:d["materials"]["S"].update(E="210000"))
go("S9 E = NaN", lambda d:d["materials"]["S"].update(E=float("nan")))
go("S10 E = inf", lambda d:d["materials"]["S"].update(E=float("inf")))
go("S11 A as string", lambda d:d["sections"]["P"].update(A="5380"))
go("S12 I = NaN", lambda d:d["sections"]["P"].update(I=float("nan")))
go("S13 h negative (no temp)", lambda d:d["sections"]["P"].update(h=-300.0))
go("S14 alpha string (no temp)", lambda d:d["materials"]["S"].update(alpha="x"))
go("S15 alpha string + temp load", lambda d:(d["materials"]["S"].update(alpha="x"),d["load_cases"]["G"]["member"].append({"el":"E1","type":"temp","dT_N":10.0})))
go("S16 node x = NaN", lambda d:d["nodes"][1].update(x=float("nan")))
go("S17 node x string", lambda d:d["nodes"][1].update(x="6000"))
go("S18 node missing y", lambda d:d["nodes"][1].pop("y"))
# point loads
go("P1 point load missing 'a' (local Py)", lambda d:d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"point","Py":-1e4}))
go("P2 point load missing 'a' (global P)", lambda d:d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"point","dir":"global_Y","P":-1e4}))
go("P3 point load a=NaN", lambda d:d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"point","Py":-1e4,"a":float("nan")}))
go("P4 point load a string", lambda d:d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"point","Py":-1e4,"a":"3000"}))
go("P5 point load Px,Py both missing (empty)", lambda d:d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"point","a":3000.0}))
go("P6 point load negative a", lambda d:d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"point","Py":-1e4,"a":-5.0}))
go("P7 point global P + Px extra key", lambda d:d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"point","dir":"global_Y","P":-1e4,"Px":1.0,"a":3000.0}))
go("P8 moment load NaN", lambda d:d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"moment","M":float("nan"),"a":3000.0}))
go("P9 dist both q1 and p1 missing value zero q1=0", lambda d:M(d).update(q1=0.0))
go("P10 dist a==b-eps tiny", lambda d:M(d).update(a=1000.0,b=1000.0+1e-300))
# supports
go("U1 unknown support key 'dof'", lambda d:d["supports"][1].update({"dof":["v"]}))
go("U2 support dofs as string 'uv'", lambda d:d["supports"][0].update(dofs="uv"))
go("U3 support dofs 'phi' as str (single)", lambda d:d["supports"][1].update(dofs="v"))
go("U4 spring k negative", lambda d:d["supports"][1].update(springs={"u":-1e6},dofs=["v"]))
go("U5 spring k string", lambda d:d["supports"][1].update(springs={"u":"1e6"}))
go("U6 spring k NaN", lambda d:d["supports"][1].update(springs={"u":float("nan")}))
go("U7 spring k=0", lambda d:d["supports"][1].update(springs={"u":0.0}))
go("U8 prescribed string", lambda d:d["supports"][1].update(prescribed={"v":"-5"}))
go("U9 prescribed NaN", lambda d:d["supports"][1].update(prescribed={"v":float("nan")}))
go("U10 prescribed on dof not in dofs (also fixes)", lambda d:d["supports"][1].update(prescribed={"v":-5.0},dofs=[]))
go("U11 angle_deg string", lambda d:d["supports"][1].update(angle_deg="30"))
go("U12 angle_deg NaN", lambda d:d["supports"][1].update(angle_deg=float("nan")))
go("U13 same node supported twice (dups)", lambda d:d["supports"].append({"node":"B","dofs":["u"]}))
go("U14 angle on spring only dof", lambda d:d["supports"][1].update(angle_deg=45.0,springs={"u":1e5}))
go("U15 spring AND rigid same dof (v)", lambda d:d["supports"][1].update(springs={"v":1e5}))
go("U16 spring and prescribed same dof, no rigid", lambda d:d["supports"][1].update(dofs=[],springs={"v":1e5},prescribed={"v":-5.0}))
# nodal loads
go("N1 nodal load unknown node", lambda d:N(d).append({"node":"Z","Fy":-100.0}))
go("N2 nodal load missing node key", lambda d:N(d).append({"Fy":-100.0}))
go("N3 nodal load Fy string", lambda d:N(d).append({"node":"B","Fy":"-100"}))
go("N4 nodal load Fy NaN", lambda d:N(d).append({"node":"B","Fy":float("nan")}))
go("N5 nodal load typo key 'FY'", lambda d:N(d).append({"node":"B","FY":-100.0}))
go("N6 nodal load Mz key", lambda d:N(d).append({"node":"B","Mz":-100.0}))
go("N7 nodal load empty (no force keys)", lambda d:N(d).append({"node":"B"}))
# combos
def combo(f):
    def m(d): d["combinations"]={"C":f}
    return m
go("C1 combo factor string", combo({"G":"1.35"}))
go("C2 combo factor NaN", combo({"G":float("nan")}))
go("C3 combo factor None", combo({"G":None}))
go("C4 combo factor negative -1.35", combo({"G":-1.35}))
go("C5 combo factor 0 (all zero => nothing)", combo({"G":0.0}))
go("C6 combo name collides with load case", lambda d:d.update(combinations={"G":{"G":2.0}}))
go("C7 combos not dict (list)", lambda d:d.update(combinations=[["G",1.0]]))
go("C8 combo factor bool True", combo({"G":True}))
# structural
go("E1 duplicate element ids", lambda d:(d["elements"].append(copy.deepcopy(d["elements"][0])),))
go("E2 two elements A-B (parallel) ", lambda d:d["elements"].append({"id":"E2","i":"A","j":"B","mat":"S","sec":"P","release":[]}))
go("E3 release dup entries", lambda d:d["elements"][0].update(release=["phi_i","phi_i"]))
go("E4 element i==j", lambda d:d["elements"][0].update(j="A"))
go("E5 node ids int vs str mismatch (1 vs '1')", lambda d:d["elements"][0].update(i=0))
go("E6 load case empty dict", lambda d:d["load_cases"].update(G={}))
go("E7 no load cases", lambda d:d.update(load_cases={}))
go("E8 member el missing key", lambda d:M(d).pop("el"))
go("E9 stations list unhashable id", lambda d:d["nodes"][0].update(id=["A"]))
go("E10 materials E negative", lambda d:d["materials"]["S"].update(E=-1.0))
go("E11 load key typo 'q' (F1)", lambda d:(M(d).pop("q1"),M(d).update(q=-10.0)))
go("E12 dir 'local' (internal tag)", lambda d:M(d).update(dir="local"))
go("E13 dir None", lambda d:M(d).update(dir=None))
go("E14 basis unknown", lambda d:M(d).update(dir="global_Y",basis="proj"))
go("E15 type with different case 'Dist'", lambda d:M(d).update(type="Dist"))
go("E16 type unhashable list", lambda d:M(d).update(type=["dist"]))
