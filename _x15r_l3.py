"""L3: move study-specific text out of the shared ARMS prefixes."""

from pathlib import Path

p = Path("tests/studies/evidence/descriptions.py")
s = p.read_bytes().decode("utf-8")
pairs = [
    ('    "ey0": "arm-0 mean, three arms",\n', '    "ey0": "arm-0 mean",\n'),
    ('    "ey1": "arm-1 mean, three arms",\n', '    "ey1": "arm-1 mean",\n'),
    ('    "ey2": "arm-2 mean, three arms",\n', '    "ey2": "arm-2 mean",\n'),
    (
        '    "ate_1_vs_0": "difference of arm 1 and arm 0, three arms",\n',
        '    "ate_1_vs_0": "difference of arm 1 and arm 0",\n',
    ),
    (
        '    "ate_2_vs_0": "difference of arm 2 and arm 0, three arms",\n',
        '    "ate_2_vs_0": "difference of arm 2 and arm 0",\n',
    ),
    (
        '    "ate_regimen": "contrast of always against never, two-node SMART",\n',
        '    "ate_regimen": "contrast of always against never",\n',
    ),
    (
        '        "LTMLE with every factor declared, outcome regressions without L1",\n',
        '        "LTMLE on a two-node SMART with every factor declared, outcome regressions "\n'
        '        "without L1",\n',
    ),
    (
        '        "LTMLE with the treatment declared and the censoring estimated, outcome regressions "\n'
        '        "without L1",\n',
        '        "LTMLE on a two-node SMART with the treatment declared and the censoring "\n'
        '        "estimated, outcome regressions without L1",\n',
    ),
]
for a, b in pairs:
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)
p.write_bytes(s.encode("utf-8"))
print("ok")
