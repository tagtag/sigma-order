#!/bin/bash
# Long tables (evaluator, id, order, sigma) and corpus files from the sigma runs:
# LLaDA and iLLaDA (RunPod, leading space) on the three corpus sets, bert-base on
# Ref. [1]'s corpora (the paper's results_sigfb; WordPiece has no seam).
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_prefix/results_sigma" "$DATA/runpod_illada/results_sigma" "$OI/results_sigfb"
conv() { "$PY" "$AN/sagawa_to_graph_inputs.py" "$WORK/inputs_$1" "${@:2}"; }
P="$DATA/runpod_prefix/results_sigma"; I="$DATA/runpod_illada/results_sigma"
conv llada_graph  $P/sigfb_LLaDA-8B-Base__graphcorpus__*.json
conv llada_gpt    $P/sigfb_LLaDA-8B-Base__graphcorpus_gpt__*.json
conv llada_sagawa $(ls $P/sigfb_LLaDA-8B-Base__*.json | grep -v graphcorpus)
conv illada_graph  $I/sigfb_iLLaDA-8B-Base__graphcorpus__*.json
conv illada_gpt    $I/sigfb_iLLaDA-8B-Base__graphcorpus_gpt__*.json
conv illada_sagawa $(ls $I/sigfb_iLLaDA-8B-Base__*.json | grep -v graphcorpus)
conv bert_sagawa  $OI/results_sigfb/sigfb_bert-base-uncased__*__0-1.json
ls -d "$WORK"/inputs_*
