#!/usr/bin/env python3
"""
sigma_cancel_check.py -- for the written arrangement w and its reversed
arrangement w~ (D C B A), compare causal and non-causal texts on
  Delta_block(w) = [lP_l2r(x_w) - lP_l2r(x_w~)]/L
  D_r2l(w)       = [lP_r2l(x_w) - lP_r2l(x_w~)]/L
  Delta - D      = sigma(x_w) - sigma(x_w~)
  sigma(x_w)                (the value used for the written text)
  sigma(x_w) + sigma(x_w~)  (the part that Eq. (7) does not constrain)
Median per group, difference of medians, rank-biserial r, Mann-Whitney p.
usage: python3 sigma_cancel_check.py LABEL 'glob' [LABEL 'glob' ...]
"""
import glob, json, sys, statistics as st
from scipy.stats import mannwhitneyu

a = sys.argv[1:]
for label, pat in zip(a[0::2], a[1::2]):
    g = {"causal": {}, "noncausal": {}}
    for f in sorted(glob.glob(pat)):
        for x in json.load(open(f))["records"]:
            P = {tuple(int(k) for k in p.split(",")): v for p, v in x["perms"].items()}
            if len(P) != 24:
                continue
            L = float(x["T"]); w = (0, 1, 2, 3); wr = (3, 2, 1, 0)
            d = (P[w]["ll_l2r"] - P[wr]["ll_l2r"]) / L
            dr = (P[w]["ll_r2l"] - P[wr]["ll_r2l"]) / L
            sw = (P[w]["ll_l2r"] - P[w]["ll_r2l"]) / L
            swr = (P[wr]["ll_l2r"] - P[wr]["ll_r2l"]) / L
            for k, v in (("Delta_block(w)", d), ("D_r2l(w)", dr), ("Delta-D = sigma(w)-sigma(w~)", d - dr),
                         ("sigma(w)", sw), ("sigma(w)+sigma(w~)", sw + swr)):
                g[x["category"]].setdefault(k, []).append(v)
    print(f"== {label}  (n {len(g['causal']['sigma(w)'])}/{len(g['noncausal']['sigma(w)'])})")
    for k in g["causal"]:
        c, n = g["causal"][k], g["noncausal"][k]
        u = mannwhitneyu(c, n, alternative="two-sided")
        r = 2 * u.statistic / (len(c) * len(n)) - 1
        print(f"  {k:30s} median causal {st.median(c):+.4f} non-causal {st.median(n):+.4f}  diff {st.median(c)-st.median(n):+.4f}  r {r:+.3f}  p {u.pvalue:.1e}")
