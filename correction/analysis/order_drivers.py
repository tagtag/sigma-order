#!/usr/bin/env python3
"""
order_drivers.py -- for each text, what makes sigma differ across its 24
arrangements? Within-text R^2 of sigma on (a) which sentence comes first,
(b) which comes last, (c) every sentence's position, and the correlation of
sigma with where the long sentences sit (length-weighted mean position, 0 = all
words in the first slot, 3 = all in the last). Also the within-text sd of sigma
compared with its sd across texts (written order).

usage: python3 order_drivers.py LABEL 'glob of sigfb_*.json' [LABEL 'glob' ...]
"""
import glob, json, re, statistics as st, sys
import numpy as np

def sents(t):
    s = re.split(r'(?<=[.!?])\s+', t.strip())
    return s if len(s) == 4 else None

def r2(y, cols):
    X = np.column_stack([np.ones(len(y))] + cols)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return 1 - (y - X @ b).var() / y.var()

args = sys.argv[1:]
for label, pat in zip(args[0::2], args[1::2]):
    out = {"first": [], "last": [], "pos": [], "lenpos": [], "sd": [], "written": []}
    for f in sorted(glob.glob(pat)):
        for x in json.load(open(f))["records"]:
            s = sents(x["text"])
            if not s or len(x["perms"]) != 24:
                continue
            L = [len(w.split()) for w in s]
            orders = [tuple(int(k) for k in p.split(",")) for p in x["perms"]]
            y = np.array([x["perms"][p]["sigma_fb"] for p in x["perms"]])
            out["written"].append(x["sigma_fb_written"])
            out["sd"].append(y.std())
            y = y - y.mean()
            if y.var() == 0:
                continue
            out["first"].append(r2(y, [np.array([o[0] == k for o in orders], float) for k in range(3)]))
            out["last"].append(r2(y, [np.array([o[3] == k for o in orders], float) for k in range(3)]))
            out["pos"].append(r2(y, [np.array([o.index(k) == j for o in orders], float)
                                     for k in range(4) for j in range(3)]))
            lp = np.array([sum(L[k] * o.index(k) for k in range(4)) / sum(L) for o in orders])
            if lp.std() > 0:
                out["lenpos"].append(np.corrcoef(lp, y)[0, 1])
    print(f"{label}: {len(out['first'])} texts | sd of sigma: within text {st.median(out['sd']):.3f}, "
          f"across texts (written) {st.pstdev(out['written']):.3f}")
    print(f"   within-text R2 (median): first sentence {st.median(out['first']):.2f}, last sentence "
          f"{st.median(out['last']):.2f}, all positions {st.median(out['pos']):.2f}  "
          f"(chance for 3 / 3 / 12 predictors on 24 orders: {3/23:.2f} / {3/23:.2f} / {12/23:.2f})")
    lp = out["lenpos"]
    print(f"   corr(sigma, length-weighted position): median {st.median(lp):+.2f}, mean {st.mean(lp):+.2f}, "
          f"share positive {np.mean(np.array(lp) > 0):.2f}")
