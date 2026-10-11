import sys

for p in sys.argv[1:]:
    s = open(p, encoding="utf-8").read()
    s = s.replace("\x08ar Q", "\\bar Q")
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print(p, s.count("\x08"), s.count("\\mid \\bar Q(a, W)"))
