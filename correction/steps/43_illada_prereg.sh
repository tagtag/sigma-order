#!/bin/bash
# The tests fixed before the seam-free iLLaDA run (README.md of causal_corpus,
# 2026-11-26): share of (text, first sentence in A/B/C) cases in which ending
# with D gives the largest sigma, against 1/3.
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_illada/results_sigma"
I="$DATA/runpod_illada/results_sigma"
"$PY" "$AN/prereg_illada.py" graph-defined "$I/sigfb_iLLaDA-8B-Base__graphcorpus__*.json" \
    ChatGPT "$I/sigfb_iLLaDA-8B-Base__graphcorpus_gpt__*.json" "Ref.[1]" "$I/sigfb_iLLaDA-8B-Base__[FGO]*.json"
