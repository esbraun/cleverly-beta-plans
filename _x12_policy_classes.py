

# ------------------------------------------------------------- policy objects


#: The declaration of a user-written policy.  A policy is a known function when it was
#: chosen without reading the analysis sample, as ``rule_kind`` declares for a rule.
_POLICY_DECLARATION = FunctionDeclaration(
    field="policy_kind",
    meaning="It declares whether the modified treatment policy d(a, h) is a known function.",
    undeclared=(
        "a modified treatment policy d(a, h) can close over any estimate, and no code can "
        "inspect a closure, so its status is a declaration. Declare "
        "ModifiedPolicy(..., policy_kind='known') when d is fixed before the fit and chosen "
        "without reading the analysis sample"
    ),
    estimated=(
        "a modified treatment policy declared as estimated from the sample makes the "
        "estimand data-dependent: Díaz et al. (2023) Theorem 2 assumes that d does not "
        "depend on P. A policy that tilts the fitted mechanism is docs/roadmap.md X19"
    ),
)

#: Relative tolerance of the declared-inverse check (refusal R4).
_INVERSE_TOLERANCE = 1e-8

#: Grid points per piece and row on which a declared policy is checked to be monotone.
_MONOTONE_GRID = 9

#: How far the share of rows sent to one dose may exceed the largest share any one
#: observed dose holds before a continuous policy is refused as a collapse (R14).
_TIE_EXCESS = 0.01


@dataclass(frozen=True)
class Randomizer:
    """A finite, known law for the randomizer of a randomized policy.

    Díaz, Williams, Hoffman and Schenck (2023, Section 2) admit a policy
    :math:`d(a, h, \\varepsilon)` whose randomizer :math:`\\varepsilon` is drawn
    independently across units, independently of everything else, from a law that does not
    depend on the observed-data distribution.  The estimator integrates it out: the policy
    mean is :math:`\\sum_e p(e)\\,E[\\bar Q(d(A, H, e), H)]`, which is linear in the known
    weights.

    Parameters
    ----------
    values : tuple
        The values the randomizer takes.  Each one names a branch of the policy.
    probabilities : tuple of float
        The probability of each value, in the order of ``values``.  They are positive and
        sum to one.
    """

    values: tuple[object, ...]
    probabilities: tuple[float, ...]

    def __post_init__(self) -> None:
        values = tuple(self.values)
        probabilities = tuple(float(p) for p in self.probabilities)
        object.__setattr__(self, "values", values)
        object.__setattr__(self, "probabilities", probabilities)
        if not values or len(values) != len(probabilities):
            raise DataError(
                f"a randomizer needs one probability per value; got {len(values)} value(s) "
                f"and {len(probabilities)} probability(ies)"
            )
        if len(set(values)) != len(values):
            raise DataError(f"randomizer values must be distinct; got {list(values)!r}")
        array = np.asarray(probabilities, dtype=float)
        if not np.all(np.isfinite(array)) or np.any(array <= 0.0):
            raise DataError(f"randomizer probabilities must be positive; got {list(array)!r}")
        if abs(float(array.sum()) - 1.0) > 1e-12:
            raise DataError(
                f"randomizer probabilities must sum to one; they sum to {float(array.sum())!r}"
            )


