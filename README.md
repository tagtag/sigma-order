# Two reversals in the block-level entropy production of language models

Code, corpora and computed values for the paper *Two reversals in the
block-level entropy production of language models: sentence order and
generation order*
([arXiv:2611.23049](https://arxiv.org/abs/2611.23049), version 5).

## What the paper does

Ref. [1] (T. Sagawa, PRX Intelligence 1, 023013, 2026) defines an entropy
production for autoregressive language models. The block-level entropy
production compares a written text with the same sentences in the reversed
order, and Ref. [1] finds larger values for causal texts than for non-causal
texts.

The comparison mixes two reversals: the reversal of the order of the sentences
in the token sequence and the reversal of the order of generation. In the
stochastic thermodynamics of Ref. [1], time corresponds to the order of
generation. The paper separates the two reversals with masked language models.

- It computes the block-level quantity, divided by the number of tokens, for
  all 24 arrangements of the four sentences of each written text, and
  reproduces the 1000 published values of Ref. [1].
- Five autoregressive models separate causal texts from non-causal texts
  clearly, also on two new corpora whose causal texts are defined by causal
  graphs fixed before generation and checked by two judge models.
- For two masked diffusion language models (LLaDA-8B-Base and iLLaDA-8B-Base),
  the block-level quantity with left-to-right unmasking separates causal texts
  clearly. The second quantity, `sigma`, compares left-to-right and
  right-to-left unmasking of the same token sequence, so that it reverses only
  the order of generation; `sigma` hardly separates causal texts (Figure 2 of
  the paper, step `70_fig_r`).
- The separation therefore comes from the reversal of the order of the
  sentences, and is not evidence of an irreversibility of the generation
  process.
- The separation depends on a choice outside the definition of the quantity:
  the leading space that Ref. [1] adds before tokenization. Without the
  leading space, the causal share drops to 0% to 21%.

## Versions of the paper

- Version 1 (17 November 2026) computed the block-level quantity without the
  leading space (setting 2A of the paper). Setting 2A satisfies the definition
  of Ref. [1], but the conclusion of version 1 on the causal share is reversed
  with the leading space of Ref. [1] (setting 1).
- Version 2 (26 November 2026) withdrew version 1.
- Version 3 (2 December 2026) is posted on arXiv under the earlier title
  *Separating causal texts from non-causal texts is not evidence of entropy
  production in language models*.
- Version 4 carries the title *The block-level entropy production of language
  models: tokenization dependence and a comparison with masked diffusion
  models*. Version 4 adds a paragraph on the sample
  sizes, with a sensitivity power analysis (step `60_power_sensitivity` of
  `correction/`), and the DOIs of the references. The other numbers of
  version 4 are the numbers of version 3. The source of version 4
  is in `paper_v4/`, with a PDF that has line numbers; the version on arXiv has
  no line numbers, because arXiv does not allow line numbers.
- Version 5 carries the title above. The paper is rewritten around the two
  reversals. Figure 2 adds 95% bootstrap confidence intervals and the
  rank-biserial correlation of the five autoregressive models on the five
  corpora of Ref. [1] pooled (step `70_fig_r` of `correction/`). The other
  numbers of version 5 are the numbers of version 4. The source of version 5
  is in `paper_v5/`, with a PDF that has line numbers; the version on arXiv
  has no line numbers.

The README of version 1 is kept as `README_v1.md`, and the material of version
1 is kept in `paper/` and `bert-affinity/` as a record. The numbers of versions
3, 4 and 5 come only from `correction/`.

## Reproducing every number

`correction/` holds the verification set: one script per step in
`correction/steps/`, the analysis scripts in `correction/analysis/`, the stored
results of the GPU runs in `correction/data/`, and the log of every step in
`correction/logs/`.

```
cd correction
bash run_all.sh            # all steps; KEEP_GOING=1 to continue after a failure
cat logs/STATUS.txt
```

`correction/README.md` lists the steps and the section of the paper that each
step supports, and `correction/CLAIMS.md` maps each claim of the paper to the
step and the log that support it. Steps 20 and 30 also read the repository of
Ref. [1] (https://github.com/taksagawa/Paper2026, commit a917166), cloned into
`order-intervention/Paper2026`.

The GPU computations (RunPod, A100) are stored in `correction/data/`, with the
md5 of the code that ran them; step 01 compares that code with
`order-intervention/`.

## Layout

```
correction/
  README.md              steps, data and the sections they support
  CLAIMS.md              claims of the paper, their evidence and the terms
  run_all.sh             runs every step and writes logs/STATUS.txt
  check_english.py       checks the English of the paper sources
  check_terms.py         checks the term table in CLAIMS.md
  check_numbers.py       checks the numbers of the paper sources against the logs
paper_v2/
  elsarticle-template-num-names.tex   source of the paper (version 3)
  refs.bib                            bibliography
paper_v4/
  elsarticle-template-num-names.tex   source of the paper (version 4)
  refs.bib                            bibliography
  LLM_paper_v4_line_numbers.pdf       version 4 with line numbers
paper_v5/
  main.tex                            source of the paper (version 5)
  sec1_intro.tex                      Section 1
  sec2_methods.tex                    Section 2
  sec3_results.tex                    Section 3
  sec4_discussion.tex                 Section 4
  sec5_6.tex                          Sections 5 and 6
  appendix.tex                        Appendices A to F
  fig1_reversals.tex                  Figure 1 (TikZ)
  fig2_r.pdf                          Figure 2, made by step 70_fig_r of correction/
  refs.bib                            bibliography
  LLM_paper_v5_line_numbers.pdf       version 5 with line numbers
order-intervention/
  block_order_pll.py     block-level quantity over all arrangements
  block_sigma_fb.py      sigma of a masked language model
  merge_blkord.py        midrank, causal share and comparisons
  retok_regression.py    mismatch with the tokenizer output
```

## Licence

MIT (see `LICENSE`).
