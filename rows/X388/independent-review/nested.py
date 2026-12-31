from tests.studies import projection_compositions as P
import cleverly
print(cleverly.__file__)
for g in P.GROUPS:
    g=P.GROUPS[g] if isinstance(P.GROUPS,dict) else g
    if g.bootstrap:
        print(g.label if hasattr(g,'label') else g, flush=True)
        try:
            for k in (0,1,2):
                f,_=P.draw_from_seed(g.label,g.n if hasattr(g,'n') else 4000,k); r=P._fit(g,f,k); print('ok',k,flush=True)
        except Exception as e: print(type(e).__name__,str(e)[:200])
