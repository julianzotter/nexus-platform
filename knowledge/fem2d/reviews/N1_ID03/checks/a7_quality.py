import ast, sys
for fn in ("fem2d.py","benchmarks.py"):
    p="/home/claude/review_n1/fem2d-nexus/scripts/"+fn; src=open(p).read(); tree=ast.parse(src)
    print("==",fn)
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,)):
            ln=n.end_lineno-n.lineno+1
            args=[a for a in n.args.args if a.arg!="self"]
            miss=[a.arg for a in args if a.annotation is None]
            flag = []
            if ln>50: flag.append(f"LEN {ln}>50")
            if n.returns is None and n.name!="__init__": flag.append("no return hint")
            if miss: flag.append("no hint args "+",".join(miss))
            if flag or ln>30: print(f"  {n.name:16s} L{n.lineno}-{n.end_lineno} len={ln} {'; '.join(flag)}")
    # module-level mutable/global names
    for n in tree.body:
        if isinstance(n,ast.Assign): print("  global:", [t.id for t in n.targets if isinstance(t,ast.Name)])
