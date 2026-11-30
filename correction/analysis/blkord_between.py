#!/usr/bin/env python3
"""
blkord_between.py -- Ref. [1]'s own between-set comparison on Delta files:
the raw sigma_block / T of the written order ("sigma_written" in the records of
block_order_pll.py), causal vs non-causal, as stored in each file's "between"
block (median per group, rank-biserial r, Mann-Whitney p).

usage: python3 blkord_between.py 'glob of blkord_*.json' [...]
"""
import glob
import json
import sys

for pat in sys.argv[1:]:
    for f in sorted(glob.glob(pat)):
        r = json.load(open(f))
        b = r["between"]["sigma_written"]
        corpus = r["corpus"].replace("fixed_text_", "").replace(".json", "")
        print(f"{r['model']:24s} {corpus:18s} median causal {b['median_causal']:+.4f}  "
              f"non-causal {b['median_noncausal']:+.4f}  r {b['r']:+.3f}  p {b['p']:.2e}  "
              f"(rearrange={r.get('rearrange', 'blocks')}, prefix_space={r.get('prefix_space', False)})")
