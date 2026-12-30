import numpy as np, warnings
warnings.simplefilter("ignore")
from cleverly import effect_curves as ec
from tests.unit.test_score_silent_cells import frame, pattern, assess
from cleverly.inference.results import smooth_contrast,estimate_covariance
I,B,R="calibration[(intercept)]","calibration[S]","risk_difference"
def hold(d,scale="difference",**kw):
    calls=[]
    fn=ec.score_assessment
    ec.score_assessment=lambda *a,**k:calls.append((a,k))
    try: assess(d,scale,**kw)
    finally: ec.score_assessment=fn
    (f,D,s),k=calls[0]
    return lambda **scores:fn(f,D,scores or s,**k)
new=hasattr(ec,"_axis")
