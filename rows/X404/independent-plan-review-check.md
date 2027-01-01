# X404 review check, 2027-01-01

- Major 1 confirmed. One factor suffices. Copies and rebuilds passed probes/factor.py. The patch alone switches at correlation .3 for d=5. Use the unscaled decision in plan §3, tested by probes/cutoff.py. Merge the reference fix first for shared rows (§8).
- Minor 1 confirmed. §7 specifies the scaled point and curve identities for components and with_components.
- Minor 2 confirmed. §4 retains the bounded list and two mutations. Extreme variance storage is out.
- Minor 3 confirmed. review/units.py gave [-16.79, 13.00] for the callback and [-18.44, 12.58] by scaling. §7 gives the guide example.
