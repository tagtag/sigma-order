# The block-level entropy production of language models

Code, corpora and computed values for the paper *The block-level entropy
production of language models: tokenization dependence and a comparison with
masked diffusion models*
([arXiv:2611.23049](https://arxiv.org/abs/2611.23049), version 4).

## What the paper does

Ref. [1] (T. Sagawa, PRX Intelligence 1, 023013, 2026) defines an entropy
production for autoregressive language models. The block-level entropy
production compares a written text with the same sentences in the reversed
order, and Ref. [1] finds larger values for causal texts than for non-causal
texts.

The paper tests the reading of the quantity as an entropy production.

- It computes the quantity, divided by the number of tokens, for all 24
  arrangements of the four sentences of each written text, and reproduces the
  1000 published values of Ref. [1].
- Five autoregressive models separate causal texts from non-causal texts
  clearly, also on two new corpora whose causal texts are defined by causal
  graphs fixed before generation and checked by two judge models.
- The separation depends on a choice outside the definition of the quantity:
  the leading space that Ref. [1] adds before tokenization. Without the
  leading space, the causal share drops to 0% to 21%.
- Two masked diffusion language models (LLaDA-8B-Base and iLLaDA-8B-Base) give
  a second quantity, `sigma`, which compares left-to-right and right-to-left
  unmasking of the same token sequence and has a zero on each token sequence.
  `sigma` separates causal texts only weakly, whereas the block-level quantity
  of the same models separates causal texts clearly.

## Versions of the paper

- Version 1 (17 November 2026) computed the block-level quantity without the
  leading space (setting 2A of the paper). Setting 2A satisfies the definition
  of Ref. [1], but the conclusion of version 1 on the causal share is reversed
  with the leading space of Ref. [1] (setting 1).
- Version 2 (26 November 2026) withdrew version 1.
- Version 3 (2 December 2026) is posted on arXiv under the earlier title
  *Separating causal texts from non-causal texts is not evidence of entropy
  production in language models*.
- Version 4 carries the title above. Version 4 adds a paragraph on the sample
  sizes, with a sensitivity power analysis (step `60_power_sensitivity` of
  `correction/`), and the DOIs of the references. The other numbers of
  version 4 are the numbers of version 3. The source of version 4
  is in `paper_v4/`, with a PDF that has line numbers; the version on arXiv has
  no line numbers, because arXiv does not allow line numbers.

The README of version 1 is kept as `README_v1.md`, and the material of version
1 is kept in `paper/` and `bert-affinity/` as a record. The numbers of versions
3 and 4 come only from `correction/`.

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
paper_v2/
  elsarticle-template-num-names.tex   source of the paper (version 3)
  refs.bib                            bibliography
paper_v4/
  elsarticle-template-num-names.tex   source of the paper (version 4)
  refs.bib                            bibliography
  LLM_paper_v4_line_numbers.pdf       version 4 with line numbers
order-intervention/
  block_order_pll.py     block-level quantity over all arrangements
  block_sigma_fb.py      sigma of a masked language model
  merge_blkord.py        midrank, causal share and comparisons
  retok_regression.py    mismatch with the tokenizer output
```

## Licence

MIT (see `LICENSE`).
