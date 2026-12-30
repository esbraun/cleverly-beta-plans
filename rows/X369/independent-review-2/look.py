import runpy
for key in ("high","mid","pool100"):
    print(key)
    a=runpy.run_path(f"scratch/{key}.py")
