# X108 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-25: claimed by cloud thread "Add shared notebook upkeep and freshness checks". Plan rev 1
  (`plan.md`): six PRs. Measured on main `95b494c8`: 15 notebooks over the word budget, stamps
  0.2.3 to 0.2.6, the offline notebooks re-execute in about 25 minutes.
- 2026-11-25: `--check` on the 21 offline notebooks at main `95b494c8` (cloud). Every one moves
  only the `setup` version line and figure reprs, except: `plots` `exact-curve` (PL-S2: offered
  relapse t=1 interval 0.054-0.098 now 0.053-0.100), `point-treatment-tmle` `sensitivity`
  (gamma limits 0.1559/0.0755/0.0308/-0.0032 now 0.1557/0.0749/0.0298/-0.0044) and `odds-bounds`
  (one-sided limits move in the fourth decimal) (PT-S1), and `longitudinal-survival` `estimate`,
  whose stderr warning carries the kernel's temporary file name (`/tmp/ipykernel_<pid>/...`), so
  `--check` can never pass there. Figure reprs double (`700x450` to `1400x900`) because the cloud
  image ships `/etc/matplotlib/matplotlibrc` with `figure.dpi: 200`.
