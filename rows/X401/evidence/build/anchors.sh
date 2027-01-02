git -C tmle diff --stat ce2f794c437d5161e86fa11613e6a4a1d5b3ec0d 3433b5da7c470b6b4ce4ec959a94ca4052edcc85 -- src/cleverly
grep -nE 'def (bootstrap_is_diagnostic|spread_columns|to_dict|with_precedent_status|median_estimates|interval_reference)|_level_hits:' tmle/src/cleverly/inference/influence.py
