"""X159 p09: Monte Carlo spread of the default band's critical value (1,000 Rademacher draws).

Same fit as p08. For grids of 1, 3 copies of one point, 2 close points and 7 points, the
critical value over 200 seeds of the multiplier draws: its spread and how often it falls below
the pointwise 1.96, where the band is narrower than the pointwise intervals it should contain.
"""
import os, sys, warnings
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p08_band.py")).read().split("names = list")[0])
for label, g in (("3 copies of one point", [0.2, 0.2, 0.2]), ("2 close points", [0.2, 0.21]),
                 ("7 points", list(np.linspace(-0.9, 0.9, 7)))):
    cs = np.array([curve_model_c for curve_model_c in (
        fit.effect_curve(grid={"x1": g}, random_state=s).band.critical_value for s in range(200))])
    print(f"{label}: median {np.median(cs):.3f}, 5-95% [{np.quantile(cs, .05):.3f}, {np.quantile(cs, .95):.3f}], below 1.96 in {np.mean(cs < 1.96):.0%}")
