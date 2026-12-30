from common import *
import importlib.util
spec=importlib.util.spec_from_file_location("cleverly.base","tmle/src/cleverly/effect_curves.py")
import sys
base=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=base
spec.loader.exec_module(base)
def versions(d,scale="difference",**kw):
 calls=[]
 fn=ec.score_assessment
 ec.score_assessment=lambda *a,**k:calls.append((a,k))
 try: assess(d,scale,**kw)
 finally: ec.score_assessment=fn
 (f,D,s),k=calls[0]
 return [lambda mod=m,**scores:mod.score_assessment(f,D,scores or s,**k) for m in (base,ec)]
