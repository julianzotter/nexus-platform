import sys, io, contextlib, math, copy
sys.path.insert(0,"/home/claude/review_n5/fem2d-nexus/scripts"); sys.path.insert(0,"/home/claude/review_n5/checks")
import warnings; warnings.simplefilter("ignore")
import fem2d
with contextlib.redirect_stdout(io.StringIO()):
    import n_inputs as ni
def run(tag, mut, case=None):
    d=ni.base(); mut(d)
    try:
        r=fem2d.run(d)["cases"]; c=r[case] if case else list(r.values())[0]
        print(f"{tag:42s} ACCEPT RA={c['nodes']['A']['R'][1]:.6g} Mmid={c['elements'][0]['stations'][5]['M']:.6g} gates={ {k:round(float(v),3) if v==v else 'nan' for k,v in c['checks'].items() if k!='rcond_scaled'} }")
    except Exception as e: print(f"{tag:42s} {type(e).__name__}: {e}")
cb=lambda f:(lambda d:d.update(combinations={"C":f}))
print("expect combo C with G:1.35 -> RA=40500, Mmid=6.075e7")
run("K0 combo ok",cb({"G":1.35}),"C")
run("K1 combo NaN factor",cb({"G":float("nan")}),"C")
run("K2 combo negative factor",cb({"G":-1.35}),"C")
run("K3 combo bool True",cb({"G":True}),"C")
run("K4 combo factor 0",cb({"G":0.0}),"C")
run("K5 combo empty {}",cb({}),"C")
run("K6 combo factor inf",cb({"G":float("inf")}),"C")
run("K7 combo name = loadcase G (override)",lambda d:d.update(combinations={"G":{"G":2.0}}),"G")
run("K8 NaN load q1 (gate check)",lambda d:ni.M(d).update(q1=float("nan")))
run("K9 nodal NaN",lambda d:ni.N(d).append({"node":"B","Fy":float("nan")}))
run("K10 inf nodal load",lambda d:ni.N(d).append({"node":"B","Fy":float("inf")}))
run("K11 temp dT_M with h=0",lambda d:(d["sections"]["P"].update(h=0.0),d["load_cases"]["G"]["member"].append({"el":"E1","type":"temp","dT_M":10.0})))
run("K12 temp dT_M with h negative",lambda d:(d["sections"]["P"].update(h=-300.0),d["load_cases"]["G"]["member"].append({"el":"E1","type":"temp","dT_M":10.0})))
run("K13 temp dT_M h=300 (ok ref)",lambda d:(d["load_cases"]["G"]["member"].append({"el":"E1","type":"temp","dT_M":10.0})))
run("K15 duplicate element ids (id E1 twice)",lambda d:d["elements"].append(copy.deepcopy(d["elements"][0])))
run("K16 duplicate node ids",lambda d:d["nodes"].append({"id":"A","x":10,"y":10}))
run("K17 q1 string '1e3'", lambda d:ni.M(d).update(q1="1e3"))
