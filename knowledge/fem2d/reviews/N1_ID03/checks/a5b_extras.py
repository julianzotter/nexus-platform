import sys, math, numpy as np
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0; EI=E*I; EA=E*A; al=1.2e-5
MAT={"S":{"E":E,"alpha":al}}; SEC={"S":{"A":A,"I":I,"h":h}}
def mk(nodes, els, sup, member=None, nodal=None):
    return {"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate(nodes)],"materials":MAT,"sections":SEC,
            "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S","release":r} for k,(i,j,r) in enumerate(els)],
            "supports":sup,"load_cases":{"LC1":{"member":member or [],"nodal":nodal or []}}}
L=6000.0; out=[]
def chk(n,g,r,tol=1e-8):
    rel=abs(g-r)/abs(r) if r else abs(g); out.append((n,g,r,rel,"PASS" if rel<=tol else "FAIL"))
# temp dT_N on SSB (u,v at A; v at B): free expansion u(x)=alpha dTN x, N=0
d=mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}],[{"el":0,"type":"temp","dT_N":30.0,"dT_M":0.0}])
c=fem2d.run(d,13)["cases"]["LC1"]; st=c["elements"][0]["stations"]
chk("temp dT_N free u(x=L/4)", st[3]["u"], al*30*L/4); chk("temp dT_N u_B", c["nodes"][1]["u"][0], al*30*L); chk("temp dT_N N=0",1+abs(st[6]["N"])/1e5,1.0,1e-12)
# temp dT_N+dT_M on cantilever: v(x) = -alpha dTM x^2/(2h) (top hot -> down)
d=mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]}],[{"el":0,"type":"temp","dT_N":0.0,"dT_M":20.0}])
c=fem2d.run(d,13)["cases"]["LC1"]; st=c["elements"][0]["stations"]
chk("cant. temp v(L/2)", st[6]["v"], -al*20*(L/2)**2/(2*h)); chk("cant. temp v(L)", st[-1]["v"], -al*20*L**2/(2*h)); chk("cant temp node v", c["nodes"][1]["u"][1], -al*20*L**2/(2*h))
# axial trapezoid p 2->8 (N/mm, +x) on cantilever fixed at 0: N(x)=int_x^L... tension: N(x) = ∫x^L p ; u(x)=∫0^x N/EA
d=mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]}],[{"el":0,"type":"dist","p1":2.0,"p2":8.0}])
c=fem2d.run(d,13)["cases"]["LC1"]; st=c["elements"][0]["stations"]; xq=st[4]["x"]
p=lambda s: 2+6*s/L
import sympy as sp
s_,x_=sp.symbols("s x"); Nx=sp.integrate(p(s_),(s_,x_,L)); ux=sp.integrate(Nx.subs(x_,s_)/EA,(s_,0,x_))
chk("axial trapezoid N(x=L/3)", st[4]["N"], float(Nx.subs(x_,xq))); chk("axial trapezoid u(x=L/3) field", st[4]["u"], float(ux.subs(x_,xq))); chk("axial trapezoid u_tip", c["nodes"][1]["u"][0], float(ux.subs(x_,L)))
# inclined support + prescribed normal displacement
b=math.radians(30); delta=-4.0
d=mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"],"angle_deg":30.0,"prescribed":{"v":delta}}])
c=fem2d.run(d)["cases"]["LC1"]; un=c["nodes"][1]["u"]
chk("inclined+prescribed: normal component of u_B = delta", -math.sin(b)*un[0]+math.cos(b)*un[1], delta)
chk("inclined+prescribed: R_B horizontal/vertical ratio = -tan b (reaction normal)", c["nodes"][1]["R"][0]/c["nodes"][1]["R"][1], -math.tan(b))
chk("inclined+prescribed: equilibrium sum Rx (1+|.|/..)", 1+abs(c["nodes"][0]["R"][0]+c["nodes"][1]["R"][0])/max(1,abs(c["nodes"][1]["R"][0])), 1.0, 1e-9)
# settlement-only equilibrium gate normalization
print("settlement-only checks:", fem2d.run(d)["cases"]["LC1"]["checks"])
for n,g,r,rel,v in out: print(f"{v}  {n:70s} got {g: .8e} ref {r: .8e} rel {rel:.1e}")
print("TOTAL",sum(o[4]=="PASS" for o in out),"/",len(out))
