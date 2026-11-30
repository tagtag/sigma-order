#!/usr/bin/env python3
"""
sigma_midrank.py -- midrank of sigma for the written arrangement among the 24
values of sigma of each written text (same midrank as for Delta_block), causal
vs non-causal: median midrank per group, rank-biserial r, Mann-Whitney p, and
the authored component, causal component and causal share computed as for
Delta_block (per corpus, medians over corpora for Ref. [1]'s five corpora).
usage: python3 sigma_midrank.py LABEL 'glob' [LABEL 'glob' ...]
"""
import glob, json, re, sys, statistics as st
import numpy as np
from scipy.stats import mannwhitneyu

TIE = 1e-12
def midrank(vals, x):
    v = np.asarray(vals)
    return (float((v < x - TIE).sum()) + 0.5 * float((np.abs(v - x) <= TIE).sum())) / len(v)

a = sys.argv[1:]
for label, pat in zip(a[0::2], a[1::2]):
    per = {}
    for f in sorted(glob.glob(pat)):
        corpus = re.sub(r"__\d+-\d+\.json$", "", f.split("__", 1)[1])
        for x in json.load(open(f))["records"]:
            if len(x["perms"]) != 24:
                continue
            s = {p: v["sigma_fb"] for p, v in x["perms"].items()}
            m = midrank(list(s.values()), s["0,1,2,3"])
            per.setdefault(corpus, {}).setdefault(x["category"], []).append(m)
    c = [m for d in per.values() for m in d["causal"]]; n = [m for d in per.values() for m in d["noncausal"]]
    u = mannwhitneyu(c, n, alternative="two-sided"); r = 2 * u.statistic / (len(c) * len(n)) - 1
    auth = st.median([st.median(d["noncausal"]) - 0.5 for d in per.values()])
    caus = st.median([st.median(d["causal"]) - st.median(d["noncausal"]) for d in per.values()])
    share = caus / (auth + caus) if (auth + caus) != 0 else float("nan")
    print(f"{label:14s} midrank causal {st.median(c):.3f} non-causal {st.median(n):.3f}  r {r:+.3f} p {u.pvalue:.1e}  "
          f"authored {auth:+.3f} causal {caus:+.3f} share {share*100:.0f}%  (n {len(c)}/{len(n)}, corpora {len(per)})")
