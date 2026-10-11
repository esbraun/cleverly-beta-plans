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
    "data/known_mechanism.py",
    [
        ('    "KNOWN_POLICIES_REFUSAL",\n', '    "KNOWN_POLICY_CLASSIFIER_REFUSAL",\n'),
        (
            '''#: The refusal of a modified treatment policy beside a declared mechanism.
KNOWN_POLICIES_REFUSAL = (
    "treatment_probabilities= and policies= are not combined. A modified treatment policy "
    "reads the mechanism in its estimand and in its ratio, and the known-mechanism "
    "translation is written for incremental= only. Fit without treatment_probabilities=."
)
''',
            '''#: The refusal of the classifier ratio route beside a declared mechanism.
KNOWN_POLICY_CLASSIFIER_REFUSAL = (
    "ratio='classifier' learns each policy's density ratio from a stacked classifier, and "
    "treatment_probabilities= declares the mechanism that ratio is built from. Pass "
    "ratio='density', which reads the declared mechanism in the discrete formula, or fit "
    "without treatment_probabilities=."
)
''',
        ),
        (
            '''    "known treatment mechanism. Declare the same treatment_probabilities columns on the "
    "evaluation data, or drop evaluation=."
''',
            '''    "known treatment mechanism. Declare the same treatment_probabilities columns on an "
    "evaluation frame, pass a CausalData evaluation companion that declares its own "
    "treatment_probabilities, or drop evaluation=."
''',
        ),
    ],
)
edit(
    "estimators/tmle.py",
    [
        ("    KNOWN_POLICIES_REFUSAL,\n", "    KNOWN_POLICY_CLASSIFIER_REFUSAL,\n"),
        (
            "        if self.policies:\n            raise CapabilityError(KNOWN_POLICIES_REFUSAL)\n",
            '        if self.policies and self.ratio == "classifier":\n'
            "            raise CapabilityError(KNOWN_POLICY_CLASSIFIER_REFUSAL)\n",
        ),
        (
            "            For ``CTMLE`` and for ``policies=``.\n",
            "            For ``CTMLE``, and for ``policies=`` with ``ratio=\"classifier\"``, which\n"
            "            learns the ratio the declaration fixes.\n",
        ),
    ],
)
print("ok")
