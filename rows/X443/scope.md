# X443: withheld mean differences through derived estimates

Left over from X438, whose repair covers the usual calls. These cases need unusual input.

- **Major.** Identity contrasts lose level history. Reusing derived risks in an estimate mapping can expose all three intervals despite a withheld pair. Ordinary direct contrasts avoid this.
- **Major.** A restored sibling can override a matching refusal without `_level_loss`. Reproduced by combining estimate mappings. A genuine fit also stores conflicting statuses at extreme spacing, with `_level_loss` retained. Distinguish those cases before changing precedence.
- **Minor.** Tiny offsets and nearly opposite weights can be classified as subtraction, changing the point or withholding unnecessarily. Possible with adjustments and numerical gradients.
- **Minor.** A nonlinear function tangent to subtraction at the fitted risks can inherit its special interval. Local values and slopes cannot establish functional identity.
- Investigate provenance and explicit contrast information. An equal-risk evaluation can reject some false matches but may evaluate outside the callable's domain.

### Reproduction
The synthetic weighted hazard fit below uses the existing stored-refusal fixture pattern. Each output reports the point followed by interval availability on the three routes.

```python
from dataclasses import replace
from tests.unit.test_constant_level import _event_paths
from tests.unit.test_level_bound import spaced
from cleverly.inference import Transform
from cleverly.inference.results import transform_estimate
f = _event_paths()
a,b = [f"risk_regimen[{k} @ t=3]" for k in ("two","one")]
d = "ate_regimen[two vs one @ t=3]"
h = replace(f[d], inference="constant_node_plugin", _level_loss=None)
g = replace(f, estimates={**f.estimates, d:h})
T = Transform.range_logit(-1,1)
def show(r, fn=lambda x:x[0]-x[1]):
    p = r.contrast(fn,[a,b])
    q = r.contrast(fn,[a,b],transform=T)
    print(p.psi, *(x.supplies_inference for x in (p,q,transform_estimate(p,T))))
e = {k:g.contrast(lambda x:x[0],[k],scale="level") for k in (a,b)}
show(replace(g,estimates={**g.estimates,**e}))  # True True True
show(replace(f,estimates={**f.estimates,"other":h}))  # True False False
show(f,lambda x:x[0]-x[1]+5e-10)  # offset lost
show(f,lambda x:2*(x[0]-x[1])+5e-10)  # False False False
show(f,lambda x:x[0]-(1-1e-8)*x[1])  # False False False
show(f,lambda x:x[0]-x[1]+(x[0]-f[a].psi)**2)  # True False False
r = spaced.__wrapped__()[1](1e-150)
for k,p in r.estimates.items():
    if p.components: print(k,p._restored,p.inference)
```
