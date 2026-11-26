#!/usr/bin/env python3
r"""Physica A: the changes the journal's own requirements force.

  [1] two columns.  The guide allows double-column formatting for LaTeX
      submissions only, and papers have a maximum length of 30 pages.  The
      paper is 40 in the single-column 11pt article class and 30 in two
      columns at 10pt, measured, with nothing cut.

  [2] the abstract.  "A concise and factual abstract that does not exceed
      250 words."  The manuscript's abstract is about 1320.  The
      replacement is the arXiv abstract trimmed to 250, which is the one
      place an editor deciding whether to review reads the whole argument.

  [3] keywords.  "1 to 7 keywords for indexing purposes."

  [4] the AI declaration.  Elsevier requires it as a section of its own,
      immediately before the reference list, with a fixed heading and a
      fixed closing sentence.  It currently sits inside Acknowledgments,
      which keeps its remaining paragraph.

  [5] \ContrastNEval and \ContrastNCorpora.  The long abstract was the only
      place either was quoted, so cutting it orphans them and check_paper
      stops.  They say what the cell count is made of, which the section
      that quotes the cell count should say anyway.

Run from the directory holding main.tex.  Idempotent.

    python3 -I fix_apply_physa.py [--dry-run]
"""

import argparse
import os
import re
import sys

ABSTRACT = r"""\begin{abstract}
For an ensemble of trajectories the fluctuation theorems fix the entropy
production's zero.  The same expression was recently
evaluated~\cite{sagawa2026} on one fixed text, $\Delta = [\log P(x) - \log
P(\tilde{x})]/L$ with $\tilde{x}$ the text reversed, and read as an entropy
production separating causal from arbitrary sentence order.  A single text
is neither a distribution nor a dynamics, and these came from other models.
No theorem fixes that zero for a fixed text: the expression carries over
from an ensemble, its zero does not.

We supply one from an exact antisymmetry.  Scoring a text's $n$ sentences in
all $n!$ orders, reversal is a measure-preserving involution on those
orders, so $\Delta$ is odd under it and the values are centred at zero for
any score.  The authored arrangement's midrank is then unitless, bounded,
and $0.50$ for an order-blind score.  Across \TrendNEval\ autoregressive
evaluators from $\ParamsGPTtwo$ to $\ParamsQwen$ parameters, taking the
prompt-defined labels at face value, $\ShareZMin\%$ to $\ShareZMax\%$ of the median
midrank's distance from that null is attributable to causal order and the
rest to its being the order the passage was produced in.

A masked model supplies a comparison whose zero holds: the any-order
chain rule gives a log-probability, and one text's left-to-right and
right-to-left assembly orders give $\sigma$.  Both run from the empty
sequence to the same text, so neither is the other's time reverse.  $\sigma$
vanishes identically whenever the evaluator's conditionals come from a
joint, so a non-zero reading reports the evaluator, not the text.  Neither
is a fixed-text entropy production, for different reasons.
\end{abstract}

\vspace{0.5em}
\noindent\textbf{Keywords:} stochastic thermodynamics; entropy production;
fluctuation theorems; language models; permutation test; masked language
models
"""

AI_SECTION = r"""\section*{Declaration of generative AI and AI-assisted technologies in the
manuscript preparation process}

During the preparation of this work the author used Claude (Anthropic,
claude-opus-5) to assist in drafting and revising the text, in a
sentence-by-sentence review of the manuscript that produced most of the
corrections it went through, and in writing several of the verification
scripts distributed with it; and ChatGPT (OpenAI, GPT-6) for a critical
reading of a late draft.  Neither was used to produce any measurement or any
figure.  After using these tools the author reviewed and edited the content
as needed and takes full responsibility for the content of the published
article.

"""

OLD_ACK_AI = """The author used two AI assistants in preparing this paper and records
their use here.  Claude (Anthropic, claude-opus-5) assisted in
drafting and revising the text, in a sentence-by-sentence review of the
manuscript that produced most of the corrections it went through, and in
writing several of the verification scripts distributed with it.
ChatGPT (OpenAI, GPT-6) gave a critical reading of a late draft.
Neither was used to produce any measurement or any figure.

Every number"""

