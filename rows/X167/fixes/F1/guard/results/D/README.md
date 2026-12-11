# Job D: pin-vs-branch pair (n=10,000, default route, cold + 3 warm)
Machine: nproc 4, Intel Xeon 2.10GHz, 15 GB. torch 2.15.0+cpu, scikit-learn<1.10.
Commits: branch cleverly-tmle claude/x167-f1 b9e2509ff2b5858562f3bcb1376b4afae0fc50ff; pin 4b50873de9; plans 79a3ef6de.
Start 2026-12-10 22:30Z; pin ended ~23:18Z; branch ended ~00:01Z.
- pin: completed, peak_rss 4655357952 B, walls (cold, warm x3) 715, 671, 675, 679 s
- branch: completed, peak_rss 913227776 B, walls (cold, warm x3) 557, 551, 544, 562 s
