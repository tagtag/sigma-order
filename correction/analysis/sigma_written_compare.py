#!/usr/bin/env python3
"""
sigma_written_compare.py -- value of sigma for the written arrangement, causal vs
non-causal (no other arrangement used): mean per group, difference of means,
Welch t-test p.  Ref. [1]'s five corpora pooled.  Optional per-generator split
for the Claude-Gemini corpus via corpus_accepted.jsonl (matching on the text).
usage: python3 sigma_written_compare.py LABEL 'glob' [LABEL 'glob' ...]
"""
import glob, json, sys, re
import numpy as np
from scipy.stats import ttest_ind
a = sys.argv[1:]
for label, pat in zip(a[0::2], a[1::2]):
    g = {"causal": [], "noncausal": []}
    for f in sorted(glob.glob(pat)):
        for x in json.load(open(f))["records"]:
            g[x["category"]].append(float(x["sigma_fb_written"]))
    c, n = np.array(g["causal"]), np.array(g["noncausal"])
    t = ttest_ind(c, n, equal_var=False)
    print(f"{label:14s} mean causal {c.mean():+.4f} non-causal {n.mean():+.4f}  diff {c.mean()-n.mean():+.4f}  Welch p {t.pvalue:.1e}  (n {len(c)}/{len(n)})")
