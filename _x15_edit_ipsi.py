from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")
p = root / "interventions/incremental.py"
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


sub('''        fluctuated mechanism must be able to say which one it describes.

    reference : float
        Code of the tilt contrasts are taken against.
    """''', '''        fluctuated mechanism must be able to say which one it describes.

    reference : float
        Code of the tilt contrasts are taken against.
    mechanism_known : bool
        Whether ``propensity`` is a declared known mechanism
        (:attr:`~cleverly.data.CausalData.known_treatment`) rather than an estimate.  Then
        :math:`q_\\delta(g_0)` is a known stochastic regime: the model has no mechanism
        scores, so the targeting step solves no mechanism equation and the influence curve
        has no :math:`(A - g)` term.  That curve is the curve of the
        :class:`~cleverly.interventions.Stochastic` regime at the same density (Kennedy 2019,
        the incremental curve projected off the mechanism tangent space).
    """''')
sub('''    propensity: FloatArray
    reference: float = 0.0
''', '''    propensity: FloatArray
    reference: float = 0.0
    mechanism_known: bool = False
''')
sub('''        return type(self)(*_tilt(self.names, self.deltas, one), reference=self.reference)''',
'''        return type(self)(
            *_tilt(self.names, self.deltas, one),
            reference=self.reference,
            mechanism_known=self.mechanism_known,
        )''')
p.write_text(s, encoding="utf-8", newline="\n")

p = root / "inference/influence.py"
s = p.read_text(encoding="utf-8")
sub('''    that impossible to get wrong rather than merely documented.
    """
    _expect(submodel, "ipsi")''', '''    that impossible to get wrong rather than merely documented.

    A tilt of a **known** mechanism (:attr:`~cleverly.interventions.IPSISet.mechanism_known`)
    omits the middle term.  With :math:`g_0` known the model has no mechanism scores, so the
    efficient curve is the full-model curve projected off that tangent space, which removes
    exactly the term in :math:`(A - g)`.  The result is the curve of the known stochastic
    regime :math:`q_\\delta(g_0)`.
    """
    _expect(submodel, "ipsi")''')
sub('''        curve = (
            submodel.observed[:, index] * residual
            + derivative[:, index] * blip * treated_residual
            + mixture
            - psi
        )''', '''        mechanism_term = (
            0.0 if incremental.mechanism_known else derivative[:, index] * blip * treated_residual
        )
        curve = submodel.observed[:, index] * residual + mechanism_term + mixture - psi''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
