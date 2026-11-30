#!/usr/bin/env python3
"""
delta_from_sigfb.py -- the ORDER comparison (Ref. [1]'s quantity) for a masked
model, from the sigma runs already made. Every arrangement pi of a text was
scored by assembling it left-to-right and right-to-left (ll_l2r, ll_r2l in
block_sigma_fb.py's records). Treating either assembly's log-probability, or
their mean, as log P(x_pi):
    Delta(pi) = [log P(x_pi) - log P(x_reverse(pi))] / T
which for the written order is Ref. [1]'s sigma_block / T with this model.
Per text: Delta of the written order (raw), and its midrank among the 24
(0.5 = an arbitrary order). Per corpus and group: medians, causal vs non-causal
rank-biserial r and Mann-Whitney p, and Welch t on the raw values.

usage: python3 delta_from_sigfb.py LABEL 'glob of sigfb_*.json' [LABEL 'glob' ...]
"""
import glob, json, sys, statistics as st
import numpy as np
from scipy.stats import mannwhitneyu, ttest_ind

TIE = 1e-12


def midrank(vals, x):
    v = np.asarray(vals)
    return (float((v < x - TIE).sum()) + 0.5 * float((np.abs(v - x) <= TIE).sum())) / len(v)


a = sys.argv[1:]
for label, pat in zip(a[0::2], a[1::2]):
    res = {}
    for f in sorted(glob.glob(pat)):
        for x in json.load(open(f))["records"]:
            if len(x["perms"]) != 24:
                continue
            P = {tuple(int(k) for k in p.split(",")): v for p, v in x["perms"].items()}
            T = float(x["T"])
            for way in ("l2r", "r2l", "mean"):
                lp = {p: (v["ll_l2r"] if way == "l2r" else v["ll_r2l"] if way == "r2l"
                          else 0.5 * (v["ll_l2r"] + v["ll_r2l"])) for p, v in P.items()}
                d = {p: (lp[p] - lp[tuple(reversed(p))]) / T for p in lp}
                vals = list(d.values())
                w = d[(0, 1, 2, 3)]
                res.setdefault((way, x["category"]), []).append((w, midrank(vals, w)))
    print(f"== {label}")
    for way in ("l2r", "r2l", "mean"):
        c = res[(way, "causal")]; n = res[(way, "noncausal")]
        mc = [m for _, m in c]; mn = [m for _, m in n]
        wc = [w for w, _ in c]; wn = [w for w, _ in n]
        u = mannwhitneyu(mc, mn, alternative="two-sided")
        r = 2 * u.statistic / (len(mc) * len(mn)) - 1
        t = ttest_ind(wc, wn, equal_var=False)
        print(f"  log P from {way:4s}: written-order midrank causal {st.median(mc):.3f} non-causal {st.median(mn):.3f}"
              f"  r {r:+.3f} p {u.pvalue:.1e} | raw Delta(written) median causal {st.median(wc):+.4f}"
              f" non-causal {st.median(wn):+.4f}, Welch p {t.pvalue:.1e}  (n {len(c)}/{len(n)})")
