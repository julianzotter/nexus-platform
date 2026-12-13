import sys; sys.path.insert(0,"/home/claude/review_n1/fem2d-nexus/scripts")
import fem2d
I=8.356e7
for Aval in (1e6,1e7,1e8,3e8,1e9,3e9,1e10):
    d={"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate([(0,0),(0,4000),(8000,4000),(8000,0)])],
       "materials":{"S":{"E":210000}},"sections":{"S":{"A":Aval,"I":I,"h":300}},
       "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S"} for k,(i,j) in enumerate([(0,1),(1,2),(3,2)])],
       "supports":[{"node":0,"dofs":["u","v","phi"]},{"node":3,"dofs":["u","v","phi"]}],
       "load_cases":{"LC1":{"nodal":[{"node":1,"Fx":20000}]}}}
    try:
        c=fem2d.run(d)["cases"]["LC1"]["checks"]; print(f"A={Aval:.0e} OK rcond={c['rcond_scaled']:.2e} res={c['residual']:.1e}")
    except Exception as e: print(f"A={Aval:.0e} {type(e).__name__}: {e}")
