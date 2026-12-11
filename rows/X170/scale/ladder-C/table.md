| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-R0 | timed_out | 100000 | 100 | L0 | - | - | - | 8.87 | - | None | None |
| build-n10000 | completed | 10000 | 100 | L0 | 153.3 | 0.1 | 153.2 | 3.99 | 485.66 | 10 | 40 |
| build-n100000 | timed_out | 100000 | 100 | L0 | - | - | - | 8.44 | - | None | None |
| build-n30000 | completed | 30000 | 100 | L0 | 743.8 | 0.1 | 743.6 | 8.77 | 354.26 | 10 | 40 |
| build-n300000 | timed_out | 300000 | 100 | L0 | - | - | - | 2.16 | - | None | None |
{
 "slope": 1.4531220558693116,
 "se": 0.011420851576995105,
 "local_slopes": [
  {
   "from": 10000.0,
   "to": 30000.0,
   "slope": 1.4380360887477963
  }
 ],
 "left_out": [
  [
   "build-n100000",
   "timed_out"
  ],
  [
   "build-n300000",
   "timed_out"
  ]
 ],
 "measure": "overhead",
 "axis": "n",
 "group": "n",
 "note": "the SE resamples warm repeats only; it carries no between-cell variation"
}
