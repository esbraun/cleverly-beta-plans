# X129 plan review 4 (Opus, medium)

Fourth review of plan rev 4 against cleverly-tmle `69f2ff1e7`. All nine review-3 findings
resolved. Verdict: amend then implement. All findings adopted in rev 5; the one major was a list
of tests and docs to update, so the review loop ends here (no design change remained).

1. Major. The coarse C5a value turns the shared outcome learner
   `Pipeline(PolynomialFeatures(2, interaction_only), LogisticRegression)`
   (`tests/unit/_learned_rule_support.py:64-71`) `donsker`; three negative witnesses
   (`test_learned_rule_ep.py:1041-1045`, `test_learned_rule_contrast.py:481`,
   `test_learned_rule_refusals.py:262-271`) rely on it reading adaptive; docs and READMEs state the
   old value. Adopted: witnesses switch to a tree; a new case pins the pipeline on T43; docs listed.
2. Minor. Fixed or scheduled EP sieve value unstated (`_support.py:983-985`). Adopted.
3. Minor. B2 would cite F28; the frozen `t`-tier reason contradicts 1.1 for a `LassoCV` fit.
   Adopted: B2 cites no study; the `t`-tier reason takes precedence, named as a known
   conservative inconsistency.
4. Minor. Survival tests touched by removing `default_nuisances` unlisted. Adopted.
5. Minor. No pinned `IPSI` case. Adopted.
