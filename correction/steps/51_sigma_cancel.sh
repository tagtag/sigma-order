#!/bin/bash
# Not used in the paper (D_r2l was dropped on 2026-11-29); kept as a record.
# Whether the separation cancels in sigma: for the written arrangement w and its
# reversed arrangement, causal vs non-causal on Delta_block (left-to-right),
# D_r2l (right-to-left), their difference sigma(w) - sigma(w~), sigma(w), and the
# part sigma(w) + sigma(w~) that Eq. (sigma-diff) does not constrain. LLaDA, iLLaDA.
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_prefix/results_sigma" "$DATA/runpod_illada/results_sigma"
P="$DATA/runpod_prefix/results_sigma"; I="$DATA/runpod_illada/results_sigma"
"$PY" "$AN/sigma_cancel_check.py" \
    LLaDA-ours "$P/sigfb_LLaDA-8B-Base__graphcorpus__*.json" LLaDA-gpt "$P/sigfb_LLaDA-8B-Base__graphcorpus_gpt__*.json" \
    LLaDA-sagawa "$P/sigfb_LLaDA-8B-Base__[FGO]*.json" \
    iLLaDA-ours "$I/sigfb_iLLaDA-8B-Base__graphcorpus__*.json" iLLaDA-gpt "$I/sigfb_iLLaDA-8B-Base__graphcorpus_gpt__*.json" \
    iLLaDA-sagawa "$I/sigfb_iLLaDA-8B-Base__[FGO]*.json"
