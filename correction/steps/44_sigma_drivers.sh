#!/bin/bash
# What sets sigma across the 24 arrangements of one text (LLaDA): within-text R^2
# of sentence positions, and where the long sentences sit.
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_prefix/results_sigma"
P="$DATA/runpod_prefix/results_sigma"
"$PY" "$AN/order_drivers.py" graph "$P/sigfb_LLaDA-8B-Base__graphcorpus__*.json" \
    gpt "$P/sigfb_LLaDA-8B-Base__graphcorpus_gpt__*.json" sagawa "$P/sigfb_LLaDA-8B-Base__[FGO]*.json"
