from tests.unit import test_policy_ratio_interval as p, test_tilted_attributable as t
import cleverly
print(cleverly.__file__.split("/")[-4])
for fn,args in [(t.test_two_successes,()),(p.test_empty_linear_reach,("level",False)),(p.test_empty_linear_reach,("difference",False)),(p.test_empty_interior_logit_reach,())]:
    try: fn(*args)
    except (AssertionError,AttributeError) as err:
        print(fn.__name__,args,type(err).__name__,str(err)[:360])
    else: print(fn.__name__,args,"green")
