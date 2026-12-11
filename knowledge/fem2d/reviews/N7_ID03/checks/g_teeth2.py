import sys, warnings; warnings.simplefilter("ignore")
sys.path.insert(0,"/home/claude/review_n7/fem2d-nexus/scripts")
exec(open("n_gates.py").read().split("L=6000.0")[0])
import fem2d
L=6000.0; Z=lambda k,**kw:{"node":k,**kw}
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,Fy=-1000.0)]}})
od=fem2d.displacements
for f in (1.0,1+1e-6,1+1e-3):
    def bad(e,s,dl,loads,x,f=f):
        u,v,p=od(e,s,dl,loads,x); return u,v*(f if x>0 else 1.0)*1.0,p
    fem2d.displacements=bad
    try: r=fem2d.run(d); print("scale",f,"OK closure",r["cases"]["S"]["checks"]["field_closure"])
    except fem2d.GateError as e: print("scale",f,"GateError",str(e)[:100])
    finally: fem2d.displacements=od
# wrong stiffness in reaction path: perturb Ks diag?
osp=fem2d.support_q
import numpy as np
def sq(model):
    Q=osp(model); return Q
# wrong sign of support spring reaction (simulate S2 bug) : spring model
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v","phi"]),Z(1,springs={"v":1000.0})],{"S":{"nodal":[Z(1,Fy=-1000.0)]}})
osc=fem2d.solve_case
def sc(model,fac):
    r=osc(model,fac)
    R=r["R"].copy()
    for dof,kv in model.spr.items(): R[dof]+=2*kv*r["u"][dof]   # sign bug
    r["R"]=R; return r
fem2d.solve_case=sc
try: fem2d.run(d); print("spring sign bug: MISSED")
except fem2d.GateError as e: print("spring sign bug: GateError",str(e)[:120])
finally: fem2d.solve_case=osc
