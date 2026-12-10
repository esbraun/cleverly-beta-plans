"""X174 p07: future_treatment statistic at large effects and the spread of power draws (tmle 4b50873d).

(a) which test path the control fit's Wald test takes (interval_scale, policy), and the
    reported z against value / plugin SE for b in (0.5, 1, 2, 5).
(b) b = 0.5 on the p01 panel over 40 independent noise draws: distribution of z, value, SE.
"""
from __future__ import annotations

import numpy as np

from cleverly.inference import influence
import p01_future_treatment as p01

seen = []
_orig = influence.ParameterEstimate._plugin_wald_test


def spy(self, null):
    t = _orig(self, null)
    seen.append((self.interval_scale, self.policy is not None, self.reference_df,
                 self.psi, self._plugin_std_error(), t.statistic))
    return t


influence.ParameterEstimate._plugin_wald_test = spy

f, rng = p01.panel(1500, 1)
res = p01.fit(f)
for b in (0.5, 1.0, 2.0, 5.0):
    seen.clear()
    c = f["Y1"].to_numpy() + b * f["A2"].to_numpy() + rng.normal(size=len(f))
    r = p01.run(res, c)
    s = seen[-1]
    print(f"(a) b={b}: reported z={r.statistic:.4f}  value={r.values[0]:+.4f} se={r.standard_errors[0]:.4f} "
          f"value/se={r.values[0] / r.standard_errors[0]:.2f}  interval_scale={s[0]} policy={s[1]} df={s[2]} "
          f"plugin_se={s[4]:.4f}")
zs, vs, ses = [], [], []
for k in range(40):
    g = np.random.default_rng(1000 + k)
    c = f["Y1"].to_numpy() + 0.5 * f["A2"].to_numpy() + g.normal(size=len(f))
    r = p01.run(res, c)
    zs.append(r.statistic); vs.append(r.values[0]); ses.append(r.standard_errors[0])
zs, vs, ses = map(np.asarray, (zs, vs, ses))
print(f"(b) b=0.5, 40 draws: z mean {zs.mean():.2f} sd {zs.std():.2f} min {zs.min():.2f} max {zs.max():.2f}; "
      f"value mean {vs.mean():+.3f} sd {vs.std():.3f}; se mean {ses.mean():.4f} sd {ses.std():.4f}; "
      f"share z>1.96 {np.mean(np.abs(zs) > 1.96):.2f}")
