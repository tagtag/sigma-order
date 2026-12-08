#!/bin/bash
# Sensitivity power analysis (Methods, "Sample sizes"): for each comparison between
# causal texts and non-causal texts, the smallest rank-biserial r that the two-sided
# Mann-Whitney U test at the 5% level detects with 80% power (Noether 1987), with a
# simulation check.  Group sizes are counted from the stored setting-1 results of
# Qwen3-4B-Base.  About one minute.
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_prefix/results_delta"
"$RSCRIPT" "$AN/power_sensitivity.R" "$DATA/runpod_prefix/results_delta" 0.05 0.80 10000 20261208
