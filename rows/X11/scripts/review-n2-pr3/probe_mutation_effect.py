"""Show that the mutations M1 (no regression of the long moment on W_{-j}) and M4 (contrast
read as a value) move the uniform benchmark of a fit, so a passing test suite under them means
no test pins the fit-level path.  Run with PYTHONPATH pointing at the mutated or original src."""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle-n2b")
warnings.simplefilter("ignore")
import cleverly
from tests.unit import _learned_rule_support as support
from cleverly.sensitivity import omitted_variable as ov
from cleverly.interventions import Static
from sklearn.linear_model import LinearRegression
print(cleverly.__file__)
r = support.learned_tmle(estimands=["ey_optimal_rule", "ate_optimal_rule"], interventions=[Static(0)]).fit(
    support.law_frame(), outcome="Y", treatment="A", covariates=support.COVARIATES).single()
for est in ("ey_optimal_rule[learned rule]", "ate_optimal_rule[learned rule vs always 0]"):
    b = ov.benchmark(r, ["W2"], estimand=est, nu_regressor=LinearRegression(), random_state=0)
    print(est, "gain_d", round(b.gain_d, 6), "nu2_long", round(b.nu2_long, 6), "nu2_short", round(b.nu2_short, 6))
