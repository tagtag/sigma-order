#!/bin/bash
# Delta_block of the three MLMs with left-to-right unmasking only (Section 3.4):
# midrank, r, components, causal share, value for the written arrangement.
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_prefix/results_sigma" "$DATA/runpod_illada/results_sigma" "$DATA/bert_sigfb"
P="$DATA/runpod_prefix/results_sigma"; I="$DATA/runpod_illada/results_sigma"; S="$DATA/bert_sigfb"
"$PY" "$AN/mlm_delta_l2r.py" \
    LLaDA-ours "$P/sigfb_LLaDA-8B-Base__graphcorpus__*.json" LLaDA-gpt "$P/sigfb_LLaDA-8B-Base__graphcorpus_gpt__*.json" \
    LLaDA-sagawa "$P/sigfb_LLaDA-8B-Base__[FGO]*.json" \
    iLLaDA-ours "$I/sigfb_iLLaDA-8B-Base__graphcorpus__*.json" iLLaDA-gpt "$I/sigfb_iLLaDA-8B-Base__graphcorpus_gpt__*.json" \
    iLLaDA-sagawa "$I/sigfb_iLLaDA-8B-Base__[FGO]*.json" \
    bert-ours "$S/results_sigfb_graph/sigfb_bert-base-uncased__graphcorpus__*.json" \
    bert-gpt "$S/results_sigfb_gpt/sigfb_bert-base-uncased__graphcorpus_gpt__*.json" \
    bert-sagawa "$OI/results_sigfb/sigfb_bert-base-uncased__*__0-1.json"
