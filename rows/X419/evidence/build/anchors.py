from pathlib import Path

for spec in """estimators/tmle 2401 5386-5474 8950-8987 9035-9038 9880 10111 10180 12986
inference/influence 8251-8275
fluctuation/submodel 1131-1142 1181-1189
estimators/iptw 2453-2462
riesz/engine 623-640 741-748
estimators/_nuisance 222-242 1079-1095
longitudinal/estimator 13338-13428
estimators/two_phase 1729-1735 1812 1854 2156
_warnings 1-20 126-151
sensitivity/positivity 1770
estimators/serialize 322 347
estimators/base 1258
tests/studies/evidence/registry 652
docs/development/method-benchmarking.md 680-713
docs/technical-reference/point-treatment-tmle.md 95""".splitlines():
    name, *ranges = spec.split()
    p = Path(
        name
        if name.startswith("docs")
        else ("" if name.startswith("tests") else "src/cleverly/") + name + ".py"
    )
    lines = (Path("base") / p).read_text().splitlines()
    for span in ranges:
        a, *b = map(int, span.split("-"))
        print(
            p, span, lines[a - 1].strip(), lines[(b or [a])[0] - 1].strip() if b else ""
        )
