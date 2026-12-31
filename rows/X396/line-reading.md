VERDICT: right with a change

**1. Tie adjacent predictions instead of zeroing them.** At `plan.md:87,289`, for AdaptiveIPTW prediction cuts alone, tie adjacent x,y when `abs(x-y) <= max(1e-10, 1e-9*max(abs(x),abs(y)))`. Keep whole ties and weight orders unchanged (`inference/_hidden.py:229–249`). The absolute tolerance covers the reported 1e-11 noise. All 120 fold permutations preserved T. Relative ties alone moved T by up to .007915 (`adaptive.py:106–130`).

**Largest 95% interval change** was .40107 in width. In a selected five-fold one_step fit (seed 72855952, n=540), true treated risks 1e-9 and 9e-9 had 0/270 and 8/180 followers. Zeroing both erased the empty prefix, dropping reach from .50000 to .30785 and shrinking the planned interval from [−.65662, .39100] to [−.44857, .19799]. Conversely, starting both blocks one float below 1e-8 and moving the second to 1e-8 broke an existing tie and restored the wider interval at unchanged estimate (`adaptive.py:42–104`).

Near 1, relative ties absorb 1e-11. Zeroing also merged test values −.2 and −.1, possible under unrestricted stochastic regression (`estimators/iptw.py:1545–1547,1640`). Continuous costs are excluded (`plan.md:175`). Any fixed tolerance can merge real risks or miss solver error. At a billion followers 9e-9 means nine expected events. Under separation, logistic residues 4.22e-5–3.56e-4 survived both rules, giving T=.03307 versus .02467 tied (`adaptive.py:131–146`).

**2. Yes, on main.** X334 orders initial arm predictions. Floors and logits affect targeting, whose residual supplies credit (`estimators/tmle.py:13179–13189,13252–13262,13325–13330`, `fluctuation/iterative.py:796–821`, `inference/_hidden.py:361–374,406–414`).

Seed 81726950, n=1200, known g=.06, five folds, rule versus never. No events among 190 subgroup rows, 14 treated. Tying only predictions below 1e-8 cut SE **.026547 → .018787 (−29.2%)** at fixed fit. Treated predictions spanned 4.57e-12–7.33e-12. This experimental fit used unpenalized logistic regression under separation with tight Newton-CG tolerance. Default penalized logistic showed no change (`point.py:24–57`).

Scripts are in `evidence/line-reading/`. I did not run billion-row fits, unavailable studies or coverage checks. Plans check found 0 errors and 5 missing archive commit warnings.
