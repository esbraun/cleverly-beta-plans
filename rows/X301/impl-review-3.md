merge

0 blockers, 0 majors, 0 minors, 0 nits.

# X301 focused fixture review

Plans acd79546225a1f418952d9d9e4c1df42dd019bf1.
Library dd00d35cd450aa8c17f3c894dfe487ee17aee141..25ac957524f531d533368c2d8ef0c83a40f0b47d.

Only tests/unit/test_riesz_direct.py changed since review 2. Explicit keywords preserve the individual argument types lost in the mixed options dictionary. Unpacking executes both fits in the original order with identical inputs. False matches the full fit default and True selects metadata only.

The local Any annotation accommodates the two engines' different stage access paths. It limits static checking of that variable, while runtime assertions still exercise both paths, including stage counts, fold widths, support and inference. The two presence assertions explicitly require the default point row and the baseline key before use. The default case still runs first and the RZ01 and exact key checks remain intact.

These typing edits are justified. No cases, thresholds, exemptions or expectations were relaxed. No scope change or validation gaming found. Static review only. No tests or studies run.
