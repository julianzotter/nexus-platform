import sys, math, warnings; warnings.simplefilter("ignore")
sys.path.insert(0,"/home/claude/review_n7/fem2d-nexus/scripts")
exec(open("n_gates.py").read().split("L=6000.0")[0])
import numpy as np, fem2d
orig=fem2d.solve_case
def make(dof_node, frac, mode="add", ref=None):
    def patched(model,factors):
        r=orig(model,factors)
        R=r["R"].copy()
        sc=np.sum(np.abs(r["F"])[1::3]) if ref is None else ref
        if mode=="add": R[3*dof_node+1]+=frac*sc
        r["R"]=R; return r
    return patched
Z=lambda k,**kw:{"node":k,**kw}
def detect(tag, d, node, fracs, ref):
    res=[]
    for f in fracs:
        fem2d.solve_case=make(node,f,ref=ref)
        try: fem2d.run(d); res.append((f,"MISSED"))
        except fem2d.GateError as e: res.append((f,"caught"))
        finally: fem2d.solve_case=orig
    first=next((f for f,s in res if s=="caught"),None)
    print(f"{tag:55s} min caught err/P: {first}  | "+" ".join(f"{f:g}:{s[0]}" for f,s in res))
fr=[1e-12,1e-10,1e-9,1e-8,1e-7,1e-6,1e-5,1e-4,1e-3,1e-2,1e-1,1.0]
L=6000.0
# a) IPE300 SSB uniform load
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"])],{"S":{"member":[{"el":0,"type":"dist","q1":-10.0}]}})
detect("a SSB IPE300 q=-10",d,0,fr,60000.0)
# b) cantilever tip load, normal
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,Fy=-1000.0)]}})
detect("b cantilever IPE300 P=1000",d,0,fr,1000.0)
# c) slender L/h=3000 rect 10x10 cantilever
sec={"A":100.0,"I":100**2/12*1.0,"h":10.0}
Lh=3000*10.0
d=mdl([(0,0),(Lh,0)],[(0,1)],[Z(0,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,Fy=-1.0)]}},sec=sec)
detect("c cantilever L/h=3000 P=1",d,0,fr,1.0)
Lh=30000*10.0
d=mdl([(0,0),(Lh,0)],[(0,1)],[Z(0,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,Fy=-1.0)]}},sec=sec)
detect("d cantilever L/h=30000 P=1",d,0,fr,1.0)
# e) pure settlement two-span (floor possible)
d=mdl([(0,0),(L,0),(2*L,0)],[(0,1),(1,2)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"],prescribed={"v":-5.0}),Z(2,dofs=["v"])],{"S":{}})
detect("e two-span settle 5 (R_B=2437 N)",d,1,fr,2437.0)
# f) determinate settlement: reactions 0; error as absolute N
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"],prescribed={"v":-50.0})],{"S":{}})
detect("f SSB settle 50 (reactions 0) err in N",d,0,[1e-3,1e-2,1e-1,1,10,100,1e3],1.0)
# g) portal with horizontal + vertical loads
H=4000.0
d=mdl([(0,0),(0,H),(L,H),(L,0)],[(0,1),(1,2),(2,3)],[Z(0,dofs=["u","v","phi"]),Z(3,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,Fx=20000.0)],"member":[{"el":1,"type":"dist","q1":-20.0}]}})
detect("g portal fixed q=-20 + H=20kN",d,0,fr,120000.0)
# h) very stiff member in series + load
d=mdl([(0,0),(L,0),(2*L,0)],[(0,1),(1,2)],[Z(0,dofs=["u","v","phi"])],{"S":{"nodal":[Z(2,Fy=-1000.0)]}})
d["sections"]["R"]={"A":A*1e8,"I":I*1e8,"h":h}; d["elements"][0]["sec"]="R"
detect("h rigid+normal cantilever P=1000",d,0,fr,1000.0)
# floor value vs fsum in typical models
orig2=fem2d.equilibrium
import json
def probe(tag,d):
    seen={}
    def eq(model,r):
        fs=float(np.sum(np.abs(r["F"])+np.abs(r["R"]))); seen["fku"]=r["fku"]; seen["sum|F|+|R|"]=fs; return orig2(model,r)
    fem2d.equilibrium=eq
    try: fem2d.run(d)
    finally: fem2d.equilibrium=orig2
    print(f"{tag:40s} fku={seen['fku']:.3e}  sum|F|+|R|={seen['sum|F|+|R|']:.3e}  ratio={seen['fku']/seen['sum|F|+|R|']:.3g}")
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"])],{"S":{"member":[{"el":0,"type":"dist","q1":-10.0}]}}); probe("a SSB IPE300",d)
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,Fy=-1000.0)]}}); probe("b cantilever IPE300",d)
H=4000.0
d=mdl([(0,0),(0,H),(L,H),(L,0)],[(0,1),(1,2),(2,3)],[Z(0,dofs=["u","v","phi"]),Z(3,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,Fx=20000.0)],"member":[{"el":1,"type":"dist","q1":-20.0}]}}); probe("g portal",d)
for lh in (300,1000,3000,30000):
    d=mdl([(0,0),(lh*10.0,0)],[(0,1)],[Z(0,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,Fy=-1.0)]}},sec=sec); probe(f"c cantilever L/h={lh}",d)
