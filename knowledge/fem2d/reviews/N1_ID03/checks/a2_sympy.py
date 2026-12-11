"""A2: independent derivation of k_local and consistent load vectors with sympy (Hermite / linear shape fns)."""
import sys, numpy as np, sympy as sp
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
x, Ls, E, A, I = sp.symbols("x L E A I", positive=True)
xi = x/Ls
H = [1-3*xi**2+2*xi**3, Ls*(xi-2*xi**2+xi**3), 3*xi**2-2*xi**3, Ls*(-xi**2+xi**3)]
Nax = [1-xi, xi]
# stiffness from energy
kb = sp.Matrix(4,4, lambda i,j: sp.integrate(E*I*sp.diff(H[i],x,2)*sp.diff(H[j],x,2),(x,0,Ls)))
ka = sp.Matrix(2,2, lambda i,j: sp.integrate(E*A*sp.diff(Nax[i],x)*sp.diff(Nax[j],x),(x,0,Ls)))
Lv, Ev, Av, Iv = 3700.0, 210000.0, 5380.0, 8.356e7
k_ref = np.zeros((6,6))
sub = {Ls:Lv,E:Ev,A:Av,I:Iv}
kbn = np.array(kb.subs(sub).evalf(), float); kan = np.array(ka.subs(sub).evalf(), float)
k_ref[np.ix_([0,3],[0,3])] = kan; k_ref[np.ix_([1,2,4,5],[1,2,4,5])] = kbn
k = fem2d.k_local(Ev,Av,Iv,Lv)
print("k_local max rel dev", np.max(np.abs(k-k_ref))/np.max(np.abs(k_ref)))
# loads
def fvec(p, q, a, b):
    """p,q expressions in x on [a,b]"""
    fa = [sp.integrate(p*Nax[i], (x,a,b)) for i in range(2)]
    fb = [sp.integrate(q*H[i], (x,a,b)) for i in range(4)]
    return [fa[0], fb[0], fb[1], fa[1], fb[2], fb[3]]
def num(v): return np.array([float(sp.N(sp.sympify(t).subs({Ls:Lv}))) for t in v])
def cmp(name, ref, got):
    print(f"{name:34s} max abs dev {np.max(np.abs(ref-got)):.3e}  (scale {np.max(np.abs(ref)):.3e})  rel {np.max(np.abs(ref-got))/np.max(np.abs(ref)):.2e}")
Lh=Lv
# uniform q=-7 transverse + p=3 axial
cmp("uniform q,p", num(fvec(3, -7, 0, Ls)), fem2d.f_equiv(Lh, dict(type="dist",p1=3.,q1=-7.,a=0.,b=Lh),Ev,Av,Iv,0,1))
# trapezoid q1=-2->q2=-9, p 1->4
q = -2 + (-9+2)*x/Ls; p = 1+3*x/Ls
cmp("trapezoid q,p", num(fvec(p,q,0,Ls)), fem2d.f_equiv(Lh, dict(type="dist",p1=1.,p2=4.,q1=-2.,q2=-9.,a=0.,b=Lh),Ev,Av,Iv,0,1))
# partial trapezoid on [900,2500]
a_,b_=900.,2500.
q = -2 + (-9+2)*(x-a_)/(b_-a_); p = 1+3*(x-a_)/(b_-a_)
cmp("partial trapezoid", num(fvec(p,q,a_,b_)), fem2d.f_equiv(Lh, dict(type="dist",p1=1.,p2=4.,q1=-2.,q2=-9.,a=a_,b=b_),Ev,Av,Iv,0,1))
# point load Px,Py at a
a0=1234.
Py,Px=-5000.,2000.
fp = [Px*(1-xi).subs(x,a0), Py*H[0].subs(x,a0), Py*H[1].subs(x,a0), Px*xi.subs(x,a0), Py*H[2].subs(x,a0), Py*H[3].subs(x,a0)]
cmp("point load", num(fp), fem2d.f_equiv(Lh, dict(type="point",Px=Px,Py=Py,a=a0),Ev,Av,Iv,0,1))
# point moment M0 (CCW) at a : work = M0 * v'(a)
M0=1e7
fm=[0, M0*sp.diff(H[0],x).subs(x,a0), M0*sp.diff(H[1],x).subs(x,a0), 0, M0*sp.diff(H[2],x).subs(x,a0), M0*sp.diff(H[3],x).subs(x,a0)]
cmp("point moment", num(fm), fem2d.f_equiv(Lh, dict(type="moment",M=M0,a=a0),Ev,Av,Iv,0,1))
# temperature: eps0 = alpha*dTN (axial), curvature free kappa_free(v'') = -alpha*dTM/h  (T_top - T_bot = dTM, top hot -> hogging curvature)
al,dTN,dTM,h = 1.2e-5, 17., -23., 300.
# f = int B^T D eps0 : axial: EA*alpha*dTN*(N'): [-1,+1]; bending: EI*kappa_free*H'' integrated
kfree = -al*dTM/h
fT_ax = [sp.integrate(Ev*Av*al*dTN*sp.diff(Nax[i],x),(x,0,Ls)) for i in range(2)]
fT_b  = [sp.integrate(Ev*Iv*kfree*sp.diff(H[i],x,2),(x,0,Ls)) for i in range(4)]
fT = [fT_ax[0], fT_b[0], fT_b[1], fT_ax[1], fT_b[2], fT_b[3]]
cmp("temperature (dTN,dTM)", num(fT), fem2d.f_equiv(Lh, dict(type="temp",dT_N=dTN,dT_M=dTM,a=0.),Ev,Av,Iv,al,h))
# transformation: T maps global->local ; check orthogonality & rotation direction 
c,s = np.cos(0.7), np.sin(0.7)
T = fem2d.transform(c,s)
print("T orthogonal err", np.max(np.abs(T@T.T-np.eye(6))))
# vector along local x in global = (c,s) -> local (1,0)
print("T*(c,s,0) ->", (T[:3,:3]@np.array([c,s,0])))
