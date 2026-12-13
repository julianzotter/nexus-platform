"""A1: sign conventions. Independent references (closed form)."""
import sys, math, numpy as np
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0; EI=E*I
MAT = {"S": {"E": E, "alpha": 1.2e-5}}; SEC = {"S": {"A": A, "I": I, "h": h}}
def mk(nodes, els, sup, member=None, nodal=None):
    return {"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate(nodes)], "materials":MAT, "sections":SEC,
            "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S","release":r} for k,(i,j,r) in enumerate(els)],
            "supports":sup, "load_cases":{"LC1":{"member":member or [], "nodal":nodal or []}}}
def run(d,n=11): return fem2d.run(d,n)["cases"]["LC1"]
out=[]
def chk(name, got, ref, tol=1e-9):
    rel = abs(got-ref)/abs(ref) if ref else abs(got)
    out.append((name,got,ref,rel,"PASS" if rel<=tol else "FAIL"))
L=6000.0; q=10.0
# 1 simple beam UDL down: V(0)=+qL/2, V(L)=-qL/2, M(mid)=+qL^2/8 (sagging +), v(mid)<0, phi_i<0 (CW), end_forces s_v_i=+qL/2
d = mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}],[{"el":0,"type":"dist","q1":-q}])
c = run(d,11); st=c["elements"][0]["stations"]; ef=c["elements"][0]["end_forces"]
chk("SSB V(0)=+qL/2", st[0]["V"], q*L/2); chk("SSB V(L)=-qL/2", st[-1]["V"], -q*L/2)
chk("SSB M(mid)=+qL2/8", st[5]["M"], q*L**2/8); chk("SSB v(mid)", st[5]["v"], -5*q*L**4/(384*EI))
chk("SSB phi_i (CW<0)", c["nodes"][0]["u"][2], -q*L**3/(24*EI)); chk("SSB phi_j (CCW>0)", c["nodes"][1]["u"][2], q*L**3/(24*EI))
chk("SSB end force s_v_i = node on bar (+up)", ef[1], q*L/2); chk("SSB end force s_v_j", ef[4], q*L/2)
chk("SSB reaction R_A = +qL/2 (support on structure)", c["nodes"][0]["R"][1], q*L/2)
# V = dM/dx finite difference on dense stations
c2=run(d,2001); sts=c2["elements"][0]["stations"]
dM = np.gradient([s["M"] for s in sts],[s["x"] for s in sts]); Vv=np.array([s["V"] for s in sts])
chk("V=dM/dx max dev (interior, rel to qL/2)", 1+np.max(np.abs(dM[2:-2]-Vv[2:-2]))/(q*L/2), 1.0, 1e-8)
# dv/dx = phi : v' finite diff vs phi? use phi from M: skip; check d2v/dx2 = M/EI
vv=np.array([s["v"] for s in sts]); xx=np.array([s["x"] for s in sts]); d2=np.gradient(np.gradient(vv,xx),xx)
chk("v''=M/EI (mid, 1e-6)", d2[1000], sts[1000]["M"]/EI, 1e-6)
# 2 cantilever N: tension + : Fx>0 at tip, N=+P
d = mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]}],nodal=[{"node":1,"Fx":1e4}])
c=run(d); chk("cantilever N tension +", c["elements"][0]["stations"][3]["N"], 1e4); chk("u_tip", c["nodes"][1]["u"][0], 1e4*L/(E*A))
# 3 cantilever tip load down: M(0) hogging negative, V const = P? V = dM/dx : M(x) = -P (L-x) -> dM/dx=+P  -> V=+P
d = mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]}],nodal=[{"node":1,"Fy":-1e4}])
c=run(d); st=c["elements"][0]["stations"]
chk("cant. M(0) = -PL", st[0]["M"], -1e4*L); chk("cant. V = +P (=dM/dx)", st[4]["V"], 1e4); chk("cant. R_v(0)=+P", c["nodes"][0]["R"][1], 1e4); chk("cant. R_M(0)=+PL (CCW on struct)", c["nodes"][0]["R"][2], 1e4*L)
# 4 vertical member (column up), horizontal load at top: local x=+Y, local y=-X. 
d = mk([(0,0),(0,L)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]}],nodal=[{"node":1,"Fx":1e4}])
c=run(d); st=c["elements"][0]["stations"]; ef=c["elements"][0]["end_forces"]
chk("column tip u_x = PL^3/3EI", c["nodes"][1]["u"][0], 1e4*L**3/(3*EI)); chk("column R_x = -P", c["nodes"][0]["R"][0], -1e4)
chk("column local V(0): tip load +X = local -y, same as horizontal cantilever -> V=+P", st[0]["V"], 1e4)
chk("column M(0)", abs(st[0]["M"]), 1e4*L)
# 5 temperature: SSB top hotter (dT_M = Ttop - Tbot = +20): bar frowns -> mid v = +kappa L^2/8
dT=20.0; al=1.2e-5
d = mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}],[{"el":0,"type":"temp","dT_N":0.0,"dT_M":dT}])
c=run(d); st=c["elements"][0]["stations"]
chk("temp SSB v(mid) = +alpha dT L^2/(8h) (top hot -> up)", st[5]["v"], al*dT*L**2/(8*h)); chk("temp SSB M = 0", 1+abs(st[5]["M"])/1e6, 1.0, 1e-9)
# fixed-fixed top hot: M = +EI alpha dT/h sagging (B16 has this)  
# 6 point moment CCW on SSB at a: R_A = +M0/L? (reaction up at A if CCW moment... B20 covers) 
# 7 prescribed settlement sign
d = mk([(0,0),(L,0),(2*L,0)],[(0,1,[]),(1,2,[])],[{"node":0,"dofs":["u","v"]},{"node":1,"prescribed":{"v":-5.0}},{"node":2,"dofs":["v"]}])
c=run(d)
chk("settlement u_v(B) = -5", c["nodes"][1]["u"][1], -5.0)
chk("settlement R_B = -6EI d/L^3 (down)", c["nodes"][1]["R"][1], -6*EI*5.0/L**3)
chk("settlement R_A = +3EI d/L^3", c["nodes"][0]["R"][1], 3*EI*5.0/L**3)
# 8 spring
k=2000.0; d = mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"springs":{"v":k}}],nodal=[{"node":1,"Fy":-1e4}])
c=run(d); vt=-1e4/(k+3*EI/L**3)
chk("spring tip v", c["nodes"][1]["u"][1], vt); chk("spring reaction R_v(B) = -k v (up)", c["nodes"][1]["R"][1], -k*vt)
chk("clamp R_v(A) = P - k|v|", c["nodes"][0]["R"][1], 1e4 + k*vt)
# rotational spring at A
kphi=5e9; d = mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v"],"springs":{"phi":kphi}}],nodal=[{"node":1,"Fy":-1e4}])
c=run(d)
# cantilever on rot. spring: tip v = -P L^3/(3EI) - P L^2*L/kphi ; spring moment on structure = -kphi*phi_A = +P L
phiA=-1e4*L/kphi; chk("rot.spring tip v", c["nodes"][1]["u"][1], -1e4*L**3/(3*EI)+phiA*L); chk("rot.spring R_phi = -k phi = +PL", c["nodes"][0]["R"][2], 1e4*L)
# 9 inclined roller
beta=math.radians(30); d = mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"],"angle_deg":30.0}],[{"el":0,"type":"dist","q1":-q}])
c=run(d); Rn=q*L/2/math.cos(beta)
chk("inclined roller |R| normal", math.hypot(*c["nodes"][1]["R"][:2]), Rn)
chk("inclined roller R direction x (= -sin b *Rn)", c["nodes"][1]["R"][0], -math.sin(beta)*Rn); chk("inclined roller R_y", c["nodes"][1]["R"][1], math.cos(beta)*Rn)
# roller displacement along (cos b, sin b): displacement component normal = 0
un=c["nodes"][1]["u"]; chk("normal displacement 0 (1+|.|/1)", 1+abs(-math.sin(beta)*un[0]+math.cos(beta)*un[1]), 1.0, 1e-12)
for n,g,r,rel,v in out: print(f"{v}  {n:62s} got {g: .8e} ref {r: .8e} rel {rel:.1e}")
print("TOTAL", sum(o[4]=="PASS" for o in out), "/", len(out))
