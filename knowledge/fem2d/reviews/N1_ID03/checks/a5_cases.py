"""A5: new test cases, independent references (sympy ODE / closed form / own minimal solver). No fem2d import in reference code."""
import sys, json, math
import numpy as np, sympy as sp
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d   # object under test only

E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0
EI = E*I
MAT = {"S": {"E": E, "alpha": 1.2e-5}}
SEC = {"S": {"A": A, "I": I, "h": h}}
rows = []
def rec(case, qty, got, ref):
    rel = abs(got-ref)/abs(ref) if ref != 0 else abs(got)
    rows.append((case, qty, got, ref, rel, "PASS" if rel <= 1e-8 else "FAIL"))
def mk(nodes, els, sup, member=None, nodal=None, sec=SEC):
    return {"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate(nodes)], "materials":MAT, "sections":sec,
            "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S","release":r} for k,(i,j,r) in enumerate(els)],
            "supports":sup, "load_cases":{"LC1":{"member":member or [], "nodal":nodal or []}}}
def run(d, n=11): return fem2d.run(d, n)["cases"]["LC1"]

# ---------- (a) propped cantilever, P=-10kN at a=0.3L, fixed at x=0, roller v at x=L (sympy ODE, own BC) ----------
L = 6000.0; P = 10000.0; a = 0.3*L
x, RB, MA = sp.symbols("x R_B M_A")
# M(x) sagging+ : M(x) = RA*x + MA_ - P<x-a>  with downward load P ; use statics from right end: M(x) = RB*(L-x) - P*<a-x> for x<a ... derive by ODE
xs = sp.symbols("x_s")
Mleft  = RB*(L-x) - P*(a-x)          # x<a   (sagging+, from right-hand side free body; load P down at a is on the right of x)
Mright = RB*(L-x)                    # x>a
# deflection v(x): EI v'' = M ; v(0)=0, v'(0)=0 (fixed), v(L)=0 -> solve RB
C1, C2 = sp.symbols("C1 C2")
vl = sp.integrate(sp.integrate(Mleft/EI, x), x) + C1*x + C2
vr_pp = Mright/EI
# fixed at 0: v(0)=0 v'(0)=0 -> C1=C2=0 for left part
vl = vl.subs({C1:0, C2:0})
va, ta = vl.subs(x,a), sp.diff(vl,x).subs(x,a)
vr = va + ta*(x-a) + sp.integrate(sp.integrate(vr_pp.subs(x,xs),(xs,a,x)),(x,a,x)) if False else None
# do right part with dummy variables to keep it clean
t, u_ = sp.symbols("t u_")
slope_r = ta + sp.integrate(Mright.subs(x,t)/EI,(t,a,x))
vr = va + sp.integrate(slope_r.subs(x,u_),(u_,a,x))
RBs = sp.solve(sp.Eq(vr.subs(x,L),0), RB)[0]
RBn = float(RBs)
Mfix = float((RBn*L - P*a))           # M(0) sagging+ (negative = hogging)
Mload = float((RBn*(L-a)))            # M(a)
vload = float(vl.subs(RB,RBn).subs(x,a))
d = mk([(0,0),(L,0)], [(0,1,[])], [{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v"]}],
       member=[{"el":0,"type":"point","Py":-P,"a":a}])
c = run(d, 11)
# fem2d stations at x=0, a? use n=61 stations so that x=a is a station: x = k*L/60 -> a=0.3L=18*L/60
c = run(d, 61)
st = c["elements"][0]["stations"]
rec("a propped cantilever","R_B", c["nodes"][1]["R"][1], RBn)
rec("a propped cantilever","M(0) fixed end", st[0]["M"], Mfix)
rec("a propped cantilever","M(a) under load", st[18]["M"], Mload)
rec("a propped cantilever","v(a) under load (field, T13)", st[18]["v"], vload)
# closed form cross-check of my sympy: RB = P a^2 (3L-a)/(2 L^3)
rec("a propped cantilever","R_B closed form (self-check of reference)", RBn, P*a**2*(3*L-a)/(2*L**3))

# ---------- (b) two-span continuous beam, partial trapezoid on span 1 (force method, sympy) ----------
L1 = L2 = 6000.0; qa, qb = 5.0, 15.0; xa, xb = 1000.0, 5000.0   # downward magnitudes N/mm, linear qa@xa -> qb@xb
x = sp.symbols("x")
qf = lambda s: qa + (qb-qa)*(s-xa)/(xb-xa)
# simple-span M0 of span 1 under load, deflection at B (x=L1) from release of B?  Use primary system: simple beam A..C (length L1+L2) without B support.
Lt = L1+L2
Wl = sp.integrate(qf(x), (x, xa, xb)); xc = sp.integrate(x*qf(x),(x,xa,xb))/Wl
RA0 = Wl*(Lt-xc)/Lt
M0 = lambda s: RA0*s - sp.Piecewise((0, s<xa), (sp.integrate(qf(sp.Symbol('z'))*(s-sp.Symbol('z')), (sp.Symbol('z'), xa, s)), s<xb), (sp.integrate(qf(sp.Symbol('z'))*(s-sp.Symbol('z')), (sp.Symbol('z'), xa, xb)), True))
# deflection at x=L1 of simple beam (Mohr: v(L1) = int M0 * m1 /EI with m1 = virtual unit load at L1 moment)
Bx = L1
m1 = lambda s: (s*(Lt-Bx)/Lt if s<=Bx else Bx*(Lt-s)/Lt)
# use explicit piecewise integration numerically exact with sympy
s = sp.Symbol('s'); z = sp.Symbol('z')
def Mpart(sv):  # for xa<=s<=xb
    return RA0*s - sp.integrate(qf(z)*(s-z),(z,xa,s))
Mfull = RA0*s - sp.integrate(qf(z)*(s-z),(z,xa,xb))
m_left = s*(Lt-Bx)/Lt; m_right = Bx*(Lt-s)/Lt
delta0 = (sp.integrate(RA0*s*m_left,(s,0,xa)) + sp.integrate(Mpart(s)*m_left,(s,xa,xb)) + sp.integrate(Mfull*m_left,(s,xb,Bx))
          + sp.integrate(Mfull*m_right,(s,Bx,Lt)))/EI
delta1 = sp.integrate(m_left**2,(s,0,Bx))/EI + sp.integrate(m_right**2,(s,Bx,Lt))/EI
RBc = float(delta0/delta1)    # upward reaction at B
# moment equilibrium about C: RA*Lt + RB*L2 = W*(Lt-xc)
RAc = float((Wl*(Lt-xc) - RBc*L2)/Lt); RCc = float(Wl - RBc - RAc)
nodes = [(0,0),(L1,0),(Lt,0)]
d = mk(nodes, [(0,1,[]),(1,2,[])], [{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]},{"node":2,"dofs":["v"]}],
       member=[{"el":0,"type":"dist","q1":-qa,"q2":-qb,"a":xa,"b":xb}])
c = run(d)
rec("b 2-span partial trapezoid","R_A", c["nodes"][0]["R"][1], RAc)
rec("b 2-span partial trapezoid","R_B", c["nodes"][1]["R"][1], RBc)
rec("b 2-span partial trapezoid","R_C", c["nodes"][2]["R"][1], RCc)
rec("b 2-span partial trapezoid","sum R = W", c["nodes"][0]["R"][1]+c["nodes"][1]["R"][1]+c["nodes"][2]["R"][1], float(Wl))
# M at B from statics of left free body: M_B = RA*L1 - int q (L1-z)
MBc = float(RAc*L1 - sp.integrate(qf(z)*(L1-z),(z,xa,xb)))
rec("b 2-span partial trapezoid","M_B (field end of el 0)", c["elements"][0]["stations"][-1]["M"], MBc)
# max field moment in span 1 numerically vs fem2d at station
c61 = run(d, 61); xs_ = [q["x"] for q in c61["elements"][0]["stations"]]
Mref_at = lambda xv: float(RAc*xv - (sp.integrate(qf(z)*(xv-z),(z,xa,min(xv,xb))) if xv>xa else 0))
k = 30; rec("b 2-span partial trapezoid",f"M(x={xs_[k]:.0f}) field", c61["elements"][0]["stations"][k]["M"], Mref_at(xs_[k]))
k = 8;  rec("b 2-span partial trapezoid",f"M(x={xs_[k]:.0f}) field in load region", c61["elements"][0]["stations"][k]["M"], Mref_at(xs_[k]))

# ---------- (c) portal frame: independent slope-deflection (axial rigid, A=1e8) + own minimal solver (real A) ----------
hc, lb, H = 4000.0, 8000.0, 20000.0
def portal(Aval):
    sec = {"S": {"A": Aval, "I": I, "h": h}}
    d = mk([(0,0),(0,hc),(lb,hc),(lb,0)], [(0,1,[]),(1,2,[]),(3,2,[])],
           [{"node":0,"dofs":["u","v","phi"]},{"node":3,"dofs":["u","v","phi"]}], nodal=[{"node":1,"Fx":H}], sec=sec)
    return d
# slope deflection: unknowns theta (joint rot, both joints equal by antisymmetry), psi = D/h. Rotation CCW+ convention handled in sympy:
th, ps = sp.symbols("th ps")
EIc = EIb = EI
# member end moments (CCW positive on member end): M_ab = 2EI/l(2 th_a + th_b - 3 psi)  (chord rotation psi CCW+)
def sd(EIx, l, ta, tb, psi): return (2*EIx/l*(2*ta+tb-3*psi), 2*EIx/l*(2*tb+ta-3*psi))
# left column base(0)->top(1): chord rotation psi_c = -D/h (top moves +x -> chord rotates CW)
Mc_ab, Mc_ba = sd(EIc, hc, 0, th, -ps)       # base, top
# right column base(3)->top(2)
Md_ab, Md_ba = sd(EIc, hc, 0, th, -ps)
# beam 1->2, no chord rotation (axial rigid), antisymmetric: th1=th2=th
Mb_12, Mb_21 = sd(EIb, lb, th, th, 0)
sol = sp.solve([Mc_ba + Mb_12, (Mc_ab + Mc_ba)/hc + (Md_ab + Md_ba)/hc - H], [th, ps])   # joint 1 moment eq; horizontal shear eq (sum of column shears = -H)
# fem2d convention: M sagging+, at the base of a column; compute column-base end moment (CCW on member end) -> sign check below by statics instead
Mbase_abs = abs(float(Mc_ab.subs(sol)))      # |M| at column base
Dsw = float(sol[ps]*hc)
# own minimal solver with real axial stiffness (explicit textbook 6x6 global matrices, no fem2d code)
def kg(xi_, yi_, xj_, yj_, Ev, Av, Iv):
    Lx, Ly = xj_-xi_, yj_-yi_; Le = math.hypot(Lx,Ly); c_, s_ = Lx/Le, Ly/Le
    a_, b_ = Ev*Av/Le, Ev*Iv/Le**3
    kl = np.array([[a_,0,0,-a_,0,0],[0,12*b_,6*b_*Le,0,-12*b_,6*b_*Le],[0,6*b_*Le,4*b_*Le**2,0,-6*b_*Le,2*b_*Le**2],
                   [-a_,0,0,a_,0,0],[0,-12*b_,-6*b_*Le,0,12*b_,-6*b_*Le],[0,6*b_*Le,2*b_*Le**2,0,-6*b_*Le,4*b_*Le**2]])
    R = np.array([[c_,s_,0],[-s_,c_,0],[0,0,1]]); T = np.kron(np.eye(2), R)
    return T.T@kl@T
pts = [(0,0),(0,hc),(lb,hc),(lb,0)]; mem = [(0,1),(1,2),(3,2)]
def own(Aval):
    K = np.zeros((12,12))
    for i_,j_ in mem:
        ke = kg(*pts[i_],*pts[j_],E,Aval,I); idx = list(range(3*i_,3*i_+3))+list(range(3*j_,3*j_+3)); K[np.ix_(idx,idx)] += ke
    free = [3,4,5,6,7,8]; Fv = np.zeros(12); Fv[3] = H
    uu = np.zeros(12); uu[free] = np.linalg.solve(K[np.ix_(free,free)], Fv[free])
    return uu, K@uu - Fv
uu, Rr = own(A)
import mpmath as mp
mp.mp.dps = 50
def own_mp(Aval):
    def kgm(p,q):
        Lx, Ly = mp.mpf(q[0]-p[0]), mp.mpf(q[1]-p[1]); Le = mp.sqrt(Lx**2+Ly**2); c_, s_ = Lx/Le, Ly/Le
        Em, Am, Im = mp.mpf(E), mp.mpf(Aval), mp.mpf(I)
        a_, b_ = Em*Am/Le, Em*Im/Le**3
        kl = mp.matrix([[a_,0,0,-a_,0,0],[0,12*b_,6*b_*Le,0,-12*b_,6*b_*Le],[0,6*b_*Le,4*b_*Le**2,0,-6*b_*Le,2*b_*Le**2],
                        [-a_,0,0,a_,0,0],[0,-12*b_,-6*b_*Le,0,12*b_,-6*b_*Le],[0,6*b_*Le,2*b_*Le**2,0,-6*b_*Le,4*b_*Le**2]])
        T = mp.zeros(6,6)
        for o in (0,3):
            T[o,o],T[o,o+1],T[o+1,o],T[o+1,o+1],T[o+2,o+2] = c_,s_,-s_,c_,1
        return T.T*kl*T
    K = mp.zeros(12,12)
    for i_,j_ in mem:
        ke = kgm(pts[i_],pts[j_]); idx = list(range(3*i_,3*i_+3))+list(range(3*j_,3*j_+3))
        for a1 in range(6):
            for b1 in range(6): K[idx[a1],idx[b1]] += ke[a1,b1]
    free = [3,4,5,6,7,8]; Kf = mp.matrix(6,6)
    for a1,ia in enumerate(free):
        for b1,ib in enumerate(free): Kf[a1,b1] = K[ia,ib]
    Fv = mp.matrix([mp.mpf(H),0,0,0,0,0]); uf = mp.lu_solve(Kf, Fv)
    uu = mp.zeros(12,1)
    for a1,ia in enumerate(free): uu[ia] = uf[a1]
    return uu, K*uu
uinf_m, Rinf_m = own_mp(1e30)
uinf = [float(t) for t in uinf_m]; Rinf = [float(Rinf_m[k]) for k in range(12)]
rec("c portal ref self-check (slope-defl. vs own, A=1e14)","sway", uinf[3], Dsw)
rec("c portal ref self-check (slope-defl. vs own, A=1e14)","|M| base", abs(Rinf[2]), Mbase_abs)
rec("c portal ref self-check (slope-defl. vs own, A=1e14)","phi joint", uinf[5], float(sol[th]))
c8 = fem2d.run(portal(1e8), 11)["cases"]["LC1"]; u8, R8 = own(1e8)
rec("c portal A=1e8 (stiff) vs own solver","sway", c8["nodes"][1]["u"][0], u8[3])
rec("c portal A=1e8 (stiff) vs own solver","M_base node0", c8["nodes"][0]["R"][2], R8[2])
cB = fem2d.run(portal(A), 11)["cases"]["LC1"]
rec("c portal (A real vs own solver)","sway u_x node1", cB["nodes"][1]["u"][0], uu[3])
rec("c portal (A real vs own solver)","sway u_x node2", cB["nodes"][2]["u"][0], uu[6])
rec("c portal (A real vs own solver)","v node1", cB["nodes"][1]["u"][1], uu[4])
rec("c portal (A real vs own solver)","M_base node0 (reaction)", cB["nodes"][0]["R"][2], Rr[2])
rec("c portal (A real vs own solver)","M_base node3 (reaction)", cB["nodes"][3]["R"][2], Rr[11])
rec("c portal (A real vs own solver)","Rx node0", cB["nodes"][0]["R"][0], Rr[0])
rec("c portal (A real vs own solver)","Ry node3", cB["nodes"][3]["R"][1], Rr[10])

# ---------- (d) inclined simple beam, self-weight per projected / member length ----------
beta = math.radians(30.0); Lm = 6000.0; w = 0.4
nodes = [(0,0),(Lm*math.cos(beta), Lm*math.sin(beta))]
sup = [{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}]
for basis, (Wtot, qperp, qax) in {"projection": (w*Lm*math.cos(beta), w*math.cos(beta)**2, w*math.cos(beta)*math.sin(beta)),
                                  "length":     (w*Lm, w*math.cos(beta), w*math.sin(beta))}.items():
    d = mk(nodes, [(0,1,[])], sup, member=[{"el":0,"type":"dist","dir":"global_Y","q1":-w,"basis":basis}])
    c = run(d, 61); st = c["elements"][0]["stations"]
    tag = f"d inclined beam basis={basis}"
    rec(tag,"R_A vertical", c["nodes"][0]["R"][1], Wtot/2)
    rec(tag,"R_B vertical", c["nodes"][1]["R"][1], Wtot/2)
    rec(tag,"R_A horizontal (=0 -> use |R|/W)", 1.0 + abs(c["nodes"][0]["R"][0])/Wtot, 1.0)
    rec(tag,"M_max (midspan)", st[30]["M"], qperp*Lm**2/8)
    rec(tag,"N at A (compression)", st[0]["N"], -(Wtot/2)*math.sin(beta))
    rec(tag,"N at B (tension)", st[-1]["N"], (Wtot/2)*math.sin(beta))
    rec(tag,"V at A", st[0]["V"], (Wtot/2)*math.cos(beta))
    # deflection perpendicular at midspan (local v) = -5 qperp L^4/(384 EI) 
    rec(tag,"v_local midspan", st[30]["v"], -5*qperp*Lm**4/(384*EI))
    # axial: u(L) closure vs closed form  (N linear) : u(L)-u(0)=int N/EA
    xq = st[15]["x"]
    rec(tag,"u_local(x=L/4) (field, T13)", st[15]["u"]-st[0]["u"], ((-(Wtot/2)*math.sin(beta))*xq + qax*xq**2/2)/(E*A))

# ---------- (e) trusses ----------
def truss(nodes, bars, sup, nodal):
    return mk(nodes, [(i,j,["phi_i","phi_j"]) for i,j in bars], sup, nodal=nodal)
# e1 determinate triangle: A(0,0) pin, B(6000,0) roller(v), C(2000,3000) loaded Fx=4000, Fy=-10000
nodes = [(0,0),(6000,0),(2000,3000)]; Fx, Fy = 4000.0, -10000.0
d = truss(nodes, [(0,1),(0,2),(1,2)], [{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}], [{"node":2,"Fx":Fx,"Fy":Fy}])
c = run(d)
# statics: reactions
RBy = -(Fy*2000 - Fx*3000)/6000.0*(-1)  # moment about A: RBy*6000 + Fy*2000 - Fx*3000 = 0 -> RBy = (Fx*3000 - Fy*2000)/6000
RBy = (Fx*3000 - Fy*2000)/6000.0; RAy = -Fy - RBy; RAx = -Fx
# joint C: bars CA (dir from C to A = (-2000,-3000)/Lc), CB (dir (4000,-3000)/5000). tension positive: forces on joint along direction away from joint? force of bar on joint = N * unit vector toward the other end.
LcA = math.hypot(2000,3000); LcB = 5000.0
uA = np.array([-2000,-3000])/LcA; uB = np.array([4000,-3000])/LcB
Nsol = np.linalg.solve(np.column_stack([uA,uB]), -np.array([Fx,Fy]))   # N_CA*uA + N_CB*uB + F = 0
# joint B: roller vertical: bar BA along (-1,0), bar BC along (-4000,3000)/5000; horizontal: N_BA*(-1) + N_BC*(-4/5)=0
NBC = Nsol[1]; NAB = -NBC*0.8   # N_BA*(-1) + N_BC*(-0.8) = 0 -> N_BA = -0.8 N_BC
els = {k:c["elements"][k]["stations"][5]["N"] for k in range(3)}
rec("e1 triangle truss","N bar AB", els[0], NAB)
rec("e1 triangle truss","N bar AC", els[1], Nsol[0])
rec("e1 triangle truss","N bar BC", els[2], Nsol[1])
rec("e1 triangle truss","R_Ay", c["nodes"][0]["R"][1], RAy)
rec("e1 triangle truss","R_By", c["nodes"][1]["R"][1], RBy)
rec("e1 triangle truss","R_Ax", c["nodes"][0]["R"][0], RAx)
# e2: 3-bar fan, indeterminate: joint D(0,0) top... supports at (-3000,4000),(0,4000)... bars to D at (0,0)
S = [(-3000.0,4000.0),(0.0,4000.0),(4000.0,3000.0)]; D = (0.0,0.0); F = np.array([5000.0,-12000.0])
d = mk([D]+S, [(1,0,["phi_i","phi_j"]),(2,0,["phi_i","phi_j"]),(3,0,["phi_i","phi_j"])],
       [{"node":k,"dofs":["u","v"]} for k in (1,2,3)], nodal=[{"node":0,"Fx":F[0],"Fy":F[1]}])
c = run(d)
Kj = np.zeros((2,2)); info=[]
for sx,sy in S:
    Lb = math.hypot(sx,sy); n_ = np.array([-sx,-sy])/Lb  # unit vector from support to joint
    n_ = np.array([0-sx,0-sy])/Lb; Kj += E*A/Lb*np.outer(n_,n_); info.append((Lb,n_))
uj = np.linalg.solve(Kj, F)
Nbar = [E*A/Lb*(n_@uj) for Lb,n_ in info]
for k in range(3): rec("e2 3-bar fan (indeterminate)",f"N bar {k+1}", c["elements"][k]["stations"][5]["N"], Nbar[k])
rec("e2 3-bar fan (indeterminate)","u_x joint", c["nodes"][0]["u"][0], uj[0])
rec("e2 3-bar fan (indeterminate)","u_y joint", c["nodes"][0]["u"][1], uj[1])

w_ = max(len(r[0]) for r in rows)
fails = 0
for r in rows:
    fails += r[5]!="PASS"
    print(f"{r[5]}  {r[0]:38s} {r[1]:48s} fem2d {r[2]: .10e} ref {r[3]: .10e} rel {r[4]:.1e}")
print(f"TOTAL {len(rows)-fails}/{len(rows)} PASS (tol rel 1e-8)")
json.dump(rows, open("/home/claude/review_n1/checks/a5_results.json","w"), indent=1)