NEW_ACK_AI = """Every number"""


def patch(text):
    steps = []

    # ---- [1] two columns ------------------------------------------------
    old = "\\documentclass[11pt]{article}"
    new = "\\documentclass[10pt,twocolumn]{article}"
    if new in text:
        steps.append(("skip", "two columns"))
    elif text.count(old) == 1:
        text = text.replace(old, new, 1)
        steps.append(("apply", "two columns"))
    else:
        return None, [("MISS", "two columns")]

    # ---- [2]+[3] abstract and keywords ----------------------------------
    if "\\textbf{Keywords:}" in text:
        steps.append(("skip", "abstract and keywords"))
    else:
        m = re.search(r"\\begin\{abstract\}.*?\\end\{abstract\}\n",
                      text, re.S)
        if not m:
            return None, steps + [("MISS", "abstract and keywords")]
        text = text[:m.start()] + ABSTRACT + text[m.end():]
        steps.append(("apply", "abstract and keywords"))

    # ---- [4] the AI declaration -----------------------------------------
    if "Declaration of generative AI" in text:
        steps.append(("skip", "AI declaration section"))
    else:
        anchor = "\\begin{thebibliography}"
        if text.count(anchor) != 1:
            return None, steps + [("MISS", "AI declaration section")]
        text = text.replace(anchor, AI_SECTION + anchor, 1)
        steps.append(("apply", "AI declaration section"))

    if OLD_ACK_AI in text:
        text = text.replace(OLD_ACK_AI, NEW_ACK_AI, 1)
        steps.append(("apply", "AI paragraph out of Acknowledgments"))
    elif NEW_ACK_AI in text:
        steps.append(("skip", "AI paragraph out of Acknowledgments"))
    else:
        return None, steps + [("MISS", "AI paragraph out of Acknowledgments")]

    return text, steps


DECOMP_OLD = ("\\ContrastNRejecting\\ of the \\ContrastNCells\\ "
              "(evaluator, corpus) cells at a\n")
DECOMP_NEW = ("\\ContrastNRejecting\\ of the \\ContrastNCells\\ "
              "(evaluator, corpus) cells ---\n"
              "\\ContrastNEval\\ evaluators by \\ContrastNCorpora\\ corpora "
              "--- at a\n")


def patch_decomp(text):
    if DECOMP_NEW in text:
        return text, ("skip", "the cell count's two factors")
    if text.count(DECOMP_OLD) != 1:
        return None, ("MISS", "the cell count's two factors")
    return text.replace(DECOMP_OLD, DECOMP_NEW, 1), \
        ("apply", "the cell count's two factors")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    path = os.path.join(args.root, "main.tex")
    print("Physica A: two columns, a 250-word abstract, keywords, the AI")
    print("declaration as a section of its own")
    print("-" * 66)
    if not os.path.isfile(path):
        print(f"FAIL  {path} not found.  Run this from the paper directory.")
        return 1
    dpath = os.path.join(args.root, "sec_decomp.tex")
    if not os.path.isfile(dpath):
        print(f"FAIL  {dpath} not found.")
        return 1
    text = open(path, encoding="utf-8").read()
    dtext = open(dpath, encoding="utf-8").read()
    out, steps = patch(text)
    dout, dstep = patch_decomp(dtext)
    steps = steps + [dstep]
    for verb, label in steps:
        print(f"  {verb:<5} {label}")
    if out is None or dout is None:
        print("-" * 66)
        print("FAIL  nothing written.")
        return 1
    if not args.dry_run:
        open(path, "w", encoding="utf-8").write(out)
        open(dpath, "w", encoding="utf-8").write(dout)
    print("-" * 66)
    n = sum(1 for v, _ in steps if v == "apply")
    print(f"{'DRY RUN  ' if args.dry_run else ''}{n} applied, "
          f"{len(steps) - n} already in place.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
