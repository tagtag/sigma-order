#!/bin/bash
# Settings 1, 2A and 2B on the Claude-Gemini corpus and the ChatGPT corpus, five
# autoregressive models, and setting 2B of Qwen3-4B-Base on Ref. [1]'s corpora
# (Table of the three settings, Section 3.2). Setting 1: data/runpod_prefix;
# settings 2A and 2B: data/runpod_ab (RunPod, 2026-11-27).
source "$(dirname "$0")/common.sh"
need "$OI/merge_blkord.py" "$DATA/runpod_ab/results_delta_2a" "$DATA/runpod_ab/results_delta_2b" "$DATA/runpod_prefix/results_delta"
run() {  # label, source dir, glob
    d="$WORK/settings_$1"; rm -rf "$d"; mkdir -p "$d"
    cp $2/$3 "$d"/
    echo "######## $1 ($(ls "$d" | wc -l) files)"
    "$PY" "$OI/merge_blkord.py" --dir "$d" --out "$d/summary.json" | sed -n '/^evaluator  *dir  *authored/,/^$/p'
}
for c in graphcorpus graphcorpus_gpt; do
    run "1_$c"  "$DATA/runpod_prefix/results_delta" "blkord_*__${c}__0-1.json"
    run "2a_$c" "$DATA/runpod_ab/results_delta_2a" "blkord_*__${c}__0-1.json"
    run "2b_$c" "$DATA/runpod_ab/results_delta_2b" "blkord_*__${c}__0-1.json"
done
run "2b_sagawa_qwen" "$DATA/runpod_ab/results_delta_2b" "blkord_Qwen_Qwen3-4B-Base__[FGO]*__0-1.json"
