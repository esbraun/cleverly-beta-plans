# RELEASE-0.2.11 plan review 1

Opus, medium effort, 2026-12-07, on plan rev 1 (858a48fb). No blockers, 3 majors, 6 minors.
Checked correct: X2 #951 inside 0.2.10 (merge-base), version policy, 28 notebooks, TWINS 900 s
default, publish.yml (testpypi unapproved, pypi approved), pages after publish, every PR number
and title.

| # | sev | finding | remediation (rev 2) |
| --- | --- | --- | --- |
| M1 | major | G2's check fails: finding files name no PR, and X182-F5 (blocker, #1010) is missing from TRACKER's fix table | G2 lists blockers and majors from `Severity:` lines and finds each merged PR through gh |
| M2 | major | Section 2 missed X182-F5 (blocker) and X172-F2 (major, #1011); X150-F5 is X151-F1's alarm | section 2 rebuilt as a per-finding table from the severities |
| M3 | major | G5 cannot see a study that should have been regenerated and was not | each fix PR states "study moved"; G5 reads those lines |
| m1 | minor | G1 required minors merged; audit plan allows hand-off | G1 reads "merged or handed to a named owner" |
| m2 | minor | G2 counted hand-off to an open feature row as gating | such a fix follows the 3-day fix-flow rule to main |
| m3 | minor | New majors after the gate shipped next release, narrower than Eric's ask | any blocker or major filed before the tag holds the release; minors go next |
| m4 | minor | Slow notebook refit check missing | added to 6.1 step 6 |
| m5 | minor | Contributors section missing | added, dropped if empty |
| m6 | minor | Steps not mapped to releases.md | 6.1 and 6.2 name the releases.md steps they carry out |

Not verifiable from the cloud: environment protection settings (403; inferred from the 0.2.10 run),
check-runs on main (use `actions/runs/<id>/jobs`). Loop ends: all findings adopted, none open.
