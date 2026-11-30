#!/usr/bin/env python3
"""
retok_check.py -- does the way sentences are rearranged create the written-order
effect?

The paper's scripts (block_order_pll.py, block_sigma_fb.py) tokenize a text
once, cut the token sequence into sentence blocks and reorder the BLOCKS. With
a tokenizer that folds the preceding space into a token (GPT-2, Qwen, LLaDA,
iLLaDA), the first written sentence starts with a space-less token ("Light")
and every other sentence with a spaced one (" The"). Any order that does not
start with the first written sentence then begins with a spaced token and
contains a space-less token right after a full stop ("...dry.Lightning"):
two seams no ordinary text has, present in 18 of the 24 orders and absent from
the 6 that start with sentence A. bert-base-uncased (WordPiece) has no such
seam.

This script scores every arrangement of each text twice with the same model:
  blocks   the paper's way: reorder the token blocks of one tokenization
  retok    join the reordered sentence STRINGS with single spaces and
           tokenize that text afresh
and for each way reports where the written arrangement ranks (midrank of
Delta(pi) = [S(pi) - S(reverse(pi))] / L among the 24, as in block_order_pll.py)
and the mean midrank of the 6 orders that start with sentence A against the
other 18.

usage (run from sigma-order/order-intervention, so its modules import):
  python3 retok_check.py --model gpt2 --kind causal --texts fixed_text_GPT54.json --out retok_gpt2_GPT54.json
  options: --limit N (texts per category), --device cpu, --threads 8
"""
import argparse
import itertools
import json
import os
import statistics as st
import sys
import time

import numpy as np

sys.path.insert(0, os.getcwd())
from aoar_core import split_into_blocks  # noqa: E402
from order_intervention import load_texts  # noqa: E402
from pll_sigma import CausalScorer, MaskedScorer  # noqa: E402

TIE = 1e-12


def midrank(vals, x):
    vals = np.asarray(vals)
    return (float((vals < x - TIE).sum()) + 0.5 * float((np.abs(vals - x) <= TIE).sum())) / len(vals)


def deltas(score, perms, L):
    return {p: (score[p] - score[tuple(reversed(p))]) / L for p in perms}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--kind", choices=("masked", "causal"), required=True)
    ap.add_argument("--texts", required=True)
    ap.add_argument("--dtype", default="float32")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--max-batch", type=int, default=64)
    ap.add_argument("--mask-token-id", type=int, default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import torch
    if a.threads:
        torch.set_num_threads(a.threads)
    Scorer = MaskedScorer if a.kind == "masked" else CausalScorer
    sc = Scorer(a.model, a.dtype, a.device, a.max_batch, mask_token_id=a.mask_token_id)
    tok = sc.tok
    t0 = time.time()
    records = []
    for cat, texts in load_texts(a.texts).items():
        if a.limit:
            texts = texts[: a.limit]
        for i, text in enumerate(texts):
            ids = sc.encode(text)
            blocks = split_into_blocks(ids, sc.decode_one)
            if len(blocks) != 4:
                continue
            sents = [tok.decode(b).strip() for b in blocks]
            perms = list(itertools.permutations(range(4)))
            L = float(len(ids))
            s_blk, s_ret, seam = {}, {}, {}
            for p in perms:
                s_blk[p] = sc.score([t for b in p for t in blocks[b]])
                rid = sc.encode(" ".join(sents[k] for k in p))
                s_ret[p] = sc.score(rid)
            rec = {"category": cat, "index": i, "T": len(ids),
                   "first_tokens": [sc.decode_one(b[0]) for b in blocks]}
            ident = (0, 1, 2, 3)
            for name, s in (("blocks", s_blk), ("retok", s_ret)):
                d = deltas(s, perms, L)
                vals = [d[p] for p in perms]
                mr = {p: midrank(vals, d[p]) for p in perms}
                rec[f"{name}_written_midrank"] = mr[ident]
                rec[f"{name}_Afirst_mean"] = st.mean(mr[p] for p in perms if p[0] == 0)
                rec[f"{name}_other_mean"] = st.mean(mr[p] for p in perms if p[0] != 0)
            records.append(rec)
    json.dump({"meta": {"model": a.model, "kind": a.kind, "texts": a.texts,
                        "seconds": time.time() - t0}, "records": records},
              open(a.out, "w"), indent=1)
    print(f"# {a.model} on {os.path.basename(a.texts)}: {len(records)} texts, "
          f"{time.time() - t0:.0f}s; first tokens of text 0: {records[0]['first_tokens']}")
    for cat in ("causal", "noncausal"):
        rs = [r for r in records if r["category"] == cat]
        for name in ("blocks", "retok"):
            print(f"  {cat:9s} {name:6s} written-order midrank median "
                  f"{st.median(r[f'{name}_written_midrank'] for r in rs):.3f} | "
                  f"A-first orders {st.mean(r[f'{name}_Afirst_mean'] for r in rs):.3f} "
                  f"vs others {st.mean(r[f'{name}_other_mean'] for r in rs):.3f}")


if __name__ == "__main__":
    main()
