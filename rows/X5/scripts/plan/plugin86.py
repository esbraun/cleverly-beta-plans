"""Plan rev 8.6: the untargeted plug-in limit of the b3 cell (targeting_necessity) under the
correctly specified pseudo-regression class (R12_PSEUDO=oracle, limits86.py) and under the exact
conditional mean (R12_PSEUDO=exact), in efficient SD, as (ide, iie, ite) or (nde, nie, nte).
Usage: POP_STATIC_TILT=weighted F3_MODE=static python plugin86.py <law>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
law = sys.argv[1]
sys.argv = [sys.argv[0], law, "truth"]
import limits86 as ol  # noqa: E402

pop, f3, L, nu0 = ol.pop, ol.f3, ol.L, ol.nu0
nu, pk, us = f3.build("b3"); f3.set_pseudo(pk or "p2")
e = f3.static_eff(pop.static_fit(L, nu, f3.blocks, target=False))
print(f"law {law} pseudo {ol.MODE}: b3 plug-in "
      + " ".join(f"{(e[k] - ol.eff0[k]) / ol.sd[k]:+7.3f}" for k in ol.eff0))
