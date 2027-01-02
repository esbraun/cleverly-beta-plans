# X433: reading of plan rev 2

2027-01-02, plan at 30631aac. **Clear. The build can start on X428's 5e7669c0.**

- Both majors and both minors are in. The PAR takes the exact move plus the noise on empty cuts, independent rows keep their own credit, and nonempty cuts stay as they are.
- X424's study does not rerun, and all four wrong surfaces fail the direct enumeration with the noise on.
- Coverage of .957 on the empty fits of `small12` is enough. On 6,700 more fits with the plan's `check.py`:

| study cell | fits | PAR | PAF | empty fits | PAR | PAF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 extrap, five folds | 598 | .993 | .985 | 213 | 1.000 | 1.000 |
| 1 extrap, in sample | 1,320 | .994 | .992 | 483 | 1.000 | 1.000 |
| 2 small12 at −1, five folds | 1,163 | .974 | .962 | 895 | .970 | .961 |
| 3 small12 at zero, in sample | 3,641 | .951 | .943 | 2,932 | .955 | .944 |

- The closest gate is the PAF of cell 3: .943 against .930 over all 4,800, and .944 against .931 on the empty fits. That is more than three standard errors each. The controls cover .911 (cell 4, PAF, line .936) and .846 (cell 5, PAR) on their empty fits.
- One request for the build: assert the hook of a control per eligible fit or per cell, never on every fit. X426's study stopped on that.
