from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, (path, old[:80])
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")


edit(
    "src/cleverly/_typing.py",
    [
        (
            'ParameterAxis = Literal["arm", "regime", "learned_rule", "policy", "ipsi", "msm"]',
            "#: ``\"rr_tilt\"`` is the risk-ratio tilt of ``lmtp::ipsi``, a randomized modified\n"
            "#: treatment policy with its own estimand names, so it is not reported under\n"
            "#: ``\"policy\"`` or ``\"ipsi\"``.\n"
            'ParameterAxis = Literal["arm", "regime", "learned_rule", "policy", "rr_tilt", "ipsi", "msm"]',
        )
    ],
)
edit(
    "src/cleverly/targets/__init__.py",
    [
        (
            '    "policy": "a fit that declares policies=",\n',
            '    "policy": "a fit that declares policies=",\n'
            '    "rr_tilt": "a fit that declares policies= of RiskRatioTilt objects",\n',
        ),
        (
            '    "policy": "declared shift",\n',
            '    "policy": "declared modified treatment policy",\n'
            '    "rr_tilt": "declared risk-ratio tilt",\n',
        ),
    ],
)
edit(
    "src/cleverly/estimators/tmle.py",
    [
        ('    "policy": "policy",\n', '    "policy": "policy",\n    "rr_tilt": "risk-ratio tilt",\n'),
        (
            '    axis : {"arm", "regime", "learned_rule", "policy", "ipsi", "msm"}',
            '    axis : {"arm", "regime", "learned_rule", "policy", "rr_tilt", "ipsi", "msm"}',
        ),
    ],
)
edit(
    "src/cleverly/sensitivity/omitted_variable.py",
    [
        (
            '    "policy": "A modified-policy mean",\n',
            '    "policy": "A modified-policy mean",\n    "rr_tilt": "A risk-ratio tilt mean",\n',
        )
    ],
)
edit(
    "src/cleverly/sensitivity/_simulated_confounding_common.py",
    [('    "policy": ("policies",),\n', '    "policy": ("policies",),\n    "rr_tilt": ("policies",),\n')],
)
edit(
    "src/cleverly/study.py",
    [
        (
            '                "policy": result.nuisance.policies,\n',
            '                "policy": result.nuisance.policies,\n'
            '                "rr_tilt": result.nuisance.policies,\n',
        ),
    ],
)
print("ok")
