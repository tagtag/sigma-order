#!/usr/bin/env python3
"""
mlm_delta_l2r.py -- Delta_block of an MLM with left-to-right unmasking,
Delta_block(pi) = [lP_l2r(x_pi) - lP_l2r(x_pibar)]/L, from the per-arrangement
log-probabilities stored by block_sigma_fb.py.  Per group: median midrank of the
written arrangement for causal and non-causal texts, rank-biserial r and
Mann-Whitney p, authored / causal component and causal share (per corpus, medians
over corpora), and the median value of Delta_block for the written arrangement.
usage: python3 mlm_delta_l2r.py LABEL 'glob' [LABEL 'glob' ...]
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
    per = {}; raw = {"causal": [], "noncausal": []}
    for f in sorted(glob.glob(pat)):
        corpus = re.sub(r"__\d+-\d+\.json$", "", f.split("__", 1)[1])
        for x in json.load(open(f))["records"]:
            P = {tuple(int(k) for k in p.split(",")): v["ll_l2r"] for p, v in x["perms"].items()}
            if len(P) != 24:
                continue
            L = float(x["T"])
            d = {p: (P[p] - P[tuple(reversed(p))]) / L for p in P}
            w = d[(0, 1, 2, 3)]
            per.setdefault(corpus, {}).setdefault(x["category"], []).append(midrank(list(d.values()), w))
            raw[x["category"]].append(w)
    c = [m for d_ in per.values() for m in d_["causal"]]; n = [m for d_ in per.values() for m in d_["noncausal"]]
    u = mannwhitneyu(c, n, alternative="two-sided"); r = 2 * u.statistic / (len(c) * len(n)) - 1
    auth = st.median([st.median(d_["noncausal"]) - 0.5 for d_ in per.values()])
    caus = st.median([st.median(d_["causal"]) - st.median(d_["noncausal"]) for d_ in per.values()])
    share = caus / (auth + caus)
    print(f"{label:14s} midrank causal {st.median(c):.3f} non-causal {st.median(n):.3f}  r {r:+.3f} p {u.pvalue:.1e}  "
          f"authored {auth:+.3f} causal {caus:+.3f} share {share*100:.0f}%  written median causal {st.median(raw['causal']):+.4f} "
          f"non-causal {st.median(raw['noncausal']):+.4f}  (n {len(c)}/{len(n)}, corpora {len(per)})")
