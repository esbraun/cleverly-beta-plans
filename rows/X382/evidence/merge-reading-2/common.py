from pathlib import Path
import sys, warnings, cleverly, io, contextlib
tree=sys.argv[1]
here=Path(__file__).resolve().parent
first=here.parents[1]/"merge-reading"
assert Path(cleverly.__file__).resolve()==Path(tree,"src/cleverly/__init__.py").resolve()
warnings.simplefilter("ignore")
def save(name,fn):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):
        print(tree,"import verified")
        fn()
    (here/(name+".txt")).write_bytes(buf.getvalue().encode())
    print(buf.getvalue())
