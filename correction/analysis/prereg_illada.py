#!/usr/bin/env python3
"""
prereg_illada.py -- the tests fixed in README.md ("iLLaDA under Ref. [1]'s
convention -- hypothesis fixed before the run", 2026-11-26), applied to the
seam-free iLLaDA sigma runs.

Unit of the primary test: a (text, first sentence f) case with f in {A, B, C}.
Within the 6 orders opening with f, the three possible last sentences each cover
2 orders; the case scores 1 if ending with D gives the largest mean sigma of the
three, else 0. Chance = 1/3.
 H1  causal texts: share < 1/3, one-sided exact binomial, per corpus and pooled.
 H2  non-causal texts: share vs 1/3, two-sided exact binomial; and causal share <
     non-causal share, one-sided Fisher exact test on the 2 x 2 counts.
 Supplement (text level): per text, the number of the 3 rows ending best with D
     (0..3); mean compared with 1 by a one-sample t-test (two-sided; one-sided
     "below 1" also printed), per group.

usage: python3 prereg_illada.py LABEL 'glob of sigfb_*.json' [LABEL 'glob' ...]
"""
import glob, json, sys
import numpy as np
from scipy.stats import binomtest, fisher_exact, ttest_1samp

a = sys.argv[1:]
pool = {"causal": [0, 0], "noncausal": [0, 0]}
pool_txt = {"causal": [], "noncausal": []}


def report(label, cnt, txt):
    print(f"== {label}")
    for g in ("causal", "noncausal"):
        k, n = cnt[g]
        if g == "causal":
            p = binomtest(k, n, 1 / 3, alternative="less").pvalue
            tag = "H1 one-sided (less)"
        else:
            p = binomtest(k, n, 1 / 3, alternative="two-sided").pvalue
            tag = "H2 two-sided"
        t = np.array(txt[g], float)
        tt2 = ttest_1samp(t, 1.0).pvalue
        tt1 = ttest_1samp(t, 1.0, alternative="less").pvalue
        print(f"  {g:9s} D-last best in {k}/{n} cases = {k/n:.3f} (chance 0.333); {tag} p = {p:.2e} | "
              f"per text mean {t.mean():.3f} (n {len(t)}), t vs 1: two-sided p {tt2:.2e}, less p {tt1:.2e}")
    (kc, nc), (kn, nn) = cnt["causal"], cnt["noncausal"]
    odds, pf = fisher_exact([[kc, nc - kc], [kn, nn - kn]], alternative="less")
    print(f"  H2 causal < non-causal: Fisher one-sided p = {pf:.2e} (odds ratio {odds:.3f})")


for label, pat in zip(a[0::2], a[1::2]):
    cnt = {"causal": [0, 0], "noncausal": [0, 0]}
    txt = {"causal": [], "noncausal": []}
    for f in sorted(glob.glob(pat)):
        for x in json.load(open(f))["records"]:
            if len(x["perms"]) != 24:
                continue
            o = {tuple(int(k) for k in p.split(",")): v["sigma_fb"] for p, v in x["perms"].items()}
            g = x["category"]
            nd = 0
            for fi in range(3):
                m = {t: np.mean([s for p, s in o.items() if p[0] == fi and p[3] == t]) for t in range(4) if t != fi}
                d = int(max(m, key=m.get) == 3)
                cnt[g][0] += d; cnt[g][1] += 1; nd += d
            txt[g].append(nd)
    report(label, cnt, txt)
    for g in cnt:
        pool[g][0] += cnt[g][0]; pool[g][1] += cnt[g][1]; pool_txt[g] += txt[g]
report("pooled over the three corpus sets", pool, pool_txt)
