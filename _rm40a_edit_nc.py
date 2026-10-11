root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
T = "theorem.md#the-conditioning-terms-are-linear-in-one-error"
RM40 = "../../roadmap.md#rm40-correct-the-dr-tmle-inference-claim-when-one-nuisance-is-wrong"
edits = {
    "docs/technical-reference/dr-tmle/nuisance-conditions.md": [
        (
            """The union condition, `Q̄ = Q̄_0` **or** `g = g_0`, is assumed and not checked. Beyond it, the
release claim rests on the rate conditions of
[the remainder section](theorem.md#the-remainder-terms-and-the-rate-conditions), which fall on **five**
estimated functions rather than two for the univariate construction:""",
            f"""The union condition, `Q̄ = Q̄_0` **or** `g = g_0`, is assumed and not checked. It is not
enough. The release claim rests on the rate conditions of
[the remainder section](theorem.md#the-remainder-terms-and-the-rate-conditions) and on
[the conditioning terms]({T}). With one nuisance wrong, those terms vanish only in the cases
that section lists. The rate conditions fall on **five** estimated functions rather than two
for the univariate construction:""",
        ),
        (
            """The reduced regressions are the part it is easy to forget, and they are where the guarantee is
bought. Their consistency is **estimated, unmeasured**: a saturated learner recovers them exactly
on the exact law, which is consistency at one learner on one law and not a rate. A study over
6,000 fits found the interval demonstrably better than a plain TMLE's where one nuisance is badly
estimated: `0.844`/`0.848` against `0.532`/`0.472` in the cell built for it. It was **nominal
nowhere**, the best reading being `0.880`, with the three reductions fitted by `glm`. That is a
measurement of a configuration, not of the theorem's condition.""",
            f"""The reduced regressions are the part it is easy to forget. They estimate conditional means
given the *estimated* nuisance. A univariate rate for them does not control the conditioning
term, which conditions on the true nuisance as well. Their consistency is **estimated,
unmeasured**: a saturated learner recovers them exactly on the exact law, which is consistency
at one learner on one law and not a rate. An archived study over 6,000 fits measured
`0.844`/`0.848` coverage against a plain TMLE's `0.532`/`0.472` in the cell built for it. It was
**nominal nowhere**, the best reading being `0.880`, with the three reductions fitted by `glm`.
Its attribution is withdrawn and under re-examination in [RM40]({RM40}).""",
        ),
        (
            """Practical consequences:

""",
            f"""Practical consequences:

- **A flexible learner for the consistent nuisance does not buy the one-wrong interval.** Its
  bias must keep the level sets of the truth, or be negligible in the direction
  [the theorem page]({T}) names. No fit can check either. Declare a known mechanism where the
  design gives one.
""",
        ),
    ],
    "docs/technical-reference/dr-tmle/diagnostics.md": [
        (
            """rather than a caveat. On an exact law, with **exact** reduced regressions handed to a real
alternation, the estimator recovers the truth *despite misspecified primary nuisances*, which is
the whole point of the variant. With **wrong** reductions,""",
            f"""rather than a caveat. On a law where the consistent nuisance separates every cell, with
**exact** reduced regressions handed to a real alternation, the estimator recovers the truth
*despite misspecified primary nuisances*. On a continuous law the exact reduction conditions on
less than `W`, and a conditioning term remains ([theorem]({T})). With **wrong** reductions,""",
        ),
        (
            """3. **Where you cannot argue the rate conditions, do not treat the interval as settled.** Use this
   estimator where you have a reason to think one primary nuisance is badly estimated; that is the
   regime it was derived for and the regime the evidence covers.""",
            """3. **Where you cannot argue the rate conditions, do not treat the interval as settled.** Use this
   estimator where you can argue the rate conditions for both nuisances, where the treatment
   mechanism is known, or where it is a correctly specified parametric model. The interval is
   then conservative. With one nuisance wrong and a data-adaptive learner for the other, the
   interval is not established.""",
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
