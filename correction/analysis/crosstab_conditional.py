#!/usr/bin/env python3
"""
crosstab_conditional.py -- which sentence, placed LAST, gives the largest sigma,
GIVEN the sentence placed first? For each text and each first sentence f, the
last sentence t (3 choices) with the largest mean sigma over the 2 orders
f . . t; counts accumulated into a 4 x 4 table (row = first, column = last).
Every comparison is between orders that share their first sentence, so it is
free of anything that depends only on which sentence opens the text -- in
particular the token seam of runs made without the leading space, which is
present exactly when sentence A is not first.
Per row: Monte Carlo exact test of the 3 counts against 1/3 each.

usage: python3 crosstab_conditional.py LABEL 'glob of sigfb_*.json' [LABEL 'glob' ...]
"""
import glob, json, sys
import numpy as np

S = "ABCD"


def mc_p(counts, sims=200000, seed=0):
    c = np.asarray(counts); n, k = int(c.sum()), len(c); e = n / k
    obs = ((c - e) ** 2 / e).sum()
    sim = np.random.default_rng(seed).multinomial(n, [1 / k] * k, size=sims)
    return (1 + (((sim - e) ** 2 / e).sum(axis=1) >= obs - 1e-12).sum()) / (sims + 1)


a = sys.argv[1:]
for label, pat in zip(a[0::2], a[1::2]):
    tab = {g: np.zeros((4, 4), int) for g in ("causal", "noncausal")}
    for f in sorted(glob.glob(pat)):
        for x in json.load(open(f))["records"]:
            if len(x["perms"]) != 24:
                continue
            o = {tuple(int(k) for k in p.split(",")): (v["sigma_fb"] if isinstance(v, dict) else v)
                 for p, v in x["perms"].items()}
            for fi in range(4):
                m = {t: np.mean([s for p, s in o.items() if p[0] == fi and p[3] == t]) for t in range(4) if t != fi}
                tab[x["category"]][fi, max(m, key=m.get)] += 1
    for g, t in tab.items():
        print(f"== {label} {g}: n texts = {t.sum() // 4}")
        print("    first\\last    " + "".join(f"{c:>7s}" for c in S) + "    row exact p (vs 1/3)")
        for i in range(4):
            row = [t[i, j] for j in range(4) if j != i]
            print(f"    {S[i]:>10s}    " + "".join(f"{'-':>7s}" if i == j else f"{t[i, j]:>7d}" for j in range(4))
                  + f"    {mc_p(row):.2e}")
        print("    col total     " + "".join(f"{t[:, j].sum():>7d}" for j in range(4)))
