Fri Jan  1 20:44:41 UTC 2027 — Started. Next clone and BASE checks.
Fri Jan  1 20:50:07 UTC 2027 Step 1. Reproduced all nine findings on BASE, including seven surviving mutations and the two documentation gaps. Next M1 resumed failures.
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  patch-1.diff
0 patch-1.diff
Fri Jan  1 20:50:32 UTC 2027 Step 2. M1 reads attempt 2 after a kill. Explicit attempt 1 still rejects 2. Next M2 machine checks.
53990d32420afe5671faf31fa38d16215fab8709000a5a45f5891b157a7d1cdb  patch-2.diff
3736 patch-2.diff
Fri Jan  1 20:51:02 UTC 2027 Step 3. M2 mixed writers and independent merge pass, wrong restore, resume and versions refused. Next M3 mutation controls.
125367f2dbceeed4818c7c365290c490be8db28ae7fd0b4a1d208434b780b178  patch-3.diff
9929 patch-3.diff
Fri Jan  1 20:51:32 UTC 2027 Step 4. M3 added six synthetic controls and an observed-denominator witness. 26 passed. Next M4 guide diff.
08da4e6afefe72925610115f1b70f9ec9ee717f92fb711aecb9853e6154bdf73  patch-4.diff
12912 patch-4.diff
Fri Jan  1 20:51:46 UTC 2027 Step 5. M4 updated Design rules and checked the guide diff in reverse. Next m1 to m5.
08da4e6afefe72925610115f1b70f9ec9ee717f92fb711aecb9853e6154bdf73  patch-5.diff
12912 patch-5.diff
Fri Jan  1 20:53:02 UTC 2027 Step 6. m1 vector flags, m2 sealed read-only, m3 locked snapshot and kills, m4 between-run instructions, m5 frozen cache. 32 passed. Isolated timings 0.0173s and 3.4021s. Next Final docs, mutations and checks.
9e6eda5551da3525972a70306d7a6f6fc2dad1415b9d7727087beb5c936bde19  patch-6.diff
21907 patch-6.diff
Fri Jan  1 20:57:35 UTC 2027 Step 7. 9/9 mutations caught, 211 targeted and 8753 docs passed. Static 12420 passed, one skipped, two missing-data failures repeated on BASE. Ruff and mypy passed. Next Independent review of the saved repair.
14f5af52bcbc1d8649f8adcb97c632cb88ec8a629f33cd56ef42b9f1def75c4f  patch-7.diff
24172 patch-7.diff
