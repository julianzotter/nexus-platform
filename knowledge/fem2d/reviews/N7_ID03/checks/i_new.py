import sys, copy, json, warnings; warnings.simplefilter("ignore")
sys.path.insert(0,"/home/claude/review_n7/fem2d-nexus/scripts")
import fem2d
L=6000.0
def base():
    return {"nodes":[{"id":"A","x":0,"y":0},{"id":"B","x":L,"y":0}],
     "materials":{"S":{"E":210000.0,"alpha":1.2e-5}},"sections":{"P":{"A":5380.0,"I":8.356e7,"h":300.0}},
     "elements":[{"id":"E1","i":"A","j":"B","mat":"S","sec":"P","release":[]}],
     "supports":[{"node":"A","dofs":["u","v"]},{"node":"B","dofs":["v"]}],
     "load_cases":{"G":{"member":[{"el":"E1","type":"dist","q1":-10.0}],"nodal":[]}}}
def go(tag, mut, **kw):
    d=base(); 
    r0=mut(d)
    if r0 is not None and isinstance(r0,dict): d=r0
    try:
        r=fem2d.run(d,**kw)["cases"]; c=list(r.values())[0]
        out=f"ACCEPT RA={c['nodes']['A']['R'][1]:.6g} RB={c['nodes']['B']['R'][1]:.6g} Mmid={c['elements'][0]['stations'][len(c['elements'][0]['stations'])//2]['M']:.6g} vB={c['nodes']['B']['u'][1]:.6g} phiA={c['nodes']['A']['u'][2]:.6g}"
    except fem2d.ModelError as e: out=f"REJECT ModelError: {e}"
    except (fem2d.MechanismError,fem2d.GateError,fem2d.ReleaseError,fem2d.LoadOnReleasedDOF) as e: out=f"REJECT {type(e).__name__}: {str(e)[:100]}"
    except Exception as e: out=f"RAW {type(e).__name__}: {str(e)[:100]}"
    print(f"{tag:50s} {out}")
print("ref: RA=RB=30000 Mmid=4.5e7 vB=0 phiA=-0.0..")
go("N1 data is a list",lambda d:[1,2])
go("N2 data is None",lambda d:None) if False else None
go("N3 nodes is dict",lambda d:d.update(nodes={"A":{"x":0,"y":0}}))
go("N4 node entry is a string",lambda d:d["nodes"].append("C"))
go("N5 materials value is float",lambda d:d["materials"].update(S=210000.0))
go("N6 element typo key 'releases' (hinge lost?)",lambda d:(d["elements"][0].pop("release"),d["elements"][0].update(releases=["phi_i"])))
go("N6b same, fixed-end beam (hinge matters)",lambda d:(d["supports"].__setitem__(0,{"node":"A","dofs":["u","v","phi"]}),d["elements"][0].pop("release"),d["elements"][0].update(releases=["phi_i"])))
go("N7 element unknown key 'sec2'",lambda d:d["elements"][0].update(sec2="P"))
go("N8 temp load, material without alpha (silent 0?)",lambda d:(d["materials"]["S"].pop("alpha"),d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"temp","dT_N":50.0,"dT_M":30.0})))
go("N8b same, with fixed-fixed",lambda d:(d["materials"]["S"].pop("alpha"),d["supports"].__setitem__(0,{"node":"A","dofs":["u","v","phi"]}),d["supports"].__setitem__(1,{"node":"B","dofs":["u","v","phi"]}),d["load_cases"]["G"]["member"].__setitem__(0,{"el":"E1","type":"temp","dT_N":50.0})))
go("N9 support dofs string 'phi'",lambda d:d["supports"].__setitem__(1,{"node":"B","dofs":"phi"}))
go("N9b support dofs string 'uv'",lambda d:d["supports"].__setitem__(1,{"node":"B","dofs":"v"}))
go("N10 same node supported twice, conflicting prescr",lambda d:d["supports"].extend([{"node":"B","prescribed":{"v":-5.0}},{"node":"B","prescribed":{"v":-20.0}}]))
go("N11 top-level typo 'combination' ",lambda d:d.update(combination={"C":{"G":1.35}}))
go("N11b top-level typo 'support' only",lambda d:(d.pop("supports"),d.update(support=[{"node":"A","dofs":["u","v"]}])))
go("N12 release None",lambda d:d["elements"][0].update(release=None))
go("N13 element mat unhashable list",lambda d:d["elements"][0].update(mat=["S"]))
go("N14 nodal load node unhashable",lambda d:d["load_cases"]["G"].update(nodal=[{"node":["A"],"Fy":1.0}]))
go("N15 member load el unhashable",lambda d:d["load_cases"]["G"]["member"][0].update(el=["E1"]))
go("N16 q1 = 1e308 (overflow)",lambda d:d["load_cases"]["G"]["member"][0].update(q1=1e308))
go("N17 q1 = 1e300 ",lambda d:d["load_cases"]["G"]["member"][0].update(q1=1e300))
go("N18 E=1e-300 tiny stiffness",lambda d:d["materials"]["S"].update(E=1e-300))
go("N19 coordinates 1e300",lambda d:d["nodes"][1].update(x=1e300))
go("N20 n_st=1",lambda d:None,n_st=1)
go("N21 n_st=0",lambda d:None,n_st=0)
go("N22 n_st=-3",lambda d:None,n_st=-3)
go("N23 n_st=2.5",lambda d:None,n_st=2.5)
go("N24 n_st='5'",lambda d:None,n_st="5")
go("N25 two coincident nodes (distinct ids) connected",lambda d:(d["nodes"].append({"id":"C","x":0,"y":0}),d["elements"].append({"id":"E2","i":"A","j":"C","mat":"S","sec":"P"})))
go("N26 load case value not dict",lambda d:d["load_cases"].update(G=[]))
go("N27 member list entry not dict",lambda d:d["load_cases"]["G"].update(member=[None]))
go("N28 supports not list (dict)",lambda d:d.update(supports={"node":"A"}))
go("N29 support entry string",lambda d:d["supports"].append("A"))
go("N30 sections value list",lambda d:d["sections"].update(P=[1,2]))
go("N31 dist load q1 and p1 only global dir w/o q",lambda d:d["load_cases"]["G"]["member"][0].update(dir="global_X",q1=-10.0))
go("N32 numpy-like int64 E",lambda d:d["materials"]["S"].update(E=__import__("numpy").int64(210000)))
go("N33 Decimal E",lambda d:d["materials"]["S"].update(E=__import__("decimal").Decimal("210000")))
go("N34 fractions Fraction q1",lambda d:d["load_cases"]["G"]["member"][0].update(q1=__import__("fractions").Fraction(-10)))
go("N35 node id None",lambda d:d["nodes"][0].update(id=None))
go("N36 element id None",lambda d:d["elements"][0].update(id=None))
go("N37 dist a=b-1e-13 tiny",lambda d:d["load_cases"]["G"]["member"][0].update(a=1000.0,b=1000.0+1e-9))
go("N38 spring on dof also not in model unit",lambda d:d["supports"].append({"node":"B","springs":{"u":1e-30}}))
go("N39 strict='no'",lambda d:None,strict="no")
