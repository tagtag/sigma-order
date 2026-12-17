# correction/ — recomputation after the token-seam error

The first version of this repository (commit b2aad4d; arXiv 2611.23049v1) built
every sentence rearrangement by reordering the token blocks of one tokenization,
without Ref. [1]'s leading space. With tokenizers that fold the preceding space
into a token (GPT-2, Qwen, LLaDA, iLLaDA), each of the 18 orders that do not start
with the first written sentence then contains two token seams that no text has.
This folder holds everything that regenerates the numbers of the corrected
version from stored results, in one command.

The code fixes themselves are in `order-intervention/` (three patches applied
there: re-tokenized rearrangement, the same for sentence reversal, and Ref. [1]'s
leading space behind `SIGMA_PREFIX_SPACE=1`), with `retok_regression.py`.

## Layout

| path | content |
| --- | --- |
| `run_all.sh` | runs every step (or the ones named) and writes `logs/` |
| `steps/NN_name.sh` | one analysis per file; `steps/common.sh` holds paths and interpreters |
| `analysis/` | analysis scripts used by the steps |
| `data/` | results computed outside ICR or outside this repository (see below) |
| `logs/` | one log per step, and `STATUS.txt` (committed with the preprint) |
| `work/` | regenerated intermediate files (not committed) |

## Stored inputs (`data/`)

| folder | origin | archive md5 |
| --- | --- | --- |
| `runpod_prefix/` | RunPod 4 x A100, `rented_run_prefix_all.sh`, `SIGMA_PREFIX_SPACE=1`: Delta for gpt2 ladder and Qwen3-4B on the graph-defined corpora, Qwen3-4B on Ref. [1]'s corpora; LLaDA sigma on all seven corpora | prefix_results.tgz 5b27bd86ecb20419ae77e9dd64d66b96 |
| `runpod_illada/` | RunPod 2 x RTX PRO 4500, same runbook with `SKIP_A=1`, iLLaDA sigma on all seven corpora | prefix_results_illada.tgz deec64c9d2ea1424618256838003f9cf |
| `bert_sigfb/` | ICR, `block_sigma_fb.py`, bert-base sigma on the graph-defined corpora (12 + 4 shards) | bert_sigfb_json.tgz 3f4e907efb996d06ee3e69c089bb30fd |
| `bert_tables/` | long tables of the bert-base sigma and the judged corpus files (graph labels, generators) | sigma_bert.csv 7becec81..., sigma_bert_gpt.csv a8200146... |
| `runpod_ab/` | RunPod 4 x A100, `rented_run_delta_ab.sh` (2026-11-27): settings 2A and 2B for the five autoregressive models on the two new corpora, setting 2B of Qwen3-4B on Ref. [1]'s corpora; the tokenizer check on the new corpora; md5 of the code that ran | ab_results.tgz 15295fda50110c35ecefe4992eecdcdb |
| `inputs/` | the accepted corpora (`corpus_accepted*.jsonl`) and their block_sigma_fb.py form (`fixed_text_graphcorpus*.json`, md5 58de0521..., abce4372..., as read on RunPod) | -- |

Results that stay where they were made are read in place from
`order-intervention/`: `results_blkord` (first version), `results_blkord_sagawa`
(Ref. [1]'s convention), `results_blkord_retok` (2-S, no leading space),
`results_blkord_gpu`, `results_sigfb`, and the clone `Paper2026/` of Ref. [1]'s code.

## Steps

| step | what it shows |
| --- | --- |
| 00_inputs | md5 of every stored input, the ICR folders found, interpreter versions |
| 10_regression | token-seam regression test, five tokenizers, five corpora (needs Hugging Face) |
| 20_sagawa_pertext | written-order Delta against Ref. [1]'s shipped sigma_block / T, 1000 texts |
| 30_delta_ladder | written-order position and causal share on Ref. [1]'s corpora, three ways |
| 31_delta_graph | the same on the graph-defined corpora; Ref. [1]'s between-set comparison |
| 40_sigma_inputs | long tables of LLaDA, iLLaDA and bert-base sigma |
| 41_sigma_raw | sigma in its own units: written text causal vs non-causal; within-text slopes |
| 42_sigma_crosstab | (first, last) sentence of each text's largest sigma, exact tests |
| 43_illada_prereg | the tests fixed before the seam-free iLLaDA run |
| 44_sigma_drivers | what sets LLaDA's sigma across the 24 arrangements |
| 50_delta_mlm | Ref. [1]'s quantity for LLaDA, iLLaDA and bert-base from stored log-probabilities, three ways (superseded by 52 for the paper) |
| 01_code | md5 of order-intervention/ code against the code that ran on RunPod for settings 2A and 2B |
| 11_regression_ours | mismatch with the tokenizer output on the two new corpora (Table 1; needs Hugging Face) |
| 32_delta_settings | settings 1, 2A and 2B on the two new corpora; setting 2B of Qwen3-4B on Ref. [1]'s corpora (Section 3.2) |
| 45_sigma_midrank | midrank of the written arrangement among the 24 values of sigma (Section 3.3, first analysis) |
| 46_sigma_written | value of sigma for the written arrangement only (Section 3.3, second analysis) |
| 51_sigma_cancel | not used in the paper (kept as a record) |
| 52_mlm_delta_l2r | Delta_block of the three MLMs with left-to-right unmasking (Section 3.4) |
| 60_power_sensitivity | smallest r detectable with 80% power by the two-sided Mann-Whitney U test at the 5% level, for each comparison between causal and non-causal texts (Methods, Sample sizes) |
| 70_fig_r | Figure 2 of version 5 (Section 3.4): r with 95% bootstrap confidence intervals for Delta_block of the seven models and sigma of the two MLMs, three corpus groups; writes figures/fig2_r.pdf and figures/r_compare.tsv |

The step 20 log also holds the per-text check of Qwen3-4B (setting 1) against
Ref. [1]'s published Qwen3 values; the differences (median about 1e-3) are
consistent with Ref. [1]'s 16-bit computation on V100 GPUs.

## Running on ICR

Run the steps as a batch job on a compute node, not on the login node:

    cd ~/LLM/sigma-order/correction
    qsub run_all_pbs.sh                       # every step
    qsub -v STEPS="30 31" run_all_pbs.sh      # only steps 30 and 31

`run_all_pbs.sh` loads module pytorch/2.4.1 (python3 with numpy/scipy) and
uses Rscript of the conda environment r_env (with jsonlite). Steps 10 and 11
read the tokenizers from the cache in /aptmp/$USER/hf without network access.
The output of the job itself goes to `run_all_pbs.out`; each step writes
`logs/<step>.log` as before.

A step whose inputs are missing is recorded as SKIPPED, not FAILED.

## Adding an analysis

Put the script in `analysis/`, add `steps/NN_name.sh` that sources
`steps/common.sh`, checks its inputs with `need`, and prints what the paper
quotes. Add a row to the step table above. Nothing else changes.
