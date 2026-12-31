import importlib.util, json, os, sys, functools, atexit, collections
import importlib
T=importlib.import_module("cleverly.estimators.tmle"); I=importlib.import_module("cleverly.estimators.iptw"); K=importlib.import_module("cleverly.estimators._estimand_kinds")
s=importlib.util.spec_from_file_location("cleverly.estimators._old_kinds","main/src/cleverly/estimators/_estimand_kinds.py")
O=importlib.util.module_from_spec(s); sys.modules[s.name]=O; s.loader.exec_module(O)
C=collections.Counter(); F=open(f"/tmp/rv/out/{os.getpid()}.jsonl","a")
def log(k,**d): F.write(json.dumps({"k":k,"t":os.environ.get("PYTEST_CURRENT_TEST"),**d},default=str)+"\n"); F.flush()
newk=K.point_estimand_kind; newr=K.point_arms_read
def kind(name,**kw):
    n=newk(name,**kw); o=O.point_estimand_kind(name,**kw); C["kind"]+=1
    C["kind:"+name.split("[")[0]]+=1
    if repr(n)!=repr(o): log("kind",name=name,new=n,old=o)
    return n
def reads(names,data,est,ref=0.0):
    names=list(names); n=newr(names,data,est,ref); o=O.point_arms_read(names,data,est); C["reads"]+=len(names)
    if repr(n)!=repr(o): log("reads",new=n,old=o)
    return n
T.point_estimand_kind=kind; T.point_arms_read=reads; I.point_arms_read=reads
last=[None]
chk=K._check_parameter_names
def check(entries):
    e=list(entries); last[0]=[a for a,_ in e]
    try: chk(iter(e))
    except Exception as x: log("refused",msg=str(x)); raise
K._check_parameter_names=check
def wrap(cls):
    f=cls._retarget_detailed
    @functools.wraps(f)
    def g(self,data,nuisance,**kw):
        out=f(self,data,nuisance,**kw); names=list(out[0]); al=last[0]
        from cleverly.targets import TARGETS; from cleverly.targets.builtin import BUILTIN_TARGETS
        C["fit:"+self._axis+(":strata" if data.has_strata else "")+":"+type(self).__name__]+=1
        extra=[a for a in al if a not in names]; miss=[a for a in names if a not in al]
        if extra or miss: log("alias",extra=extra,miss=miss,req=kw.get("estimands"),cls=type(self).__name__,axis=self._axis)
        elif al!=names: C["order"]+=1
        else: C["same"]+=1
        return out
    cls._retarget_detailed=g
wrap(T.TMLE); wrap(I.AdaptiveIPTW)
atexit.register(lambda: log("count",**C))
