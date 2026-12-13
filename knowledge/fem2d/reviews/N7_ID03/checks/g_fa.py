import sys, math, warnings; warnings.simplefilter("ignore")
sys.path.insert(0,"/home/claude/review_n7/fem2d-nexus/scripts")
exec(open("n_gates.py").read().split("L=6000.0")[0])   # reuse mdl/go
L=6000.0
Z=lambda k,**kw:{"node":k,**kw}
# H1 pure settlement SSB, tiny delta 1e-6 mm
for dl in (1e-6,1e-3,1e3):
    d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"],prescribed={"v":-dl})],{"S":{}}); go(f"H1 SSB settle {dl:g} mm",d)
# H2 pure settlement, determinate frame (3-hinge portal-like: pinned+roller portal with hinge)
H=4000.0
d=mdl([(0,0),(0,H),(L,H),(L,0)],[(0,1),(1,2),(2,3)],[Z(0,dofs=["u","v"]),Z(3,dofs=["v"],prescribed={"v":-30.0})],{"S":{}},rel={1:["phi_i"]})
# portal with pin+roller is already determinate? 3 dof... nodes 4*3=12, el 3 -> hinge: fine
go("H2 portal pinned+roller (determinate) settle 30",d)
# H3 indeterminate portal fixed bases, settle 30 right base
d=mdl([(0,0),(0,H),(L,H),(L,0)],[(0,1),(1,2),(2,3)],[Z(0,dofs=["u","v","phi"]),Z(3,dofs=["u","v","phi"],prescribed={"v":-30.0})],{"S":{}})
go("H3 portal fixed bases, settle 30 (indeterminate)",d)
# H4 inclined roller settle on indeterminate (two-span, incl roller at end)
b=math.radians(25)
d=mdl([(0,0),(L,0),(2*L,0)],[(0,1),(1,2)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"]),Z(2,dofs=["v"],angle_deg=25.0,prescribed={"v":-8.0})],{"S":{}})
go("H4 two-span, inclined roller end settle 8",d)
# H5 inclined roller settle, determinate, big
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"],angle_deg=-40.0,prescribed={"v":15.0})],{"S":{}})
go("H5 SSB inclined roller -40deg settle +15",d)
# H6 temperature only determinate truss/frame
d=mdl([(0,0),(L,0),(L/2,3000.0)],[(0,1),(1,2),(2,0)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"])],{"S":{"member":[{"el":0,"type":"temp","dT_N":40.0},{"el":1,"type":"temp","dT_N":-20.0}]}},rel={0:["phi_i","phi_j"],1:["phi_i","phi_j"],2:["phi_i","phi_j"]})
go("H6 determinate truss temp only",d)
# H7 temperature only dT_M on SSB with offset coordinates
off=5e7
d=mdl([(off,off),(off+L,off)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"])],{"S":{"member":[{"el":0,"type":"temp","dT_M":30.0}]}})
go("H7 SSB dT_M only, offset 5e7 mm",d)
# H8 nodal moment only cantilever + large offset
d=mdl([(-off,off),(-off+L,off)],[(0,1)],[Z(0,dofs=["u","v","phi"])],{"S":{"nodal":[Z(1,M=1e9)]}})
go("H8 cantilever tip moment 1e9, offset -5e7",d)
# H9 nodal moment only on determinate inclined member
d=mdl([(0,0),(L*0.8,L*0.6)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"])],{"S":{"nodal":[Z(1,M=1e7)]}})
go("H9 inclined SSB nodal moment",d)
# H10 mixed stiff/soft: rigid link 1e8 EI + EA, soft spring 1e-2, settlement
d=mdl([(0,0),(L,0),(2*L,0)],[(0,1),(1,2)],[Z(0,dofs=["u","v"]),Z(2,dofs=["v"],prescribed={"v":-5.0}),Z(1,springs={"v":1e-2})],{"S":{}})
d["sections"]["R"]={"A":A*1e8,"I":I*1e8,"h":h}; d["elements"][0]["sec"]="R"
go("H10 rigid+normal, soft spring, settle 5",d)
# H11 soft section A=I=1e-3 with settlement indeterminate
d=mdl([(0,0),(L,0),(2*L,0)],[(0,1),(1,2)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"],prescribed={"v":-3.0}),Z(2,dofs=["v"])],{"S":{}},sec={"A":1e-3,"I":1e-3,"h":1.0})
go("H11 tiny section two-span settle 3",d)
# H12 huge coordinates offset 1e9 settle
d=mdl([(1e9,-1e9),(1e9+L,-1e9)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"],prescribed={"v":-50.0})],{"S":{}})
go("H12 SSB offset 1e9 settle 50",d)
# H13 settlement + temperature combined, with combination
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["v"],prescribed={"v":-5.0})],{"T":{"member":[{"el":0,"type":"temp","dT_M":20.0}]}},comb={"C":{"T":1.5}})
go("H13 SSB settle + temp combo",d)
# H14 spring-supported with settle on determinate
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,springs={"v":500.0},prescribed={"v":-5.0})],{"S":{}})
go("H14 SSB spring support with prescribed v (spring+prescr)",d)
# H15 pure settlement of cantilever tip support rotation
d=mdl([(0,0),(L,0)],[(0,1)],[Z(0,dofs=["u","v","phi"],prescribed={"phi":0.01})],{"S":{}})
go("H15 cantilever clamp rotates 0.01 rad",d)
# H16 settle of an unloaded very stiff-axial column on determinate
d=mdl([(0,0),(0,3000.0)],[(0,1)],[Z(0,dofs=["u","v"]),Z(1,dofs=["u"],prescribed={"u":4.0})],{"S":{}})
go("H16 column roller horizontal settlement 4, no load",d)
