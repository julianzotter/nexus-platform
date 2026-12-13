import sys, copy
sys.path.insert(0,"/home/claude/review_n7/fem2d-nexus/scripts")
import fem2d, rfem_mapping as rm
from rfem_mapping import Axes, tau, model_from_rfem
def rmodel():
    return {"nodes":[{"id":"A","X":0.0,"Z":0.0},{"id":"B","X":6.0,"Z":0.0}],
     "materials":{"S":{"E":2.1e8,"alpha":1.2e-5}},"sections":{"P":{"A":5.38e-3,"I":8.356e-5,"h":0.3}},
     "elements":[{"id":"E1","i":"A","j":"B","mat":"S","sec":"P"}],
     "supports":[{"node":"A","dofs":["uX","uZ"]},{"node":"B","dofs":["uZ"]}],
     "load_cases":{"G":{"member":[{"el":"E1","type":"dist","dir":"Z","q1":10.0}]}}}
def go(tag, mut, ax=Axes()):
    d=rmodel(); mut(d)
    try:
        m=model_from_rfem(d,ax); r=fem2d.run(m)["cases"]["G"]
        print(f"{tag:45s} ACCEPT RA={r['nodes']['A']['R'][1]:.6g} Mmid={r['elements'][0]['stations'][5]['M']:.6g}")
    except fem2d.ModelError as e: print(f"{tag:45s} REJECT ModelError: {e}")
    except ValueError as e: print(f"{tag:45s} REJECT ValueError: {e}")
    except Exception as e: print(f"{tag:45s} RAW {type(e).__name__}: {e}")
M=lambda d:d["load_cases"]["G"]["member"][0]
go("ref",lambda d:None)
go("M1 dir X",lambda d:M(d).update(dir="X"))
go("M2 dir Zz",lambda d:M(d).update(dir="Zz"))
go("M3 dir missing",lambda d:M(d).pop("dir"))
go("M4 type point w/ a",lambda d:M(d).update(type="point",a=1.0))
go("M5 type missing, a only",lambda d:(M(d).pop("type"),M(d).update(a=1.0)))
go("M6 a without b",lambda d:M(d).update(a=1.0))
go("M7 b without a",lambda d:M(d).update(b=3.0))
go("M8 q1 missing",lambda d:M(d).pop("q1"))
go("M9 q1 NaN",lambda d:M(d).update(q1=float('nan')))
go("M10 q1 string",lambda d:M(d).update(q1="10"))
go("M11 el unknown",lambda d:M(d).update(el="X"))
go("M12 h missing, temp n/a",lambda d:d["sections"]["P"].pop("h"))
go("M13 support dof unknown 'uY'",lambda d:d["supports"][0].update(dofs=["uX","uY"]))
go("M14 spring unknown dof",lambda d:d["supports"][1].update(springs={"uY":1.0}))
go("M15 prescribed unknown dof",lambda d:d["supports"][1].update(prescribed={"uY":1.0}))
go("M16 prescribed NaN",lambda d:d["supports"][1].update(prescribed={"uZ":float('nan')}))
go("M17 node X string",lambda d:d["nodes"][1].update(X="6"))
go("M18 materials E string",lambda d:d["materials"]["S"].update(E="2.1e8"))
go("M19 rm missing 'supports'",lambda d:d.pop("supports"))
go("M20 rm missing 'nodes' list is dict",lambda d:d.update(nodes={}))
go("M21 element missing 'mat'",lambda d:d["elements"][0].pop("mat"))
go("M22 rm is list of cases",lambda d:d.update(load_cases=[]))
go("M23 nodal missing node",lambda d:d["load_cases"]["G"].update(nodal=[{"PZ":1.0}]))
go("M24 nodal unknown key 'PY'",lambda d:d["load_cases"]["G"].update(nodal=[{"node":"B","PY":1.0}]))
go("M25 nodal PZ string",lambda d:d["load_cases"]["G"].update(nodal=[{"node":"B","PZ":"1"}]))
go("M26 unknown top key",lambda d:d.update(foo=1))
go("M27 support unknown key 'dof'",lambda d:d["supports"][0].update(dof=["uX"]))
go("M28 combinations bad",lambda d:d.update(combinations=[]))
go("M29 duplicate node ids",lambda d:d["nodes"].append({"id":"A","X":1.0,"Z":0.0}))
go("M30 release unknown",lambda d:d["elements"][0].update(release=["foo"]))
go("M31 ld not dict",lambda d:d["load_cases"]["G"].update(member=["x"]))
go("M32 Z up ref",lambda d:None, Axes(False,None))
print("tau near vertical (z down):")
for e in (0,1e-9,-1e-9,1e-7,-1e-7,2e-6,-2e-6,1e-5,-1e-5):
    print(e, tau((0,0),(e*4,4),Axes()), tau((0,4),(e*4,0),Axes()))
# prescribed phi sign Z up
ax=Axes(False,None)
d=rmodel(); d["supports"][0]["prescribed"]={"phiY":0.01}
print("Zup phi:", model_from_rfem(d,ax)["supports"][0], rm.nodal_from_rfem({"uX":0,"uZ":0,"phiY":0.01},ax))
print("---- silent drops in mapper")
go("S1 support typo 'prescribd' (settlement lost)",lambda d:d["supports"][1].update(prescribd={"uZ":-0.05}))
go("S2 element typo 'releases'",lambda d:d["elements"][0].update(releases=["phi_i"]))
go("S3 load typo 'basiss':'projection' on incl",lambda d:M(d).update(basiss="projection"))
go("S4 load q2 typo 'q_2' (trapezoid lost)",lambda d:M(d).update(q_2=0.0))
go("S5 support 'spring' typo",lambda d:d["supports"][1].update(spring={"uZ":1000.0}))
go("S6 element 'release' as string",lambda d:d["elements"][0].update(release="phi_i"))
