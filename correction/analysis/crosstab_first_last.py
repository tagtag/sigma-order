#!/usr/bin/env python3
"""
crosstab_first_last.py -- in each text, which (first sentence, last sentence)
pair gives the largest sigma? Each of the 12 ordered pairs covers 2 of the 24
orders (the two middle sentences in either order); sigma is averaged over
those 2. Counts over texts as a 4 x 4 table (rows: first, columns: last, A..D =
1st..4th as written; diagonal impossible), by group, with a chi-square test
against 1/12 per cell and its Monte Carlo exact p (200000 multinomial draws).

works on sigfb_*.json (our sigma) and on blkord_*.json with per-order values (Ref. [1]'s sigma)
usage: python3 crosstab_first_last.py LABEL 'glob of sigfb_*.json' [LABEL 'glob' ...]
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

S = "ABCD"
args = sys.argv[1:]
for label, pat in zip(args[0::2], args[1::2]):
    tab = {g: np.zeros((4, 4), int) for g in ("causal", "noncausal")}
    for f in sorted(glob.glob(pat)):
        for x in json.load(open(f))["records"]:
            if len(x["perms"]) != 24:
                continue
            orders = {tuple(int(k) for k in p.split(",")): (v["sigma_fb"] if isinstance(v, dict) else v)
                      for p, v in x["perms"].items()}
            best, arg = -np.inf, None
            for i in range(4):
                for j in range(4):
                    if i == j:
                        continue
                    m = np.mean([s for o, s in orders.items() if o[0] == i and o[3] == j])
                    if m > best:
                        best, arg = m, (i, j)
            tab[x["category"]][arg] += 1
    print(f"== {label}")
    for g, t in tab.items():
        n = t.sum()
        cells = [t[i, j] for i in range(4) for j in range(4) if i != j]
        print(f"  {g}: n={n}, chi2 vs 1/12 p={chisquare(cells).pvalue:.2e}, Monte Carlo exact p={mc_p(cells):.2e} "
              f"(expected {n/12:.1f} per cell)")
        print("    first\\last    " + "".join(f"{c:>7s}" for c in S) + "   row total")
        for i in range(4):
            print(f"    {S[i]:>10s}    " + "".join(f"{'-':>7s}" if i == j else f"{t[i, j]:>7d}" for j in range(4))
                  + f"   {t[i].sum():>5d}")
        print("    col total     " + "".join(f"{t[:, j].sum():>7d}" for j in range(4)))
