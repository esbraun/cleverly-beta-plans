# X417: which rows a working-model coefficient reads when a link is near rounding

Opened on 2026-12-31 from two readings of the [X385](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/plan.md) build ([first](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/evidence-review/basis-rows/report.md), [second](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/evidence-review/basis-rows-2/report.md)).

**What the rule does.** X385 withholds the interval of a working-model coefficient when a treatment level that the coefficient reads shows one outcome value. To find the rows it reads, the rule picks basis rows, writes every row in them, and drops coordinates below a limit of about 1e-9 before it solves for the loadings.

**What is wrong.** When two parts of a design are joined only by a link of about that size:

- A coordinate can be dropped although the loading it leads to is above the limit. The rows are then not read, and an interval is shown that should be withheld.
- The answer can depend on the order of the rows or columns, or on the unit of a column.
- An unrelated pair of nearly equal rows raises the limit for the whole design.

**Size.** Rare, and seen only in constructed designs. A repair of the first point changed nothing on 900 ordinary designs (dummies, interactions, splines, near copies, dense random ones). It was better on all 249 weak links where the two differ, and mixed on nearly dependent designs (146 to 99). It also withheld an interval because of a loading that is exactly zero, so it does not ship.

**To settle**

1. Compute the loadings from the whole design first, and cut only the finished loadings. Then decide the blocks from quantities that do not depend on the basis rows.
2. State which answers must not change with order and units, and test them by exact rational arithmetic.
3. Where rounding leaves the answer open, withhold.
4. Peak memory stays within the longitudinal memory forecast.
5. Acceptance: both examples of the first reading, and `fitcheck.py` and `orders.py` of the second, give the right answer in every order, and ordinary designs do not change.

If no simple rule meets this, state the limit in the docs and close the row.
