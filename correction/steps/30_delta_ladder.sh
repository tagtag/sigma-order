#!/bin/bash
# Ref. [1]'s quantity over the 24 arrangements on Ref. [1]'s corpora: written-order
# position, authored / causal components and the causal share, for the gpt2
# ladder (ICR) and Qwen3-4B (RunPod), three ways: first version (2-T, no leading
# space), Ref. [1]'s convention (leading space), and 2-S without the leading space.
source "$(dirname "$0")/common.sh"
need "$OI/merge_blkord.py" "$OI/results_blkord_sagawa" "$OI/results_blkord_retok" "$DATA/runpod_prefix/results_delta"
for way in old sagawa retok; do
    d="$WORK/delta_ladder_$way"; rm -rf "$d"; mkdir -p "$d"
    case $way in
        old)    src="$OI/results_blkord" ;;
        sagawa) src="$OI/results_blkord_sagawa" ;;
        retok)  src="$OI/results_blkord_retok" ;;
    esac
    for m in gpt2 gpt2-medium gpt2-large gpt2-xl; do cp "$src"/blkord_${m}__*.json "$d"/; done
    [ "$way" = old ] && cp "$OI"/results_blkord_gpu/blkord_Qwen_Qwen3-4B-Base__*.json "$d"/ 2>/dev/null
    [ "$way" = sagawa ] && for c in Opus46 GPT54 GPT56 Gemini31 Fable5; do
        cp "$DATA/runpod_prefix/results_delta/blkord_Qwen_Qwen3-4B-Base__${c}__0-1.json" "$d"/; done
    echo "################ $way ($(ls "$d" | wc -l) files)"
    "$PY" "$OI/merge_blkord.py" --dir "$d" --out "$d/summary.json"
done
