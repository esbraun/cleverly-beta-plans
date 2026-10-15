from cleverly.datasets import offers
orig = dict(offers._LAW)
for y0 in (-0.6, -0.9, -1.2):
    offers._LAW.update(orig, y_engaged=2.0, y_intercept=y0); offers._truth_table.cache_clear()
    t = offers.offers_truth()
    print(f"y0={y0}: " + " ".join(f"{k[:-1].split('[')[1]}={v:.3f}" for k, v in t.items() if k.startswith("ey")) + f" | wb-none {t['ate_regimen[win_back vs none]']:+.3f} wb-disc {t['ey_regimen[win_back]']-t['ey_regimen[discount]']:+.3f}")
