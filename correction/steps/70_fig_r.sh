#!/bin/bash
# Figure 2 of version 5 (Section 3.4): rank-biserial r of the midrank of the
# written arrangement, causal vs non-causal texts, with 95% bootstrap confidence
# intervals (2000 replicates, texts resampled within corpus x category), for
# Delta_block of the five autoregressive models (setting 1), Delta_block of
# LLaDA-8B-Base and iLLaDA-8B-Base (left-to-right unmasking) and sigma of the two
# MLMs; three corpus groups.  Writes figures/fig2_r.pdf and figures/r_compare.tsv.
# About one minute.
source "$(dirname "$0")/common.sh"
need "$OI/results_blkord_sagawa" "$DATA/runpod_prefix/results_delta" \
     "$DATA/runpod_prefix/results_sigma" "$DATA/runpod_illada/results_sigma"
"$RSCRIPT" "$AN/fig_r_compare.R" "$OI" "$DATA" "$CORR/figures" 2000 20261217
