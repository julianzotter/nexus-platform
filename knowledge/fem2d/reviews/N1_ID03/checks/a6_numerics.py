"""A6: mechanisms, badly scaled stable models, silent-input checks."""
import sys, math, numpy as np
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0; EI=E*I
MAT = {"S": {"E": E, "alpha": 1.2e-5}}
def mk(nodes, els, sup, member=None, nodal=None, A_=A, I_=I, h_=h, sec=None):
    return {"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate(nodes)], "materials":MAT, "sections":sec or {"S":{"A":A_,"I":I_,"h":h_}},
            "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S","release":r} for k,(i,j,r) in enumerate(els)],
            "supports":sup, "load_cases":{"LC1":{"member":member or [], "nodal":nodal or []}}}
def attempt(name, d):
    try:
        r = fem2d.run(d)["cases"]["LC1"]; ck=r["checks"]
        print(f"{name}: NO ERROR  rcond={ck['rcond_scaled']:.2e} resid={ck['residual']:.1e} rel_force={ck['rel_force']:.1e} u_max={max(abs(v) for n in r['nodes'].values() for v in n['u']):.3e}")
    except Exception as e:
        print(f"{name}: {type(e).__name__}: {e}")
L=6000.0
P=[{"node":1,"Fy":-1e4}]
print("== mechanisms (expect MechanismError) ==")
attempt("M1 beam, both ends vertical rollers only (rigid translation x)", mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["v"]},{"node":1,"dofs":["v"]}],nodal=P))
attempt("M2 beam, no supports", mk([(0,0),(L,0)],[(0,1,[])],[],nodal=P))
attempt("M3 beam, no supports, zero load", mk([(0,0),(L,0)],[(0,1,[])],[]))
attempt("M4 4-bar linkage pinned at 2 nodes", mk([(0,0),(4000,0),(4000,3000),(0,3000)],[(0,1,["phi_i","phi_j"]),(1,2,["phi_i","phi_j"]),(2,3,["phi_i","phi_j"]),(3,0,["phi_i","phi_j"])],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["u","v"]}],nodal=[{"node":2,"Fx":1e4}]))
attempt("M5 portal with 4 hinges (base+eaves)", mk([(0,0),(0,4000),(8000,4000),(8000,0)],[(0,1,["phi_i","phi_j"]),(1,2,["phi_i","phi_j"]),(3,2,["phi_i","phi_j"])],[{"node":0,"dofs":["u","v"]},{"node":3,"dofs":["u","v"]}],nodal=[{"node":1,"Fx":1e4}]))
attempt("M6 collinear slanted truss bars, transverse load at joint", mk([(0,0),(3000,4000),(6000,8000)],[(0,1,["phi_i","phi_j"]),(1,2,["phi_i","phi_j"])],[{"node":0,"dofs":["u","v"]},{"node":2,"dofs":["u","v"]}],nodal=[{"node":1,"Fx":1e4}]))
attempt("M7 cantilever + hinged free segment (rotation about B)", mk([(0,0),(L,0),(2*L,0)],[(0,1,["phi_j"]),(1,2,["phi_i"])],[{"node":0,"dofs":["u","v","phi"]}],nodal=[{"node":2,"Fy":-1e4}]))
attempt("M8 zero load + mechanism (pinned-end cantilever)", mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v"]}]))
attempt("M9 isolated unused node", dict(mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]}]), nodes=[{"id":0,"x":0,"y":0},{"id":1,"x":L,"y":0},{"id":2,"x":0,"y":1000}]))
attempt("M10 u-hinge both sides of a node, no axial support", mk([(0,0),(L,0),(2*L,0)],[(0,1,["u_j"]),(1,2,["u_i"])],[{"node":0,"dofs":["u","v","phi"]},{"node":2,"dofs":["v","phi"]}],nodal=P))
print("== badly scaled but stable (rect. section 10x10 mm, cantilever, tip load 1 N) ==")
for LL in (1e4,3e4,1e5,3e5):
    b=10.0; Ar=b*b; Ir=b**4/12; Pn=1.0
    d=mk([(0,0),(LL,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]}],nodal=[{"node":1,"Fy":-Pn}],A_=Ar,I_=Ir,h_=b)
    try:
        r=fem2d.run(d)["cases"]["LC1"]; vt=r["nodes"][1]["u"][1]; ref=-Pn*LL**3/(3*E*Ir); Mst=r["elements"][0]["stations"][0]["M"]
        print(f"L/h={LL/b:8.0f}: v_tip rel err {abs(vt-ref)/abs(ref):.1e}  M0 rel err {abs(Mst+Pn*LL)/(Pn*LL):.1e}  rcond={r['checks']['rcond_scaled']:.2e} resid={r['checks']['residual']:.1e} eq={r['checks']['rel_force']:.1e}")
    except Exception as e: print(f"L/h={LL/b:8.0f}: {type(e).__name__}: {e}")
print("== IPE300 L=6000 vs mixed stiffness: stiff member (EA*1e4) in series with soft bar ==")
sec={"S":{"A":A,"I":I,"h":h},"R":{"A":A*1e4,"I":I*1e4,"h":h}}
d=mk([(0,0),(1000,0),(1000+L,0)],[(0,1,[]),(1,2,[])],[{"node":0,"dofs":["u","v","phi"]}],nodal=[{"node":2,"Fy":-1e4}],sec=sec); d["elements"][0]["sec"]="R"
attempt("S1 rigid link (x1e4) + IPE", d)
r=fem2d.run(d)["cases"]["LC1"]; ref=-1e4*L**3/(3*EI)+(-1e4*1000**3/(3*E*I*1e4)) + (-1e4*L*1000*0)
print("   tip v", r["nodes"][2]["u"][1], " ref (analytic):", -1e4*(1000**3)/(3*E*I*1e4) - 1e4*L**3/(3*EI) - (1e4*L)*1000**2/(2*E*I*1e4)*0 )
print("== releases with realistic section: false ReleaseError? (u_j + phi_j on thin bar I small) ==")
for Ival in (1e6,1e3,10.0,1.0):
    d=mk([(0,0),(L,0)],[(0,1,["phi_i","u_j"])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v","phi"]}],I_=Ival)
    attempt(f"R I={Ival:g} releases phi_i,u_j", d)
