"""Silent-failure / input validation probes."""
import sys, math, numpy as np
sys.path.insert(0, "/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0; EI=E*I
MAT = {"S": {"E": E, "alpha": 1.2e-5}}
def mk(nodes, els, sup, member=None, nodal=None, sec=None):
    return {"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate(nodes)], "materials":MAT, "sections":sec or {"S":{"A":A,"I":I,"h":h}},
            "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S","release":r} for k,(i,j,r) in enumerate(els)],
            "supports":sup, "load_cases":{"LC1":{"member":member or [], "nodal":nodal or []}}}
L=6000.0
sup=[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}]
def Rv(d):
    try:
        c=fem2d.run(d)["cases"]["LC1"]; return f"R_A={c['nodes'][0]['R'][1]:.6g} R_B={c['nodes'][1]['R'][1]:.6g} Mmid={c['elements'][0]['stations'][5]['M']:.6g}"
    except Exception as e: return f"{type(e).__name__}: {e}"
base=lambda ld, nodes=[(0,0),(L,0)]: mk(nodes,[(0,1,[])],sup,[ld])
print("expected for q=10 N/mm down vertical on horizontal beam: R=30000 M=4.5e7")
print("T1 correct input                  :", Rv(base({"el":0,"type":"dist","q1":-10.0})))
print("T2 typo key 'q' instead of 'q1'   :", Rv(base({"el":0,"type":"dist","q":-10.0})))
print("T3 typo type 'udl'                :", Rv(base({"el":0,"type":"udl","q1":-10.0})))
print("T4 dir 'global_y' (lowercase)     :", Rv(base({"el":0,"type":"dist","dir":"global_y","q1":-10.0}, [(0,0),(L*math.cos(.5),L*math.sin(.5))])))
print("   same with 'global_Y'           :", Rv(base({"el":0,"type":"dist","dir":"global_Y","q1":-10.0}, [(0,0),(L*math.cos(.5),L*math.sin(.5))])))
print("T5 point load global dir w/ Py on inclined member (expect same as P key):")
nd=[(0,0),(L*math.cos(.5),L*math.sin(.5))]
print("   Py + dir global_Y              :", Rv(base({"el":0,"type":"point","dir":"global_Y","Py":-1e4,"a":2000.0}, nd)))
print("   P  + dir global_Y              :", Rv(base({"el":0,"type":"point","dir":"global_Y","P":-1e4,"a":2000.0}, nd)))
print("   expected R_A = P*(1-a/L')... (vertical) :", 1e4*(L*math.cos(.5)-2000*math.cos(.5))/(L*math.cos(.5)), "(=P*(L-a)/L)")
print("T6 p1/p2 axial with dir global_X (should be decomposed):")
print("   ", Rv(base({"el":0,"type":"dist","dir":"global_X","p1":-10.0}, nd)))
print("T7 point load a > L               :", Rv(base({"el":0,"type":"point","Py":-1e4,"a":8000.0})))
print("T8 dist a>b                       :", Rv(base({"el":0,"type":"dist","q1":-10.0,"a":4000.0,"b":1000.0})))
print("T9 dist b > L                     :", Rv(base({"el":0,"type":"dist","q1":-10.0,"a":0.0,"b":9000.0})))
print("T10 temp dT_M w/o section h (h defaults 1.0):")
d=mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["u","v","phi"]}],[{"el":0,"type":"temp","dT_M":10.0}],sec={"S":{"A":A,"I":I}})
c=fem2d.run(d)["cases"]["LC1"]; print("   M =",c["elements"][0]["stations"][5]["M"], " expected EI*alpha*dT/h =", EI*1.2e-5*10/h)
print("T11 zero-length element           :", end=" ")
try: fem2d.run(mk([(0,0),(0,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]}]))
except Exception as e: print(type(e).__name__, e)
print("T12 unknown dof name 'w'          :", end=" ")
try: fem2d.run(mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","w"]}]))
except Exception as e: print(type(e).__name__, e)
print("T13 unknown release name          :", end=" ")
try: fem2d.run(mk([(0,0),(L,0)],[(0,1,["phi_k"])],[{"node":0,"dofs":["u","v","phi"]}]))
except Exception as e: print(type(e).__name__, e)
print("T14 combination refs unknown LC   :", end=" ")
try:
    d=mk([(0,0),(L,0)],[(0,1,[])],sup); d["combinations"]={"C":{"NOPE":1.0}}; fem2d.run(d)
except Exception as e: print(type(e).__name__, e)
print("T15 projection basis with dir local_y (no effect?):", Rv(base({"el":0,"type":"dist","dir":"local_y","basis":"projection","q1":-10.0})))
print("T16 negative spring k=-1e9        :", end=" ")
try:
    d=mk([(0,0),(L,0)],[(0,1,[])],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"springs":{"v":-1e9}}],nodal=[{"node":1,"Fy":-1e4}]); c=fem2d.run(d)["cases"]["LC1"]; print("no error, v_tip", c["nodes"][1]["u"][1])
except Exception as e: print(type(e).__name__, e)
print("T17 gate not enforced: rel_force/ field_closure only reported (code has raise only for residual) -> see grep")
