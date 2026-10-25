# Accuracy review 2: schedules-and-intensity.ipynb

Reviewer: a fresh Opus medium agent with repository access, read-only, on cleverly-tmle 4e12ef09
(after the persona round 3 fixes). Outcome: no blocking finding; 2 major, 8 minor, all fixed in
the next commit. Every printed number matches its output and `sweep.log`.

Confirmed correct: 20% to about 33% (0.4/1.2); "weights average 1" (`PolicySupport.mean_ratio`
has expectation 1 inside the support); the effective sample size is reported, never graded
(`assessment.py`); the subset ratio from 20 refits is noisy (95% range about 0.69 to 1.31); the
bound explanation paraphrases the `ipsi` refusal and the joint-policy gap; the adjusted
regression reading (adding an H×M term gives +0.074 against +0.0731); the dose units (a tenth of
each conditional SD); placebo t on 19 degrees of freedom; both method-evidence rows; T35 matches
any learner, so a flexible refit stays `supported`. No main-path explanation sits in a dropdown
to meet the budget.

| # | cell | quote | class | fix made |
| --- | --- | --- | --- | --- |
| 1 | sensitivity comment and reading | "the 10% of patients … swap them"; "for a tenth of patients" | major | accuracy-1 F10 had come back: only high and low patients in the tail swap (about 6.8%). Both now say so |
| 2 | estimate-heading | "If the estimate moves … report the flexible fit" | major | now "differ by more than about a standard error" |
| 3 | failure-reading | "so its interval is wider" | minor | "which helps make its interval wider" (F7) |
| 4 | estimate-heading | "makes up for it when the treatment model is right" | minor | "keeps the estimate on target (the Details cover the interval)" |
| 5 | method-evidence, dose-association-reading | "cover that"; "correct what that model still gets wrong" | minor | the dose outcome model contains the law's logit, so the sweep covers a learned classifier only partly; the weights are now "a safeguard in case that model is wrong" |
| 6 | dose-support-reading | "keeps about 60% of the rows" | minor | "is worth about 60% of the rows" |
| 7 | sensitivity-reading | "the finding that the nudge helps survives" | minor | "survives a swap of this size" |
| 8 | protocol comment | "in the order the output prints them" | minor | dropped |
| 9 | dose-identify comment | "conditions for missing outcomes" | minor | "missing outcomes or a mediator: not used here" |
| 10 | refutation-reading | "by more than 0.01 standard errors" | minor | "on average" |

Accuracy-1 findings: F1 to F3, F5, F6, F8, F9 and F11 still fixed; F4 removed with its sentence;
F7 and F10 restored (rows 3 and 1).

Quiz (persona 3, against the key): Q1 to Q7 correct, Q7 3 of 3. persona-3.md now records the
cells each answer cited.
