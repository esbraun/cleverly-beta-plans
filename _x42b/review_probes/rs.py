import sys; sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x42b")
exec(open("drop_probe.py").read().split("sup=r.diagnostics")[0].replace("RS=int(sys.argv[1]) if len(sys.argv)>1 else 1000","RS=int(sys.argv[1])"))
