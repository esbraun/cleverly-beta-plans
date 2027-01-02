# Run from the library root. No canonical tree search.
rg -l -g 'test_*.py' -g '!tutorial_semantics/**' 'TMLE|IPTW|SDR\(|\.summary\(|\.to_frame\(|\.to_dict\(|\.assess\(|\.plot\(|support_reason|support_evidence|support_limits|OutcomeTailWarning|reviewed function|memory_guard|\.cautions\b' tests/unit | LC_ALL=C sort
