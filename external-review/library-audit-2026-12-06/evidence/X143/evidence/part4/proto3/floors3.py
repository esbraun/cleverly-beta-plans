"""Re-measure every mutation floor of the plug-in limits suite (M1-M12) and M20, on main and on
the rev 3 prototype (``stream3.install``). Each mutation is the test's own patch, copied."""
import sys
import warnings
from dataclasses import replace
from typing import Any

import numpy as np
import pytest

warnings.simplefilter("ignore")
import cleverly.sensitivity._mechanism_stack as ms  # noqa: E402
import cleverly.sensitivity.omitted_variable as ov  # noqa: E402
import stream3  # noqa: E402
import tests.unit.test_omitted_variable_plugin_limits as L  # noqa: E402
import tests.unit.test_omitted_variable_plugin_second_order as S  # noqa: E402
from cleverly.estimators._nuisance import Propensity, Truncation  # noqa: E402

J, X = L._jackknife_deviations, L._exact_deviations


def m2(p):
    o = ms.LogisticStack.information
    p.setattr(ms.LogisticStack, "information", lambda self, rows, w: o(self, rows, np.ones_like(w)))
    return [(X(L.W1W), L.M2_EXACT_FLOOR), (J(L._jackknife_cases("binary", "multinomial")), L.M2_JACKKNIFE_FLOOR)], [(X(L.W1), L.ATOL)]


def m3(p):
    o = ms._stacks
    def f(*a):
        out = o(*a)
        return out if isinstance(out, ms.MechanismRefusal) else [replace(x, train=x.test) for x in out]
    p.setattr(ms, "_stacks", f)
    return [(J(L.CROSS_FIT_JACKKNIFE), L.M3_JACKKNIFE_FLOOR)], [(J(L._jackknife_cases("ridge-in-sample")), L.RTOL)]


def m7(p):
    o = ms.LogisticStack.information
    def f(self, rows, w):
        u = o(self, rows, w) - self.penalty
        return np.asarray(u * len(w) / len(rows) + self.penalty)
    p.setattr(ms.LogisticStack, "information", f)
    return [(J(L.CROSS_FIT_JACKKNIFE), L.M7_JACKKNIFE_FLOOR)], [(J(L._jackknife_cases("ridge-in-sample")), L.RTOL)]


def m9(p):
    o = ms.LogisticStack.information
    p.setattr(ms.LogisticStack, "information", lambda self, rows, w: o(self, rows, w) - self.penalty)
    return [(X(L.W1R), L.M9_EXACT_FLOOR), (J(L.RIDGE_JACKKNIFE), L.M9_JACKKNIFE_FLOOR)], [(X(L.W1), L.ATOL)]


def m10(p):
    o = ms._stacks
    def f(*a):
        out = o(*a)
        if isinstance(out, ms.MechanismRefusal):
            return out
        return [replace(x, stack=replace(x.stack, penalty=np.zeros_like(x.stack.penalty))) for x in out]
    p.setattr(ms, "_stacks", f)
    return [(J(L.RIDGE_JACKKNIFE), L.M10_JACKKNIFE_FLOOR)], [(J(L._jackknife_cases("binary")), L.RTOL)]


def m1(p):
    o = ms.plugin_mechanism_term
    def f(*a):
        out = o(*a)
        return out if isinstance(out, ms.MechanismRefusal) else replace(out, values=np.zeros_like(out.values))
    p.setattr(ov, "plugin_mechanism_term", f)
    return [(X(L.W1 + L.W2 + L.W3), L.M1_EXACT_FLOOR), (J(L._jackknife_cases("binary", "multinomial")), L.M1_JACKKNIFE_FLOOR)], [(X(L.W9), L.ATOL)]


def m4(p):
    o = Propensity.truncate
    def f(self, bounds):
        t = o(self, bounds)
        return Truncation(t.values, np.zeros_like(t.clipped))
    p.setattr(Propensity, "truncate", f)
    return [(X(L.W4), L.M4_EXACT_FLOOR), (J(L._jackknife_cases("clipped")), L.M4_JACKKNIFE_FLOOR)], [(X(L.W1), L.ATOL)]


