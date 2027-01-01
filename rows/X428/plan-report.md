**Ready for independent plan review.** Allow 2–4 working days after X424 merges if reviews are prompt and the Google study passes. The full calculation keeps the estimate and interval. Both interim withholding rules are out. No library change, commit, push or registered draw.

**Pending Google work** — runner-brief-x428.md, after code and declaration review. Two 52-fit BASE smokes took 6.809 and 5.375 CPU-seconds. Budget 1.89 CPU-hours before overhead, reserve 3. Each of seven production cells must clear 3,724/4,000 for each target. Each of six independent thin-law controls must fall short. At .95 versus .90 assumed coverage, the joint success bound is .999999044. No result is claimed yet.

### Rule in three sentences

Count distinct positive-weight responding clusters on each empty or agreeing cut. Use slope reach for PAR and the larger of slope and targeted risk replacement for PAF, replacing the reference regression over the reference cut and the natural regression only on rows that received the arm. Credit each arm’s squared cluster sums of signed residual contributions and deduct existing node variance once.

### What changes

Today a supported fit can give a misleading interval. On sparse draw 2, PAF was −.23932 [−.40480, −.07384] against .25373, with PositivityWarning and OutcomeTailWarning. The proposed calculation widens it without changing the estimate. Until release, publish the warning in §7. No label work.

| Sparse design | Fits | BASE PAR/PAF hits | Full |
|---|---:|---:|---:|
| Independent rows in fours |100|29/28|100/97|
| Shared outcomes |100|37/48|100/99|
| Sizes 1 and 7 |100|41/56|100/100|
| Shared treatment and response, varying outcomes |60|12/17|58/58|
| Shrinking outcome model |60|16/15|60/58|
| 20 groups |40|13/14|40/39|
| JK1 |40|13/13|40/39|

| Sparse ID responders | Fits | BASE | Full |
|---|---:|---:|---:|
| None |10|0/0|10/10|
| All equal |61|0/2|61/61|
| Mixed |29|29/26|29/26|

**Limit.** Mixed draw 3 still misses. Conditional coverage after selecting cuts is not guaranteed. The known-risk comparison gave 74/93 hits on the ID law. On five-fold extrap, direct averaging verified O′ .098327 versus .087935 under withdrawn rev 2. Section 4 gives the remaining groups and projected silent coverage. The X413 projection flagged all thin fits in the main designs except one unequal draw covering both. Actual silence needs integrated replay. The screens are exploratory.

**Open questions.** Reconcile the interface with X424 rev 3 when available. I used the withdrawal and script at ac97cb6c. Their written five-fold comparison is .840 to .962, different from the supplied .856 to .975. I could not verify the supplied tilted figures or a separate X396 plan. I checked branch logs, not full unmerged code. One explicit clustered study may move. I recommend Recorded before, with no rerun on current evidence. Missing individual artifacts prevent an exact changed-fit count.

### Commands and last results

Start date -u — Fri Jan  1 21:28:22 UTC 2027. Latest resumption 21:51:42 UTC. Sites used were GitHub and the Python package index. Individual download hosts were not logged.

- git clone --filter=blob:none --no-checkout, sparse-checkout set --no-cone and checkout — f53face3e and 3248ddc67. Review branch missing twice, fetch by ac97cb6c7702df19196ac0386babf276c96b0c90 succeeded.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — wcwidth==0.9.4. Verified cleverly.__file__ in BASE.
- python base.py 60 — clustered PAR .266667. python sample.py with 100 ids shared unequal, 60 mixed shrink, 50 smooth, 40 twenty jk fewG — last additional batch 55.134 CPU-seconds.
- python audit.py *.bin and python read.py *.bin on own scratch samples — shared few mixed PAR 5/5. python attack.py — pipeline replicate refit refused. python witness.py — extrap 998 529 .087935 .098327 −1.16072.
- python count.py tmle/tests/canonical — union .00000727147, .00581717 for 800. python study.py smoke — CPU 5.374978. All ten Python files compile.
End date -u — Fri Jan  1 22:00:11 UTC 2027

