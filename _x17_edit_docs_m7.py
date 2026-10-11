WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def edit(path, pairs):
    p = WT + path
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


edit(
    "docs/references.md",
    [
        (
            """confidence intervals in both simulations". The published article was not reachable from this
  environment during X17, so the
  [per-arm contract](technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design)
  cites the preprint locators.""",
            """confidence intervals in both simulations". The published article was not reachable from this
  environment during X17. The RM5 audit above read it, but it recorded no page locators. So the
  [per-arm contract](technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design)
  cites the preprint locators and says so.""",
        )
    ],
)

edit(
    "docs/technical-reference/validation-methods.md",
    [
        (
            """End-to-end mutations drop every selector weight or drop the shared outcome-adaptive
mechanism weights. The per-arm design has its own control: integer weights must equal
duplicated rows, and dropping the weights from the per-arm mechanism fails that test. Each mutation moves a manual refit that runs on the surface's seeds at strengths
0.2 and 0.3. Neither control reads a surface cell, because its grid holds the anchor alone and the
anchor runs no refit. Each control requires a move above one part in a thousand of the unmutated
refit's estimate.""",
            """End-to-end mutations drop every selector weight or drop the shared outcome-adaptive
mechanism weights. Each mutation moves a manual refit that runs on the surface's seeds at
strengths 0.2 and 0.3. Neither control reads a surface cell, because its grid holds the anchor
alone and the anchor runs no refit. Each control requires a move above one part in a thousand of
the unmutated refit's estimate.

The per-arm outcome-adaptive design has its own weight controls in
`tests/unit/test_outcome_adaptive_per_arm.py`. Integer weights must equal duplicated rows, and a
cross-fitted longhand with fixed weights must agree to `1e-8`. Dropping the weights from the
per-arm mechanism, in sample or in each fold, fails these checks.""",
        )
    ],
)

edit(
    "docs/technical-reference/evidence.md",
    [
        (
            """The tied rows take the pooled projection, the curve equals Theorem 1's row by row and differs from the efficient influence function by more than `1e-3` there. A longhand of the construction agrees to `1e-8` | a design column fed to the wrong arm, a complement taken off the simplex, one shared coefficient, a block-diagonal covariance, the efficient curve reported in place of Theorem 1's, or dropped weights. Each of these nine mutations, applied by monkeypatch, fails one of these tests |""",
            """The tied rows take the pooled projection, the curve equals Theorem 1's row by row and differs from the efficient influence function by more than `1e-3` there. A longhand of the in-sample construction and one of the cross-fitted construction with fixed weights agree to `1e-8` | a design column fed to the wrong arm, a complement taken off the simplex, the observed-arm prediction as the design, one shared coefficient, a block-diagonal covariance, the efficient curve reported in place of Theorem 1's, dropped weights, and in each fold the wrong column, the first column, dropped weights or a stitched out-of-fold design. `TestEachMutationFailsItsCheck` applies each of these 13 mutations by `monkeypatch` and requires its check to fail |""",
        )
    ],
)

edit(
    "docs/technical-reference/collaborative-tmle.md",
    [
        (
            """| `tests/unit/test_outcome_adaptive_per_arm.py` | an exact law on which the two designs differ, the curve of Theorem 1 row by row, a longhand of the construction to `1e-8`, the joint covariance, and fixed weights against duplicated rows. Each of nine monkeypatch mutations fails one of these tests |""",
            """| `tests/unit/test_outcome_adaptive_per_arm.py` | an exact law on which the two designs differ, the curve of Theorem 1 row by row, in-sample and cross-fitted longhands to `1e-8`, the joint covariance, and fixed weights against duplicated rows. Its class `TestEachMutationFailsItsCheck` applies 13 mutations by `monkeypatch`, and each one fails its check |
| `tests/unit/test_shared_oat_replay.py` | the shared design refits replication 0 of each registered `ctmle3` study to its committed rows |""",
        )
    ],
)
print("ok")
