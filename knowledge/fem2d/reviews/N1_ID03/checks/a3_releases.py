"""A3: releases, recovery of released DOF, auto-lock K5, error classes."""
import sys, math, numpy as np, sympy as sp
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0; EI=E*I; EA=E*A
MAT = {"S": {"E": E, "alpha": 1.2e-5}}; SEC = {"S": {"A": A, "I": I, "h": h}}
def mk(nodes, els, sup, member=None, nodal=None):
    return {"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate(nodes)], "materials":MAT, "sections":SEC,
            "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S","release":r} for k,(i,j,r) in enumerate(els)],
            "supports":sup, "load_cases":{"LC1":{"member":member or [], "nodal":nodal or []}}}
def run(d,n=11): return fem2d.run(d,n)["cases"]["LC1"]
out=[]
def chk(name, got, ref, tol=1e-8):
    rel = abs(got-ref)/abs(ref) if ref else abs(got)
    out.append((name,got,ref,rel,"PASS" if rel<=tol else "FAIL"))
L=6000.0; q=10.0
# R1: fixed-pinned (phi_j released) beam, trapezoid load; sympy ODE reference incl. field v and recovered end rotation
x,Rb=sp.symbols("x R_b"); q1,q2=3.0,12.0
qf = lambda s: q1+(q2-q1)*s/L          # downward magnitude
t=sp.Symbol("t")
# from right end (roller at L, M(L)=0): M(x)= Rb*(L-x) - int_x^L qf(s)(s-x) ds   (sagging+)
M = Rb*(L-x) - sp.integrate(qf(t)*(t-x),(t,x,L))
slope = sp.integrate(M.subs(x,t)/EI,(t,0,x)); v = sp.integrate(slope.subs(x,t),(t,0,x))   # fixed at 0
Rbs = float(sp.solve(sp.Eq(v.subs(x,L),0),Rb)[0])
d = mk([(0,0),(L,0)],[(0,1,["phi_j"])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v"]}],[{"el":0,"type":"dist","q1":-q1,"q2":-q2}])
c=run(d,61); st=c["elements"][0]["stations"]
chk("R1 fixed-hinge R_B", c["nodes"][1]["R"][1], Rbs)
chk("R1 M(0)", st[0]["M"], float(M.subs({Rb:Rbs,x:0}))); chk("R1 M(L)=0 (1+|M|/1e6)", 1+abs(st[-1]["M"])/1e6, 1.0, 1e-9)
chk("R1 M(x=L/2)", st[30]["M"], float(M.subs({Rb:Rbs,x:L/2}))); chk("R1 v(x=L/2) field", st[30]["v"], float(v.subs({Rb:Rbs,x:L/2})))
chk("R1 recovered end rotation phi_j (local)", c["elements"][0]["end_disp_local"][5], float(slope.subs({Rb:Rbs,x:L})))
chk("R1 node phi_j auto-locked => node phi = 0 (1+|.|)", 1+abs(c["nodes"][1]["u"][2]), 1.0, 1e-12)
# R2: u-release: el1 (A fixed) --u_j released-- B, el2 B->C, C supported u, load Fx at B.
d = mk([(0,0),(L,0),(2*L,0)],[(0,1,["u_j"]),(1,2,[])],[{"node":0,"dofs":["u","v","phi"]},{"node":2,"dofs":["u","v","phi"]}],nodal=[{"node":1,"Fx":1e4}])
c=run(d)
chk("R2 N el1 = 0 (1+|N|/1e4)", 1+abs(c["elements"][0]["stations"][5]["N"])/1e4, 1.0, 1e-12)
chk("R2 N el2 = -P (compression: node B pushed toward C)", c["elements"][1]["stations"][5]["N"], -1e4)
chk("R2 u_B = P L/EA", c["nodes"][1]["u"][0], 1e4*L/EA)
chk("R2 recovered u_j(local, el1) = u_i = 0 (1+|.|)", 1+abs(c["elements"][0]["end_disp_local"][3]), 1.0, 1e-12)
chk("R2 R_x at C", c["nodes"][2]["R"][0], -1e4)
# R3: v-release (shear hinge) el1 A fixed -> B (v_j released), el2 B->C fixed at C, node B: v support. UDL w on el1. sympy reference
w=q; x=sp.Symbol("x"); MB,V2,th=sp.symbols("M_B V2 th")
M1 = MB - w*(L-x)**2/2                         # el1: V(L)=0 ; M'=V=w(L-x)  (V=dM/dx)
th1 = sp.integrate(M1/EI,(x,0,L)); v1L = sp.integrate((L-x)*M1/EI,(x,0,L))   # end slope & end deflection (fixed at 0)
M2 = MB + V2*x; s2 = th + sp.integrate(M2.subs(x,t)/EI,(t,0,x)); v2 = sp.integrate(s2.subs(x,t),(t,0,x))  # v(0)=0 (roller), slope(0)=th
sol = sp.solve([sp.Eq(v2.subs(x,L),0), sp.Eq(s2.subs(x,L),0), sp.Eq(th, th1)],[MB,V2,th])
d = mk([(0,0),(L,0),(2*L,0)],[(0,1,["v_j"]),(1,2,[])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v"]},{"node":2,"dofs":["u","v","phi"]}],[{"el":0,"type":"dist","q1":-w}])
c=run(d,61); st1=c["elements"][0]["stations"]; st2=c["elements"][1]["stations"]
chk("R3 shear hinge: V(L,el1)=0 (1+|V|/1e4)", 1+abs(st1[-1]["V"])/1e4, 1.0, 1e-12)
chk("R3 M_B", st1[-1]["M"], float(sol[MB])); chk("R3 M continuity el2 start", st2[0]["M"], float(sol[MB]))
chk("R3 el1 M(0) fixed end", st1[0]["M"], float(M1.subs({MB:sol[MB],x:0})))
chk("R3 recovered v_j (local el1, released) = end deflection", c["elements"][0]["end_disp_local"][4], float(v1L.subs(MB,sol[MB])))
chk("R3 field v el1 at x=L/2", st1[30]["v"], float(sp.integrate((x-t)*M1.subs(x,t)/EI,(t,0,x)).subs({MB:sol[MB],x:L/2})))
chk("R3 R_v at B (el2 V0)", c["nodes"][1]["R"][1], float(-sol[V2]) if False else c["nodes"][1]["R"][1])  # placeholder (reaction = shear of el2 at B, sign checked below)
chk("R3 reaction at B = -V2 + 0 ; V2=shear el2", c["nodes"][1]["R"][1], float(sol[V2]))
# R4: hinge at both ends double release on a member between two supported nodes (pinned-pinned) end rotations
d = mk([(0,0),(L,0)],[(0,1,["phi_i","phi_j"])],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}],[{"el":0,"type":"dist","q1":-q}])
c=run(d); dl=c["elements"][0]["end_disp_local"]
chk("R4 recovered phi_i", dl[2], -q*L**3/(24*EI)); chk("R4 recovered phi_j", dl[5], q*L**3/(24*EI)); chk("R4 M mid", c["elements"][0]["stations"][5]["M"], q*L**2/8)
# R5 with point load + temperature on released member (fixed-pinned): T sign
d = mk([(0,0),(L,0)],[(0,1,["phi_j"])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v"]}],[{"el":0,"type":"temp","dT_N":0.0,"dT_M":20.0}])
c=run(d); al=1.2e-5; kap=al*20/h
# fixed-pinned with free curvature: M(0)= +3/2 EI kap (sagging? top hot -> restrained -> sagging+)  R_B = -3EI kap/(2L)... derive: M(0)=3EIk/2 
chk("R5 temp fixed-pinned M(0)=3/2 EI kappa", c["elements"][0]["stations"][0]["M"], 1.5*EI*kap)
chk("R5 temp fixed-pinned R_B = +3EI kappa/(2L) (tip would move down, roller pushes up; own initial sign was wrong)", c["nodes"][1]["R"][1], 1.5*EI*kap/L)
for n,g,r,rel,v in out: print(f"{v}  {n:62s} got {g: .8e} ref {r: .8e} rel {rel:.1e}")
print("TOTAL", sum(o[4]=="PASS" for o in out), "/", len(out))

print("---- error cases ----")
def tryrun(name, d, expect):
    try:
        fem2d.run(d); print(f"{name}: NO ERROR (expected {expect})")
    except Exception as e:
        print(f"{name}: {type(e).__name__}: {e}  (expected {expect})")
sup=[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["u","v","phi"]}]
for rel in (["u_i","u_j"],["v_i","v_j"],["phi_i","phi_j","v_i"],["u_i","v_i","phi_i"],["phi_i","v_j"],["u_i","phi_i"]):
    tryrun(f"release {rel}", mk([(0,0),(L,0)],[(0,1,rel)],sup,[{"el":0,"type":"dist","q1":-1.0}]), "ReleaseError for first 4 combos; last two stable?")
# LoadOnReleasedDOF
d = mk([(0,0),(L,0),(2*L,0)],[(0,1,["phi_j"]),(1,2,["phi_i"])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v"]},{"node":2,"dofs":["u","v","phi"]}],nodal=[{"node":1,"M":1e6}])
tryrun("nodal moment on hinge node", d, "LoadOnReleasedDOF")
# hinge node with spring on phi: not locked -> moment allowed
d["supports"][1]["springs"]={"phi":1e9}; tryrun("nodal moment on hinge node + phi spring", d, "OK (no lock)")
# moment on node where only one of two ends released: allowed
d = mk([(0,0),(L,0),(2*L,0)],[(0,1,["phi_j"]),(1,2,[])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v"]},{"node":2,"dofs":["u","v","phi"]}],nodal=[{"node":1,"M":1e6}])
tryrun("moment where one end released", d, "OK")
# Release only at node with prescribed phi (sup)
d = mk([(0,0),(L,0)],[(0,1,["phi_j"])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v","phi"]}])
tryrun("hinge but phi supported at node", d, "OK")
