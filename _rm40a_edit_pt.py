root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
edits = {
    "docs/technical-reference/point-treatment-tmle.md": [
        (
            """| you expect one nuisance to be inconsistent and still want an interval | [DR-TMLE](dr-tmle/index.md) |""",
            """| you expect one nuisance to be inconsistent and still want an interval | a declared [known treatment mechanism](#known-treatment-mechanism), or [DR-TMLE](dr-tmle/index.md), whose one-wrong interval is established only in [the listed cases](dr-tmle/theorem.md#the-conditioning-terms-are-linear-in-one-error) |""",
        ),
        (
            """[DR-TMLE estimands page](dr-tmle/supported-estimands.md) states why it stays valid.""",
            """[DR-TMLE estimands page](dr-tmle/supported-estimands.md) states the conditions under which it is
valid.""",
        ),
    ],
    "docs/technical-reference/evidence.md": [
        (
            """keeps the deliberately misspecified-outcome/correct-observation half of the union model as
repeated-sampling evidence beyond score identities,""",
            """keeps the outcome-wrong cell as repeated-sampling evidence beyond score identities. Its
observation mechanism is the exact law table, so the conditioning term is zero by construction.
The cell measures the targeting, not one-wrong inference with an estimated mechanism. The study""",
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
