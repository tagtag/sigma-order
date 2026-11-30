#!/bin/bash
# Mismatch with the tokenizer output on the Claude-Gemini corpus and the ChatGPT
# corpus (Table 1 of the paper): all texts, without and with a leading space.
# Tokenizers only (run where Hugging Face is reachable, e.g. the ICR login node).
# The RunPod log of the same check is data/runpod_ab/logs/regression_ours.log.
source "$(dirname "$0")/common.sh"
need "$OI/retok_regression.py" "$DATA/inputs/fixed_text_graphcorpus.json" "$DATA/inputs/fixed_text_graphcorpus_gpt.json"
export HF_HOME="${HF_HOME:-/aptmp/$USER/hf}"
echo "== md5 of the inputs (paper: 58de0521..., abce4372...)"
md5sum "$DATA/inputs/fixed_text_graphcorpus.json" "$DATA/inputs/fixed_text_graphcorpus_gpt.json"
for c in graphcorpus graphcorpus_gpt; do
    echo "== $c"
    "$PY" "$OI/retok_regression.py" "$DATA/inputs/fixed_text_${c}.json" gpt2 Qwen/Qwen3-4B-Base \
        GSAI-ML/LLaDA-8B-Base GSAI-ML/iLLaDA-8B-Base bert-base-uncased --limit 100000 2>/dev/null
done
