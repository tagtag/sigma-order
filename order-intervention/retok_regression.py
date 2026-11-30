#!/usr/bin/env python3
"""
retok_regression.py -- the check that would have caught the token-seam error.

For each tokenizer and each text, builds all 24 arrangements of the four
sentences in both ways the code has used:
  blocks  the token blocks of one tokenization, reordered (first version)
  text    the reordered sentence strings joined by single spaces, tokenized
and counts the arrangements whose two token sequences differ, separately for
the 6 that start with the first written sentence and the 18 that do not, with
the mean number of differing positions. Tokenizers only; no weights, no torch.

Run twice per tokenizer: without and with Ref. [1]'s leading space (" " +
text, GPT-2's add_prefix_space=True). Expected: without it, a tokenizer that
folds the preceding space into a token (GPT-2, Qwen, LLaDA) differs in the 18
orders not starting with sentence A and not in the 6 that do; with it, none
differ; WordPiece (bert-base-uncased) never differs.
Exit status 1 if any tokenizer's "text" arrangements are not what that
tokenizer produces for the joined string (the property the fix relies on).

usage:
  python3 retok_regression.py fixed_text_GPT54.json gpt2 Qwen/Qwen3-4B-Base \
      bert-base-uncased GSAI-ML/LLaDA-8B-Base [--limit 50]
"""
import argparse
import itertools
import json
import re
import statistics as st
import sys

from transformers import AutoTokenizer

SENT_END = (".", "!", "?")


def split_blocks(ids, tok):
    blocks, cur = [], []
    for t in ids:
        cur.append(t)
        if tok.decode([t]).rstrip().endswith(SENT_END):
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    return blocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("texts")
    ap.add_argument("models", nargs="+")
    ap.add_argument("--limit", type=int, default=50)
    a = ap.parse_args()
    d = json.load(open(a.texts))
    texts = (d["causal_texts"][: a.limit] + d["noncausal_texts"][: a.limit])
    bad = False
    for m, prefix in [(m, p) for m in a.models for p in (False, True)]:
        tok = AutoTokenizer.from_pretrained(m, trust_remote_code=True)
        enc = (lambda s: tok((" " + s) if prefix else s, add_special_tokens=False)["input_ids"])
        n_a = d_a = n_o = d_o = tot_a = tot_o = 0
        diffpos_o = []
        used = 0
        for text in texts:
            text = re.sub(r"\s+", " ", text.strip())
            ids = enc(text)
            blocks = split_blocks(ids, tok)
            if len(blocks) != 4:
                continue
            used += 1
            sents = [tok.decode(b).strip() for b in blocks]
            for p in itertools.permutations(range(4)):
                blk = [t for k in p for t in blocks[k]]
                joined = " ".join(sents[k] for k in p)
                txt = enc(joined)
                if txt != enc(joined):          # determinism of the fix
                    bad = True
                differ = blk != txt
                if p[0] == 0:
                    tot_a += 1
                    n_a += differ
                else:
                    tot_o += 1
                    n_o += differ
                    if differ:
                        diffpos_o.append(sum(x != y for x, y in zip(blk, txt))
                                         + abs(len(blk) - len(txt)))
        print(f"{m} {'with' if prefix else 'without'} leading space: {used} texts | "
              f"orders starting with A: {n_a}/{tot_a} differ | "
              f"other orders: {n_o}/{tot_o} differ"
              + (f", mean {st.mean(diffpos_o):.1f} positions apart" if diffpos_o else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
