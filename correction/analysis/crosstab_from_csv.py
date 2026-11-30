#!/usr/bin/env python3
"""
crosstab_from_csv.py -- the same (first sentence, last sentence) cross-tabulation
as crosstab_first_last.py, from a long table (evaluator, id, order, sigma; order
written as letters, A..D = 1st..4th as written) and a corpus.jsonl giving each
id's graph (chain / empty). For each text, the (first, last) pair with the
largest mean sigma over its 2 orders; counts as a 4 x 4 table per group, with
chi-square and Monte Carlo exact tests against 1/12 per cell, and the
frequency of each sentence in the first and the last place.

usage: python3 crosstab_from_csv.py LABEL sigma.csv corpus.jsonl [LABEL sigma.csv corpus.jsonl ...]
"""
import csv, json, sys
from collections import defaultdict
import numpy as np
from scipy.stats import chisquare

S = "ABCD"


def mc_p(counts, sims=200000, seed=0):
    c = np.asarray(counts); n, k = int(c.sum()), len(c); e = n / k
    obs = ((c - e) ** 2 / e).sum()
    sim = np.random.default_rng(seed).multinomial(n, [1 / k] * k, size=sims)
    return (1 + (((sim - e) ** 2 / e).sum(axis=1) >= obs - 1e-12).sum()) / (sims + 1)


a = sys.argv[1:]
for label, sig, corp in zip(a[0::3], a[1::3], a[2::3]):
    graph = {}
    for l in open(corp):
        j = json.loads(l); graph[j["id"]] = j["graph"]
    vals = defaultdict(dict)
    for r in csv.DictReader(open(sig)):
        vals[(r["evaluator"], r["id"])][r["order"]] = float(r["sigma"])
    tabs = defaultdict(lambda: np.zeros((4, 4), int))
    for (ev, i), o in vals.items():
        if len(o) != 24 or i not in graph:
            continue
        best, arg = -np.inf, None
        for f in range(4):
            for t in range(4):
                if f == t:
                    continue
                m = np.mean([v for k, v in o.items() if k[0] == S[f] and k[3] == S[t]])
                if m > best:
                    best, arg = m, (f, t)
        tabs[(ev, graph[i])][arg] += 1
    for (ev, g), t in sorted(tabs.items()):
        n = t.sum(); cells = [t[i, j] for i in range(4) for j in range(4) if i != j]
        print(f"== {label} {ev} {g}: n={n}, chi2 p={chisquare(cells).pvalue:.2e}, MC exact p={mc_p(cells):.2e} "
              f"(expected {n/12:.1f} per cell)")
        print("    first\\last    " + "".join(f"{c:>7s}" for c in S) + "   row total")
        for i in range(4):
            print(f"    {S[i]:>10s}    " + "".join(f"{'-':>7s}" if i == j else f"{t[i, j]:>7d}" for j in range(4))
                  + f"   {t[i].sum():>5d}")
        print("    col total     " + "".join(f"{t[:, j].sum():>7d}" for j in range(4)))
        fr, la = t.sum(axis=1), t.sum(axis=0)
        print(f"    first: MC exact p={mc_p(fr):.2e}   last: MC exact p={mc_p(la):.2e}")
