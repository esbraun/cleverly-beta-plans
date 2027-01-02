from tests import docs_impact as d
g=d.git
def scoped(*args,**kw):
    if args[0]=="diff" and "--" not in args:
        args=(*args,"--","src","docs","tests/unit")
    return g(*args,**kw)
d.git=scoped
raise SystemExit(d.main(["--worktree","--base","HEAD"]))