@dataclass(frozen=True)
class Piece:
    """One interval of a declared policy and the strictly monotone map it applies there.

    Assumption 4 of Díaz, Williams, Hoffman and Schenck (2023, Section 4) asks a policy on
    a continuous treatment to be piecewise smooth invertible: the dose range splits into
    intervals :math:`I_j(h)`, and on each one the policy is a strictly monotone smooth map
    :math:`d_j` with inverse :math:`b_j`.  The density the policy induces is then their
    Equation (3),

    .. math::

        g^d(a \\mid h) = \\sum_j \\mathbb 1\\{b_j(a, h) \\in I_j(h)\\}\\,
            g\\bigl(b_j(a, h) \\mid h\\bigr)\\,\\bigl|b_j'(a, h)\\bigr| .

    Parameters
    ----------
    lower : float or callable
        The lower end of the interval, or a function of the policy frame that returns one
        value per row.
    upper : float or callable
        The upper end, in the same form.
    map : callable or None
        ``map(a, h)``, the dose the policy assigns on this piece.  ``None`` marks an
        identity piece, which leaves the dose unchanged.
    inverse : callable or None
        ``inverse(b, h)``, the dose on this piece that the map sends to ``b``.  Required
        unless the piece is an identity piece.
    derivative : callable or None
        ``derivative(b, h)``, the derivative of ``inverse`` with respect to ``b``.
        Required unless the piece is an identity piece.
    closed : {"left", "right"}
        Which end of the interval belongs to it: ``"left"`` is ``[lower, upper)`` and
        ``"right"`` is ``(lower, upper]``.
    """

    lower: float | Callable[[Any], Any]
    upper: float | Callable[[Any], Any]
    map: Callable[[Any, Any], Any] | None = None
    inverse: Callable[[Any, Any], Any] | None = None
    derivative: Callable[[Any, Any], Any] | None = None
    closed: Literal["left", "right"] = "left"

    def __post_init__(self) -> None:
        if self.closed not in ("left", "right"):
            raise DataError(f"a piece is closed 'left' or 'right'; got {self.closed!r}")
        for name in ("lower", "upper"):
            bound_value = getattr(self, name)
            if not callable(bound_value):
                value = float(bound_value)
                if np.isnan(value):
                    raise DataError(f"a piece's {name} bound must not be NaN")
                object.__setattr__(self, name, value)
        if self.map is not None and (self.inverse is None or self.derivative is None):
            raise DataError(
                "a piece that moves the dose declares map, inverse and derivative. The "
                "density ratio of Díaz et al. (2023), Equation (3), reads the inverse and "
                "its derivative"
            )

    @property
    def is_identity(self) -> bool:
        """Whether the piece leaves the dose unchanged."""
        return self.map is None


@dataclass(frozen=True)
class Scale:
    """Multiply everyone's dose by ``factor``, up to ``cap``.

    :math:`d(a) = c\\,a` where :math:`c\\,a \\le u`, and :math:`a` elsewhere.  The map is
    strictly increasing for :math:`c > 0`, its inverse is :math:`a / c` and the Jacobian
    of the inverse is :math:`1 / c`, so the density ratio is

    .. math::

        h(a, W) = \\frac{g(a / c \\mid W)}{c\\, g(a \\mid W)}\\,\\mathbb 1\\{a \\le u\\}
                  + \\mathbb 1\\{a > u / c\\}.

    Parameters
    ----------
    factor : float
        The multiplier.  It is positive; ``1.0`` is the natural course.
    cap : float or None
        The largest dose the policy assigns.  A unit whose scaled dose would exceed it
        keeps its own, as for :class:`Shift`.
    name : str
        The report label.  Defaults to ``"x1.25"`` style, with ``"natural course"`` for
        ``factor=1``.
    """

    factor: float
    cap: float | None
    name: str = ""

    def __post_init__(self) -> None:
        if not np.isfinite(self.factor) or self.factor <= 0.0:
            raise DataError(
                f"a scale's factor must be finite and positive; got {self.factor!r}. A factor "
                "of zero maps every dose to one point, which is not pathwise differentiable "
                "on a continuous treatment (Díaz et al. 2023, Section 4)"
            )
        if self.cap is not None and not np.isfinite(self.cap):
            raise DataError(f"a scale's cap must be finite or None; got {self.cap!r}")
        if not self.name:
            default = "natural course" if self.factor == 1.0 else f"x{self.factor:g}"
            object.__setattr__(self, "name", default)

    def apply(self, treatment: FloatArray) -> tuple[FloatArray, BoolArray]:
        """``(assigned, held)``: the assigned dose, and which rows the cap held back.

        Parameters
        ----------
        treatment : ndarray
            ``(n,)`` observed dose.

        Returns
        -------
        assigned : ndarray
            ``(n,)`` dose the policy assigns.
        held : ndarray
            ``(n,)`` boolean, true where the cap held the row at its own dose.
        """
        a = np.asarray(treatment, dtype=float).reshape(-1)
        moved = np.asarray(a * self.factor, dtype=float)
        if self.cap is None:
            return moved, np.zeros(a.size, dtype=bool)
        held = np.asarray(moved > float(self.cap), dtype=bool)
        return np.asarray(np.where(held, a, moved), dtype=float), held
