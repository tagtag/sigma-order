#!/bin/bash
# Ref. [1]'s quantity on the graph-defined corpora (chain vs empty, judged), five
# autoregressive models, Ref. [1]'s convention (RunPod): within-text decomposition
# and Ref. [1]'s own between-set comparison of the raw sigma_block.
source "$(dirname "$0")/common.sh"
need "$OI/merge_blkord.py" "$DATA/runpod_prefix/results_delta/blkord_*graphcorpus__0-1.json"
for c in graphcorpus graphcorpus_gpt; do
    d="$WORK/delta_$c"; rm -rf "$d"; mkdir -p "$d"
    cp "$DATA"/runpod_prefix/results_delta/blkord_*__${c}__0-1.json "$d"/
    echo "################ $c"
    "$PY" "$OI/merge_blkord.py" --dir "$d" --out "$d/summary.json"
    echo "-- raw sigma_block of the written order, chain vs empty"
    "$PY" "$AN/blkord_between.py" "$d/blkord_*.json"
done
