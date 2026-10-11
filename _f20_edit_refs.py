p = "docs/references.md"
s = open(p, encoding="utf-8", newline="").read()


def swap(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)


swap(
    """  cross-fitted contract. None of these results covers population attributable risk or population
  attributable fraction.
""",
    """  cross-fitted contract. None of these results covers population attributable risk or population
  attributable fraction by itself. The attributable-effect implementation record below composes
  them with the arm-mean parent.
""",
)
swap(
    """  records this bounded conclusion. [F20](roadmap.md#f20-missing-outcome-attributable-effects)
  holds the missing published result.
""",
    """  records this bounded conclusion. The implementation record that follows states the
  construction the package ships.
""",
)
swap(
    """  remainder, rate conditions, or covariance by citation. Package and comparator code do not remove
  that stop.
""",
    """  remainder, rate conditions, or covariance by citation. Package and comparator code do not remove
  that stop.
- Missing-outcome attributable-effect implementation record (2026-10-03): the package ships PAR and
  PAF under missingness at random as a fixed-dimension stack of two shipped parents. No paper
  states the pair as one estimator. Each step is a standard step, so the extension needs no new
  limit theorem.

  | parent or step | source |
  | --- | --- |
  | natural-course mean $E\\{m(A,W)\\}$ | Díaz, Carone and van der Laan (2016), Section 2 and Equations (1)–(5), with their `W` set to the package's `(A, W)` |
  | reference-arm mean $E\\{m(a_0,W)\\}$ | Díaz and van der Laan (2017), Section 2.1 and Equation (1); Gruber and van der Laan (2012), Section 2.3 |
  | stacked cross-fitted forms of both | Zheng and van der Laan (2011); Levy (2018); the arm-indexed audit chain above |
  | PAR and PAF transforms | Hubbard and van der Laan (2008), Equation (2) |
  | joint normality, linearity, the delta method | both parents are asymptotically linear on the same rows |
  | fixed weights and clusters | a fixed weight defines a tilted law; the cluster is the unit of the same curves |

  Each parent keeps its own fluctuation. The stack needs only that each parent is asymptotically
  linear, so separate targeting is valid, and each coordinate is the shipped estimator. The
  union model is the intersection of the parents': a correct product $g\\pi$ at the reference arm
  with a wrong $\\pi$ rescues the reference arm and not the natural course.
  [PAR and PAF with missing outcomes](technical-reference/point-treatment-tmle.md#par-and-paf-with-missing-outcomes)
  gives the contract, and the
  [missing-outcome attributable-effect study](technical-reference/method-evidence/missing-outcome-attributable-effects-tmle.md)
  records the evidence. The `tmle3` rejection above stands. The R `tmle` 2.1.1 comparator reports
  no PAR, so the study composes it from the population-mean path, once for the natural course and
  once per arm with the indicator $1\\{A=a\\}\\Delta$.
""",
)
open(p, "w", encoding="utf-8", newline="").write(s)
