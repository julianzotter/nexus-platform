import sys, math, numpy as np
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0; EI=E*I
MAT = {"S": {"E": E, "alpha": 1.2e-5}}
def mk(nodes, els, sup, member=None, nodal=None, sec=None):
    return {"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate(nodes)], "materials":MAT, "sections":sec,
            "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":s,"release":r} for k,(i,j,r,s) in enumerate(els)],
            "supports":sup, "load_cases":{"LC1":{"member":member or [], "nodal":nodal or []}}}
L=6000.0
sec={"S":{"A":A,"I":I,"h":h},"R":{"A":A*1e4,"I":I*1e4,"h":h}}
d=mk([(0,0),(1000,0),(1000+L,0)],[(0,1,[],"R"),(1,2,[],"S")],[{"node":0,"dofs":["u","v","phi"]}],nodal=[{"node":2,"Fy":-1e4}],sec=sec)
r=fem2d.run(d)["cases"]["LC1"]; Lt=1000+L; P=1e4
ref=-(P/(E*I*1e4)*(Lt**3-L**3)/3 + P*L**3/(3*E*I))
print("S1 stiff-soft series tip v:", r["nodes"][2]["u"][1], "ref", ref, "rel", abs(r["nodes"][2]["u"][1]-ref)/abs(ref), r["cases" if False else "nodes"] and "")
print("   checks", fem2d.run(d)["cases"]["LC1"]["checks"])
print("== false ReleaseError scan: el1 B->C releases phi_i,u_i (sliding hinge) with C fixed, B carried by el0 ==")
for Ival in (1e8,1e6,1e4,1e3,10.0,1.0):
    sec={"S":{"A":A,"I":Ival,"h":h},"T":{"A":A,"I":I,"h":h}}
    d=mk([(0,0),(L,0),(2*L,0)],[(0,1,[],"T"),(1,2,["phi_i","u_i"],"S")],[{"node":0,"dofs":["u","v","phi"]},{"node":2,"dofs":["u","v","phi"]}],nodal=[{"node":1,"Fy":-1e4}],sec=sec)
    try:
        fem2d.run(d); print(f"I={Ival:g}: OK")
    except Exception as e: print(f"I={Ival:g}: {type(e).__name__}: {e}")
print("== long member L=2e6 mm with release phi_i,v_j (valid) ==")
for LL in (6e3,1e5,1e6,3e6):
    sec={"S":{"A":A,"I":I,"h":h}}
    d=mk([(0,0),(LL,0)],[(0,1,["phi_i","v_j"],"S")],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["u","v","phi"]}],sec=sec,nodal=[])
    try:
        fem2d.run(d); print(f"L={LL:g}: OK")
    except Exception as e: print(f"L={LL:g}: {type(e).__name__}: {e}")
