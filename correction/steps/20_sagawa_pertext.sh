#!/bin/bash
# Per-text check against Ref. [1]'s shipped numbers (gpt2, 5 corpora, 1000 texts):
# written-order Delta vs sigma_block / T. Ref. [1]'s convention must agree to
# float precision; the run re-tokenized after rearranging (2-S) without the
# leading space, and the first version (2-T, no leading space), are shown for
# comparison.
source "$(dirname "$0")/common.sh"
need "$OI/Paper2026/gpt2/text_sets2/gpt2" "$OI/results_blkord_sagawa/blkord_gpt2__*" 
mkdir -p "$WORK/qwen_sagawa"
for c in Opus46 GPT54 GPT56 Gemini31 Fable5; do
    cp "$DATA/runpod_prefix/results_delta/blkord_Qwen_Qwen3-4B-Base__${c}__0-1.json" "$WORK/qwen_sagawa/" 2>/dev/null
done
echo "== Ref. [1]'s convention (leading space)"
"$PY" "$AN/compare_sagawa_pertext.py" "$OI/results_blkord_sagawa" "$OI/Paper2026" --model gpt2 || true
echo "== re-tokenized (2-S), no leading space"
"$PY" "$AN/compare_sagawa_pertext.py" "$OI/results_blkord_retok" "$OI/Paper2026" --model gpt2 || true
echo "== first version (token blocks, no leading space)"
"$PY" "$AN/compare_sagawa_pertext.py" "$OI/results_blkord" "$OI/Paper2026" --model gpt2 || true
echo "== Qwen3-4B-Base, Ref. [1]'s convention (RunPod results)"
"$PY" "$AN/compare_sagawa_pertext.py" "$WORK/qwen_sagawa" "$OI/Paper2026" --model Qwen/Qwen3-4B-Base || true
