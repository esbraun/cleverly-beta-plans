"""In-memory cut comparison. Preserve main's unit counting and loading."""
from ordinary import cohort, fit, np, models
import cleverly.inference.node_variance as nv

original = nv._significant

def gaps(x):
    i = np.argsort(-x)
    a,b = x[i[:-1]],x[i[1:]]
    cut = (np.isinf(a) & np.isfinite(b)) | (b < a*(1-1e-12))
    out = np.empty_like(x)
    out[i] = len(x)-np.cumsum(np.r_[False,cut])
    return out

def apart(x):
    return x

def run():
    for model in models:
        for a,b,w,v in [(62,49,.1,.4-.3),(62,49,.3,.1+.2),(66,53,.1,.4-.3)]:
            for scale in (1,3,7,10,.1,100):
                d = cohort(a,b,w,v)
                d.wt *= scale
                for method in (original,gaps,apart):
                    nv._significant = method
                    se = [fit(d,model,i)[0].std_error for i in (None,1041002,1041003)]
                    print(model,a,b,w,scale,method.__name__,*(round(x,8) for x in se),flush=True)

if __name__ == "__main__":
    run()
