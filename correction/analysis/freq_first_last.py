#!/usr/bin/env python3
"""
freq_first_last.py -- in each text, which sentence (A, B, C, D = 1st..4th as
written) gives the largest sigma when it is placed FIRST (mean over the 6 orders
that start with it), and which when placed LAST (mean over the 6 that end with
it)? Counts over texts, by group (causal / non-causal), with a chi-square test
against the uniform 1/4 each.

usage: python3 freq_first_last.py LABEL 'glob of sigfb_*.json' [LABEL 'glob' ...]
"""
import glob, json, sys
import numpy as np
from scipy.stats import chisquare


def mc_p(counts, sims=200000, seed=0):
    """Exact-in-distribution p of the chi-square statistic under a uniform
    multinomial, by Monte Carlo (sims draws of the same n over the same cells)."""
    c = np.asarray(counts)
    n, k = int(c.sum()), len(c)
    e = n / k
    obs = ((c - e) ** 2 / e).sum()
    sim = np.random.default_rng(seed).multinomial(n, [1 / k] * k, size=sims)
    stat = ((sim - e) ** 2 / e).sum(axis=1)
    return (1 + (stat >= obs - 1e-12).sum()) / (sims + 1)

args = sys.argv[1:]
for label, pat in zip(args[0::2], args[1::2]):
    cnt = {(g, w): np.zeros(4, int) for g in ("causal", "noncausal") for w in ("first", "last")}
    for f in sorted(glob.glob(pat)):
        for x in json.load(open(f))["records"]:
            if len(x["perms"]) != 24:
                continue
            orders = {tuple(int(k) for k in p.split(",")): (v["sigma_fb"] if isinstance(v, dict) else v)
                      for p, v in x["perms"].items()}
            first = [np.mean([s for o, s in orders.items() if o[0] == k]) for k in range(4)]
            last = [np.mean([s for o, s in orders.items() if o[3] == k]) for k in range(4)]
            cnt[(x["category"], "first")][int(np.argmax(first))] += 1
            cnt[(x["category"], "last")][int(np.argmax(last))] += 1
    print(f"== {label}")
    for (g, w), c in cnt.items():
        n = c.sum()
        p = chisquare(c).pvalue if n else float("nan")
        print(f"  {g:9s} largest sigma when {w:5s}: " + "  ".join(f"{s}:{v:4d} ({v/n:.2f})" for s, v in zip("ABCD", c))
              + f"   n={n}  chi2 p={p:.2e}  MC exact p={mc_p(c):.2e}")
