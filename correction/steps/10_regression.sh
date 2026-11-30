#!/bin/bash
# Token-seam regression test: for every tokenizer and corpus, how many of the 24
# arrangements differ between token-block concatenation and re-tokenization,
# without and with Ref. [1]'s leading space. Tokenizers only (downloads them;
# run where Hugging Face is reachable, e.g. the ICR login node).
source "$(dirname "$0")/common.sh"
need "$OI/retok_regression.py" "$OI/fixed_text_GPT54.json"
export HF_HOME="${HF_HOME:-/aptmp/$USER/hf}"
for c in Opus46 GPT54 GPT56 Gemini31 Fable5; do
    echo "== $c"
    "$PY" "$OI/retok_regression.py" "$OI/fixed_text_$c.json" gpt2 Qwen/Qwen3-4B-Base \
        GSAI-ML/LLaDA-8B-Base GSAI-ML/iLLaDA-8B-Base bert-base-uncased --limit 100 2>/dev/null
done
