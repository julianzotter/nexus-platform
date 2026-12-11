import sys, copy, warnings; warnings.simplefilter("ignore")
sys.path.insert(0,"/home/claude/review_n7/fem2d-nexus/scripts")
import fem2d
exec(open("i_new.py").read().split("print(\"ref")[0].split("def go")[0])
for tag,x in (("list",[1,2]),("None",None),("str","x"),("{}",{}),("int",5)):
    try: fem2d.run(x); print(tag,"ACCEPT")
    except fem2d.ModelError as e: print(tag,"ModelError",e)
    except Exception as e: print(tag,"RAW",type(e).__name__,str(e)[:80])
d=base(); d0=copy.deepcopy(d)
d["load_cases"]["G"]["member"][0].update(dir="global_Y",basis="projection"); d0=copy.deepcopy(d)
d["combinations"]={"C":{"G":1.35}}; d0=copy.deepcopy(d)
fem2d.run(d); print("input mutated:", d!=d0)
# material alpha typo + temperature -> silent zero; also elements w/o alpha but dT_M present
d=base(); d["materials"]["S"]={"E":210000.0,"alfa":1.2e-5}
d["load_cases"]["G"]["member"]=[{"el":"E1","type":"temp","dT_M":30.0}]
d["supports"]=[{"node":"A","dofs":["u","v","phi"]},{"node":"B","dofs":["v"]}]
r=fem2d.run(d)["cases"]["G"]; print("alpha typo 'alfa' temp load: RA",r["nodes"]["A"]["R"][1], "M0", r["elements"][0]["stations"][0]["M"])
d=base(); d["nodes"][0]["z"]=5.0; d["sections"]["P"]["Iy"]=1.0; d["materials"]["S"]["nu"]="x"
print("extra node/section/material keys accepted:", bool(fem2d.run(d)))
