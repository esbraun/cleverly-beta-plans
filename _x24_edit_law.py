from pathlib import Path

p = Path("tests/studies/clustered_unequal_laws.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


sub(
    """**The informative law.** It keeps the mean and the propensity of
``cleverly.datasets.clustered_dgp(family="binomial")`` and adds the cluster size. The size""",
    """**The informative law.** It keeps the propensity and the main terms of
``cleverly.datasets.clustered_dgp(family="binomial")``, and it adds the cluster size. The size""",
)
sub(
    """confound. ``W1`` and ``W2`` are row-level standard normals. The third latent is a cluster-level
standard normal, shared within the cluster and hidden from the fit, as in ``clustered_dgp``.
""",
    """confound. ``W1`` and ``W2`` are row-level standard normals. The third latent is a cluster-level
standard normal, shared within the cluster and hidden from the fit, as in ``clustered_dgp``. The
declared law sets its arm-by-latent coefficient to 0, where ``clustered_dgp`` has 8, and sets
:math:`\\delta=1` and :math:`\\gamma=-3`.

**Why these values (declared before any registered run).** The plan's first pilot rule asked
for :math:`|\\mathrm{ATE}_I-\\mathrm{ATE}_C|` of at least 8 pilot standard deviations of the
stacked ATE at 200 clusters, from :math:`\\gamma\\in\\{0.5,1,1.5,2\\}` at :math:`\\delta=0.5`.
No value reached it (0.80, 0.52, 0.20 and 0.11 SD). The coefficient 8 blurs arm 1 and dominates
the spread, and a size-driven gap and the between-cluster spread both scale with the size
effect, so the ratio levels off near :math:`\\sqrt{J}` times a constant. The orchestrator
declared option (a): keep the binary outcome, drop the effect modifier, and require 4 pilot SDs.
The ``*_truth`` controls of ``estimand_weighting`` need only about 2.5 SD for a 99% upper
coverage bound below 0.50. :data:`GAMMA_PILOT` records the pilot.
""",
)
sub(
    """#: The size coefficient of the outcome logit in both arms.
DELTA: Final[float] = 0.5
#: The arm-by-size coefficient. The pilot rule of ``clustered-unequal-cvtmle`` sets it; see
#: :data:`GAMMA_PILOT`.
GAMMA: Final[float] = 2.0
#: The record of the pilot that set :data:`GAMMA`, written before any registered run.
GAMMA_PILOT: Final[str] = "pending"
#: The arm-by-latent coefficient of ``clustered_dgp(family="binomial")``. The shared latent
#: modifies the effect, which correlates the curve within a cluster.
EFFECT_MODIFIER: Final[float] = 8.0""",
    """#: The size coefficient of the outcome logit in both arms.
DELTA: Final[float] = 1.0
#: The arm-by-size coefficient. The declared pilot sets it; see :data:`GAMMA_PILOT`.
GAMMA: Final[float] = -3.0
#: The separation the pilot must establish, in pilot standard deviations of the stacked ATE.
REQUIRED_SEPARATION: Final[float] = 4.0
#: The record of the pilot that set :data:`GAMMA`, written before any registered run.
GAMMA_PILOT: Final[str] = (
    "200 draws, a stream seeded from 20261012, 200 clusters, stacked five-fold ATE with the "
    "exact propensity: delta = 1, gamma = -3 gives ATE_I - ATE_C = -0.2480 and pilot SD 0.0386, "
    "6.42 SD (required 4); reported SE / SD 1.012, IID SE / SD 0.593, bias / SD +0.059. "
    "Measured beside it: gamma = -2 gives 5.69 SD and gamma = -4 gives 6.44 SD with bias / SD "
    "-0.13"
)
#: The arm-by-latent coefficient of the declared law. ``clustered_dgp(family="binomial")`` has
#: 8; the declared law has 0. The unit tests and probes pass other values explicitly.
EFFECT_MODIFIER: Final[float] = 0.0""",
)
sub(
    """three latents converges slowly here, because the arm-by-latent coefficient of 8 makes the
integrand steep.""",
    """three latents converges slowly when the arm-by-latent coefficient is 8, because it makes the
integrand steep.""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
