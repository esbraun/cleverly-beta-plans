"""Replace one function body in memory, restore even on failure."""
import inspect,warnings
from tests.unit import test_longitudinal_mixed_clusters as t
from cleverly.longitudinal import estimator as e
from cleverly.inference import cluster as c
warnings.simplefilter("ignore")
def mutate(label,fn,old,new,test):
    code=fn.__code__
    source=inspect.getsource(fn)
    assert old in source
    loc={}
    exec("from __future__ import annotations\n"+source.replace(old,new),fn.__globals__,loc)
    try:
        fn.__code__=loc[fn.__name__].__code__
        test()
    except Exception as err:
        print(label,test.__name__,type(err).__name__,str(err)[:90],flush=True)
    else:
        print("SURVIVED",label,flush=True)
    finally:
        fn.__code__=code
a=e._plan_arms
b=e._follow_arms
mutate("assignment only",a,"policy = fit.policy[j] if fit.policy else None","policy = None",t.test_support)
mutate("tolerance",a,"codes] > 0","codes] > 1e-10",t.test_controls)
mutate("skip drawn",a,"restricted |=","restricted = restricted or False and",t.test_support)
mutate("current retention",a,"uncensored_through(j)","uncensored_through(time)",t.test_censor)
mutate("last plan",b,"in fits for","in fits[-1:] for",lambda:t.test_contributors((0,t.Q)))
mutate("whole tuple",b,"if data.cluster is None:","if any(f.policy for f in fits):",lambda:t.test_contributors((t.Q,t.Q)))
mutate("ratio",a,"following &= present","following &= present\n        if fit.node_ratio is not None: following &= fit.node_ratio[:,j]==1",t.test_shift)
mutate("raw count",c._effective_on,"_arm_count(arm, weights, codes, rows)","float(len(np.unique(codes[arm])))",t.test_weight)
mutate("raw guard",c.cluster_inference_status,"effective.effective >=","effective.count >=",t.test_guard)
mutate("policy fallback",a,"restricted = False","if any(p is not None for p in fit.policy): return ()\n    restricted = False",lambda:t.test_first_fixed(t.LTMLE,t.Q))
mutate("outcome scale",a,"restricted = False","if data.family == 'gaussian': return ()\n    restricted = False",t.test_controls)
mutate("omit prefix",a,"tuple(prefixes)","tuple(prefixes[-1:])",t.test_support)
mutate("reset history",a,"following &= present","following = present.copy()",t.test_support)
mutate("ignore fixed",a,"following &= data.node_codes(time) == assignment[:, j]","following &= present",t.test_reverse)
mutate("attach unrestricted",a,"if restricted else ()","if True else ()",lambda: t.np.testing.assert_equal(e._follow_arms((r:=t.fit((t.Q,t.Q))).data,tuple(r.fits.values())),()))
