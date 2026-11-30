#!/bin/bash
# Our sigma in its own units. Written text only (no rearrangement): causal vs
# non-causal (Welch). Within text: slope of sigma on causal-order violations with
# the first sentence fixed. LLaDA, iLLaDA, bert-base.
source "$(dirname "$0")/common.sh"
need "$WORK/inputs_llada_graph" "$DATA/bert_tables/sigma_bert.csv"
B="$DATA/bert_tables"
for s in llada_graph llada_gpt llada_sagawa illada_graph illada_gpt illada_sagawa bert_sagawa; do
    echo "################ $s"
    "$RSCRIPT" "$AN/raw_sigma_bygroup.R" "$WORK/inputs_$s/sigma.csv" "$WORK/inputs_$s/corpus.jsonl" "$WORK/raw_bygroup_$s"
    "$RSCRIPT" "$AN/raw_sigma_within.R"  "$WORK/inputs_$s/sigma.csv" "$WORK/inputs_$s/corpus.jsonl" "$WORK/raw_within_$s"
done
for s in graph gpt; do
    suf=""; [ $s = gpt ] && suf="_gpt"
    echo "################ bert_$s"
    "$RSCRIPT" "$AN/raw_sigma_bygroup.R" "$B/sigma_bert$suf.csv" "$B/corpus_accepted$suf.jsonl" "$WORK/raw_bygroup_bert_$s" generator
    "$RSCRIPT" "$AN/raw_sigma_within.R"  "$B/sigma_bert$suf.csv" "$B/corpus_accepted$suf.jsonl" "$WORK/raw_within_bert_$s"
done
