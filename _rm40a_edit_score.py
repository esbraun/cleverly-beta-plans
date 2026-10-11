root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
edits = {
    "src/cleverly/validation/score.py": [
        (
            """            # limits. The two coincide when both nuisances are consistent, because the
            # corrections then vanish row by row -- and that is exactly the case the
            # variant is not for.""",
            """            # limits. The two coincide when both nuisances are consistent, because the
            # corrections then vanish row by row -- the corrections add cost and no
            # asymptotic gain there. With one nuisance wrong the interval holds only in the
            # cases the contract lists (dr-tmle/theorem.md, the conditioning terms).""",
        ),
        (
            """                            f"Validity is not efficiency: the curve reported is {self._curve()}, "
                            "entitled to be believed",
                            "under weaker conditions than D* rather than efficient under them. See "
                            "cleverly.estimators.drtmle.",""",
            """                            f"Validity is not efficiency: the curve reported is {self._curve()}. "
                            "Theorem 1 makes it valid under its conditions.",
                            "With one wrong nuisance it holds only in the cases "
                            "cleverly.estimators.drtmle lists.",""",
        ),
    ],
    "tests/unit/test_estimated_weight_status.py": [
        (
            """        assert "entitled to be believed" not in text""",
            """        assert "With one wrong nuisance it holds only" not in text""",
        ),
    ],
}
for path, reps in edits.items():
    s = open(root + path, encoding="utf8").read()
    for a, b in reps:
        assert s.count(a) == 1, (path, a[:60])
        s = s.replace(a, b)
    open(root + path, "w", encoding="utf8", newline="\n").write(s)
print("ok")
