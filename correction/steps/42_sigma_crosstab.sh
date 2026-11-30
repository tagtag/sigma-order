#!/bin/bash
# Which (first, last) sentence pair gives each text's largest sigma: 12-cell
# tables with exact tests, and the conditional (last given first) version.
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_prefix/results_sigma" "$DATA/runpod_illada/results_sigma" "$WORK/inputs_bert_sagawa"
P="$DATA/runpod_prefix/results_sigma"; I="$DATA/runpod_illada/results_sigma"; B="$DATA/bert_tables"
for m in LLaDA iLLaDA; do
    R=$P; [ $m = iLLaDA ] && R=$I
    echo "################ $m"
    "$PY" "$AN/crosstab_first_last.py" graph "$R/sigfb_$m-8B-Base__graphcorpus__*.json" \
        gpt "$R/sigfb_$m-8B-Base__graphcorpus_gpt__*.json" sagawa "$R/sigfb_$m-8B-Base__[FGO]*.json"
    "$PY" "$AN/crosstab_conditional.py" graph "$R/sigfb_$m-8B-Base__graphcorpus__*.json" \
        gpt "$R/sigfb_$m-8B-Base__graphcorpus_gpt__*.json" sagawa "$R/sigfb_$m-8B-Base__[FGO]*.json"
done
echo "################ bert-base"
"$PY" "$AN/crosstab_from_csv.py" graph "$B/sigma_bert.csv" "$B/corpus_accepted.jsonl" \
    gpt "$B/sigma_bert_gpt.csv" "$B/corpus_accepted_gpt.jsonl" \
    sagawa "$WORK/inputs_bert_sagawa/sigma.csv" "$WORK/inputs_bert_sagawa/corpus.jsonl"
