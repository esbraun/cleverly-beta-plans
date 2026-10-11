import json

root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/docs/examples/"
T = "../technical-reference/dr-tmle/theorem.md#the-conditioning-terms-are-linear-in-one-error"

edits = {
    "dr-tmle.ipynb": {
        0: [
            (
                "# DR-TMLE: an interval when the assignment model is in doubt\n",
                "# DR-TMLE: two extra score equations, and what they establish\n",
            ),
            (
                """This notebook fits DR-TMLE, a TMLE variant that solves two extra score equations. The extra
equations can protect the interval when one nuisance model converges to the wrong limit. That
protection needs rate conditions on the other fits. Each step shows its code, its output, and what
the output tells you.""",
                f"""This notebook fits DR-TMLE, a TMLE variant that solves two extra score equations. When both
nuisance models are consistent, its interval is valid under rate conditions on every fit. When one
model converges to the wrong limit, the extra equations remove only part of the first-order
remainder. The interval is then valid for a known assignment mechanism, conservative for a correctly
specified parametric one, and not established for a flexible learner
([the conditioning terms]({T})). Each step shows its code, its output, and what the output tells
you.""",
            ),
        ],
        1: [
            (
                """| DR-TMLE | solves two extra score equations built from reduced-dimension regressions. Theorem 1 of Benkeser et al. (2017) makes the non-cross-fitted estimator asymptotically linear. The theorem needs [rate conditions](../technical-reference/dr-tmle/theorem.md#the-remainder-terms-and-the-rate-conditions) on the outcome fit and the reduced regressions, and a Donsker condition. This page cross-fits,""",
                f"""| DR-TMLE | solves two extra score equations built from reduced-dimension regressions. With a wrong assignment model and a data-adaptive outcome fit, the conditioning term `R̃_{{5,n}}` of [the theorem]({T}) is not shown to be negligible. The theorem does not establish the interval on this page's design. This page cross-fits,""",
            ),
        ],
        10: [
            (
                "DR-TMLE changes the interval's nuisance\nconditions.",
                "DR-TMLE changes which part of the remainder\nthe interval needs to vanish.",
            ),
        ],
        16: [
            (
                "It changes only the nuisance conditions that the\ninterval needs.",
                "It changes only which part of the remainder the\ninterval needs to vanish.",
            ),
        ],
        22: [
            (
                "so this law does not show the failure that DR-TMLE guards against.",
                "so this law does not show a gap between the two intervals.",
            ),
            (
                "The term that the extra equations remove was\ntherefore already small at n = 2,000.",
                "The part of the term that the extra equations\nremove, the part that is a function of the consistent nuisance, was therefore already small at\nn = 2,000.",
            ),
        ],
        25: [
            (
                "A passing check therefore does not show that the extra\nequations protect the interval.",
                "A passing check therefore does not show that the\nreductions are adequate.",
            ),
        ],
        29: [
            (
                """DR-TMLE protects the interval against one badly fitted nuisance. It does not protect against an
unmeasured confounder.""",
                """DR-TMLE removes one part of the remainder that a badly fitted nuisance leaves. It does not address
an unmeasured confounder.""",
            ),
        ],
        31: [
            (
                "which DR-TMLE protects when the outcome model is consistent.",
                "which DR-TMLE keeps consistent when the outcome model is consistent.",
            ),
        ],
        32: [
            (
                """The program's question has a conditional answer. DR-TMLE reports the interval (0.14958, 0.17609)
for the ATE. Its coverage rests on the rate conditions for the outcome fit and the reduced
regressions. It also rests on condition (S), which is open for the cross-fitted Super Learner
reductions of this page. No output on this page can verify those conditions.""",
                f"""The program's question has a conditional answer. DR-TMLE reports the interval (0.14958, 0.17609)
for the ATE. If both nuisance models are consistent, its coverage rests on the rate conditions for
the outcome fit and the reduced regressions. It also rests on condition (S), which is open for the
cross-fitted Super Learner reductions of this page. If the assignment model is wrong, as the analyst
fears, the theorem does not establish the interval on this design: with a flexible outcome fit,
[the conditioning term]({T}) is not shown to be negligible. No output on this page can verify which
case holds.""",
            ),
            (
                """and the DR-TMLE interval on 182. The
approximate E-value""",
                """and the DR-TMLE interval on 182. The
200 draws are one law and are not a coverage study. The approximate E-value""",
            ),
            (
                """The values come from the study's `properties.csv`. The nearest cell pairs""",
                f"""The values come from the study's `properties.csv`. That law is H1 in both branches by symmetry, so
its one-correct cells measure second-order terms only ([the theorem]({T})). The nearest cell pairs""",
            ),
        ],
    },
    "point-treatment-tmle.ipynb": {
        None: [
            (
                "| one nuisance is inconsistent | the point estimate can stay consistent, but the influence-curve interval need not be valid. [DR-TMLE](dr-tmle.ipynb) addresses that case |",
                f"| one nuisance is inconsistent | the point estimate can stay consistent, but the influence-curve interval need not be valid. A declared known assignment mechanism addresses that case. [DR-TMLE](dr-tmle.ipynb) addresses it only in [the listed cases]({T}) |",
            ),
        ],
    },
    "collaborative-tmle.ipynb": {
        None: [
            (
                """expect one nuisance to be inconsistent however you choose it, read [DR-TMLE](dr-tmle.ipynb). If the""",
                f"""expect one nuisance to be inconsistent however you choose it, read [DR-TMLE](dr-tmle.ipynb), whose
interval with one wrong nuisance is established only in [the listed cases]({T}). If the""",
            ),
        ],
    },
    "cross-fitting.ipynb": {
        None: [
            (
                """[product rate](../technical-reference/cv-tmle.md#what-this-solves). The variant for it is
[DR-TMLE](dr-tmle.ipynb). If your""",
                f"""[product rate](../technical-reference/cv-tmle.md#what-this-solves). A declared known assignment
mechanism removes it. [DR-TMLE](dr-tmle.ipynb) addresses it only in [the listed cases]({T}). If your""",
            ),
        ],
    },
}


def split(text: str) -> list[str]:
    lines = text.split("\n")
    out = [line + "\n" for line in lines[:-1]]
    if lines[-1]:
        out.append(lines[-1])
    return out


for name, cells in edits.items():
    path = root + name
    raw = open(path, encoding="utf8", newline="").read()
    nb = json.loads(raw)
    for index, reps in cells.items():
        targets = (
            [index]
            if index is not None
            else [i for i, c in enumerate(nb["cells"]) if c["cell_type"] == "markdown"]
        )
        for a, b in reps:
            hits = 0
            for i in targets:
                cell = nb["cells"][i]
                assert cell["cell_type"] == "markdown", (name, i)
                text = "".join(cell["source"])
                if a in text:
                    hits += text.count(a)
                    cell["source"] = split(text.replace(a, b))
            assert hits == 1, (name, index, a[:60], hits)
    with open(path, "w", encoding="utf8", newline="") as handle:
        handle.write(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
print("ok")
