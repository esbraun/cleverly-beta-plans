import sys, traceback, contextlib, io
from pathlib import Path
for name in sys.argv[2:]:
    out=io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            exec(Path("scratch",name+".py").read_text(),{})
    except Exception: traceback.print_exc()
    print(name,out.getvalue())
    Path("scratch",name+"-"+sys.argv[1]+".txt").write_text(out.getvalue(),newline="\n")
