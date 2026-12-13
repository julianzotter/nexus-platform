import sys, math
sys.path.insert(0, "/home/claude/review_n5/fem2d-nexus/scripts")
import fem2d
E, A, I, h = 210000.0, 5380.0, 8.356e7, 300.0
L=6000.0
def mk(sup, member=None, nodal=None, extra=None):
    d={"nodes":[{"id":0,"x":0,"y":0},{"id":1,"x":L,"y":0}],"materials":{"S":{"E":E,"alpha":1.2e-5}},"sections":{"S":{"A":A,"I":I,"h":h}},
      "elements":[{"id":0,"i":0,"j":1,"mat":"S","sec":"S","release":[]}],"supports":sup,
      "load_cases":{"LC1":{"member":member or [],"nodal":nodal or []}}}
    return d
for tag,load in (("settle only",None),("settle+load",[{"node":1,"Fy":-1000.0}])):
    d=mk([{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"],"angle_deg":30.0,"prescribed":{"v":-4.0}}], nodal=load or [])
    for strict in (False,):
        r=fem2d.run(d,strict=False)["cases"]["LC1"]
        print(tag, r["checks"], r["nodes"][0]["R"], r["nodes"][1]["R"])
