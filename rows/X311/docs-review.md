# X311 documentation review

Independent review of 90c893ccf2d...6205f72bc7d requested edits to both routed plotting pages and the output inventory. The reviewer checked the conditional-effects pages against the study and the nuisance standard. The three advisory notebooks (conditional effects, plots and subgroup effects) and results-assessment.md need no edits. The held-out example uses gain and AUTOC.

| Finding | Action at 908d5a3d8a06 |
| --- | --- |
| A comparison band can have a different label from the primary one. | Both plotting pages direct readers to the selected score's figure notes. |
| Learner responsibility | The plots guide names the user's choice and validation and links to the checks. |
| Missing inventory item | The reading-output guide lists TargetingCurve.to_frame() with the band fields. |
| Coverage wording | The alpha docstring gives the nominal joint level for the grid below one. |

A fresh repeat reviewer passed all four fixes at 6205f72bc7d..908d5a3d8a06 with zero blockers, majors or minors. Plot lines 326–330 and summary lines 154–164 confirm the selected versus primary scope. The endpoint is excluded at targeting_curves.py 1811–1855.

Docs impact passed without waivers. Two plots guide tests passed. Targeted prose checks retained the existing accepted finding 17d8f38548f7. The X237 trial merge with a758cbf7182c is clean for both shared files.
