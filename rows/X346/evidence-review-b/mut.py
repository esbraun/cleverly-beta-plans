"""pytest plugin: MUT env selects a mutation."""
import os, pytest
M=os.environ.get("MUT","")
import cleverly.learners._settled as s, cleverly.study as st
orig=s.own_copy
if M=="nodesign":
    from cleverly.study import CausalStudy
    def oc(v,memo):
        return v if type(v).__name__.endswith(("Treatment","ExternalData","Design")) else orig(v,memo)
    st.own_copy=oc
elif M=="noinstalled": s._INSTALLED=frozenset()
elif M=="nothaw": s._thawed=lambda p,m,seen:p
elif M=="noidentify":
    from cleverly.study import CausalStudy, IdentifiedEffect
    f=CausalStudy.identify
    def ident(self,*a,**k):
        st.own_copy=lambda v,m:v
        try: return f(self,*a,**k)
        finally: st.own_copy=orig
    CausalStudy.identify=ident
elif M=="norunning":
    class V:
        def get(self): return None
        def set(self,x): return None
        def reset(self,x): pass
    s._RUNNING=V()
elif M=="leakheld":
    # wrapper does not clear the held memo
    real=s._HELD
    class V:
        def get(self): return real.get()
        def set(self,x): return real.set(real.get() if x is None else x)
        def reset(self,t): real.reset(t)
    s._HELD=V()
elif M=="extend":
    class P(dict):
        pass
    s.dict=lambda x=None: x if isinstance(x,dict) and x else {}
elif M=="arrshare":
    import numpy as np
    def oc(v,memo): return v if isinstance(v,np.ndarray) else orig(v,memo)
    s.own_copy=oc; st.own_copy=oc
elif M=="outer":
    pass