def m6(p):
    p.setattr(ov, "_conditioning_share_influence", lambda *a: 0.0)
    cond = tuple(c for c in L.W1 + L.W2 + L.W9 if c.conditional)
    return [(X(cond), L.M6_EXACT_FLOOR)], [(X(tuple(c for c in L.W1 if not c.conditional)), L.ATOL)]


def m8(p):
    o = ms.representer_g_derivative
    def f(*a):
        al, de, se = o(*a)
        arms = a[3]
        if len(arms) == 2:
            de = de.copy(); de[:, list(arms).index(0.0)] = 0.0
        return al, de, se
    p.setattr(ms, "representer_g_derivative", f)
    return [(X(L._only(L.W1, "ate", "atc", "ey0")), L.M8_EXACT_FLOOR)], [(X(L._only(L.W1, "ey1")), L.ATOL)]


MUTATIONS = {"M1": m1, "M2": m2, "M3": m3, "M4": m4, "M6": m6, "M7": m7, "M8": m8, "M9": m9, "M10": m10}


def run(name, head):
    with pytest.MonkeyPatch.context() as p:
        if head:
            stream3.install(p)
        fails, passes = MUTATIONS[name](p)
    return ([min(m.values()) for m, _ in fails], [f for _, f in fails],
            [max(m.values()) for m, _ in passes], [t for _, t in passes])


def m20(head):
    with pytest.MonkeyPatch.context() as p:
        if head:
            stream3.install(p)
        o = ms.truncation_refusal
        p.setattr(ms, "truncation_refusal", lambda clipped, *rest: o(np.zeros_like(clipped), *rest))
        e, _ = S.elements_and_engine(S.cell_fit(400, (0.2, 0.5), (0.3, 0.7)), "ate")
        mutated = e.limit_refusal
    with pytest.MonkeyPatch.context() as p:
        if head:
            stream3.install(p)
        e, _ = S.elements_and_engine(S.cell_fit(400, (0.2, 0.5), (0.3, 0.7)), "ate")
    return None if mutated is None else mutated.key, None if e.limit_refusal is None else e.limit_refusal.key


def theta_edit(head):
    """R3-m2: a _stacks wrapper that shifts theta (and the probabilities) but keeps the train and
    penalty objects. The engine must form J_k at the edited fold, as main's does."""
    out = {}
    for cross_fit in (False, True):
        res = S.wiring_fit(cross_fit)
        for key in ("ate", "att"):
            with pytest.MonkeyPatch.context() as p:
                if head:
                    stream3.install(p)
                o = ms._stacks

                def f(*a):
                    folds = o(*a)
                    if isinstance(folds, ms.MechanismRefusal):
                        return folds
                    return [replace(x, stack=replace(
                        x.stack, theta=x.stack.theta + 0.05,
                        probabilities=ms._softmax_reference(np.asarray(x.stack.design),
                                                            x.stack.theta + 0.05)))
                        for x in folds]
                p.setattr(ms, "_stacks", f)
                e = ov.sensitivity_elements(res, key, nu2_estimator="plugin")
            out[(cross_fit, key)] = (e.nu2_correction,
                                     None if e.limit_refusal is None else e.limit_refusal.key)
    return out


names = sys.argv[1:] or list(MUTATIONS)
print(f"{'mutation':8s} {'floor':>9s} {'main min':>10s} {'head min':>10s}   {'tol':>7s} {'main max':>10s} {'head max':>10s}")
for name in names:
    fm, fl, pm, tl = run(name, False)
    fh, _, ph, _ = run(name, True)
    for i in range(len(fl)):
        print(f"{name:8s} {fl[i]:9.3g} {fm[i]:10.4g} {fh[i]:10.4g}", flush=True)
    for i in range(len(tl)):
        print(f"{name:8s} {'':9s} {'':10s} {'':10s}   {tl[i]:7.0e} {pm[i]:10.2e} {ph[i]:10.2e}", flush=True)
print("M20 key under the mutation (main, head) / unmutated:", m20(False), m20(True))
tm, th = theta_edit(False), theta_edit(True)
for c in tm:
    (a, ka), (b, kb) = tm[c], th[c]
    rel = abs(a - b) / abs(a) if a is not None and b is not None else None
    print(f"theta-edit {'5 folds' if c[0] else 'in sample'} {c[1]}: main {a!r} ({ka}), "
          f"head {b!r} ({kb}), relative {rel if rel is None else f'{rel:.1e}'}", flush=True)
