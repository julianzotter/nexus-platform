import sys, math, numpy as np
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0
MAT={"S":{"E":E,"alpha":1.2e-5}}; SEC={"S":{"A":A,"I":I,"h":h}}
hc, lb, H = 4000.0, 8000.0, 20000.0
d={"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate([(0,0),(0,hc),(lb,hc),(lb,0)])],"materials":MAT,"sections":SEC,
   "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S"} for k,(i,j) in enumerate([(0,1),(1,2),(3,2)])],
   "supports":[{"node":0,"dofs":["u","v","phi"]},{"node":3,"dofs":["u","v","phi"]}],
   "load_cases":{"LC1":{"nodal":[{"node":1,"Fx":H}]}}}
c=fem2d.run(d,5)["cases"]["LC1"]; els=c["elements"]
Rx,Ry,Mr=c["nodes"][0]["R"]
# independent statics for left column (local y=-X, M+ = tension at +X side): M(y) = -(M_R + y*Rx)
for nm,xx in (("base",0),("top",hc)):
    pass
st=els[0]["stations"]
print("left column M base/top fem2d:", st[0]["M"], st[-1]["M"], " statics:", -(Mr+0*Rx), -(Mr+hc*Rx))
print("left column N (tension+) fem2d:", st[2]["N"], " statics: N = -(Ry) [compression if reaction up]:", -Ry)
print("left column V fem2d:", st[2]["V"], " statics: V=dM/dx =", (-(Mr+hc*Rx)+(Mr))/hc)
print("beam start M:", els[1]["stations"][0]["M"], " (continuity inside-tension with column top:", st[-1]["M"],")")
bs=els[1]["stations"]
print("beam N:", bs[2]["N"], "  beam V at start:", bs[0]["V"], " beam M end:", bs[-1]["M"])
# right column: base node 3 -> top node 2 ; M end vs beam end: beam end sagging+ tension inside(bottom) -> right col local y=-X also? dir +Y so local y=-X -> tension at +X = outside for right col
rs=els[2]["stations"]; print("right col M base/top:", rs[0]["M"], rs[-1]["M"], " beam end:", bs[-1]["M"])
# node 1 equilibrium: sum of end forces global
def glob(el, k):
    e=fem2d.Model(d).els[el]; s=np.array(els[el]["end_forces"]); T=fem2d.transform(e["c"],e["s"]); return T.T@s
tot = np.zeros(3)
g0=glob(0,0); g1=glob(1,0)
tot = g0[3:6]+g1[0:3]   # end forces at node 1 on elements (node on bar); equilibrium of node: -(sum) + F = 0  -> sum = F
print("node1: sum(end forces on bars) =", tot, " must equal nodal load applied reversed: F =", [H,0,0], "-> bars carry", [-H,0,0], "?")
print("checks:", c["checks"])
