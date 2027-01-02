"""Record objects handed to a caution printer that hold no findings field, and names lost to equal keys."""
import traceback,os
import cleverly._cautions as ca
LOG=open(f"out/missing-{os.getpid()}.txt","a")
def chk(item,src,fn):
    if not hasattr(item,src+"cautions") or not hasattr(item,src+"assumptions"):
        fr=[f for f in traceback.extract_stack() if "src/cleverly" in f.filename and "_cautions.py" not in f.filename]
        f=fr[-1] if fr else traceback.extract_stack()[-4]
        LOG.write(f"{fn} {type(item).__name__} src={src!r} {f.filename.split('cleverly/')[-1]}:{f.lineno}\n"); LOG.flush()
_l=ca.lines
def lines(items,*a,**k):
    items = list(items.items()) if hasattr(items,"items") else list(items)
    for _,v in items: chk(v,"","lines")
    return _l(items,*a,**k)
ca.lines=lines
_e=ca.export
def export(item,prefix="",*,source=""):
    if item is not None: chk(item,source,"export")
    return _e(item,prefix,source=source)
ca.export=export
