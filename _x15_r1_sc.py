from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")


def edit(rel: str, pairs: list[tuple[str, str]]) -> None:
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old[:70])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit(
    "sensitivity/simulated_confounding.py",
    [
        (
            """    known_mechanism_dropped : bool
        Whether the fitted data declared a known treatment mechanism.  A perturbed
        treatment has a mechanism of its own, so every cell that moves the treatment drops
        the declaration and its refit estimates the mechanism.
""",
            """    known_mechanism_carried : bool
        Whether the fitted data declared a known treatment mechanism.  The flip of
        strength :math:`s` is drawn from a latent normal independent of :math:`W`, so the
        flipped treatment's mechanism is known too:
        :math:`g_s(a \\mid W) = (1 - s)\\, g_0(a \\mid W) + s\\, g_0(1 - a \\mid W)`.  Every
        cell that moves the treatment declares :math:`g_s`, and its refit divides by it.
""",
        ),
        (
            "    known_mechanism_dropped: bool = False\n",
            "    known_mechanism_carried: bool = False\n",
        ),
        (
            """                "treatment mechanism: known on the data; dropped and re-estimated in every "
                "cell that perturbs the treatment",
            )
            if self.known_mechanism_dropped""",
            """                "treatment mechanism: known on the data; each cell that flips the treatment "
                "declares the flipped mechanism (1 - s) g0 + s (1 - g0)",
            )
            if self.known_mechanism_carried""",
        ),
        (
            """            replacement = result.data.with_treatment(treatment)
            if result.data.family == "gaussian":""",
            """            replacement = result.data.with_treatment(treatment)
            if result.data.known_treatment is not None:
                replacement = replacement.with_known_mechanism(
                    flipped_mechanism(result.data.known_treatment.values, treatment_strength)
                )
            if result.data.family == "gaussian":""",
        ),
        (
            "        known_mechanism_dropped=result.data.known_treatment is not None,\n",
            "        known_mechanism_carried=result.data.known_treatment is not None,\n",
        ),
        (
            '''def _perturb_treatment(
    values: np.ndarray[Any, Any],''',
            '''def flipped_mechanism(values: np.ndarray[Any, Any], strength: float) -> np.ndarray[Any, Any]:
    r"""The known mechanism of a binary treatment flipped with probability ``strength``.

    The flip mask is :math:`1\\{U \\ge -\\Phi^{-1}(s)\\}` for a standard normal :math:`U` drawn
    independently of :math:`W` and :math:`A`, so :math:`P(\\text{flip} \\mid W, A) = s` and
    :math:`g_s(a \\mid W) = (1 - s)\\, g_0(a \\mid W) + s\\, g_0(1 - a \\mid W)`.

    Parameters
    ----------
    values : ndarray
        The declared ``(n, 2)`` mechanism, one column per arm in code order.
    strength : float
        The flip probability :math:`s`.

    Returns
    -------
    ndarray
        The ``(n, 2)`` mechanism of the flipped treatment.
    """
    declared = np.asarray(values, dtype=float)
    return (1.0 - strength) * declared + strength * declared[:, ::-1]


def _perturb_treatment(
    values: np.ndarray[Any, Any],''',
        ),
    ],
)
print("ok")
