import sys, math, warnings; warnings.simplefilter("ignore")
sys.path.insert(0,"/home/claude/review_n5/fem2d-nexus/scripts")
import fem2d
E,A,I,h=210000.0,5380.0,8.356e7,300.0; EI=E*I; al=1.2e-5
def mdl(nodes, els, sup, lcs, comb=None, sec=None, rel=None):
    d={"nodes":[{"id":k,"x":x,"y":y} for k,(x,y) in enumerate(nodes)],"materials":{"S":{"E":E,"alpha":al}},
       "sections":{"S":sec or {"A":A,"I":I,"h":h}},
       "elements":[{"id":k,"i":i,"j":j,"mat":"S","sec":"S","release":(rel or {}).get(k,[])} for k,(i,j) in enumerate(els)],
       "supports":sup,"load_cases":lcs}
    if comb: d["combinations"]=comb
    return d
def go(tag,d,ref=None):
    try:
        r=fem2d.run(d)["cases"]; k=list(r)[-1]; c=r[k]; ck=c["checks"]
        msg=f"OK  {k}: rel_force={ck['rel_force']:.1e} rel_moment={ck['rel_moment']:.1e} closure={ck['field_closure']:.1e} rcond={ck['rcond_scaled']:.1e}"
        if ref: msg+="  "+ref(c)
    except Exception as e: msg=f"{type(e).__name__}: {str(e)[:150]}"
    print(f"{tag:55s} {msg}")
L=6000.0
# G1 settlement of middle support, two-span (indeterminate): R_B = -? ; vary delta
for dl in (5.0,500.0,5e4,1e6):
    d=mdl([(0,0),(L,0),(2*L,0)],[(0,1),(1,2)],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"],"prescribed":{"v":-dl}},{"node":2,"dofs":["v"]}],{"S":{}})
    go(f"G1 two-span settle mid d={dl:g}",d,lambda c:f"RB={c['nodes'][1]['R'][1]:.6e} ref={-6*EI*dl/L**3*2:.6e}")
# G1b: determinate: SSB with end settle (rigid body) / cantilever settle
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"],"prescribed":{"v":-50.0}}],{"S":{}})
go("G1b SSB, B settles 50 (determinate, no load)",d)
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"],"prescribed":{"v":-20.0}}],{"S":{}})
go("G1c cantilever fixed support settles 20, no load",d)
# G2 temperature
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["u","v","phi"]}],{"S":{"member":[{"el":0,"type":"temp","dT_N":30.0}]}})
go("G2a fixed-fixed dT_N=30 (N=-EAalpha dT)",d,lambda c:f"N={c['elements'][0]['stations'][3]['N']:.6e} ref={-E*A*al*30:.6e}")
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}],{"S":{"member":[{"el":0,"type":"temp","dT_M":20.0,"dT_N":10.0}]}})
go("G2b SSB dT_M=20,dT_N=10 (determinate, no reactions)",d)
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v"]}],{"S":{"member":[{"el":0,"type":"temp","dT_M":20.0}]}})
go("G2c propped cantilever dT_M=20",d,lambda c:f"M0={c['elements'][0]['stations'][0]['M']:.6e} ref={-1.5*EI*al*20/h:.6e}")
# G3 nodal moment only
d=mdl([(0,0),(L,0),(2*L,0)],[(0,1),(1,2)],[{"node":0,"dofs":["u","v"]},{"node":2,"dofs":["v"]}],{"S":{"nodal":[{"node":1,"M":1e7}]}})
go("G3a SSB (2 el) nodal moment at mid",d,lambda c:f"RA={c['nodes'][0]['R'][1]:.6e} ref={-1e7/(2*L):.6e}")
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}],{"S":{"nodal":[{"node":1,"M":1e7}]}})
go("G3b SSB nodal moment at end B",d,lambda c:f"RA={c['nodes'][0]['R'][1]:.6e} ref={-1e7/L:.6e}")
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]}],{"S":{"nodal":[{"node":1,"M":1e7}]}})
go("G3c cantilever nodal moment tip only",d,lambda c:f"phi={c['nodes'][1]['u'][2]:.6e} ref={1e7*L/EI:.6e}")
# G4 stiff/soft mix
d=mdl([(0,0),(L,0),(2*L,0)],[(0,1),(1,2)],[{"node":0,"dofs":["u","v","phi"]}],{"S":{"nodal":[{"node":2,"Fy":-1e4}]}})
d["sections"]["T"]={"A":1e12,"I":1e16,"h":300.0}; d["elements"][0]["sec"]="T"
go("G4a rigid (1e4x EI) + normal beam cantilever",d,lambda c:f"v={c['nodes'][2]['u'][1]:.6e}")
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"springs":{"v":1e-3}}],{"S":{"nodal":[{"node":1,"Fy":-1e4}]}})
go("G4b very soft spring k=1e-3 N/mm at tip",d,lambda c:f"v={c['nodes'][1]['u'][1]:.6e}")
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"springs":{"v":1e12}}],{"S":{"nodal":[{"node":1,"Fy":-1e4}]}})
go("G4c very stiff spring k=1e12 at tip",d)
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]}],{"S":{"nodal":[{"node":1,"Fy":-1e-6}]}})
go("G4d tiny load 1e-6 N",d)
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]}],{"S":{"nodal":[{"node":1,"Fy":-1e12}]}})
go("G4e huge load 1e12 N",d)
d=mdl([(1e7,1e7),(1e7+L,1e7)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]}],{"S":{"nodal":[{"node":1,"Fy":-1e4}]}})
go("G4f coordinates offset 1e7 mm",d,lambda c:f"v={c['nodes'][1]['u'][1]:.6e} ref={-1e4*L**3/(3*EI):.6e}")
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]}],{"S":{"nodal":[{"node":1,"Fy":-1e4}]}},sec={"A":1e-3,"I":1e-3,"h":1.0})
go("G4g tiny section A=I=1e-3 (soft)",d)
# G5 many LCs + combos
lcs={f"LC{k}":{"member":[{"el":0,"type":"dist","q1":-float(k+1)}],"nodal":[{"node":1,"Fy":-100.0*k}]} for k in range(40)}
comb={f"C{k}":{f"LC{k}":1.35,f"LC{(k+1)%40}":1.5,f"LC{(k+2)%40}":0.9} for k in range(40)}
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["v"]}],lcs,comb)
go("G5 40 LC + 40 combos",d)
# G6 truss only nodal load, tiny
d=mdl([(0,0),(3000,0),(1500,2000)],[(0,1),(0,2),(1,2)],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"]}],{"S":{"nodal":[{"node":2,"Fx":4000.0,"Fy":-10000.0}]}},rel={0:["phi_i","phi_j"],1:["phi_i","phi_j"],2:["phi_i","phi_j"]})
go("G6 triangle truss",d)
# G7 zero-load LC and zero combination
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]}],{"S":{}},{"C":{"S":1.0}})
go("G7 empty load case + combo",d)
# G8 sloped support with load and settlement (valid)
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v"]},{"node":1,"dofs":["v"],"angle_deg":30.0,"prescribed":{"v":-4.0}}],{"S":{}})
go("G8 inclined roller settlement only (determinate)",d)
# G9 temp only, determinate frame hinge mechanism-free: Gerber
d=mdl([(0,0),(L,0)],[(0,1)],[{"node":0,"dofs":["u","v","phi"]},{"node":1,"dofs":["u","v","phi"]}],{"S":{"member":[{"el":0,"type":"temp","dT_N":-40.0,"dT_M":15.0}]}})
go("G9 fixed-fixed dT_N and dT_M",d)
