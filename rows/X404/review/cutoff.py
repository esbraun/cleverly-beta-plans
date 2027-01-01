"""Method and limits at correlations .29, .3 and .31 in 47 units. Argument: path of probes/cutoff.py."""
import sys
s=open(sys.argv[1]).read()
exec(s.split("# Decision-only")[0].replace("print(r, d","0 and print(r, d")) 
bad=0;tot=0
for r in (.29,.3,.31):
    arms = {k: replace(make_estimate(k, p, ic, n=40, scale="level", rule_widened=False),bounds=(0., 1.)) for k, p, ic in (("a", .4, u), ("b", .2, r*u + np.sqrt(1-r*r)*v))}
    f=lambda d: linear_functional(arms,{"a":d,"b":-d},n=40,name="z",scale="difference")
    ref=f(1.)
    for d in (7.,1/7,365.25,.1,3.,60.,1e-17,1e17,*range(2,41)):
        z=f(d); tot+=1; bad+= z.interval_scale!=ref.interval_scale or not np.allclose(np.array(z.plugin_interval)/d,ref.plugin_interval,rtol=2e-12)
print('cutoff bad',bad,'of',tot)
