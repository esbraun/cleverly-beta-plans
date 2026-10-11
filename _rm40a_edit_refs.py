root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
T = "technical-reference/dr-tmle/theorem.md#the-conditioning-terms-are-linear-in-one-error"
R = "technical-reference/dr-tmle/theorem.md#randomized-trials-with-missing-outcomes"
path = "docs/references.md"
reps = [
    (
        """  Step 2 fluctuates the outcome regression before Step 3 fits any reduced regression. Appendix B
  gives rates of $o_P(n^{-1/4})$ in $L^2(P_0)$ as one sufficient condition on the second-order
  terms. The RM19 review read these locators in PMC5793673, formula images included.""",
        f"""  Step 2 fluctuates the outcome regression before Step 3 fits any reduced regression. Appendix B
  gives rates of $o_P(n^{{-1/4}})$ in $L^2(P_0)$ as one sufficient condition on the second-order
  terms. The RM19 review read these locators in PMC5793673, formula images included.

  **Source defect: the one-wrong inference claim.** Section 3.2, in the paragraph after Step 8,
  states: "Thus, valid statistical inference is preserved when one nuisance parameter is
  inconsistently estimated". Section 6, first paragraph, states that "it is possible to
  theoretically guarantee doubly robust inference under mild conditions". The conditions are those
  of Appendices A and B.

  | locator | content | what RM40 found |
  | --- | --- | --- |
  | Appendix A, the display that defines $R_{{3n}}$ and $R_{{4n}}$, and the rate list after it | $\\bar Q_{{0n,r}}$ conditions on $(g_n(W), g_0(W))$. The rates on $\\bar Q_{{0n,r}} - \\bar Q_{{n,r}}$, $\\bar Q_{{n,r}} - \\bar Q_{{0,r}}$ and $g_n - g_0$ are $o_P(n^{{-1/4}})$, "for example" | $R_{{3n}}$ is linear in $g_n - g_0$ when $\\bar Q$ is wrong. The first rate holds then only when $g$ is known, when its error keeps the level sets of $g_0$, or when the law makes the term vanish (H1) |
  | Appendix B, the display of $\\tilde R_{{5n}}$ and the rate list after it | $g_{{1,0n,r}}$ and $g_{{2,0n,r}}$ condition on $(\\bar Q_n(W), \\bar Q_0(W))$ | $\\tilde R_{{5n}}$ is linear in $\\bar Q_n - \\bar Q_0$ when $g$ is wrong, with the same three exceptions |
  | Appendix A, the display that defines $\\bar Q_{{0n,r}}$ | the conditioning omits $A = 1$ under "some abuse of notation" | the first equality of the display that precedes it needs $A = 1$. The [contract]({T.split("#")[0]}#the-remainder-terms-and-the-rate-conditions) prints it |

  Each implication in the appendices is correct. Its premise fails in the generic one-wrong case,
  and no fit can check the cases where it holds, except a declared known mechanism. The
  [contract]({T}) gives both identities and the case table. The Section 5.1 law is symmetric, so
  both terms vanish on it ([derivation]({T}), pinned by `tests/unit/test_drtmle_h1_symmetry.py`).
  Its simulation cannot show the defect. RM40 read both appendices, Section 3.2 and Section 6 in
  PMC5793673, formula images included.""",
    ),
    (
        """  356. Read first-hand. §3.1 and equation (2) are p. 9;""",
        """  356. Read first-hand by the RM19 review. RM40 did not read this version. §3.1 and equation (2) are p. 9;""",
    ),
    (
        """  | Theorem 2, page 20 | the asymptotic linearity result for one arm indicator |""",
        """  | Theorem 2, page 20 | the asymptotic linearity result for one arm indicator |
  | Appendix A.1, equations (14) to (19), page 26; equations (20) and (21), page 27; the bound on (21), page 28 | the proof of Theorem 1, and the step this entry records as a defect |
  | Appendix A.2, Lemma 1, page 29; Lemma 2, page 30 | the asymptotic linearity of the drift, and the kernel rates of the reductions |""",
    ),
    (
        """  The package applies Theorem 2 to each arm indicator and stacks the arm estimators above two
  arms.""",
        f"""  **Source defect: the step at equation (21).** The proof of Theorem 1, in Appendix A.1, defines
  $\\hat e_0 = E[Y - m_1 \\mid A = 1, M = 1, g_0(W), \\hat g(W)]$ and replaces it by
  $e_0 = E[Y - m_1 \\mid A = 1, M = 1, g_0(W)]$. Page 28 calls the difference, equation (21),
  $O_P(\\lVert \\hat g - g_0 \\rVert^2)$. The difference is linear in $\\hat g - g_0$ when the error
  of $\\hat g$ breaks the level sets of $g_0$. Lemma 1 and Theorem 2 inherit the step. Lemma 2
  bounds a different comparison, a kernel regression on $\\hat g$ against one on $g_1$, and is not
  affected. RM40's audit and the RM40 implementation read Appendix A.1, equations (14) to (21),
  Lemma 1 and Lemma 2 in the arXiv v1 manuscript. They did not compare the journal version. The
  [contract]({R}) states the consequence for this route.

  The package applies Theorem 2 to each arm indicator and stacks the arm estimators above two
  arms.""",
    ),
]
s = open(root + path, encoding="utf8").read()
for a, b in reps:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(root + path, "w", encoding="utf8", newline="\n").write(s)
print("ok")
