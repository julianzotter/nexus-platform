import sys, math, warnings; warnings.simplefilter("ignore")
sys.path.insert(0,"/home/claude/review_n7/fem2d-nexus/scripts")
exec(open("n_gates.py").read().split("L=6000.0")[0])
L=6000.0;H=4000.0
Z=lambda k,**kw:{"node":k,**kw}
d=mdl([(0,0),(0,H),(L,H),(L,0)],[(0,1),(1,2),(2,3)],[Z(0,dofs=["u","v"]),Z(3,dofs=["u","v"],prescribed={"v":-30.0})],{"S":{}},rel={1:["phi_i"]})
go("H2 three-hinge portal (determinate) settle v=-30",d)
d=mdl([(0,0),(0,H),(L,H),(L,0)],[(0,1),(1,2),(2,3)],[Z(0,dofs=["u","v"]),Z(3,dofs=["u","v"],prescribed={"u":12.0})],{"S":{}},rel={1:["phi_i"]})
go("H2b three-hinge portal horizontal spread 12",d)
