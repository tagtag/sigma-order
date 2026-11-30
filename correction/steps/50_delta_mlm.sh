#!/bin/bash
# Ref. [1]'s quantity (order comparison) for masked models, from the log-probabilities
# stored by the sigma runs: LLaDA, iLLaDA (trained at every mask rate), and bert-base
# (15 % mask rate; its assembly starts far outside training).
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_prefix/results_sigma" "$DATA/runpod_illada/results_sigma" "$DATA/bert_sigfb"
P="$DATA/runpod_prefix/results_sigma"; I="$DATA/runpod_illada/results_sigma"; S="$DATA/bert_sigfb"
for m in LLaDA iLLaDA; do
    R=$P; [ $m = iLLaDA ] && R=$I
    "$PY" "$AN/delta_from_sigfb.py" $m-graph "$R/sigfb_$m-8B-Base__graphcorpus__*.json" \
        $m-gpt "$R/sigfb_$m-8B-Base__graphcorpus_gpt__*.json" $m-sagawa "$R/sigfb_$m-8B-Base__[FGO]*.json"
done
"$PY" "$AN/delta_from_sigfb.py" bert-graph "$S/results_sigfb_graph/sigfb_bert-base-uncased__graphcorpus__*.json" \
    bert-gpt "$S/results_sigfb_gpt/sigfb_bert-base-uncased__graphcorpus_gpt__*.json" \
    bert-sagawa "$OI/results_sigfb/sigfb_bert-base-uncased__*__0-1.json"
