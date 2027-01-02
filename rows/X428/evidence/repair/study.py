from pathlib import Path
p=Path('tmle/tests/studies/x428.py')
s=p.read_text().replace('["extrap", "cost"]','["extrap", "cost", "small12", "small12"]')
s=s.replace('- 12 * (1 - p)','- 14 * (1 - p)').replace('- 10 * (1 - c)','- 11 * (1 - c)')
s=s.replace('    elif name == "extrap":','''    elif name == "small12":
        rng = np.random.default_rng(seed)
        w = rng.binomial(1, 0.012, 2000)
        a = rng.binomial(1, 0.5, 2000)
        r = rng.binomial(1, np.where(a * w, 0.02, 0.9))
        y = rng.binomial(1, np.where(a * w, 0.9, 0.05))
        d = pd.DataFrame(
            {"A": a, "W": w, "R": r, "Y": np.where(r, y, np.nan), "Z": np.arange(2000) // 4}
        )
        t = {"par": 0.0051, "paf": 1 - 0.05 / 0.0551}
    elif name == "extrap":''')
s=s.replace('if j == 13:', 'if j in (13, 16):').replace('int(j == 13 and mock','int(j in (13, 16) and mock')
s=s.replace('j == 14 or (j == 13 and key == "par")','j == 14 or (j == 13 and key == "par") or (j == 16 and key == "paf")').replace('meets == (j < 7)','meets == (j < 7 or j == 15)')
s=s.replace('assert len(files) == 600','assert len(files) == len(cells) * (R // 100)').replace('== 30 * R','== 2 * len(cells) * R').replace('np.arange(15)','np.arange(len(cells))').replace('np.arange(R), 2), 15)','np.arange(R), 2), len(cells))').replace('], 15 * R)','], len(cells) * R)').replace('range(15):','range(len(cells)):').replace('    assert d.loc[d.j == 13, "hook"].sum() > 0','    for j in (13, 16):\n        assert d.loc[d.j == j, "hook"].sum() > 0')
p.write_text(s)
p=Path('tmle/tests/unit/test_x428_design.py')
p.write_text(p.read_text()+'''        assert x428.verdict(13, key, frame)["reporting"] == (key == "par")
        production = x428.verdict(15, key, frame)
        control = x428.verdict(16, key, frame)
        assert not production["reporting"]
        assert production["clear"] == (frame.hit.sum() >= 3724)
        assert control["reporting"] == (key == "paf")
        assert control["clear"] == (key == "paf" or frame.hit.sum() < 3724)
''')
